# TDD: Map Hierarchy — World, Village, Corridor, Screen, Tile

> Why the game world is partitioned into these layers — the structural decomposition that makes side-scroll tower defense composable.

---

## The Problem

A tower defense game needs multiple spatial scales:

| Scale | Example | What It Does |
|-------|---------|-------------|
| **World** | The entire game | Owns the map SQLite3 database |
| **Village** | Isometric hub | Player progression, structure placement, Edgeway navigation |
| **Corridor** | Side-scroll zone (2–3 screens) | Self-contained combat arena with a biome |
| **Screen** | One viewport (60×33 tiles) | Atomic load unit — fits in GPU buffer, one network packet |
| **Tile** | 32×32 px cell | Atomic gameplay unit — pathfinding, building, collision |

The hierarchy exists because **no single representation works at all scales**:

- Pathfinding at the tile level (30×16 → 480 cells per screen) is fast enough for per-frame queries
- Pathfinding at the world level (hundreds of screens) is not — you don't A* across the entire map
- The village is isometric/free-scroll — it has no tile grid at all, so it can't share the corridor data model
- Screens are individually authored `.sqlite3` files — they can be versioned, diffed, and reused across scenarios

---

## The Diagram

![Map vs Screen Hierarchy](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/map_vs_screen_hierarchy.png)

> **Source:** [`TechnicalDesign/images/map_vs_screen_hierarchy.puml`](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/map_vs_screen_hierarchy.puml)

### What Each Package Represents

| Package | What It Is | Why Separate |
|---------|-----------|-------------|
| **Village Hub (Isometric)** | `VillageDefinition` with 6 structures + Edgeways | No tile grid, free-scroll camera, pixel-precise structure placement. Cannot share the corridor/screen data model. |
| **Side-Scroll Corridors** | `CorridorDefinition` → chain of `ScreenInstance`s | Each corridor is a self-contained combat zone with a biome, enemy roster, and difficulty tier. Corridors are composed into scenarios. |
| **Screen** | `ScreenInstance` loaded from `ScreenTemplate` (`.screen.sqlite3`) | Templates are immutable and reusable — one cave template can appear in multiple scenarios. Instances add stage_unlock and placed_entities. |
| **Stitching** | Edge profile matching between adjacent screens | Validates that connecting screens are compatible — elevation, terrain, walkability must match across the seam. |
| **Tile Layer** | `TerrainTile` — the atomic unit | All spatial queries (range, AABB, buildable, walkable) resolve at the tile level. |
| **Teleporter Network** | `TeleporterLink` — cross-corridor connections | Teleporters bypass screen stitching entirely — they link arbitrary (corridor, screen, tile) pairs. Stored at the map level, not per-corridor. |
| **Scenario** | Playable mission owning corridor refs + waves + stages | A scenario selects which corridors to compose, defines enemy waves per stage, and sets completion requirements. |

---

## Why Not an OverworldMap Message?

Teleporter links, corridor definitions, and the village definition are all stored as top-level tables in the map SQLite3. There is no `OverworldMap` protobuf message — the database schema itself is the world model. This avoids:

- A monolithic message that would need frequent field additions
- Version conflicts between editor and engine (SQLite schema versioning handles this)
- Serialization overhead for data the engine doesn't always need (e.g., editor-only metadata)

---

## Edgeway: The Bridge Between Village and Corridor

Edgeways are the only structural connection between the isometric village and side-scroll corridors:

```
VillageEdgeway {
  edgeway_id → target_corridor_id
  world_pixel_x, world_pixel_y  ← position in isometric space
  direction                      ← visual indicator on village edge
}
```

An Edgeway is **not a portal or zone** — it's a scene-load boundary. The player walks to it → scene transition → first screen of the corridor. The `village_edgeway_id` on `CorridorDefinition` is the linking foreign key.

---

## References

- [Corridor & Screen Structure (TDD_Map-World)](TDD_Map-World) — Full protobuf definitions, coordinate system, slope validation, stiching rules, junction tiles
- [Village Structure (TDD_Map-Village)](TDD_Map-Village) — Isometric village definition, 6 structure types, Edgeway transition flow
- [Tile Data Structures (TDD_Tile-Data-Structures)](TDD_Tile-Data-Structures) — The tile data model from authoring through export to runtime
- [Scenario Builder (TDD_Scenario-Builder)](TDD_Scenario-Builder) — How scenarios compose corridors into playable missions
- [Teleporter Network (TDD_Teleporter-Network)](TDD_Teleporter-Network) — Cost formulas, range/load/aperture tiers, advanced routing