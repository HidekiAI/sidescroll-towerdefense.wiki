# TDD Parallax Scrolling: Data Model, Persistence and Migration

> **TL;DR:** A **stack** (`stack.json` + PNGs) describes the layers once; a world says which
> stack it uses in a new `backdrop.json`, or embeds its own. Distance is `parallax_depth`, draw
> order is `draw_order`, and the tile `z_depth` keeps its meaning: three names, three
> quantities. The sun gets its own layer at an infinite depth. Every current field and scene placement
> has a migration row with a rule; placements are derived from the old design frame.
> Part of [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling). Detail below.

---

## 1. Stack file

Location: `editor/assets/backdrop_stacks/<stack_key>/stack.json` plus its PNGs. It replaces
`editor/assets/backdrop_layers/manifest.json` and is emitted by `tools/gen-backdrop`.

```json
{
  "schema_version": 2,
  "stack_key": "neutral_default",
  "palette_key": "neutral",
  "generator_seed": 1592598566,
  "ref_view_px": { "width": 1920, "height": 1080 },
  "layers": [
    { "name": "Sky",        "file": "sky.png",         "plane": "back",  "draw_order": 0,
      "parallax_depth": { "kind": "finite", "value": 9 }, "vertical_damping": 0.8,    "repeat_x": true,
      "ref_screen_left_px": 0, "ref_screen_top_px": 0,
      "fill_above": "#8A98ACFF", "fill_below": "#C4CCD2FF" },
    { "name": "Sun",        "file": "sun.png",         "plane": "back",  "draw_order": 1,
      "parallax_depth": { "kind": "infinite" }, "vertical_damping": 1.0, "repeat_x": false,
      "ref_screen_left_px": 1241, "ref_screen_top_px": 194,
      "fill_above": "transparent", "fill_below": "transparent" },
    { "name": "HighClouds", "file": "clouds_high.png", "plane": "back",  "draw_order": 2,
      "parallax_depth": { "kind": "finite", "value": 4 }, "vertical_damping": 0.85,   "repeat_x": true,
      "ref_screen_left_px": 0, "ref_screen_top_px": 760,
      "fill_above": "transparent", "fill_below": "transparent" },
    { "name": "LowClouds",  "file": "clouds_low.png",  "plane": "back",  "draw_order": 3,
      "parallax_depth": { "kind": "finite", "value": 2.3333 }, "vertical_damping": 0.8333, "repeat_x": true,
      "ref_screen_left_px": 0, "ref_screen_top_px": 760,
      "fill_above": "transparent", "fill_below": "transparent" },
    { "name": "Hills",      "file": "hills.png",       "plane": "back",  "draw_order": 4,
      "parallax_depth": { "kind": "finite", "value": 1 }, "vertical_damping": 0.84,   "repeat_x": true,
      "ref_screen_left_px": 0, "ref_screen_top_px": 696,
      "fill_above": "transparent", "fill_below": "#3C4650FF" },
    { "name": "Forest",     "file": "forest.png",      "plane": "back",  "draw_order": 5,
      "parallax_depth": { "kind": "finite", "value": 0.4286 }, "vertical_damping": 0.8571, "repeat_x": true,
      "ref_screen_left_px": 0, "ref_screen_top_px": 760,
      "fill_above": "transparent", "fill_below": "#2D3238FF" },
    { "name": "Foreground", "file": "foreground.png",  "plane": "front", "draw_order": 0,
      "parallax_depth": { "kind": "finite", "value": -0.2308 }, "vertical_damping": 0.8846, "repeat_x": true,
      "ref_screen_left_px": 0, "ref_screen_top_px": 760,
      "fill_above": "transparent", "fill_below": "transparent" }
  ]
}
```

- Art size is read from the PNG, never stored, so it cannot drift. `period_px` = PNG width.
- The Sky PNG becomes 1920 x 1080 (no 240 px overscan) and no longer contains the sun disc.
- Depths and dampings are the values of [TDD_Parallax-Depth](TDD_Parallax-Depth) section 5.2:
  4-decimal roundings that reproduce today's rates to within `1e-4` (U8), not exact fractions.
