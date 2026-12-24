# TDD: Corridor & Screen Structure

> The game world consists of side-scrolling corridors connected to an isometric village hub. This document defines the corridor-to-tile hierarchy for side-scroll zones — screen templates, tile grid, slopes, Edgeways, stitching — and the gRPC queries that allow agents to interrogate them.
>
> See [TDD_Map-Village.md](TDD_Map-Village) for the isometric village definition.
>
> **Data structure diagram:** [Map Hierarchy (TDD_Map-Hierarchy)](TDD_Map-Hierarchy) — Why the world is partitioned into Village/Corridor/Screen/Tile, Edgeway as bridge, teleporter network, class diagram.

---

## Hierarchy

```
Corridor (side-scrolling zone)
├── Chain of 2–3 screens wide (standard encounter)
├── Connected to village via one Edgeway
├── Can be deep caves, high ridges, surface paths, etc.
│   │
│   ├── Screen
│   │   ├── One viewport-sized chunk (e.g., 20×15 tiles)
│   │   ├── Position in corridor: screen_number
│   │   ├── Has terrain grid, entities, biome, elevation
│   │   ├── stage_unlock gates corridor access
│   │   └── Teleporter bypasses stage_unlock
│   │   │
│   │   └── Tile (atomic unit)
│   │       ├── Terrain type, elevation
│   │       ├── Walkable? Buildable?
│   │       ├── Surface (ice, mud, conveyor)
│   │       ├── Hazard (lava, spikes, poison)
│   │       ├── Destructible terrain? (HP, on_destroy)
│   │       ├── Zone (no_build, safe, spawn)
│   │       └── Occupier set at runtime from entity spatial index
│   │
│   │   Entity Layer (autonomous game objects)
│   │       ├── Towers, Enemies, Mines, Teleporter pads
│   │       ├── Waypoints, Gates, Switches, Pressure plates
│   │       ├── Stored as entity_instances with behaviors
│   │       └── Queried via PerceptionService (spatial index)
│   │
│   └── Screen+1 (next chunk)
│
├── Corridor+1 (different biome/difficulty)
│
└── ... (as more corridors unlock)
```

---

## Definitions

```protobuf
message CorridorDefinition {
  string corridor_id = 1;
  string name_id = 2;                // localization key
  int32 screen_count = 3;            // how many screens wide (2–3 standard)
  string biome = 4;                  // "grassland", "cave", "dungeon", "volcano"
  bool is_dungeon = 5;               // enclosed = dungeon, open = surface
  string village_edgeway_id = 6;     // which VillageEdgeway this corridor connects to
  repeated CorridorScreen screens = 7;
}

message CorridorScreen {
  int32 screen_number = 1;           // 0-based within corridor
  string template_filename = 2;      // source template, e.g. 'desert_corridor_2edgeway_ew.screen.sqlite3'
  int32 stage_unlock = 3;            // 0 = always, 5 = requires stage 5+
}

message ScreenInstance {
  int32 corridor_id = 1;             // which corridor this screen belongs to
  int32 screen_number = 2;           // 0-based within corridor
  string template_filename = 3;      // source template, e.g. 'desert_corridor_2edgeway_ew.screen.sqlite3'
  int32 stage_unlock = 4;            // 0 = always, 5 = requires stage 5+
  
  // Terrain grid (loaded from template at runtime): tiles[y][x]
  repeated TerrainRow rows = 5;
  
  // Edge profiles (loaded from template)
  ScreenEdge edge_north = 6;
  ScreenEdge edge_south = 7;
  ScreenEdge edge_west = 8;
  ScreenEdge edge_east = 9;
  
  // Placed entities (from instance-level placed_entities)
  repeated EntityInfo placed_entities = 10;
  
  // Metadata (from template meta)
  string biome = 11;
  bool is_dungeon = 12;
}

message TerrainRow {
  repeated TerrainTile tiles = 1;    // one row (y fixed, x varies)
}

message TerrainTile {
  string terrain_type = 1;           // "ground", "wall", "air", "water", "spikes", "bridge", "tarpit"
  int32 elevation_tiles = 2;         // height offset from base (0 = flat)
  
  // Movement (static, from editor)
  bool is_walkable = 3;              // can entities path through this tile?
  bool is_buildable = 4;             // can towers be placed on this tile?
  string surface = 5;                // "normal", "ice", "mud", "conveyor_left", "conveyor_right"
  float movement_speed_multiplier = 6;  // 1.0 = normal, 0.5 = half speed, 2.0 = double
  
  // Hazards (static, from editor)
  string hazard = 7;                 // "none", "lava", "spikes", "poison", "void", "pit"
  int32 hazard_damage_per_tick = 8;  // damage per tick (0 if no hazard)
  string hazard_effect = 9;          // "burn", "poison", "stun", "instant_kill"
  
  // Tile class discriminator — determines which sets of fields apply
  // "standard":   is_buildable ∈ {0,1}, is_damageable = 0
  // "destructible": is_buildable = 0, is_damageable = 1, has HP + on_destroy
  string tile_class = 10;            // "standard", "destructible"
  
  // Destructible terrain (only meaningful when tile_class = "destructible")
  int32 damageable_hp = 11;          // HP if destructible (0 = indestructible)
  string on_destroy = 12;            // "none", "collapse", "reveal_passage", "flood"
  
  // Zoning (static, from editor)
  string zone = 13;                  // "normal", "no_build", "safe_zone", "spawn_zone", "pvp_zone"
  string zone_rules = 14;            // JSONC of zone-specific rules
  
  // Runtime-only (populated from entity spatial index at load — not in static SQLite3)
  int64 entity_occupier_id = 15;     // entity_instances.id if occupied, 0 if empty
}

message Bounds {
  int32 min_world_x = 1;
  int32 max_world_x = 2;
  int32 min_world_y = 3;
  int32 max_world_y = 4;
}
```

---

## Coordinate System

Tile coordinates within a screen: **(0,0) is top-left**, Y increases downward (row-major array convention).

```
  X →  0   1   2   ...  grid.max_tiles_per_screen_x-1
Y     ┌───┬───┬───┬       ───┐
0     │   │   │   │           │
      ├───┼───┼───┤           │
1     │   │   │   │           │ grid.max_tiles_per_screen_y
      ├───┼───┼───┤           │
...   │   │   │   │           │
      ├───┼───┼───┤         ──┘
14    │   │   │   │
      └───┴───┴───┘
```

World coordinates: `world_tile_x = screen_id * grid.max_tiles_per_screen_x + local_tile_x`

### Coordinate Units

