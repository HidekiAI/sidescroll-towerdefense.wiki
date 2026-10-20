# TDD Parallax Scrolling: The Parallax Function

> **TL;DR:** Every layer is placed by one pure function of the view (camera centre, zoom,
> viewport size), the map's anchor, and the layer's rate. Registration is defined at the
> anchor, around the view centre, so all layers line up at the anchor for every window size:
> the #88 stagger cannot occur. Vertical coverage comes from per-layer edge fills, not from
> overscan, so any map height and any zoom is covered. Part of
> [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling). Detail below.

---

## 1. Spaces and names

| Name | Unit | Meaning |
|---|---|---|
| `world_px_x`, `world_px_y` | world px | origin = top-left of screen `(0,0)`; y grows down. One screen = 1920 x 1056 |
| `cam_center_world_px_x/_y` | world px | centre of the view, in world space |
| `zoom` | screen px per world px | game: always `1`; editor: `2`, `1`, `0.5`, `0.25` |
| `view_w_px`, `view_h_px` | screen px | size of the viewport being drawn (window or editor panel) |
| `anchor_world_px_x/_y` | world px | camera centre at which the authored composite is exact (the map's "home" view) |
| `ref_view_w_px`, `ref_view_h_px` | screen px | reference view the art was composed for: `1920 x 1080` |
| `ref_screen_left_px`, `ref_screen_top_px` | screen px | where the layer art's top-left sits in the reference view, camera at anchor |
| `rate_x`, `rate_y` | ratio | derived from `parallax_depth` (section 4); `1` = moves with the tiles |
| `period_px` | world px | horizontal repeat period of a repeating layer (= art width, 1920) |

## 2. The function

Per axis (x shown; y is the same with `top`/`h` and no repeat):

```
layer_cam_x      = anchor_x + (cam_center_x - anchor_x) * rate_x            (1)
art_left_world_x = anchor_x + ref_screen_left_px - ref_view_w_px / 2         (2)
art_screen_left  = (art_left_world_x - layer_cam_x) * zoom + view_w_px / 2   (3)
```

`(1)` is the parallax: a layer sees a camera that moved `rate` times as far. `(2)` turns the
author's reference-view placement into world space. `(3)` is the ordinary camera projection.
For the tile layer (`rate = 1`) `(3)` reduces to the normal `Camera2D` mapping, so tiles and
backdrops share one projection.

Repeat (x only, repeating layers): the period on screen is `period_screen = period_px * zoom`.

```
first_copy_left = fposmod(art_screen_left, period_screen) - period_screen   in [-P, 0)
copy_count      = ceil((view_w_px - first_copy_left) / period_screen)
```

Pixel snap: `screen_px = floor(value + 0.5)` on the final left/top of each layer. Each layer
snaps on its own; this replaces `parallax.subpixel_quantize`. The camera snaps too: the
`CameraController` rounds `cam_center` to a multiple of `1 / zoom` world px (integer world px
at zoom `1`, half px at zoom `2`) before building the `ViewState`, so the tile layer and the
backdrops land on one screen pixel grid; the interpolated player position is still read at
full precision, only the camera copy is rounded. At zoom `< 1` (editor only) the camera is not
snapped. Godot's `rendering/2d/snap/snap_2d_transforms_to_pixel` is **not** used: it would
snap the canvas transform while the function snaps placements, two grids instead of one (U23).

Implementation sketch (Rust, `sstd-core::parallax`, no Godot types):

```rust
// Sketch only: the real function reads `ref_view_px` from the loaded stack (Data section 1)
// through a `Stack` argument; the two constants stand in for it to keep the sketch short.
pub const REF_VIEW_W_PX: f64 = 1920.0;
pub const REF_VIEW_H_PX: f64 = 1080.0;

pub enum Depth { Finite(f64), Infinite }
pub struct Layer { pub depth: Depth, pub vertical_damping: f64, pub repeat_x: bool,
                   pub period_px: f64, pub ref_screen_left_px: f64, pub ref_screen_top_px: f64 }
impl Layer {
    pub fn rate_x(&self) -> f64 { match self.depth { Depth::Finite(depth) => 1.0 / (1.0 + depth), Depth::Infinite => 0.0 } }
    pub fn rate_y(&self) -> f64 { self.rate_x() * self.vertical_damping }
}
fn snap(value: f64) -> i32 { (value + 0.5).floor() as i32 }

pub struct ViewState { pub cam_center_world_px_x: f64, pub cam_center_world_px_y: f64,
                       pub zoom: f64, pub view_w_px: f64, pub view_h_px: f64 }
pub struct Anchor    { pub world_px_x: f64, pub world_px_y: f64 }
pub struct Placement { pub first_copy_left_px: i32, pub copy_count: u32,
                       pub screen_top_px: i32, pub scale: f64 }

pub fn place_layer(view: &ViewState, anchor: &Anchor, layer: &Layer) -> Placement {
    let layer_cam_x = anchor.world_px_x + (view.cam_center_world_px_x - anchor.world_px_x) * layer.rate_x();
    let layer_cam_y = anchor.world_px_y + (view.cam_center_world_px_y - anchor.world_px_y) * layer.rate_y();
    let art_left_world = anchor.world_px_x + layer.ref_screen_left_px - REF_VIEW_W_PX / 2.0;
    let art_top_world  = anchor.world_px_y + layer.ref_screen_top_px  - REF_VIEW_H_PX / 2.0;
    let art_screen_left = (art_left_world - layer_cam_x) * view.zoom + view.view_w_px / 2.0;
    let art_screen_top  = (art_top_world  - layer_cam_y) * view.zoom + view.view_h_px / 2.0;
    let (first_copy_left, copy_count) = if layer.repeat_x {
        let period_screen = layer.period_px * view.zoom;
        let first_copy_left = art_screen_left.rem_euclid(period_screen) - period_screen;
        (first_copy_left, ((view.view_w_px - first_copy_left) / period_screen).ceil() as u32)
    } else { (art_screen_left, 1) };
    Placement { first_copy_left_px: snap(first_copy_left), copy_count,
                screen_top_px: snap(art_screen_top), scale: view.zoom }
}
```

## 3. Worked examples

**Registration (fixes #88).** At `cam_center = anchor`, `(1)` gives `layer_cam = anchor` for
every layer, so `(3)` gives `art_screen_left = (ref_screen_left_px - 960) * zoom + view_w_px/2`
and `art_screen_top = (ref_screen_top_px - 540) * zoom + view_h_px/2`, with no `rate` in
either (U1 checks both axes). With `ref_screen_left_px = 0`:

| View | Old `Parallax2D` offsets (#88), Sky..Foreground | New `art_screen_left`, all six layers |
|---|---|---|
| 800 x 800 | 0 / 40 / 80 / 160 / 240 / 480 (= `400 * rate - 40`) | -560 for all; spread 0 |
| 1920 x 1080 | (not measured) | 0 for all; spread 0 |

**Horizontal motion.** View 1920 x 1080, zoom 1, camera moved `+1000` world px from the anchor:
`art_screen_left = -1000 * rate`, i.e. Sky -100, HighClouds -200, LowClouds -300, Hills -500,
Forest -700, Foreground -1300, tiles -1000. The ratio of each shift to the tile shift is the
layer's rate, which is the definition of parallax.

**Vertical travel, two-row map.** Map 3 x 2 screens, so `map_h = 2112`. View 1080 tall, zoom 1:
camera centre y is clamped to `[540, 1572]`. Anchor = home view on the bottom row:
`anchor_y = 1572`. Camera at the top row: `cam_center_y = 540`, delta `-1032`.

| Layer | `rate_y` | layer shift | art top on screen | covered by |
|---|---|---|---|---|
| Sky (`ref_top 0`, 1080 tall) | 0.08 | 82.6 down | 83 | art; rows 0..82 by `fill_above` (sky top colour) |
| Hills (`ref_top 696`) | 0.42 | 433.4 down | 1129 | off-screen below; sky shows, which is correct when looking up |
| Foreground | 1.15 | 1186.8 down | off-screen | transparent fill; nothing drawn |

The old 240 px clamp would have stopped this camera after 23% of one row.

**One-row map.** `map_h = 1056 < view_h_px = 1080`, so the camera centre y is fixed at 540 and
`anchor_y = 540`. The 24 px below the map is the neighbouring row per
[GDD_World-Layout](GDD_World-Layout#minimap); with no row there, the backdrop's `fill_below`
shows.

**Editor zoom 0.25.** The view shows `1920 / 0.25 = 7680` world px, 4 screens.
`period_screen = 480`. `first_copy_left` lies in `[-480, 0)`, so `(1920 - first_copy_left) / 480`
lies in `(4, 5]` and `copy_count` is always 5. No `repeat_times` tuning is needed: the count is
derived per frame.

## 4. Rates from depth

Kept from [TDD_Parallax-Depth](TDD_Parallax-Depth) (#91), with the field renamed:

```
rate_x = 1 / (1 + parallax_depth)          parallax_depth finite in (-1, +inf), or infinite
rate_y = rate_x * vertical_damping         vertical_damping in [0, 1]
```

An infinite `parallax_depth` (`{ "kind": "infinite" }`) gives `rate = 0`: by `(1)` the layer's camera never leaves the anchor,
so the layer is fixed on screen. That is the sun and moon (#90).

## 5. Coverage rule (replaces the 240 px clamp)

- **Horizontal:** a repeating layer covers any `view_w_px / zoom` by construction (section 2).
- **Vertical:** each layer declares `fill_above` and `fill_below`, each `transparent` or one
  RGBA colour, drawn from the art edge to the view edge. The deepest layer (Sky) must have
  **opaque** art and opaque fills on both sides, so the screen is always fully covered and the
  clear colour is never visible. Validated at load ([Data](TDD_Parallax-Scrolling.Data) section 4).
- **Map rectangle:** the bounding box of the occupied screens in the world archive's
  `manifest.json` screens table (`"col,row"` keys, [TDD_World-Archive](TDD_World-Archive)
  section 3): `map_left = min_col * 1920`, `map_right = (max_col + 1) * 1920`, `map_top =
  min_row * 1056`, `map_bottom = (max_row + 1) * 1056`. Columns may be negative (westward
  corridors, [TDD_Map-World](TDD_Map-World)).
- **Camera bounds:** the bound rectangle is the map rectangle in the game, and the map
  rectangle grown by one screen (1920 x 1056) on every side in the editor (@me 2026-10-09), so
  the map's edges are visible with the margin cells around them. Centre x in `[bound_left +
  view_w/(2*zoom), bound_right - view_w/(2*zoom)]`, centre y likewise. When the bound is
  smaller than the view on an axis, the centre is fixed so the view's top-left equals the
  bound's top-left on that axis. The margin is view-only: a brush stroke there is skipped
  ([main](TDD_Parallax-Scrolling) section 4). A new screen is added by the existing
  Multi-Screen Management UI of [TDD_World-Editor](TDD_World-Editor) (add / delete / move /
  clone); once added, its cell is inside the map rectangle, the bound grows by one screen and
  painting there works. This design adds no second creation path.
- **Anchor bounds:** an `anchor` override must lie inside the game camera bound (the map
  rectangle shrunk by half a view at `zoom 1`). An anchor outside it is clamped to that bound
  at load with one journal line `parallax.anchor CLAMP stack=<key> from=<x,y> to=<x,y>`, so the
  authored composite is still reachable by the camera (test U19).

## 6. Zoom semantics

Zoom is optical (focal length), not a dolly: `(1)` does not depend on zoom, `(3)` scales
everything about the view centre, so relative layer motion is identical at every zoom. At
`zoom < 1` the backdrop art appears smaller and the fills show more; that is accepted for the
editor, whose zoom-out exists for layout, not for looks. The game never zooms.

The sun (`rate 0`) makes the rule visible: `(1)` pins its camera to the anchor, so panning
never moves it, while `(3)` scales its screen position and size about the view centre. View
1920 x 1080, disc left `1241` at zoom 1; at zoom 0.5 it is `(1241 - 960) * 0.5 + 960 =
1100.5`, snapped to `1101`, and the disc is `130 * 0.5 = 65` px wide (@me 2026-10-09: optical
zoom; test U21).

### 6.1 Anchored zoom (editor)

For a rung change with the cursor at `cursor_px` (screen px inside the `WorldView`):

- before: the world point under the cursor is `p = cam + (cursor_px - view_px / 2) / zoom_old`
- after: it must be the same point, `p = cam' + (cursor_px - view_px / 2) / zoom_new`

so

`cam' = cam + (cursor_px - view_px / 2) * (1 / zoom_old - 1 / zoom_new)`

then clamp (section 5) and snap (section 2: a multiple of `1 / zoom` world px while zoom is
`>= 1`, unsnapped below it — section 2 is the single statement of the snapping rule). With
`cursor_px` at the view centre the bracket is zero and the centre is preserved, which is the
`+` / `-` form of the same rule.

Worked case (G8): view `1920 x 1080`, `cam = (960, 528)`, zoom `1 -> 0.5`, cursor `(1500, 300)`.
`p = (960, 528) + (540, -240) = (1500, 288)`; at `0.5`, `cam' = (1500, 288) - (540, -240) / 0.5 =
(420, 768)`. The cursor still sits over `(1500, 288)`. Zooming about the view centre instead
would leave `cam` at `(960, 528)` and slide the world `(540, -240)` px under the cursor.

The game never zooms (its controller refuses `zoom != 1`), so this section is editor-only.

### 6.2 Pan step (editor)

One arrow press moves `view_px / (8 * zoom)` world px, so the same keystroke covers the same
fraction of what is on screen at every rung: `240` px at zoom `1` in a 1920-wide panel, `480` at
`0.5`, `960` at `0.25`. Key echo repeats the step, so holding a key is a steady pan. A middle
drag is continuous instead and moves `-motion.relative / zoom`, so the world follows the pointer.

## 7. Drawing, input, resize, headless

**Drawing a placement** (`ParallaxDraw._draw()`, one per plane):

Layers are drawn in ascending `draw_order`; for each layer, its fills first, then its art:

1. Fills, in screen space, with `art_bottom = screen_top_px + art_h * zoom`:
   `draw_rect(Rect2(0, 0, view_w, screen_top_px), fill_above)` and
   `draw_rect(Rect2(0, art_bottom, view_w, view_h - art_bottom), fill_below)`; a fill is
   skipped when it is `transparent` or its height is `<= 0`.
2. Then `draw_set_transform(Vector2(first_copy_left_px, screen_top_px), 0, Vector2(zoom, zoom))`
   and `draw_texture_rect(texture, Rect2(0, 0, period_px * copy_count, art_h), true)` with the
   node's `texture_repeat = TEXTURE_REPEAT_ENABLED`. The rect is in **unscaled art pixels**; the
   transform applies the zoom, so the tile period on screen is `period_px * zoom`.
3. `draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)` before the next layer.

**A fill is the layer's edge row, extended.** It occludes farther layers exactly as the art
does, because it is the same ground (or sky) continued to the view edge. That is why a fill is
drawn with its layer and not in a separate pass, and why
[Data](TDD_Parallax-Scrolling.Data) section 4 only allows an opaque fill on an edge whose PNG
row is fully opaque: a fill may never hide a see-through edge. Worked case, camera 1000 px
**below** a custom anchor (the default anchor is the bottom row, so the camera is never below
it; this needs an `anchor` override), view 1080, zoom 1: Sky shifts `-80` (bottom 1000),
LowClouds `-250` (510..830), Hills `-420` (276..660), Forest `-600` (160..480). Forest's
`fill_below` paints rows 480..1080 and covers the Hills art 480..660 and the low cloud band:
the nearest ground is in front of everything farther, which is the intended occlusion. Test
G12 pins this order; a fills-first pass would put sky between the hills and the ground.

Godot reference: [CanvasItem.draw_set_transform](https://docs.godotengine.org/en/stable/classes/class_canvasitem.html#class-canvasitem-method-draw-set-transform)
applies to every later draw command of the item. **Unverified until spike G5:** that the
`tile = true` repeat is computed in the item's local (pre-transform) space, so it scales with
the transform. If it does not, step 2 falls back to one `draw_texture_rect` per copy: at most
5 copies per layer (section 3), 6 repeating layers, so at most 30 draw calls per redraw at
zoom 0.25 instead of 6, and redraws happen only on a `ViewState` change. Either way the cost is
negligible; the spike decides the code path, not the design.

**Window (game).** The game always renders `1920 x 1080` logical px and is scaled to the
window with the aspect kept, letterboxed when the aspect differs (@me 2026-10-09): one screen
wide everywhere. In Godot that is the project setting `display/window/stretch/mode =
canvas_items` with `stretch/aspect = keep`
([Multiple resolutions](https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html)),
so the root viewport stays 1920 x 1080 logical and the engine draws the bars; the game's
`SubViewport` is a fixed `1920 x 1080`, hence `view_w_px, view_h_px = 1920, 1080` always and
`ref_view_px` equals the live view: the authored composite is exact at the anchor on every
monitor. A 2560 x 1440 window scales by `1440 / 1080 = 4/3` with no bars; a 1920 x 1200 window
scales by `1` and gets `60` px bars top and bottom. One Godot project hosts the editor, its
Simulator tab and the game scene, so the setting cannot live in `project.godot` (which stays
stretch `disabled`; today it sets only `viewport_width/height`). The game scene sets it at
runtime when it starts: `get_window().content_scale_size = Vector2i(1920, 1080)`,
`content_scale_mode = CONTENT_SCALE_MODE_CANVAS_ITEMS`, `content_scale_aspect =
CONTENT_SCALE_ASPECT_KEEP`
([Window.content_scale_mode](https://docs.godotengine.org/en/stable/classes/class_window.html#class-window-property-content-scale-mode));
the editor never runs that scene, so its `WorldView` panel is any size, no letterbox, and
`view_*` is the panel size (G19). If the game is later split into its own project or export
preset, the three values move into that project's `display/window/stretch/*` and nothing else
changes.

**Letterbox scale filter (open, @me).** In the game the `SubViewport` texture (1920 x 1080) is
drawn by its container at the stretch scale; at a non-integer scale such as `4/3` on 1440p
32 px pixel art is resampled. Options, with the container's `texture_filter`: `LINEAR`, soft at
every non-integer scale, even pixels; `NEAREST`, sharp but a `4/3` scale makes every third
texel 2 px wide (uneven); or `stretch/scale_mode = integer` (Godot 4.2+), which rounds the
scale down, so 1440p runs at scale `1` with `320` px side bars and `180` px top and bottom
(`(2560 - 1920) / 2`, `(1440 - 1080) / 2`) while 4K runs at an exact `2`. The function is
unaffected by the choice; the design assumes `LINEAR` until @me decides.

**Editor world.** `World` holds one `ScreenGridDisplay` per occupied screen, the existing
`tile_grid_display.gd` draw code moved under a parent that sets `position = (col * 1920, row *
1056)`; the editor does not get a second tile drawer. Culling: a screen is drawn only when its
rectangle intersects the view rectangle `[cam - view / (2 zoom), cam + view / (2 zoom)]`
(G16). Worst case per axis is `ceil(view_world / screen) + 1` screens: zoom 2 -> `2 x 2 = 4`,
zoom 1 -> `2 x 3 = 6` (1080 > 1056, so three rows can show), zoom 0.5 -> `3 x 4 = 12`, zoom
0.25 -> `5 x 6 = 30`; a GDD map has at most 9 screens, so at `0.25` the whole map is drawn.
Hidden screens keep their data and skip `_draw()` only. Tools: the undo stack stays one per
world and one stroke is one entry carrying every `(screen, local tile)` it touched, so a
seam-crossing stroke undoes as one (G17); terrain and TileSet palette selection is global, not
per screen; the screen spinner and minimap pick move the camera (main page section 4) and set
the **active screen**, which only add / delete / move / clone act on. Margin cells draw
nothing but the backdrop and the dashed outline.

**Filtering.** Tiles are pixel art: `ScreenGridDisplay.texture_filter = NEAREST` at zoom `>=
1`; at zoom `< 1` it switches to `LINEAR_WITH_MIPMAPS` and tile sheets are imported with
mipmaps, or `0.25` shimmers (4 texels per pixel). `ParallaxDraw` follows the same rule:
`NEAREST` at zoom `>= 1` (the game always), `LINEAR_WITH_MIPMAPS` at zoom `< 1`, with the
backdrop PNGs imported with mipmaps. `texture_repeat = ENABLED` stays on the draw node
([CanvasItem.texture_filter](https://docs.godotengine.org/en/stable/classes/class_canvasitem.html#class-canvasitem-property-texture-filter)).

**Edge bleed (failure mode).** `texture_repeat = ENABLED` wraps on both axes, and a linear
filter samples half a texel across the edge, so a layer's top row would blend with its bottom
row (a ground-coloured line along the top of the hills). With `NEAREST` there is no blend, so
the game and zoom `1` / `2` are free of it. At zoom `< 1` the blended row is at most half a
screen pixel (`0.5` at zoom `0.5`, `0.25` at `0.25`) and is accepted in the editor, which
zooms out for layout, not for looks (section 6). G5 gets an edge-bleed probe: the screen row
just above a layer's top edge must read the layer behind it, not a blend. If @me later wants
linear filtering in the game, the fix is a 1 px transparent pad row at the top and bottom of
every non-base PNG, emitted by `gen-backdrop`, with the edge-row rules reading the row inside
the pad; not needed under this policy.

**Cut frame (teleport).** The destination stack must be resident before the cut or the swap
hitches. When the player enters a screen holding a teleporter whose destination uses another
stack, the client requests that stack's textures with
`ResourceLoader.load_threaded_request`; on the cut frame the swap uses the loaded resources.
If a texture is still not loaded at the cut (slow disk, debug build), that layer draws its
fills only until it arrives and one line `parallax.swap LATE stack=<key> layer=<name>` is
logged; the camera cut itself is never delayed (@me: a cut, not a pan).

**Numeric edge.** `rem_euclid` on a tiny negative (`-1e-12`) returns the period, so
`first_copy_left` becomes `0` instead of `-period_screen`; `copy_count` is then
`ceil(view_w / period)` and still covers the view, and the snap makes both cases pixel `0`.
Harmless, noted so U6 does not treat it as a failure.

**Input.** `SubViewportContainer` forwards input to its `SubViewport`, so editor tools read
`World.get_global_mouse_position()`, which already includes the `Camera2D`. Zoom about the
cursor keeps the world point under it fixed:
`new_cam_center = cursor_world - (cursor_screen - view_size / 2) / new_zoom`.

**Resize and HiDPI.** `view_w_px`, `view_h_px` are the `SubViewport`'s size in its own pixels,
read on its `size_changed` signal, which also queues a redraw (editor only; the game's is
fixed). Window content scale and the game's stretch scale are applied outside the
`SubViewport` by the container and the root viewport, so the function never sees either: a
2x HiDPI 1920 x 1080 window is still `view = 1920 x 1080` to the function.

**Headless.** With `--headless` there is no renderer, so `_draw()` output cannot be observed;
the placements are still computed and kept (`last_placements()`), which is what G1 checks.
Pixel claims are checked only by G5 and S1, which need a real renderer.
