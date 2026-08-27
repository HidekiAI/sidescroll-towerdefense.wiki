# TDD: Terrain Paint Palette

> Tracker: [#66 — feat(editor): terrain paint palette](https://github.com/HidekiAI/sidescroll-towerdefense/issues/66)
> Status: **in progress**
> Depends on: [#65 — terrain type hierarchy](https://github.com/HidekiAI/sidescroll-towerdefense/issues/65) (optional, can work with flat types)

## Overview

Extend the collision paint tool to also let you pick terrain type when painting.
Currently the tool only toggles solid/air (sub_tile_mask). This adds a palette so
you can paint lava, ice, mud, grass, etc. directly on the map grid.

---

## Problem

- Collision paint tool only toggles sub_tile_mask (solid/air per quadrant)
- Setting terrain type (lava, ice, mud) requires switching to a different tool
- No way to paint both collision AND terrain type in one pass

## Solution

Add a terrain type picker to the collision paint UI. When painting:
1. Select a terrain type from the palette
2. Click/drag on the map grid
3. Both sub_tile_mask AND terrain_type are set on the tile

---

## UI Design

### Palette Location

The palette appears as a horizontal toolbar below the TopBar when collision paint
mode is active (Direct or Smart Brush). It replaces the info_label temporarily.

```
┌─────────────────────────────────────────────────────────┐
│ [Screen] [Spin] [Paint] [Erase] [Collision] [Coll.Map] │  ← TopBar
├─────────────────────────────────────────────────────────┤
│ [air] [grass] [dirt] [stone] [wall] [water] [lava]     │  ← Palette
│  ●      ○      ○     ○      ○      ○      ○            │  ● = selected
├─────────────────────────────────────────────────────────┤
│  Terrain: lava | Collision Paint [Direct]: click to     │  ← Info
│  toggle quadrants [Esc to exit]                         │
└─────────────────────────────────────────────────────────┘
```

### Palette Entries

Each entry is a `Button` with:
- Color swatch (from `terrain_type.color_hex`)
- Key name (e.g. "lava", "ice")
- Highlight border when selected (yellow)

Palette is populated from `terrain_types.json` (same data as terrain editor).

### Palette Behavior

- **Click** to select a terrain type → becomes the active paint type
- **Default selection**: `grass` (most common solid)
- **Selection persists** across paint sessions (until editor restart)
- **Palette hides** when exiting collision paint mode

---

## Paint Behavior

### Direct Paint Mode

When a quadrant is toggled via left-click:
1. Toggle the sub_tile_mask bit (existing behavior)
2. Set `_tile_data[key]["terrain_type"]` to the selected terrain type
3. If toggling to air (mask becomes 0), set terrain_type to "air"

### Smart Brush Mode

When the brush applies auto-detect:
1. Auto-detect sub_tile_mask from tile artwork (existing behavior)
2. Set `_tile_data[key]["terrain_type"]` to the selected terrain type
3. **Do NOT auto-detect terrain type from image** — user selects explicitly

### Erase Mode

When erasing a tile (clearing to air):
1. Set sub_tile_mask to 0
2. Set terrain_type to "air"

---

## Data Model

### Tile Data Fields

```gdscript
var td: Dictionary = {
    "terrain_key": "lava",      # terrain type key
    "sub_tile_mask": 15,         # 4-bit collision mask
    "elevation_tiles": 0,
    "z_depth": 0,
    # ... other fields
}
```

### State Variables (tile_grid_display.gd)

```gdscript
var collision_paint_mode: String = ""  # "" | "direct" | "smart"
var selected_terrain_type: String = "grass"  # default paint type
var terrain_types: Array[Dictionary] = []  # available types from map_editor
```

---

## API Changes

### map_editor.gd

New method to expose terrain types:
```gdscript
func get_terrain_types_for_paint() -> Array[Dictionary]:
    return _terrain_types
```

### tile_grid_display.gd

New methods:
```gdscript
func set_terrain_types(types: Array[Dictionary]) -> void:
    terrain_types = types

func get_selected_terrain_type() -> String:
    return selected_terrain_type

func set_selected_terrain_type(key: String) -> void:
    selected_terrain_type = key
```

### main.gd

Wire terrain types to paint tool on tab switch:
```gdscript
if tab == 2:  # Map tab
    map_editor.set_terrain_types(...)
    # NEW: also wire to tile_grid_display
    if map_editor._grid_display:
        map_editor._grid_display.set_terrain_types(
            terrain_editor.get_terrain_types()
        )
```

---

## Rendering

### Palette Rendering (tile_grid_display.gd)

The palette is drawn in `_draw()` when collision paint mode is active:

```gdscript
func _draw_palette() -> void:
    var x_offset := 10.0
    var y_offset := 50.0  # below TopBar
    for t in terrain_types:
        var key: String = t.get("key", "")
        var color_hex: String = t.get("color_hex", "#888888")
        var color := Color.html(color_hex)
        var is_selected := key == selected_terrain_type

        # Draw swatch
        var rect := Rect2(x_offset, y_offset, 24, 24)
        draw_rect(rect, color, true)
        if is_selected:
            draw_rect(rect, Color.YELLOW, false, 2)

        # Draw label (approximate with rect + text)
        x_offset += 30.0
```

### Info Label Update

When terrain type changes, update info_label:
```gdscript
info_label.text = "Terrain: %s | Collision Paint [%s]: ..." % [
    selected_terrain_type,
    collision_paint_mode.to_upper()
]
```

---

## Implementation Steps

| Step | What | Files |
|------|------|-------|
| 1 | Add `terrain_types` state + setters to `tile_grid_display.gd` | tile_grid_display.gd |
| 2 | Add palette rendering in `_draw()` | tile_grid_display.gd |
| 3 | Add palette click handling in `_gui_input()` | tile_grid_display.gd |
| 4 | Modify `_apply_direct_paint()` to also set terrain_type | tile_grid_display.gd |
| 5 | Modify `_apply_smart_brush()` to also set terrain_type | tile_grid_display.gd |
| 6 | Add `get_terrain_types_for_paint()` to `map_editor.gd` | map_editor.gd |
| 7 | Wire terrain types in `main.gd` on tab switch | main.gd |
| 8 | Update info_label to show selected terrain type | tile_grid_display.gd |

---

## Testing

1. Open editor → Map Editor tab → click Collision Map → Paint Direct
2. Palette appears with all terrain types
3. Click "lava" → info_label shows "Terrain: lava"
4. Click on a tile → tile gets lava terrain type + solid collision
5. Click "air" → click on tile → tile becomes air (mask=0)
6. Smart Brush: select "ice" → paint → tiles get ice type + auto-detected mask
7. Erase mode: clears to air regardless of selected type