All tile-level coordinate fields use explicit suffixes (`_tile`, `_pixel`) to disambiguate units. See [TDD_Tiles: Coordinate System](TDD_Tiles#coordinate-system) for the full coordinate model.

| Quantity | Unit | Example |
|----------|------|---------|
| `world_tile_x`, `world_tile_y` | tiles | `world_tile_x: 105` = tile column 105 |
| Range / radius | tiles | `range: 5` = 5 tiles from center |
| Rect (min/max) | tiles | `min_world_tile_x: 100, max_world_tile_x: 119` = 20-tile-wide band |
| Area queries | tile-aligned rect | Always axis-aligned bounding box, never circle |
| `local_tile_x`, `local_tile_y` | tiles (0..maxTilesPerScreen-1) | `local_tile_x: 5` = 5th tile within that screen |

No pixel or meter conversion exists at this layer. Renderer translates tiles to pixels at draw time.

## GM Config Constants

These global values define the screen grid dimensions — shared by all templates, set via [GM Config](TDD_GM-Config):

| Config Key | Default | Description |
|---|---|---|
| `grid.max_tiles_per_screen_x` | 60 | Width of every screen in tiles (1920 ÷ 32) |
| `grid.max_tiles_per_screen_y` | 33 | Height of every screen in tiles (1056px; the 1080px view overhangs 24px into the next row, see [GDD_World-Layout](GDD_World-Layout#minimap)) |
| `grid.tile_width_in_pixels` | 32 | Pixel width of one tile (power of 2) |
| `grid.tile_height_in_pixels` | 32 | Pixel height of one tile (power of 2) |
| `maxViewPortPixelsX` | 1920 | Render buffer width in pixels (camera viewport) |
| `maxViewPortPixelsY` | 1080 | Render buffer height in pixels (camera viewport) |

> **Note:** The render buffer (`grid.max_viewport_pixels_x`/`Y`) is independent of screen tile dimensions. A screen (`grid.max_tiles_per_screen_x`×`grid.max_tiles_per_screen_y`) may be partially visible within the viewport. In windowed mode, the buffer stretches to fill the window. The camera can show partial screens at edges when positioned at screen boundaries.

### Slope Standard

All ramps, hills, and elevation changes use a **standard 30° gradient** (≈ 1:1.73 rise:run — 1 tile up per ~1.73 tiles horizontally). This ensures:

- Consistent artwork across all screens
- All units (including catapults and wheeled carts) can traverse any slope
- Every edge-to-edge path fits within a single 60×33 screen

**Feasibility verification (30×16 legacy values, scale to 60×33):**

| Path | Rise | Run at 30° | Fits 30 cols? | Fits 60 cols? |
|------|------|-----------|---------------|---------------|
| W→N (col 0 → row 0) | 15 tiles | 26.0 cols | ✓ | ✓ |
| E→N (col 29 → row 0) | 15 tiles | 26.0 cols | ✓ | ✓ |
| W→S | 0 (flat) | 0 | ✓ | ✓ |
| E→S | 0 (flat) | 0 | ✓ | ✓ |
| mid→N | 8 tiles | 13.9 cols | ✓ | ✓ |

A 30° slope climbing 15 tiles uses 26 of 30 available columns (or 60). With 60 columns, ramps of up to 34-tile rise fit within a single screen. Multi-screen hills chain screens vertically for gentler gradients or longer climbs.

#### Validation Formula

The 30° slope is a **hard rule** — artwork cannot be dynamically regenerated to match different gradients. Whenever `grid.max_tiles_per_screen_x` (width `W`) or `grid.max_tiles_per_screen_y` (height `H`) change, the following constraint MUST pass:

```
Slope ratio R = 1 / tan(30°) ≈ 1.73

For a 3-way fork at junction column J with entrance at row E_y:
  N_branch_run = ceil(E_y × R)            ← climb to north edge (row 0)
  S_branch_run = ceil((H - 1 - E_y) × R)  ← descend to south edge (row H-1)
  E_branch_run = 0                         ← flat

  Required_width = J + max(N_branch_run, S_branch_run, 0) + 1  (margin)
  Constraint: Required_width ≤ W

For a 2-way fork (W→{N,E} or W→{S,E}):
  Required_width = J + ceil(max_rise × R) + 1
  Constraint: Required_width ≤ W
```

**Current dimensions (W=60, H=33) — verification (adapted from 30×16 legacy):**

| Fork Type | Entrance Y | Junction J | N run | S run | Required | ≤ 60? |
|-----------|-----------|-----------|-------|-------|----------|-------|
| W→{E,N,S} | Y=16 (center) | 12 | 14 | 12 | 27 | ✓ |
| W→{E,N,S} | Y=20 | 12 | 18 | 10 | 31 | ✓ |
| W→{E,N} | Y=32 (bottom) | 4 | 26 | — | 31 | ✓ |
| W→{N} | Y=32 (bottom) | 0 | 26 | — | 27 | ✓ |

> **Tile size note:** The grid was updated from 30×16 (64×64 px) to 60×33 (32×32 px). The slope math above uses the old 30-column verification as a guide — 60 columns provides significantly more room for ramp transitions. The full verification table will be recomputed for 60×33 once the slope RPC is finalized.

## Screen Template (Individual `.screen.sqlite3` Files)

Each screen template is a standalone SQLite3 file. They live in `screens/` alongside the map data, authored independently in the editor and stitched into scenarios.

```
screens/
├── desert_corridor_2edgeway_ew.screen.sqlite3
├── icy_corridor_001.screen.sqlite3
├── muddy_corridor_003.screen.sqlite3
├── Cave_Crossroads.screen.sqlite3
├── Cave_Tunnel_Narrow.screen.sqlite3
└── Cave_Tunnel_Wide.screen.sqlite3
```

### Example: 3-Way Fork W→{E,N,S} (60 × 33 legacy from 30 × 16)

At 30° slopes, a single junction can split 3 ways from roughly center Y:

```
             1         2         3
    123456789012345678901234567890
 0 │..........................░░░░│  ← N branch reaches Y=0
 1 │........................░░▓▓▓▓│
 2 │......................░░▓▓▓▓▓▓│
 3 │....................░░▓▓▓▓▓▓▓▓│
 4 │...................░▓▓▓▓▓▓▓▓▓▓│
 5 │.................░░▓▓▓▓▓▓▓▓▓▓▓│
 6 │...............░░▓▓▓▓▓▓▓▓▓▓▓▓▓│
 7 │.............░░▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
 8 │░░░░░░░░░░░░▒░░░░░░░░░░░░░░░░░│  ← E branch flat at Y=8
 9 │▓▓▓▓▓▓▓▓▓▓▓▓.░░...............│  ← S branch starts descent
10 │▓▓▓▓▓▓▓▓▓▓▓▓...░░.............│
11 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░............│
12 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░..........│
13 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░........│
14 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░......│
15 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░│  ← S branch reaches Y=15
```

| Branch | Path | Gradient | Run |
|--------|------|----------|-----|
| **N** | Surface ramp: Y=8 → Y=0 | 30° | 14 cols (col 12→26) |
| **E** | Tunnel: flat at Y=8 | 0° (flat) | 18 cols (col 12→29) |
| **S** | Trench ramp: Y=8 → Y=15 | 30° | 12 cols (col 12→24) |

### File Schema

```sql
-- Meta: singleton key-value for template metadata
CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

INSERT INTO meta VALUES ('name_id', 'screen.desert_corridor_2edgeways_ew.name');
INSERT INTO meta VALUES ('biome', 'desert');
INSERT INTO meta VALUES ('is_dungeon', '0');
INSERT INTO meta VALUES ('tags', '["desert","corridor","2edgeways","ew"]');
INSERT INTO meta VALUES ('checksum', 'abc123...');
INSERT INTO meta VALUES ('schema_version', '0.1.0');

-- Tile grid: terrain + surface + hazard + zone per cell
-- tiles[x][y], origin (0,0) top-left, Y-down
CREATE TABLE tiles (
    x                   INTEGER NOT NULL,
    y                   INTEGER NOT NULL,
    terrain_type        TEXT NOT NULL REFERENCES terrain_types(key),
    elevation_tiles     INTEGER NOT NULL DEFAULT 0,
    is_walkable         BOOLEAN NOT NULL DEFAULT 0,
    is_buildable        BOOLEAN NOT NULL DEFAULT 0,
    surface             TEXT NOT NULL DEFAULT 'normal' REFERENCES surface_types(key),
    movement_speed_multiplier REAL NOT NULL DEFAULT 1.0,
    hazard              TEXT NOT NULL DEFAULT 'none' REFERENCES hazard_types(key),
    hazard_damage_per_tick INTEGER NOT NULL DEFAULT 0,
    hazard_effect       TEXT,
    tile_class          TEXT NOT NULL DEFAULT 'standard' CHECK (tile_class IN ('standard', 'destructible')),
    damageable_hp       INTEGER NOT NULL DEFAULT 0,
    on_destroy          TEXT NOT NULL DEFAULT 'none',
    zone                TEXT NOT NULL DEFAULT 'normal' REFERENCES zone_types(key),
    zone_rules          TEXT,
    PRIMARY KEY (x, y),
    CHECK (
        (tile_class = 'standard'      AND is_buildable IN (0,1)) OR
        (tile_class = 'destructible'  AND is_buildable = 0 AND damageable_hp > 0)
    )
);

-- Edge profiles: all 4 directions
CREATE TABLE edges (
    direction           TEXT NOT NULL,
    edge_cell_index     INTEGER NOT NULL,
    terrain_type        TEXT NOT NULL REFERENCES terrain_types(key),
    elevation_tiles     INTEGER NOT NULL DEFAULT 0,
    is_walkable         BOOLEAN NOT NULL DEFAULT 0,
    PRIMARY KEY (direction, edge_cell_index)
);
```

### Schema Notes

- **Pure geometry** — terrain tiles + edge profiles only. No entities. No stage data.
- **Dimensions implicit** — the tile grid is always `grid.max_tiles_per_screen_x`×`grid.max_tiles_per_screen_y` from GM Config.
- **No FK to external tables** — enum values use TEXT keys (`terrain_type`, `biome`, etc.) for file independence. Validation against enum tables happens at editor time.
- **`elevation_tiles` per tile** — hills, ramps, and multi-depth paths are expressed as per-tile height offsets.
- **`tile_class` discriminator** — `"standard"` and `"destructible"` are mutually exclusive. A `CHECK` constraint enforces that destructible tiles cannot be built on, and must have positive HP. `is_damageable` as a standalone bool is removed — it is implied by `tile_class`.
- **`checksum` in meta** — SHA256 of sorted tiles + edges data, validated on scenario load.

## Screen Instance (Placed in a Corridor)

When a screen template is placed into a corridor, an instance record maps `(corridor_id, screen_number) → template_filename`. Terrain and edges come from the template file; everything else is per-instance.

### DDL (in the corridor `.sqlite3`)

```sql
CREATE TABLE screen_instances (
    id                  INTEGER PRIMARY KEY,
    corridor_id         INTEGER NOT NULL REFERENCES corridor_definitions(id),
    screen_number       INTEGER NOT NULL,              -- 0-based position in corridor
    template_filename   TEXT NOT NULL,                  -- 'desert_corridor_2edgeway_ew.screen.sqlite3'
    stage_unlock        INTEGER NOT NULL DEFAULT 0,     -- 0 = always accessible
    UNIQUE(corridor_id, screen_number)
);

-- Terrain and edges come from the template file — not stored here.
-- Only placed entities are stored per-instance.
CREATE TABLE placed_entities (
    id                  INTEGER PRIMARY KEY,
    screen_instance_id  INTEGER NOT NULL REFERENCES screen_instances(id) ON DELETE CASCADE,
    entity_type         TEXT NOT NULL,                  -- 'tower.arrow', 'waypoint', 'gate', etc.
    local_tile_x        INTEGER NOT NULL,
    local_tile_y        INTEGER NOT NULL,
    config              TEXT,
    UNIQUE(screen_instance_id, local_tile_x, local_tile_y)
);
```

### Instance vs Template

| Layer | Source | Example |
|---|---|---|
| Terrain grid | **Template** file | `tiles` table in `.screen.sqlite3` |
| Edge profiles | **Template** file | `edges` table in `.screen.sqlite3` |
| `stage_unlock` | **Instance** (`screen_instances`) | Same template can be unlocked at stage 3 in one placement, stage 7 in another |
| Placed entities | **Instance** (`placed_entities`) | Tower positions, waypoints, gates, teleporter pads — differ per placement |
| Dynamic entities | **Instance** (runtime JSONC) | Spawned enemies, runtime modifiers — saved in auto-save, not in static data |

### Same Template, Different Instances

```
Corridor "East Mine" (3 screens wide):
  Screen[0] ← desert_corridor_2edgeway_ew.screen.sqlite3, stage_unlock=0
              placed_entities: tower(5,7), tower(12,7), waypoint(0,7→19,7)
  Screen[1] ← desert_corridor_2edgeway_ew.screen.sqlite3, stage_unlock=3
              placed_entities: tower(8,5), gate(10,7), waypoint(0,7→19,7)
  Screen[2] ← icy_corridor_001.screen.sqlite3, stage_unlock=5
              placed_entities: tower(3,9), trap(15,11)
```

Screens 0 and 1 share the exact same terrain layout but have different towers, different `stage_unlock`, and different progression context.

---

## Loading Pipeline (Multi-Stage)

When a scenario loads, entities are not baked into the template. The loader follows a staged sequence:

```
1. Load static map terrain
   → Read meta + tiles + edges from each .screen.sqlite3 template
   → Populate ScreenInstance.rows (TerrainRow[])
   → Validate checksums

2. Deploy instance entities onto the map
   → Read placed_entities per screen_instance_id
   → For each row: EntityService.CreateEntity({
       entity_type, local_tile_x, local_tile_y, config
     })
   → Static entities (towers, waypoints, gates, teleporter pads, etc.)
     now exist as entity_instances in the spatial index

3. Apply scenario-level templates
   → Spawn wave definitions, configure AI director
   → Set stage-specific overrides (difficulty, loot tables)

4. Set camera position
   → Camera focuses on the player's last known screen
   → Or scenario-defined starting screen (e.g., screen 0 left edge)

5. Show the screen where camera is
   → Render visible screen(s)
   → Activate entity behaviors (FSMs start ticking)
```

Entities deployed at stage 2 are **editor-placed static entities** — they persist across saves and restarts because they're defined in the map `.sqlite3` (not the JSONC auto-save). Runtime-spawned entities (enemies, player-deployed mines) are handled by the JSONC auto-save layer.

---

All interactive game objects are **entity_instances** with behaviors — the tile grid stores terrain properties only.

| Game Object | Stored As | Behavior | Lifecycle |
|-------------|-----------|----------|-----------|
| **Tower** | `entity_instances` | `"attack"`, `"trap_layer"` | Editor-placed (static SQLite3) |
| **Enemy** | `entity_instances` | `"patrol"`, `"chase"`, `"spawner"` | Runtime-spawned (persisted on auto-save) |
| **Teleporter pad** | `entity_instances` | `"teleporter"` | Editor-placed (static SQLite3) |
| **Mine** | `entity_instances` | `"detonate_on_proximity"` | Behavior-spawned (persisted on auto-save) |
| **Waypoint** | `entity_instances` | `"waypoint"` | Editor-placed (static SQLite3) |
| **Gate / Door** | `entity_instances` | `"locked"`, `"openable"` | Editor-placed (static SQLite3) |
| **Switch / Lever** | `entity_instances` | `"switch"` (links `obstacle_ref`) | Editor-placed (static SQLite3) |
| **Pressure plate** | `entity_instances` | `"pressure_plate"` | Editor-placed (static SQLite3) |
| **Crate / Barrel** | `entity_instances` | `"breakable"`, `"loot"` | Editor-placed (static SQLite3) |

The engine maintains a **spatial index** (quadtree / grid bucket) mapping world coordinates → entity IDs. This index:

- Populates `TerrainTile.occupier_id` at scenario load
- Updated on create/destroy/move via `EntityService`
- Queried by `PerceptionService.GetEntitiesAtPosition()` (LoS-filtered for non-GM agents)
- Never serialized — rebuilt from entity_instances on load

### Instance Placement Workflow (Editor)

```
Editor paints a tile: terrain_type = "ground", is_walkable = true
Editor places an entity on that tile:
  → entity_instances row: { type: "teleporter", world_tile_x: 105, world_tile_y: 7, ... }
  → No change to tile data — terrain and entities are separate layers
```

### Instance Placement Workflow (Runtime — Behavior-Spawned)

```
Tower ability "Deploy Mine" triggers:
  → EntityService.CreateEntity({type: "proximity_mine", template: mine_def, x: 110, y: 8})
  → Returns entity_instance with id = 42
  → BehaviorService.SetBehavior(42, "detonate_on_proximity", {radius: 2, damage: 50})
  → Spatial index updated: tile (110, 8).occupier_id = 42
```

### gRPC Queries

```protobuf
// PerceptionService — entities as autonomous objects
rpc GetEntitiesAtPosition(WorldPosition) returns (repeated EntityInstance);
rpc GetEntitiesByType(EntityTypeRequest) returns (repeated EntityInstance);
rpc GetEntitiesWithBehavior(BehaviorQuery) returns (repeated EntityInstance);
rpc FindNearestEntity(FindNearestRequest) returns (EntityInstance);

// EntityService — lifecycle
rpc CreateEntity(CreateEntityRequest) returns (EntityInstance);    // runtime placement
rpc DestroyEntity(EntityId) returns (Empty);
rpc MoveEntity(MoveEntityRequest) returns (Empty);                  // updates spatial index
```

---

## World Coordinates

All positions use **absolute world coordinates** — not per-screen local coordinates. All screens share the same dimensions (sourced from GM Config `grid.max_tiles_per_screen_x` × `grid.max_tiles_per_screen_y`), so world bounds are derived, not stored:

```
world_tile_x = screen_id * grid.max_tiles_per_screen_x + local_tile_x
world_tile_y = screen_id_y * grid.max_tiles_per_screen_y + local_tile_y
```

Screen Example (at default 20×15): Screen at grid (5, 0) on eastward corridor:
  world_x_min = 100  (5 × 20 tiles/screen)
  world_x_max = 119  (20 tiles wide)
  world_y_min = 0
  world_y_max = 14   (15 tiles tall)

Mobile entity at world (105, 7) → screen (5, 0), local (5, 7)
Player scrolls to next screen → world (120, 0)..(139, 14) → screen (6, 0)

### Why Screen-Grid Coordinates

The world is a **sparse grid of screens** (maxScreenX, maxScreenY), not a dense grid of tiles:

| Concern | Tile-Grid World | Screen-Grid World |
|---------|----------------|-------------------|
| **Memory** | Allocate every tile in world bounds (huge) | Only allocate screens that exist (sparse) |
| **Position** | `world_tile_x` = large int, no hierarchy | `(screen_id, screen_id_y, local_tile_x, local_tile_y)` — 3 small ints |
| **Culling** | Must compute screen bounds from tile ranges | `is_screen_loaded(screen_id, screen_id_y)` — O(1) |
| **Pathfinding** | A* over individual tiles (expensive — unnecessary for side-scroller) | Waypoint-route: at fork joints, pick by priority rule (nearest/weakest enemy, waypoint route). Linear corridors have no pathfinding — entities just walk forward. |
| **Camera** | `camera_focus = (world_tile_x, world_tile_y)` — needs modulo | `camera_focus = (screen_id, screen_id_y)` — trivial |
| **Entity query** | `WHERE x BETWEEN a AND b` (range scan) | `GetEntitiesOnScreen(screen_id, screen_id_y)` — direct |
| **Stitching** | Validate edge tile-by-tile | Validate edge profile once per screen pair |
| **Serialization** | Full tile array per screen (wasteful) | Sparse: only authored screens in DB |

The key insight: **screens are to the world what tiles are to a screen** — a uniform grid cell that simplifies every spatial operation.

Mobile entity at world_tile (105, 7) → screen 0, local_tile (5, 7)
Player scrolls to next screen → world_tile (120, 0)..(139, 14) → screen 1

This means entities can move continuously across screen boundaries — the engine uses world coords; the screen is just a viewport partitioning.

---

## Screen Stitching (Reusable Screens)

Screens are **modular components** — authored independently in the editor and stitched together to form scenarios. Any two screens with matching edge profiles connect seamlessly.

### Edge Profile

Each screen defines **all 4 edges** — stitching connects a screen's edge to its neighbor's opposite edge:

```protobuf
message ScreenEdge {
  repeated EdgeTile tiles = 1;
  int32 elevation_floor_tiles = 2;
  int32 elevation_ceiling_tiles = 3;
}

message EdgeTile {
  string terrain_type = 1;
  int32 elevation_tiles = 2;
  bool is_walkable = 3;
}
```

### Stitching Rules

Stitching validates that two adjacent screen edges are compatible. The same rules apply to any directional pair (west↔east, north↔south):

| Rule | Description |
|------|-------------|
| **Elevation** | Connecting edges must have matching `elevation_floor_tiles` and `elevation_ceiling_tiles` |
| **Terrain** | Edge tiles must be mirror-match (wall ↔ wall, ground ↔ ground) |
| **Continuity** | Walkable tiles on edge → walkable tiles on adjacent screen's edge |
| **Length** | Both connected edges must have the same tile count (uniform screen dimensions guarantee this) |

| # | Constraint | Description |
|---|------------|-------------|
| **C1** | **Edge-to-edge path required** | Every screen MUST have at least one continuous walkable path connecting any two edges (W↔E, W↔N, N↔S, E↔S, etc.). Exceptions: edge-of-map terminals, or special-purpose screens (e.g., a mining screen attached from the village hub with a dead-end path). |
| **C2** | **Fork/junction tiles** | A screen MAY use junction tiles (invisible `placement_type = "junction"`) to split a single Edgeway path into multiple Edgeway edges (e.g., W→{E,N} = west Edgeway branches to both east and north). The junction tile is an entity placed in `placed_entities`; at collision, the entity's AI chooses the branch. |

### Edgeway Tiles: Just Tiles

Edgeway tiles are **not** portals, zones, or special geometry. An Edgeway tile at col 29 of screen 1 is the same tile as col 0 of screen 2 — the edge profile only validates that the two tiles match. Gameplay consequences:

- Towers can be built on Edgeway tiles (if `is_buildable`)
- Entities path through them normally — no "edge transition" logic
- Range queries and area effects cross screen boundaries naturally: a tower at world_tile (60,0) with radius 5 tiles queries `world_tile_x BETWEEN 55 AND 65`, which spans screen 1 and 2 regardless of the screen seam
- No collision, no trigger volume, no special-case behavior at screen edges

### Junction Tile — Branch Patterns

A junction tile at the fork point allows one Edgeway edge to reach multiple Edgeway edges. Common patterns:

| Pattern | Example | Description |
|---------|---------|-------------|
| **W→{E,N}** | West Edgeway splits: east (flat path) and north (hill ramp) | Flat path + hill climb in one screen |
| **W→{N,S}** | West Edgeway splits: north ramp (up) and south ramp (down) | Multi-level terrain with upper and lower paths |
| **E→{N,S}** | East Edgeway splits: north ramp and south ramp | Mirror of above |
| **S→{E,N}** | South Edgeway (from screen below) splits: continue east or climb north | Vertical-to-horizontal transition |
| **N→{E,W}** | North Edgeway splits: descend east or west | Hilltop branching |
| **W→{E,N,S}** | West Edgeway splits 3 ways: east flat, north up, south down | Single junction with 3 Edgeway edges |

The junction tile occupies a single (x,y) position in the walkable path. When an entity steps onto it, the AI evaluates the branch options (based on player command, unit type, or goal position) and picks a path. The junction tile is invisible — it has no visual terrain; only the `placed_entities` entry defines it.

#### 3-Way Fork Example: W→{E,N,S}

At 30° slopes, a single junction can split 3 ways from center Y=8:

```
             1         2         3
    123456789012345678901234567890
 0 │..........................░░░░│  ← N branch reaches Y=0
 1 │........................░░▓▓▓▓│
 2 │......................░░▓▓▓▓▓▓│
 3 │....................░░▓▓▓▓▓▓▓▓│
 4 │...................░▓▓▓▓▓▓▓▓▓▓│
 5 │.................░░▓▓▓▓▓▓▓▓▓▓▓│
 6 │...............░░▓▓▓▓▓▓▓▓▓▓▓▓▓│
 7 │.............░░▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
 8 │░░░░░░░░░░░░▒░░░░░░░░░░░░░░░░░│  ← E branch flat at Y=8
 9 │▓▓▓▓▓▓▓▓▓▓▓▓.░░...............│  ← S branch starts descent
10 │▓▓▓▓▓▓▓▓▓▓▓▓...░░.............│
11 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░............│
12 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░..........│
13 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░........│
14 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░......│
15 │▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░│  ← S branch reaches Y=15
```

| Branch | Path | Gradient | Run |
|--------|------|----------|-----|
| **N** | Surface ramp: Y=8 → Y=0 | 30° | 14 cols (col 12→26) |
| **E** | Tunnel: flat at Y=8 | 0° (flat) | 18 cols (col 12→29) |
| **S** | Trench ramp: Y=8 → Y=15 | 30° | 12 cols (col 12→24) |

All 3 branches fit within 30 columns at the standard 30° gradient. If a 3-way fork does NOT fit (e.g., starting from Y=15 with branches going both up and down), the designer can split across 2 screens:
- **Screen 1**: W→{E,N} (east flat + north up)
- **Screen 2**: W→{E,S} (east flat + south down, stitched adjacent to Screen 1)

The junction tile is placed at the fork point in each screen independently.

### Example: Authoring and Stitching

Each screen defines all 4 edge profiles. For side-scrolling scenarios, horizontal (west↔east) stitching is primary; vertical (north↔south) edges can connect stacked rooms or elevation layers.

```
Screen Palette (authored in Editor):
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│ cave_crossroads      │  │ cave_tunnel_narrow   │  │ cave_tunnel_wide     │
│ west=R1, east=R2     │  │ west=R2, east=R3     │  │ west=R3, east=R1     │
│ floor y=10, ceiling 3│  │ floor y=10, ceiling 3│  │ floor y=10, ceiling 3│
│ north=open, south=W1 │  │ north=open, south=W1 │  │ north=W2, south=open │
└──────────────────────┘  └──────────────────────┘  └──────────────────────┘

Scenario "Magma Caverns" (3 screens wide):
  Screen[0] = cave_crossroads  (west=R1 → east=R2)
  Screen[1] = cave_tunnel_narrow (west=R2 → east=R3)   ← stitches: R2≡R2 ✓
  Screen[2] = cave_tunnel_wide (west=R3 → east=R1)     ← stitches: R3≡R3 ✓
```

### Stitch Validation

Stitch validation happens at **editor time**, not game runtime:

| Phase | When | Validates | Action on Failure |
|-------|------|-----------|-------------------|
| **Editor assembly** | Designer places screen in scenario | Left/right edge profiles match neighbor | Highlight mismatch in editor UI |
| **AI agent query** | LLM asks "can I stitch these?" | Same validation via gRPC | Return error to AI |
| **Scenario load** | Game loads scenario from SQLite3 | SHA256 checksum of scenario data | Crash with "Scenario data corrupted" |

```protobuf
// EditorService — used by both editor UI and AI agent via gRPC
rpc ValidateStitch(StitchRequest) returns (StitchResult);       // checks any edge pair (N/S/E/W)
rpc FindMatchingScreen(FindMatchRequest) returns (repeated ScreenTemplate);
rpc GetScreenPalette(PaletteFilter) returns (repeated ScreenTemplate);

message StitchRequest {
  string template_filename_a = 1;    // e.g. 'Cave_Tunnel_Narrow.screen.sqlite3'
  string template_filename_b = 2;
  string edge_a = 3;                 // "north", "south", "west", "east"
  // edge_b is implicitly the opposite (north↔south, west↔east)
}

message StitchResult {
  bool valid = 1;
  repeated StitchError errors = 2;
}

message StitchError {
  int32 edge_cell_index = 1;
  string expected_terrain = 2;
  string actual_terrain = 3;
}

message FindMatchRequest {
  ScreenEdge target_edge = 1;
  string edge_direction = 2;         // which edge on the matched screen (opposite of target)
  string biome = 3;
}

message ScreenTemplate {
  string template_filename = 1;      // filename (PK), e.g. 'Cave_Tunnel_Narrow.screen.sqlite3'
  string name_id = 2;
  ScreenEdge edge_north = 3;
  ScreenEdge edge_south = 4;
  ScreenEdge edge_west = 5;
  ScreenEdge edge_east = 6;
  string biome = 7;
  repeated string tags = 8;          // palette query tags: ["cave","narrow","platform"]
  // Dimensions are uniform across all screens (GM Config: grid.max_tiles_per_screen_x/Y)
}
```

### Resolved: Screen Stitching Decisions

> **Resolved:** All screens are uniform dimensions (GM Config: `grid.max_tiles_per_screen_x`/`Y`). World bounds are derived from screen_number × tile dimensions, not stored per-screen.

| # | Decision | Rationale |
|---|----------|-----------|
| **Q13** | **Yes** — screens are shared references; a screen can appear in multiple scenarios | No copy-on-use — single source of truth per screen ID |
| **Q14** | **A** — Screen defines **all 4 edges** (N, E, S, W) | Each screen encapsulates its own edge profiles. Avoids redundancy and unsynchronized data between screen and scenario. |
| **Q15** | **Hybrid** — stitching is **static** (editor-time for authored maps, generation-time for procedural maps). Once a map is generated/procedurally created, no new screens can be added at runtime. | Procedural generation at game start is allowed (counts as generation-time), but runtime dynamic stitching is not. |

### Random screen generation: wave function collapse (considered, intended)

The **wave function collapse (WFC)** algorithm will be considered for random/generation-time screen creation, with the intent of using it. Status: recorded intent, not yet designed, spiked or implemented; no generator is committed until a spike proves it satisfies the constraints below.

Why it fits this world model: screens already carry local adjacency rules (Edgeways, the four edge profiles from Q14, slope runs and terrain inheritance in TDD_Tiles), so WFC can treat those as constraints during collapse instead of rejecting uniform-random tiles after the fact. Seeded collapse also gives the deterministic output the Rust validation model requires.

Constraints for WFC or any other generator:
- 60 x 33 uniform tile grid from `grid.max_tiles_per_screen_x`/`Y`, with seeded, reproducible output.
- Passes the Rust checks already defined for [TDD_OpenRouter-Gateway](TDD_OpenRouter-Gateway) Slice B (`schema_conform`, `dimension_check`, `terrain_ref_check`, `stitch_validation`) and [TDD_Saved-World](TDD_Saved-World) archive validation before entering a world `.zip`.
- Authored screen templates and their stitching stay authoritative; generation is an alternative source of screens, not a runtime replacement for static stitching (Q15).
- All geometry, constraint solving and validation stay in pure Rust; no LLM computes tile coordinates.

---

## Screen Unlock & Teleporter Bypass

`Screen.stage_unlock` gates **corridor traversal** — walking/rolling from one screen to the next within a corridor. Teleporter pads bypass this check entirely because they're entity-to-entity links, not corridor path traversal.

```
Example: Pinch-point tactic

  Corridor: Screen 4 (unlocked) → Screen 5 (locked) → Screen 6 (locked) → Screen 7 (stage_unlock=7)
                                                                               │
                                                                               │ Teleporter pad (bypass)
                                                                               │
  Player at Screen 4 sends unit: "use teleporter at Screen 4"
  → Unit teleports to Screen 7 (ignores stage_unlock on screens 5-6)
  → Unit waits behind enemy lines
  → Enemy marches from Screen 4 toward Screen 3
  → Unit attacks from Screen 7 rear, pinching the enemy between two forces
```

This means:
- **Corridor progression** is linear (walk through screens in order, `stage_unlock` gates each)
- **Teleporter network** is nonlinear (any link, any screen, regardless of `stage_unlock`)
- **Map editor** must ensure teleporter destinations don't break the intended progression curve (optional — designer's choice)
- **AI agent** can plan teleporter routes (`FindTeleporterRoute`) even to locked screens, creating ambush strategies

See [TDD_Scenario-Builder](TDD_Scenario-Builder) for stage definition and progression rules.

---

## Teleporter Network (World-Level)

Teleporter pads connect world positions across corridors and screens. The map owns these links — they are not per-screen data.

```
Corridor "Magma Fissures" (stage 5, eastward)
└── Screen 2: [Teleporter Pad A] at world (220, 7)
                        │
                        │ (world-level link — owned by Map, not by screen)
                        ▼
Corridor "Crystal Caverns" (stage 2, westward)
└── Screen 0: [Teleporter Pad B] at world (-40, 5)
```

A mobile entity stepping on Pad A at (220, 7) is instantly moved to Pad B at (-40, 5) — crossing corridor and screen boundaries.

### Teleporter Link Definition

```protobuf
message TeleporterLink {
  int32 link_id = 1;
  string name_id = 2;             // localization key
  
  // Origin pad (world coordinates)
  int32 origin_world_x = 3;
  int32 origin_world_y = 4;
  int32 origin_corridor_id = 5;
  int32 origin_screen_number = 6;
  
  // Destination pad (world coordinates)
  int32 dest_world_x = 7;
  int32 dest_world_y = 8;
  int32 dest_corridor_id = 9;
  int32 dest_screen_number = 10;
  
  // Link properties
  bool bidirectional = 11;        // if true, dest also teleports back to origin
  string link_type = 12;          // "one_way", "bidirectional", "conditional"
  string unlock_condition = 13;   // optional: requires corridor clear to activate
}
```

Teleporter links are stored in the map SQLite3 as a top-level table alongside corridor definitions and the village definition — there is no `OverworldMap` message.

### Relationship to TDD_Teleporter-Network.md

| Concern | Defined In | Scope |
|---------|-----------|-------|
| **World-level links** (cross-corridor) | Map SQLite3 `teleporter_links` table | Map owns all inter-corridor connections |
| **Per-corridor pads** (local waypoints) | SQLite3 corridor data | Individual corridor teleporter entity placements |
| **Cost formulas, range, load, aperture** | [TDD_Teleporter-Network.md](TDD_Teleporter-Network) | Gameplay mechanics of teleportation |
| **Tower stats for teleporter entities** | [TDD_Tower-Stats.md](TDD_Tower-Stats) | Entity-level teleporter attributes |
| **AI agent queries** | `PerceptionService.GetWorldTeleporters` | gRPC for AI agent route planning |

### Spatial Query RPCs (Extension)

```protobuf
// Add to PerceptionService
rpc GetWorldTeleporters(Empty) returns (repeated TeleporterLink);
rpc FindTeleporterRoute(FindRouteRequest) returns (TeleporterRoute);

message FindRouteRequest {
  int32 from_world_x = 1;
  int32 from_world_y = 2;
  int32 from_corridor_id = 3;
  int32 to_world_x = 4;
  int32 to_world_y = 5;
  int32 to_corridor_id = 6;
}

message TeleporterRoute {
  bool possible = 1;
  repeated TeleporterLink hops = 2;    // ordered list of teleporter jumps
  int32 total_cost = 3;
  string route_description = 4;        // "Teleport A → walk 3 screens → Teleport B"
}
```

### Example: AI Agent Planning a Teleporter Route

```
Designer: "Route the supply cart from stage5 storage to stage2 forge"

1. AI calls FindTeleporterRoute({
     from_corridor_id: 5, from_world_x: 220, from_world_y: 7,
     to_corridor_id: 2, to_world_x: -40, to_world_y: 5
   })
   → {
       possible: true,
       hops: [
         {origin: (220,7), dest: (-40,5), name: "Magma→Crystal Teleporter"}
       ],
       total_cost: 50,
       route_description: "Teleport from Magma Fissures (pad A) to Crystal Caverns (pad B)"
     }

2. AI calls BehaviorService.SetWaypoint({instance_id: cart_id, target_x: 220, target_y: 7})
   → cart moves to teleporter pad

3. Engine resolves teleport on contact
   → cart appears at (-40, 5) in Crystal Caverns

4. AI calls BehaviorService.SetWaypoint({instance_id: cart_id, target_x: -45, target_y: 5})
   → cart continues to forge
```

### Open Questions on World Teleporters

| # | Question | Options |
|---|----------|---------|
| **Q16** | Can a teleporter link be created dynamically at runtime? | A: Static only (editor-time) / B: Dynamic (event-triggered links) |
| **Q17** | Who pays teleporter cost — the entity or the player? | A: Entity's owner / B: The teleporter pad itself (consumes fuel) |
| **Q18** | Should AI agent teleporter queries show cost before committing? | A: Yes, route planning with cost / B: No, cost is resolved on teleport |

---

## Data Lifecycle: Editor → Static Map → JSONC Save → Auto-Save

A saved game consists of three tiers:

```
┌──────────────────────────────────────────────────────────────┐
│  EDITOR TIME (Designer)                                      │
│                                                              │
│  Creates: SQLite3 database containing:                       │
│  ├── Village definition + corridor definitions               │
│  ├── Screen palette (reusable side-scroll screen templates)  │
│  ├── Screen palette (reusable screen templates)              │
│  ├── All terrain, editor-placed entities (towers,            │
│  │   teleporter pads, waypoints, gates, switches)            │
│  └── GM config parameters                                    │
│                                                              │
│  Output: map_001.sqlite3 (committed to git)                  │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼ (loaded once at app start)
┌──────────────────────────────────────────────────────────────┐
│  RUNTIME (Game Engine)                                       │
│                                                              │
│  Reads: SQLite3 (read-only, never written by game)           │
│  ├── Static map — pre-authored terrain + editor entities     │
│  ├── Corridors are "gated" by progression flags              │
│  │   (e.g., corridor_desert.completed → unlock corridor_crystal) │
│  └── All corridors exist in DB, locked doors just hidden     │
│                                                              │
│  Reads/Writes: JSONC (auto-saved on transitions)             │
│  ├── completed_scenarios, unlocked_corridors                 │
│  ├── player_inventory, skill_points, ExP                     │
│  ├── player-deployed entity instances                        │
│  │   (position, type, HP, owner, state, modifiers)           │
│  ├── runtime modifiers and buffs (active, expiry)            │
│  └── needsRefresh / nextTurn schedule snapshots              │
│                                                              │
│  Memory-only (transient, rebuilt on load):                   │
│  ├── Projectile positions, animation interpolation           │
│  ├── Active routing queues (waypoint-follow, fork decisions)  │
│  └── Current frame state (lost on quit/crash)                │
└──────────────────────────────────────────────────────────────┘
```

| Data | Format | Created By | Persistence | Contents |
|------|--------|-----------|-------------|----------|
| **Map** (static world) | `.sqlite3` | **Editor** | Committed to git | Terrain, screens, scenarios, editor-placed entities, configs |
| **World state** (auto-save) | `.jsonc` | **Game on transition** | Per player, updated on scenario/screen transition | Player-deployed entities, progression flags, inventory, modifiers |
| **Transient** (memory) | — | **Game each frame** | Lost on exit | Projectiles, routing queue, anim interpolation |

### Auto-Save Triggers

The JSONC world state is written on:
1. **Scenario complete** — player clears the last screen of a scenario
2. **Scenario transition** — player moves from one scenario to another (e.g., Stage 5 → Stage 7)
3. **Corridor transition** — player enters/exits a corridor (village ↔ corridor boundary)
4. **Quit** — clean exit triggers auto-save
5. **Crash** — last good auto-save is used (data between last auto-save and crash is lost)

### What Persists vs What Respawns

| Entity | Persistence Model | On Scenario Restart |
|--------|-------------------|---------------------|
| Editor-placed tower | SQLite3 (static) | Always there |
| Player-deployed tower/mine | JSONC auto-save | Restored to exact position/HP/state |
| Enemy | JSONC auto-save (wave state) | Wave progress restored (defeated enemies stay dead) |
| Behavior-spawned mine | JSONC auto-save | Restored if active at save time |
| Projectile | Memory | Lost (re-fired by towers on load) |
| Animation interpolation | Memory | Reset (snaps to current state) |

---

## Spatial Query RPCs

These query RPCs live on **PerceptionService** and **MetaService** — available to any agent (human, AI, editor):

```protobuf
// PerceptionService — terrain queries
rpc GetCorridorInfo(CorridorRequest) returns (CorridorDefinition);
rpc GetScreenInfo(GetScreenRequest) returns (ScreenInstance);
rpc GetScreenRange(GetScreenRangeRequest) returns (repeated ScreenInstance);
rpc FindContiguousRun(FindRunRequest) returns (RunResult);
rpc GetTileAtWorldPos(WorldPosRequest) returns (TerrainTile);
rpc GetTilesInWorldRect(WorldRectRequest) returns (repeated TerrainRow);
rpc CheckClearance(ClearanceRequest) returns (ClearanceResult);

// PerceptionService — entity queries (autonomous game objects)
rpc GetEntitiesAtPosition(WorldPosRequest) returns (repeated EntityInstance);
rpc GetEntitiesInRange(RangeRequest) returns (EntityList);
rpc GetEntitiesByType(EntityTypeRequest) returns (repeated EntityInstance);
rpc GetEntitiesWithBehavior(BehaviorQuery) returns (repeated EntityInstance);
rpc FindNearestEntity(FindNearestRequest) returns (EntityInstance);

// MetaService extensions
rpc GetEntityDefDimensions(Empty) returns (repeated EntityDefDimension);
```

```protobuf
message CorridorRequest {
  string corridor_id = 1;
}

message GetScreenRequest {
  int32 corridor_id = 1;
  int32 screen_number = 2;
}

message GetScreenRangeRequest {
  int32 corridor_id = 1;
  int32 start_screen = 2;
  int32 end_screen = 3;
}

message FindRunRequest {
  int32 corridor_id = 1;
  int32 screen_number = 2;
  string terrain_type = 3;
  int32 min_width_tiles = 4;
  int32 world_tile_y = 5;
}

message RunResult {
  bool found = 1;
  int32 start_world_tile_x = 2;
  int32 end_world_tile_x = 3;
  int32 run_world_tile_y = 4;
  int32 width_tiles = 5;
}

message ClearanceRequest {
  int32 world_tile_x = 1;
  int32 world_tile_y = 2;
  int32 width_tiles = 3;
  int32 height_tiles = 4;
}

message ClearanceResult {
  bool clear = 1;
  string obstruction = 2;
}

message EntityDefDimension {
  string entity_type = 1;
  string category = 2;
  int32 width_tiles = 3;
  int32 height_tiles = 4;
  bool requires_ground = 5;
  bool requires_ceiling = 6;
  bool requires_floor = 7;
  bool requires_water = 8;
}

message WorldPosRequest {
  int32 world_tile_x = 1;
  int32 world_tile_y = 2;
}

message WorldRectRequest {
  int32 min_world_tile_x = 1;
  int32 max_world_tile_x = 2;
  int32 min_world_tile_y = 3;
  int32 max_world_tile_y = 4;
}

message RangeRequest {
  int32 center_world_tile_x = 1;
  int32 center_world_tile_y = 2;
  int32 radius_tiles = 3;   // axis-aligned box: [center±radius] in tile units
}

message RangeEntitiesResult {
  repeated EntityInstance entities = 1;
  int32 total_count = 2;     // total matching (may exceed returned batch)
}
```

---

## Coordinate Service

Entities store **world coordinates** only — no screen context. When you click an entity (or any world position) and need the screen it belongs to, these RPCs handle the conversion.

| RPC | Input → Output | Purpose |
|-----|---------------|---------|
| `WorldToScreen` | `WorldPosition` → `ScreenBreakdown` | World (x,y) → corridor + screen_number + local (x,y) |
| `ScreenToWorld` | `ScreenLocalPos` → `WorldPosition` | Reverse — screen-anchored pos back to world coordinates |
| `WorldRectToScreens` | `WorldRect` → `repeated ScreenRef` | World bounding box → all intersecting screens |
| `GetScreenBounds` | `ScreenRef` → `WorldRect` | Screen → its world bounding box in tile units |
| `GetAdjacentScreens` | `ScreenRef` → `AdjacentScreenMap` | Screen → N/S/E/W neighbors (null if none) |

```protobuf
service CoordinateService {
  rpc WorldToScreen(WorldPosition) returns (ScreenBreakdown);
  rpc ScreenToWorld(ScreenLocalPos) returns (WorldPosition);
  rpc WorldRectToScreens(WorldRect) returns (repeated ScreenRef);
  rpc GetScreenBounds(ScreenRef) returns (WorldRect);
  rpc GetAdjacentScreens(ScreenRef) returns (AdjacentScreenMap);
}

message WorldPosition    { int32 world_tile_x = 1; int32 world_tile_y = 2; }
message WorldRect        { int32 min_world_tile_x = 1; int32 max_world_tile_x = 2; int32 min_world_tile_y = 3; int32 max_world_tile_y = 4; }
message ScreenBreakdown  { int32 corridor_id = 1; int32 screen_number = 2; int32 local_tile_x = 3; int32 local_tile_y = 4; }
message ScreenLocalPos   { int32 corridor_id = 1; int32 screen_number = 2; int32 local_tile_x = 3; int32 local_tile_y = 4; }
message ScreenRef        { int32 corridor_id = 1; int32 screen_number = 2; }
message AdjacentScreenMap {
  optional ScreenRef north = 1;
  optional ScreenRef south = 2;
  optional ScreenRef west = 3;
  optional ScreenRef east = 4;
}
```

Clicking an entity:
```
EntityInstance { world_tile_x: 105, world_tile_y: 7 }
  → CoordinateService.WorldToScreen({ world_tile_x: 105, world_tile_y: 7 })
  → { corridor_id: 1, screen_number: 0, local_tile_x: 5, local_tile_y: 7 }
```

---

## Related Pages

- [TDD_Tiles.md](TDD_Tiles) — Tile grid, terrain types, surface/hazard/zone system, coordinate conventions, tile-level RPCs
- [TDD_Map-Village.md](TDD_Map-Village) — Isometric village definition, structures, village Edgeways
- [TDD_Agent-Action-Architecture.md](TDD_Agent-Action-Architecture) — Agent-action model, transport layer, all gRPC services
- [TDD_GM-Config.md](TDD_GM-Config) — Config parameter registry
- [TDD_Enum-Tables](TDD_Enum-Tables) — Enum lookup tables for terrain types, biomes, etc.
