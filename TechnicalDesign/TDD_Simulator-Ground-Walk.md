# TDD: Simulator Ground Layer & Avatar Walk

> Status: Implemented (prototype)  
> Ref: [Issue #122](https://github.com/HidekiAI/sidescroll-towerdefense/issues/122)
> Code: `editor/scripts/world_view.gd` (ground table, `step_walker`, `reset_walker_on_screen`, `_frame_walker_on_entry`), `editor/scripts/world_view_ground.gd` (tile PNG draw), `editor/scripts/avatar_stickman.gd`, `editor/scripts/main.gd` (`set_camera_follow`, `refresh_ground`, `reset_walker_on_screen`, `inject_simulator_hills`), `editor/tests/test_walker_step.gd`, `editor/tests/test_walker_visibility.gd`, `editor/tests/test_slope_set.gd`, `editor/scenes/world_view.tscn` (HUD readouts for WASD hint and health indicator).

## 1. Purpose

Add a visible ground layer in the Simulator tab and a walkable avatar driven by a minimal deterministic kinematic stepper. This is a subset of [TDD_Physics](TDD_Physics): use whole-tile `is_walkable` from terrain, gravity/ground-snap/axis-block, and whole-tile slopes whose per-column tile art supplies the collision profile; no conveyors/traction/vehicles/sub-tile masks in this slice.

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
- Build one entry per WORLD PIXEL column, not per tile column: `px` ranges over the screen's pixel width.
- For each pixel column, `surface_y_px` is the first solid pixel row in that column, taken from the tile's alpha mask (`0x00` = air, any other value = collision) and offset by the tile's world row: `tile_row * tile_h_px + first_solid_row_in_tile(mask, px mod tile_w_px)`. A column with no solid pixel is the air sentinel.
- Implementation (#126): the live Simulator builds this profile in `editor/scripts/world_view.gd` through `set_terrain_masks` / `build_ground_profile` / `ground_y_at`; `sstd-core/src/physics.rs` carries the same shape for the Rust model. Both replaced the tile-row approximation `ground_y_for_column`.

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
- Rust: `cargo test -p sstd-core` — tests for the alpha profile (solid columns, void columns, the fill invariant, seam steps), `step_walker` (gravity, snap, embed lift, wall block).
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

**How the ground layer draws it (shipped in #126):** `editor/scripts/world_view_ground.gd` draws the tile PNG itself at the same world pixel position the collision samples. The polygon-per-run drawing and its skip of every `slope_up_*` tile were the reason the drawn surface and the collision surface could disagree; both were removed. The collision mask is precomputed at import into the tile data, so the draw path and both steppers read one datum and neither decodes a PNG per frame.

**Walkability and climbing:** walkability stops being a per-terrain name check. The collision question is asked per pixel: alpha `0x00` is air, any other alpha value is collision, and `surface_y(px)` is the first solid pixel row in that world pixel column. The surface therefore follows the art exactly instead of rising one tile row at a time, and there is no separate slope collider. `tools/import-tiles` already reads every tile image, so it emits the per-pixel mask, which is the seed the Collision Map view edits. The four-bit `sub_tile_mask` quadrant field is the coarser predecessor of that mask: it stays in the schema and keeps its place in [TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling) and [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution), and the paint tooling targets the per-pixel mask because 4 bits cannot express a 32-row slope edge.

**Contact Y is the tile's surface pixels (supersedes per-column snapping, issue #126):** the contact HEIGHT is not the column's tile row. `step_walker` snaps the feet onto the current column's row, which puts the avatar up to one tile row above or below the surface it is standing on, and the resulting per-column hop is exactly the defect [PostMortem/Slope-Hopping-2026-11-10](PostMortem/Slope-Hopping-2026-11-10) measured. The surface the avatar stands on is the profile array built from the tile alpha, sampled at the avatar's X with one interpolation between adjacent pixel columns, exactly as [TDD_Physics § Ground Contact & Friction Gliding](TDD_Physics#ground-contact--friction-gliding) specifies. A step survives only where the art itself has one, and its height decides between a step up and a wall. #126 replaced the per-column snap with this profile lookup; `editor/tests/test_walker_step.gd` sweeps all 224 columns of the injected run against a PNG-derived oracle and pins the 7 seams, 7 centres and the 13 px notch.

**Adjacency is the art's, not the set's (measured 2026-11-14):** the earlier claim that a set starts and ends at `ground_row` so flat ground abuts either edge holds only at the LEFT edge, because `slope_up_0` is a fully opaque 32x32 block. The run's right edge is a 96 px cliff: the last ramp column's surface is the top of row 28, the next `dirt` column's is row 31. The seams *inside* the set are not flush either. Placed at rows 31,31,30,30,29,29,28 the seven column surfaces are 992, 1005, 987, 969, 950, 932, 914, which is a 13 px drop at the first seam and then steps of 5, 0, 10, 1 and 14 px. The polygon hid all of it because the tiles were never drawn. The art is kept as-is, so these seams are what the avatar now walks, and they are the art's honest shape rather than a collision defect.

**Why not 30° exactly:** 30° has no clean integer rise/run on a square grid; it would need a repeating pattern of 7 or more columns. The 7x4 run/rise is the closest rational approximation. 45° (1:1) is also valid but steeper; 26.6° (1:2) and 18.4° (1:3) are shallower alternatives. The earlier claim that the 7x4 set's boundaries "land exactly on ground level" is refuted by the measurement in the paragraph above: only the left edge does. The rise/run ratio is a property of the intended line; where the cut tiles actually put their surface is a property of the art, and the two are measured separately.

**Legacy keys:** `hill_up` and `hill_down` predate the set. They remain listed in `CANONICAL_TERRAIN` (`editor/scripts/world_archive.gd`) because committed worlds may reference them, and `editor/tests/test_walker_visibility.gd` still exercises them, but no tile art exists for either and `inject_simulator_hills` no longer emits them. A down-slope set has not been authored.

**Regression guards:** `editor/tests/test_slope_set.gd` pins the injected keys and rows on both screens, the "second injection is a no-op" behaviour, and the mask-derived profile over the set's columns; `editor/tests/test_ground_layer_draw.gd` pins the sprite draw path; `editor/tests/test_walker_step.gd` pins the pixel-column sweep and the smooth walk.

## 8. Out of Scope
Conveyors/forced velocity, vehicles, side-wall and ceiling contact (this ticket is ground only), jumping, enemies.

Already modelled and unwired, so do not design a second channel for them: `TerrainTile` carries `surface` (`SurfaceType::Normal` / `Ice` / `Mud` with `speed_modifier()` 1.0 / 1.2 / 0.5) and `hazard` + `hazard_damage_per_tick` (lava), and `TerrainTileOverride` merges per-tile values over the prototype. Nothing in `physics.rs` or any runtime `.gd` reads either field today. The per-pixel alpha mask answers "is this solid", not "what is this"; the attribute comes from the tile the pixel belongs to, which is why the profile build keeps the tile's identity alongside its mask.

## 9. Related
- [TDD_Physics](TDD_Physics)
- [TDD_Tiles](TDD_Tiles)
- [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution)
