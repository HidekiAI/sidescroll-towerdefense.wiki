# TDD: Collision Map Tooling

> Status: Planned
> Ref: [Issue #63](https://github.com/HidekiAI/sidescroll-towerdefense/issues/63)

## 1. Purpose

The `world.zip` ships tiles whose `sub_tile_mask` values may predate updated auto-detect logic or art revisions. This TDD specifies editor tooling for:

1. **Bulk re-detection** -- recompute collision masks for all (or a subset of) terrain keys from their PNG artwork
2. **Direct paint** -- interactively toggle individual quadrants of a cell's collision mask on the map grid
3. **Smart brush paint** -- paint with a resizable brush that auto-detects the collision mask for each tile the brush passes over

All operations are surfaced through a single **"Collision Map"** dropdown button in the Map Editor TopBar.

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
| 3 | Paint Direct (quadrant toggle) | Enter direct quadrant toggle paint mode |
| 4 | Paint Smart Brush (auto-detect) | Enter smart brush paint mode with auto-detection |

- **TopBar layout after change:**

```
[Screen] [Spin] [Paint] [Erase] [Collision] [Collision Map]
```

### 2.2 Direct Paint Mode

When "Paint Direct (quadrant toggle)" is active:

- The collision overlay (`show_collision`) is forced on
- A **yellow crosshair** is drawn on the hovered tile, dividing it into 4 quadrants
- The quadrant under the cursor is highlighted with a brighter overlay
- **Left-click** on a quadrant toggles that bit in the cell's `sub_tile_mask`
- **Left-drag** toggles quadrants as the mouse moves across cells
- **Escape** or re-clicking the "Collision Map" button exits paint mode
- `info_label` shows: `"Collision Paint [Direct]: click to toggle quadrants [Esc to exit]"`
- `collision_map_btn.text` changes to `"Collision Map [DIRECT]"` while active

### 2.3 Smart Brush Paint Mode

When "Paint Smart Brush (auto-detect)" is active:

- The collision overlay (`show_collision`) is forced on
- A **circular brush cursor** is drawn centered on the mouse position, showing the affected tile range
- Brush radius is displayed as tile count (default: 2 tiles from center)
- **Mouse wheel** adjusts brush radius (min 1, max 5 tiles)
- **Left-click or drag** applies the auto-detected collision mask to every tile within the brush radius:
  - For each tile under the brush, load the tile's PNG artwork
  - Run `auto_detect_mask_from_image()` on that tile's artwork
  - Write the result into that cell's `_tile_data["sub_tile_mask"]`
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

Extracted from `terrain_editor.gd:_on_auto_detect_mask()` (lines 355-398) into a shared helper function `auto_detect_mask_from_image()` on `map_editor.gd`.

```
auto_detect_mask_from_image(img: Image) -> int:
    mask = 0
    quadrants = [
        {index: 0, x0: 0,    y0: 0,    x1: w/2, y1: h/2},  # TL
        {index: 1, x0: w/2,  y0: 0,    x1: w,   y1: h/2},  # TR
        {index: 2, x0: 0,    y0: h/2,  x1: w/2, y1: h},    # BL
        {index: 3, x0: w/2,  y0: h/2,  x1: w,   y1: h},    # BR
    ]
    for q in quadrants:
        total = 0; count = 0
        for y in [q.y0, q.y1):
            for x in [q.x0, q.x1):
                lum = 0.299*R + 0.587*G + 0.114*B
                total += lum; count += 1
        mean_lum = total / count
        if mean_lum > 0.5:              # solid threshold
            mask |= 1 << q.index
    return mask
```

**Bit layout** (matches `terrain.rs`):

| Bit | Quadrant | Position |
|---|---|---|
| 0 | TL | top-left 16x16 |
| 1 | TR | top-right 16x16 |
| 2 | BL | bottom-left 16x16 |
| 3 | BR | bottom-right 16x16 |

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
        old_mask = terrain_type_def["sub_tile_mask"]
        if new_mask == old_mask: skip  # no change

        # 1. Update terrain type definition
        terrain_type_def["sub_tile_mask"] = new_mask

        # 2. Update every cell on every screen using this terrain
        for cell_key in all cells:
            if _tiles[cell_key] == terrain_key:
                _tile_data[cell_key]["sub_tile_mask"] = new_mask
                cells_updated += 1

        # 3. Update cached screen data (other screens in _store)
        for pos_key in _store.cache:
            for t in _store.cache[pos_key]["tiles"]:
                if t["terrain"] == terrain_key:
                    t["sub_tile_mask"] = new_mask

        # 4. Update tile set groupings
        for tile_set in _tile_set_groupings:
            for entry in tile_set.tiles:
                if entry["terrain_key"] == terrain_key:
                    entry["sub_tile_mask"] = new_mask

        types_updated += 1
        log("[collision-map] %s: 0x%X -> 0x%X" % [terrain_key, old_mask, new_mask])

    tile_grid.show_collision = true
    tile_grid.queue_redraw()
    info_label.text = "Collision masks updated: %d types, %d cells" % [types_updated, cells_updated]
```

### 3.3 Direct Quadrant Paint (per-cell)

```
collision_paint_direct(pos: Vector2):
    tile = pixel_to_tile(pos)                         # grid cell
    local_x = pos.x - tile.x * tile_size
    local_y = pos.y - tile.y * tile_size
    qx = 0 if local_x < tile_size / 2.0 else 1       # quadrant column
    qy = 0 if local_y < tile_size / 2.0 else 1       # quadrant row
    bit_index = qy * 2 + qx
    mask = _tile_data[key]["sub_tile_mask"]
    mask ^= (1 << bit_index)                          # toggle
    _tile_data[key]["sub_tile_mask"] = mask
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
            if int(td.get("sub_tile_mask", -1)) == new_mask:
                continue
            td["sub_tile_mask"] = new_mask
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
| `editor/scripts/tile_grid_display.gd` | New state variables (`collision_paint_mode`, `smart_brush_radius`), direct paint input handling, smart brush input handling (click + drag + scroll), crosshair cursor drawing (direct), circular brush cursor drawing (smart), tile tint overlay (smart) |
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
       |     |     Update terrain_types sub_tile_mask
       |     |     Update all _tile_data entries -> redraw overlay
       |     |
       |     +-- info_label: "N types, M cells updated"
       |
       +-- "Update Selected Terrain" (id 1)
       |     |
       |     +-- Same as above but scoped to selected terrain key
       |
       +-- "Paint Direct (quadrant toggle)" (id 3)
       |     |
       |     +-- Enter direct mode:
       |     |     overlay on, crosshair on, click toggles quadrant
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
| Direct: paint toggle | Enter direct mode -> click a quadrant | That quadrant flips color in the overlay (green <-> red) |
| Direct: paint drag | Enter direct mode -> drag across cells | Multiple cells update as mouse moves |
| Smart: single click | Enter smart mode -> click a tile | Auto-detected mask applied to tiles within brush radius |
| Smart: drag paint | Enter smart mode -> drag across area | Masks updated for all tiles brush passes over |
| Smart: brush resize | Enter smart mode -> scroll wheel up/down | Brush cursor grows/shrinks; radius clamped [1, 5] |
| Smart: skip unchanged | Smart paint same area twice | Second pass: no changes (skip-if-correct optimization) |
| Exit paint mode | Press Escape or re-click button | Paint mode exits, button text reverts, info_label clears |
| No-op update | Update All when all masks already correct | info_label shows "0 types, 0 cells updated" |
| Save/load round-trip | Update masks -> Save -> Reload world | Masks persist correctly in world.zip |
| Regression: prune | Run Prune Duplicates after mask update | Prune still works; merged tiles keep updated masks |
| Regression: stamp | Stamp an image after mask update | Stamped cells get sub_tile_mask = 15 (default) |
| Regression: CollisionBtn | Toggle existing CollisionBtn while in paint mode | No conflict; overlay stays on until paint mode exits |
