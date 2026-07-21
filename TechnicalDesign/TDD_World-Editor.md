# TDD: World Editor

> Standalone editor tool built in **Godot 4 + Rust GDExtension**. Provides 5 integrated editors: terrain tile definition, entity definition, map painting, entity placement, and deterministic simulation. All editor data is stored as JSON files (prototype) or SQLite3 (production), shared with the game runtime.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│  GODOT 4 (UI Layer — GDScript)                                          │
│                                                                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────┐ ┌──────────────┐       │
│  │ Terrain      │ │ Entity       │ │ Map      │ │ Entity       │       │
│  │ Tile Editor  │ │ Tile Editor  │ │ Editor   │ │ Placement    │       │
│  │ (Tab 1)      │ │ (Tab 2)      │ │ (Tab 3)  │ │ (Tab 4)      │       │
│  └──────┬───────┘ └──────┬───────┘ └────┬─────┘ └──────┬───────┘       │
│         │                │              │              │               │
│         ▼                ▼              ▼              ▼               │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │  GDExtension FFI Boundary                                        │   │
│  │  (Rust functions exposed to GDScript via #[gdextension] API)     │   │
│  └────────────────────────────────┬─────────────────────────────────┘   │
└───────────────────────────────────┼─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┼─────────────────────────────────────┐
│  RUST sstd-core (Backend Layer)   │                                     │
│                                   ▼                                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │  terrain │ │  entity  │ │   map    │ │ physics  │ │ storage  │     │
│  │  .rs     │ │  .rs     │ │  .rs     │ │  .rs     │ │  .rs     │     │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘     │
│       │            │            │            │            │           │
│       ▼            ▼            ▼            ▼            ▼           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │  Data Files (JSON / SQLite3)                                    │   │
│  │  terrain_types.json  entity_defs.json  screens/*.json           │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

### Layer Separation

| Layer | Language | Responsibility | Iteration Speed |
|-------|----------|---------------|-----------------|
| UI | GDScript | Layout, input, node tree, visual rendering | Fast (hot-reload) |
| Backend | Rust | Data model, validation, serialization, physics simulation | Compiled |
| Data | JSON/SQLite3 | Persistence — shared with game runtime | Any editor |

The Rust `sstd-core` library is a **shared crate** — both the Editor and the Game link it. This guarantees that tiles, entities, and physics behave identically in the editor simulator and the real game.

---

## Editor Components

### Editor 1: Terrain Tile Editor

Define tile types that form the palette for the Map Editor.

```
┌──────────────────────────────────────────┐
│  Terrain Tile Editor             [Save]  │
├──────────────────────────────────────────┤
│  ┌────────────────┐  ┌─────────────────┐ │
│  │  Tile Palette   │  │  Properties     │ │
│  │                 │  │                 │ │
│  │  [grass]        │  │  Key:   grass   │ │
│  │  [dirt]         │  │  Walk:  ✓       │ │
│  │  [stone]        │  │  Build: ✓       │ │
│  │  [water]        │  │  Surf:  normal  │ │
│  │  [wall]         │  │  Elev:  0       │ │
│  │  [ice]          │  │  Hazard: none   │ │
│  │  [+ New]        │  │                 │ │
│  └────────────────┘  └─────────────────┘ │
└──────────────────────────────────────────┘
```

**Attributes per tile:**

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `key` | string | — | Unique identifier (`grass`, `stone_wall`, `ice`) |
| `display_name` | string | key | Human-readable name |
| `is_walkable` | bool | true | Can entities path through |
| `is_buildable` | bool | true | Can towers/structures be placed |
| `surface` | enum | `normal` | Speed modifier key (`normal`, `ice`, `mud`) |
| `hazard` | enum | `none` | Damage type (`none`, `lava`) |
| `elevation_tiles` | int | 0 | Floor height offset |
| `color_hex` | string | `#888888` | Editor preview color |

Data stored in `terrain_types.json`.

---

### Editor 2: Entity Tile Editor

Define entity types (towers, traps, projectiles) with their attributes, dimensions, and behavior defaults.

```
┌──────────────────────────────────────────┐
│  Entity Tile Editor              [Save]  │
├──────────────────────────────────────────┤
│  ┌────────────────┐  ┌─────────────────┐ │
│  │  Entity List    │  │  Properties     │ │
│  │                 │  │                 │ │
│  │  [arrow_tower]  │  │  Type:  tower   │ │
│  │  [ballista]     │  │  W×H:   1×1.5  │ │
│  │  [catapult]     │  │  HP:    500    │ │
│  │  [tarpit]       │  │  Speed: 0      │ │
│  │  [bridge]       │  │  Range: 5      │ │
│  │  [+ New]        │  │  Dmg:   100    │ │
│  └────────────────┘  │  Elem:  phys    │ │
│                      │  Tiles: 1×1     │ │
│                      └─────────────────┘ │
└──────────────────────────────────────────┘
```

**Entity dimension** is in **tile units** but can be fractional for height (e.g., `1.5` tiles tall means the entity occupies 1 tile width × 1.5 tile heights of vertical space — it overhangs into the tile above). Internally stored as:

```
entity_width_tiles: 1
entity_height_tiles: 1.5     // pixel height = 1.5 × 64 = 96 px
```

**Attributes per entity def:**

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `key` | string | `arrow_tower` | Unique identifier |
| `class` | enum | `stationary` | Entity class (stationary, mobile, projectile, etc.) |
| `width_tiles` | float | `1.0` | Tile footprint width |
| `height_tiles` | float | `1.5` | Tile footprint height (can be fractional) |
| `max_hp` | int | `500` | Base hit points |
| `speed_pps` | int | `0` | Movement speed (0 = stationary) |
| `attack_range_tiles` | int | `5` | Targeting range in tiles |
| `attack_power` | int | `100` | Base damage per action |
| `element` | string | `physical` | Damage element |
| `action_cooldown_ticks` | int | `60` | Frames between actions |
| `projectile_type` | string | `arrow` | Which projectile entity to spawn on fire |
| `requires_ground` | bool | `true` | Must be placed on ground |
| `requires_ceiling` | bool | `false` | Must be placed on ceiling (e.g., hanging turret) |

Data stored in `entity_defs.json`.

---

### Editor 3: Map Editor (Terrain Placement)

Paint terrain tiles onto a grid. Uses Godot's `TileMap` node for rendering.

```
┌─────────────────────────────────────────────┐
│  Map Editor — Screen 1              [Save]  │
├─────────────────────────────────────────────┤
│  ┌─────────────┐ ┌───────────────────────┐  │
│  │  Tile Palette│ │  30 × 16 Grid        │  │
│  │             │ │                       │  │
│  │  [grass]    │ │  ███░░░█░░░░░░░░░░░█  │  │
│  │  [dirt]     │ │  ██░░░░█░░░░░░░░░░░█  │  │
│  │  [water]    │ │  █░░░░░█░░░░░░░░░░░█  │  │
│  │  [wall]     │ │  ░░░░░░░░░░░░░░░░░░░  │  │
│  │  [ice]      │ │  ░░░░░░░░░░░░░░░░░░░  │  │
│  │  [stone]    │ │  ░░░░░░░░░███░░░░░░░░  │  │
│  │             │ │  ░░░░░░░░██░██░░░░░░░  │  │
│  └─────────────┘ │  ░░░░░░░█░░░░█░░░░░░░  │  │
│                  │  ░░░░░░█░░░░░░█░░░░░░  │  │
│  Screen: 1/5     │  ░░░░░░░░░░░░░░░░░░░  │  │
│  [←] [→]         │  ... (16 rows)         │  │
│                  └───────────────────────┘  │
└─────────────────────────────────────────────┘
```

**Screen properties:**

| Property | Default | Description |
|----------|---------|-------------|
| `width_tiles` | 30 | Tiles per row |
| `height_tiles` | 16 | Tile rows per screen |
| `elevation_floor_tiles` | 0 | Floor elevation in tiles |
| `elevation_ceiling_tiles` | 4 | Ceiling elevation in tiles |

Data stored as `screens/screen_{id}.json`.

**Grid constraints:**
- 30° slope gradient enforced between adjacent elevation changes
- Edge tiles validated for stitching compatibility
- At least one contiguous walkable path connecting any two edges (C1 per TDD_Map-World)

---

### Editor 4: Entity Placement Editor

Place entity instances on the painted map. Entities snap to the tile grid.

```
┌─────────────────────────────────────────────┐
│  Entity Placement — Screen 1        [Save]  │
├─────────────────────────────────────────────┤
│  ┌─────────────┐ ┌───────────────────────┐  │
│  │  Entity Pal. │ │  Grid + Entities      │  │
│  │             │ │                       │  │
│  │  [▲ Tower]  │ │  ███░░░█░░░░░▲░░░░░█  │  │
│  │  [■ Trap]   │ │  ██░░░░█░░░░░░░░░░░█  │  │
│  │  [─ Bridge] │ │  █░░░░░█░░■░░░░░░░░█  │  │
│  │  [~ Convey] │ │  ░░░░░░░░░░░░░░░░░░░  │  │
│  │  [⛄ IceP]  │ │  ░░░░░░░░░░░░░░░░░░░  │  │
│  │  [☠ Tarpit] │ │  ░░░░░░░░████░░░░░░░  │  │
│  │             │ │  ░░░░░░░░█░░██░░░░░░  │  │
│  │  Entity:    │ │  ░░░░░░░█░░░░█░░░░░░  │  │
│  │  arrow_tower│ │  ░░░░░░█░░░░░░█░░░░░  │  │
│  │  Pos: (5,3) │ │  ░░░░░░░░░░░░░░░░░░░  │  │
│  │  [Delete]   │ └───────────────────────┘  │
│  └─────────────┘                            │
└─────────────────────────────────────────────┘
```

**Placement rules (validated in Rust):**
- Stationary entities require buildable tile
- Entity AABB must not overlap existing non-stackable entities
- Tile-affecting entities override terrain properties (see [TDD_Tiles § Tile-Affecting Entities](TDD_Tiles#tile-affecting-entities))
- Bridges require `air` or `water` terrain; towers require `ground`
- Height-aware: entities with `height_tiles > 1` occupy vertical space across multiple tile rows

Data stored within the screen JSON as a `placed_entities` array.

---

### Editor 5: Simulator

Run the deterministic physics engine on the current map + entity setup. All entities fire, move, collide, and interact — **except autonomous AI decisions** (no pathfinding, no targeting priority, no wave spawning).

```
┌─────────────────────────────────────────────┐
│  Simulator                           [▶] [] │
├─────────────────────────────────────────────┤
│  ┌──────────────────────────────────────┐   │
│  │                                      │   │
│  │   ██████    ▲ tower firing           │   │
│  │   ██░░██    ● projectile arc         │   │
│  │   ██░░██  →●→●→●                     │   │
│  │   ░░░░░░     ■ trap triggered        │   │
│  │   ░░░■░░     ~~ conveyor active      │   │
│  │   ░░░░░░                             │   │
│  │   ●● enemy mob                       │   │
│  │   ●●●                                │   │
│  │                                      │   │
│  └──────────────────────────────────────┘   │
│  ┌──────────────────────────────────────┐   │
│  │  Tick: 142   │  Speed: 1× [2×] [4×]  │   │
│  │  Entities: 23│  Physics time: 0.3ms   │   │
│  │  Projectiles: 5 active                │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

**What the Simulator DOES run:**
- All projectile physics (linear, parabolic, bounce)
- Terrain-affected movement (surface modifiers, conveyor, slopes)
- Collision detection (entity-entity, entity-wall, projectile-entity)
- Damage application, splash, destroy triggers
- Cooldown ticks, buff/debuff tick
- Momentum-based vehicle ramming
- Ice sliding and friction decay

**What the Simulator DOES NOT run:**
- Enemy AI pathfinding (waypoint navigation, A*)
- Targeting priority (tower selects nearest, leader, or random)
- Wave spawning (AI Director composition)
- Support staff skill tree effects
- Player input (movement, abilities)

**Purpose:** Validate that towers fire, projectiles arc correctly, collisions register, and physics interactions behave as designed — without the complexity of a full game loop. This is the **regression test harness** for the physics engine.

Simulator controls:
| Control | Behavior |
|---------|----------|
| Play/Pause | Toggle simulation |
| Tick step | Advance one tick manually |
| Speed 1×/2×/4× | Time scale multiplier |
| Reset | Re-load initial state from map data |

---

## Data File Format

### Project Structure

```
editor_data/
├── terrain_types.json        # Editor 1 output
├── entity_defs.json          # Editor 2 output
└── screens/
    ├── screen_001.json       # Editor 3+4 output
    ├── screen_002.json
    └── ...
```

### terrain_types.json

```json
{
  "version": "0.1.0",
  "tiles": [
    {
      "key": "grass",
      "display_name": "Grass",
      "is_walkable": true,
      "is_buildable": true,
      "surface": "normal",
      "hazard": "none",
      "elevation_tiles": 0,
      "color_hex": "#4a7c3f"
    },
    {
      "key": "stone_wall",
      "display_name": "Stone Wall",
      "is_walkable": false,
      "is_buildable": false,
      "surface": "normal",
      "hazard": "none",
      "elevation_tiles": 0,
      "color_hex": "#666666"
    }
  ]
}
```

### entity_defs.json

```json
{
  "version": "0.1.0",
  "entities": [
    {
      "key": "arrow_tower",
      "class": "stationary",
      "width_tiles": 1.0,
      "height_tiles": 1.5,
      "max_hp": 500,
      "speed_pps": 0,
      "attack_range_tiles": 5,
      "attack_power": 100,
      "element": "physical",
      "action_cooldown_ticks": 60,
      "projectile_type": "arrow",
      "requires_ground": true,
      "requires_ceiling": false
    },
    {
      "key": "ballista",
      "class": "stationary",
      "width_tiles": 2.0,
      "height_tiles": 1.5,
      "max_hp": 800,
      "speed_pps": 0,
      "attack_range_tiles": 8,
      "attack_power": 250,
      "element": "physical",
      "action_cooldown_ticks": 120,
      "projectile_type": "ballista_bolt",
      "requires_ground": true,
      "requires_ceiling": false
    }
  ]
}
```

### screen_{id}.json

```json
{
  "version": "0.1.0",
  "screen_id": 1,
  "width_tiles": 30,
  "height_tiles": 16,
  "elevation_floor_tiles": 0,
  "elevation_ceiling_tiles": 4,
  "tiles": [
    {"x": 0, "y": 0, "terrain": "grass"},
    {"x": 1, "y": 0, "terrain": "grass"},
    {"x": 0, "y": 1, "terrain": "dirt"}
  ],
  "placed_entities": [
    {
      "entity_key": "arrow_tower",
      "world_tile_x": 5,
      "world_tile_y": 3
    },
    {
      "entity_key": "bridge",
      "world_tile_x": 12,
      "world_tile_y": 7
    }
  ]
}
```

---

## Shared sstd-core Rust Library

The `sstd-core` library is the **single source of truth** for all game data structures and physics. Both the Editor and the Game link it.

### Crate Structure

```
sstd-core/
├── Cargo.toml
└── src/
    ├── lib.rs              # Re-exports
    ├── terrain.rs          # TerrainTile, TerrainType enum, validation
    ├── entity.rs           # EntityDef, EntityInstance, stats, modifiers
    ├── map.rs              # Screen, TileGrid, placement query, occlusion
    ├── physics.rs          # KinematicEngine, Movement, Projectile, Collision
    ├── storage.rs          # JSON read/write, schema versioning
    └── error.rs            # Error types, validation results
```

### Physics Engine Interface

```rust
// sstd-core/src/physics.rs

pub struct KinematicEngine {
    pub tick_rate: u32,
    pub time_scale: f64,
    pub gravity_pps2: f64,
}

impl KinematicEngine {
    pub fn new(config: PhysicsConfig) -> Self;

    /// Advance one tick. Returns a list of events (damage, destroy, bounce, etc.)
    pub fn step(&mut self, state: &mut SimState) -> Vec<PhysicsEvent>;

    /// Spawn a projectile into the simulation
    pub fn fire_projectile(&mut self, def: ProjectileDef, origin: PixelPos, target: PixelPos);

    /// Check if a tile rectangle is free of blockers
    pub fn check_clearance(&self, grid: &TileGrid, rect: TileRect) -> ClearanceResult;
}
```

The Editor's Simulator calls `engine.step()` per tick and renders the resulting `SimState`. The Game will call the same `engine.step()` in its game loop. Zero divergence.

---

## Editor Data File Versioning

| Field | In file | Purpose |
|-------|---------|---------|
| `version` | Every JSON | SemVer string — enables migration between editor versions |
| `editor_version` | Future | Editor tool version that last saved this file |

On load, if `version` does not match the runtime's expected version, the editor runs a migration (stored in `storage.rs`) before parsing. This allows the editor to evolve without breaking existing map files.

---

## Godot Project Setup

```
editor/
├── project.godot
├── scenes/
│   ├── main.tscn              # Tab container switching between 5 editors
│   ├── terrain_editor.tscn    # Tab 1
│   ├── entity_editor.tscn     # Tab 2
│   ├── map_editor.tscn        # Tab 3 (uses TileMap node)
│   ├── placement_editor.tscn  # Tab 4
│   └── simulator.tscn         # Tab 5 (uses Control + draw)
├── scripts/
│   ├── main.gd                # Tab switching, save/load orchestration
│   ├── terrain_editor.gd      # TerrainEditor UI logic
│   ├── entity_editor.gd       # EntityEditor UI logic
│   ├── map_editor.gd          # MapEditor — TileMap paint logic
│   ├── placement_editor.gd    # PlacementEditor — entity snap + validation
│   └── simulator.gd           # Simulator — render engine state each tick
└── rust/                      # Compiled GDExtension library
    └── editor_bridge.gdextension
```

The `editor_bridge.gdextension` exposes Rust functions to GDScript:

```rust
// Example: GDScript calls Rust to validate placement
#[gdextension]
fn validate_placement(map_data: String, entity_key: String, tile_x: i32, tile_y: i32) -> String {
    // Parse JSON, check terrain, check overlap, return validation result
}
```

---

## Implementation Order

| Step | Component | What It Enables |
|------|-----------|-----------------|
| 1 | sstd-core data model + storage | Foundation — all editors depend on terrain/entity/map structs |
| 2 | Editor 1: Terrain Tile Editor | Create the tile palette |
| 3 | Editor 3: Map Editor | Paint maps using the palette |
| 4 | Editor 2: Entity Tile Editor | Create entity definitions |
| 5 | Editor 4: Entity Placement | Place entities on maps |
| 6 | sstd-core physics engine | Deterministic simulator backend |
| 7 | Editor 5: Simulator | Run and visualize physics |

Steps 1-5 can be built and tested independently. Step 6+7 depend on the data model being stable.

---

## Related Pages

- [TDD_Tiles](TDD_Tiles) — TerrainTile schema, coordinate system, tile-affecting entities
- [TDD_Physics](TDD_Physics) — Kinematic engine spec (shared with simulator)
- [TDD_Entity-Instance-System](TDD_Entity-Instance-System) — Entity defs, stats, modifiers
- [TDD_Map-World](TDD_Map-World) — Screen structure, elevation, stitching
- [TDD_Enum-Tables](TDD_Enum-Tables) — Enum values for surface types, entity classes
- [GDD_Combat-Mechanics](../GameDesign/GDD_Combat-Mechanics) — Damage formula, projectile types
