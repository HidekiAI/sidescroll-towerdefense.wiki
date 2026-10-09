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
snaps on its own; this replaces `parallax.subpixel_quantize`.

Implementation sketch (Rust, `sstd-core::parallax`, no Godot types):

```rust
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
    let (first_left, count) = if layer.repeat_x {
        let period_screen = layer.period_px * view.zoom;
        let first = art_screen_left.rem_euclid(period_screen) - period_screen;
        (first, ((view.view_w_px - first) / period_screen).ceil() as u32)
    } else { (art_screen_left, 1) };
    Placement { first_copy_left_px: snap(first_left), copy_count: count,
                screen_top_px: snap(art_screen_top), scale: view.zoom }
}
```

## 3. Worked examples

**Registration (fixes #88).** At `cam_center = anchor`, `(1)` gives `layer_cam = anchor` for
every layer, so `(3)` gives `art_screen_left = (ref_screen_left_px - 960) * zoom + view_w_px/2`,
with no `rate` in it. With `ref_screen_left_px = 0`:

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
`period_screen = 480`, `copy_count = ceil((1920 + 480) / 480) = 5`. No `repeat_times`
tuning is needed: the count is derived per frame.

## 4. Rates from depth

Kept from [TDD_Parallax-Depth](TDD_Parallax-Depth) (#91), with the field renamed:

```
rate_x = 1 / (1 + parallax_depth)          parallax_depth in (-1, +inf) or "inf"
rate_y = rate_x * vertical_damping         vertical_damping in [0, 1]
```

`parallax_depth = "inf"` gives `rate = 0`: by `(1)` the layer's camera never leaves the anchor,
so the layer is fixed on screen. That is the sun and moon (#90).

## 5. Coverage rule (replaces the 240 px clamp)

- **Horizontal:** a repeating layer covers any `view_w_px / zoom` by construction (section 2).
- **Vertical:** each layer declares `fill_above` and `fill_below`, each `transparent` or one
  RGBA colour, drawn from the art edge to the view edge. The deepest layer (Sky) must have
  **opaque** art and opaque fills on both sides, so the screen is always fully covered and the
  clear colour is never visible. Validated at load ([Data](TDD_Parallax-Scrolling.Data) section 4).
- **Camera bounds** come from the map's world rectangle `[map_left, map_right) x [map_top,
  map_bottom)`, which may start at negative x (westward corridors, [TDD_Map-World](TDD_Map-World)):
  centre x in `[map_left + view_w/(2*zoom), map_right - view_w/(2*zoom)]`, centre y likewise.
  When the map is smaller than the view on an axis, the centre is fixed so the view's top-left
  equals the map's top-left on that axis.

## 6. Zoom semantics

Zoom is optical (focal length), not a dolly: `(1)` does not depend on zoom, `(3)` scales
everything about the view centre, so relative layer motion is identical at every zoom. At
`zoom < 1` the backdrop art appears smaller and the fills show more; that is accepted for the
editor, whose zoom-out exists for layout, not for looks. The game never zooms.
