# TDD: Collision Map Tooling

> Status: import-time mask seeding shipped (#126); the quadrant paint UI shipped in #63. Painting the per-pixel mask directly remains a planned extension.
> Ref: [Issue #63](https://github.com/HidekiAI/sidescroll-towerdefense/issues/63)

## 1. Purpose

The collision datum is the **per-pixel solidity mask**: a tile pixel is solid iff its alpha is not `0x00`, and every pixel below the first solid pixel in a column is solid. `tools/import-tiles` seeds the mask from the tile art at import, so the draw path and both steppers read one datum and neither decodes a PNG at runtime. The mask is authored data rather than the art alone, which is what lets this tooling correct it without re-cutting a PNG.

**Alpha is collision, not a visual channel.** A tile's alpha cannot double as fog, smoke or shadow: the same alpha is the collider, so lowering it to look foggy would also open a hole in the floor and drop the walker through it. Atmosphere belongs on its own render LAYER above the tiles, which leaves the collision mask untouched; lifting the fog is then one change to that layer's alpha (to `0x00`), not a re-cut of every tile under it.

The `world.zip` ships tiles whose masks may predate updated auto-detect logic or art revisions. This TDD specifies editor tooling for:

1. **Bulk re-detection** -- recompute the per-pixel mask for all (or a subset of) terrain keys from their PNG artwork
2. **Direct paint** -- interactively toggle solid pixels of a cell's collision mask on the map grid
3. **Smart brush paint** -- paint with a resizable brush that auto-detects the per-pixel mask for each tile the brush passes over

All operations are surfaced through a single **"Collision Map"** dropdown button in the Map Editor TopBar.

The tile-data field is `solid_mask`, one bit per tile pixel; the import tool and the Rust tile struct must use the same name. The four-bit `sub_tile_mask` quadrant field is the coarser predecessor of that mask. It stays in the schema and keeps its place in [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution), but it is no longer the paint target: 4 bits cannot express a 32-row slope edge.

## 2. UI Design

### 2.1 Collision Map Button

- **Location:** Map Editor TopBar, immediately right of the existing `CollisionBtn` (CheckButton)
- **Widget type:** `Button` that opens a `PopupMenu`
- **Menu items:**

| Index | Label | Behavior |
|---|---|---|
| 0 | Update All Tiles in World | Bulk auto-detect for every terrain key placed on any screen |
| 1 | Update Selected Terrain | Auto-detect only the terrain type currently selected in the palette |
| 2 | --- (separator) | -- |
| 3 | Paint Direct (pixel toggle) | Enter direct pixel toggle paint mode |
| 4 | Paint Smart Brush (auto-detect) | Enter smart brush paint mode with auto-detection |

- **TopBar layout after change:**

```
[Screen] [Spin] [Paint] [Erase] [Collision] [Collision Map]
```

### 2.2 Direct Paint Mode

When "Paint Direct (pixel toggle)" is active:

- The collision overlay (`show_collision`) is forced on
- The mask is edited at **tile-pixel granularity**; at 1:1 zoom one mask pixel is one screen pixel
- The hovered mask pixel is highlighted with a brighter overlay
- **Left-click** toggles that pixel's solidity in the cell's per-pixel mask
- **Left-drag** paints as the mouse moves across pixels and cells
- **Escape** or re-clicking the "Collision Map" button exits paint mode
- `info_label` shows: `"Collision Paint [Direct]: click to toggle pixels [Esc to exit]"`
- `collision_map_btn.text` changes to `"Collision Map [DIRECT]"` while active

### 2.3 Smart Brush Paint Mode

When "Paint Smart Brush (auto-detect)" is active:

- The collision overlay (`show_collision`) is forced on
- A **circular brush cursor** is drawn centered on the mouse position, showing the affected tile range
- Brush radius is displayed as tile count (default: 2 tiles from center)
- **Mouse wheel** adjusts brush radius (min 1, max 5 tiles)
- **Left-click or drag** applies the auto-detected per-pixel mask to every tile within the brush radius:
  - For each tile under the brush, load the tile's PNG artwork
  - Run `auto_detect_mask_from_image()` on that tile's artwork
  - Write the result into that cell's `solid_mask`
- Tiles that already have the correct mask are skipped (no redundant writes)
- **Escape** or re-clicking the "Collision Map" button exits paint mode
- `info_label` shows: `"Collision Paint [Smart]: paint auto-detects masks [Scroll: resize brush, Esc to exit]"`
- `collision_map_btn.text` changes to `"Collision Map [SMART]"` while active

### 2.4 Brush Cursor Rendering (Smart Mode)

The smart brush cursor visualizes the area of effect:

```
         . . . . . . .
         . . X X X . .
         . X X X X X .
         . X X + X X .     + = mouse center
         . X X X X X .
         . . X X X . .
         . . . . . . .
```

- **Outer ring:** dashed circle at brush radius, color = yellow at 0.5 alpha
- **Inner tiles:** each tile cell within the brush is tinted with a subtle blue overlay (0.15 alpha) to show affected area
- As the mouse moves, the brush area updates in real-time
- On click/drag, tiles within the brush flash green briefly (0.3s) to confirm the mask was applied

## 3. Algorithms

### 3.1 Auto-Detect Mask (per-tile image)

The mask is read straight from the alpha channel -- the same datum the renderer draws -- not from luminance. A tile pixel is solid iff its alpha is not `0x00`. The helper returns one solid bit per tile pixel.

```
auto_detect_mask_from_image(img: Image) -> PackedByteArray:
    # One solid bit per tile pixel (row-major), set iff alpha != 0x00
    mask = PackedByteArray(); mask.resize((w * h + 7) / 8)
    for row in [0, h):
        for col in [0, w):
            if img.get_pixel(col, row).a > 0.0:      # any non-zero alpha is solid
                mask[(row * w + col) / 8] |= 1 << ((row * w + col) % 8)
    return mask
```

The import path uses the same rule: `tools/import-tiles` already reads every tile to RGBA and writes the per-pixel mask into the tile data, so the editor and both steppers read one datum and neither decodes a PNG at runtime.

**Legacy 4-bit mask:** the earlier helper returned a 4-bit quadrant mask (`sub_tile_mask`, bit 0 = TL, 1 = TR, 2 = BL, 3 = BR), matching `terrain.rs`. That field stays in the schema for [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution), but the paint tooling no longer writes it: 4 bits cannot express a 32-row slope edge.

### 3.2 Bulk Update Algorithm

```
bulk_update_collision_masks(scope: "all" | "selected"):
    if scope == "selected":
        keys = [selected_terrain_key]
    else:
        keys = distinct terrain keys from _tiles (current screen)
              + all screens in _store.cache

    cells_updated = 0
    types_updated = 0
    for terrain_key in keys:
        img = load_tile_image(terrain_key)
        if img is null: skip
        new_mask = auto_detect_mask_from_image(img)
        old_mask = terrain_type_def["solid_mask"]
        if new_mask == old_mask: skip  # no change

        # 1. Update terrain type definition
        terrain_type_def["solid_mask"] = new_mask

        # 2. Update every cell on every screen using this terrain
        for cell_key in all cells:
            if _tiles[cell_key] == terrain_key:
                _tile_data[cell_key]["solid_mask"] = new_mask
                cells_updated += 1

        # 3. Update cached screen data (other screens in _store)
        for pos_key in _store.cache:
            for t in _store.cache[pos_key]["tiles"]:
                if t["terrain"] == terrain_key:
                    t["solid_mask"] = new_mask

        # 4. Update tile set groupings
        for tile_set in _tile_set_groupings:
            for entry in tile_set.tiles:
                if entry["terrain_key"] == terrain_key:
                    entry["solid_mask"] = new_mask

        types_updated += 1
        log("[collision-map] %s: %d -> %d solid pixels" % [terrain_key, solid_pixels(old_mask), solid_pixels(new_mask)])

    tile_grid.show_collision = true
    tile_grid.queue_redraw()
    info_label.text = "Collision masks updated: %d types, %d cells" % [types_updated, cells_updated]
```

### 3.3 Direct Pixel Paint (per-cell)

```
collision_paint_direct(pos: Vector2):
    tile = pixel_to_tile(pos)                         # grid cell
    local_x = pos.x - tile.x * tile_size              # tile pixel column
    local_y = pos.y - tile.y * tile_size              # tile pixel row
    mask = _tile_data[key]["solid_mask"]
    mask.toggle(local_x, local_y)                     # flip this pixel's solidity
    _tile_data[key]["solid_mask"] = mask
    _mark_dirty()
    queue_redraw()
```

### 3.4 Smart Brush Paint (per-brush-stroke)

```
collision_paint_smart(pos: Vector2, radius: int):
    center_tile = pixel_to_tile(pos)
    painted = 0
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            # Circular check: skip tiles outside the brush radius
            if dx*dx + dy*dy > radius*radius:
                continue
            tx = center_tile.x + dx
            ty = center_tile.y + dy
            if tx < 0 or tx >= grid_w or ty < 0 or ty >= grid_h:
                continue
            key = _key(tx, ty)
            terrain_key = _tiles.get(key, "")
            if terrain_key.is_empty():
                continue
            # Load the tile artwork
            img = get_tile_image(terrain_key)
            if img is null:
                continue
            # Auto-detect mask from the artwork
            new_mask = auto_detect_mask_from_image(img)
            # Skip if mask is already correct (no redundant writes)
            td = _tile_data.get(key, {})
            if td.get("solid_mask") == new_mask:
                continue
            td["solid_mask"] = new_mask
            _tile_data[key] = td
            painted += 1
    _mark_dirty()
    queue_redraw()
    return painted
```

### 3.5 Smart Brush Radius Control

```
_on_smart_brush_scroll(event: InputEventMouseButton):
    if event.button_index == MOUSE_BUTTON_WHEEL_UP:
        _smart_brush_radius = mini(_smart_brush_radius + 1, 5)
    elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
        _smart_brush_radius = maxi(_smart_brush_radius - 1, 1)
    queue_redraw()
```

## 4. State Model

### 4.1 map_editor.gd

| Variable | Type | Purpose |
|---|---|---|
| `_collision_paint_mode` | `String` | `""` (off), `"direct"`, or `"smart"` |
| `_smart_brush_radius` | `int` | Current brush radius in tiles (default 2, range 1-5) |

### 4.2 tile_grid_display.gd

| Variable | Type | Purpose |
|---|---|---|
| `collision_paint_mode` | `String` | Mirror of map_editor's mode (`""`, `"direct"`, `"smart"`) |
| `smart_brush_radius` | `int` | Mirror of map_editor's brush radius for cursor rendering |

## 5. Files Changed

| File | Nature of change |
|---|---|
| `editor/scripts/map_editor.gd` | New state variables (`_collision_paint_mode`, `_smart_brush_radius`), `@onready var collision_map_btn`, popup handler (`_on_collision_map_pressed`), action dispatcher (`_on_collision_map_action`), mode toggle (`_toggle_collision_paint_mode`), bulk update (`_bulk_update_collision_masks`), smart brush handler (`_smart_brush_scroll`), extracted helper (`auto_detect_mask_from_image`), escape key handler |
| `editor/scripts/tile_grid_display.gd` | New state variables (`collision_paint_mode`, `smart_brush_radius`), direct paint input handling, smart brush input handling (click + drag + scroll), hovered-pixel highlight (direct), circular brush cursor drawing (smart), tile tint overlay (smart) |
| `editor/scenes/map_editor.tscn` | New `CollisionMapBtn` node in TopBar (after `CollisionBtn`) |

## 6. Data Flow

```
User clicks [Collision Map] button
  |
  +-- PopupMenu appears
       |
       +-- "Update All Tiles in World" (id 0)
       |     |
       |     +-- For each distinct terrain key across all screens:
       |     |     Load PNG -> auto_detect_mask_from_image()
       |     |     Update terrain_types solid_mask
       |     |     Update all _tile_data entries -> redraw overlay
       |     |
       |     +-- info_label: "N types, M cells updated"
       |
       +-- "Update Selected Terrain" (id 1)
       |     |
       |     +-- Same as above but scoped to selected terrain key
       |
       +-- "Paint Direct (pixel toggle)" (id 3)
       |     |
       |     +-- Enter direct mode:
       |     |     overlay on, click toggles pixels
       |     |
       |     +-- Escape / re-click: exit paint mode
       |
       +-- "Paint Smart Brush (auto-detect)" (id 4)
             |
             +-- Enter smart mode:
             |     overlay on, circular brush cursor
             |     scroll wheel adjusts radius
             |     click/drag auto-detects masks for tiles in brush area
             |
             +-- Escape / re-click: exit paint mode
```

## 7. Scope of Screen Iteration

The bulk update iterates screens from two sources:

1. **`_tiles` dictionary** -- the current screen's tile placements (keyed by `"x,y"`)
2. **`_store.cache` dictionary** -- all cached screen data (keyed by `"sx,sy"` screen coordinates)

This ensures every cell in the world package is updated, not just the currently visible screen.

## 8. Interaction with Existing Collision Overlay

The existing `CollisionBtn` (CheckButton) toggles `show_collision` for view-only overlay. The new Collision Map paint modes force `show_collision = true` while active. When paint mode exits, the overlay state reverts to whatever the `CollisionBtn` was set to.

## 9. Testing

| Test | Steps | Expected |
|---|---|---|
| Bulk update (all) | Load world -> Collision Map -> Update All | Overlay changes for tiles whose masks differ; info_label shows counts |
| Bulk update (selected) | Select terrain in palette -> Collision Map -> Update Selected | Only that terrain's cells update |
| Direct: paint toggle | Enter direct mode -> click a pixel | That pixel flips color in the overlay (green <-> red) |
| Direct: paint drag | Enter direct mode -> drag across cells | Multiple cells update as mouse moves |
| Smart: single click | Enter smart mode -> click a tile | Auto-detected mask applied to tiles within brush radius |
| Smart: drag paint | Enter smart mode -> drag across area | Masks updated for all tiles brush passes over |
| Smart: brush resize | Enter smart mode -> scroll wheel up/down | Brush cursor grows/shrinks; radius clamped [1, 5] |
| Smart: skip unchanged | Smart paint same area twice | Second pass: no changes (skip-if-correct optimization) |
| Exit paint mode | Press Escape or re-click button | Paint mode exits, button text reverts, info_label clears |
| No-op update | Update All when all masks already correct | info_label shows "0 types, 0 cells updated" |
| Save/load round-trip | Update masks -> Save -> Reload world | Masks persist correctly in world.zip |
| Regression: prune | Run Prune Duplicates after mask update | Prune still works; merged tiles keep updated masks |
| Regression: stamp | Stamp an image after mask update | Stamped cells get the per-pixel mask detected from their artwork |
| Regression: CollisionBtn | Toggle existing CollisionBtn while in paint mode | No conflict; overlay stays on until paint mode exits |

## 10. Source-art preprocessing tool (phase I and phase II)

> Status: implemented and verified on 2026-11-26, published to `trunk` and `master`, and closed
> on 2026-11-27. Tracked by [Issue #178 (grass slope conversion tool)](https://github.com/HidekiAI/sidescroll-towerdefense/issues/178),
> the implementation ticket [#239 (two-phase slope source-art preprocessing)](https://github.com/HidekiAI/sidescroll-towerdefense/issues/239)
> and the code-repo plan `docs/PLAN-2026-11-25-slope-conversion-tool.md`. The design ticket gained
> this two-phase scope and AC8-AC10 on 2026-11-26; section 10.5 records the shipped result.

This section specifies the front half of that pipeline: turning a spritesheet into a cleaned,
tile-sized PNG, a matching collision mask, and a metadata file. @me confirmed on 2026-11-26 that
`editor/assets/samples/tileset_2-2.png`, not `editor/assets/auto_sets/*.png`, is the 30-degree
grass slope source. Its grid is 4 columns by 2 rows: margins (104, 65), cell 126x126,
separation 1, pitch 127. Reuse the import path in `tools/import-tiles` (`derive_solid_mask`,
`flag_unresolved`) instead of writing a second mask classifier.

### 10.1 Phase I - clean, scale, mask, human review

1. Strip non-art content from the source PNG by cropping to the outer rectangle that encloses
   the whole grid; labels, captions and stray marks outside that rectangle are discarded.
2. Measure the outer rectangle from the `.tres` grid geometry: `x=104`, `y=65`,
   `w=4*126+3*1=507`, `h=2*126+1=253`. This is one image holding all eight cells, not eight
   separate crops at this stage.
3. Clear the grid lines. Separation-strip pixels, at `margin + n * pitch + cell_size` for each
   column and row, become air (alpha `0x00`).
4. Split the cleaned rectangle into eight cells at `x = 104 + col * 127`, `y = 65 + row * 127`,
   each 126x126, and resize EACH CELL to the configured tile width and height. Tile size comes
   from `grid.tile_width_in_pixels` and `grid.tile_height_in_pixels` in the config DB. Assemble
   the eight resized cells into a 4-column by 2-row sheet: `4*W x 2*H`, which is 128x64 at
   W=H=32. Resizing the whole 507x253 crop up to the next multiple of 32 gives 512x256; that
   operation is not the contract.
5. Derive each resized cell's collision mask at W x H, not one mask for the whole 4W x 2H sheet.
   Classify air by greyscale or fuzzy guess. Accepted encodings are continuous greyscale
   `0x00..0xFF`, or tri-state `0x00` air / `0x80` water / `0xFF` solid. Where the art cannot
   resolve a tile, flag it for hand editing and do not invent a value.
6. Save the cleaned PNG with dimensions divisible by the tile size. A human opens it, repairs
   what the guess missed, and signs off before phase II runs.

Decode the PNG file itself, not Godot's imported texture. In GDScript that means
`Image.new().load(path)`; in the Rust-owned `tools/import-tiles` subcommands the file decode is
`image::open(path)`. `(load(path) as CompressedTexture2D).get_image()` keeps RGB under
transparent pixels and shifted a detected edge by six rows on the shipped slope art (shared
lesson `01M85D7FS36ZSVZB20AMH53PCX`). Alpha stays the collision channel described in section 1,
so it cannot double as fog or shadow.

### 10.2 Phase II - metadata for Rust

After human sign-off, emit a JSONC sidecar describing each tile: local grid position, pixel
dimensions, source row and column, and the mask encoding used. Rust reads the cleaned PNG plus
that sidecar as its input (ART -> tool-cleaned data + metadata -> Rust input). The sidecar is authored
data, not a runtime cache. Do not generate it from an unreviewed PNG.

### 10.3 Guards and tests (write RED before implementation)

| Guard | What it pins |
|---|---|
| Crop bounds | Result is the measured outer rectangle `(104,65,507,253)`, not one cell |
| Grid-line alpha | Every separation-strip pixel is `0x00` after cleaning |
| Cell slice and resize | Eight cells are cut at pitch 127 and each resized to configured W x H; the sheet is `4*W x 2*H` |
| Mask shape | Each resized cell has its own W x H mask; there is no single 4W x 2H sheet mask |
| Ambiguity flag | Unresolvable tile is flagged, with no guessed alpha value |
| JSONC round-trip | Sidecar preserves positions and dimensions when Rust reads it |
| Sign-off gate | Sidecar is not written before human sign-off |
| Determinism | Same source and config produce byte-identical output twice |

Mutation-check each guard: move the crop origin, leave one grid pixel opaque, slice with cell
width instead of pitch, shift the resize by one pixel, drop a mask row, force an ambiguous tile
to solid, write metadata before sign-off, drop a metadata field, and make output depend on wall
clock time or unordered-map iteration. Each mutation must turn its named test red.

### 10.4 Scope

In scope: cleanup, crop, rescale, air classification, human review, metadata emission. Out of
scope: art seams, including the 96-pixel right-edge cliff, physics, collision bounds, graduated
fall damage, Marching Squares, RDP contour simplification, and any change to the running
simulator's steppers.

### 10.5 Implementation record (2026-11-26)

The tool ships in `tools/import-tiles` (`preprocess` then `convert-slope`) and
`editor/scripts/slope_conversion_tool.gd`. The destination is the committed
`editor/default_package/`, with the sixteen `slope_grass_30deg_4x2_*_32x32.png` tiles in
`editor/assets/tiles/` and both regenerated `.tres` groupings in `editor/assets/tilesets/`.
The catalog grew from 14 to 30 entries: sixteen generated keys named
`slope_grass_30deg_4x2_r{index}` and `slope_grass_30deg_4x2_l{index}`, where
`index = local_y * 4 + local_x`. Mask bytes stay 128 bytes at 32 px, using `0x00` air,
`0x80` water and `0xFF` solid; a cell the classifier cannot resolve carries an empty
`solid_mask` and is flagged rather than guessed.

The runtime oracle for the drawn edge is PNG alpha from `Image.new().load(path)`, not a
greyscale threshold; greyscale-versus-mask is pinned separately by a Rust two-grey fixture.
The headless walker guard checks contact per column within 1 px **where a drawn edge exists**.
Authored slope tiles legitimately contain all-air columns (for example the trailing columns of
the right cells and the leading columns of the mirrored left cells): a walker cannot stand on
those columns, so the guard requires them to stay collision-free instead of demanding a surface.
`NO_SOLID_ROW = -1` is the sentinel returned by `_topmost_solid_row_in_column`; the returning
function declares it and every caller compares against it before using the value as a row index.
The key checker returns a boolean verdict so the suite can count passing keys without reading
its own failure counter.

One converter defect was found and fixed in this pass: `remove_floating_specks` previously
seeded its flood fill from `height_px - 1`, so an air-coloured bottom row erased the whole ground
mass. It now seeds from the lowest row containing any solid pixel; an all-air raster stays air.
The RED guard `air_coloured_bottom_row_does_not_erase_the_ground_mass` went green after the fix
and went red again when the old seeding was restored.

The whole-file illegibility audit of `tools/import-tiles/src/main.rs` is recorded in the code
repo at `docs/AUDIT-2026-11-26-import-tiles-main-rs.md`. Its findings were applied in one pass:
intent comments on each flow-chart node, short identifiers renamed from `e` to `error` and from
`a, b` to `left, right`, magic numbers named, `if`/`else` bindings converted to `match`, and
oversized emitters split into named helpers. @me chose a direct fix for this pass rather than an
assisted `TODO(human)` scaffold.

Verification on Godot 4.7.2 and stable Rust: `cargo check -p import-tiles --tests` exit 0,
`cargo test -p import-tiles` 18 passed / 0 failed, and the five slope E2E suites
(`test_slope_conversion`, `test_both_slope_sets_appear_in_palette`,
`test_fresh_profile_loads_default_terrain`, `test_second_full_conversion_run_is_byte_identical`,
`test_walker_contact_tracks_drawn_edge`) all exit 0. The committed artifacts match the throwaway
publisher output byte-for-byte; the 14 framework catalog entries are unchanged under sorted
JSON comparison. A mutation that sets a collision bit on an all-air column turns the new
assertion red, and restoring the publisher output turns it green again.