- **Placements are derived, not chosen** (all emitted by `gen-backdrop`, none hand-typed):
  - Bands keep their old design-frame layout, bottom-anchored: every band was placed against the
    bottom of the 1320 px sky, so `ref_screen_top_px = old_sprite_y - (1320 - 1080)`. Old sprite
    y 1000 gives 760 (both cloud bands, Forest, Foreground) and 936 gives 696 (Hills).
  - The old on-screen framing cannot be preserved, because it was never one value: it depended
    on the window size (#99). The design frame is the only stable source.
  - Sun: `gen-backdrop`'s own disc constants applied to the new 1080 px sky: centre
    `(0.68 * 1920, 0.24 * 1080) = (1305.6, 259.2)`, radius `0.06 * 1080 = 64.8`. The disc fades to nothing at that radius (`smoothstep` from
    0.65 to 1.0 radii), so `sun.png` is `2 * 64.8`, rounded to 130 x 130, and its top-left is
    `(1305.6 - 64.8, 259.2 - 64.8)`, rounded to `(1241, 194)`.
  - `sun.png` encoding: RGBA. Today the generator blends the disc into the opaque sky as
    `lerp(sky, [255, 250, 238], disc * 0.85)`; the same picture as a separate layer is RGB =
    `[255, 250, 238]` at every pixel and `alpha = round(255 * 0.85 * (1 - smoothstep(0.65 * r, r,
    dist)))`, so alpha is `217` inside `0.65 * r` (`0.85 * 255 = 216.75`) and `0` at and beyond
    `r`. Alpha-over compositing of that layer on the sky reproduces the old blend exactly; the
    only difference is that the sky's haze shift no longer touches the disc pixels, which is
    below one grey level at full alpha (test U18).
  - The sun moves on the view: old sky 1320 px tall put the disc centre at `0.24 * 1320 =
    316.8`, the new 1080 px sky at `259.2`. **Intended:** the generator's fractions are relative
    to the sky height; the art pass owns the final "low sun" position of
    [GDD_Art-Direction](GDD_Art-Direction#parallax-background), and moves `ref_screen_top_px`
    when it decides.
  - Fills: `gen-backdrop` computes `fill_above` / `fill_below` as the per-channel mean of the
    PNG's actual top / bottom row after every effect (gradient, haze, clamp), rounded, or
    `transparent` when that row is fully transparent (U22). The sky values above are the
    gradient ends `[138, 152, 172]` = `#8A98AC` and `[196, 204, 210]` = `#C4CCD2`, the best
    estimate before the PNG exists: the haze shift is clamped to `+/-20` levels and is not
    guaranteed to average to zero, so the emitted values may differ by up to 20 levels. The
    Hills and Forest `fill_below` values are placeholders on the same footing.
- **Sun or moon.** A celestial body is any layer whose `parallax_depth` is `{ "kind": "infinite" }` and
  `repeat_x: false`. A night-palette stack names it `Moon` and points `file` at `moon.png`;
  nothing else differs. One celestial layer per stack keeps the count at the cap of 7; the GDD
  has no day/night cycle, so no stack needs both at once.
- **Inherited, intent unverified:** both cloud bands sit at the same height as the forest
  (old sprite y 1000). The art pass decides whether to raise them; that is a look change, not
  part of this migration.

## 2. Names: three quantities, three fields (resolves TDD_Parallax-Depth section 7)

| Field | Type | Meaning | Where |
|---|---|---|---|
| `parallax_depth` | `{ "kind": "finite", "value": n }` (`n` in `(-1, +inf)`) or `{ "kind": "infinite" }`; a bare number or string is rejected | distance from the play plane; drives the rate | stack layer |
| `draw_order` | int, unique per plane | compositing order, ascending = drawn later | stack layer |
| `z_depth` | int `-1/0/+1` | tile overlay depth, unchanged | tile data ([TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution) section 8.6) |

`plane` says which side of the tile layer a layer is drawn on: `back` before tiles, `front`
after. Tile `z_depth +1` overlays and the `front` plane both cover entities; the difference is
the rate (tiles: always `1`; front plane: `> 1`).

## 3. World binding (new `backdrop.json` in the world archive)

```json
{ "version": 1, "stack_key": "neutral_default" }
```

| Key | Rule |
|---|---|
| `stack_key` | stack from the library. Ignored when the world embeds `backdrop/stack.json` |
| `backdrop/stack.json` + PNGs (optional) | an embedded stack, so a world stays self-contained ([TDD_World-Archive](TDD_World-Archive) section 2). Editing layers in the editor makes an embedded copy (copy-on-write) |
| `anchor` (optional) | `{ "world_px_x", "world_px_y" }`. Default: the camera centre at the home view = screen column 0 (or the leftmost column if the map has no column 0), bottom row, clamped by [Math](TDD_Parallax-Scrolling.Math) section 5 |

Corridors: [TDD_Map-Hierarchy](TDD_Map-Hierarchy) gives each corridor a biome, but the world
archive has no corridor yet, so v1 binds per world. When the archive gains corridors
([main](TDD_Parallax-Scrolling) section 6 step 7, deferred), a
corridor's `backdrop_stack_key` and `anchor` override the world values, the anchor defaulting
to the home view of that corridor's own rectangle. A teleport into a corridor with a different
stack swaps the stack and the anchor on the cut frame, so the destination composite is
registered exactly as authored. The camera bound is then that corridor's rectangle.

Non-rectangular maps: the map rectangle is a bounding box, so an L-shaped screen set leaves
empty cells inside the camera bound. In those cells only the backdrop is drawn. The editor
shows them with a dashed outline and logs `world.validate WARN non_rectangular_map
empty_cells=<n>` on load; the game accepts them, because a corridor in the GDD is a straight
run and an L shape is an authoring choice, not an error.

Defaults for new worlds: `backdrop_stacks/biome_defaults.json` maps `biome_key -> stack_key`.
It only proposes; the world stores its choice, so the many-to-many biome/palette mapping of
[GDD_Art-Direction](GDD_Art-Direction#biome-palette) is not forced into one stack per biome.

Editor-only view state (layer `visible`, `opacity`) moves to `user://editor_prefs.json`, keyed
by `stack_key` + layer `name`. It was never runtime data: the game has no layer opacity.

## 4. Validation (load time, `sstd-core::parallax::validate`)

Each failure is one journal line:
`parallax.validate FAIL stack=<key> layer=<name> field=<field> value=<value> rule=<rule>`.

| Rule | Why |
|---|---|
| `parallax_depth` finite with `value > -1`, or the `{ "kind": "infinite" }` tag; `null`, a bare number, the retired `"inf"` string and an unknown `kind` are rejected | `-1` is a layer at the camera (TDD_Parallax-Depth section 2.2) |
| `vertical_damping` in `[0, 1]` | it damps, it is not a rate |
| `plane = back` needs `parallax_depth >= 0`; `plane = front` needs `-0.5 <= parallax_depth < 0` (rate `1` to `2`) | a back layer cannot be nearer than the tiles. The front ceiling exists because the rate grows without bound as depth nears `-1` (`-0.99` gives rate 100), which would move the plane 100 px for every 1 px of camera travel; today's Foreground is `-0.2308` (rate 1.3). A nearer plane is a design change, not an edit |
| within a plane, `draw_order` unique, and ascending `draw_order` has non-increasing `parallax_depth` (the `infinite` tag is largest). The **base layer** (lowest `draw_order` of the back plane) is exempt | far layers are drawn first. The base is the opaque sky canvas: a sun tagged `infinite` must be drawn on top of it, not hidden under it |
| the lowest-`draw_order` back layer has an all-opaque PNG and opaque `fill_above` / `fill_below` | coverage rule, [Math](TDD_Parallax-Scrolling.Math) section 5 |
| a non-`transparent` `fill_above` / `fill_below` needs the PNG's top / bottom row fully opaque (alpha 255 at every pixel) | a fill is that row extended and occludes farther layers like the art ([Math](TDD_Parallax-Scrolling.Math) section 7); it must never hide a see-through edge. Cloud bands therefore get `transparent`, ground bands may fill below (U17) |
| `backdrop.json` `anchor`, when present, lies inside the game camera bound | otherwise clamped with `parallax.anchor CLAMP` ([Math](TDD_Parallax-Scrolling.Math) section 5, U19); a warning, not a rejection |
| `file` exists and is an RGBA PNG; `repeat_x` layers keep gen-backdrop's seamless-edge test | holes are alpha; seams must not show |
| layer count `<= parallax.max_layers` (7) | performance budget, unchanged |

**On rejection** the stack is not loaded. The loader logs the failing rules (one line each),
then one line `parallax.load FALLBACK world=<id> stack=<key> reason=validate` and loads the
library's `neutral_default`, so the world still opens and the editor shows the failure in its
status HUD. `neutral_default` is validated by the same rules in `gen-backdrop`'s tests at build
time (U7 uses its fixtures), so the fallback cannot itself be rejected; if it is missing on
disk the loader returns an error and the view draws nothing but the clear colour, which S1's
first golden would catch. The game never crashes on a bad stack (G15).

## 5. Migration

| Today | Becomes | Rule |
|---|---|---|
| `manifest.json` `version: "1.0"` | `schema_version: 2` | integer; the loader rejects any other value with `rule=schema_version` |
| `manifest.json` `seed` | `generator_seed` | kept as is: it is the only way to regenerate the same art (`gen-backdrop --seed`) |
| `manifest.json` `scroll_scale_x`, `scroll_scale_y` | `parallax_depth`, `vertical_damping` | `1 / rate_x - 1`; `rate_y / rate_x` |
| `repeat_size_x: 1920`, `repeat_size_y: 0` | `repeat_x: true` | period = PNG width |
| `z_index` | `draw_order`; Foreground (`z_index 10`) gets `plane: front` | order preserved |
| `height_px`, `width_px`, `overscan_px` | dropped | read from the PNG; fills replace overscan |
| `backdrop_preview.tscn` `Backdrops.position (-960, -291)` | dropped | it was a per-window-size measurement (#99), not art data |
| `backdrop_preview.tscn` sprite y per layer (1000 / 936) | `ref_screen_top_px` | `old_y - 240` (section 1) |
| sun disc baked into `sky.png` | own `Sun` layer, `sun.png` | same disc constants, new sky height (section 1) |
| world `layers.json` `{name, z_order, path}` | `backdrop.json` (+ embedded stack if a `path` is not in the library) | `z_order < 0` -> `back`, `>= 0` -> `front`; retired `layer_*.png` paths -> default stack, one journal line each |
| world `layers.json` `visible`, `opacity` | `user://editor_prefs.json` | read once on load; never written back to the world |
| `tile_grid_display.gd` `_layers` (in-memory default stack `Near` / `Mid` / `Far`, `z_order -3..-1`, retired `layer_*.png` strips) and its `set_layer_visible` / `set_layer_opacity` | deleted; `ScreenGridDisplay` draws tiles only | the editor's `LayerList` binds to the loaded world's stack through the bridge; visibility and opacity go to editor prefs; the strip art is gone (TDD_Parallax-Background D10) |
| `biome_backdrop_layers` (SQL, doc only, never built) | retired | replaced by the stack library + `biome_defaults.json` |
| config `parallax.vertical_travel_px`, `parallax.subpixel_quantize`, `parallax.default_depths`, `parallax.layer_texture_width_px` | removed (never seeded) | replaced by bounds, snap rule and PNG size |

The loader keeps reading `layers.json` for old worlds and stops writing it. A world with
neither file gets `neutral_default`.
