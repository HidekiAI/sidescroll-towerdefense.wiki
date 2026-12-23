# TDD: SSTD Framework Prototypes (step-by-step View build)

> **Status**: Design target - prototypes not yet written.
> **Feature request**: [#268](https://github.com/HidekiAI/sidescroll-towerdefense/issues/268) (replace Godot with GPUI as the sole Rust View layer).
> **Parent architecture**: [TDD_GPUI-View](TDD_GPUI-View) (SSTD View architecture v3, Godot-free).
> **Run journal**: [Prototype-Journal](Prototype-Journal) - dated, version-pinned record of every prototype run, test result, success and failure.
> **Supersedes as build sequence**: the Godot port steps in [TDD_World-Editor](TDD_World-Editor).

## 1. What "framework, not engine" means here

SSTD's View is a side-scroller framework owned by this project, not a generic engine. It has no ECS, no generic scene tree, no tilemap abstraction and no engine-specific resource format. It has exactly four pieces:

1. A `WorldPackage` codec that reads and writes the proprietary `world.zip` plus `.tileset.json` companions.
2. One projection (`ViewState` + `Anchor` from `sstd_core::parallax`) shared by tile cells and backdrop layers.
3. One `DrawList` of typed draw items painted by GPUI `paint_image` / `paint_quad` / `paint_path`.
4. Input and tick handlers that call `sstd_core` directly for rules and physics.

The payoff is that a TileSet and a parallax layer are the same kind of thing to the renderer: a set of PNG cells plus a drawing rate, a z-order and an anchor registration. There is no engine TileMap-to-Parallax adapter, no custom-data export step and no `.tres` resource. Each prototype below isolates one of those pieces so the next one starts on a verified base.

## 2. How these prototypes connect to the existing TDD designs

Every prototype is grounded in an existing contract. The table is the cross-reference map; each page is linked once here, and later sections refer to it by name.

| Prototype | Builds on | Contract it preserves |
|---|---|---|
| P0 Atlas | [TDD_Tiles](TDD_Tiles), [TDD_Tile-Data-Structures](TDD_Tile-Data-Structures), [TDD_Tile-Art](TDD_Tile-Art), [TDD_Saved-World](TDD_Saved-World), [TDD_World-Archive](TDD_World-Archive) | 60x33 tiles at 32x32 px; `world.zip` manifest/screens/PNG atlas plus `.tileset.json` and `tile_sets.json` from #261; `TileSetEntry` fields `local_x`, `local_y`, `terrain_key`, `elevation_tiles`, `z_depth`, `sub_tile_mask` |
| P1 Camera | [TDD_Map-World](TDD_Map-World), TDD_GPUI-View | One `ViewState`/`Anchor` projection, pointer-to-tile inverse, visible-cell culling, zoom about pointer |
| P2 TileSet + parallax | [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling), [TDD_Parallax-Scrolling.Math](TDD_Parallax-Scrolling.Math), [TDD_Parallax-Scrolling.Data](TDD_Parallax-Scrolling.Data), [TDD_Parallax-Depth](TDD_Parallax-Depth), [TDD_Parallax-Background](TDD_Parallax-Background) | `place_layer` registration at the anchor for any window size; signed `Depth` (`Finite(d)` with rate `1/(1+d)`, tagged `Infinite`), x-only repeat, `fill_above`/`fill_below`, `Plane` and `draw_order` |
| P3 Walk | [TDD_Physics](TDD_Physics), [TDD_Simulator-Ground-Walk](TDD_Simulator-Ground-Walk), [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution), [TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling) | `step_walker`, `sstd_core::physics::Tile::solid_mask`, ground snap, wall block, 7x4 slope set, 4-bit `sub_tile_mask` |
| P4 Edit | [TDD_Map-Screen-Editor](TDD_Map-Screen-Editor), [TDD_Terrain-Paint-Palette](TDD_Terrain-Paint-Palette), [TDD_Tile-Reuse-and-Stamp-Groups](TDD_Tile-Reuse-and-Stamp-Groups), [TDD_Tile-Deduplication](TDD_Tile-Deduplication), [TDD_Schema-Versioning](TDD_Schema-Versioning) | `ScreenFile` tiles (`x`, `y`, `terrain`, `z_depth`, `elevation_tiles`, `sub_tile_mask`, `tile_data`), deduped 32x32 brush, archive version and companion regeneration |
| P5 Sim and shell | [TDD_Model-Migration-Rust](TDD_Model-Migration-Rust), [TDD_gRPC-Architecture](TDD_gRPC-Architecture), [TDD_Simulator-Service-Contract](TDD_Simulator-Service-Contract), [TDD_Service-Contract-And-EditorState](TDD_Service-Contract-And-EditorState), [TDD_SpriteSet](TDD_SpriteSet) | CCMV (Model in `sstd-core`, View in Rust, optional gRPC transport), five tabs plus Simulator, animation frames and entity placement |

Supporting design pages that constrain details inside the prototypes: [TDD_Entity-Instance-System](TDD_Entity-Instance-System), [TDD_Def-Overrides](TDD_Def-Overrides), [TDD_Terrain-Type-Hierarchy](TDD_Terrain-Type-Hierarchy), [TDD_Map-Hierarchy](TDD_Map-Hierarchy), [TDD_Parallax-Scrolling.Evaluation](TDD_Parallax-Scrolling.Evaluation), [TDD_Parallax-Scrolling.Verification](TDD_Parallax-Scrolling.Verification), [TDD_Parallax-Restack-2026-09-30](TDD_Parallax-Restack-2026-09-30), [TDD_GRPC-Editor-Control](TDD_GRPC-Editor-Control), [TDD_gRPC-Service-Index](TDD_gRPC-Service-Index), [TDD_GM-Config](TDD_GM-Config), [TDD_Enum-Tables](TDD_Enum-Tables).

The retired Godot-specific mechanics are recorded in Godot4-Learnings and TDD_Parallax-Scrolling.Evaluation; the prototypes do not reimplement `Parallax2D` or `TileMap`.

## 3. The unification: one DrawList, one projection

<details>
<summary>PlantUML source</summary>

```puml
@startuml
title SSTD proprietary framework - prototype pipeline
actor "Editor / Simulator" as User
participant "Input + tick\n(Rust View)" as Input
participant "WorldPackage codec\nzip + serde + PNG" as Codec
participant "DrawList builder\nvisible-cell cull + sort" as Builder
participant "sstd_core::parallax\nplace_layer (one projection)" as Proj
participant "GPUI TileCanvas\nElement / Scene" as Paint
participant "sstd_core\nphysics + terrain + config" as Core
database "world.zip\nmanifest, screens, PNGs\n*.tileset.json, stack.json" as Archive

User -> Input : pointer, keys, scroll, open/save
Input -> Codec : load_world(path) -> WorldPackage
Codec <-> Archive : read/write JSON + PNG
Input -> Core : ConfigStore::grid_config(), step_walker()
Input -> Builder : camera, active screen, brush, stack
Builder -> Proj : place_layer(view, anchor, resolved_layer)
Builder -> Builder : TileSet cells + backdrop layers\n-> ordered DrawItem
Builder -> Paint : paint(draw_list, viewport)
Paint -> Paint : paint_image / paint_quad / paint_path\nwith_content_mask
@enduml
```

</details>

![SSTD framework prototype pipeline](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/tdd-sstd-framework-prototypes/prototype-pipeline.png)

### Data structures

```rust
/// One visible tile or backdrop strip, already projected into screen pixels.
pub enum DrawItem {
    Tile {
        bounds: Bounds<Pixels>,
        image: TileImageHandle,
        flip_h: bool,
        flip_v: bool,
        sub_tile_mask: u8,
        z_depth: i32,
    },
    LayerStrip {
        bounds: Bounds<Pixels>,
        image: TileImageHandle,
        fill_above: Fill,
        fill_below: Fill,
    },
    OverlayQuad { bounds: Bounds<Pixels>, color: Rgba },
}

/// The single frame description handed to GPUI. Backdrop layers and TileSet cells
/// share this list; there is no separate tilemap pass or parallax pass.
pub struct DrawList {
    pub items: Vec<DrawItem>,
}
```

A `TileSetEntry` with `elevation_tiles` / `z_depth` / `sub_tile_mask` becomes a `DrawItem::Tile` with the same fields; a `ResolvedLayer` supplies `rate_x`, `rate_y`, `repeat_x`, `draw_order`, `fill_above` and `fill_below` to `place_layer` and produces `DrawItem::LayerStrip`. If a TileSet is authored on a backdrop layer, that layer's `rate_x`/`rate_y` feeds the very same projection: no conversion between two engine coordinate systems.

Projection for a tile cell at world pixel origin `(col * tile_w, row * tile_h)` with `ViewState` and `Anchor` is the rate-1 case of `place_layer`:

```text
screen_left = (col * tile_w - cam_center_world_px_x) * zoom + view_w_px / 2
screen_top  = (row * tile_h - cam_center_world_px_y) * zoom + view_h_px / 2
```

Both branches use `snap()` from `sstd_core::parallax`, so tile and backdrop edges round at ties identically. Complexity per frame is O(visible cells + visible backdrop copies), about 60x33 cells at 1:1 zoom regardless of world size; `Scene` batches `PolychromeSprite` quads by atlas and layer.

### PoC logic for P2 (the core proof)

```rust
/// Build one ordered DrawList from backdrop layers and screen tiles.
fn build_draw_list(
    stack: &ResolvedStack,
    anchor: &Anchor,
    view: &ViewState,
    grid: &terrain::GridConfig,
    screen: &ScreenFile,
    atlases: &AtlasBank,
) -> Result<DrawList> {
    let fn_layer_strips = |layer: &ResolvedLayer| -> Vec<DrawItem> {
        let placement = place_layer(view, anchor, layer);
        (0..placement.copy_count)
            .map(|copy| DrawItem::LayerStrip {
                bounds: bounds_for_copy(&placement, copy),
                image: atlases.layer_image(&layer.name),
                fill_above: layer.fill_above,
                fill_below: layer.fill_below,
            })
            .collect()
    };
    let fn_visible_tiles = || -> Vec<DrawItem> {
        let tile_view = view_for_rate_one(view, anchor);
        visible_cell_range(tile_view, grid).flat_map(|(col, row)| {
            screen.tile_at(col, row).and_then(|cell| {
                let image = atlases.tile_image(&cell.terrain_key)?;
                Some(DrawItem::Tile {
                    bounds: projected_tile_bounds(col, row, grid, tile_view),
                    image,
                    flip_h: cell.flip_h,
                    flip_v: cell.flip_v,
                    sub_tile_mask: cell.sub_tile_mask,
                    z_depth: cell.z_depth,
                })
            })
        }).collect()
    };

    let items = stack.layers.iter().flat_map(fn_layer_strips)
        .chain(fn_visible_tiles())
        .collect();
    Ok(DrawList { items })
}
```

`view_for_rate_one` is not a second formula: it calls `place_layer` with a rate-1 descriptor and derives the tile origin from the returned placement, so tile and backdrop code cannot drift apart. `Bounds<Pixels>` and `DrawItem` are the exact seam between the framework and GPUI's `paint_image` / `paint_quad` / `paint_path`.

## 4. Prototype ladder

Each prototype is a standalone binary under `prototypes/` in the code repo, with in-source `#[cfg(test)]` assertions and, where pixels matter, one real-display capture on `DISPLAY=:0.0` (not headless). No prototype adds a dependency on an engine or a generic framework crate. Every run, pass or fail, is appended to Prototype-Journal with the pinned `gpui` version so upgrade behaviour stays comparable.

| Step | Prototype | Implementation scope | Falsifiable gate |
|---|---|---|---|
| 1 | **P0 Atlas** | `WorldPackage` codec for `world.zip` + `.tileset.json` + `tile_sets.json`; decode PNG atlas into one tile per `terrain_key`; GPUI window painting a 60x33 screen from `ConfigStore::grid_config()` (60x33, 32 px, never `terrain::GridConfig::default()` which still holds legacy 30x16/64 px) | Real-display frame has non-background pixels in the expected tile region; changing one `terrain_key` or path changes the pixels; a blank canvas fails. Mutating a companion `.tileset.json` dimension makes the codec reject with a logged reason |
| 2 | **P1 Camera** | `ViewState`/`Anchor` camera, `offset` + `zoom`, zoom about pointer, pointer-to-tile inverse, visible-cell cull | Pointer-to-tile round-trip matches painted bounds at 1:1 and zoomed scales; flipping the offset sign or dropping culling turns the guard red |
| 3 | **P2 TileSet + parallax** | One `DrawList` for `ResolvedStack` layers and TileSet cells via `place_layer`; `Depth::Finite` / `Depth::Infinite`, x-only repeat, `fill_above` / `fill_below`, `Plane`, `draw_order`, `elevation_tiles`, `z_depth`, `sub_tile_mask`; one TileSet drawn on a `rate < 1` layer | At the anchor, all layers register at 1920x1080, 1280x720 and 800x600 with 0 px drift; a TileSet tile on a `rate < 1` layer moves at that layer's rate, not at 1; changing a rate or an anchor shifts pixels as predicted |
| 4 | **P3 Walk** | `step_walker` over `sstd_core::physics::Tile` with `solid_mask`; camera follows `WalkerState`; `sub_tile_mask` resolution for collisions | Ground snap, wall block and 7x4 slope set parity with the existing GDScript guards in TDD_Simulator-Ground-Walk; dropping `solid_mask` from the tile feed makes the guard red |
| 5 | **P4 Edit** | Brush, placement cursor, `flip_h`/`flip_v`, typed `tile_data` (`TileRef` to atlas cell instead of opaque dictionary), `world.zip` save/reload | Round-trip preserves screen tiles, flip flags and `.tileset.json` companions; two saves back-to-back produce no duplicate archive entries; empty set name or `/` / `..` in a set key is rejected before opening the archive writer |
| 6 | **P5 Sim and shell** | Tick loop (`cx.notify()` / interval), animation `frame_index`, HUD, five editor tabs and Simulator wired to `sstd-core` directly; `sstd-grpc` unchanged for remote clients | All five tabs and the walk loop run with no Godot process, `.tres` or `.gd` file; `cargo test` plus screenshot gates green after `sstd-editor-bridge` and `editor/` are deleted |

No step starts before the previous gate is green. P2 is the architectural proof: if a TileSet cannot ride a parallax layer through one projection with zero adapter code, stop and revise the data model before P3.

## 5. Logging, races and repeats

- Every `WorldPackage` load/save emits journal-grade log lines with path, archive entry counts, TileSet count and the exact input on rejection, so an incident can be replayed from the log alone.
- P2's projection and P3's `step_walker` are pure functions with no shared state: no race or repeat case applies.
- P4's save path does have shared state (one archive file): the back-to-back save guard in step 5 covers idempotency, and no concurrent write to the same path is needed in the prototype scope.

## 6. Risks and out of scope

- `gpui` 0.3.0 is pinned in `Cargo.lock` and every GPUI call stays inside the View crate, so an upstream API move touches one place.
- If a custom `Element` cannot pass decoded PNG bytes directly to `paint_image` on the pinned version, P0 composes `img()` elements with absolute positioning and revisits batching in P2; the `DrawList` seam does not change.
- Godot's headless `ZIPPacker` defect (#85) is not carried forward: screenshot gates run on a real display with pixel assertions, and archive tests use Rust `zip` directly.
- Out of scope: audio, gamepad input, ECS, a second engine layer, and any change to `sstd-core`, JSON/SQLite schemas, the `world.zip` format or the gRPC contract.

## 7. Related issues and pages

- Issues: #268 (replace Godot with GPUI as the sole Rust View layer), #267 (evaluate RUNE as the renderer/runtime), #264 (audit generalized GDScript logic for Rust extraction), #261 (load world.zip TileSets into the map-editor palette), #85 (headless ZIPPacker directory-entry defect).
- Architecture: TDD_GPUI-View (v3 View), TDD_World-Editor (v2 baseline).
- External: https://github.com/zed-industries/gpui , https://gpui.rs .
