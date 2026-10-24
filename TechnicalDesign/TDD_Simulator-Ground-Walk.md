# TDD: Simulator Ground Layer & Avatar Walk

> Status: Draft  
> Ref: [Issue #122](https://github.com/HidekiAI/sidescroll-towerdefense/issues/122)

## 1. Purpose

Add a visible ground layer in the Simulator tab and a walkable avatar driven by a minimal deterministic kinematic stepper. This is a subset of [TDD_Physics](TDD_Physics): use whole-tile `is_walkable` from terrain, gravity/ground-snap/axis-block, with no slopes/conveyors/traction/vehicles/sub-tile masks in this slice.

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
  left: bool,
  right: bool,
  // no jump in first slice
}
```

## 3. Physics (Minimal)
Constants: `GRAVITY_PPS2 = 980.0`, `TICK_RATE` from config or 60.0.

Per frame/step:
1. **Horizontal**: apply accel/decel toward target speed from input (base `speed_pps` from avatar def or default 200). No surface multipliers.
2. **Vertical**: `vel_y += GRAVITY_PPS2 * dt`. Integrate.
3. **Collision**: check proposed position against non-walkable tiles / profile. If would intersect solid, axis-slide (resolve X then Y or Y then X) as in TDD_Physics.
4. **Ground snap**: if moving down and would pass through `ground_y_px` for feet, snap to ground and zero vertical velocity; set `grounded = true`.
5. **Wall block**: horizontal movement blocked by non-walkable tiles/edges.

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

## 7. Out of Scope
Slopes, conveyors/forced velocity, surface traction/multipliers, vehicles, sub-tile quadrant collision, jumping, enemies.

## 8. Related
- [TDD_Physics](TDD_Physics)
- [TDD_Tiles](TDD_Tiles)
- [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution)
