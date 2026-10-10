# TDD: Parallax Background (Depth-Layered)

> Technical spec for issue #68: parallaxing on the 2D side-scroll background, both
> axes (vertical + horizontal), using **depth-based (layered) parallax** — NOT the
> scanline technique. Authored before any code (documentation-first); the node
> contract is derived from the official Godot
> [2D Parallax tutorial](https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html)
> (revised 2026-09-30, see §3.1).

> **Partly superseded 2026-10-09 by [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling).**
> Still in force here: section 1 intent, section 2 layer model and holes, section 4.1 art
> generation, section 5 D5/D9/D10, and the "2D, not 3D" half of D7. Replaced there: the
> `Camera2D` + `Parallax2D` half of D7 (layers are now placed by an owned function and drawn
> on `CanvasLayer`s), section 3 rendering (`Parallax2D` is no
> longer used), section 3.3 vertical coverage (the 240 px clamp is deleted), section 4 data
> model (`biome_backdrop_layers` is retired), the section 4.2 draw path and persistence,
> section 6 validation, section 7 config.

---

## 1. Intent

A background that scrolls at a fraction of the camera speed gives the side-scrolling
corridor depth without touching gameplay geometry. The tile layer (60x33 viewport,
see [TDD_Map-Hierarchy](TDD_Map-Hierarchy)) is world-locked; every layer between the
tile layer and the camera moves at its own parallax factor.

Two hard constraints come from the feature request (user directive 2026-09-06):

1. **Depth-based (layered) parallax** — multiple independent layers per depth.
2. **No scanline technique.** Scanline parallax splits the frame at a fixed
   horizontal boundary and scrolls the segments at different rates. It cannot
   represent a **hole** in a mid-layer (a gap that reveals the layer behind),
   because the scanline is a single straight cut. The old workaround — placing
   sprites on either side of the scanline to fake a hole — is explicitly not the
   target.

Layered parallax handles holes naturally: a hole is simply a **transparent region
in a layer's texture**; the compositor draws the layers back-to-front and nothing
below is occluded by a transparent pixel.

---

## 2. Layer Model

Each layer is a flat, pre-rendered plane positioned behind the tile layer. The stack
is the five-layer one the official tutorial demonstrates, which is also SSTD's
default:

| Layer | Role | `scroll_scale.x` | `scroll_scale.y` |
|---|---|---|---|
| L0 Sky | sky gradient, sun/moon disc | `0.10` | `0.08` |
| L1 Higher clouds | wispy high cloud band | `0.20` | `0.17` |
| L2 Lower clouds | heavier low cloud band | `0.30` | `0.25` |
| L3 Hills | distant hill silhouette | `0.50` | `0.42` |
| L4 Forest | near detail (canopy, foreground furniture) | `0.70` | `0.60` |
| FG Frontground | **in front of** the tile layer — rushing pillars/cacti | `1.30` | `1.15` |
| Tile layer | gameplay geometry | `1.0` (world-locked, not parallax) | `1.0` |

The horizontal factors are the tutorial's published values verbatim (Sky 0.1, Higher
Clouds 0.2, Lower Clouds 0.3, Hills 0.5, Forest 0.7). The tutorial lists them as
`(x, 1)` because a platformer camera is horizontal-only; SSTD scales the y factor to
roughly `0.85x` so both axes move (§2 rules). The foreground layer uses a factor
**above 1**, which is the tutorial's own "appear closer to the camera" case.

Rules:

- **Both axes independently:** each layer has `factor_x` and `factor_y` in `[0,1]`
  for backdrop layers. Side-scroll corridors are horizontally dominant, so
  `factor_x >= factor_y` for the same layer; vertical scroll (camera bob, sloped
  seams) is small but real, so `factor_y` is never forced to 0.
- `factor = 0` is fully camera-locked (only for static sky art); `factor = 1` is
  world-locked and therefore belongs to the tile layer, never to a backdrop layer.
  The **foreground** layer is the one deliberate exception: `factor > 1` scrolls it
  faster than the camera, which is what makes it read as nearer.
