# TDD: Tile Data Structures

> Why multiple representations of a tile exist — from authoring through export to runtime — and the data contracts between them.

---

## The Problem

A tile is the atomic grid unit of SSTD, but different subsystems need different views of it:

| Subsystem | Needs | Why Separate? |
|-----------|-------|---------------|
| **Level editor (Godot)** | Rich authoring: TileSet groupings, spritesheet slicing, custom data layers, undo/redo | Godot's native `TileSet` + custom `TileSetGrouping` Resources match editor workflows |
| **Export / validation (Rust)** | Flat schema: position, terrain, collision mask — no editor metadata | Rust physics needs simple, validated structs; it doesn't care about spritesheet UVs or editor undo stacks |
| **Runtime (SQLite + engine)** | Per-tile physical properties only — grouping information is irrelevant after placement | TileSets are a placement-time convenience; the engine reads individual tiles from `.screen.sqlite3` |

Without explicit separation, the Rust engine would carry Godot editor baggage, and the editor would be constrained by runtime serialization limits. The **three-layer model** (Authoring → Export → Runtime) keeps each layer clean.

---

## Data Flow

```
┌──────────────────┐     resolve()     ┌──────────────────┐     flatten     ┌──────────────────┐
│  Godot Editor    │ ────────────────→ │  JSON / Rust     │ ─────────────→ │  .screen.sqlite3 │
│  TileSetGrouping │                   │  TileSetEntry[]  │                │  tiles[]         │
│  GodotTileSetGrp │                   └──────────────────┘                └──────────────────┘
│  TileSetEntryRes │                                                              │
└──────────────────┘                                                              ▼
                                                                         Engine reads
                                                                         terrain_type,
                                                                         sub_tile_mask,
                                                                         elevation, etc.
```

**Key invariant:** Both authoring paths (`TileSetGrouping` `.tres` and native Godot `TileSet` `.tileset`) produce identical export JSON. The Rust validator doesn't know or care which editor was used.

---

## The Diagram

![Tile Data Structures](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/tile_data_structures.png)

> **Source:** [`TechnicalDesign/images/tile_data_structures.puml`](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/tile_data_structures.puml)

### What Each Package Represents

| Package | What It Is | Why It Exists |
|---------|-----------|---------------|
| **Authoring: Screen Template** | The SQLite schema for a single tile in `.screen.sqlite3` | Immutable terrain geometry — authored once, never mutated at runtime. All dynamic behavior is delegated to the entity layer. |
| **Authoring: TileSet (Godot Resources)** | `TileSetGrouping` (custom `.tres`) and `GodotTileSetGrouping` (native `.tileset` wrapper) | TileSets let editors place multi-tile patterns (slopes, rocks, platforms) as a single brush stroke instead of painting tile-by-tile. |
| **Export: Rust (JSON)** | `TileSetsFile` → `TileSet` → `TileSetEntry` | Canonical validated representation for the physics engine. Both Godot authoring paths produce this format. |
| **Runtime: Resolved Flattened Tiles** | Individual `(x, y, terrain, mask, ...)` in the screen SQLite | After placement, TileSet grouping is discarded — the engine only needs per-cell data for AABB queries, pathfinding, and buildable checks. |
| **Sub-Tile System** | 2×2 quadrant mask (32×32 px each) within a 64×64 px logical tile | The 64→32 px ratio between logical grid and visual assets is turned into a feature: fine-grained collision and partial obstacles (half-width cliffs, narrow ledges). |

---

## Why Sub-Tiles Are a Separate Concept

The 2× pixel ratio (logical 64×64, visual assets 32×32) was originally an accidental mismatch. Instead of padding or discarding the extra resolution, sub-tiles give us:

- **Half-tile obstacles** — a cliff edge that occupies only the right half of a cell
- **Narrow ledges** — a walkable strip 32 px wide within a 64×64 cell
- **Collision mask reuse** — `sub_tile_mask` is a 4-bit field; mirroring via `flip_x`/`flip_y` flips the mask logically, so one cliff tile serves left and right edges

The sub-tile mask is present at every layer — from the SQL schema through TileSet entries to the Rust export — because collision queries must resolve at 32×32 granularity without runtime interpolation.

---

## References

- [Tile Grid & Terrain (TDD_Tiles)](TDD_Tiles) — Coordinate system, TerrainTile schema, terrain/surface/hazard/zone types
- [Tile Sub-Tile Resolution (TDD_Tile-Sub-Tile-Resolution)](TDD_Tile-Sub-Tile-Resolution) — 64→32 px ratio, collision mask map, z-depth
- [Map vs Screen Hierarchy (TDD_Map-Hierarchy)](TDD_Map-Hierarchy) — How tiles compose into screens, corridors, and the world
- [World Editor (TDD_World-Editor)](TDD_World-Editor) — Map Editor (Tab 3) TileSet placement workflow