# TDD: Simulator Ground Layer & Avatar Walk

> Status: Implemented (prototype)  
> Ref: [Issue #122](https://github.com/HidekiAI/sidescroll-towerdefense/issues/122)
> Code: `editor/scripts/world_view.gd` (ground table, `step_walker`, `reset_walker_on_screen`, `_frame_walker_on_entry`), `editor/scripts/world_view_ground.gd` (ramp polygons), `editor/scripts/avatar_stickman.gd`, `editor/scripts/main.gd` (`set_camera_follow`, `refresh_ground`, `reset_walker_on_screen`, `inject_simulator_hills`), `editor/tests/test_walker_step.gd`, `editor/tests/test_walker_visibility.gd`, `editor/tests/test_slope_set.gd`, `editor/scenes/world_view.tscn` (HUD readouts for WASD hint and health indicator).

## 1. Purpose

Add a visible ground layer in the Simulator tab and a walkable avatar driven by a minimal deterministic kinematic stepper. This is a subset of [TDD_Physics](TDD_Physics): use whole-tile `is_walkable` from terrain, gravity/ground-snap/axis-block, and whole-tile slopes drawn as one ramp polygon per contiguous run; no conveyors/traction/vehicles/sub-tile masks in this slice.

**Slopes are in scope (added 2026-11-08):** hill terrain is whole-tile, the walkability and ground-profile code treat slope tiles like any other walkable tile, and the walker snaps onto the ramp's surface exactly as it does onto flat ground. Section 7 specifies the 7x4 set, its per-column keys and how the ground layer draws it.

**Control abstraction (TDD scope):** movement/placement/interaction are **gRPC-based** and gamepad/mouse/keyboard agnostic. Input mapping (WASD, arrows, gamepad d-pad/sticks, mouse cursor movement/left/right buttons, middle button for zoom, Q/Z or other zoom keys) is a **GDD concern**, not specified here. The TDD only defines the **minimal controllable surface** the Simulator must expose over gRPC: avatar movement in allowed directions, view scroll via cursor, left-click to place objects/entities where allowed, right-click/spacebar for interaction/confirm as wired by the input mapper. **No jump.** If there is a pitfall/void, the player must lay a **bridge** (tile-affecting entity) that is durable enough for the avatar as well as other vehicles to cross over it (per [TDD_Tiles](TDD_Tiles) §Tile-Affecting Entities: `bridge` makes air/water walkable).

**Where control lives:** avatar control is testable in **Simulator mode in the game editor** (the Simulator tab) and also applies to **actual game play when the Play button is clicked**. The transport/contract is gRPC-based so both paths share the same commands; the TDD covers the Simulator/editor surface needed to exercise it.

**Additional UI indicator (HUD):** Two readouts are drawn on the Simulator viewport for prototype usability:

| Readout | Text | Anchor | Styling |
|---|---|---|---|
| `WalkHint` | "Use WASD to move avatar" | Bottom-left, grows up | Translucent black `StyleBoxFlat` (45% alpha, radius 4, content margins 6/2), `mouse_filter = IGNORE` |
| `HealthLabel` | "HP 100" (placeholder) | Top-right, grows left | Same translucent panel, `mouse_filter = IGNORE` |

Both are children of `WorldView` declared **after** `SubViewportContainer` in `world_view.tscn` so they draw over the game canvas. The health value is a placeholder — no health system is wired to the avatar yet. The readout exists so wiring real HP later is a text assignment, not a layout change. See [GDD_Simulator-HUD](GDD_Simulator-HUD) for the game-design rationale.

## 2. Data Model

### 2.1 Ground Profile
For a given set of placed tiles (by screen+grid) and `GridConfig`:
- Build per-column world-pixel column `cx = floor(world_px / tile_w)`.
- For each column, find the **top** of the highest walkable tile at that column: `ground_y_px = (tile_row_top_y_px)` where tile is walkable; `None` = void.
- Implementation: `sstd-core/src/physics.rs` `ground_profile_px(...) -> Vec<Option<f64>>`.

### 2.2 Walker State
```rust
#[derive(Clone, Debug, Serialize, Deserialize)]
struct WalkerState {
  pos_x: f64, // world pixels
  pos_y: f64, // world pixels
  vel_x: f64, // pps
  vel_y: f64, // pps
  grounded: bool,
}
```

### 2.3 Input
```rust
#[derive(Clone, Debug, Serialize, Deserialize)]
struct WalkerInput {
  // movement axes (mapped by gamepad/keyboard/mouse)
  move_x: f64,      // -1..1
  move_y: f64,      // -1..1
  move_to_world: Option<(f64,f64)>, // click-to-move / cursor target
  scroll_vec: Option<(f64,f64)>,   // cursor-scroll / edge-scroll
  place: bool,      // left click
  alt_place: bool,  // right click (optional)
  interact: bool,   // spacebar / gamepad button
  zoom_in: bool,
  zoom_out: bool,
  // no jump in first slice
}
```

## 3. Physics (Minimal)
Constants: `GRAVITY_PPS2 = 980.0`, `TICK_RATE` from config or 60.0.

Per frame/step:
1. **Movement**: avatar moves in allowed directions from normalized axes/click targets, constrained by walkable terrain/bridges. Standard TD movement rules.
2. **Camera**: scroll via mouse cursor/edge or driven by input; zoom via middle button (optional) or Q/Z (or equivalent) as mapped; existing middle-drag/zoom remain intact.
3. **Vertical**: `vel_y += GRAVITY_PPS2 * dt`. Integrate (gravity applies).
4. **Collision**: check proposed position against non-walkable tiles / profile. If would intersect solid, axis-slide (resolve X then Y or Y then X) as in TDD_Physics.
5. **Ground snap**: if moving down and would pass through `ground_y_px` for feet, snap to ground and zero vertical velocity; set `grounded = true`.
6. **Wall/block**: movement blocked by non-walkable tiles/edges/voids. Pits (void) are not walkable — must lay a bridge (tile-affecting entity) to cross.
7. **Placement/Interaction**: left click places objects/entities if placement is valid; right click/spacebar interact/confirm as per input mapping. All routed over gRPC commands.

Whole-tile only; sub-tile masks (`sub_tile_mask`) deferred.

## 4. Bridge API
Add to `sstd-editor-bridge`:
- `#[func] walk_step(request_json: GString) -> GString`  
  Request:
```json
{
  "cam": {"x":0,"y":0,"zoom":1.0},
  "grid":{"tile_w":64,"tile_h":64,"max_x":60,"max_y":33},
  "screens": [...tiles...],
  "input":{"left":false,"right":true},
  "walker":{"pos_x":0,"pos_y":0,"vel_x":0,"vel_y":0,"grounded":false},
  "dt": 1.0/60.0
}
```
Response:
```json
{
  "walker":{"pos_x":100,"pos_y":500,"vel_x":200,"vel_y":0,"grounded":true},
  "ground_profile":{"columns":[null, 500, 500, ...]} // visible range or full
}
```

## 5. Godot Integration
- `editor/scenes/world_view.tscn`: add `GroundLayer` (Node2D) under `SubViewport/World`, and `Avatar` (Sprite2D) under `SubViewport/World`. Avatar simple colored rect/sprite.
- `editor/scripts/world_view.gd`:
  - Collect tiles from `ScreenStore` + cache/grid config.
  - On `_process` (or `_physics_process`), read input (A/D or arrows when focus not in text), build request, call bridge `walk_step`, update avatar position.
  - Draw ground in `GroundLayer._draw()`: rectangles for walkable tiles/columns in visible range.
- Keep parallax unchanged.

## 6. Testing
- Rust: `cargo test -p sstd-core` — tests for `ground_profile_px` (columns with void/walkable), `step_walker` (gravity, snap, wall block).
- GDScript: existing suites must pass (exit code). Manual check in Simulator: walk left/right, fall onto ground, stop at wall.

## 7. Slope Sets (rise/run sets that must stay whole)

**Rule:** hill terrain is authored as an indivisible **set** spanning a fixed number of columns (`run`) and a fixed vertical span (`rise`). A set may not be split or truncated: it is placed whole, flush between flat ground at its left edge and flat ground at its right edge.

The Simulator's hill uses a **7x4 slope set** (rise 4 tile rows over run 7 columns, angle ≈ 29.7°, approximating 30°). Each column carries its own terrain key, so the ground layer knows a column's position inside the ramp without consulting a neighbour.

| Column (local) | Row offset below ground | Terrain key |
|---|---|---|
| 0 | 0 (ground) | `slope_up_0` |
| 1 | 0 | `slope_up_1` |
| 2 | 1 | `slope_up_2` |
| 3 | 1 | `slope_up_3` |
| 4 | 2 | `slope_up_4` |
| 5 | 2 | `slope_up_5` |
| 6 | 3 | `slope_up_6` |
| 7+ | 0 (ground) | `dirt` |

Formula, with `ground_row = max_tiles_per_screen_y - 2` (row 31 on the 33-row screen):

```text
y = ground_row - int(4 * col / 7)      # col = 0..6
```

**Injection sites:** `editor/scripts/main.gd` `inject_simulator_hills(store)` places one set on screen `(1,0)` at local columns 0-6 and another on screen `(2,0)` at local columns 14-20. Both writes are skipped when the screen is already occupied, so loading a world never has its tiles clobbered by the boot injection.

**How the ground layer draws it:** `editor/scripts/world_view_ground.gd` collects the walkable `slope_up_*` tiles, sorts them by world column, groups them into contiguous runs, and draws **one polygon per run** whose top edge follows the 4:7 diagonal. Flat walkable tiles are drawn as rectangles. The Simulator ground layer does **not** load a tile PNG: the `{key}_{w}x{h}.png` tile lookup belongs to the map and placement editor grids (`map_editor.gd`, `tile_grid_display.gd`, `placement_grid_display.gd`), which is the terrain-authoring path, not the runtime draw path.

**Walkability and climbing:** the Simulator does not consult a per-terrain walkability table. `world_view.gd` marks a tile walkable unless its terrain is `air`, `wall` or `lava`, so every `slope_up_*` key is walkable by omission. `build_ground_column_table` takes the highest walkable tile per column, so the surface rises one tile row at a time across the set. Collision data therefore stays whole-tile: no sub-tile mask, no separate slope collider.

**Contact Y is continuous along the drawn ramp (supersedes per-column snapping, issue #126):** the whole-tile collision DATA above is unchanged, but the contact HEIGHT is not the column's tile row. `step_walker` snaps the feet onto the current column's row, which puts the avatar up to one tile row above or below the polygon it is standing on, and the resulting per-column hop is exactly the defect [PostMortem/Slope-Hopping-2026-11-10](PostMortem/Slope-Hopping-2026-11-10) measured. The surface the avatar stands on is the same line the ground layer draws, sampled at the avatar's X: one `Flat`/`Ramp` segment per run, `ground_y(pos_x)` interpolated inside a ramp, exactly as [TDD_Physics § Ground Contact & Friction Gliding](TDD_Physics#ground-contact--friction-gliding) specifies. A whole-tile step survives only at a genuine riser between two segments, where the height difference decides between a step up and a wall. Until #126 lands, the per-column snap is what the code does; this paragraph is the target the fix is measured against.

**Adjacency guarantee:** because the set starts at `ground_row` (col 0) and ends at `ground_row` (col 7), a flat ground tile can abut either edge, or another set can follow immediately: the boundary always matches ground level on both sides.

**Why not 30° exactly:** 30° has no clean integer rise/run on a square grid; it would need a repeating pattern of 7 or more columns. The 7x4 set is the closest rational approximation whose boundaries land exactly on ground level. 45° (1:1) is also valid but steeper; 26.6° (1:2) and 18.4° (1:3) are shallower alternatives with the same adjacency property.

**Legacy keys:** `hill_up` and `hill_down` predate the set. They remain listed in `CANONICAL_TERRAIN` (`editor/scripts/world_archive.gd`) because committed worlds may reference them, and `editor/tests/test_walker_visibility.gd` still exercises them, but no tile art exists for either and `inject_simulator_hills` no longer emits them. A down-slope set has not been authored.

**Regression guard:** `editor/tests/test_slope_set.gd` pins the injected keys and rows on both screens, the "second injection is a no-op" behaviour, and the ground table over the set's columns.

## 8. Out of Scope
Conveyors/forced velocity, surface traction/multipliers, vehicles, sub-tile quadrant collision, jumping, enemies.

## 9. Related
- [TDD_Physics](TDD_Physics)
- [TDD_Tiles](TDD_Tiles)
- [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution)
