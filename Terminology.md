# TDD: Terminology

Canonical glossary of all gameplay and technical terms. Every TDD and GDD document uses these definitions.

## Coordinate & Spatial

| Term | Definition | Example |
|------|------------|---------|
| **Tile** | The atomic grid unit. All world positions, extents, distances, and radii are in tile units. No pixels or meters at this layer — the renderer translates to pixels at draw time. | `width_tiles = 30` |
| **World coordinate** | A position in the continuous world grid, in tile units. Unambiguous across all screens and corridors. | `world_x = 105, world_y = 3` |
| **Local coordinate** | A position within a single screen's tile grid. Range depends on screen dimensions. | `local_tile_x = 5, local_tile_y = 12` |
| **AABB** | Axis-aligned bounding box defined by `(min_world_x, max_world_x, min_world_y, max_world_y)`. All area/range queries use AABBs, never circles. | `{min_world_x: 100, max_world_x: 120, min_world_y: 0, max_world_y: 15}` |

### Field Name Convention

All positional fields encode their coordinate system and unit directly in the field name:

| Pattern | Meaning |
|---------|---------|
| `world_x`, `world_y` | World tile coordinate |
| `local_tile_x`, `local_tile_y` | Screen-local tile coordinate |
| `*_tiles` (e.g. `radius_tiles`, `width_tiles`) | Measurement in tile units |
| `*_pixels*` (e.g. `maxViewPortPixelsX`) | Measurement in pixels (renderer only) |
| `min_world_x`, `max_world_x` | World-coordinate bounds |

## Map & Screen

| Term | Definition | Source |
|------|------------|--------|
| **Screen** | A single playable viewport area. Composed of a tile grid (30×16 default), terrain tiles, edge profiles, elevation, and entity placements. | TDD_Map-World |
| **Corridor** | A linear chain of screens that forms a side-scrolling path. Corridors branch from village Edgeways and may have multiple corridors per scenario. | TDD_Map-World |
| **Edgeway** | The interface between two adjacent screens — the set of tiles along the shared edge. **Edgeway tiles are regular tiles**: buildable, pathable, range queries cross them naturally (world coordinates are continuous). | TDD_Map-World |
| **Template** | A `.screen.sqlite3` file containing terrain tiles and edge profiles. No entities, no stage data. Shared across multiple screen instances. | TDD_Map-World |
| **Screen instance** | A placement of a template into a corridor. Has its own `stage_unlock`, `placed_entities`, and corridor context. | TDD_Map-World |
| **Edge profile** | The set of tiles along one of a screen's 4 edges (N, E, S, W). Used for stitching validation. | TDD_Map-World |
| **Stitching** | Validation that two adjacent screen edges are compatible (elevation, terrain, continuity, length). | TDD_Map-World |
| **Junction tile** | An invisible `placement_type = "junction"` entity that splits a single Edgeway path into multiple branches. | TDD_Map-World |

## Terrain & Tile

| Term | Definition | Source |
|------|------------|--------|
| **Tile class** | Discriminator: `standard` (buildable terrain) or `destructible` (has HP, not buildable, not pathable, can be destroyed). Mutually exclusive — enforced by CHECK constraint. | TDD_Map-World |
| **Elevation** | Floor and ceiling heights of a screen, in tile units. Connecting edges must match. | TDD_Map-World |
| **Hazard** | A tile-level damage-over-time effect applied to entities standing on the tile. | TDD_Map-World |

## Scenario, Stage & Wave

| Term | Definition | Example | Source |
|------|------------|---------|--------|
| **Scenario** | A named, authored playable mission. Owns screen/corridor composition, wave definitions per stage, completion requirements, and reward tables. | `"Magma Caverns"`, `"The Frozen Pass"` | TDD_Scenario-Builder |
| **Stage** | An explicit integer representing difficulty/progression tier. Each scenario belongs to a stage. Player advances stage by completing scenarios. `stage_unlock` on screens = player needs Stage ≥ N to pass. | Stage 1 (easy), Stage 5 (hard). Same scenario can be played at Stage 3 or Stage 5. | TDD_Scenario-Builder |
| **Wave** | A single enemy spawn group for a given scenario+stage. AI Director composes the wave dynamically from budget, roster, and counter-pick logic. Wave progress persists across screen transitions within the scenario. | Wave 1: vanguard + line, Wave 2: boss spawn | TDD_Scenario-Builder, TDD_AI-Director |
| **Completion requirement** | A composable condition for scenario completion. Types: `clear_all_waves`, `protect_target`, `survive_duration`, `kill_boss`. All requirements must be met to complete. | `{type: "protect_target", target_id: 42}` | TDD_Scenario-Builder |

