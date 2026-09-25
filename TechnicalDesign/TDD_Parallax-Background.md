# TDD: Parallax Background (Depth-Layered)

> Forward design for issue #68: parallaxing on the 2D side-scroll background, both
> axes (vertical + horizontal), using **depth-based (layered) parallax** — NOT the
> scanline technique. Authored before any code (documentation-first).

---

## 1. Intent

A background that scrolls at a fraction of the camera speed gives the side-scrolling
corridor depth without touching gameplay geometry. The tile layer (60×33 viewport,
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

Each layer is a flat, pre-rendered plane positioned behind the tile layer:

| Layer | Role | Parallax factor (both axes) |
|---|---|---|
| L0 (depth 0) | Sky / distant silhouette (sun, moon, far mountains) | `0.05 – 0.2` |
| L1 (depth 1) | Mid backdrop (background structures, distant terrain) | `0.25 – 0.5` |
| L2 (depth 2) | Near backdrop (foliage, foreground furniture, fine detail) | `0.55 – 0.9` |
| Tile layer | Gameplay geometry | `1.0` (world-locked, not parallax) |

Rules:

- **Both axes independently:** each layer has `factor_x` and `factor_y` in `[0,1]`.
  Side-scroll corridors are horizontally dominant, so `factor_x >= factor_y` for the
  same layer; vertical scroll (camera bob, sloped seams) is small but real, so
  `factor_y` is never forced to 0.
- `factor = 0` is fully camera-locked (only for static sky art); `factor = 1` is
  world-locked and therefore belongs to the tile layer, never to a backdrop layer.
- Depth order is **monotonic**: a nearer layer must have a strictly larger effective
  depth index than everything behind it; compositing is strictly back-to-front.
- At most **7 layers** may be live per screen (L0..L2 split into sub-depths);
  a tighter 3-layer budget (L0/L1/L2) is the default.

### Holes

- A **hole** = a fully transparent region in a layer's texture that lets a farther
  layer (or the clear color) show through, e.g. a cave mouth in the mid backdrop that
  reveals the sky silhouette behind it.
- Authoring: the art tooling outputs RGBA PNGs per layer; alpha is the hole.
- **Prohibited:** scanline splits; fake-hole sprites straddling a scanline; per-layer
  textures that clip the camera region at layer boundaries.

---

## 3. Rendering

### Camera

The rendering runtime introduces a `Camera2D` driven by the active screen + player
position (horizontal across corridor screens, vertical within the 60×33 viewport).
This camera is the single input to the parallax system.

### Compositing

Use Godot 4.4 built-in `Parallax2D` nodes — one per backdrop layer, parented in the
world under the camera:

```
World
├── Camera2D
├── Tile layer (Node2D, factor 1)
└── Backdrops
    ├── Parallax2D L0   scroll_scale = (0.1, 0.08)   z = 0
    ├── Parallax2D L1   scroll_scale = (0.35, 0.25)  z = 1
    └── Parallax2D L2   scroll_scale = (0.7, 0.5)    z = 2
```

`Parallax2D.scroll_scale` is a per-axis `Vector2`, which satisfies the both-axes
requirement directly. Layer children are pre-rendered `Sprite2D`/`TextureRect`
(static within the screen; none of them move on their own). `z_index` gives depth
order without sorting cost.

### Performance

- **No per-frame recompute.** Layers are textures; the camera transform alone moves
  them. No per-tile redraw, no script tick per layer.
- Layer textures sized to the screen viewport with a small overscan margin; `repeat`
  enabled only for continuous backdrops (sky gradients), never for silhouette art.
- Sub-pixel sampling quantized to 0.5 px to avoid shimmer (see §6 validation).
- Budget: ≤ 7 live layers, ≤ 2 full-screen 4K max textures (default 1920×1080 or
  1152×648 per screen), everything GPU-culled behind the camera.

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
    depth       INTEGER NOT NULL,            -- 0,1,2 (L0/L1/L2; may sub-split)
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

### 4.1 Source-art recovery (issue #74 — `tools/slice-layers`)

When only a rendered parallax video survives (no per-layer source art), the layers
are recovered by **flow, not ML**: the video is a camera pan, so the measured
per-region horizontal displacement between two frames encodes depth directly
(far = small delta, near = large delta). The `slice-layers` tool (Rust, workspace
member, mirrors `import-tiles` style) runs:

1. Coarse block match at 1/4 scale (16x16 SAD, horizontal search, pyramid) over
   two frames ~1 s apart -> displacement map.
2. Cluster the displacement histogram into `--bands` (default 3) -> per-band mask.
3. Compose full-res RGBA per band with 1-2 px feathered alpha seams -> `layer_N.png`
   (far to near) + `displacement.png` diagnostic. Untextured sky mismatches are
   detected (SAD floor) and nearest-reliable filled, logged.
4. Optionally `--depth <png>` skips flow and uses an external 2.5D tool depth map.

Outputs land in `biome_backdrop_layers.texture_key` slots; factors seeded from the
measured far/near delta ratio. This is tooling only — #68's runtime renderer
(Parallax2D wiring, camera-driven `scroll_scale`) is separate and still open.

**Provenance / repo policy (2026-09-13):** the source MP4 renders
(`assets/samples/preview-with-parallax-extended.mp4`, 20s, and
`preview-with-parallax.mp4`, 10s — two *different* renders) are kept **local-only**
and gitignored (`.gitignore`: `assets/samples/*.mp4`); they are NOT committed to
the repo and are not slated for LFS. A fresh clone therefore cannot recompute the
layers from scratch; the committed `assets/backdrop_layers/*.png` are the derived
artifact of record. To replay against the local files:
`cargo run --release -p slice-layers -- <frame_a> <frame_b> --out assets/backdrop_layers`
with `/tmp`-extracted frame pairs (1 fps frames live in
`assets/samples/preview-with-parallax-extended/`, also ignored).

### 4.2 Layer management in the Map Editor (editor tooling, in-flight on #68)

The runtime model above (`biome_backdrop_layers`) is DB-driven. The **Map Editor**
needs an authoring view of the same stack — a dynamic, in-memory layer list that
lets the designer compose the backdrop *before* the runtime bindings exist. This
section covers the editor-side tooling; the runtime DB binding remains v2.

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

The default stack (4 layers) maps onto §2 as: `Foreground` (front, empty
placeholder for foreground eye-candy — pillars, cacti rushing past) drawn in
front of the tile grid; `Near`/`Mid`/`Far` (L2/L1/L0 from §2) drawn behind it,
remapped from the sliced PNGs `layer_2_strip_x5.png` / `layer_1.png` /
`layer_0.png` (`tile_grid_display.gd:22`). `Near` uses the horizontally
repeated x5 collision strip, not the single-width `layer_2.png`, so the near
band tiles across a 60-tile screen without a seam.

**Backdrop art to editable tiles** (issue [#76](https://github.com/HidekiAI/sidescroll-towerdefense/issues/76))
— the layers above reference tile-backed strips, so the sliced art has to become
real, editable map cells before it can be composited. `ImgMapBtn` in the Map
Editor bottom bar (`map_editor.gd:77`, wired at `map_editor.gd:125`) opens a PNG
and runs `_on_img_map_import` -> `_import_image_to_tiles` (issue #76,
`map_editor.gd:2104`):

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
`_import_image_to_tiles` (9 assertions). A real near-band import of `layer_2.png`
produced 1621 cells. The resulting tiles are the tile-backed strip the `Near`
layer composites, and they carry collision data, so the near band is collidable
in both the Simulator stack and the Map Editor grid.

**Draw sandwich** — compositing back-to-front:

```
back layers (z_order < 0, ascending) -> tile grid (gameplay) -> front layers (z_order >= 0, ascending)
```

**Operations** (owner: `tile_grid_display.gd`): `add_layer(back: bool)`,
`remove_layer(index)`, `swap_layer_z(a, b)` (reorder — takes two indices, not
a direction), `set_layer_visible(index, visible)`, `set_layer_opacity(index,
opacity)`, `set_layer_name(index, name)`, `get_layers()`, `set_layers(layers)`.
Each mutates `_layers` + `queue_redraw()`. `set_layers()` early-returns on an
empty array, which is what makes the no-`layers` fallback a no-op rather than a
wipe.

**UI** (owner: `map_editor.gd`, mirrored in BOTH `map_editor.tscn` AND
`main.tscn` per issue #75): `LayerList` (`ItemList`, one row per layer,
front-to-back), `LayerVisible` (`CheckButton`), `LayerOpacity` (`HSlider`),
`LayerName` (`LineEdit`), and `AddLayerBtn` / `DelLayerBtn` / `UpLayerBtn` /
`DownLayerBtn` (labelled `+` / `-` / `^` / `v`) inside `LeftPanel/LayerBox`,
replacing the static 4-CheckButton layer box. Keep the node names in sync across
both scenes when editing.

**Persistence** — `map_editor.gd` `_serializable_layers()` (line 240) copies
`tile_grid.get_layers()` minus the `texture` cache slot and is passed as the
final positional argument to `WorldArchive.save_world`, which writes it under
the `layers` key (`world_archive.gd:135`). `_load_world_package()` reads that
key back and calls `tile_grid.set_layers()` (`map_editor.gd:1240-1252`). A world
package without `layers` keeps the 4-layer default (backward compatible).

> **Known gap (not yet fixed):** the legacy single-screen `.json` path does not
> round-trip layers. `_on_import_file` -> `_load_screen_file` -> `_apply_screen`
> goes through `_serialize()`, which has no layer payload at all. Only the
> `.zip` world-package path saves and restores them. Opening an old single-screen
> JSON therefore shows the default stack regardless of what was authored.

**Editor-vs-runtime reconciliation** — the editor `_layers` entries correspond
one-to-one to `biome_backdrop_layers` rows: `path` -> `texture_key`, editor
`z_order` ordering -> `layer_index`+`depth`, and the runtime `factor_x/factor_y`
come from the recovered seed (§4.1). The editor composes statically (no camera);
the runtime adds scroll factors.

---

## 5. Design Decisions

| # | Decision | Choice | Rationale |
|---|---|---|---|
| D1 | Engine mechanism | `Parallax2D` built-in nodes | idiomatic Godot 4.4, per-axis `scroll_scale`, zero custom shader code to maintain |
| D2 | Stack ownership | corridor biome -> `biome_backdrop_layers` | screens are immutable reusable templates; one biome = one visual identity |
| D3 | Per-screen overrides | deferred (v2 column) | not needed for first corridor visuals; keeps ScreenTemplate immutable |
| D4 | Horizon vs parity | `factor_x >= factor_y` per layer | side-scroll is horizontally dominant, but vertical parallax is required |
| D5 | Hole mechanism | transparent (alpha) layer cutouts | the only mechanism that supports arbitrary hole shapes; scanline fakes prohibited |
| D6 | Layer count | 3 default / 7 max | depth cues at 3 layers read well; 7 keeps VRAM + culling trivial |
| D7 | **Background is 2D, not 3D** | `Camera2D` + `Parallax2D` layers; no 3D scene/world | see Why 2D, not 3D below |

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

- `factor_x`, `factor_y` within `[0,1]` for every seeded layer (schema CHECK + test).
- Depth ordering monotonic: every `(biome_key, layer_index)` chain has non-decreasing
  `depth`.
- Biome completeness: every `biome_types.key` has a full L0/L1/L2 stack seeded;
  every GDD_Art-Direction palette has at least one biome mapping (issue #24 matrix).
- Art pass (editor-side validation): each `texture_key` resolves to an RGBA PNG whose
  alpha is non-trivial only where holes are intended.
- Camera drift test: moving the camera by `(dx, dy)` moves layer `n` by
  `(dx * factor_x, dy * factor_y)` within 0.5 px quantization tolerance.

---

## 7. Config (forward — not yet seeded)

Seeded with the runtime implementation, not before:

| Key | Default | Description |
|---|---|---|
| `parallax.max_layers` | 7 | Hard cap on live backdrop layers |
| `parallax.default_depths` | `["0","1","2"]` | Default L0/L1/L2 split |
| `parallax.subpixel_quantize` | `0.5` | Sub-pixel sampling quantization (px) |

---

## 8. References

- Issue #68 (feature request + acceptance criteria)
- Issue #24 (gameplay biome vs visual palette taxonomy separation)
- [GDD_Art-Direction](GDD_Art-Direction#parallax-background) — gameplay intent + per-biome layer stacks
- [TDD_Map-Hierarchy](TDD_Map-Hierarchy), [TDD_Enum-Tables](TDD_Enum-Tables#biome-types)