# TDD: World Editor

> Standalone editor tool built in **Godot 4 + Rust GDExtension**. Provides 5 integrated editors: terrain tile definition, entity definition, map painting, entity placement, and deterministic simulation. All editor data is stored as JSON files (prototype) or SQLite3 (production), shared with the game runtime.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│  GODOT 4 (Single Binary — Editor Mode / Play Mode)                      │
│                                                                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────┐ ┌──────────────┐       │
│  │ Terrain      │ │ Entity       │ │ Map      │ │ Entity       │       │
│  │ Tile Editor  │ │ Tile Editor  │ │ Editor   │ │ Placement    │       │
│  │ (Tab 1)      │ │ (Tab 2)      │ │ (Tab 3)  │ │ (Tab 4)      │       │
│  └──────┬───────┘ └──────┬───────┘ └────┬─────┘ └──────┬───────┘       │
│         │                │              │              │               │
│         ▼                ▼              ▼              ▼               │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │  SstdBridge (GDExtension FFI)                                    │   │
│  │  validate, import/export, grid_config, simulate_tick, get_state  │   │
│  └────────────────────────────────┬─────────────────────────────────┘   │
│                                    │                                    │
│  ┌──────────────┐  ┌──────────────┼────────────────────────────────┐   │
│  │  Simulator   │  │  Other Tabs   │  gRPC Server (tokio bg thread)│   │
│  │  (Tab 5)     │  │  (Tabs 1-4)   │  optional — for remote/AI/CI │   │
│  │  calls bridge │  │  call bridge  │  wraps same sstd-core API    │   │
│  │  directly     │  │  directly     │  (separate process or thread)│   │
│  └──────┬───────┘  └──────┬───────┘  └─────────────────────────────┘   │
└─────────┼─────────────────┼─────────────────────────────────────────────┘
          │                 │                                              
          ▼                 ▼                                              