## Entity & Instance

| Term | Definition | Source |
|------|------------|--------|
| **Entity** | Any game object — tower, enemy, projectile, trap, waypoint, gate, etc. | TDD_Entity-Instance-System |
| **Entity class** | Hierarchy: `stationary` (tower, trap, structure), `mobile` (vehicle, beast, projectile), `organic` (hero, adventurer, soldier, enemy), `composite` (convoy, wave). | TDD_Entity-Instance-System |
| **Entity definition** | The template/config for an entity type: base stats, attribute map, behavior defaults. Lives in `entity_defs` table. | TDD_Entity-Instance-System |
| **Entity instance** | A specific deployed entity with a position (`world_x`, `world_y`), current HP, owner, state. Lives in `entity_instances` table. | TDD_Entity-Instance-System |
| **Modifier** | A temporary or permanent stat adjustment applied to an entity instance. Composable (multiply → add → replace order). Per-stack expiry. | TDD_Entity-Instance-System |
| **Convoy** | A group of enemies with 4 roles: Vanguard (front tank), Line (mid damage), Rear (siege/healer), Flankers (fast side-path). | TDD_AI-Director |

## Persistence & State

| Term | Definition | Source |
|------|------------|--------|
| **Auto-save** | JSONC file written on scenario/screen transitions. Contains player-deployed entities, progression flags, inventory, modifiers. | TDD_Map-World, TDD_Entity-Instance-System |
| **GM Config** | Master parameter registry in SQLite3 key-value table. All tunable game parameters. | TDD_GM-Config |
| **Placed entity** | An entity authored in the editor and stored in `placed_entities` on a screen instance (static). Contrast with runtime-spawned entities. | TDD_Map-World |
| **Scene** | NOT a gameplay term. Refers exclusively to the graphics/engine layer (scene graph, render pipeline, scene-load boundary between isometric village and side-scroll corridors). | TDD_Scenario-Builder |

## Services & RPCs

| Term | Definition | Source |
|------|------------|--------|
| **Coordinate Service** | Transforms between world and screen-local coordinates. RPCs: WorldToScreen, ScreenToWorld, WorldRectToScreens, GetScreenBounds, GetAdjacentScreens. | TDD_Map-World |
| **Entity Service** | Entity lifecycle: CreateEntity, DestroyEntity, PlaceTower, GetEntityInfo, etc. | TDD_Agent-Action-Architecture |
| **Config Service** | Read/write GM Config parameters at runtime. Supports AI agent tuning. | TDD_Agent-Action-Architecture |
| **AI Director** | Off-screen system that composes enemy waves using budget-based algorithm with counter-pick logic and dynamic escalation. | TDD_AI-Director |

## Appendix: Obsolete Terms

The following terms appeared in earlier drafts and are **deprecated**. Do not use in new writing:

| Obsolete | Replacement | Reason |
|----------|-------------|--------|
| `tile_x`, `tile_y` (bare) | `world_x`, `world_y` or `local_tile_x`, `local_tile_y` | Ambiguous — could mean either world or local |
| `range` (bare) | `radius_tiles`, `attack_range_tiles`, `vision_range_tiles` | No unit encoded |
| `min_x`, `max_x`, `min_y`, `max_y` | `min_world_x`, `max_world_x`, `min_world_y`, `max_world_y` | Ambiguous coordinate system |
| `scene` (gameplay context) | `screen transition` / `scenario transition` | Collides with graphics engine term |
| `stage` (plain English "phase") | `scenario` / `gameplay phase` / `encounter` | Collides with technical Stage tier |
| `is_damageable` | `tile_class = 'destructible'` | Replaced by discriminated tile_class |
