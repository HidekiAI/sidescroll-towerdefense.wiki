# TDD: SpriteSet Data Structures

> Why entities have a separate visual+stat data structure from tiles — and how SpriteSet bridges Godot authoring with Rust runtime.

---

## The Problem

Entities (towers, enemies, traps) need both **visual** (animation frames) and **stat** (HP, damage, range) definitions. Before SpriteSet, these lived in separate systems:

| Concern | Old Approach | Problem |
|---------|-------------|---------|
| **Visual** | Colored rectangles in the editor | No way to preview actual sprites during level design |
| **Animation** | None | All entities were static — no attack/ walk/ die states |
| **Stats** | `entity_defs.json` — hand-edited JSON | No type safety, no Godot inspector integration |
| **Association** | Implicit — editor had to know which JSON key matched which visual | Fragile, easy to misconfigure |

**SpriteSet solves all four** by wrapping Godot's native `SpriteFrames` Resource and adding `@export` stat fields on the same Resource. The entity author works entirely in Godot's Inspector — no separate JSON file.

---

## The Diagram

![SpriteSet Data Structures](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/sprite_data_structures.png)

> **Source:** [`TechnicalDesign/images/sprite_data_structures.puml`](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/sprite_data_structures.puml)

### What Each Package Represents

| Package | What It Is | Why It Exists |
|---------|-----------|---------------|
| **Authoring: SpriteSet (Godot)** | A `Resource` subclass with `@export` stats + a `SpriteFrames` reference | Single-file entity definition — the author fills in stats and assigns sprite frames in the Inspector. No external JSON or separate visual config. |
| **SpriteFrames (Godot Native)** | Godot's built-in animation system: named states (idle/attack/walk/die), each with frame textures and speed | Godot's animation editor is already well-designed for 2D sprite work. Wrapping it instead of replacing it means free timeline editing, frame preview, and FPS control. |
| **Export: Rust (JSON)** | `SpriteSetDef` → `AnimState` → `AnimFrame` — flat, validated structs | The Rust engine doesn't import Godot Resources. The `resolve()` method serializes to JSON that Rust deserializes into `SpriteSetDef`. |
| **Future: GodotSpriteSet** | Tile-based variant using Godot `TileSet` for modular entities (bosses) | If an entity needs sub-tile stitching (e.g., a dragon built from multiple sprite tiles), this wrapper provides it — **deferred until needed**. |

---

## Why No Sub-Tile Stitching?

TileSet uses `sub_tile_mask` to stitch 2×2 sub-tiles within a 64×64 cell. **SpriteSet deliberately does not**:

- Most entities are 1×1 or 1.5×2 — too small to benefit from sub-tile partitioning
- Entity animation frames are full-texture renders of the whole footprint — a 2×1 ballista is one 128×64 px image per frame, not 2 stitched tiles
- Sub-tile stitching would add per-frame layout complexity for zero gameplay benefit — entities are not terrain

The exception is **modular bosses** (GodotSpriteSet, deferred), where a large entity is composed from multiple independently-animated sprite tiles.

---

## Timeline Optimization

When an animation state has exactly 1 frame, the engine skips all frame-advance logic:

```
state.frames.len() == 1  →  render frame[0] until state changes
                              no tick counter, no frame-switch
                              zero animation CPU cost
```

This covers **static entities** (walls, traps, most towers) — they define a one-frame idle state and pay no animation overhead. Only walking enemies, spinning turbines, and attacking towers pay the multi-frame cost.

---

## References

- [SpriteSet (TDD_SpriteSet)](TDD_SpriteSet) — Full design doc: animation states, editor workflow, migration from `entity_defs.json`
- [Entity Instance System (TDD_Entity-Instance-System)](TDD_Entity-Instance-System) — How SpriteSetDef feeds into entity instance resolution
- [World Editor (TDD_World-Editor)](TDD_World-Editor) — Editor 4 (Entity Placement) uses SpriteSet palette
- [Tower Stats (TDD_Tower-Stats)](TDD_Tower-Stats) — Stat default values and upgrade axes