- Depth order is **monotonic**: a nearer layer must have a strictly larger effective
  depth index than everything behind it; compositing is strictly back-to-front.
- At most **7 layers** may be live per screen (L0..L4 plus the foreground, with room
  to sub-split); a **5-layer backdrop + 1 foreground** stack is the default.

### Holes

- A **hole** = a fully transparent region in a layer's texture that lets a farther
  layer (or the clear color) show through, e.g. sky visible through a gap in the
  cloud layer, or a cave mouth in the hills layer.
- Authoring: the art tooling outputs RGBA PNGs per layer; alpha is the hole.
- **Prohibited:** scanline splits; fake-hole sprites straddling a scanline; per-layer
  textures that clip the camera region at layer boundaries.

---

## 3. Rendering

### Camera

The rendering runtime introduces a `Camera2D` driven by the active screen + player
position (horizontal across corridor screens, vertical within the 60x33 viewport).
This camera is the single input to the parallax system.

### Compositing

Use Godot 4.4+ built-in `Parallax2D` nodes — one per backdrop layer, parented in the
world under the camera. `Parallax2D` is the tutorial's recommended node;
`ParallaxBackground` + `ParallaxLayer` are the deprecated pair it replaces.

```
World
├── Camera2D
├── Tile layer (Node2D, factor 1)
└── Backdrops
    ├── Parallax2D L0 Sky        scroll_scale = (0.10, 0.08)  z = 0
    ├── Parallax2D L1 HighClouds scroll_scale = (0.20, 0.17)  z = 1
    ├── Parallax2D L2 LowClouds  scroll_scale = (0.30, 0.25)  z = 2
    ├── Parallax2D L3 Hills      scroll_scale = (0.50, 0.42)  z = 3
    ├── Parallax2D L4 Forest     scroll_scale = (0.70, 0.60)  z = 4
    └── Foreground (z above the tile layer) scroll_scale = (1.30, 1.15)
```

`Parallax2D.scroll_scale` is a per-axis `Vector2`, which satisfies the both-axes
requirement directly. `z_index` gives depth order without sorting cost. No script
ticks any layer per frame: the camera transform alone moves them.

### 3.1 Node contract (source and scope)

The node-level contract is taken from the official
[2D Parallax tutorial](https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html).
The rules SSTD adopts, and why each one exists in the tutorial:

| Rule | Property | Reason (tutorial section) |
|---|---|---|
| One `Parallax2D` per independently-scrolling depth | — | *Getting started* |
| Per-axis speed multiplier; `<1` further, `>1` nearer, `0` locked | `scroll_scale` | *Scroll scale* |
| Child texture's **top-left sits on the `(0,0)` crossing** — set `centered = false`, never leave a `Sprite2D` centered on the origin | `Sprite2D.centered` | *Poor positioning*: a centered texture leaves the infinite-repeat canvas only partly covered |
| Texture must cover the viewport **before** `repeat_size` is set | texture size | *Poor sizing* |
| Horizontal tiling illusion by snapping at a period | `repeat_size = (1920, 0)` | *Infinite repeat* |
| Start the loop at a different phase | `scroll_offset` | *Scroll offset* |
| Extra repeats when the camera zooms out and the texture no longer covers | `repeat_times` | *Repeat times* |
| Keep the texture at least as large as the viewport by scaling the node or its children | `scale` / child `scale` | *Scale the Parallax2D* / *Scale the child nodes* |
| Per-viewport visibility via `visibility_layer` + `Viewport.canvas_cull_mask` | — | *Split screen* — **not used yet**; SSTD has no split screen, recorded so the escape hatch is known |

