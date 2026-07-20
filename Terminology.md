# Terminology

Canonical glossary of all gameplay and technical terms. Every TDD and GDD document uses these definitions.

## Coordinate & Spatial

| Term | Definition | Example | Section |
|------|------------|---------|---------|
| **Tile** | The atomic grid unit. All world positions, extents, distances, and radii are in tile units. No pixels or meters at this layer — the renderer translates to pixels at draw time. | `width_tiles = 30` | [TDD_Tiles § Grid Dimensions](TechnicalDesign/TDD_Tiles.md#grid-dimensions) |
| **World coordinate** | A position in the continuous world grid, in tile units. Unambiguous across all screens and corridors. | `world_x = 105, world_y = 3` | [TDD_Tiles § World Coordinates](TechnicalDesign/TDD_Tiles.md#world-coordinates) |
| **Local coordinate** | A position within a single screen's tile grid. Range depends on screen dimensions. | `local_tile_x = 5, local_tile_y = 12` | [TDD_Tiles § Screen-Local Coordinates](TechnicalDesign/TDD_Tiles.md#screen-local-coordinates) |
| **AABB** | Axis-aligned bounding box defined by `(min_world_x, max_world_x, min_world_y, max_world_y)`. All area/range queries use AABBs, never circles. | `{min_world_x: 100, max_world_x: 120, min_world_y: 0, max_world_y: 15}` | |

### Field Name Convention

All positional fields encode their coordinate system and unit directly in the field name:

| Pattern | Meaning | Section |
|---------|---------|---------|
| `world_x`, `world_y` | World tile coordinate | |
| `local_tile_x`, `local_tile_y` | Screen-local tile coordinate | |
| `*_tiles` (e.g. `radius_tiles`, `width_tiles`) | Measurement in tile units | |
| `*_pixels*` (e.g. `maxViewPortPixelsX`) | Measurement in pixels (renderer only) | |
| `min_world_x`, `max_world_x` | World-coordinate bounds | |

## Map & Screen

| Term | Definition | Section |
|------|------------|---------|
| **Screen** | A single playable viewport area. Composed of a tile grid (30×16 default), terrain tiles, edge profiles, elevation, and entity placements. | [TDD_Map-World § Hierarchy](TechnicalDesign/TDD_Map-World.md#hierarchy) |
| **Corridor** | A linear chain of screens that forms a side-scrolling path. Corridors branch from village Edgeways and may have multiple corridors per scenario. | [TDD_Map-World § Hierarchy](TechnicalDesign/TDD_Map-World.md#hierarchy) |
| **Edgeway** | The interface between two adjacent screens — the set of tiles along the shared edge. **Edgeway tiles are regular tiles**: buildable, pathable, range queries cross them naturally (world coordinates are continuous). | [TDD_Map-World § Edgeway Tiles](TechnicalDesign/TDD_Map-World.md#edgeway-tiles-just-tiles) |
| **Template** | A `.screen.sqlite3` file containing terrain tiles and edge profiles. No entities, no stage data. Shared across multiple screen instances. | [TDD_Map-World § Screen Template](TechnicalDesign/TDD_Map-World.md#screen-template-individual-screen-sqlite3-files) |
| **Screen instance** | A placement of a template into a corridor. Has its own `stage_unlock`, `placed_entities`, and corridor context. | [TDD_Map-World § Screen Instance](TechnicalDesign/TDD_Map-World.md#screen-instance-placed-in-a-corridor) |
| **Edge profile** | The set of tiles along one of a screen's 4 edges (N, E, S, W). Used for stitching validation. | [TDD_Map-World § Edge Profile](TechnicalDesign/TDD_Map-World.md#edge-profile) |
| **Stitching** | Validation that two adjacent screen edges are compatible (elevation, terrain, continuity, length). | [TDD_Map-World § Screen Stitching](TechnicalDesign/TDD_Map-World.md#screen-stitching-reusable-screens) |
| **Junction tile** | An invisible `placement_type = "junction"` entity that splits a single Edgeway path into multiple branches. | [TDD_Map-World § Junction Tile](TechnicalDesign/TDD_Map-World.md#junction-tile--branch-patterns) |

## Terrain & Tile

| Term | Definition | Section |
|------|------------|---------|
| **Tile class** | Discriminator: `standard` (buildable terrain) or `destructible` (has HP, not buildable, not pathable, can be destroyed). Mutually exclusive — enforced by CHECK constraint. | |
| **Elevation** | Floor and ceiling heights of a screen, in tile units. Connecting edges must match. | |
| **Hazard** | A tile-level damage-over-time effect applied to entities standing on the tile. | [GDD_Gameplay.Hazards § Terrain Hazards](GameDesign/GDD_Gameplay.Hazards.md#terrain-hazards) |

## Scenario, Stage & Wave

| Term | Definition | Example | Section |
|------|------------|---------|---------|
| **Scenario** | A named, authored playable mission. Owns screen/corridor composition, wave definitions per stage, completion requirements, and reward tables. | `"Magma Caverns"`, `"The Frozen Pass"` | [TDD_Scenario-Builder § Scenario Definition](TechnicalDesign/TDD_Scenario-Builder.md#scenario-definition) |
| **Stage** | An explicit integer representing difficulty/progression tier. Each scenario belongs to a stage. Player advances stage by completing scenarios. `stage_unlock` on screens = player needs Stage ≥ N to pass. | Stage 1 (easy), Stage 5 (hard). Same scenario can be played at Stage 3 or Stage 5. | [TDD_Scenario-Builder § Stage Progression](TechnicalDesign/TDD_Scenario-Builder.md#stage-progression) |
| **Wave** | A single enemy spawn group for a given scenario+stage. AI Director composes the wave dynamically from budget, roster, and counter-pick logic. Wave progress persists across screen transitions within the scenario. | Wave 1: vanguard + line, Wave 2: boss spawn | [TDD_Scenario-Builder § Wave Definitions](TechnicalDesign/TDD_Scenario-Builder.md#wave-definitions) |
| **Completion requirement** | A composable condition for scenario completion. Types: `clear_all_waves`, `protect_target`, `survive_duration`, `kill_boss`. All requirements must be met to complete. | `{type: "protect_target", target_id: 42}` | [TDD_Scenario-Builder § Completion Requirements](TechnicalDesign/TDD_Scenario-Builder.md#completion-requirements) |

## Entity & Instance

| Term | Definition | Section |
|------|------------|---------|
| **Entity** | Any game object — tower, enemy, projectile, trap, waypoint, gate, etc. | [TDD_Entity-Instance-System § Architecture Overview](TechnicalDesign/TDD_Entity-Instance-System.md#architecture-overview) |
| **Entity class** | Hierarchy: `stationary` (tower, trap, structure), `mobile` (vehicle, beast, projectile), `organic` (hero, adventurer, soldier, enemy), `composite` (convoy, wave). | [TDD_Entity-Instance-System § Entity Autonomy & Override Model](TechnicalDesign/TDD_Entity-Instance-System.md#entity-autonomy--override-model) |
| **Entity definition** | The template/config for an entity type: base stats, attribute map, behavior defaults. Lives in `entity_defs` table. | [TDD_Entity-Instance-System § Entity Definitions](TechnicalDesign/TDD_Entity-Instance-System.md#entity-definitions) |
| **Entity instance** | A specific deployed entity with a position (`world_x`, `world_y`), current HP, owner, state. Lives in `entity_instances` table. | [TDD_Entity-Instance-System § Layer 2: Instance Registry](TechnicalDesign/TDD_Entity-Instance-System.md#layer-2-instance-registry) |
| **Modifier** | A temporary or permanent stat adjustment applied to an entity instance. Composable (multiply → add → replace order). Per-stack expiry. | [TDD_Entity-Instance-System § Modifier Definitions](TechnicalDesign/TDD_Entity-Instance-System.md#modifier-definitions) |
| **Convoy** | A group of enemies with 4 roles: Vanguard (front tank), Line (mid damage), Rear (siege/healer), Flankers (fast side-path). | [TDD_AI-Director § Convoy Composition](TechnicalDesign/TDD_AI-Director.md#convoy-composition) |

## Persistence & State

| Term | Definition | Section |
|------|------------|---------|
| **Auto-save** | JSONC file written on scenario/screen transitions. Contains player-deployed entities, progression flags, inventory, modifiers. | [TDD_Map-World § Auto-Save Triggers](TechnicalDesign/TDD_Map-World.md#auto-save-triggers) |
| **GM Config** | Master parameter registry in SQLite3 key-value table. All tunable game parameters. | [TDD_GM-Config § Override System](TechnicalDesign/TDD_GM-Config.md#override-system) |
| **Placed entity** | An entity authored in the editor and stored in `placed_entities` on a screen instance (static). Contrast with runtime-spawned entities. | [TDD_Map-World § Instance vs Template](TechnicalDesign/TDD_Map-World.md#instance-vs-template) |
| **Scene** | NOT a gameplay term. Refers exclusively to the graphics/engine layer (scene graph, render pipeline, scene-load boundary between isometric village and side-scroll corridors). | [TDD_Scenario-Builder § What "Scene" Is Not](TechnicalDesign/TDD_Scenario-Builder.md#what-scene-is-not) |

## Services & RPCs

| Term | Definition | Section |
|------|------------|---------|
| **Coordinate Service** | Transforms between world and screen-local coordinates. RPCs: WorldToScreen, ScreenToWorld, WorldRectToScreens, GetScreenBounds, GetAdjacentScreens. | [TDD_Map-World § Coordinate Service](TechnicalDesign/TDD_Map-World.md#coordinate-service) |
| **Entity Service** | Entity lifecycle: CreateEntity, DestroyEntity, PlaceTower, GetEntityInfo, etc. | [TDD_Agent-Action-Architecture § EntityService](TechnicalDesign/TDD_Agent-Action-Architecture.md#entityservice) |
| **Config Service** | Read/write GM Config parameters at runtime. Supports AI agent tuning. | [TDD_Agent-Action-Architecture § ConfigService](TechnicalDesign/TDD_Agent-Action-Architecture.md#configservice) |
| **AI Director** | Off-screen system that composes enemy waves using budget-based algorithm with counter-pick logic and dynamic escalation. | [TDD_AI-Director § AI Director](TechnicalDesign/TDD_AI-Director.md#ai-director) |

## Appendix: Obsolete Terms

The following terms appeared in earlier drafts and are **deprecated**. Do not use in new writing:

| Obsolete | Replacement | Reason | Section |
|----------|-------------|--------|---------|
| `tile_x`, `tile_y` (bare) | `world_x`, `world_y` or `local_tile_x`, `local_tile_y` | Ambiguous — could mean either world or local | |
| `range` (bare) | `radius_tiles`, `attack_range_tiles`, `vision_range_tiles` | No unit encoded | |
| `min_x`, `max_x`, `min_y`, `max_y` | `min_world_x`, `max_world_x`, `min_world_y`, `max_world_y` | Ambiguous coordinate system | |
| `scene` (gameplay context) | `screen transition` / `scenario transition` | Collides with graphics engine term | |
| `stage` (plain English "phase") | `scenario` / `gameplay phase` / `encounter` | Collides with technical Stage tier | |
| `is_damageable` | `tile_class = 'destructible'` | Replaced by discriminated tile_class | |
