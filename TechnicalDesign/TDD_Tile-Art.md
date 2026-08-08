# TDD: Tile Art Pipeline

## Pixel Art Workflow

### Storage Format

Tile and entity pixel art is stored as **PNG files** on disk — not in JSON, not in SQLite blobs.

```
assets/
  tiles/{key}_{W}x{H}.png       # e.g. ground_grass_32x32.png
  entities/{key}_{W}x{H}.png    # e.g. tower_ballista_32x32.png
```

### PNG Resolution

Default tile size: **32×32 px** (changed from 64×64 — see below).

- PNG resolution matches the config tile size (`grid.tile_width_in_pixels` × `grid.tile_height_in_pixels` from GM Config)
- External images are **resampled with nearest-neighbor** on import to preserve pixel-art crispness
- Entity sprites may span multiple tiles (e.g. a boss at 96×96 px)

### Editor Support

The native Godot editor includes:

- **PixelCanvas** — built-in pixel paint/touch-up tool for quick edits
- **3×3 tiled preview** — seam-checking display that tiles the current sprite 3×3 to reveal visible seams

### Hybrid Workflow

PNGs can be created in **external tools** (Aseprite, Photoshop, Godot IDE) and imported via the **"Import PNG"** button. The two-way PNG roundtrip means no lock-in — artists can use any tool they prefer.

```
External tool ──→ Export PNG ──→ SSTD Import PNG ──→ PixelCanvas touch-up ──→ Save PNG
                                                                                   │
                                                                                   ▼
                                                                            Game loads PNG
```

### Tile Size Change (64×64 → 32×32)

| Property | Old | New |
|----------|-----|-----|
| Tile size (px) | 64×64 | 32×32 |
| Grid per screen | 30×16 | 60×33 |
| Total tiles per screen | 480 | 1,980 |
| Pixel art resolution | High-detail, larger files | Lower-detail per tile, more granular grid |

**Rationale for the change:**
- 60×33 grid at 32px fits 1920×1080 (with minimal UI border)
- Smaller tiles enable more detailed level geometry and finer positioning
- 32px is the de-facto standard for pixel-art games (easier asset sharing, more tooling support)
- PixelCanvas at 32px is more responsive for in-editor painting

### Migration

Existing 64×64 assets must be **manually re-drawn** at 32×32 — nearest-neighbor downscaling loses too much detail for pixel art. The tile atlas in `assets/tiles/` has been rebuilt for the new resolution.