**The tutorial ships no downloadable assets.** Verified 2026-09-30 four ways: the
rendered page and the raw `tutorials/2d/2d_parallax.rst` reference only
`img/2d_parallax_*.webp` screenshots plus one `.webm`; the `tutorials/2d/img/`
listing in `godot-docs` contains only those images; the page's original pull request
(#9587) names no asset source; and `godot-demo-projects/2d/` has no parallax demo.
The page was added 2024-07-08 and no revision has ever carried an asset bundle. So
the tutorial is the **mechanism** contract only — the art is produced by §4.1.

### 3.2 Screen geometry

The authored texture size is not a free choice; it follows from the grid.

| Quantity | Value | Source |
|---|---|---|
| Tiles per screen | 60 x 33 | `grid.max_tiles_per_screen_x/y` (config defaults 60/33) |
| Tile size | 32 x 32 px | `grid.tile_width/height_in_pixels` |
| Gameplay screen | **1920 x 1056 px** | 60x32, 33x32 |
| Editor window viewport | 1920 x 1080 px | `window/viewport_width/height` in `project.godot` |
| Authored layer width | **1920 px** | exactly the screen width, so nothing is scaled and nothing blurs |

Because the width is 1:1, the tutorial's two escape hatches (scale the node, scale
the children) are unnecessary. Vertical coverage is handled by §3.3 overscan rather
than by a vertical repeat, because a vertical `repeat_size` leaves an empty block
above and below a horizontal-only stack (the tutorial's *Repeat times* caveat).

### 3.3 Vertical coverage

With `factor_y < 1`, a layer moves less than the camera, so it needs vertical
overscan to stay covered for the camera's travel. The runtime clamps vertical
camera travel to a budget and each layer is authored `overscan` px taller than its
visible band:

- `parallax.vertical_travel_px = 240` — the clamp on camera y (also the
  `VScrollBar` maximum in the Simulator verification view).
- Sky is authored `1080 + 240 = 1320` px tall; the strips are authored with the same
  240 px of headroom, positioned so the horizon lands at the intended screen line.

No vertical `repeat_size`, so a camera that exceeds the budget is a visible bug
rather than a silently repeating one.

### 3.4 Performance

- **No per-frame recompute.** Layers are textures; the camera transform alone moves
  them. No per-tile redraw, no script tick per layer.
- Sub-pixel sampling quantized to 0.5 px to avoid shimmer (see §6 validation).
- Budget: 5 backdrop layers + 1 foreground, ≤ 2 full-screen max textures per layer
  band, everything GPU-culled behind the camera.

---

## 4. Data Model

Backdrops are **corridor-biome-driven**, consistent with the map hierarchy
([TDD_Map-Hierarchy](TDD_Map-Hierarchy): corridors carry a biome; screens are reusable
templates). A corridor's biome selects a layer stack; no per-screen backdrop data is
required in v1.

```sql
-- Per-biome default layer stack (parallels GDD_Art-Direction biome palette)
CREATE TABLE biome_backdrop_layers (
    biome_key   TEXT NOT NULL REFERENCES biome_types(key),
    layer_index INTEGER NOT NULL,            -- 0 (deepest) .. n (nearest)
    depth       INTEGER NOT NULL,            -- 0..4 (L0..L4; may sub-split)
    palette_key TEXT NOT NULL,               -- GDD_Art-Direction palette (visual)
    factor_x    REAL NOT NULL CHECK (factor_x >= 0.0 AND factor_x <= 1.0),
    factor_y    REAL NOT NULL CHECK (factor_y >= 0.0 AND factor_y <= 1.0),
    texture_key TEXT NOT NULL,               -- RGBA PNG slot (alpha = holes)
    repeat_x    INTEGER NOT NULL DEFAULT 0,
    repeat_y    INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (biome_key, layer_index)
);

-- v2 (deferred): per-screen override hook
-- ALTER TABLE screen_backdrop_overrides (
--     screen_key  TEXT PRIMARY KEY,
--     layer_index INTEGER,
--     texture_key TEXT,
--     factor_x    REAL, factor_y REAL,
--     FOREIGN KEY (screen_key) REFERENCES screen_templates(key)
-- );
```

The myth "biome = art palette" explicitly does **not** hold here: `biome_key` is the
gameplay terrain enum ([TDD_Enum-Tables](TDD_Enum-Tables#biome-types)), `palette_key`
is the visual taxonomy (issue #24) — the stack binds them per corridor.

The `CHECK` bounds are written for backdrop layers, whose factors live in `[0,1]`. The
foreground layer (§2) exceeds 1 by design, so it is **not** stored in this table; it
is a renderer-side z-above-tile-layer plane, not a biome backdrop row.

### 4.1 Layer generation (issue #68, self-generated art)

**Art is generated in-repo, by `tools/gen-backdrop`.** No external art pack is used
and none is planned: SSTD is a deliberate exercise in working with an LLM as the
only co-developer, and pulling in third-party asset packs introduces external
dependencies and licence review into that. Revisit only if @me asks for it.

The crate is a workspace member alongside `tools/import-tiles` and
`tools/slice-layers`, and follows the same shape: `image = "0.25"`, `serde` +
`serde_json` for config, journal-grade stdout lines carrying inputs, dimensions and
output paths, `run() -> Result<PathBuf, String>`.

```
Usage: gen-backdrop [--out DIR] [--width 1920] [--overscan 240] [--seed N]
Outputs: sky.png, clouds_high.png, clouds_low.png, hills.png, forest.png
         + manifest.json (per-layer scroll_scale, repeat_size, z_index, size)
```

The one hard requirement on the generator is **seamlessness**: a layer whose left and
right edges differ shows a visible join when `repeat_size` tiles it. The technique is
a value-noise lattice that **wraps in x** at the texture width, so any texture
sampled over `[0, width)` tiles exactly. fBm over that noise halves the period per
octave so the wrap survives at every scale.

| Layer | Texture | Recipe (all x-periodic) |
|---|---|---|
| `sky` | 1920 x 1320 | 3-stop vertical gradient + one octave of fBm haze + one sun disc. Fully opaque: no holes. |
| `clouds_high` | 1920 x 320 + headroom | `alpha = smoothstep(t0, t1, fbm)` — **this is the hole proof**: sky shows through the alpha cutouts |
| `clouds_low` | 1920 x 320 + headroom | same shape, lower frequency, different seed |
| `hills` | 1920 x 384 + headroom | periodic heightfield `h(x) = base + amp * fbm`, opaque fill below `h`, darker rim |
| `forest` | 1920 x 320 + headroom | periodic canopy blob union over an opaque ground band |

`manifest.json` is the single source of truth for the scene and the tests, so a
factor is never pinned in two places and allowed to drift. The first pass is
deliberately **palette-agnostic** (neutral greys/blue-greys): the purpose is to prove
the mechanism, and biome palettes from [GDD_Art-Direction](GDD_Art-Direction#parallax-background)
are a later, separate pass that re-tints these same layers.

Unit tests required in the crate (each must be shown to fail by mutation before it is
trusted): edge columns are identical on every layer; sky alpha is 255 everywhere;
each cloud layer's alpha histogram has both a populated and an empty bucket;
every factor is in `[0,1]` with `factor_x > factor_y`; two runs at the same seed
produce byte-identical PNGs.

### 4.1.1 Retired path: MP4 flow recovery (`tools/slice-layers`)

The first attempt at obtaining layers had no per-layer source art — only a rendered
camera-pan video survived. `tools/slice-layers` (issue #74) recovered layers from it
by **flow, not ML**: measured horizontal displacement between two frames ~1 s apart
encodes depth directly, so an 8x8 SAD block match, a displacement histogram
clustered into bands, and a feathered RGBA compose produced `layer_0..2.png` plus a
`displacement.png` diagnostic, with factors seeded from the measured far/near delta
ratio.

That output is **being retired** with the 5-layer restack. The tool stays in the
workspace as a documented one-off recovery path, with its caveat recorded in its own
README: its only inputs are the renders `assets/samples/preview-with-parallax*.mp4`
and the 1 fps frame directory, both **gitignored and local-only** (user directive
2026-09-13), so a fresh clone can never re-run it. It is not the normal path to
layers; §4.1 is.

### 4.2 Layer management in the Map Editor (editor tooling)

The runtime model above (`biome_backdrop_layers`) is DB-driven. The **Map Editor**
needs an authoring view of the same stack. This section covers the editor-side
tooling; the runtime DB binding remains v2.

**Data structure** — `editor/scripts/tile_grid_display.gd` owns a single
`_layers: Array[Dictionary]`, each entry:

```gdscript
{
    "name": String,        # display name in the editor
    "z_order": int,        # < 0 behind tile grid, >= 0 in front (the sandwich)
    "visible": bool,
    "opacity": float,      # [0,1], honored via draw_texture_rect modulate
    "path": String,        # res:// PNG for the layer art ("" = transparent)
    "texture": Texture2D,  # lazily loaded cache slot
}
```

**Array order is NOT draw order.** `_layers` is stored front-to-back for the UI
list; drawing sorts by `z_order` ascending within each side of the grid
(`_sorted_layer_indices(back: bool)`, `tile_grid_display.gd:122`).

The default stack maps 1:1 onto §2: the six entries are `Foreground`
(front, `z_order` >= 0, empty placeholder for foreground eye-candy) plus
`Sky` / `HighClouds` / `LowClouds` / `Hills` / `Forest` (L0..L4) behind the grid,
all pointing at the `gen-backdrop` outputs. The 6 entries sit under the §2 cap of 7.

> **Retired with the old art:** the previous default stack used the sliced
> `layer_0/1/2.png` bands and a horizontally repeated `layer_2_strip_x5.png` collision
> strip, so the near band was tile-backed and carried collision data. The new
> `forest` layer is decorative. A collidable near band is a fresh image-to-tiles
> import (below), not a restoration — and existing worlds keep their imported cells
> regardless, because those cells live in the world package, not in the PNG.

**Backdrop art to editable tiles** (issue [#76](https://github.com/HidekiAI/sidescroll-towerdefense/issues/76))
— `ImgMapBtn` in the Map Editor bottom bar opens a PNG and runs
`_on_img_map_import` -> `_import_image_to_tiles` (`map_editor.gd:2104`):

1. The source is resampled to exactly `_grid_w * STAMP_CELL` by
   `_grid_h * STAMP_CELL` with `Image.INTERPOLATE_CUBIC`, so the whole image maps
   one-to-one onto the screen grid regardless of its authored resolution.
2. Per cell, the average RGB is taken over pixels with `alpha >= 0.5`; a cell that
   is fully transparent is skipped, leaving no cell there.
3. `_nearest_terrain_key` (`map_editor.gd:2145`) picks the terrain type with the
   smallest squared RGB distance to its `color_hex`, then rejects two cases:
   `air` is never returned, and a squared distance above `0.25` is rejected.
   Either rejection skips the cell.
4. The winner is written as `_tiles[_key(gx, gy)] = key` and `_tile_data` for that
   cell is **erased**, so no flip, `sub_tile_mask` or `z_depth` from a previous
   placement survives the import.

Rule 3 is what feeds the hole model in §2: sky in the source art becomes *no cell
at all* rather than an `air` tile, which is the same "absence of art shows the
layer behind" outcome the alpha cutouts produce. Journal lines bracket the pass
(`image->terrain import start` / `image->terrain done: <path> (<n> cells)`).

**Verify**: `editor/tests/test_image_to_map.gd` guards `_nearest_terrain_key` and
`_import_image_to_tiles` (9 assertions).

**Draw sandwich** — compositing back-to-front:

```
back layers (z_order < 0, ascending) -> tile grid (gameplay) -> front layers (z_order >= 0, ascending)
```

**Operations** (owner: `tile_grid_display.gd`): `add_layer(back: bool)`,
`remove_layer(index)`, `swap_layer_z(a, b)` (reorder — takes two indices, not a
direction), `set_layer_visible(index, visible)`, `set_layer_opacity(index,
opacity)`, `set_layer_name(index, name)`, `get_layers()`, `set_layers(layers)`.
Each mutates `_layers` + `queue_redraw()`. `set_layers()` early-returns on an
empty array, which is what makes the no-`layers` fallback a no-op rather than a
wipe.

**UI** (owner: `map_editor.gd`, mirrored in BOTH `map_editor.tscn` AND
`main.tscn` per issue #75): `LayerList` (`ItemList`, one row per layer,
front-to-back), `LayerVisible` (`CheckButton`), `LayerOpacity` (`HSlider`),
`LayerName` (`LineEdit`), and `AddLayerBtn` / `DelLayerBtn` / `UpLayerBtn` /
`DownLayerBtn` (labelled `+` / `-` / `^` / `v`) inside `LeftPanel/LayerBox`.
Keep the node names in sync across both scenes when editing.

**Persistence** — `map_editor.gd` `_serializable_layers()` copies
`tile_grid.get_layers()` minus the `texture` cache slot and is passed as the final
positional argument to `WorldArchive.save_world`, which writes it under the `layers`
key (`world_archive.gd:135`). `_load_world_package()` reads that key back and calls
`tile_grid.set_layers()`. A world package without `layers` keeps the default stack
(backward compatible).

> **Known gap (not yet fixed):** the legacy single-screen `.json` path does not
> round-trip layers. `_on_import_file` -> `_load_screen_file` -> `_apply_screen`
> goes through `_serialize()`, which has no layer payload at all. Only the `.zip`
> world-package path saves and restores them. Opening an old single-screen JSON
> therefore shows the default stack regardless of what was authored. Tracked as its
> own follow-up issue, deliberately not bundled into the restack.

**Editor-vs-runtime reconciliation** — the editor `_layers` entries correspond
one-to-one to `biome_backdrop_layers` rows: `path` -> `texture_key`, editor `z_order`
ordering -> `layer_index` + `depth`, and the runtime `factor_x/factor_y` come from
`manifest.json` (§4.1). The editor composes statically (no camera); the runtime adds
scroll factors.

---

## 5. Design Decisions

| # | Decision | Choice | Rationale |
|---|---|---|---|
| D1 | Engine mechanism | `Parallax2D` built-in nodes | idiomatic Godot 4.4+, per-axis `scroll_scale`, zero custom shader code to maintain; the tutorial recommends it over `ParallaxLayer`/`ParallaxBackground` |
| D2 | Stack ownership | corridor biome -> `biome_backdrop_layers` | screens are immutable reusable templates; one biome = one visual identity |
| D3 | Per-screen overrides | deferred (v2 column) | not needed for first corridor visuals; keeps ScreenTemplate immutable |
| D4 | Horizon vs parity | `factor_x >= factor_y` per layer | side-scroll is horizontally dominant, but vertical parallax is required |
| D5 | Hole mechanism | transparent (alpha) layer cutouts | the only mechanism that supports arbitrary hole shapes; scanline fakes prohibited |
| D6 | Layer count | **5 backdrop + 1 foreground default, 7 max** (was 3 / 7) | the tutorial's five-layer stack reads as a coherent depth ladder and 5+1 still leaves headroom under the cap |
| D7 | **Background is 2D, not 3D** | `Camera2D` + `Parallax2D` layers; no 3D scene/world | see Why 2D, not 3D below |
| D8 | **Node contract source** | the official 2D Parallax tutorial | its pitfalls (sizing, positioning, repeat) are documented failure modes with fixes, so following it removes a class of guesswork; §3.1 lists exactly which of its rules are adopted |
| D9 | **Art source** | self-generated by `tools/gen-backdrop`; no external asset pack | the tutorial ships no assets, and SSTD is deliberately an LLM-co-developer exercise without external art dependencies or licence review. Revisit only on @me's request. |
| D10 | Old sliced art | deleted, not kept as a fallback | it was recovered from a gitignored local-only video (issue #74), so it is unreproducible from a clean clone; keeping it would leave an unmaintainable artifact whose provenance a fresh clone cannot check |

### Why 2D, not 3D (decided 2026-09-10)

Considered and rejected: a 3D background (perspective depth planes behind the 2D
game) to get "free" parallax. The art direction here is **depth-layered, not
perspective** — layers do not converge to a vanishing point, so 3D buys nothing
the 2D factor model already gives. 3D would add a second pipeline: a `Camera3D`
with its own world/viewport, depth meshes or billboards, lighting, 3D asset
modeling, plus a fork between the 2D editor + test suite and the 3D scene. The
existing suite is entirely 2D (`godot --headless` editor tests). The native 2D
feature (`Parallax2D` per-layer `scroll_scale`, both axes) is the platform
mechanism; the 3D route is infrastructure added to avoid typing two numbers.
Revisit only if a true perspective backdrop (vanishing-point starfield) is ever
wanted — retire this note then.

---

## 6. Validation Checklist

- `factor_x`, `factor_y` within `[0,1]` for every seeded backdrop layer
  (schema CHECK + test). The foreground layer is exempt (§4) and asserts `> 1`.
- Depth ordering monotonic: every `(biome_key, layer_index)` chain has non-decreasing
  `depth`.
- Biome completeness: every `biome_types.key` has a full L0..L4 stack seeded;
  every GDD_Art-Direction palette has at least one biome mapping (issue #24 matrix).
- Art pass (editor-side validation): each `texture_key` resolves to an RGBA PNG whose
  alpha is non-trivial only where holes are intended; **the layer's first and last
  column are identical** (the seamless-repeat precondition, §4.1).
- **Camera drift test:** moving the camera by `(dx, dy)` moves layer `n` by
  `(dx * factor_x, dy * factor_y)` within 0.5 px quantization tolerance, on **both
  axes**.
- **Visibility test:** the verification scene's backdrop strip is actually
  `visible` in the instantiated editor scene tree. A static-contract test that never
  instantiates the scene passed GREEN while the strip was hidden, which is how the
  gap behind the old "runtime rendering unverified" note went unnoticed.
- **Positioning test:** no `Sprite2D` in a parallax layer is centered on the
  `(0,0)` crossing, and each layer sets a non-zero `repeat_size.x` (§3.1).
- Artifact test (falsifiability): every test above must be shown to go red by
  mutating the thing it claims to check — zero one `scroll_scale`, flip one
  `centered`, set one `repeat_size` to 0, set the strip's `visible` to false.

---

## 7. Config (forward — not yet seeded)

Seeded with the runtime implementation, not before:

| Key | Default | Description |
|---|---|---|
| `parallax.max_layers` | 7 | Hard cap on live backdrop layers |
| `parallax.default_depths` | `["0","1","2","3","4"]` | Default L0..L4 split |
| `parallax.subpixel_quantize` | `0.5` | Sub-pixel sampling quantization (px) |
| `parallax.vertical_travel_px` | `240` | Clamp on camera y; drives layer overscan (§3.3) |
| `parallax.layer_texture_width_px` | `1920` | Authored layer width; must equal the screen width (§3.2) |

---

## 8. References

- Issue #68 (feature request + acceptance criteria), issue #74 (retired MP4 flow
  recovery), issue #76 (backdrop art to editable tiles)
- Issue #24 (gameplay biome vs visual palette taxonomy separation)
- [2D Parallax tutorial](https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html)
  — the node contract (§3.1)
- [GDD_Art-Direction](GDD_Art-Direction#parallax-background) — gameplay intent + per-palette layer stacks
- [TDD_Map-Hierarchy](TDD_Map-Hierarchy), [TDD_Enum-Tables](TDD_Enum-Tables#biome-types)
