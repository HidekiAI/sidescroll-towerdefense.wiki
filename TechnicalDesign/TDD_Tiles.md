# TDD: Tile Grid & Terrain

> The atomic grid unit of SSTD — all world positions, distances, areas, and ranges are measured in tiles. This document defines the tile grid, terrain types, tile classes, surface/hazard/zone systems, coordinate conventions, and the constraints that govern tile-level gameplay.
>
> See [TDD_Map-World.md](TDD_Map-World.md) for corridor and screen composition. The tile is the bottom layer of the hierarchy: `Corridor → Screen → Tile`.

---

## Hierarchy

```
World
└── Village hub (isometric, no tile grid)
└── Corridor (side-scrolling zone)
    ├── Screen (viewport-sized chunk, 30×16 tiles)
    │   ├── Tile (atomic unit)
    │   │   ├── terrain_type (ground, wall, air...)
    │   │   ├── elevation_tiles (height offset)
    │   │   ├── is_walkable / is_buildable
    │   │   ├── surface (normal, ice, mud...)
    │   │   ├── hazard (none, lava, spikes...)
    │   │   ├── tile_class (standard / destructible)
    │   │   ├── zone (normal, no_build, safe...)
    │   │   └── occupier (runtime — entity spatial index)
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

The `tiles` table in `.screen.sqlite3` template files defines the full terrain grid:

```sql
CREATE TABLE tiles (
    x                       INTEGER NOT NULL,
    y                       INTEGER NOT NULL,
    terrain_type            TEXT NOT NULL REFERENCES terrain_types(key),
    elevation_tiles         INTEGER NOT NULL DEFAULT 0,
    is_walkable             BOOLEAN NOT NULL DEFAULT 0,
    is_buildable            BOOLEAN NOT NULL DEFAULT 0,
    surface                 TEXT NOT NULL DEFAULT 'normal' REFERENCES surface_types(key),
    movement_speed_multiplier REAL NOT NULL DEFAULT 1.0,
    hazard                  TEXT NOT NULL DEFAULT 'none' REFERENCES hazard_types(key),
    hazard_damage_per_tick  INTEGER NOT NULL DEFAULT 0,
    hazard_effect           TEXT,
    tile_class              TEXT NOT NULL DEFAULT 'standard'
                            CHECK (tile_class IN ('standard', 'destructible')),
    damageable_hp           INTEGER NOT NULL DEFAULT 0,
    on_destroy              TEXT NOT NULL DEFAULT 'none',
    zone                    TEXT NOT NULL DEFAULT 'normal' REFERENCES zone_types(key),
    zone_rules              TEXT,
    PRIMARY KEY (x, y),
    CHECK (
        (tile_class = 'standard'      AND is_buildable IN (0,1)) OR
        (tile_class = 'destructible'  AND is_buildable = 0 AND damageable_hp > 0)
    )
);
```

**Schema notes:**
- **Pure geometry** — terrain tiles + edge profiles only. No entities, no stage data.
- **Dimensions implicit** — grid is always `maxTilesPerScreenX` × `maxTilesPerScreenY`.
- **Enum values use TEXT keys** — file independence. Validation against lookup tables at editor time.
- **`elevation_tiles` per tile** — hills, ramps, and multi-depth paths expressed as per-tile height offsets.
- **`tile_class` discriminator** — standard and destructible are mutually exclusive, enforced by `CHECK`.
- **`entity_occupier_id`** — runtime-only field from the entity spatial index, not stored in the template.

---

## Tile Classes

Two mutually exclusive discriminator values, enforced by SQL `CHECK` constraint:

| Class | `is_buildable` | `is_damageable` | `damageable_hp` | `on_destroy` |
|---|---|---|---|---|
| `standard` | 0 or 1 | 0 (implied) | 0 | `none` |
| `destructible` | 0 (forced) | 1 (implied) | > 0 | varies |

**`standard`**: Buildable terrain. Towers, traps, and structures can be placed if `is_buildable = 1`. Entities can path if `is_walkable = 1`.

**`destructible`**: Breakable obstacles (crates, walls, debris). Cannot be built on. Has HP and a destruction effect. Not pathable while alive — may become walkable after destruction depending on `on_destroy` effect.

**Design rule**: There is no standalone `is_damageable` bool. Damageability is implied by `tile_class`.

---

## Terrain Types

Defines the physical material of a tile (replaces `terrain_type` string):

| Key | Walkable | Buildable | Notes |
|---|---|---|---|
| `ground` | Yes | Yes | Solid surface |
| `wall` | No | No | Impassable vertical barrier |
| `air` | No | No | Empty space |
| `water` | Partial | No | Slow movement, non-buildable |
| `spikes` | Yes | No | Hazard floor — contact damage |
| `bridge` | Yes | Yes | Walkable surface over air/water |
| `tarpit` | Yes | No | Heavy movement penalty |
| `lava` | No | No | Lethal liquid — damage each tick |
| `ice` | Yes | Yes | Slippery surface — reduced friction |
| `conveyor` | Yes | No | Forced movement direction |

Full enum DDL in [TDD_Enum-Tables.md](TDD_Enum-Tables.md#terrain-types).

---

## Surface Types

Sub-qualifier that modifies movement physics (replaces `surface` string). Applied on top of the terrain type:

| Key | Speed Modifier | Description |
|---|---|---|
| `normal` | 1.0× | Standard terrain |
| `ice` | 1.2× | Low friction — entities slide |
| `mud` | 0.5× | Heavy movement penalty |
| `conveyor_left` | 1.5× | Forced movement left |
| `conveyor_right` | 1.5× | Forced movement right |

Each surface type carries a `speed_modifier` that multiplies entity base speed. Conveyor surfaces also apply a directional force component at the physics layer.

Full enum DDL in [TDD_Enum-Tables.md](TDD_Enum-Tables.md#surface-types).

---

## Hazard System

A tile-level damage-over-time effect applied to entities standing on the tile.

| Key | Behavior |
|---|---|
| `none` | No hazard |
| `lava` | Burning damage each tick |
| `spikes` | Contact damage |
| `poison` | Damage-over-time effect |
| `void` | Instant kill on contact |
| `pit` | Fall damage — entity removed from screen |

Each hazard can define `hazard_damage_per_tick` and `hazard_effect` (burn, poison, stun, instant_kill) for fine-grained control.

Full enum DDL in [TDD_Enum-Tables.md](TDD_Enum-Tables.md#hazard-types).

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
3. **Buildable** — `is_buildable = 1` required for tower/trap placement.
4. **Walkable** — `is_walkable = 1` required for entity pathing.
5. **Edge-to-edge path** — every screen must have at least one continuous walkable path from west to east edge.
6. **Stranded transports block the tile** — immobile vehicles count as occupiers.
7. **Zone overrides** — `no_build` zones block placement; `safe_zone` grants invulnerability.
8. **Destructible transition** — destroying a destructible tile may change walkability/built status depending on `on_destroy` effect.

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