┌─────────────────────────────────────────────────────────────────────────┐
│  sstd-core (Rust lib — single source of truth)                          │
│  terrain, entity, map, physics, storage modules                         │
│  Same library linked by: editor bridge, gRPC server, standalone game    │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Data Files (JSON / SQLite3)                                            │
│  terrain_types.json  entity_defs.json  screens/*.sqlite3                │
└─────────────────────────────────────────────────────────────────────────┘
```

### Layer Separation (Single-Binary Architecture, like Mindustry)

| Layer | Language | Role | Responsibility | Iteration Speed |
|-------|----------|------|---------------|-----------------|
| View | GDScript | Godot 4 UI | Layout, input, node tree, visual rendering. Both editor tabs and Simulator call the bridge directly — no process boundary. | Fast (hot-reload) |
| Backend Engine | Rust | `sstd-core` library | Data model, validation, physics simulation, storage. Linked as a crate — used by editor bridge, gRPC server, and standalone game binary. Zero process overhead for local use. | Compiled |
| Remote Access | Rust | `sstd-grpc` (tonic) | Optional gRPC server wrapping sstd-core for external clients (AI agents, CI tests). Same code path as local calls, no duplication. | Compiled |
| Data | JSON/SQLite3 | Files | Persistence — shared with editor and game runtime. | Any editor |

The Rust `sstd-core` library is a **shared crate** — both the Editor and the Game link it. This guarantees that tiles, entities, and physics behave identically in the editor simulator and the real game.

---

## Editor Components

### Editor 1: Terrain Tile Editor

Define tile types and browse TileSets that use them.

**Implemented** — `editor/scenes/terrain_editor.tscn` + `editor/scripts/terrain_editor.gd`

**TileSet preview panel (bottom-right):** When a terrain type is selected, the editor filters all loaded TileSets (from both `.tres` and native `.tileset` files) by matching `category:<terrain_key>` tags. Matching TileSets are shown in a preview list below the property panel.

```
┌──────────────────────────────────────────────────────┐
│  Terrain Tile Editor                          [Save]  │
├─────────────────────┬────────────────────────────────┤
│  Tile List           │  Properties                   │
│                     │                               │
│  [Grass]    ◄       │  Key:         grass            │
│  [Dirt]             │  Display:     Grass            │
│  [Stone]            │  Walkable:    [✓]              │
│  [Wall]             │  Buildable:   [✓]              │
│  [Water]            │  Surface:     [normal ▼]      │
│  [Lava]             │  Hazard:      [none ▼]        │
│  [Air]              │  Elevation:   [0]              │
│  [+ Add]  [Delete]  │  Color:       [#4a7c3f ■]     │
│                     │                 [Preview ■■■]   │
│                     │  ─── TileSets using Grass ───  │
│                     │  [▶ Grass 1×2       1×2]       │
│                     │  [▶ 30° Grass Slope 4×2]       │
│                     │  [grass-1x2.tres]   [click → Map Editor] │
│                     │  [Import...] [Export...]       │
└─────────────────────┴────────────────────────────────┘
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

**Default tiles** populated on new project: grass, dirt, stone, wall, water, lava, air.

**UI behavior:** Selecting a tile from the list populates the property panel. Editing any property auto-updates the list item and preview swatch. Adding a tile auto-selects it. Deleting clears the property panel.

**TileSet preview filtering:** When the selected terrain has `key = "grass"`, the editor calls `_bridge.get_tile_sets_for_terrain("grass")` which queries the `tile_set_categories` SQLite table (`sstd_config.sqlite3`). Returns a JSON array of matching `tile_set_key` values. The editor filters `_tile_set_groupings` against those keys. Each match is shown as a clickable row with the TileSet name and dimensions. Clicking a row switches to the Map Editor (Tab 2) and selects that TileSet.

The `tile_set_categories` table has `(tile_set_key, terrain_key)` as a composite primary key. Bridge methods: `set_tile_set_category()`, `remove_tile_set_category()`, `get_tile_sets_for_terrain()`, `get_all_tile_set_categories()`.

**Backward compatibility:** TileSet `.tres` files may include `"category:<terrain_key>"` tags. On first switch to the Terrain Editor, `_sync_tile_set_categories_to_db()` scans all loaded TileSets for such tags and upserts them into the DB. For TileSets without `category:` tags, the tag-based fallback still works (the filter checks tags only when DB returns empty).

**Bridge validation:** On Save, the GDScript serializes all tiles to a `terrain_types.json` structure and passes it to `SstdBridge.import_terrain_types()` for validation.

**Import/Export:** `FileDialog` for loading and saving `terrain_types.json` files.

---

### Editor 2: Entity Tile Editor

Define entity types (towers, traps, projectiles) with their attributes, dimensions, and behavior defaults.

**Implemented** — `editor/scenes/entity_editor.tscn` + `editor/scripts/entity_editor.gd`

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

**Entity dimension** (`width_tiles`, `height_tiles`) is purely **aesthetic/visual** — it controls sprite scale and the AABB used for movement blocking and vehicle ramming. It has **zero effect on combat hit resolution**.

Combat in SSTD is fully deterministic ([GDD_Combat-Mechanics](GDD_Combat-Mechanics)): if the target is in range, line of sight is clear, and cooldown is ready, the action hits 100% of the time. The hit is resolved at the moment the action is triggered — damage is calculated and applied immediately, regardless of projectile travel time. Projectile animations (arrow arc, cannonball parabola) are **cosmetic** — they play for visual feedback, but the hit outcome is already determined.

Pixel dimensions are derived from `GridConfig.tile_width_in_pixels` and `tile_height_in_pixels` (from [TDD_GM-Config](TDD_GM-Config) / [TDD_Tiles](TDD_Tiles#grid-dimensions)):

```
entity_width_tiles: 1
entity_height_tiles: 1.5
// pixel height = entity_height_tiles × tile_height_in_pixels
```

**Attributes per entity def:**

| Attribute | Type | Example | Source of Default | Description |
|-----------|------|---------|------------------|-------------|
| `key` | string | `arrow_tower` | — | Unique identifier |
| `class` | enum | `stationary` | — | Entity class (stationary, mobile, projectile, etc.) |
| `width_tiles` | float | `1.0` | — | Tile footprint width |
| `height_tiles` | float | `1.5` | — | Tile footprint height (can be fractional) |
| `max_hp` | int | `500` | `hitPoints` in [TDD_Tower-Stats](TDD_Tower-Stats#base-stats-table) / [TDD_GM-Config](TDD_GM-Config) | Base hit points |
| `speed_pps` | int | `0` | — | Movement speed (0 = stationary) |
| `attack_range_tiles` | int | `5` | `attackRange` in [TDD_Tower-Stats](TDD_Tower-Stats#base-stats-table) | Targeting range in tiles |
| `attack_power` | int | `100` | [TDD_GM-Config](TDD_GM-Config) `attackPower` | Base damage per action |
| `element` | string | `physical` | [TDD_Combat-Elements](TDD_Combat-Elements) | Damage element |
| `action_cooldown_ticks` | int | `60` | Derived from `firingRate` in [TDD_Tower-Stats](TDD_Tower-Stats#base-stats-table) × `TimeConfig.tick_rate` | Frames between actions |
| `projectile_type` | string | `arrow` | — | Which projectile entity to spawn on fire |
| `requires_ground` | bool | `true` | — | Must be placed on ground |
| `requires_ceiling` | bool | `false` | — | Must be placed on ceiling (e.g., hanging turret) |

**Default entities** (stat defaults from [TDD_Tower-Stats](TDD_Tower-Stats#base-stats-table) / [TDD_GM-Config](TDD_GM-Config)):

| Entity | HP | Damage | Class | Rationale |
|--------|----|--------|-------|-----------|
| arrow_tower | 500 | 100 | tower | Baseline tower — `hitPoints` default (500), `attackPower` default (100) |
| ballista | 800 | 250 | tower | Higher range/cost variant — HP +60%, damage ×2.5 |
| catapult | 1200 | 400 | tower | Siege — high HP/damage, slow fire rate |
| wall | 2000 | 0 | structure | Blocking — 4× baseline HP, no attack |
| bridge | 1000 | 0 | structure | Crossing — 2× baseline HP |
| tarpit | 200 | 0 | trap | Slow zone — low HP, no attack |
| mine | 50 | 200 | trap | One-shot AoE — very low HP, burst damage |

The HP/damage values above are **placeholders** — no confirmed balance baseline (TTK reference) exists yet. These numbers assume a ~5-second kill time for a baseline tower vs a baseline enemy at equal tier, but no formal TTK model has been validated. See [GDD_Combat-Mechanics](GDD_Combat-Mechanics) for the damage formula and [TDD_GM-Config](TDD_GM-Config) for tunable parameters.

**12 entity classes:** tower, trap, structure, vehicle, beast, projectile, hero, adventurer, soldier, enemy, convoy, wave.

**6 elements:** physical, fire, ice, lightning, holy, dark.

**UI behavior:** Selecting an entity from the list populates all 13 property fields. Editing auto-updates the list. Add creates a unique `new_entity_N` key. Delete removes the selected entry.

**Bridge validation:** On Save, serializes to `entity_defs.json` format and passes to `SstdBridge.import_entity_defs()` for validation.

**Import/Export:** `FileDialog` for loading and saving `entity_defs.json` files.

Data stored in `entity_defs.json`.

> **Future migration:** Entity definitions will move to per-entity `.tres` files in `res://assets/spritesets/` using the `SpriteSet` Resource (wrapping Godot's native `SpriteFrames` for animation). See [TDD_SpriteSet](TDD_SpriteSet).

---

### Editor 3: Map Editor (Terrain + TileSet Placement)

Paint terrain tiles and TileSet patterns onto a grid. Uses a custom `TileGridDisplay` Control with `draw_rect` / `draw_texture_rect_region` rendering (not Godot's TileMap node, for runtime flexibility).

**Implemented** — `editor/scenes/map_editor.tscn` + `editor/scripts/map_editor.gd` + `editor/scripts/tile_grid_display.gd`

```
┌─────────────────────────────────────────────┐
│  Map Editor — Screen 1              [Save]  │
├─────────────────────────────────────────────┤
┌─────────────────────────────────────────────┐
│  Map Editor — Screen 1              [Save]  │
├─────────────────────────────────────────────┤
│  ┌─────────────┐ ┌───────────────────────┐  │
│  │  Tile Palette│ │  60 × 33 Grid        │  │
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
│  [←] [→]         │  ... (33 rows)         │  │
│                  └───────────────────────┘  │
└─────────────────────────────────────────────┘
└─────────────────────────────────────────────┘
```

**Screen properties** — defaults sourced from `GridConfig` (stored in project `meta` table, constants defined in [TDD_Tiles § Grid Dimensions](TDD_Tiles#grid-dimensions) via [TDD_GM-Config](TDD_GM-Config)):

| Property | Default Source | Description |
|----------|---------------|-------------|
| `width_tiles` | `GridConfig.max_tiles_per_screen_x` | Tiles per row |
| `height_tiles` | `GridConfig.max_tiles_per_screen_y` | Tile rows per screen |
| `elevation_floor_tiles` | `ScreenFile.elevation_floor_tiles` (per-screen) | Floor elevation in tiles |
| `elevation_ceiling_tiles` | `ScreenFile.elevation_ceiling_tiles` (per-screen) | Ceiling elevation in tiles |

Data stored as `screens/screen_{id}.json`.

**UI behavior:** Two palettes on the left. The **Terrain Palette** lists terrain types (color-coded). The **TileSet Palette** lists `.tres` TileSet files loaded from `res://assets/tilesets/`. Paint/Erase toggle buttons. Left-click or drag to paint single tiles (terrain) or place TileSets as groups. Press **X** to toggle horizontal flip, **Y** to toggle vertical flip for TileSet placement (shown in Info label). Cursor highlights the hovered tile. Screen spinner navigates between screens (1-99); switching to an unregistered id shows an empty canvas. Screens are managed (add/delete/move/clone) via the [Multi-Screen Management](#multi-screen-management--status-hud-tabs-3--4) UI. Cursor position tracked in Info label and the status HUD.

**Grid rendering:** Custom `TileGridDisplay` Control draws each tile. Two rendering paths:
- **Individual terrain tiles** — colored rectangle or loaded `Texture2D` from `assets/tiles/{key}_32x32.png` sized to `GridConfig.tile_width_in_pixels × tile_height_in_pixels`
- **TileSet tiles** — spritesheet `draw_texture_rect_region` or individual PNG `draw_texture_rect`, both with optional flip transform via `draw_set_transform(Vector2(-1,1)/Vector2(1,-1))`

The hovered tile gets a yellow highlight for TileSet preview (shows `width_tiles × height_tiles` footprint). Uses `queue_redraw()` for efficient partial updates.

**Flip system:**
- `X` key toggles `_flip_h_active` (horizontal mirror)
- `Y` key toggles `_flip_v_active` (vertical mirror)
- Active flips are shown in the Info label as `[H]` / `[V]`
- Applied via `draw_set_transform` with negative scale at render time; no source file changes
- Flip values are stored per-tile in the serialized screen data (`flip_h`, `flip_v` fields)

**TileSet loading:** `_load_tile_sets()` scans `res://assets/tilesets/*.tres`, loads each as a `TileSetGrouping` (or `GodotTileSetGrouping`), and populates the TileSet palette. After loading `.tres` files, `_rebuild_terrain_tilesets()` converts each entry in `_terrain_types` into a 1×1 `TileSetGrouping` tagged `["terrain_default", "category:terrain"]` — these appear only in the terrain palette, not the TileSet palette. If a `.tres` file has the same key as a terrain default, the `.tres` version takes priority. Both `TileSetGrouping` and `GodotTileSetGrouping` produce the same resolved output — the wrapper abstracts native Godot TileSet import.

**Placement logic:** When a TileSet is selected, `_paint_tile()` dispatches to `_place_tile_set()` which iterates the TileSet's `tiles` array, applies `_flip_h_active` / `_flip_v_active` as XOR with each entry's `flip_h` / `flip_v`, and resolves each to an absolute `(x, y, terrain_key, elevation_tiles, z_depth, sub_tile_mask, flip_h, flip_v)` in `_tile_data`.

**Bridge validation:** On Save, serializes to the screen schema and passes to `SstdBridge.import_screen()` for validation.

**Import/Export:** `FileDialog` for loading and saving — since [#43](https://github.com/HidekiAI/sidescroll-towerdefense/issues/43) the default is the self-contained **World Archive `.zip`** (whole map: all screens + world-shared tile bank), with `.json` still offered as single-screen legacy. See [World Archive](TDD_Saved-World#world-archive-zip). Import replaces the current screen's tiles and tile_data.

Data stored as `screens/screen_{id}.json` with additional `tile_data` dictionary containing per-tile metadata (flip, elevation overrides, etc.).

**Grid constraints:**
- 30° slope gradient enforced between adjacent elevation changes
- Edge tiles validated for stitching compatibility
- At least one contiguous walkable path connecting any two edges (C1 per TDD_Map-World)

---

### Multi-Screen Management & Status HUD (Tabs 3 + 4)

Both the Map Editor and the Placement Editor operate on a **2D grid of screens**. A screen occupies a grid cell `(x, y)` and is referenced by its `screen_id`. The registry that maps `id → (x, y) → file` is persisted as `world.json` by the `ScreenStore` (see [TDD_Saved-World § World Registry](TDD_Saved-World#world-registry-worldjson)).

**Screen management** (buttons on both editors, plus a mini-map dialog):

| Action | Behavior |
|--------|----------|
| **Add** | Registers the current `screen_id` at the next free grid position; the current canvas becomes that screen |
| **Delete** | Removes the current screen from the registry (the JSON file itself is left on disk) |
| **Move** | Opens the mini-map dialog; clicking an **empty** cell relocates the current screen there |
| **Clone** | Copies the current canvas to a new `screen_id` at the picked cell and writes its screen file |
| **Mini-map** | `ScreenMinimap` Control (`editor/scripts/screen_minimap.gd` + `editor/scenes/screen_minimap_dialog.tscn`) draws occupied cells (with the current screen highlighted) and emits `position_picked` for empty cells |

**Unregistered screen ids:** switching to a `screen_id` with no registry entry shows an **empty canvas** and is treated as *unplaced* — represented internally by position `(-1, -1)` as a sentinel. This sentinel avoids colliding with the legitimate screen at `(0, 0)`. When a screen is saved or imported while unplaced, the editor assigns the next free position automatically.

**Status HUD** (bottom-right overlay, both editors) — refreshed on mouse motion / brush change:

```
Screen 1 @ (0, 0) [placed]
Tile (5, 3)  World (305, 3)
Brush: grass
Under: grass  mask:15 elev:0
```

- **Screen** — `screen_id`, grid position, and `placed`/`unplaced` state
- **Tile** — hovered local tile coords
- **World** — global coords: `world_x = screen_pos.x × grid_w + local_x` (per [TDD_Map-World § World Coordinates](TDD_Map-World))
- **Brush** — active terrain/entity key
- **Under** — tile under cursor plus its metadata (`sub_tile_mask`, `elevation_tiles`)

**Entity preservation:** the Map Editor serializes `placed_entities: []`, but `_merge_placed_entities()` re-attaches the entity array from the registry cache on save/clone, so placing entities in Tab 4, then re-saving the same screen in Tab 3, no longer wipes them (see [TDD_Saved-World](TDD_Saved-World#world-registry-worldjson)).

---

### Editor 4: Entity Placement Editor

Place entity instances on the painted map (towers, traps, structures). Entities snap to the tile grid. **Entity-only** — TileSet palette was removed from this editor and moved to the Map Editor (tab 3).

**Implemented** — `editor/scenes/placement_editor.tscn` + `editor/scripts/placement_editor.gd` + `editor/scripts/placement_grid_display.gd`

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

**UI behavior:** Entity palette on the left (color-coded by class: tower=yellow, structure=gray, trap=red). Click an entity in the palette to select it, then left-click on the grid to place. Right-click on a placed entity to remove it. Screen spinner navigates between screens; the same [Multi-Screen Management](#multi-screen-management--status-hud-tabs-3--4) UI (add/delete/move/clone + HUD) is available here.

**Entity rendering:** Placed entities are drawn as colored rectangles with a white border and their key label. The entity's dimensions (`width_tiles`, `height_tiles`) are converted to pixel size (× `tile_width_in_pixels` / `tile_height_in_pixels` from `GridConfig`, defined in [TDD_Tiles § Grid Dimensions](TDD_Tiles#grid-dimensions)) for rendering.

**Validation:** Terrain-aware — cannot place on `wall` or `lava` tiles. Duplicate positions are rejected. Existing screen data can be imported via "Import Map..." which loads both tiles and existing placements.

**Data sharing:** Entity definitions are shared from Editor 2 via `main.gd`. When switching to the Placement tab, `main.gd` calls `placement_editor.set_entity_defs(entity_editor.get_entity_defs())`.

Data stored within the screen JSON as a `placed_entities` array.

---

### Editor 5: Simulator

**Status (2026-10-19).** The tab exists, but not yet as the physics simulator below: it is a
`WorldView` — one `SubViewport` with a `Camera2D` and the two `ParallaxDraw` planes showing the
world's screens under the live backdrop stack ([TDD_Parallax-Scrolling](TDD_Parallax-Scrolling)
section 4.1). Its camera is the editor camera of the same page: middle-drag pan, arrow-key pan,
Ctrl+wheel and `+` / `-` over the `2 / 1 / 0.5 / 0.25` ladder, clamped to the map plus one
screen of margin, centred on the active screen whenever the tab is entered (issue #119). The
physics controls described below are **not built**: the bridge exposes no `step_simulation` /
`reset_simulation` entry point yet.

The Simulator runs the physics engine **in-process** via the bridge — same `SstdBridge` that all other editors use. The gRPC server is optional and external; the local Simulator never needs it.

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
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

**How it works:**
**Design target, not built.** The flow below describes the simulator as designed; the status
block above is what the tab is today (a `WorldView` camera over the `ParallaxDraw` planes).

1. Simulator calls `SstdBridge.step_simulation(tick_count)` to advance physics
2. Bridge calls sstd-core's `KinematicEngine::step()` in-process, no gRPC needed
3. Bridge returns serialized `SimState` (entity positions, HP, projectile visuals)
4. Simulator renders the state via `draw_rect` — it is a **thin renderer** over sstd-core
5. The same `KinematicEngine` is used by the gRPC server, standalone game client — zero code duplication

**What sstd-core's physics engine runs:**
- All projectile trajectory animation (linear, parabolic, bounce) — cosmetic only; hit is predetermined at action trigger
- Terrain-affected movement (surface modifiers, conveyor, slopes)
- AABB collision for movement blocking and vehicle ramming (not for projectile hit — combat is predeterministic per [GDD_Combat-Mechanics](GDD_Combat-Mechanics))
- Cooldown ticks, action triggers, damage application
- Momentum-based vehicle ramming
- Ice sliding and friction decay

**What the physics engine does NOT run** (Phase 2 scope):
- Enemy AI pathfinding — side-scroller corridors have no A* needed; forks use priority rules (nearest/weakest enemy, waypoint route)
- Targeting priority (tower selects nearest, leader, or random)
- Wave spawning (AI Director composition)
- Support staff skill tree effects
- Player input (movement, abilities)

**Purpose:** Validate that towers fire, projectiles arc correctly, collisions register, and physics interactions behave as designed. This is the **regression test harness** for the physics engine. The same engine runs identically in editor, standalone game, and headless CI.

Simulator controls:
| Control | Bridge Call | Behavior |
|---------|-------------|----------|
| Play/Pause | `step_simulation(1)` hot loop | Advance engine state tick by tick |
| Tick step | `step_simulation(1)` single call | Advance one tick, return state |
| Speed 1×/2×/4× | `step_simulation(N)` per frame | Engine batches N ticks per frame |
| Reset | `reset_simulation()` | Re-load initial state from map data, re-initialize physics engine |

**Physics timing** — tick rate, time scale, and gravity are sourced from [TDD_GM-Config](TDD_GM-Config) and set in the engine at init:
- `TimeConfig.tick_rate` (default 60) — ticks per real second
- `TimeConfig.time_scale` (default 1.0) — game-speed multiplier
- `gravity_pps2` (default 980 px/s²) — gravitational constant ([TDD_Physics § GM Config Parameters](TDD_Physics#gm-config-parameters))

---

## Data File Format

### Project Structure

```
editor_data/
├── terrain_types.json        # Editor 1 output
├── entity_defs.json          # Editor 2 output
├── world.json                # Screen registry — id ↔ grid position ↔ file (ScreenStore)
└── screens/
    ├── screen_001.json       # Editor 3+4 output
    ├── screen_002.json
    └── ...
```

`world.json` records `next_id` plus one entry per screen (`id`, `x`, `y`, `file`). It is written on every register/move/remove; its schema is documented in [TDD_Saved-World § World Registry](TDD_Saved-World#world-registry-worldjson).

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

### screen_json (inside a World Archive `.zip`)

Since [#43](https://github.com/HidekiAI/sidescroll-towerdefense/issues/43) each screen is written as `screens/{id}.json` inside the world `.zip`; the legacy standalone `screen_{id}.json` is still loadable. The screen schema itself (below) is unchanged and shared by both editors.

`width_tiles` and `height_tiles` are sourced from `GridConfig.max_tiles_per_screen_x/y` (constants defined in [TDD_Tiles § Grid Dimensions](TDD_Tiles#grid-dimensions) via [TDD_GM-Config](TDD_GM-Config)) at screen creation time; `tile_width_px` and `tile_height_px` record the tile dimensions at the time of saving (see [Tile Dimension Versioning](#tile-dimension-versioning--porting)).

```json
{
  "version": "0.1.0",
  "screen_id": 1,
  "width_tiles": 60,
  "height_tiles": 33,
  "tile_width_px": 32,
  "tile_height_px": 32,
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

The `sstd-core` library is the **single source of truth** for all game data structures and physics. Both the Editor and the Game link it. It lives at `crates/sstd-core/` in the Rust workspace.

### Crate Structure (Phase 1)

```
sidescroll-towerdefense/
├── Cargo.toml                  # Workspace root
└── crates/
    └── sstd-core/
        ├── Cargo.toml          # Dependencies: serde, serde_json
        └── src/
            ├── lib.rs          # Re-exports all public types
            ├── error.rs        # ValidationResult, StorageError, SstdResult
            ├── terrain.rs      # TerrainType/SurfaceType/HazardType/ZoneType enums,
            │                   #   TerrainTypeDef (serde), TerrainTile, GridConfig, TimeConfig,
            │                   #   BiomeType, OwnershipType, EntityStateType
            ├── entity.rs       # EntityClass (4 subclasses), EntityDef, EntityDefEditor (serde),
            │                   #   EntityInstance, ModifierDef, ModifierGroup, modifier resolution,
            │                   #   AttributeDef, InstanceModifier, InstanceStatus, EntityLimits
            ├── map.rs          # Screen, TileEntry, PlacedEntity, TileGrid, coordinate conversions,
            │                   #   ClearanceResult
            └── storage.rs      # TerrainTypesFile, EntityDefsFile, ScreenFile (serde JSON),
                              #   schema versioning, validation, round-trip tests
```

### Physics Engine (Phase 2 — not yet implemented)

All constants are sourced from GM Config — `tick_rate` and `time_scale` from `TimeConfig`, `gravity_pps2` from `physics.gravity_pps2` (see [TDD_Physics § GM Config Parameters](TDD_Physics#gm-config-parameters)).

```rust
// sstd-core/src/physics.rs (planned for Phase 2, step 6)

pub struct KinematicEngine {
    pub tick_rate: u32,      // TimeConfig.tick_rate (GM Config)
    pub time_scale: f64,     // TimeConfig.time_scale (GM Config)
    pub gravity_pps2: f64,   // GM Config physics.gravity_pps2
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

The Editor's Simulator will call `engine.step()` per tick and render the resulting `SimState`. The Game will call the same `engine.step()` in its game loop. Zero divergence.

---

## Editor Data File Versioning

| Field | In file | Purpose |
|-------|---------|---------|
| `version` | Every JSON | SemVer string — enables migration between editor versions |
| `editor_version` | Future | Editor tool version that last saved this file |

On load, if `version` does not match the runtime's expected version, the editor runs a migration (stored in `storage.rs`) before parsing. This allows the editor to evolve without breaking existing map files.

---

## Save/Load System

### Primary Format: SQLite3 Database

The `.sqlite3` file is a single SQLite3 database containing all project data. This is the primary format — everything lives in one file.

**Database tables:**

```sql
-- Terrain type definitions (from terrain_types.json import)
CREATE TABLE terrain_types (
    key         TEXT PRIMARY KEY,
    label       TEXT NOT NULL,
    surface     TEXT NOT NULL,       -- enum: solid, platform, slope_up, slope_down, empty
    elevation   INTEGER NOT NULL,
    traction    TEXT NOT NULL DEFAULT 'normal',  -- normal, ice, mud, tarpit, rail
    color       TEXT NOT NULL        -- hex #RRGGBB
);

-- Entity definitions (from entity_defs.json import)
CREATE TABLE entity_defs (
    key         TEXT PRIMARY KEY,
    data        TEXT NOT NULL        -- full JSONC blob (stats, dimensions, modifiers, etc.)
);

-- One row per screen in the world
-- width_tiles/height_tiles default to GridConfig.max_tiles_per_screen_x/y
-- sourced from TDD_Tiles § Grid Dimensions via TDD_GM-Config
CREATE TABLE screens (
    screen_id           INTEGER PRIMARY KEY,
    width_tiles         INTEGER NOT NULL DEFAULT 30,
    height_tiles        INTEGER NOT NULL DEFAULT 16,
    elevation_floor     INTEGER NOT NULL DEFAULT 0,
    elevation_ceiling   INTEGER NOT NULL DEFAULT 4
);

-- Tile grid — one row per painted tile
CREATE TABLE tiles (
    screen_id   INTEGER NOT NULL,
    x           INTEGER NOT NULL,
    y           INTEGER NOT NULL,
    terrain_key TEXT NOT NULL,
    PRIMARY KEY (screen_id, x, y),
    FOREIGN KEY (screen_id) REFERENCES screens(screen_id),
    FOREIGN KEY (terrain_key) REFERENCES terrain_types(key)
);

-- Placed entities — one row per instance
CREATE TABLE placed_entities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    screen_id   INTEGER NOT NULL,
    entity_key  TEXT NOT NULL,
    tile_x      INTEGER NOT NULL,
    tile_y      REAL NOT NULL,       -- fractional allowed (e.g. 1.5 tiles height)
    rotation    REAL NOT NULL DEFAULT 0.0,
    properties  TEXT,                -- optional JSON overrides
    FOREIGN KEY (screen_id) REFERENCES screens(screen_id),
    FOREIGN KEY (entity_key) REFERENCES entity_defs(key)
);

-- Schema version for migration
CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
INSERT INTO meta (key, value) VALUES ('version', '0.1.0');
```

### Interchange Format: JSON / JSONC Files

JSON files are **import/export only** — not used for live editing. The editor reads/writes the SQLite3 DB; JSON is for version control diffs, sharing individual components, or bootstrapping from scratch.

| File | Import Action | Export Action |
|------|--------------|---------------|
| `terrain_types.json` | Replaces terrain_types table | Dumps terrain_types table |
| `entity_defs.json` | Replaces entity_defs table | Dumps entity_defs table |
| `screen_{id}.json` | Replaces tiles + placed_entities for one screen (legacy)` | Dumps one screen's data |
| `{world}.zip` | Replaces the whole map (all screens + shared tile bank) | Dumps the whole world (World Archive, default) |
| `world.json` | Points to the active world `.zip` | Records the active world `.zip` path |

### Directory Layout

```
my_project/
├── my_project.sqlite3    # Primary SQLite3 file — all data
└── export/                    # JSON interchange (generated on export)
    ├── terrain_types.json
    ├── entity_defs.json
    ├── world.json
    ├── screen_1.json
    └── screen_2.json
```

The `export/` directory is optional and only present after the user triggers Export. The editor works entirely from the `.sqlite3` file.

### UI Flow

| Action | Behavior |
|--------|----------|
| **New** | Close current project. If dirty, prompt Save/Cancel/Discard. Open empty state with a single screen (dimensions from `GridConfig.max_tiles_per_screen_x/y`, defined in [TDD_Tiles § Grid Dimensions](TDD_Tiles#grid-dimensions) via [TDD_GM-Config](TDD_GM-Config)). |
| **Open** | File dialog filtered to `*.sqlite3`. If dirty, prompt first. Load SQLite3 into memory, validate schema, populate all editor tabs. |
| **Save** | Write current in-memory state to the existing `.sqlite3` file. If no file is open (never saved), redirect to **Save As**. |
| **Save As** | File dialog to pick a new `.sqlite3` path. Copy current DB if re-saving, or create fresh. |
| **Export** | Write all JSON interchange files to `export/` subdirectory next to the `.sqlite3` file. |
| **Import** | File dialog for JSON. Parse into in-memory data, merge into current project (overwrite on key collision). Mark dirty. |

### Dirty Flag

- A boolean `is_dirty` on `main.gd` — set `true` on any edit in any editor tab
- Reset to `false` after Save
- On close/new/open, if dirty, show confirmation dialog: `"Save changes to <project name> before closing?"` (Save / Cancel / Discard)
- Title bar shows: `"SSTD World Editor — My Project [unsaved]"` when dirty

### Auto-Save Timer

- 5-minute interval after the last edit (debounced)
- Only triggers if `is_dirty` is `true`
- Saves to the current `.sqlite3` file path
- A brief toast notification: `"Auto-saved at 14:32"`

---

## Tile Dimension Versioning & Porting

### Problem

Every project stores tile coordinates (x, y) in `ScreenFile.tiles[]` and `ScreenFile.placed_entities[]`. These coordinates are **interpreted** through the `GridConfig.tile_width_in_pixels` and `tile_height_in_pixels` values. If tile dimensions change between GM Config versions, the same (5, 3) tile represents different physical pixels, breaking screen stitching and placement density.

### Source of Truth

The editor reads grid dimensions from a **project-local `GridConfig`** (stored in the SQLite3 `meta` table or JSON metadata, constant definitions from [TDD_Tiles § Grid Dimensions](TDD_Tiles#grid-dimensions) sourced via [TDD_GM-Config](TDD_GM-Config)), **not** hardcoded constants:

```json
{
  "max_tiles_per_screen_x": 60,
  "max_tiles_per_screen_y": 33,
  "tile_width_in_pixels": 32,
  "tile_height_in_pixels": 32,
  "max_viewport_pixels_x": 1920,
  "max_viewport_pixels_y": 1080
}
```

GDScript editors receive `tile_size`, `grid_w`, `grid_h` from `main.gd` (loaded from the bridge which reads from the project's `GridConfig`, itself sourced from [TDD_Tiles § Grid Dimensions](TDD_Tiles#grid-dimensions) / [TDD_GM-Config](TDD_GM-Config)). All drawing and input code uses these runtime values — no hardcoded tile sizes.

### Schema Versioning

| Field | Semantics |
|-------|-----------|
| `version` | Schema version string (e.g. `"0.1.0"`) |
| `tile_width_px` | Tile pixel width at save time |
| `tile_height_px` | Tile pixel height at save time |

The `ScreenFile` stores `tile_width_px` and `tile_height_px` alongside the grid data. On load, the bridge checks:

1. **Same major version, same tile dimensions** → Load normally.
2. **Same major version, different tile dimensions** → Emit a `VERSION_MISMATCH` warning with the saved dimensions. Offer to **port** (rescale coordinates via `new_size / old_size` ratio).
3. **Different major version** → Reject load with `StorageError::UnsupportedVersion`. Require the user to run a standalone porting tool.

### Porting Algorithm

When porting from `(old_w, old_h)` to `(new_w, new_h)`:

```
scale_x = new_w / old_w
scale_y = new_h / old_h

For each tile:
  new_x = floor(tile.x * scale_x)
  new_y = floor(tile.y * scale_y)

For each entity placement:
  new_x = floor(entity.world_tile_x * scale_x)
  new_y = floor(entity.world_tile_y * scale_y)
```

The ported file is flagged with `ported_from: { tile_width_px: old_w, tile_height_px: old_h, schema_version: old_ver }` in metadata. This allows reverting or auditing.

### Bridge API

```rust
#[func]
fn get_grid_config(&self) -> GString {
    let config = GridConfig::default(); // or from project meta
    GString::from(serde_json::to_string(&config).unwrap())
}

#[func]
fn check_dimension_compatibility(&self, screen_json: GString) -> GString {
    // Returns { "compatible": true/false, "saved_px": {...}, "current_px": {...}, "message": "..." }
}
```

### GDScript Integration

```gdscript
# main.gd loads config and distributes to editors
func _ready() -> void:
    _load_bridge()
    _load_grid_config()
    for ed in [terrain_editor, entity_editor, map_editor, placement_editor, simulator]:
        if ed.has_method("set_grid_config"):
            ed.set_grid_config(_grid_config)

# Each editor replaces:
#   const TILE_SIZE := 48   →  var _tile_size: int
#   const GRID_W := 30      →  var _grid_w: int
#   const GRID_H := 16      →  var _grid_h: int
```

---

## Godot Project Setup

```
editor/
├── project.godot
├── scenes/
│   ├── main.tscn              # Tab container switching between 5 editors
│   ├── terrain_editor.tscn    # Tab 1
│   ├── entity_editor.tscn     # Tab 2
│   ├── map_editor.tscn        # Tab 3 (uses TileGridDisplay Control + TileSet palette)
│   ├── placement_editor.tscn  # Tab 4
│   ├── simulator.tscn         # Tab 5 (uses Control + draw)
│   └── screen_minimap_dialog.tscn  # Screen grid picker (move/clone)
├── scripts/
│   ├── main.gd                # Tab switching, save/load orchestration
│   ├── terrain_editor.gd      # TerrainEditor UI logic
│   ├── entity_editor.gd       # EntityEditor UI logic
│   ├── map_editor.gd          # MapEditor — TileMap paint logic
│   ├── placement_editor.gd    # PlacementEditor — entity snap + validation
│   ├── simulator.gd           # Simulator — render engine state each tick
│   ├── screen_store.gd        # ScreenStore — world.json registry + cache
│   └── screen_minimap.gd      # ScreenMinimap — 2D screen-grid picker Control
├── tests/
│   └── test_screen_store.gd   # Regression runner (screen ops, apply/restore)
└── rust/                      # Compiled GDExtension library
    └── editor_bridge.gdextension
```

### Rust-GDScript Bridge (gdext)

Communication between GDScript (UI) and sstd-core (data/physics) uses **gdext** (`godot` crate). A dedicated bridge crate `crates/sstd-editor-bridge/` compiles to a shared library that Godot loads via `editor_bridge.gdextension`.

Architecture:

```
GDScript (UI)                  sstd-editor-bridge (gdext)     sstd-core (lib)
┌──────────────────────┐       ┌────────────────────────┐     ┌──────────────┐
│ main.gd               │       │ EditorBridge (Godot node) │     │ terrain.rs   │
│   on_tick() ─────────call──▶ │   fn simulate_tick()      │──▶│ entity.rs    │
│   save_project() ───call──▶ │   fn save_db()             │──▶│ map.rs       │
│   validate_entity()─call──▶ │   fn validate()            │──▶│ storage.rs   │
│   export_json() ────call──▶ │   fn export_json()         │──▶│ error.rs     │
└──────────────────────┘       └────────────────────────┘     └──────────────┘
```

**Data across the boundary** is serialized as JSON strings. GDScript passes and receives plain strings — no complex type marshaling. The bridge parses with `serde_json` into sstd-core structs, computes, and serializes the result back.

**Crate dependencies:**

```
sstd-core          # pure Rust, no Godot dependency
sstd-editor-bridge # depends on: sstd-core, gdext (godot-bindings)
```

### GDExtension Entry Point

The bridge registers a Godot `Node` class `SstdBridge` that GDScript loads (the `Sstd` prefix avoids Godot's implicit name filtering on `Editor*` classes):

```rust
use godot::prelude::*;

struct SstdEditorBridge;

#[gdextension]
unsafe impl ExtensionLibrary for SstdEditorBridge {}

#[derive(GodotClass)]
#[class(init, base=Node)]
struct SstdBridge {
    base: Base<Node>,
}

#[godot_api]
impl SstdBridge {
    #[func]
    fn validate_placement(&self, map_json: GString, entity_key: GString, tile_x: i32, tile_y: i32) -> GString {
        // Parse JSON → sstd-core structs → validate → return JSON result
        let result = validate_placement_impl(map_json.to_string(), entity_key.to_string(), tile_x, tile_y);
        GString::from(result.as_str())
    }

    #[func]
    fn import_terrain_types(&self, json: GString) -> GString {
        // Validate + parse terrain_types.json
    }

    #[func]
    fn import_entity_defs(&self, json: GString) -> GString {
        // Validate + parse entity_defs.json
    }

    #[func]
    fn import_screen(&self, json: GString) -> GString {
        // Validate + parse screen_{id}.json
    }

    #[func]
    fn validate_screen(&self, json: GString) -> GString {
        // Validate screen data, return {"valid": true/false, "messages": [...]}
    }
}
```

GDScript usage:

```gdscript
var bridge = load("res://rust/editor_bridge.gdextension").new()
var result = bridge.validate_placement(map_json, "arrow_tower", 5, 3)
var data = JSON.parse_string(result)
```

### Build

```bash
./scripts/build-bridge.sh          # debug build + copy to editor/rust/
./scripts/build-bridge.sh --release # release build
```

---

## Implementation Order

| Step | Component | Status |
|------|-----------|--------|
| 1 | sstd-core data model + storage | **Done** — `crates/sstd-core/` with terrain, entity, map, storage, error modules; 10 unit tests pass |
| 2 | Editor 1: Terrain Tile Editor | **Done** — `editor/scenes/terrain_editor.tscn` + `editor/scripts/terrain_editor.gd`; 7 default tiles, property panel, import/export JSON, bridge validation |
| 3 | Editor 3: Map Editor | **Done** — `editor/scenes/map_editor.tscn` + `editor/scripts/map_editor.gd` + `editor/scripts/tile_grid_display.gd`; TileGrid draw, terrain palette + TileSet palette, spritesheet+flip rendering, screen nav, import/export, flip keybinds (X/Y) |
| 4 | Editor 2: Entity Tile Editor | **Done** — `editor/scenes/entity_editor.tscn` + `editor/scripts/entity_editor.gd`; 12 entity classes, 6 elements, full stat editor, 7 defaults |
| 5 | Editor 4: Entity Placement | **Done** — `editor/scenes/placement_editor.tscn` + `editor/scripts/placement_editor.gd` + `editor/scripts/placement_grid_display.gd`; entity palette, click-to-place/right-click-remove, terrain-aware validation, import map |
| 5b | Multi-screen + HUD | **Done** — `ScreenStore` (`world.json` registry), `ScreenMinimap` dialog, add/delete/move/clone, status HUD, `editor/tests/test_screen_store.gd` (issue #1) |
| 6 | sstd-core physics engine | **Planned (Phase 2)** — `physics.rs` |
| 7 | Editor 5: Simulator | **Planned (Phase 2)** |

Steps 1-5 can be built and tested independently. Step 6+7 depend on the data model being stable.

---

## Phase 2: Autonomous Entities, AI Simulator & Spawn System

Phase 1 validates the static editor toolchain (tiles, entity defs, map painting, placement, deterministic physics). Phase 2 introduces **autonomous behavior** — entities that move, target, and act on their own, plus a wave spawner to drive simulation.

### New Editors

| # | Component | Description |
|---|-----------|-------------|
| 6 | **Autonomous Entity Editor** | Define entity AI behaviors (movement patterns, targeting priority, action triggers) |
| 7 | **Spawn Point Editor** | Place spawn gates on the map, configure wave compositions |
| — | **Simulator v2** | Upgrade Editor 5 to run autonomous behaviors + wave spawning |

### Editor 6: Autonomous Entity Editor

Extends the entity editor from Phase 1 with behavior configuration. Each autonomous entity has an AI profile attached to its entity def.

```
┌──────────────────────────────────────────────────┐
│  Autonomous Entity Editor                [Save]  │
├──────────────────────────────────────────────────┤
│  ┌──────────────────┐ ┌──────────────────────┐   │
│  │  Entity List      │ │  AI Profile          │   │
│  │                   │ │                      │   │
│  │  [player]         │ │  Movement:           │   │
│  │  [serafina]       │ │    ● path_waypoint   │   │
│  │  [minecart]       │ │    ○ free_roam       │   │
│  │  [ballista]       │ │    ○ tethered (r: 5) │   │
│  │  [catapult]       │ │    ○ stationary      │   │
│  │  [barracks]       │ │                      │   │
│  │  [mercenary]      │ │  Targeting:          │   │
│  │  [goblin]         │ │    ○ nearest         │   │
│  │  [troll]          │ │    ● weakest         │   │
│  │  [+ New]          │ │    ○ strongest       │   │
│  └──────────────────┘ │    ○ zone             │   │
│                        │                      │   │
│  ┌──────────────────┐  │  Action:             │   │
│  │  Base Attributes  │  │    ● fire_at_target  │   │
│  │                   │  │    ○ charge_toward   │   │
│  │  HP:   800        │  │    ○ patrol_loop     │   │
│  │  Speed: 320 pps   │  │    ○ flee_on_low_hp  │   │
│  │  Range: 5 tiles   │  │                      │   │
│  │  Damage: 150      │  │  Faction:            │   │
│  │  Element: phys    │  │    [player] [enemy]  │   │
│  └──────────────────┘  └──────────────────────┘   │
└──────────────────────────────────────────────────┘
```

**AI Profile attributes added to entity def** — stat values and thresholds are sourced from [TDD_GM-Config](TDD_GM-Config); AI-specific parameters are in [TDD_AI-Director § GM Config Parameters](TDD_AI-Director#gm-config-parameters):

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `movement_mode` | enum | `path_waypoint` | How entity navigates (`stationary`, `path_waypoint`, `free_roam`, `tethered`, `charge`) |
| `target_priority` | enum | `nearest` | Target selection (`nearest`, `weakest`, `strongest`, `zone`, `closest_to_goal`) |
| `action_type` | enum | `fire_at_target` | What entity does when in range (`fire_at_target`, `charge_toward`, `melee_attack`, `heal_ally`, `patrol_loop`) |
| `faction` | enum | `player` | Allegiance (`player`, `enemy`, `neutral`, `wild`) |
| `tether_radius_tiles` | int | `5` | Max distance from spawn/waypoint before returning (0 = unlimited) |
| `flee_threshold_hp` | float | `0.2` | HP fraction below which entity flees (0 = never flee) |
| `behavior_script` | string | `"archer_guard"` | Named script (TypeScript or JSON) defining entity's behavior FSM — movement, targeting, actions. Simple/trivial per-entity; heavy logic lives in AI Director. If omitted, engine uses class-default behavior. |

### Editor 7: Spawn Point & Wave Editor

Define where enemies enter the map and configure wave compositions for simulation.

```
┌──────────────────────────────────────────────────┐
│  Spawn & Wave Editor                     [Save]  │
├──────────────────────────────────────────────────┤
│  ┌────────────────────┐ ┌──────────────────────┐ │
│  │  Map View           │ │  Wave Config (selected)│
│  │                     │ │                      │ │
│  │  ███░░░░█░░░░░░░   │ │  Wave: [1] [2] [3]   │ │
│  │  ██░░░░█░░░░░░░░   │ │  [+ Add Wave]         │ │
│  │  █░░░░░█░░░░░░░░   │ │                      │ │
│  │  ░░░░🚪░░░░░░░░░░   │ │  Spawns:             │ │
│  │  ░░░░░░░░░░░░░░░░   │ │  ├─ goblin ×5        │ │
│  │  ░░░░░░░░████░░░░   │ │  ├─ troll ×1         │ │
│  │  ░░░░░░░░█░░██░░░   │ │  └─ shaman ×2        │ │
│  │  ░░░░░░░█░░░░█░░░   │ │                      │ │
│  │  ░░░░░░█░░░░░░█░░   │ │  Delay: 60 ticks     │ │
│  │  ░░░░░░░░░░░░░░░░   │ │  Interval: 120 ticks │ │
│  │                     │ │  Max concurrent: 10   │ │
│  │  [🚪 Spawn Gate]    │ └──────────────────────┘ │
│  │  Click map to place │                         │
│  └────────────────────┘                         │
└──────────────────────────────────────────────────┘
```

**Spawn gate** — a map-placed tile entity that emits enemy waves. Timing values (intervals, tick counts) are sourced from [TDD_GM-Config](TDD_GM-Config); wave-spawning parameters are in [TDD_AI-Director § GM Config Parameters](TDD_AI-Director#gm-config-parameters).

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `world_tile_x/y` | int | `(0, 7)` | Gate position on map |
| `direction` | enum | `right` | Direction enemies face on spawn |
| `spawn_interval_ticks` | int | `120` | Ticks between individual spawns within a wave |
| `max_concurrent` | int | `10` | Max alive entities from this gate before spawn pauses |

**Wave composition** (attached to each screen or scenario):

```json
{
  "waves": [
    {
      "wave_number": 1,
      "groups": [
        {"entity_key": "goblin", "count": 5},
        {"entity_key": "troll",  "count": 1}
      ],
      "gate_id": 0,
      "delay_ticks": 60,
      "spawn_interval_ticks": 30
    },
    {
      "wave_number": 2,
      "groups": [
        {"entity_key": "shaman", "count": 2},
        {"entity_key": "goblin", "count": 8}
      ],
      "gate_id": 0,
      "delay_ticks": 120,
      "spawn_interval_ticks": 20
    }
  ],
  "spawn_gates": [
    {"id": 0, "world_tile_x": 0, "world_tile_y": 7, "direction": "right", "spawn_interval_ticks": 120, "max_concurrent": 10}
  ]
}
```

### Simulator v2 (Phase 2)

Upgrade the Phase 1 physics engine (in `sstd-core`) to run full autonomous behavior. The Simulator remains the same thin renderer over sstd-core — all new logic lives in the engine crate, available to editor, standalone game, and gRPC server alike.

**New systems enabled in sstd-core:**

| System | What It Does | Source |
|--------|-------------|--------|
| **AI Director** | Composes waves from config, spawns at gates on timer | Wave + spawn config |
| **Pathfinding** | Entities follow waypoint routes; at fork joints, pick by priority rule (nearest/weakest enemy) | Entity AI profile |
| **Targeting** | Entities select targets per priority rule | Entity AI profile |
| **Faction combat** | Player-aligned vs enemy-aligned entities fight | Entity faction |
| **Waypoint following** | Entities patrol between assigned waypoints | Waypoint system |
| **Spawn queue** | Gate emits entities with configurable delay/interval | Wave config |
| **Victory/defeat** | Sim ends when all waves cleared or core destroyed | Scenario rules |

**What sstd-core runs (new in v2):**
- All Phase 1 physics (movement, projectiles, collision, bounce, slopes, surfaces)
- Autonomous entity movement (waypoint-route follow, fork-priority decisions — no A*)
- Target selection and combat actions
- Wave spawning from spawn gates
- Faction-based hostility (player entities attack enemy entities)
- Damage, destruction, and removal

**What sstd-core does NOT run (future scope):**
- Support staff skill tree effects (buff/debuff from character abilities)
- Player input (WASD movement, active abilities)
- Economy/resource management (mining, crafting, ExP)
- Meta-progression (gacha, leveling, unlocks)

### Implementation Order (Phase 2)

| Step | Component | What It Enables |
|------|-----------|-----------------|
| 8 | AI profile fields on entity def | Define autonomous behavior per entity type |
| 9 | Editor 6: Autonomous Entity Editor | Configure AI profiles in the UI |
| 10 | Waypoint-route system + fork-priority AI | Entities navigate side-scroll corridors via waypoint chains |
| 11 | Targeting + combat AI | Entities select targets and fight |
| 12 | Spawn gate + wave config schema | Define where and what spawns |
| 13 | Editor 7: Spawn Point & Wave Editor | Place spawn gates, configure waves in UI |
| 14 | Wave spawner engine | Gate emits entities per wave config |
| 15 | Simulator v2 | Full autonomous simulation |

---

## Editor Persistence Paths & Config Keys

All runtime writes live under a single per-user base so `res://` stays read-only
in a packaged build (issue #54). Base dir default: `user://data`
(`main.gd USER_DATA_DIR`, globalized onto `XDG_DATA_HOME`). A command-line-only
override is planned, not done (issue #57).

| Path | Value | Derivation | SQLite-configurable? |
|------|-------|-----------|----------------------|
| ConfigStore DB | `user://data/config/sstd_config.sqlite3` | `USER_DATA_DIR` + `config/` | No (it is the DB file) |
| Boot world pointer | `user://data/world.json` | `defaults.world_json_path` (const default; override wins) | Yes — `defaults.world_json_path` |
| Save-dialog file name | `world.zip` | `defaults.world_file_name` (const default; override wins) | Yes — `defaults.world_file_name` |
| Save/load dialog start dir | (empty) | `defaults.file_dialog_dir` | Yes — `defaults.file_dialog_dir` |
| Tile / stamp cache | `user://data/tiles` | `USER_DATA_DIR` + `tiles` (`map_editor._tiles_write_dir`) | No (no config key) |

The editor-behavior overrides are the `defaults.*` keys (issue #55), seeded into
the ConfigStore at boot and persisted; user overrides win over the const
defaults. Reads prefer the per-user dirs, then the read-only `res://` built-ins.
The data base dir override is tracked in issue #57.

## gRPC Integration

The editor optionally exposes a gRPC API for **external clients** (AI agents, CI/headless tests, multiplayer coordinator). The Godot UI never uses gRPC internally — all local editor tabs and the Simulator call sstd-core directly via the `SstdBridge`. The gRPC server wraps the same sstd-core API for remote access.

The server runs as a background thread within the editor process, or as a standalone headless binary (`sstd-headless`). This makes the game playable as a standalone binary (no gRPC needed) while still supporting remote control.

### Crate: `sstd-grpc`

```
crates/
└── sstd-grpc/
    ├── Cargo.toml                  # tonic, prost, sstd-core, tokio
    ├── proto/
    │   └── sstd_editor.proto       # Service + message definitions
    └── src/
        ├── lib.rs                  # Re-exports
        ├── server.rs               # tonic Server impl (start/stop lifecycle)
        ├── client.rs               # tonic Client impl (for headless tooling)
        └── conversion.rs           # proto ↔ sstd-core struct conversions
```

### Proto Definition

```protobuf
syntax = "proto3";
package sstd;

service WorldEditor {
  // --- Queries ---
  rpc GetWorldInfo(Empty) returns (WorldInfo);
  rpc GetScreen(ScreenRequest) returns (ScreenData);
  rpc GetTerrainTypes(Empty) returns (TerrainTypeList);
  rpc GetEntityDefs(Empty) returns (EntityDefList);

  // --- Mutations ---
  rpc PlaceEntity(PlacementRequest) returns (PlacementResponse);
  rpc RemoveEntity(EntityRef) returns (Empty);
  rpc ModifyTerrain(ModifyTerrainRequest) returns (Empty);

  // --- Simulation ---
  rpc StepSimulation(StepRequest) returns (StepResult);
  rpc ResetSimulation(Empty) returns (Empty);
  rpc GetSimState(Empty) returns (SimState);

  // --- File I/O ---
  rpc OpenProject(FilePath) returns (OpenResult);
  rpc SaveProject(FilePath) returns (Empty);
  rpc ExportJson(FilePath) returns (Empty);
  rpc ImportJson(FilePath) returns (ImportResult);
}

message Empty {}

message FilePath {
  string path = 1;
}

message OpenResult {
  bool success = 1;
  string error = 2;
  WorldInfo info = 3;
}

message ImportResult {
  bool success = 1;
  string error = 2;
  int32 items_imported = 3;
}

message WorldInfo {
  string name = 1;
  int32 screen_count = 2;
  string schema_version = 3;
}

message ScreenRequest {
  int32 screen_id = 1;
}

message ScreenData {
  int32 screen_id = 1;
  int32 width_tiles = 2;
  int32 height_tiles = 3;
  int32 elevation_floor = 4;
  int32 elevation_ceiling = 5;
  repeated TileEntry tiles = 6;
  repeated PlacedEntity entities = 7;
}

message TileEntry {
  int32 x = 1;
  int32 y = 2;
  string terrain_key = 3;
}

message PlacedEntity {
  string entity_key = 1;
  int32 tile_x = 2;
  float tile_y = 3;
  float rotation = 4;
}

message TerrainTypeList {
  repeated TerrainTypeDef types = 1;
}

message TerrainTypeDef {
  string key = 1;
  string display_name = 2;
  bool is_walkable = 3;
  bool is_buildable = 4;
  string surface = 5;
  string hazard = 6;
  int32 elevation_tiles = 7;
  string color_hex = 8;
}

message EntityDefList {
  repeated EntityDefEntry entities = 1;
}

message EntityDefEntry {
  string key = 1;
  string class = 2;
  double width_tiles = 3;
  double height_tiles = 4;
  int32 max_hp = 5;
  int32 speed_pps = 6;
  int32 attack_range_tiles = 7;
  int32 attack_power = 8;
  string element = 9;
  int32 action_cooldown_ticks = 10;
  string projectile_type = 11;
  bool requires_ground = 12;
  bool requires_ceiling = 13;
}

message PlacementRequest {
  int32 screen_id = 1;
  string entity_key = 2;
  int32 tile_x = 3;
  float tile_y = 4;
  float rotation = 5;
}

message PlacementResponse {
  bool valid = 1;
  string error = 2;
}

message EntityRef {
  int32 screen_id = 1;
  string entity_key = 2;
  int32 tile_x = 3;
  int32 tile_y = 4;
}

message ModifyTerrainRequest {
  int32 screen_id = 1;
  int32 tile_x = 2;
  int32 tile_y = 3;
  string terrain_key = 4;
}

message StepRequest {
  int32 tick_count = 1;       // number of ticks to advance
}

message StepResult {
  repeated SimEvent events = 1;
}

message SimEvent {
  string event_type = 1;      // "damage" | "destroy" | "bounce" | "spawn"
  string description = 2;
}

message SimState {
  repeated EntitySnapshot entities = 1;
}

message EntitySnapshot {
  string entity_key = 1;
  float pixel_x = 2;
  float pixel_y = 3;
  int32 current_hp = 4;
  string state = 5;           // "active" | "disabled" | "destroyed"
}
```

### Server Lifecycle

The gRPC server runs on a background threadpool (tokio multi-thread runtime), started when the editor launches and stopped on exit.

```
Editor process (single binary — local calls direct, gRPC for remote only)
┌──────────────────────────────────────────────────────────────────┐
│  Main Thread (Godot UI)           │  gRPC Thread (tokio) — optional │
│                                    │                                │
│  Simulator.StepSimulation(N) ──▶ SstdBridge ──▶ sstd-core          │
│  TerrainEditor.Save() ──────────▶ SstdBridge ──▶ sstd-core          │
│  MapEditor.Import() ────────────▶ SstdBridge ──▶ sstd-core          │
│                                    │                                │
│  (All local calls go through       │  External client ── gRPC ──▶  │
│   the bridge, never gRPC)          │  WorldEditorImpl ──▶ sstd-core │
│                                    │                                │
│  Bridge.stop() ──────────────────▶│  graceful shutdown             │
│                                    │  State: Arc<RwLock<           │
│  Standalone game mode:            │    EditorState>                │
│  Same binary, no editor UI,        │  (shared with bridge — same   │
│  same sstd-core engine             │   memory, no serialization)   │
└────────────────────────────────────────────────────────────────────┘
```

**State access:** The gRPC handler holds an `Arc<RwLock<EditorState>>` shared with the bridge. The main thread (GDScript calls) and gRPC threads access the same state. Lock contention is minimal — most calls are short-lived reads.

### Port Configuration

| Mode | Port | Config |
|------|------|--------|
| Editor embedded | `50051` | Default, configurable via `EditorSettings` |
| Headless binary | `50051` | Same default, overridable via `--port` CLI arg |

### Headless Mode

A standalone binary `sstd-headless` that starts the gRPC server without the Godot UI. Useful for:

- CI/CD test suites (load a project, run simulations, assert results)
- AI agent training (batch simulation with no rendering)
- Multi-instance load testing

```
crates/sstd-headless/
├── Cargo.toml          # sstd-grpc, sstd-core, clap
└── src/
    └── main.rs          # CLI: --project path --port 50051
```

```bash
# Usage
cargo run -p sstd-headless -- --project my_map.sstd_project --port 50051
```

### Multi-Client / AI Agent Architecture

The gRPC server is **client-agnostic** — it does not distinguish between a human in the Godot UI, an AI bot, a CI script, or another editor instance. All clients send the same commands (`PlaceEntity`, `StepSimulation`, `ModifyTerrain`, etc.) and receive the same responses.

**AI bot sees what a player sees.** An AI bot does not get god-view access to the full game state. It operates through the same interface a human player uses:

- **Camera viewport** — the AI queries what tiles and entities are visible in its current viewport (same as the human's screen). It cannot see off-screen entities.
- **Mini-map** — the AI reads the same mini-map data the player sees: explored terrain, visible enemy blips, objective markers.
- **Actions are click/scroll** — the AI issues commands like "scroll to (screen_x, screen_y)" and "click at (viewport_x, viewport_y)" rather than directly injecting state. The server translates these to game actions.
- **Recognition** — the AI identifies objects visible on screen (enemy type, HP bar, terrain color) just as a player would by reading the visual state returned by the server.

This means an AI bot trained to play the game can be tested against a human opponent without either side having an unfair information advantage. Both see the same viewport data; both issue the same kind of actions.

**Two tiers of gRPC access:**

| Tier | Scope | Clients | RPCs |
|------|-------|---------|------|
| **Play** | What a player can see/do | AI play bots, human clients | Viewport query, mini-map, click, scroll, place entity in range |
| **Admin** | Full state access | CI scripts, editor automation, headless testing | `ModifyTerrain`, `OpenProject`, `ExportJson`, raw `PlaceEntity` |

The Admin tier is optional and guarded (localhost-only by default). The Play tier is what AI bots use in matches — they never access Admin RPCs.

**Implications:**
- **EvE / ZvZ capability** — multiple AI agents can each control a faction simultaneously via separate gRPC connections. Each bot has its own camera viewport and minimap; none can see what another bot sees unless their viewports overlap. The server applies all commands to the shared `EditorState`. No client knows another client exists.
- **Editor control** — Admin-tier AI agents can design maps, place entities, run simulations, and save projects using direct RPCs (not click/scroll simulation).
- **Authoritative server** — all state lives in the server's `Arc<RwLock<EditorState>>`. Clients are stateless command senders. This prevents desync between AI agents and the Godot renderer.

```
┌───────────────────────────────────────────────────────────────┐
│  gRPC Server (tokio background thread)                       │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Arc<RwLock<EditorState>>                                │  │
│  │                                                         │  │
│  │  world: World (terrain, entities, screens, project meta)│  │
│  │  sim_state: SimState (entity positions, HP, projectiles) │  │
│  │  engine: KinematicEngine (physics state)                 │  │
│  └──────────────────────┬──────────────────────────────────┘  │
│                         │                                     │
│       ┌─────────────────┼─────────────────┐                   │
│       ▼                 ▼                 ▼                   │
│  ┌──────────┐    ┌──────────────┐  ┌──────────────┐          │
│  │ Godot UI │    │ AI Bot       │  │ AI Bot       │          │
│  │ (bridge) │    │ (Play tier)  │  │ (Play tier)  │          │
│  │ human    │    │ faction A    │  │ faction B    │          │
│  └──────────┘    └──────────────┘  └──────────────┘          │
│  (local direct)   (viewport+click)  (viewport+click)          │
└───────────────────────────────────────────────────────────────┘
```

Admin-tier clients (CI, editor automation) connect on a separate port or with an auth token, giving them access to all RPCs including `ModifyTerrain`, `OpenProject`, etc.
```

### Use Cases vs Phase

| Use Case | Client | Mechanism | Phase |
|----------|--------|-----------|-------|
| AI agent playtesting | AI bot via gRPC | gRPC → editor server | 1 |
| CI headless test | CI runner script | gRPC → sstd-headless | 1 |
| Multi-editor sync | Another editor instance | gRPC → editor server (writes merged) | 2 |
| Live game debug | Running game client | gRPC → game server | 2 |
| Multi-agent EvE match | 2+ AI agents, one per faction | gRPC → headless, each issues commands | 2 |

### Proto Generation

The proto compile step runs in `sstd-grpc/build.rs` using `tonic-build`:

```rust
// crates/sstd-grpc/build.rs
fn main() {
    tonic_build::compile_protos("proto/sstd_editor.proto")
        .expect("proto compilation failed");
}
```

```
cargo build -p sstd-grpc    # generates sstd_editor.rs from proto
```

### Related Pages

- [gRPC Concepts](https://grpc.io/docs/what-is-grpc/introduction/) — Service definitions, HTTP/2, streaming
- [tonic docs](https://docs.rs/tonic/) — Rust gRPC implementation
- [prost docs](https://docs.rs/prost/) — Protocol Buffers for Rust

---

- [TDD_Tiles](TDD_Tiles) — TerrainTile schema, coordinate system, tile-affecting entities
- [TDD_Physics](TDD_Physics) — Kinematic engine spec (shared with simulator)
- [TDD_Entity-Instance-System](TDD_Entity-Instance-System) — Entity defs, stats, modifiers
- [TDD_Map-World](TDD_Map-World) — Screen structure, elevation, stitching
- [TDD_Saved-World](TDD_Saved-World) — Screen JSON schema, `world.json` registry
- [TDD_Enum-Tables](TDD_Enum-Tables) — Enum values for surface types, entity classes
- [GDD_Combat-Mechanics](GDD_Combat-Mechanics) — Damage formula, projectile types
- [TDD_SpriteSet](TDD_SpriteSet) — Entity-as-SpriteSet visual definition, animation states, SpriteFrames wrapper
