# TDD: GPUI View (SSTD Architecture v3 - Godot-free)

> **Status**: Design target - no production code in this ticket.
> **Feature request**: [#268](https://github.com/HidekiAI/sidescroll-towerdefense/issues/268) (replace Godot with GPUI as the sole Rust View layer).
> **Supersedes as View architecture**: [TDD_World-Editor](TDD_World-Editor), [TDD_Model-Migration-Rust](TDD_Model-Migration-Rust).
> **Builds on**: [TDD_World-Archive](TDD_World-Archive), [TDD_Saved-World](TDD_Saved-World), [TDD_Tiles](TDD_Tiles), [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling), [TDD_gRPC-Architecture](TDD_gRPC-Architecture), [TDD_Simulator-Ground-Walk](TDD_Simulator-Ground-Walk).

## 1. Version line: why v3, not v2

This wiki has no numbered series of "SSTD TDD" editions; its TDDs are per-subsystem pages. The version number here names the **View architecture generations** of the editor:

| Generation | View layer | Model layer | Status |
|---|---|---|---|
| v1 | Godot 4 GDScript, loose JSON files | GDScript | historical, pre-GDExtension |
| v2 | Godot 4 GDScript + `SstdBridge` GDExtension | `sstd-core` (Rust) | current shipped baseline (TDD_World-Editor, TDD_Model-Migration-Rust) |
| **v3** | **GPUI (Rust)** | `sstd-core` (Rust) | this page - Godot removed entirely |

v2 already moved physics and terrain characteristics into Rust behind a DAO seam, so the remaining GDScript is pure View. v3 removes that View layer and its FFI bridge in one step. #264 (audit generalized GDScript logic for potential Rust library extraction) covers any reusable logic discovered during the port; #267 (evaluate RUNE as the renderer/runtime, replacing Godot) is the earlier, still-open spike-gated framework evaluation superseded by the GPUI decision here.

## 2. Decision and non-goals

GPUI is Apache-2.0, version 0.3.0, a standalone crate at https://github.com/zed-industries/gpui (docs: https://gpui.rs) used by Zed, Delta and RSCode. Its backends are `gpui_renderer_metal` (macOS/iOS), `gpui_renderer_d3d11` (Windows) and `gpui_renderer_wgpu` (Linux/FreeBSD wgpu over Vulkan/GLES, plus Web/WASM). The default `image` feature decodes PNG.

Verified API anchors in the upstream tree:
- `crates/gpui/examples/image/image.rs`: local PNG/JPG, remote URL and asset images through `gpui::img()`, `ImageSource`, `AssetSource`.
- `crates/gpui/src/window.rs`: `paint_image` (line 5773), `paint_quad` (5307), `paint_path` (5421), `with_content_mask` (4768), `paint_layer` (5158).
- `crates/gpui/src/elements/canvas.rs`: `canvas()` for a short-term custom paint callback; a custom `Element` is the long-term form.
- `crates/gpui/src/scene.rs`: `Quad`, `PolychromeSprite`, `PathPaint`, `Scene::push_layer` - primitives are batched per atlas and layer, not one GPU draw per tile.
- `crates/gpui/src/elements/img.rs`: `img()` owns async image loading, caching and animation `frame_index`, and calls `window.paint_image` during paint.

Consequences accepted by @me: no Godot IDE or GDScript, no Bevy or other engine layer, and camera, scenes, input, animation frames and tick loop are written in Rust. GPUI provides no ECS, tilemap, camera, sprite animation, audio or gamepad API.

Non-goals, each needing its own ticket:
- Changing `sstd-core`, the JSON/SQLite schemas, the `world.zip` format or the `sstd-grpc` contract.
- Audio playback, gamepad input or networking beyond the existing gRPC surface.
- Replacing per-subsystem TDD pages; this page owns only the View architecture and the archive-to-pixels pipeline.

## 3. Verified baseline (2026-12-22)

| Concern | Measured today |
|---|---|
| View source | 9,185 lines across 25 `.gd` files in `editor/scripts/`, 9 `.tscn` scenes, 40 `.gd` files in `editor/tests/` |
| Bridge | `crates/sstd-editor-bridge/src/lib.rs`, 2,608 lines of GDExtension JSON FFI |
| Rust workspace | `crates/sstd-core`, `crates/sstd-editor-bridge`, `crates/sstd-grpc`, plus three `tools/` crates |
| TileSet format (#261) | `world.zip` carries `tiles/<name>.png` atlas, `tiles/<name>.tileset.json` companion (one TileSet object), and a root `tile_sets.json` meta-index regenerated on save |
| Tile grid | 60 x 33 cells, 32 x 32 px, from `ConfigStore::grid_config()` (population `001` in `sstd_core::config`); `sstd_core::terrain::GridConfig::default()` still carries legacy 30 x 16 / 64 px values, so the View resolves config from the DB, never `Default`; `sstd_core::physics::GridConfig` is a separate wire type (`tile_w`/`tile_h`) |
| Parallax model | `sstd_core::parallax::{Stack, ResolvedStack, ViewState, Depth}` with signed depth and `{ "kind": "infinite" }` |

#261 (load world.zip TileSets into the map-editor palette) is the pivot: because TileSets are now proprietary JSON companions to PNG atlases rather than `.tres` resources, a Rust View can load the entire world without Godot.

## 4. Target architecture

<details>
<summary>PlantUML source</summary>

```puml
@startuml
title SSTD v3 - GPUI View architecture
actor "Human in editor" as Human
actor "AI agent / CI" as Agent
participant "GPUI View\ncrates/sstd-view" as View
participant "TileCanvas Element\nScene + texture atlas" as Canvas
participant "WorldPackage codec\nzip + serde" as Codec
participant "sstd-core\nModel + physics + parallax" as Core
participant "sstd-grpc (:50051)\nremote only" as Grpc
database "world.zip\nmanifest + screens + tiles\n*.tileset.json" as Zip
database "SQLite config\nDB" as Db

Human -> View : pointer, keys, scroll, open/save
View -> Codec : load_world(path) / save_world(package)
Codec <-> Zip : read + write PNGs, JSON, TileSets
Codec -> View : WorldPackage + decoded tile byte bank
View -> Canvas : paint(tile draw items, camera, layers)
Canvas -> Canvas : paint_image / paint_quad / paint_path\nwith_content_mask
View -> Core : step_walker, terrain validation, parallax resolve
Core <-> Db : config reads
Agent -> Grpc : EditorService / ActionService RPCs
Grpc -> Core : same Model API as View
@enduml
```

</details>

![SSTD v3 GPUI View architecture](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/tdd-gpui-view/gpui-view-arch.png)

### Layer ownership

| Layer | Owner | Responsibility |
|---|---|---|
| View | `crates/sstd-view` (new GPUI app) | Layout, five editor tabs, Simulator tab, input, camera, tile/parallax drawing, file dialogs |
| Archive codec | `sstd-view::world_package` (or `sstd-core` if shared with tools) | `world.zip` read/write, `.tileset.json` discovery and validation, PNG decoding into the tile bank |
| Render primitive | `sstd-view::tile_canvas` custom `Element` | Visible-cell culling, camera transform, layer order, `paint_image` / `paint_quad` / `paint_path` |
| Model | `sstd-core` (unchanged) | Terrain, entity defs, physics `step_walker`, parallax `Stack::validate` and `ResolvedStack` |
| Remote control | `sstd-grpc` (unchanged) | tonic surface for agents and CI, wrapping the same Model API |

Local tabs call `sstd-core` directly in-process; gRPC remains optional for remote clients, exactly as in v2. There is no GDExtension FFI and no process boundary for local UI.

## 5. Concrete contracts

### 5.1 Archive and TileSet decoding

The #261 on-disk layout is reused verbatim:

```
world.zip
  manifest.json
  screens/<id>.json
  tiles/<name>.png                 # e.g. 4x2 atlas, 128x64 px
  tiles/<name>.tileset.json        # authoritative TileSet object
  tile_sets.json                   # meta-index, regenerated on save, ignored on load
  layers.json                      # optional parallax stack
  entity_defs.json                 # optional entity overrides
```

Rust types in `sstd-view::world_package`:

```rust
pub struct TileSetDef {
    pub key: String,
    pub display_name: String,
    pub width_tiles: u32,
    pub height_tiles: u32,
    pub tiles: Vec<TileSetEntry>,
    pub tags: Vec<String>,
}

pub struct TileSetEntry {
    pub local_x: i32,
    pub local_y: i32,
    pub terrain_key: String,
    pub elevation_tiles: Option<i32>,
    pub z_depth: Option<f64>,
    pub sub_tile_mask: Option<u8>,
}

pub struct WorldPackage {
    pub manifest: Manifest,
    pub screens: BTreeMap<i32, ScreenFile>,
    pub tile_images: HashMap<String, DecodedTileImage>,
    pub tile_sets: Vec<TileSetDef>,
    pub layers: Option<Stack>,
}
```

Validation rules, carried over from #261:
- Process `tiles/*.tileset.json` first; require the sibling PNG to exist.
- Require PNG width / `width_tiles` and height / `height_tiles` to be exact integers at the grid cell size (32 px); a non-integer division rejects the set and logs the exact input and reason.
- Slice each declared cell into `tile_images[terrain_key]`; PNGs without a companion JSON remain flat tile-bank images, so legacy worlds still load.
- Reject empty set names or names containing `/` or `..` before opening the archive writer.
- Emit journal-grade log lines for every load/save step with path, counts and failure context, so an incident can be replayed from the log alone.

Complexity is O(atlas cells + screen tiles) per load; one decode per unique `terrain_key`, shared by every screen.

### 5.2 Camera, culling and draw order

View state owns one camera: `offset: Point<Pixels>` (world pixel origin at the viewport top-left) and `scale: f32`, plus a `selected_tile: Option<(i32, i32)>`, active brush and flip flags (`flip_h`, `flip_v`). Conversion from pointer to tile coordinates is the inverse of the draw transform:

```
world_pixel_x = pointer_px / scale + offset.x
local_tile_x  = floor(world_pixel_x / tile_width_in_pixels)
```

For each visible layer (backdrop `ResolvedStack` layers first, then terrain/surface, entities, overlays), the draw loop:
1. Computes the visible tile range `[floor(offset.x / (tile_w * scale)), ceil((offset.x + viewport_w / scale) / (tile_w * scale))]` and the matching y range; this bounds work to roughly 60 x 33 cells at 1:1 zoom regardless of world size.
2. For parallax layers, applies `offset * scroll_scale` per layer using the existing signed-depth rates from TDD_Parallax-Depth (including the tagged infinite variant); never invents a second parallax formula.
3. Resolves each screen cell to `(terrain_key, flip_h, flip_v, elevation_tiles, z_depth)` and paints its `DecodedTileImage` via `window.paint_image(bounds, image_bounds, corner_radii, data, frame_index, grayscale)` with `bounds` translated by `-offset`, scaled by `scale`, and snapped to whole pixels for nearest-neighbour crispness.
4. Paints grid lines, placement cursor and selection through `window.paint_quad` / `window.paint_path`, clipped by `window.with_content_mask(viewport_bounds)`.

GPUI's `Scene` batches `PolychromeSprite` quads by atlas texture and layer, so the visible screen costs one batch per atlas rather than ~2,000 draw calls. Image handles are obtained through `gpui::img()` / `ImageCache` on the pinned 0.3.0 API; Phase 0 confirms whether a custom `Element` can pass decoded bytes straight to `paint_image` or should hold cached `img()` handles.

### 5.3 Frame tick and input

- Input: `on_mouse_down`, `on_mouse_move`, `on_scroll_wheel` and key actions on the root GPUI view; drag updates `camera.offset`, wheel updates `camera.scale` about the pointer, and click converts pointer to `(local_tile_x, local_tile_y)` using section 5.2.
- Simulator tick: a GPUI `cx.notify()` / interval action advances the `sstd-core` tick counter and calls `sstd_core::physics::step_walker` with `WalkerState` + `WalkerInput`; frame count drives sprite `frame_index`.
- Animation and HUD state stay in Rust view state; no global mutable engine singleton.

## 6. Proof-of-concept logic (Phase 0)

```rust
/// Paint one visible screen from the decoded world package.
fn paint_visible_tiles(
    window: &mut Window,
    package: &WorldPackage,
    grid: &terrain::GridConfig,
    camera: &Camera2D,
    screen: &ScreenFile,
    viewport: Bounds<Pixels>,
) -> Result<()> {
    let tile_w_px = px((grid.tile_width_in_pixels as f32) * camera.scale);
    let tile_h_px = px((grid.tile_height_in_pixels as f32) * camera.scale);
    let fn_visible_range = |origin: f32, span: f32, step: f32| -> Range<i32> {
        let start = (origin / step).floor() as i32;
        let end = ((origin + span) / step).ceil() as i32 + 1;
        start.max(0)..end
    };

    window.with_content_mask(viewport, |window| {
        for row in fn_visible_range(camera.offset.y, viewport.size.height.0, tile_h_px.0) {
            for col in fn_visible_range(camera.offset.x, viewport.size.width.0, tile_w_px.0) {
                let Some(cell) = screen.tile_at(col, row) else { continue };
                let Some(image) = package.tile_images.get(&cell.terrain_key) else { continue };
                let origin = point(
                    px(col as f32 * tile_w_px.0 - camera.offset.x),
                    px(row as f32 * tile_h_px.0 - camera.offset.y),
                );
                let bounds = Bounds { origin, size: size(tile_w_px, tile_h_px) };
                window.paint_image(
                    bounds, bounds, Corners::default(), image.handle.clone(), 0, false,
                )?;
            }
        }
        Ok(())
    })
}
```

The skeleton above names the real GPUI entry points and bounding-box math; `DecodedTileImage::handle` is the exact type resolved by the Phase 0 spike (image-cache handle or directly constructed `Arc<RenderImage>`).

## 7. Step ledger and falsifiable gates

| Step | Deliverable | Gate (must be able to fail) |
|---|---|---|
| 1 | Phase 0 spike: load a real `world.zip` + `.tileset.json`, draw one 60 x 33 screen, pan on drag, stack 3 parallax layers | Captured frame on a real display has non-background pixels in the expected tile region; mutating a tile key or camera offset changes the pixels; a blank canvas fails |
| 2 | `WorldPackage` codec in Rust | Round-trip preserves screen tiles, flip flags and `.tileset.json` companions; corrupt dimensions and path traversal are rejected with logged reasons |
| 3 | `TileCanvas` custom `Element` + camera + input | Pointer-to-tile conversion matches painted bounds at 1:1 and zoomed scales; culling drops off-screen tiles |
| 4 | Five editor tabs ported against `sstd-core` | Each tab's existing invariant (terrain brush, slope set flip, world.zip save/reload, placement cursor) has a Rust unit or screenshot guard |
| 5 | Simulator walk loop on `sstd-core::physics::step_walker` | Ground snap, wall block and 7x4 slope set parity with the GDScript guards in TDD_Simulator-Ground-Walk |
| 6 | Delete `sstd-editor-bridge`, `editor/` GDScript tree, `project.godot` | Whole workspace `cargo test` and all screenshot gates green with zero `.gd` and `.tscn` files in the tree |

No step starts before the previous gate is green. Every step's assertions are checked by a mutation (change a tile key, flip a camera sign, drop a tileset companion) to prove the guard can fail.

## 8. Risks and trade-offs

- GPUI 0.3.0 API still moves; pin the version in `Cargo.lock` and keep all GPUI calls behind `crates/sstd-view` so an upstream bump touches one crate.
- `paint_image` requires a valid `RenderImage` and `frame_index` from GPUI's paint phase; if a custom `Element` cannot construct one from raw bytes on the pinned version, compose `img()` elements with absolute positioning for Phase 0 and revisit batching in Phase 1.
- Headless Godot suites that depended on `--headless` Dummy renderer (see #85, the ZIPPacker directory-entry defect) are replaced by Rust unit tests plus real-display screenshot gates; there is no headless pixel renderer to trust blindly.
- Native file dialogs and audio are not provided by GPUI; defer audio and pick a dialog solution during Phase 1.

## 9. Related pages and issues

- Issues: #268 (replace Godot with GPUI as the sole Rust View layer - this design's feature request), #267 (evaluate RUNE as the renderer/runtime), #264 (audit generalized GDScript logic for Rust extraction), #261 (load world.zip TileSets into the map-editor palette), #85 (Godot ZIPPacker directory-entry failure in headless test).
- Design: TDD_SSTD-Framework-Prototypes (step-by-step P0-P5 prototype ladder implementing this v3 View), Prototype-Journal (dated version-pinned record of prototype and test outcomes), TDD_World-Editor (v2 baseline), TDD_Model-Migration-Rust (DAO seam), TDD_World-Archive, TDD_Saved-World, TDD_Tiles, TDD_Parallax-Scrolling, TDD_Parallax-Depth, TDD_gRPC-Architecture, TDD_Simulator-Ground-Walk.
- External: https://github.com/zed-industries/gpui , https://gpui.rs .
