# TDD: Tile Sub-Tile Resolution & Collision Mask Map

> **Status:** Draft — Design Decision Pending
>
> **Context:** During tile pipeline analysis, a 2× pixel ratio was discovered between the logical grid (64×64 px per [GridConfig](TDD_Tiles#grid-dimensions)) and the visual tile art (32×32 px PNGs). This document formalizes that ratio into a sub-tile system, defines a collision mask map for fine-grained obstacle detection, and provides migration guidance for half-width cliffs, narrow ledges, and partial obstacles.

---

## Table of Contents

1. [Discovery: The 64→32 Gap](#1-discovery-the-64-32-gap)
2. [Sub-Tile Grid Design](#2-sub-tile-grid-design)
3. [Collision Mask Map](#3-collision-mask-map)
4. [Integration with Existing Systems](#4-integration-with-existing-systems)
5. [Flip Support for Terrain Tiles](#5-flip-support-for-terrain-tiles)
6. [Monochrome Luminance Bootstrapping](#6-monochrome-luminance-bootstrapping)
7. [Migration Path](#7-migration-path)
8. [Open Questions](#8-open-questions)
9. [Related Pages](#9-related-pages)

---

## 1. Discovery: The 64→32 Gap

### Observed Mismatch

| Layer | Declared Size | Actual Asset Size |
|---|---|---|
| `GridConfig.tile_width_in_pixels` | 64 | — |
| `GridConfig.tile_height_in_pixels` | 64 | — |
| Visual tile PNGs (`editor/assets/tiles/`) | — | 32×32 px |
| `terrain_editor.gd._tile_px` | — | 32 |
| Tileset sub-images (from `mapped-terrain-tiles_32x32_16-sets`) | — | 32×32 per tile |

**The renderer (`tile_grid_display.gd:46-52`) draws 32×32 textures stretched into 64×64 cells.** This is a functional 2× nearest-neighbor upscale — each visual pixel maps to a 2×2 block on screen.

### Opportunity, Not Bug

This 2× ratio means **every logical 64×64 grid cell can naturally hold 2×2 visual sub-tiles of 32×32 each**. The infrastructure for 32px tiles already exists; what's missing is a data model to address them individually within a cell.

```
Logical 64×64 cell:         2×2 sub-tile grid:
┌──────────────────────┐    ┌────────┬────────┐
│                      │    │  TL    │  TR    │
│  32×32 visual tile   │    │ (0,0)  │ (1,0)  │
│  upscaled 2×         │    ├────────┼────────┤
│                      │    │  BL    │  BR    │
│                      │    │ (0,1)  │ (1,1)  │
└──────────────────────┘    └────────┴────────┘
```

---

## 2. Sub-Tile Grid Design

### 2.1 Formal Definition

Every logical tile `(grid_x, grid_y)` at 64×64 px contains a **2×2 sub-tile grid** of 32×32 px cells:

```
sub_tile_cols = 2
sub_tile_rows = 2
sub_tile_width_px  = tile_width_in_pixels  / sub_tile_cols  = 32
sub_tile_height_px = tile_height_in_pixels / sub_tile_rows  = 32
```

**Sub-tile coordinate system:**
- Origin: top-left of the containing logical tile
- `sub_x ∈ {0, 1}`, `sub_y ∈ {0, 1}` — (col, row) within the 2×2 grid
- Named quadrants: **TL** (0,0), **TR** (1,0), **BL** (0,1), **BR** (1,1)

### 2.2 Naming Convention: Quadrant vs Sub-Tile

| Term | Meaning |
|---|---|
| **Sub-tile** | A 32×32 cell within a 64×64 logical tile. Addressed by `(sub_x, sub_y)`. |
| **Quadrant** | Same as sub-tile. Used when referring to a mask bit (TL=bit 0, TR=bit 1, BL=bit 2, BR=bit 3). |
| **Mini-tile** | Deprecated / legacy term. Use **sub-tile** consistently. |

### 2.3 Sub-Tile Addressing

```
world_sub_tile_x = world_tile_x × sub_tile_cols + sub_x
world_sub_tile_y = world_tile_y × sub_tile_rows + sub_y
```

Conversion back:
```
world_tile_x = floor(world_sub_tile_x / sub_tile_cols)
sub_x        = world_sub_tile_x % sub_tile_cols
```

---

## 3. Collision Mask Map

### 3.1 Concept

A **collision mask map** (CMM) is a per-tile bit field that records which sub-tile quadrants are solid vs empty, at 32×32 resolution. This enables:

- **Half-width cliffs** — ground on TL+BL (left half), air on TR+BR (right half) → a ledge 32px wide within a 64px cell
- **Narrow walkways** — ground on TL+TR (top half), air on BL+BR (bottom half) → a raised platform
- **Diagonal edges** — TL+BR solid, TR+BL air → a rough 45° rock edge
- **Pillars & posts** — only TL solid, everything else air → a narrow column
- **Partial obstacles** — a wall segment that only blocks half a tile

### 3.2 Schema

Add to the `tiles` table in `.screen.sqlite3` templates:

```sql
-- 4-bit sub-tile walkability mask. Bit positions:
--   bit 0 (0x1) = TL (sub_x=0, sub_y=0)
--   bit 1 (0x2) = TR (sub_x=1, sub_y=0)
--   bit 2 (0x4) = BL (sub_x=0, sub_y=1)
--   bit 3 (0x8) = BR (sub_x=1, sub_y=1)
-- Value 0x0 = all air (none walkable)
-- Value 0xF = all solid (all walkable)
-- Default 0xF for ground, 0x0 for air/wall.
sub_tile_mask INTEGER NOT NULL DEFAULT 15,

-- Resolution mode: how the sub-tile mask interacts with physics
-- "full"   = sub_tile_mask determines walkability at sub-tile granularity
-- "legacy" = sub_tile_mask ignored; falls back to terrain_type.is_walkable
sub_tile_mode TEXT NOT NULL DEFAULT 'legacy' CHECK (sub_tile_mode IN ('legacy', 'full')),
```

### 3.3 Bit Layout

```
Bit:      3       2       1       0
      ┌────────┬────────┐
      │  TL    │  TR    │
      │ bit 0  │ bit 1  │
      ├────────┼────────┤
      │  BL    │  BR    │
      │ bit 2  │ bit 3  │
      └────────┴────────┘
```

Mask values for common patterns:

| Pattern | TL | TR | BL | BR | Mask (hex) | Use Case |
|---|---|---|---|---|---|---|
| Full solid | 1 | 1 | 1 | 1 | `0xF` (15) | Normal ground, default |
| Full air | 0 | 0 | 0 | 0 | `0x0` (0) | Open air, wall interior |
| Left cliff | 1 | 0 | 1 | 0 | `0x5` (5) | Ground on left half, drop-off on right |
| Right cliff | 0 | 1 | 0 | 1 | `0xA` (10) | Ground on right half, drop-off on left |
| Top platform | 1 | 1 | 0 | 0 | `0x3` (3) | Narrow walkway at top of cell |
| Bottom ledge | 0 | 0 | 1 | 1 | `0xC` (12) | Floor with open space above |
| TL pillar | 1 | 0 | 0 | 0 | `0x1` (1) | Single 32×32 column |
| BR pillar | 0 | 0 | 0 | 1 | `0x8` (8) | Opposite corner column |
| Diagonal NE | 0 | 1 | 1 | 0 | `0x6` (6) | Rough 45° slope NE-SW |
| Diagonal NW | 1 | 0 | 0 | 1 | `0x9` (9) | Rough 45° slope NW-SE |

### 3.4 Sub-Tile Visual Art Mapping

Each quadrant of the 64×64 cell maps to one of the four 32×32 pixels in the tile artwork:

```
Visual tile PNG (32×32):
┌────┬────┐
│ TL │ TR │  Each pixel in the 32×32 canvas
├────┼────┤  maps to a 2×2 block in the
│ BL │ BR │  64×64 rendered cell.
└────┴────┘

Rendered 64×64 cell:
┌──────┬──────┐
│ 2×2  │ 2×2  │
│ block│ block│  TL pixel → 4 pixels (top-left 2×2)
├──────┼──────┤
│ 2×2  │ 2×2  │
│ block│ block│
└──────┴──────┘
```

When `sub_tile_mode = 'full'`, the renderer can composite up to **4 different 32×32 textures** into a single 64×64 cell, one per sub-tile quadrant. Each quadrant texture is selected by the tile's `terrain_type` or an optional per-quadrant override.

**Per-quadrant terrain override** (extended schema, Phase 2):

```sql
-- Optional: override terrain_type per sub-tile quadrant.
-- NULL = use parent tile's terrain_type for that quadrant.
sub_tile_terrain_tl TEXT REFERENCES terrain_types(key),
sub_tile_terrain_tr TEXT REFERENCES terrain_types(key),
sub_tile_terrain_bl TEXT REFERENCES terrain_types(key),
sub_tile_terrain_br TEXT REFERENCES terrain_types(key),
```

When all four `sub_tile_terrain_*` are NULL, the entire cell renders as a single 32×32 texture upscaled 2× (current behavior). When any override is set, the corresponding quadrant renders its own 32×32 texture at native resolution within the quadrant — producing a true composite cell.

### 3.5 Physics Resolution with Sub-Tile Mask

When `sub_tile_mode = 'full'`, the entity physics system samples walkability at sub-tile resolution:

```
func is_walkable(world_pixel_x: float, world_pixel_y: float) -> bool:
    var tile_x: int = floor(world_pixel_x / tile_width_in_pixels)
    var tile_y: int = floor(world_pixel_y / tile_height_in_pixels)

    if not terrain_type_at(tile_x, tile_y).is_walkable:
        return false

    if sub_tile_mode_at(tile_x, tile_y) == 'legacy':
        return true  // terrain_type already declared walkable

    // Sub-tile resolution check
    var sub_x: int = int(floor(world_pixel_x / sub_tile_width_px)) % sub_tile_cols
    var sub_y: int = int(floor(world_pixel_y / sub_tile_height_px)) % sub_tile_rows
    var bit_index: int = sub_y * sub_tile_cols + sub_x
    return (sub_tile_mask_at(tile_x, tile_y) >> bit_index) & 1 == 1
```

This means:
- **Entity foot position** is checked against the sub-tile mask every physics tick
- A 64×64 entity on a left-cliff tile (`mask=0x5`) would stand on the left 32px but fall through the right 32px
- A 32×32 entity (half-width, half-height) can stand on any single solid sub-tile

**Entity footprint resolution** extends the AABB collision:

```
func occupied_sub_tiles(entity_aabb: Rect2) -> Vec<(int, int, int, int)>:
    // Returns list of (tile_x, tile_y, sub_x, sub_y) tuples
    // that the entity's AABB overlaps at sub-tile resolution
```

### 3.6 Entity Size Classes Relative to Sub-Tile Grid

| Entity Size | Physical Dimensions | CMM Requirement |
|---|---|---|
| **Full tile** | 64×64 px (1×1 tile) | All 4 sub-tiles underfoot must be solid to stand |
| **Half-width** | 32×64 px (0.5×1 tile) | Only left or right column (2 sub-tiles) need to be solid |
| **Half-height** | 64×32 px (1×0.5 tile) | Only top or bottom row (2 sub-tiles) need to be solid |
| **Quarter** | 32×32 px (0.5×0.5 tile) | Only 1 sub-tile needs to be solid (e.g., a small familiar/critter) |

This naturally enables:
- Small enemies walking along narrow ledges that full-size entities cannot traverse
- Half-width barriers (railings, low walls) that block full-size but not quarter-size entities
- Elevation transitions at sub-tile granularity without breaking the 64px logical grid

### 3.7 Editor Visualization

The tile editor must visualize the sub-tile mask:

```
Editor display of a left-cliff tile (mask=0x5):

┌──────────┬──────────┐
│          │          │
│  GROUND  │   AIR    │  ← TL solid (green overlay)
│  (solid) │ (empty)  │    TR empty (red overlay)
│          │          │
├──────────┼──────────┤
│          │          │
│  GROUND  │   AIR    │  ← BL solid, BR empty
│  (solid) │ (empty)  │
│          │          │
└──────────┴──────────┘
```

Controls:
- Click a quadrant to toggle it between solid (1) and empty (0)
- Color overlay: green tint for solid, red tint for empty
- Terrain type override per quadrant via dropdown (Phase 2)
- "Auto-detect from luminance" button (see [§6](#6-monochrome-luminance-bootstrapping))

---

## 4. Integration with Existing Systems

### 4.1 Terrain Resolution Order

The [existing resolution order](TDD_Tiles#resolution-order) gains a new step:

```
0. Sub-tile mask              — sub_tile_mask overrides base walkability at sub-tile granularity
1. Base terrain properties    — terrain_type, elevation, is_walkable, is_buildable, surface, hazard
2. Zone modifiers             — no_build overrides buildable, safe_zone overrides hazard
3. Tile-affecting entities    — bridge overrides walkable, spikes adds hazard, conveyor sets speed
4. Runtime entity occupiers   — tower blocks buildable, transport blocks pathing
```

Step 0 is a **pre-filter** applied before step 1: if `sub_tile_mode = 'full'`, the entity's foot sub-tile position determines whether the cell is even eligible for consideration. A `bridge` entity (step 3) can still override walkability for the entire cell — the sub-tile mask filters at sub-tile resolution, and step 3 operates at cell resolution.

### 4.2 Impact on Spatial Queries

[Existing tile RPCs](TDD_Tiles#spatial-queries-tile-rpcs) gain sub-tile variants:

| RPC | Input | Output |
|---|---|---|
| `GetSubTileAtWorldPos` | `(world_pixel_x, world_pixel_y)` | `(world_tile_x, world_tile_y, sub_x, sub_y, is_solid)` |
| `GetSubTileMask` | `(world_tile_x, world_tile_y)` | `sub_tile_mask` (4-bit integer) |
| `CheckSubTileClearance` | `(world_pixel_x, world_pixel_y, width_px, height_px)` | Whether the rect overlaps only solid sub-tiles |

### 4.3 Slope Compatibility

Sub-tile mask and slopes are **orthogonal**:
- Slopes (`elevation_tiles`) define vertical offset between adjacent cells
- Sub-tile mask defines horizontal walkability within a cell
- A slope tile with a left-cliff mask (`0x5`) has ground only on the left half at a given elevation — creating a stepped cliff face
- The 30° slope standard still applies for elevation transitions between cells; the sub-tile mask adds intra-cell resolution without changing slope physics

### 4.4 Flip Integration

Entity `flip_y` (ceiling-mount) and the new `flip_x` apply to sub-tile masks as follows:

```
// Apply flip_x to a sub-tile mask (swap TL↔TR, BL↔BR)
fn flip_x_mask(mask: u8) -> u8 {
    let tl = (mask >> 0) & 1;
    let tr = (mask >> 1) & 1;
    let bl = (mask >> 2) & 1;
    let br = (mask >> 3) & 1;
    (tr << 0) | (tl << 1) | (br << 2) | (bl << 3)
}

// Apply flip_y to a sub-tile mask (swap TL↔BL, TR↔BR)
fn flip_y_mask(mask: u8) -> u8 {
    let tl = (mask >> 0) & 1;
    let tr = (mask >> 1) & 1;
    let bl = (mask >> 2) & 1;
    let br = (mask >> 3) & 1;
    (bl << 0) | (br << 1) | (tl << 2) | (tr << 3)
}
```

This is critical for cliff reuse: a left-cliff tile authored once can be X-flipped to produce a right-cliff tile at render time without duplicating art assets.

---

## 5. Flip Support for Terrain Tiles

### 5.1 Schema Addition

```sql
ALTER TABLE tiles ADD COLUMN flip_x BOOLEAN NOT NULL DEFAULT 0;
ALTER TABLE tiles ADD COLUMN flip_y BOOLEAN NOT NULL DEFAULT 0;
```

- `flip_x`: Mirror horizontally (swap left ↔ right quadrants, mirror art)
- `flip_y`: Mirror vertically (swap top ↔ bottom quadrants, mirror art)
- Both flags are **render-time transformations** — the stored data (terrain_type, sub_tile_mask) is in canonical orientation

### 5.2 Render Pipeline Changes

In `tile_grid_display.gd`:

```gdscript
func _tile_texture_flipped(key: String, flip_x: bool, flip_y: bool) -> Texture2D:
    var cache_key := "%s_%s_%s" % [key, flip_x, flip_y]
    if _texture_cache.has(cache_key):
        return _texture_cache[cache_key]

    var base: Texture2D = _tile_texture(key)  # original, no flip
    if not base:
        return null

    var img: Image = base.get_image()
    if flip_x:
        img.flip_x()
    if flip_y:
        img.flip_y()

    var tex: ImageTexture = ImageTexture.create_from_image(img)
    _texture_cache[cache_key] = tex
    return tex
```

The `_draw()` method samples `flip_x`/`flip_y` from the tile data:

```gdscript
var flip_x: bool = map_editor.get_tile_flip_x(x, y)
var flip_y: bool = map_editor.get_tile_flip_y(x, y)
var tex: Texture2D = _tile_texture_flipped(key, flip_x, flip_y)
```

### 5.3 Cliff Tile Seam Convention

For X-flip to produce visually correct mirrored cliffs, cliff art must follow the **center-seam convention**:

```
Authoritative cliff tile (left-cliff):
    Ground on left 16px, air/face on right 16px
    ┌──────────┬──────────┐
    │ ████████ │          │
    │ ████████ │  (air)   │  ← seam at column 16
    │ ████████ │          │
    └──────────┴──────────┘

X-flipped (right-cliff):
    Air/face on left 16px, ground on right 16px
    ┌──────────┬──────────┐
    │          │ ████████ │
    │  (air)   │ ████████ │  ← seam at column 16
    │          │ ████████ │
    └──────────┴──────────┘
```

If the seam is off-center, flipping creates a visually discontinuous cliff face. The editor should provide a **seam-center guide** overlay during tile authoring.

### 5.4 Flip + Sub-Tile Mask Interaction

**The collision mask always flips with the tile graphic.** When `flip_x` is set, the sub-tile mask is **logically flipped** for physics queries even though the stored value is unchanged:

```gdscript
func effective_sub_tile_mask(tile_x: int, tile_y: int) -> int:
    var mask: int = get_sub_tile_mask(tile_x, tile_y)
    var fx: bool = get_tile_flip_x(tile_x, tile_y)
    var fy: bool = get_tile_flip_y(tile_x, tile_y)

    if fx:
        mask = flip_x_mask(mask)
    if fy:
        mask = flip_y_mask(mask)

    return mask
```

This keeps data canonical and transformations explicit at the query point.

### 5.5 Invariant: Collision Mirrors Art

The core invariant is:

> **When a tile is flipped (X or Y) at render time, the collision mask is flipped identically. The art and the mask are never out of sync.**

This has concrete consequences for tile authoring:

| Use Case | Flip | Mask Before | Mask After |
|---|---|---|---|
| Cliff tile reused for right-side edge | `flip_x` | `0x5` (left solid) | `0xA` (right solid) |
| Ground tile reused as dungeon ceiling | `flip_y` | `0xF` (all solid) | `0xF` (all solid — symmetric) |
| Wall corner reused for opposite side | `flip_x` | `0x3` (top solid) | `0xC` (bottom solid) |
| Platform corner mirrored both axes | `flip_x` + `flip_y` | `0x3` (top solid) | `0x3` (top solid — axis combo preserves) |

This means:
- **Symmetrical masks** (all-solid `0xF`, all-empty `0x0`, checker `0x6`/`0x9`) are invariant under flip — no collision change.
- **Asymmetrical masks** (cliff `0x5`/`0xA`, platform `0x3`/`0xC`) flip correctly.
- The editor must **show the effective mask** (post-flip) in the mask preview, not the stored canonical value, so the designer sees what the entity will actually collide with.

---

## 6. Monochrome Luminance Bootstrapping

### 6.1 Concept

The `extract-tiles` tool already computes luminance range per scanline (`max_l - min_l > 15`) to detect content boundaries. This same technique can **auto-suggest** sub-tile masks and `flip_x`/`flip_y` hints when importing new tile art.

### 6.2 Algorithm

```
For each 32×32 tile image:
  1. Convert to grayscale (ITU-R BT.601: L = 0.299R + 0.587G + 0.114B)
  2. Divide into 2×2 sub-quadrants (each 16×16 pixels)
  3. For each quadrant:
     - Compute mean luminance μ
     - Compute luminance std dev σ
     - If μ > threshold_ground (e.g., 128): suggest solid (1)
     - If μ < threshold_air (e.g., 64): suggest empty (0)
     - If 64 ≤ μ ≤ 128: flag as ambiguous (ask editor)

Thresholds are configurable per terrain_type:
  ground:   μ > 180 → solid,  μ < 100 → ambiguous
  wall:     μ > 100 → solid (stone is mid-gray)
  air:      μ < 160 → empty,  μ > 200 → ambiguous
```

### 6.3 Content-Aware Luminance Analysis

Simple global thresholds fail on tiles with mixed content (e.g., a grass tile with a dark gear on it). Use **local contrast analysis**:

```
1. Compute per-pixel luminance L(x,y)
2. Compute local mean μ_win over a 3×3 window
3. Compute deviation: D(x,y) = |L(x,y) - μ_win|
4. Classify:
   - Low deviation (D < 8) + high L (>160) → likely ground texture
   - Low deviation + low L (<80) → likely air/void
   - High deviation (D ≥ 8) → detail/decoration (ignore for mask)
5. For each 16×16 quadrant:
   - If >60% of pixels are low-deviation ground → solid
   - If >60% of pixels are low-deviation air → empty
   - Otherwise → flag ambiguous
```

This ignores decorative elements (gears, rivets, pipes) while correctly classifying the underlying terrain.

### 6.4 Auto-Symmetry Detection for Flip Hints

```
1. Split the 32×32 tile vertically at column 16
2. Compare left half vs right half (pixel-wise SSE):
   - If SSE < threshold: tile is horizontally symmetric → no flip hint
   - If left half matches a right-cliff luminance profile:
       suggest "author as left-cliff with flip_x"
3. Repeat horizontally for flip_y
```

This detects tiles that are inherently asymmetric (cliffs, ramps) and suggests the canonical orientation + flip flags, rather than storing two separate PNGs.

### 6.5 Editor Integration (Implemented)

The collision mask is part of each terrain type's definition in the **Terrain Editor** (`terrain_editor.gd`), not a separate editor. Every terrain type atomically carries its collision mask, hazard damage, and destructibility:

**Terrain Editor Property Panel:**
```
┌──────────────────────────────────────────────┐
│ Key                    [grass              ] │
│ Display Name           [Grass              ] │
│ Walkable               [✓]                   │
│ Buildable              [✓]                   │
│ Surface                [normal ▾           ] │
│ Hazard                 [none ▾             ] │
│ Elevation              [0   ═══╪═══        ] │
│ Color                  [■ #4a7c3f          ] │
│ Damage / Tick          [10  ═══╪═══        ] │  ← new
│ Destructible           [✓]                   │  ← new
│ Destroy HP             [200 ═══╪═══        ] │  ← new
│ On Destroy →           [dirt ▾             ] │  ← new
├──────────────────────────────────────────────┤
│ Preview (color swatch)                       │
├──────────────────────────────────────────────┤
│ Sub-Tile Collision Mask                      │
│ ┌──────────┐  TL [✓]  TR [ ]                │
│ │ ██  ░░   │  BL [✓]  BR [ ]                │
│ │ ██  ░░   │                                │
│ └──────────┘  [Auto-Detect from Luminance]   │
├──────────────────────────────────────────────┤
│ Art Panel (PixelCanvas)                      │
│ [Import PNG] [Export PNG] [Fill w/ Color]    │
│ ┌────────────────────────────────────────┐   │
│ │         32×32 pixel editor             │   │
│ └────────────────────────────────────────┘   │
│ 3×3 tiled preview                            │
└──────────────────────────────────────────────┘
```

**Controls:**
- **TL/TR/BL/BR** checkboxes toggle each 32×32 sub-tile quadrant (solid vs empty)
- **Mask preview** shows a 2×2 color-coded grid: green=solid, red=empty, dark borders=quadrant boundaries
- **Auto-Detect from Luminance** analyzes the current 32×32 art's 16×16 quadrants: bright (>0.5 mean luminance) → solid, dark (<0.25) → empty. Decorative details (gears, rivets) are averaged out across the quadrant.
- **Damage / Tick** — hazard damage applied each tick an entity occupies this tile (0 = none, e.g., lava = 10)
- **Destructible** + **Destroy HP** + **On Destroy →** — enables terrain destruction. When HP reaches 0, the tile is replaced with the selected terrain key (e.g., dirt → air for explosion craters; stone → dirt for cracked ground)

**Workflow:**
```
1. Import or paint tile art in PixelCanvas
2. Click "Auto-Detect from Luminance" to suggest collision mask
3. Manually tweak any quadrant that auto-detect got wrong
4. Set damage (lava = 10/tick), destructibility (dirt = 50HP → air), etc.
5. Export saves everything to {key}_32x32.png + terrain_types.json
```

The key principle: **luminance analysis is a bootstrapping tool, not a runtime system.** The mask is authored once at design time and stored in the static `.screen.sqlite3`. Runtime never converts pixels to collision — it reads the authored mask.

---

## 7. Migration Path

### Phase 0 — Current State
- No `sub_tile_mask` in schema (implicit `0xF` / all-solid for all ground tiles)
- No `flip_x`/`flip_y` on terrain tiles
- All tiles render as 32×32 upscaled 2×
- 32px art in 64px cells works but is opaque to the data model

### Phase 1 — Sub-Tile Schema + Legacy Mode (Minimal)
- Add `sub_tile_mask INTEGER DEFAULT 15`, `sub_tile_mode TEXT DEFAULT 'legacy'`, `flip_x BOOLEAN DEFAULT 0`, `flip_y BOOLEAN DEFAULT 0` to `tiles` table
- Existing screens continue to work: `sub_tile_mode = 'legacy'` means the CMM is ignored
- New screens can opt in: `sub_tile_mode = 'full'` enables sub-tile physics
- Luminance bootstrapping tool added to `terrain_editor.gd`

### Phase 2 — Full Sub-Tile Composition (Advanced)
- Per-quadrant terrain type overrides (`sub_tile_terrain_tl` etc.)
- True composite rendering: four 32×32 textures per 64×64 cell
- Half-width and quarter-size entity classes
- Sub-tile-aware AABB collision for entities

### Phase 3 — Tooling & Optimization (Polish)
- **Collision Map button** in Map Editor TopBar (see [TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling))
  - Bulk re-detect: update all tile masks from artwork luminance
  - Per-tile refinement: quadrant paint mode for individual cells
- Auto-symmetry detection for flip hints
- Migration script: legacy → auto-detected sub-tile masks

### Schema Versioning

**terrain_types.json** (`terrain_types_file.version`):
- Stays at `0.1.0`. New fields are optional via `#[serde(default)]` — old JSON files without them load with defaults (0xF mask, 0 damage, non-destructible).

**.screen.sqlite3** (tiles table DDL):
```
schema_version 0.1.0 → 0.2.0 (adds sub_tile_mask, flip_x, flip_y, sub_tile_mode)
schema_version 0.2.0 → 0.3.0 (adds sub_tile_terrain_tl/tr/bl/br, Phase 2)
```

Migration script (0.1.0 → 0.2.0):
```sql
ALTER TABLE tiles ADD COLUMN sub_tile_mask INTEGER NOT NULL DEFAULT 15;
ALTER TABLE tiles ADD COLUMN sub_tile_mode TEXT NOT NULL DEFAULT 'legacy';
ALTER TABLE tiles ADD COLUMN flip_x BOOLEAN NOT NULL DEFAULT 0;
ALTER TABLE tiles ADD COLUMN flip_y BOOLEAN NOT NULL DEFAULT 0;
ALTER TABLE tiles ADD COLUMN hazard_damage_per_tick INTEGER NOT NULL DEFAULT 0;
UPDATE tiles SET sub_tile_mode = 'legacy' WHERE sub_tile_mode IS NULL;
```

---

## 8. Tile Sets — Multi-Tile Groupings

### 8.1 Concept

A **TileSet** is a rectangular grouping of tiles that are authored and placed as a unit. Individual terrain types (grass, dirt, wall, air) are atomic — they fill exactly one 64×64 cell. TileSets compose multiple terrain types into a larger pattern that the map editor places at once.

**Why TileSets exist:**

| Problem | Single Tile Cannot | TileSet Solves |
|---|---|---|
| **30° slope** | A 1×1 tile has one elevation value, but a slope needs a gradient across 4+ tiles to look correct | 4×2 set with per-tile elevation (0,0)→(0,0)→(1,0)→(1,0) rising across the run |
| **Large rock formation** | A 2×2 boulder looks cramped in one cell | 2×2 set with four terrain entries, some at background z-depth |
| **Platform with pillars** | Single tile can't show a wide deck on narrow supports | Multi-row set with air under solid deck |
| **Bridge segment** | A bridge 3 tiles long needs 3 cells with matching art | 3×1 horizontal set, placed as a single brush stroke |

### 8.2 Authoring Architecture — Godot Native TileSet (Primary)

The **primary authoring format** for terrain tile sets is Godot's native `TileSet` Resource (`.tileset` file + `.png` atlas). This gives us:

- **Godot TileSet editor** — visual tile slicing, terrain set configuration, per-tile animation, collision shape editing, custom data layers
- **Per-tile animation** — native animation frames with speed control (water, lava, grass sway — no custom code needed)
- **Terrain sets** — built-in peering rules for auto-tiling
- **Atlas sources** — auto-slicing with margin/separation/pitch
- **Custom data layers** — arbitrary typed fields per tile for game-specific metadata (`elevation_tiles`, `z_depth`, `sub_tile_mask`, `flip_h`, `flip_v`)
- **Performance** — Godot's native TileSet is optimized for rendering and memory

**Secondary format** (fallback for programmatic/dynamic content): A custom `TileSetGrouping` Resource subclass (see §8.3) for cases where tiles are generated at runtime (e.g., terrain type → 1×1 TileSet conversion in `_rebuild_terrain_tilesets()`).

**What is NOT replaced:** The Rust-side `TileSet`/`TileSetEntry` structs remain the **canonical resolved export format** for runtime validation and physics. Both the native and custom authoring paths produce the same export JSON. Godot is the editor; Rust is the game engine.

#### 8.2.1 Custom Data Layer Mapping

Godot's TileSet supports **custom data layers** — typed fields you define on the TileSet, then set per tile. We map our game-specific metadata to these layers:

| Custom Data Layer Name | Type | Default | Maps To |
|---|---|---|---|
| `elevation_tiles` | `int` | 0 | Tile elevation offset in tiles |
| `z_depth` | `int` | 0 | Render layer: -1=background, 0=ground, +1=foreground |
| `sub_tile_mask` | `int` | 15 | 4-bit collision mask (0-15) |
| `flip_h` | `bool` | false | Horizontal render flip |
| `flip_v` | `bool` | false | Vertical render flip |
| `terrain_key` | `String` | `""` | Terrain type identifier for physics (overrides default) |

When `GodotTileSetGrouping.resolve()` reads a native TileSet, it extracts these custom data layer values and populates the resolved `TileSetEntry` dictionaries:

```gdscript
# In GodotTileSetGrouping.resolve():
var custom_data := source.get_tile_data(tile_id, 0)  # layer 0
var elevation := custom_data.get("elevation_tiles") as int
var z := custom_data.get("z_depth") as int
var mask := custom_data.get("sub_tile_mask") as int
var flip_h := custom_data.get("flip_h") as bool
var flip_v := custom_data.get("flip_v") as bool
var terrain_key := custom_data.get("terrain_key") as String
if terrain_key.is_empty():
    terrain_key = source.resource_name  # fallback to source name
```

**Setup in the Godot TileSet editor:**
1. Create a new `TileSet` Resource → open the TileSet tab
2. Under **TileSet → Custom Data Layers**, add the 6 layers above with their types
3. Slice your atlas source (drag PNG, set margins/separation)
4. For each tile, set custom data values in the inspector
5. Configure terrain sets for auto-tiling (optional)
6. Set per-tile animation for ambient effects (water, lava)
7. Save as `res://assets/native_tilesets/{key}.tileset`

#### 8.2.2 Native Godot TileSet Wrapper

`GodotTileSetGrouping` wraps a native Godot TileSet and presents the same resolve API as `TileSetGrouping`:

```gdscript
# res://scripts/resources/godot_tileset_grouping.gd
class_name GodotTileSetGrouping extends Resource

@export var key: String                      # "grassland_slopes"
@export var godot_tileset: TileSet           # native Godot TileSet resource
@export var display_name: String = ""
@export var width_tiles: int = 4
@export var height_tiles: int = 2
@export var tile_coords: Array[Dictionary] = []  # which tiles to include; each entry: {col, row, local_x, local_y, terrain_key?, flip_h?, flip_v?, ...}
@export var tags: Array[String] = []         # ["slope", "grassland"]

func resolve(base_x: int, base_y: int) -> Array[Dictionary]:
    # For each tile_coord entry:
    #   1. Read atlas source region from godot_tileset.get_source(0).get_tile_region(atlas_coords)
    #   2. Read custom data layers (elevation_tiles, z_depth, sub_tile_mask, flip_h, flip_v)
    #   3. Build same Dictionary format as TileSetGrouping.resolve()
    #   4. Include source_rect for the renderer
    ...
```

**Key behaviors:**
- Reads per-tile animation frames from the native TileSet (Godot handles the timing; the wrapper only needs to export the first frame's texture source for the fallback renderer; the actual runtime renderer uses Godot's native TileMap if available)
- Custom data layers provide all game-specific fields — no separate metadata file needed
- Terrain sets are read as tile groups (converted to `tags` for palette filtering)
- The output of `resolve()` is identical in format to `TileSetGrouping.resolve()` — the exporter/validator doesn't care which authoring path was used

**When to use which:**

| Scenario | Authoring Path |
|---|---|
| **Slopes, formations, complex tile sets** | Native Godot TileSet (full editor, terrain sets, animation) |
| **Dynamic/programmatic tile sets** (e.g., terrain types converted at runtime) | Custom `TileSetGrouping` (in-memory, no file needed) |
| **Quick prototyping** | Custom `TileSetGrouping` `.tres` file (hand-edit or programmatic) |

#### 8.2.3 Spritesheet vs Individual PNG (Renderer-Level)

At render time, tiles resolve to one of three texture sources, regardless of authoring path:

| Render Path | Source | When Triggered |
|---|---|---|
| **Spritesheet region** | `source_image` path + `source_rect` (from native TileSet atlas region or custom `TileSetGrouping` `source_col`/`source_row`) | Tile data contains both `source_image` and `source_rect` |
| **Individual PNG** | `res://assets/tiles/{terrain_key}_{tile_size}x{tile_size}.png` | No spritesheet data, but PNG file exists |
| **Solid color** | `terrain_color()` lookup | No texture found — fallback for editor preview |

Both spritesheet and PNG paths support `flip_h` / `flip_v` at render time via `draw_set_transform` with `Vector2(-1, 1)` / `Vector2(1, -1)` scale. No separate flipped source files are needed.

### 8.3 Custom TileSetGrouping Resource (Secondary)

> **Prefer native Godot TileSet (§8.2) for all authored content.** The custom `TileSetGrouping` Resource below exists for: (a) programmatic/dynamic tile sets generated at runtime (e.g., terrain type → 1×1 TileSet conversion), (b) quick prototyping without the full TileSet editor.

```gdscript
# res://scripts/resources/tile_set_grouping.gd
class_name TileSetGrouping extends Resource

@export var key: String                     # "slope_grass_30deg_4x2"
@export var display_name: String            # "30° Grass Slope 4×2"
@export_range(1, 32) var width_tiles: int   # 4
@export_range(1, 32) var height_tiles: int  # 2
@export var tiles: Array = []               # Array[Dictionary] — inline dict entries
@export var tags: Array[String] = []        # ["slope", "grassland"]
@export var source_image: String = ""        # default spritesheet path for all entries
```

```gdscript
# res://scripts/resources/tile_set_entry_res.gd
class_name TileSetEntryRes extends Resource

@export var local_x: int                    # column within the set (0..width-1)
@export var local_y: int                    # row within the set (0..height-1)
@export var terrain_key: String             # "grass", "air", "wall", etc.
@export var elevation_tiles: int = 0        # height offset for this cell
@export_range(-1, 1) var z_depth: int = 0   # render layer: -1=background, 0=ground, +1=foreground
@export_range(0, 15) var sub_tile_mask: int = 15 # 4-bit collision mask (bit 0=TL, 1=TR, 2=BL, 3=BR)
@export var flip_h: bool = false            # render mirror horizontal
@export var flip_v: bool = false            # render mirror vertical
@export var source_image: String = ""        # spritesheet path (overrides grouping-level source_image)
@export var source_col: int = 0             # column index in spritesheet grid
@export var source_row: int = 0             # row index in spritesheet grid
```

**Constraints** (validated in `TileSetGrouping.validate()`):
- `width_tiles > 0`, `height_tiles > 0` (enforced by `@export_range`)
- Every entry has `0 ≤ local_x < width_tiles`, `0 ≤ local_y < height_tiles`
- No duplicate `(local_x, local_y)` positions
- `sub_tile_mask` clamped to 0-15 (0x0-0xF)

**Storage location:** `res://assets/tilesets/{key}.tres` — one file per custom TileSet, auto-loaded into the palette alongside native `.tileset` files.

### 8.4 Resolved Export Format (Rust)

When a TileSet is **placed** in a screen, each entry is resolved to an absolute tile position. On save, the screen file contains flat tile entries — the TileSet grouping is no longer present at runtime. For game-logic validation and physics, Rust receives JSON with the same schema as the original Rust structs:

```rust
pub struct TileSet {
    pub key: String,
    pub display_name: String,
    pub width_tiles: i32,
    pub height_tiles: i32,
    pub tiles: Vec<TileSetEntry>,
    pub tags: Vec<String>,
}

pub struct TileSetEntry {
    pub local_x: i32,
    pub local_y: i32,
    pub terrain_key: String,
    pub elevation_tiles: i32,
    pub z_depth: i32,
    pub sub_tile_mask: u8,
    pub flip_x: bool,
    pub flip_y: bool,
}
```

This JSON is generated by GDScript's `resolve_to_json()` method on `TileSetGrouping`:

```gdscript
func resolve_to_json(base_x: int, base_y: int) -> Dictionary:
    var result: Array[Dictionary] = []
    for entry in tiles:
        result.append({
            "x": base_x + entry.local_x,
            "y": base_y + entry.local_y,
            "terrain_key": entry.terrain_key,
            "elevation_tiles": entry.elevation_tiles,
            "z_depth": entry.z_depth,
            "sub_tile_mask": entry.sub_tile_mask,
            "flip_h": entry.flip_h,
            "flip_v": entry.flip_v,
        })
    return {"resolved": result}
```

The Rust `TileSetsFile::from_json()` remains unchanged — it validates the JSON and returns `TileSet`/`TileSetEntry` structs for the physics engine. It is called only on the exported screen file, never during authoring.

### 8.5 Example: 30° Slope 4×2

```
          Col 0    Col 1    Col 2    Col 3
Row 0:   ground   ground   ground   ground
         elev=0   elev=0   elev=1   elev=1
         mask=F   mask=A   mask=5   mask=F

Row 1:    air      air      air      wall
         elev=0   elev=0   elev=0   elev=0
         mask=0   mask=0   mask=0   mask=F
         z=-1     z=-1     z=-1     z=0
```

Visual:
```
Col:   0        1        2        3
    ┌────────┬────────┬────────┬────────┐
 0  │ ██████ │ ██░░   │   ░░██│ ██████ │  ← ground rising rightward
    │ ██████ │ ██░░   │   ░░██│ ██████ │
    ├────────┼────────┼────────┼────────┤
 1  │░░░░░░░░│░░░░░░░░│░░░░░░░░│ ░░░░▓▓ │  ← air with wall cap at far right
    │░░░░░░░░│░░░░░░░░│░░░░░░░░│ ░░░░▓▓ │     (z=-1 = behind entities)
    └────────┴────────┴────────┴────────┘
```

- `mask=0xA` at (1,0): right half solid, left half air — cliff edge descending
- `mask=0x5` at (2,0): left half solid, right half air — cliff edge ascending
- `z=-1` on row 1: air tiles are background, entities path on row 0 ground
- Wall at (3,1): right edge cap, collision solid, entities cannot path through

As a `.tres` file:

```
[gd_resource type=Resource script=load("res://scripts/resources/tile_set_grouping.gd")]
[resource]
key = "slope_grass_30deg_4x2"
display_name = "30° Grass Slope 4×2"
width_tiles = 4
height_tiles = 2
tiles = [{
"local_x": 0, "local_y": 0, "terrain_key": "grass", "elevation_tiles": 0, "z_depth": 0, "sub_tile_mask": 15
}, {
"local_x": 1, "local_y": 0, "terrain_key": "grass", "elevation_tiles": 0, "z_depth": 0, "sub_tile_mask": 10
}, ...
]
tags = ["slope", "grassland"]
```

### 8.6 Z-Depth Rendering

Every tile has a `z_depth` value:

| z_depth | Layer | Behavior |
|---|---|---|
| `-1` | **Background** | Rendered behind entities. No collision — projectiles, pathing, and LoS pass through. Decorative only. |
| `0` | **Ground** | Default. Normal collision, pathing, building. |
| `+1` | **Foreground** | Rendered in front of entities. Visual overlay only — does not block movement. Used for overhangs, arches, canopy. |

**Z-depth and collision:**
- `z_depth < 0`: `is_walkable` forced to `false` for pathing, but `sub_tile_mask` is ignored (always empty)
- `z_depth = 0`: Normal rules apply (terrain_type + sub_tile_mask)
- `z_depth > 0`: `is_walkable` forced to `false`, `is_buildable` forced to `false`, no collision. Purely cosmetic.

**Why this matters for big rocks:**
A 2×2 rock formation can have:
- Row 0: ground tile (z=0) — walkable, collision
- Row 1: rock tile (z=-1) — background, no collision
The rock is visually present but entities walk "in front of" it. Catapult projectiles pass over it. The rock is decoration, not an obstacle.

### 8.7 Editor Workflow

TileSet placement lives in the **Map Editor** (tab 3), not the Placement Editor (tab 4). The Map Editor handles both individual terrain painting and TileSet pattern placement. The Placement Editor is entity-only (towers, traps, structures).

**Map Editor Layout (TileSet palette added):**

```
MapEditor (HSplitContainer)
├── LeftPanel (VBoxContainer)
│   ├── TopBar (screen selector, screen count)
│   ├── TerrainPalette (ItemList)    ← existing terrain type palette
│   ├── TileSetPalette (ItemList)    ← lists .tres files from res://assets/tilesets/
│   ├── FlipToggles (Label)         ← shows active flip state: "[H] [V]"
│   └── BottomBar (save/import/clear + info label)
└── RightPanel
    └── Scroll → TileGrid (TileGridDisplay)
```

**TileSet creation flow:**
1. User creates a `.tres` file by right-click in FileSystem → New Resource → TileSetGrouping
2. Inspector shows the fields (key, display_name, width, height, tiles array)
3. Each tile entry is a `TileSetEntryRes` sub-resource with terrain_key dropdown, sub_tile_mask checkboxes, elevation/z_depth spinboxes, flip_h/flip_v toggles, source_spritesheet + source_rect fields, and tile_texture_path
4. Save puts it in `res://assets/tilesets/{key}.tres`

**TileSet placement flow:**
1. Select a TileSet from the TileSetPalette
2. (Optional) Press **X** to toggle `_flip_h_active` (horizontal mirror), **Y** to toggle `_flip_v_active` (vertical mirror)
3. Hover over the grid → yellow footprint preview (width_tiles × height_tiles)
4. Left-click → all tiles resolved and placed as individual terrain cells, with flip_h/flip_v set per-entry
5. Terrain collisions are immediate — each cell respects its sub_tile_mask

**Export pipeline:**
1. User saves the screen (existing `_serialize()` / `_on_save()` flow)
2. Screen JSON contains flat tile entries (resolved from TileSets if any were used)
3. Rust `ScreenFile::from_json()` validates the flat data
4. TileSet grouping info is lost by this point — it served its purpose at authoring time

**Terrain unification (planned):** In the current implementation, terrain types are selected from the `_terrain_types` array (hardcoded list) while TileSets are loaded from `res://assets/tilesets/*.tres`. The planned unification replaces the hardcoded array: **every terrain type becomes a 1×1 TileSetGrouping** tagged `category:<name>` (e.g. `category:grass`, `category:stone`). The Map Editor palette is then populated by filtering all loaded TileSets by their `tags`. This means:
- Terrain painting and TileSet painting use the same palette system
- A new terrain type is created by authoring a `.tres` file with `width=1, height=1`
- Tags enable category filtering (e.g. show all "slope" or all "grassland" TileSets)
- Multi-tile TileSets (slopes, rocks) appear alongside single-tile terrain in the same palette
- The `_terrain_types` hardcoded array is removed entirely

### 8.8 Storage & Lifecycle

| Stage | Format | Location | Managed By |
|---|---|---|---|---|
| **Authoring** | `.tres` (Godot Resource) | `res://assets/tilesets/{key}.tres` | GDScript |
| **Palette loading** | `.tres` → `TileSetGrouping` | Runtime memory | `map_editor.gd` |
| **Placement** | Resolved to flat grid tiles | `_tiles` Dictionary in memory | `map_editor.gd` |
| **Export** | JSON (flat tiles) | `.screen.json` / screen file | Rust `ScreenFile` |
| **Runtime** | SQLite (flat tiles) | `.screen.sqlite3` | Rust physics engine |

**The Rust types (`TileSet`/`TileSetEntry`) are NOT used for authoring.** They exist only for:
- Validating the exported JSON of a resolved TileSet placement
- Providing `TileSet::resolve(base_x, base_y)` as a convenience for any code path that receives TileSet JSON

**`tile_sets.json` is removed** as an authoring format. The Rust `TileSetsFile` struct and its serialization methods are retained only as a transitional/convenience utility for tools that may receive TileSet data as JSON. The primary authoring format is the Godot `.tres` Resource.

### 8.9 File Cleanup

| File | Action |
|---|---|---|
| `editor/assets/imported/tile_sets.json` | Delete (replaced by `.tres` files) |
| `crates/sstd-core/src/storage.rs` (TileSetsFile) | Retain — used for JSON import/export validation |
| `crates/sstd-core/src/terrain.rs` (TileSet, TileSetEntry) | Retain — export schema for Rust physics; add `flip_x: bool`, `flip_y: bool` |
| `editor/scripts/resources/tile_set_grouping.gd` | **New** — Godot Resource subclass |
| `editor/scripts/resources/tile_set_entry_res.gd` | **New** — Godot Resource subclass; `flip_h`, `flip_v`, `source_image`, `source_col`, `source_row` fields |
| `editor/scripts/resources/godot_tileset_grouping.gd` | **New** (primary) — native Godot TileSet wrapper; reads custom data layers (`elevation_tiles`, `z_depth`, `sub_tile_mask`, `flip_h`, `flip_v`) and native tile animation frames from Godot TileSet |
| `editor/scripts/map_editor.gd` | TileSet palette loading, placement with flip, tile_data dictionary |
| `editor/scripts/placement_editor.gd` | TileSet code removed — entity-only editor |
| `editor/scripts/tile_grid_display.gd` | Spritesheet + flip rendering via `draw_texture_rect_region` + `draw_set_transform` |
| `editor/scripts/placement_grid_display.gd` | Same spritesheet + flip rendering for entity grid display |

---

### 8.10 Spritesheet Rendering Pipeline

TileSet entries can reference art via either a **spritesheet** (one large texture with named source rects) or an **individual PNG** per tile. Both paths converge on the same `draw()` logic.

**Rendering flow (`tile_grid_display.gd`):**

```gdscript
func _draw() -> void:
    for y in grid_h:
        for x in grid_w:
            var key: String = map_editor.get_tile(x, y)
            var rect := Rect2(x * tile_size, y * tile_size, tile_size, tile_size)
            var td: Dictionary = map_editor.get_tile_data(x, y)
            var flip_h := bool(td.get("flip_h", false))
            var flip_v := bool(td.get("flip_v", false))
            var use_flip := flip_h or flip_v
            var drawn := false

            # Path A: Spritesheet via source_image + source_rect
            if td.has("source_image") and td.has("source_rect"):
                var sr: Dictionary = td["source_rect"]
                var sheet_tex := _sprite_sheet_texture(td["source_image"])
                if sheet_tex:
                    if use_flip:
                        var sx := -1.0 if flip_h else 1.0
                        var sy := -1.0 if flip_v else 1.0
                        draw_set_transform(rect.position
                            + Vector2(tile_size if flip_h else 0, tile_size if flip_v else 0),
                            0.0, Vector2(sx, sy))
                        draw_texture_rect_region(sheet_tex,
                            Rect2(0, 0, tile_size, tile_size), Rect2(sr.x, sr.y, sr.w, sr.h))
                        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
                    else:
                        draw_texture_rect_region(sheet_tex, rect, Rect2(sr.x, sr.y, sr.w, sr.h))
                    drawn = true

            # Path B: Individual PNG from assets/tiles/{key}_32x32.png
            if not drawn:
                var tex: Texture2D = _tile_texture(key)
                if tex:
                    if use_flip:
                        draw_set_transform(...)  # same flip pattern
                        draw_texture_rect(tex, Rect2(0, 0, tile_size, tile_size), false)
                        draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
                    else:
                        draw_texture_rect(tex, rect, false)
                else:
                    # Path C: Fallback solid color
                    draw_rect(rect, map_editor.terrain_color(key))
```

**Key behaviors:**
- `draw_set_transform` with negative scale on X/Y achieves flip without modifying the source texture
- Flip translation accounts for tile origin: `rect.position + Vector2(tile_size if flip_h else 0, ...)` ensures the mirrored texture stays within its tile bounds
- Transform is reset to identity after each flipped tile to avoid cascading
- `_sprite_sheet_texture(path)` and `_tile_texture(key)` cache loaded textures by key — `load()` is called only on first access
- `_tile_texture()` auto-derives the path as `res://assets/tiles/{key}_{tile_size}x{tile_size}.png`
- The `source_rect` in `tile_data` is a Dictionary `{x, y, w, h}` serialized from the spritesheet auto-detect parameters (margins + cell_size + col/row offset)

**Texture cache:** Loaded textures are cached in a `Dictionary[String, Texture2D]` keyed by path. `load()` is called only on first access. This prevents redundant disk I/O during grid painting and screen load.

### 8.11 Terrain-as-1×1-TileSet Unification Plan

**Goal:** Remove the hardcoded `_terrain_types` array from the Map Editor and replace it with a TileSet-based palette where every terrain type is a 1×1 TileSetGrouping.

**Current architecture (before unification):**

```
Terrain Palette              TileSet Palette
─────────────────            ─────────────────
_terrain_types[]             _tile_set_groupings[]
  ├─ grass (hardcoded)         ├─ slope_grass_30deg_4x2 (4×2)
  ├─ dirt (hardcoded)          ├─ grass-1x2 (1×2)
  ├─ wall (hardcoded)          └─ ...
  └─ ...

🐞 Problem: Two palette systems, duplicate category filtering,
   terrain types are not re-usable as TileSets in export pipeline.
```

**Target architecture (after unification):**

```
Unified TileSet Palette
────────────────────────
_tile_set_groupings[]
  ├─ [category:grass] grass (1×1)
  ├─ [category:dirt]  dirt (1×1)
  ├─ [category:wall]  wall (1×1)
  ├─ [category:slope] slope_grass_30deg_4x2 (4×2)
  ├─ [category:terrain] grass-1x2 (1×2)
  └─ ...
```

**Current implementation (dynamic generation):**

The Map Editor dynamically creates 1×1 `TileSetGrouping` objects for each entry in `_terrain_types` (via `_rebuild_terrain_tilesets()`). These are stored in `_tile_set_groupings` with tag `["terrain_default", "category:terrain"]`. When `.tres` or `.tileset` files exist with matching keys, they take priority over the dynamic defaults.

When a terrain type is selected from the terrain palette, the editor sets `_selected_tile_set_key = "terrain_{key}"`, which causes `_paint_tile()` to dispatch through the same `_place_tile_set()` path as multi-tile TileSets. Flip toggles (X/Y) work on terrain painting too.

**Preferred path: Native TileSet wrapping.** Instead of authoring 1×1 `.tres` files for each terrain type, create a **single native Godot `.tileset`** containing all terrain tiles as atlas entries, each with custom data layers set. `GodotTileSetGrouping` wraps it and produces the same resolved output. This gives:
- Visual TileSet editor for all terrain art
- Per-tile custom data (elevation, z_depth, sub_tile_mask) via inspector
- Native tile animation for water/lava/ambient
- Single `.tileset` file instead of N separate `.tres` files

**Remaining work for full unification:**

| # | Step | Code Impact |
|---|------|-------------|
| 1 | Author a native `.tileset` with all terrain tiles as atlas entries, custom data layers set | `res://assets/native_tilesets/terrain_core.tileset` |
| 2 | Replace `_terrain_types` loop with tag-filtered `_tile_set_groupings` lookup (from both `.tileset` and `.tres` files) | `map_editor.gd:_build_palette()` |
| 3 | Remove `_terrain_types` array, `_selected_terrain_key`, and related paint logic | `map_editor.gd` cleanup |
| 4 | Remove hardcoded terrain color fallbacks — art comes from native TileSet atlas | `tile_grid_display.gd` |
| 5 | `_rebuild_terrain_tilesets()` falls back to dynamic generation only when no native `.tileset` is found | `map_editor.gd` |

**Tag convention for categories:**

| Category Tag | Example TileSets |
|---|---|
| `category:grass` | `terrain_grass` (1×1), `grass-1x2` (1×2) |
| `category:stone` | `terrain_stone` (1×1), `stone_arch` (3×2) |
| `category:slope` | `slope_grass_30deg_4x2` (4×2), `slope_stone_30deg_4x2` |
| `category:water` | `terrain_water` (1×1) |
| `category:wall` | `terrain_wall` (1×1) |
| `category:air` | `terrain_air` (1×1) |
| `category:formation` | `big_rock_2x2` (2×2), `pillar_platform` (3×3) |

**UI: Category filter dropdown** — A `OptionButton` above the TileSet palette lets the user select a category (All, Grass, Stone, Slope, etc.). Selecting a category filters `_tile_set_groupings` to those whose `tags` include the corresponding `category:<name>` tag. This replaces the need for a separate terrain palette.

---

### 8.12 Ambient Terrain Animation

#### 8.12.1 Concept

Terrain tiles can be **animated** for ambient effects — water flow, lava bubbles, grass sway, crystal sparkle, butterflies around flowers. Animation is purely visual and has **zero gameplay impact**: collision masks, elevation, walkability, and hazards remain constant regardless of animation state.

#### 8.12.2 Godot Native Tile Animation (Primary)

Godot's native TileSet has built-in per-tile animation support: each tile can have multiple frames, each with a texture region and duration. This is the **preferred path** for ambient animation because:

- Authoring is visual (TileSet editor → Animation tab)
- Performance is native (Godot's renderer handles frame switching internally)
- No custom code needed for frame advance or timing

**Setup in Godot TileSet editor:**
1. Select a tile in the TileSet atlas
2. Open the **Animation** tab in the bottom panel
3. Add frames — each frame references a different source region (different `source_col`/`source_row` from the same atlas)
4. Set **Frame duration** (in seconds; converted to ticks at export: `ticks = ceil(seconds × tick_rate)`)
5. Toggle **Loop** for looping ambient effects

**Export via `GodotTileSetGrouping.resolve()`:**

```gdscript
# The wrapper reads native animation frames and includes them in the resolved output
for tile_id in source.get_tile_ids():
    var anim_frames := source.get_tile_animation_frames(tile_id)  # Array[TileData]
    if anim_frames.size() > 1:
        # Animated tile — export frame data for Rust renderer
        for i in anim_frames.size():
            var frame_data := anim_frames[i]
            resolved_entry["animation"] = {
                "frame_count": anim_frames.size(),
                "frame_duration_ticks": max(1, ceili(frame_data.duration * 60.0)),
                "frame_textures": []  # source_image + source_rect for each frame
            }
    # ... rest of custom data layer extraction
```

#### 8.12.3 Godot TileMap Runtime Rendering

When the game runs **inside Godot** (editor mode, Simulator tab), animated tiles are rendered directly by Godot's ``TileMap`` node — zero custom animation code:

```
TileMap (Godot node)
├── tile_set: TileSet (native, with animation frames configured)
├── Animates automatically — Godot's renderer handles frame timing
└── No GDScript tick loop needed for ambient animation
```

When the game runs **outside Godot** (standalone Rust binary), the exported JSON contains per-tile animation metadata (frame count, per-frame duration, per-frame texture rects). The Rust renderer implements a simple frame-advance loop:

```rust
struct AnimatedTile {
    current_frame: usize,
    counter_ticks: u32,
    frames: Vec<AnimFrame>,  // from exported JSON
}

impl AnimatedTile {
    fn tick(&mut self, delta: u32) {
        self.counter_ticks += delta;
        let frame = &self.frames[self.current_frame];
        if self.counter_ticks >= frame.duration_ticks {
            self.counter_ticks = 0;
            self.current_frame = (self.current_frame + 1) % self.frames.len();
        }
    }
}
```

**Optimization:** Non-animated tiles (1 frame) skip the tick loop entirely — zero per-tick cost.

#### 8.12.4 Custom TileSetGrouping Path (Fallback)

For animation via the custom `TileSetGrouping` Resource (dynamic/programmatic tiles), a `frames` array can be added with the same `FrameGroup` structure used by SpriteSet (see [TDD_SpriteSet.md §2.1](TDD_SpriteSet#21-animation-state)). This path is secondary and exists only for content that cannot be authored in Godot's native TileSet editor.

**Rule of thumb:** If you can author it in the Godot TileSet editor, do it there. The custom `frames[]` path is for programmatic content only.

---

## 9. Open Questions & Resolved Decisions

| # | Status | Question | Decision |
|---|---|---|---|
| **Q1** | 🔴 Open | Should `sub_tile_mode` be per-tile or per-screen? | A: Per-tile (most flexible) / B: Per-screen (simpler validation) / C: Per-terrain-type (least granular) |
| **Q2** | 🟡 Deferred | Can an entity be wider than tile_width (64px) and span multiple sub-tile grids? | Deferred to Phase 2 (entity sizing). For Phase 1, max entity width = 64px. |
| **Q3** | 🔴 Open | Should `bridge` and `destructible_wall` entities override sub-tile mask to all-solid when active? | A: Yes — the entity makes the entire cell walkable / B: No — sub-tile mask persists; entity only overrides cell-level `is_walkable` |
| **Q4** | 🔴 Open | Luminance auto-detect: global thresholds or per-biome? | Current implementation uses global threshold (mean_lum > 0.5 → solid, < 0.25 → empty). May become per-terrain-type in future. |
| **Q5** | 🟢 Resolved | Flip on sub-tile terrain overrides: should per-quadrant textures also flip? | **Yes** — collision mask always flips with the tile graphic. See [§5.5 Invariant: Collision Mirrors Art](#55-invariant-collision-mirrors-art). |
| **Q6** | 🟢 Resolved | Hazard damage: per-tick or per-second? | **Per-tick.** At 60 ticks/sec, an entity on lava for 1 tick takes `hazard_damage_per_tick` damage immediately. There is no minimum exposure duration — even 1 tick (≈16ms) of contact applies damage. If an immunity period is needed later, it becomes an entity stat (`hazard_immunity_ticks`), not a tile property. |
| **Q7** | 🟢 Resolved | Is destructible terrain part of the tile definition or a separate entity? | **Part of the tile definition** (`is_destructible`, `destructible_hp`, `on_destroy_terrain_key` on `TerrainTypeDef`). An explosion or mine detonation reduces the tile's HP; when it reaches 0, the tile is replaced with `on_destroy_terrain_key`. This replaces the earlier design that delegated destructibility to tile-affecting entities — keeping it atomic with the tile ensures the collision mask, art, and destructibility are always consistent. |
| **Q8** | 🟢 Resolved | TileSet editor: should it be a mode within the terrain editor or a separate standalone editor? | **Map editor palette** (tab 3). TileSet groupings are brushes for terrain painting, not entity placement, so they belong in the Map Editor alongside single-tile terrain painting. Originally placed in Placement Editor (tab 4), but moved to Map Editor because: (a) TileSets are terrain patterns, not entities; (b) users paint terrain + TileSets in one pass, then switch to Placement for entities in a separate pass. TileSet `.tres` files are created via Godot's Resource system (FileSystem → New Resource). See [§8.7 Editor Workflow](#87-editor-workflow). |
| **Q9** | 🟢 Resolved | Flip on TileSet entries: should it be per-source variant (separate PNGs) or a render-time toggle? | **Render-time toggle.** `flip_h` / `flip_v` booleans on `TileSetEntryRes` propagated through the resolve pipeline. At render time, `draw_set_transform` with negative scale mirrors the texture. X key toggles horizontal flip, Y key toggles vertical flip in the Map Editor. No duplicate source files needed. |
| **Q10** | 🟢 Resolved | Should terrain types be hardcoded in `_terrain_types` or derived from TileSet tags? | **Derived from TileSet tags** (implemented). Each terrain type is dynamically converted to a 1×1 `TileSetGrouping` tagged `category:terrain`. The terrain palette selects the corresponding TileSet, and `_paint_tile()` always dispatches through `_place_tile_set()` for both terrain and multi-tile TileSets. See [§8.11 Terrain-as-1×1-TileSet Unification Plan](#811-terrain-as-1×1-tileset-unification-plan). |
| **Q11** | 🟢 Resolved | Spritesheet vs individual PNG: should TileSet entries support both? | **Both.** `source_image` + `source_col`/`source_row` for atlas tiles (grouping-level `source_image` propagated to resolved entries); individual PNG auto-derived from `{key}_{size}x{size}.png` in `assets/tiles/`. Renderer checks `source_image` + `source_rect` first, falls back to individual PNG, then solid color. All paths support flip. |
| **Q12** | 🟢 Resolved | Should terrain tiles support ambient animation (water, lava, grass sway)? | **Yes**, via Godot native TileSet per-tile animation (primary) or custom `frames[]` on `TileSetGrouping` (fallback). Native path: Godot TileSet editor → animation tab → set frames + duration. `GodotTileSetGrouping.resolve()` exports frame data for Rust renderer. Visual-only — collision reads from frame 0 regardless of current animation frame. Non-animated tiles skip the tick loop entirely. |

---

## 10. Related Pages

- [TDD_Tiles.md](TDD_Tiles) — Base tile grid, terrain types, surface/hazard/zone system
- [TDD_Map-World.md](TDD_Map-World) — Screen composition, stitching rules, slope validation
- [TDD_Physics.md](TDD_Physics) — Per-tick movement, slope decomposition, entity AABB collision
- [TDD_Entity-Instance-System.md](TDD_Entity-Instance-System) — Entity instance schema, `flip_y` for ceiling-mount
- [TDD_Enum-Tables.md](TDD_Enum-Tables) — Enum lookup tables for terrain types, surfaces, hazards
- [TDD_World-Editor.md](TDD_World-Editor) — Editor pipeline, terrain editor, map editor integration
- [TDD_Tile-Art-Pipeline.md](TDD_Tile-Art-Pipeline) — Existing tile art generation workflow
- [TDD_SpriteSet.md](TDD_SpriteSet) — Entity SpriteSet system (shared `FrameGroup` structure, animation states)
- [terrain_editor.gd](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/editor/scripts/terrain_editor.gd) — Editor terrain type management
- [tile_grid_display.gd](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/editor/scripts/tile_grid_display.gd) — Tile grid rendering with texture cache
- [TDD_GM-Config.md](TDD_GM-Config) — Grid dimension constants (`grid.tile_width_in_pixels`, `grid.tile_height_in_pixels`)
