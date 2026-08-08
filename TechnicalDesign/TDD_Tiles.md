# TDD: Tile Grid & Terrain

> The atomic grid unit of SSTD — world positions use **pixel coordinates** as the default continuous unit. Tile and screen coordinates are derived and used where grid-level queries are natural (spatial queries, buildable checks, range in tiles). This document defines the tile grid, terrain types, surface/hazard/zone systems, coordinate conventions, and the constraints that govern tile-level gameplay.
>
> **Tiles are immutable.** The `.screen.sqlite3` files are read-only terrain geometry. All runtime-mutable behavior is delegated to entities in the entity spatial index — bridge, destructible wall, spikes, and similar tile-affecting entities live among the regular entity layer. See [Tile-Affecting Entities](#tile-affecting-entities).
>
> See [TDD_Map-World.md](TDD_Map-World.md) for corridor and screen composition.
>
> **Data structure diagrams:** [Tile Data Structures (TDD_Tile-Data-Structures)](TDD_Tile-Data-Structures) — why three representations exist, data flow, sub-tile system rationale, class diagram across all layers.

---

## Hierarchy

```
World
└── Village hub (isometric, no tile grid)
└── Corridor (side-scrolling zone)
    ├── Screen (viewport-sized chunk, 60×33 tiles)
    │   ├── Tile (immutable atomic unit)
    │   │   ├── terrain_type (ground, wall, air...)
    │   │   ├── elevation_tiles (height offset)
    │   │   ├── is_walkable / is_buildable
    │   │   ├── surface (normal, ice, mud...)
    │   │   ├── hazard (none, lava...)
    │   │   └── zone (normal, no_build, safe...)
    │   └── Entity layer (towers, enemies, waypoints...)
    │       └── Tile-affecting entities (bridge, wall, spikes...)
    └── Screen+1
```

---

## Grid Dimensions

Every screen has a uniform tile grid defined by [GM Config](TDD_GM-Config.md) constants:

| Config Key | Default | Description |
|---|---|---|
| `grid.max_tiles_per_screen_x` | 60 | Width of every screen in tiles (1920 ÷ 32) |
| `grid.max_tiles_per_screen_y` | 33 | Height of every screen in tiles (1056px, 24px for UI) |
| `grid.tile_width_in_pixels` | 32 | Pixel width of one tile (power of 2) |
| `grid.tile_height_in_pixels` | 32 | Pixel height of one tile (power of 2) |
| `maxViewPortPixelsX` | 1920 | Render buffer width in pixels |
| `maxViewPortPixelsY` | 1080 | Render buffer height in pixels |

**Render buffer** is independent of screen tile dimensions — a screen may be partially visible within the viewport. Conversion: `pixels = tiles × grid.tile_width_in_pixels`.

> **Tile size change:** The grid was increased from 30×16 (64×64 px tiles) to **60×33 (32×32 px tiles)** to match 1920×1080 resolution with minimal UI border. See [TDD_Tile-Art](TDD_Tile-Art) for the pixel art pipeline migration.

---

## Coordinate System

### Screen-Local Coordinates

Origin **(0,0) is top-left**, Y increases downward (row-major array convention):

```
  X →  0   1   2   ...  29
Y     ┌───┬───┬───┬       ───┐
0     │   │   │   │           │
      ├───┼───┼───┤           │
1     │   │   │   │           │ 16 tiles
      ├───┼───┼───┤           │
...   │   │   │   │           │
      ├───┼───┼───┤         ──┘
15    │   │   │   │
      └───┴───┴───┘
        30 tiles
```

Range: `local_tile_x: 0..grid.max_tiles_per_screen_x-1`, `local_tile_y: 0..grid.max_tiles_per_screen_y-1`.

### World Tile Coordinates

Grid-level positions. Explicitly suffixed with `_tile` to distinguish from pixel coordinates.

**Conversion Formula:**
```
world_tile_x = screen_id × grid.max_tiles_per_screen_x + local_tile_x
world_tile_y = screen_id_y × grid.max_tiles_per_screen_y + local_tile_y
```

**Derived:**
```
screen_id    = floor(world_tile_x / grid.max_tiles_per_screen_x)
local_tile_x = world_tile_x % grid.max_tiles_per_screen_x
local_tile_y = world_tile_y % grid.max_tiles_per_screen_y
```

`screen_id` is 0-based within a corridor. `local_tile_x/y` are 0-indexed within the screen grid.

### Pixel Coordinates (Continuous Position)

Entity positions are stored in **continuous pixel units** for smooth movement, not snapped to the tile grid. Tile coordinates are derived from pixel coordinates via conversion. A ballista moving at 640 pps covers one tile (32 px) in 0.05s.

```
world_pixel_x = world_tile_x × grid.tile_width_in_pixels + world_pixel_offset_x
world_pixel_y = world_tile_y × grid.tile_height_in_pixels + world_pixel_offset_y
```

Where `world_pixel_offset_x` and `world_pixel_offset_y` are the sub-tile offset within the tile (0..31 px).

**Conversion formulas:**

```
// Tile from pixel (floor — which tile is this pixel inside?)
world_tile_x = floor(world_pixel_x / grid.tile_width_in_pixels)
world_tile_y = floor(world_pixel_y / grid.tile_height_in_pixels)

// Sub-tile offset
world_pixel_offset_x = world_pixel_x % grid.tile_width_in_pixels
world_pixel_offset_y = world_pixel_y % grid.tile_height_in_pixels
```

Origin **(0, 0) is top-left** of the world grid, matching the screen-local coordinate convention. Y increases downward.

### Coordinate Units

| Quantity | Unit | Example |
|---|---|---|
| `world_tile_x`, `world_tile_y` | tiles | `world_tile_x: 105` = tile column 105 |
| `world_pixel_x`, `world_pixel_y` | pixels | `world_pixel_x: 3360` = 105 tiles × 32 px |
| `world_pixel_offset_x`, `world_pixel_offset_y` | pixels (0..31) | `world_pixel_offset_x: 10` = 10 px into tile |
| Range / radius | tiles | `range: 5` = 5 tiles from center |
| Rect (min/max) | tiles | `min_world_tile_x: 100, max_world_tile_x: 119` = 20-tile-wide band |
| Area queries | tile-aligned rect | Always axis-aligned bounding box (AABB), never circle |
| `local_tile_x`, `local_tile_y` | tiles (0..max-1) | `local_tile_x: 5` = 5th tile within that screen |
| Entity velocity | pixels/sec (pps) | `speed_pps: 640` = 640 pixels per second (20 tiles/sec) |

---

## Time Scale & Tick Conversion

All timing and velocity values are authored in **per-second** units to remain human-readable and tooling-friendly. A global `time_scale` multiplier (default `1.0`) is applied at entity load to convert to per-tick engine values. This enables fast-forward (2×, 4×, etc.) uniformly across all systems.

### Conversion

```
speed_per_tick     = speed_pps × time_scale / tick_rate
cooldown_per_tick  = cooldown_seconds × tick_rate / time_scale
duration_per_tick  = duration_seconds × tick_rate / time_scale
animation_frame    = animation_fps × time_scale    // auto-scaled
```

At `time_scale = 2.0`:
- Entities move 2× faster
- Animations play 2× faster
- Cooldowns expire 2× faster
- DOT ticks deal damage 2× as often

Everything stays in sync — no per-system special-casing.

### Config Storage

| Field | Unit | Example |
|---|---|---|
| `speed_pps` | pixels/sec | `speed_pps: 640` |
| `cooldown_seconds` | seconds | `cooldown_seconds: 2.0` |
| `duration_seconds` | seconds | `duration_seconds: 15.0` |
| `time_scale` | multiplier | `time_scale: 1.0` (in GM Config) |

The engine stores `tick_rate` as a global constant (default 60 ticks/sec). Velocity, cooldown, and duration values undergo the conversion above once at entity or action load — zero runtime overhead per tick.

---

## Field Name Convention

Positional fields encode their coordinate system and unit directly in the name:

| Pattern | Meaning |
|---|---|
| `world_tile_x`, `world_tile_y` | World tile coordinate |
| `world_pixel_x`, `world_pixel_y` | World pixel coordinate (continuous position) |
| `world_pixel_offset_x`, `world_pixel_offset_y` | Sub-tile pixel offset (0..31) |
| `local_tile_x`, `local_tile_y` | Screen-local tile coordinate |
| `*_tiles` (e.g. `radius_tiles`, `width_tiles`) | Measurement in tile units |
| `*_pps` (e.g. `speed_pps`, `velocity_pps`) | Velocity in pixels per second |
| `*_px` (e.g. `offset_px`, `width_px`) | Measurement in pixels (distance, size) |
| `min_world_tile_x`, `max_world_tile_x` | World-tile-coordinate bounds |

---

## TerrainTile Schema

**Read-only.** The `tiles` table in `.screen.sqlite3` template files is authored once at design time and never modified at runtime. All dynamic behavior is delegated to entities in the entity spatial index.

```sql
CREATE TABLE tiles (
    x                       INTEGER NOT NULL,
    y                       INTEGER NOT NULL,
    terrain_type            TEXT NOT NULL REFERENCES terrain_types(key),
    elevation_tiles         INTEGER NOT NULL DEFAULT 0,
    is_walkable             BOOLEAN NOT NULL DEFAULT 0,
    is_buildable            BOOLEAN NOT NULL DEFAULT 0,
    surface                 TEXT NOT NULL DEFAULT 'normal' REFERENCES surface_types(key),
    hazard                  TEXT NOT NULL DEFAULT 'none' REFERENCES hazard_types(key),
    sub_tile_mask           INTEGER NOT NULL DEFAULT 15,  -- 4-bit: TL(0) TR(1) BL(2) BR(3), 0xF=all solid
    hazard_damage_per_tick  INTEGER NOT NULL DEFAULT 0,   -- damage per tick applied to entities on this tile
    flip_x                  BOOLEAN NOT NULL DEFAULT 0,   -- render mirror horizontal
    flip_y                  BOOLEAN NOT NULL DEFAULT 0,   -- render mirror vertical
    zone                    TEXT NOT NULL DEFAULT 'normal' REFERENCES zone_types(key),
    zone_rules              TEXT,
    PRIMARY KEY (x, y)
);
```

**Schema notes:**
- **Immutable** — written at design time, never updated at runtime. No `INSERT`, `UPDATE`, or `DELETE` in game code.
- **Pure geometry** — terrain tiles + edge profiles only. No runtime state.
- **Dimensions implicit** — grid is always `grid.max_tiles_per_screen_x` × `grid.max_tiles_per_screen_y`.
- **Enum values use TEXT keys** — file independence. Validation against lookup tables at editor time.
- **`elevation_tiles` per tile** — hills, ramps, and multi-depth paths expressed as per-tile height offsets.
- **`sub_tile_mask`** — 4-bit collision mask for 2×2 sub-tile grid (32×32 each within a 64×64 cell). See [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution).
- **`hazard_damage_per_tick`** — damage applied each tick an entity occupies this tile. Set per `terrain_type` at authoring time; overridable per-tile for special maps.
- **`flip_x` / `flip_y`** — render-time horizontal/vertical mirror. Keeps canonical art while enabling reuse (e.g., one cliff tile = left + right cliff via flip_x; a ground tile mirrored vertically serves as a dungeon ceiling). **`sub_tile_mask` flips with the tile** — a left-cliff mask (`0x5`) under `flip_x` becomes a right-cliff mask (`0xA`). The mask is stored in canonical orientation; flipping is applied logically at the query point (see [TDD_Tile-Sub-Tile-Resolution: Flip + Sub-Tile Mask Interaction](TDD_Tile-Sub-Tile-Resolution#54-flip--sub-tile-mask-interaction)).
- **`z_depth`** — render layer offset. `0` = ground (default), `-1` = background (decorative, no collision, entities pass in front), `+1` = foreground (overlay, no collision). Non-zero z_depth forces `is_walkable = false` and `is_buildable = false` at runtime — entities cannot path through background tiles and projectiles pass over them. See [TDD_Tile-Sub-Tile-Resolution §8.4](TDD_Tile-Sub-Tile-Resolution#84-z-depth-rendering).
- **`entity_occupier_id`** — runtime-only field from the entity spatial index, not stored in the template.

---

## Tile Classes

**Removed.** The `tile_class` discriminator (`standard` / `destructible`) no longer exists on the tile schema. Destructible behavior is now a tile-affecting entity — a `destructible_wall` or `trap_door` entity in the spatial index manages its own HP, state, and destruction effects.

---

## Terrain Types

Defines the physical material of a tile — **immutable geometry only**. Surface-level effects (spikes, conveyor, tarpit) and dynamic terrain (bridge, destructible walls) are now tile-affecting entities.

| Key | Walkable | Buildable | Notes |
|---|---|---|---|
| `ground` | Yes | Yes | Solid surface, base terrain |
| `wall` | No | No | Impassable vertical barrier |
| `air` | No | No | Empty space |
| `water` | Partial | No | Liquid, slow movement, non-buildable |
| `lava` | No | No | Lethal liquid — damage each tick (inherent hazard) |

**Removed from terrain enum** (became tile-affecting entities): `spikes`, `bridge`, `tarpit`, `conveyor`, `ice`.

Full enum DDL in [TDD_Enum-Tables](TDD_Enum-Tables#terrain-types).

---

## Surface Types

Immutable sub-qualifier that modifies movement physics. Applied on top of the terrain type at design time:

| Key | Speed Modifier | Description |
|---|---|---|
| `normal` | 1.0× | Standard terrain |
| `ice` | 1.2× | Low friction — entities slide |
| `mud` | 0.5× | Heavy movement penalty |

**`conveyor_left` / `conveyor_right`** removed — forced movement is now a tile-affecting entity.

Full enum DDL in [TDD_Enum-Tables](TDD_Enum-Tables#surface-types).

---

## Hazard System

Tile-level damage effects. Only **lava** remains as an inherent tile hazard (part of the immutable terrain). All other hazard types are applied by tile-affecting entities (e.g., a `spikes` entity applies contact damage; a `trap_door` in open state applies `pit`).

| Key | Source | Behavior |
|---|---|---|
| `none` | — | No hazard |
| `lava` | Tile (immutable) | Burning damage each tick — inherent to `terrain_type = lava` |

**Removed from tile hazard enum** (moved to tile-affecting entities): `spikes`, `poison`, `void`, `pit`.

Full enum DDL in [TDD_Enum-Tables](TDD_Enum-Tables#hazard-types).

---

## Tile-Affecting Entities

Certain entities modify the effective properties of the tile they occupy. These are regular entities in the entity spatial index — no separate overlay layer, no dedicated HashMap. The tile provides base terrain; entities override or augment it through their entity definitions.

### Entity Types

| Entity | Target Terrain | Effect | Destruction |
|---|---|---|---|
| `bridge` | `air`, `water` | Makes tile walkable and buildable. Creates a passable surface over gaps. | Destroyed → reverts to underlying terrain. |
| `destructible_wall` | `air`, `wall` | Blocks passage. Has HP. Not buildable. | HP reaches 0 → removed (path opens). |
| `trap_door` | `ground` | State machine: **closed** = walkable, **open** = pit hazard, **broken** = permanently open. | Toggled by pressure plate, switch, or timer. |
| `spikes` | `ground` | Adds contact-damage hazard to the tile. Retractable variant toggles hazard on/off. | Destroyed → hazard removed. |
| `conveyor` | `ground` | Applies forced-movement direction and speed override. | Destroyed → movement reverts. |
| `tarpit` | `ground` | Applies movement speed penalty while active. | Destroyed → penalty removed. |
| `ice_patch` | `ground` | Overrides tile surface to `ice`. | Melts/destroyed → surface reverts. |

These entity types are **not stackable with towers or other immobile objects** on the same tile during Phase 1. A bridge tile cannot also hold a tower. See [Entity Occupation Rules](#entity-occupation-rules).

### Resolution Order

A tile's effective runtime state is resolved as:

```
1. Base terrain properties     — terrain_type, elevation, is_walkable, is_buildable, surface, hazard
2. Zone modifiers               — no_build overrides buildable, safe_zone overrides hazard
3. Tile-affecting entities      — bridge overrides walkable, spikes adds hazard, conveyor sets speed
4. Runtime entity occupiers     — tower blocks buildable, transport blocks pathing
```

Each step reads the output of the previous step and may override specific properties.

### Lifecycle

- **Authoring** — tile-affecting entities are placed in the editor and stored as `placed_entities`.
- **Load** — reconstructed from entity instance data (auto-save JSONC).
- **Runtime** — entities are created, destroyed, or toggled through the entity system. No separate overlay data structure.
- **Persistence** — state is part of the entity instance data in auto-save. The `.screen.sqlite3` template is never modified.

---

## Zones

Region-level gameplay modifiers that override specific rules for a tile area:

| Key | Effect |
|---|---|
| `normal` | No special rules |
| `no_build` | Towers and traps cannot be placed |
| `safe_zone` | Entity invulnerable while in zone |
| `spawn_zone` | Enemy spawn area — outside player build range |
| `pvp_zone` | Player-vs-player enabled |

Zones can carry additional `zone_rules` as JSONC for game-mode-specific overrides.

---

## Elevation & Slopes

**Per-tile elevation**: Each tile has an `elevation_tiles` height offset (integer, default 0). Floor and ceiling heights are also tracked per screen.

**Slope standard**: All elevation changes use a **30° gradient** — 1 tile rise per ~1.73 tiles horizontal. This is the only supported slope angle; steeper grades are represented as walls or steps.

**Stitching constraint**: Connecting screens must have matching `elevation_floor_tiles` and `elevation_ceiling_tiles` along shared edges.

---

## Edgeway Tiles

Tiles along the shared edge between two adjacent screens. **Key rule: Edgeway tiles are regular tiles.**

- Buildable, pathable, range queries cross screen boundaries naturally
- No portal, no trigger volume, no special-case collision logic
- World coordinates are continuous across edgeways — an entity does not "teleport" between screens

---

## Stitching & Tiles

When two screens connect, the edge tiles are validated for compatibility:

| Rule | Description |
|---|---|
| Elevation | Matching `elevation_floor_tiles` and `elevation_ceiling_tiles` |
| Terrain | Mirror-match across the edge (wall↔wall, ground↔ground) |
| Continuity | Walkable edge tiles must connect to walkable tiles on adjacent screen |
| Length | Both edges must have the same tile count (uniform dimensions guarantee this) |

---

## Constraints & Rules

1. **Every tower occupies exactly 1 tile** — hard constraint, no multi-tile expansion. All types, all upgrade levels.
2. **No two waypoints may occupy the same tile** — exception: teleporter pad + waypoint can share.
3. **Buildable** — `is_buildable = 1` required for tower/trap placement. Overridable by tile-affecting entity (bridge makes air buildable) or zone (no_build blocks placement).
4. **Walkable** — `is_walkable = 1` required for entity pathing. Overridable by tile-affecting entity (bridge makes air walkable) or zone.
5. **Edge-to-edge path** — every screen must have at least one continuous walkable path from west to east edge. Tile-affecting entities are considered — a bridge counts as walkable, a destructible_wall counts as blocked until destroyed.
6. **Stranded transports block the tile** — immobile vehicles count as occupiers.
7. **Zone overrides** — `no_build` zones block placement; `safe_zone` grants invulnerability.
8. **Entity occupation rules** — not all entities can share a tile. See below.
9. **Resolution order** — effective tile state is computed as: base terrain → zone → tile-affecting entity → occupier. See [Resolution Order](#resolution-order).

### Entity Occupation Rules

| Rule | Description |
|---|---|
| **No tower on destructible** | Towers and immobile objects cannot be placed on tiles occupied by a tile-affecting entity (bridge, destructible_wall, spikes, etc.). |
| **Stackable by type** | Some entity types can share a tile based on height — e.g., a 1.5-tile tower and a ground-level teleporter in front of it do not conflict. |
| **No double tower** | Two towers on the same tile is always illegal. |
| **Stacking defined per entity def** | Whether an entity is stackable with others is a property of its entity definition, not a global rule. |

**No adjacency restrictions** — there are no constraints on which terrain types may neighbor each other within a screen. Any terrain can be placed next to any other terrain. `water-ground-water` (island) and `water-lava-water` are both legal arrangements. Visual plausibility is left to the designer; gameplay validation only enforces the edge-to-edge walkable path requirement and stitching compatibility at screen boundaries.

---

## Spatial Queries (Tile RPCs)

These gRPC queries (via [Coordinate Service](TDD_Map-World#coordinate-service) / [PerceptionService](TDD_Agent-Action-Architecture#3-perceptionservice)) operate at the tile level:

| RPC | Input | Output |
|---|---|---|
| `GetTileAtWorldPos` | `(world_tile_x, world_tile_y)` | `TerrainTile` at that position |
| `GetTilesInWorldRect` | `(min_world_tile_x, min_world_tile_y, max_world_tile_x, max_world_tile_y)` | List of `TerrainTile` in the AABB |
| `CheckClearance` | `(world_tile_x, world_tile_y, width_tiles, height_tiles)` | Whether the rectangle is free of blockers |
| `FindContiguousRun` | `(start_tile_x, start_tile_y, min_width_tiles, direction)` | Longest contiguous run of walkable tiles |
| `WorldToScreen` | `(world_tile_x, world_tile_y)` | `(screen_id, local_tile_x, local_tile_y)` |
| `ScreenToWorld` | `(screen_id, local_tile_x, local_tile_y)` | `(world_tile_x, world_tile_y)` |
| `WorldRectToScreens` | `(min_world_tile_x, min_world_tile_y, max_world_tile_x, max_world_tile_y)` | List of screens intersected by the rect |
| `GetEntityDefDimensions` | `entity_def_id` | `(width_tiles, height_tiles)` of entity footprint |
| `PixelToTile` | `(world_pixel_x, world_pixel_y)` | `(world_tile_x, world_tile_y, world_pixel_offset_x, world_pixel_offset_y)` |
| `TileToPixelCenter` | `(world_tile_x, world_tile_y)` | `(world_pixel_x, world_pixel_y)` tile center |
| `TileRectToPixelRect` | `(min_world_tile_x, min_world_tile_y, max_world_tile_x, max_world_tile_y)` | `(min_px, min_py, max_px, max_py)` |

---

## Related Pages

- [Corridor & Screen Structure](TDD_Map-World.md) — where tiles live in the spatial hierarchy
- [Enum & Lookup Tables](TDD_Enum-Tables) — terrain_types, surface_types, hazard_types, zone_types DDL
- [GM Config](TDD_GM-Config.md) — tile grid dimension constants
- [Entity Instance System](TDD_Entity-Instance-System.md) — entity position in tile coordinates, spatial index
- [Agent-Action Architecture](TDD_Agent-Action-Architecture.md) — tile-level gRPC queries (PerceptionService)
- [Trap System](TDD_Trap-System.md) — trap detection radii in tile units
- [Waypoint System](TDD_Waypoint-System.md) — tile constraint (no two waypoints per tile)
- [Terminology](../Terminology.md) — canonical tile term definitions
