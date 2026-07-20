# TDD: Tile Grid & Terrain

> The atomic grid unit of SSTD — all world positions, distances, areas, and ranges are measured in tiles. This document defines the tile grid, terrain types, surface/hazard/zone systems, entity overlays, coordinate conventions, and the constraints that govern tile-level gameplay.
>
> **Tiles are immutable.** The `.screen.sqlite3` files are read-only terrain geometry. All runtime-mutable behavior is delegated to **entity overlays** — `stationary` entities that sit on tiles and modify their effective properties. See [Entity Overlays](#entity-overlays).
>
> See [TDD_Map-World.md](TDD_Map-World.md) for corridor and screen composition. The tile is the bottom layer of the hierarchy: `Corridor → Screen → Tile → Overlay`.

---

## Hierarchy

```
World
└── Village hub (isometric, no tile grid)
└── Corridor (side-scrolling zone)
    ├── Screen (viewport-sized chunk, 30×16 tiles)
    │   ├── Tile (immutable atomic unit)
    │   │   ├── terrain_type (ground, wall, air...)
    │   │   ├── elevation_tiles (height offset)
    │   │   ├── is_walkable / is_buildable
    │   │   ├── surface (normal, ice, mud...)
    │   │   ├── hazard (none, lava...)
    │   │   └── zone (normal, no_build, safe...)
    │   ├── Overlay layer (runtime HashMap, sparse)
    │   │   ├── bridge (walkable over air/water)
    │   │   ├── destructible_wall (blocking, has HP)
    │   │   ├── trap_door (toggle pit)
    │   │   ├── spikes (hazard on ground)
    │   │   ├── conveyor (forced movement)
    │   │   ├── tarpit (slow zone)
    │   │   └── ice_patch (surface override)
    │   └── Entity layer (towers, enemies, waypoints...)
    └── Screen+1
```

---

## Grid Dimensions

Every screen has a uniform tile grid defined by [GM Config](TDD_GM-Config.md) constants:

| Config Key | Default | Description |
|---|---|---|
| `maxTilesPerScreenX` | 30 | Width of every screen in tiles (1920 ÷ 64) |
| `maxTilesPerScreenY` | 16 | Height of every screen in tiles (1024px, 56px for UI) |
| `tileWidthInPixels` | 64 | Pixel width of one tile (power of 2) |
| `tileHeightInPixels` | 64 | Pixel height of one tile (power of 2) |
| `maxViewPortPixelsX` | 1920 | Render buffer width in pixels |
| `maxViewPortPixelsY` | 1080 | Render buffer height in pixels |

**Render buffer** is independent of screen tile dimensions — a screen may be partially visible within the viewport. Conversion: `pixels = tiles × tileWidthInPixels`.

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

Range: `local_x: 0..maxTilesPerScreenX-1`, `local_y: 0..maxTilesPerScreenY-1`.

### World Coordinates

Continuous across all screens and corridors. Unambiguous — an entity at `world_x: 105` is always tile column 105, regardless of which screen it currently occupies.

**Conversion Formula:**
```
world_x = screen_x × maxTilesPerScreenX + local_x
world_y = screen_y × maxTilesPerScreenY + local_y
```

**Derived:**
```
screen_x = floor(world_x / maxTilesPerScreenX)
local_x  = world_x % maxTilesPerScreenX
```

Screen numbers are 0-based within a corridor.

### Coordinate Units

All measurements are in **tile units** — no pixels or meters at the gameplay layer.

| Quantity | Unit | Example |
|---|---|---|
| `world_x`, `world_y` | tiles | `world_x: 105` = tile column 105 |
| Range / radius | tiles | `range: 5` = 5 tiles from center |
| Rect (min/max) | tiles | `min_world_x: 100, max_world_x: 119` = 20-tile-wide band |
| Area queries | tile-aligned rect | Always axis-aligned bounding box (AABB), never circle |
| `local_x`, `local_y` | tiles (0..max-1) | `local_x: 5` = 5th tile within that screen |

Pixel conversion happens at render time only.

---

## Field Name Convention

Positional fields encode their coordinate system and unit directly in the name:

| Pattern | Meaning |
|---|---|
| `world_x`, `world_y` | World tile coordinate |
| `local_tile_x`, `local_tile_y` | Screen-local tile coordinate |
| `*_tiles` (e.g. `radius_tiles`, `width_tiles`) | Measurement in tile units |
| `min_world_x`, `max_world_x` | World-coordinate bounds |

---

## TerrainTile Schema

**Read-only.** The `tiles` table in `.screen.sqlite3` template files is authored once at design time and never modified at runtime. All dynamic behavior is delegated to [entity overlays](#entity-overlays).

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
    zone                    TEXT NOT NULL DEFAULT 'normal' REFERENCES zone_types(key),
    zone_rules              TEXT,
    PRIMARY KEY (x, y)
);
```

**Schema notes:**
- **Immutable** — written at design time, never updated at runtime. No `INSERT`, `UPDATE`, or `DELETE` in game code.
- **Pure geometry** — terrain tiles + edge profiles only. No entities, no stage data, no HP, no destruction effects.
- **Dimensions implicit** — grid is always `maxTilesPerScreenX` × `maxTilesPerScreenY`.
- **Enum values use TEXT keys** — file independence. Validation against lookup tables at editor time.
- **`elevation_tiles` per tile** — hills, ramps, and multi-depth paths expressed as per-tile height offsets.
- **`movement_speed_multiplier`** removed — moved to overlay entity definitions.
- **`tile_class` / `damageable_hp` / `on_destroy`** removed — `destructible` is now an overlay entity type.
- **`hazard_damage_per_tick` / `hazard_effect`** removed — damage parameters live on overlay entity defs.
- **`entity_occupier_id`** — runtime-only field from the entity spatial index, not stored in the template.

---

## Tile Classes

**Removed.** The `tile_class` discriminator (`standard` / `destructible`) no longer exists on the tile schema. Destructible behavior is now an [entity overlay](#entity-overlays) — a `destructible_wall` or `trap_door` entity sits on the tile and manages its own HP, state, and destruction effects.

---

## Terrain Types

Defines the physical material of a tile — **immutable geometry only**. Surface-level effects (spikes, conveyor, tarpit) and dynamic terrain (bridge, destructible walls) are now [entity overlays](#entity-overlays).

| Key | Walkable | Buildable | Notes |
|---|---|---|---|
| `ground` | Yes | Yes | Solid surface, base terrain |
| `wall` | No | No | Impassable vertical barrier |
| `air` | No | No | Empty space |
| `water` | Partial | No | Liquid, slow movement, non-buildable |
| `lava` | No | No | Lethal liquid — damage each tick (inherent hazard) |

**Removed from terrain enum** (moved to overlays):

| Former Terrain | Overlay Entity | Rationale |
|---|---|---|
| `spikes` | `spikes` overlay | HP/damage state changes at runtime |
| `bridge` | `bridge` overlay | Can be destroyed, walkability changes |
| `tarpit` | `tarpit` overlay | Speed modifier is a dynamic effect |
| `conveyor` | `conveyor` overlay | Direction/activation toggles |
| `ice` | `ice_patch` overlay | Surface modifier placed on ground |

Full enum DDL in [TDD_Enum-Tables.md](TDD_Enum-Tables.md#terrain-types).

---

## Surface Types

Immutable sub-qualifier that modifies movement physics. Applied on top of the terrain type at design time:

| Key | Speed Modifier | Description |
|---|---|---|
| `normal` | 1.0× | Standard terrain |
| `ice` | 1.2× | Low friction — entities slide |
| `mud` | 0.5× | Heavy movement penalty |

**`conveyor_left` / `conveyor_right`** removed — forced movement is now a [conveyor overlay entity](#entity-overlays).

Full enum DDL in [TDD_Enum-Tables.md](TDD_Enum-Tables.md#surface-types).

---

## Hazard System

Tile-level damage effects. Only **lava** remains as an inherent tile hazard (part of the immutable terrain). All other hazard types are now applied via [entity overlays](#entity-overlays) (e.g., a `spikes` overlay applies contact damage; a `trap_door` in open state applies `pit`).

| Key | Source | Behavior |
|---|---|---|
| `none` | — | No hazard |
| `lava` | Tile (immutable) | Burning damage each tick — inherent to `terrain_type = lava` |

**Removed from tile hazard enum** (moved to overlays): `spikes`, `poison`, `void`, `pit`.

Full enum DDL in [TDD_Enum-Tables.md](TDD_Enum-Tables.md#hazard-types).

---

## Entity Overlays

Runtime-mutable entities that sit on top of tiles and modify their effective properties. Tiles are immutable; overlays are where change happens.

### Data Structure

```rust
/// Sparse runtime collection. Only tiles with active overlays have entries.
runtime_overlays: HashMap<(world_x, world_y), Vec<EntityId>>
```

- **`(world_x, world_y)`** — tile position in world coordinates.
- **`Vec<EntityId>`** — ordered list of overlay entities on this tile. Resolution follows insertion order or entity type priority (see [Resolution Order](#resolution-order)).
- **Sparse** — no entry means no overlay. Empty tile ↔ no allocation.
- **Auto-cleanup** — when the last entity in the vector is removed (destroyed, deactivated, moved), the entry is deleted from the map. No stale `[]` values.
- **Runtime only** — not stored in `.screen.sqlite3`. Reconstructed from entity instance data on load (auto-save JSONC).

### Overlay Entity Types

All overlay entities are `stationary` class, `tile_overlay` subtype. They always occupy exactly 1 tile.

| Entity | Target Terrain | Effect | Destruction |
|---|---|---|---|
| `bridge` | `air`, `water` | Overrides `is_walkable = true`, `is_buildable = true`. Creates a passable surface over gaps. | Destroyed → reverts to underlying terrain (gap reopens). |
| `destructible_wall` | `air`, `wall` | Overrides `is_walkable = false`, `is_buildable = false`. Blocks passage. Has HP. | HP reaches 0 → removed (path opens). |
| `trap_door` | `ground` | State machine: **closed** = walkable normal, **open** = applies `pit` hazard (entities fall through), **broken** = permanently open. | Toggled by pressure plate, switch, or timer. No HP-based destruction. |
| `spikes` | `ground` | Overrides `is_walkable = true` + adds `hazard = spikes` with contact damage. Retractable variant: state machine toggles hazard on/off. | Destroyed → removed, ground reverts to safe. |
| `conveyor` | `ground` | Applies forced-movement direction (`left` / `right`) and speed override over the tile. Can be toggled on/off. | Destroyed → conveyor stops, tile reverts to normal movement. |
| `tarpit` | `ground` | Applies `movement_speed_multiplier = 0.5` while active. Visual: tar surface overlay. | Destroyed → speed penalty removed. |
| `ice_patch` | `ground` | Overrides tile `surface` to `ice` (reduced friction). Player-placed or environmental. | Melts/destroyed → surface reverts to tile's base surface. |

### Multiple Overlays Per Tile

A tile may have more than one overlay simultaneously. Resolution is by entity type priority (highest wins for each property):

| Priority | Entity Type | Overrides |
|---|---|---|
| 1 (highest) | `trap_door` (open) | walkability, hazard |
| 2 | `destructible_wall` | walkability |
| 3 | `bridge` | walkability, buildability |
| 4 | `conveyor` | movement direction, speed |
| 5 | `tarpit` | movement speed |
| 6 | `ice_patch` | surface type |
| 7 (lowest) | `spikes` | hazard |

Conflicting overlays of the same type on the same tile are prevented by editor validation.

### Resolution Order

When querying a tile's effective state at runtime:

```
1. Base terrain properties     — terrain_type, elevation, is_walkable, is_buildable, surface, hazard (immutable)
2. Zone modifiers               — no_build overrides is_buildable, safe_zone overrides hazard
3. Entity overlay modifiers     — bridge overrides walkable, spikes adds hazard, conveyor sets speed
4. Runtime entity occupiers     — tower blocks buildable, transport blocks pathing
```

Each step reads the output of the previous step and may override specific properties.

### Lifecycle

- **Authoring** — overlays are placed in the editor and stored as `placed_entities` on the screen instance.
- **Load** — `runtime_overlays` is reconstructed from entity instance data (auto-save JSONC). Only tiles with active overlays get entries.
- **Runtime** — entities are added/removed from `runtime_overlays` as they are created, destroyed, or toggled. HashMap handles the sparse storage.
- **Persistence** — overlay state is part of the entity instance data in auto-save. The `.screen.sqlite3` template is never modified.

### Spatial Queries

Overlay-aware RPCs (extensions to [Coordinate Service](TDD_Map-World.md#coordinate-service)):

| RPC | Input | Output |
|---|---|---|
| `GetOverlaysAtTile` | `(world_x, world_y)` | `Vec<EntityId>` of overlays at that tile |
| `GetEffectiveTileState` | `(world_x, world_y)` | Resolved state after overlay + zone + occupier |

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
3. **Buildable** — `is_buildable = 1` required for tower/trap placement. Overridable by overlay (bridge makes air buildable) or zone (no_build blocks placement).
4. **Walkable** — `is_walkable = 1` required for entity pathing. Overridable by overlay (bridge makes air walkable) or zone.
5. **Edge-to-edge path** — every screen must have at least one continuous walkable path from west to east edge. Overlays (bridge, destructible_wall) are considered — a bridge counts as walkable, a destructible_wall counts as blocked until destroyed.
6. **Stranded transports block the tile** — immobile vehicles count as occupiers.
7. **Zone overrides** — `no_build` zones block placement; `safe_zone` grants invulnerability.
8. **Overlay resolution** — effective tile state is computed as: base terrain → zone → overlay → occupier. See [Resolution Order](#resolution-order).

**No adjacency restrictions** — there are no constraints on which terrain types may neighbor each other within a screen. Any terrain can be placed next to any other terrain. `water-ground-water` (island) and `water-lava-water` are both legal arrangements. Visual plausibility is left to the designer; gameplay validation only enforces the edge-to-edge walkable path requirement and stitching compatibility at screen boundaries.

---

## Spatial Queries (Tile RPCs)

These gRPC queries (via [Coordinate Service](TDD_Map-World.md#coordinate-service) / [PerceptionService](TDD_Agent-Action-Architecture.md#3-perceptionservice)) operate at the tile level:

| RPC | Input | Output |
|---|---|---|
| `GetTileAtWorldPos` | `(world_x, world_y)` | `TerrainTile` at that position |
| `GetTilesInWorldRect` | `(min_world_x, min_world_y, max_world_x, max_world_y)` | List of `TerrainTile` in the AABB |
| `CheckClearance` | `(world_x, world_y, width_tiles, height_tiles)` | Whether the rectangle is free of blockers |
| `FindContiguousRun` | `(start_x, start_y, min_width_tiles, direction)` | Longest contiguous run of walkable tiles |
| `WorldToScreen` | `(world_x, world_y)` | `(screen_id, local_x, local_y)` |
| `ScreenToWorld` | `(screen_id, local_x, local_y)` | `(world_x, world_y)` |
| `WorldRectToScreens` | `(min_world_x, min_world_y, max_world_x, max_world_y)` | List of screens intersected by the rect |
| `GetEntityDefDimensions` | `entity_def_id` | `(width_tiles, height_tiles)` of entity footprint |

---

## Related Pages

- [Corridor & Screen Structure](TDD_Map-World.md) — where tiles live in the spatial hierarchy
- [Enum & Lookup Tables](TDD_Enum-Tables.md) — terrain_types, surface_types, hazard_types, zone_types DDL
- [GM Config](TDD_GM-Config.md) — tile grid dimension constants
- [Entity Instance System](TDD_Entity-Instance-System.md) — entity position in tile coordinates, spatial index
- [Agent-Action Architecture](TDD_Agent-Action-Architecture.md) — tile-level gRPC queries (PerceptionService)
- [Trap System](TDD_Trap-System.md) — trap detection radii in tile units
- [Waypoint System](TDD_Waypoint-System.md) — tile constraint (no two waypoints per tile)
- [Terminology](../Terminology.md) — canonical tile term definitions
