# Terminology

Canonical glossary of all gameplay and technical terms. Every TDD and GDD document uses these definitions.

## Coordinate & Spatial

| Term | Definition | Example | Section |
|------|------------|---------|---------|
| **Tile** | The atomic grid unit. Tile-level queries (ranges, radii, buildable checks) use tile units. Entity positions, velocities, and physics use pixels. The renderer translates to screen pixels at draw time. | `width_tiles = 30` | [TDD_Tiles § Grid Dimensions](TechnicalDesign/TDD_Tiles#grid-dimensions) |
| **World coordinate** | A position in the continuous world grid, in tile units. Unambiguous across all screens and corridors. Entity positions are stored in pixels (`world_pixel_x`) and converted to tile coordinates via `floor(pixel / grid.tile_width_in_pixels)`. | `world_tile_x = 105, world_tile_y = 3` | [TDD_Tiles § Pixel Coordinates](TechnicalDesign/TDD_Tiles#pixel-coordinates-continuous-position) |
| **Local coordinate** | A position within a single screen's tile grid. Range depends on screen dimensions. | `local_tile_x = 5, local_tile_y = 12` | [TDD_Tiles § Screen-Local Coordinates](TechnicalDesign/TDD_Tiles#screen-local-coordinates) |
| **AABB** | Axis-aligned bounding box defined by `(min_world_tile_x, max_world_tile_x, min_world_tile_y, max_world_tile_y)`. All area/range queries use AABBs, never circles. | `{min_world_tile_x: 100, max_world_tile_x: 120, min_world_tile_y: 0, max_world_tile_y: 15}` | |

### Field Name Convention

All positional fields encode their coordinate system and unit directly in the field name:

| Pattern | Meaning | Section |
|---------|---------|---------|
| `world_tile_x`, `world_tile_y` | World tile coordinate | |
| `local_tile_x`, `local_tile_y` | Screen-local tile coordinate | |
| `*_tiles` (e.g. `radius_tiles`, `width_tiles`) | Measurement in tile units | |
| `*_px` (e.g. `offset_px`) | Measurement in pixels (distance, size) |
| `*_pps` (e.g. `speed_pps`, `velocity_pps`) | Velocity in pixels per second | |
| `min_world_tile_x`, `max_world_tile_x` | World-tile-coordinate bounds | |

## Map & Screen

| Term | Definition | Section |
|------|------------|---------|
| **Screen** | A single playable viewport area. Composed of a tile grid (30×16 default), terrain tiles, edge profiles, elevation, and entity placements. | [TDD_Map-World § Hierarchy](TechnicalDesign/TDD_Map-World#hierarchy) |
| **Corridor** | A linear chain of screens that forms a side-scrolling path. Corridors branch from village Edgeways and may have multiple corridors per scenario. | [TDD_Map-World § Hierarchy](TechnicalDesign/TDD_Map-World#hierarchy) |
| **Edgeway** | The interface between two adjacent screens — the set of tiles along the shared edge. **Edgeway tiles are regular tiles**: buildable, pathable, range queries cross them naturally (world coordinates are continuous). | [TDD_Map-World § Edgeway Tiles](TechnicalDesign/TDD_Map-World#edgeway-tiles-just-tiles) |
| **Template** | A `.screen.sqlite3` file containing terrain tiles and edge profiles. No entities, no stage data. Shared across multiple screen instances. | [TDD_Map-World § Screen Template](TechnicalDesign/TDD_Map-World#screen-template-individual-screen-sqlite3-files) |
| **Screen instance** | A placement of a template into a corridor. Has its own `stage_unlock`, `placed_entities`, and corridor context. | [TDD_Map-World § Screen Instance](TechnicalDesign/TDD_Map-World#screen-instance-placed-in-a-corridor) |
| **Edge profile** | The set of tiles along one of a screen's 4 edges (N, E, S, W). Used for stitching validation. | [TDD_Map-World § Edge Profile](TechnicalDesign/TDD_Map-World#edge-profile) |
| **Stitching** | Validation that two adjacent screen edges are compatible (elevation, terrain, continuity, length). | [TDD_Map-World § Screen Stitching](TechnicalDesign/TDD_Map-World#screen-stitching-reusable-screens) |
| **Junction tile** | An invisible `placement_type = "junction"` entity that splits a single Edgeway path into multiple branches. | [TDD_Map-World § Junction Tile](TechnicalDesign/TDD_Map-World#junction-tile--branch-patterns) |

## Terrain & Tile

| Term | Definition | Section |
|------|------------|---------|
| **Tile class** | *(removed)* — replaced by entity overlays. Destructible behavior is now a `destructible_wall` or `trap_door` overlay entity. | |
| **Elevation** | Floor and ceiling heights of a screen, in tile units. Connecting edges must match. | |
| **Hazard** | A tile-level damage-over-time effect applied to entities standing on the tile. Only `lava` remains as an inherent tile hazard — all others (`spikes`, `poison`, `void`, `pit`) come from entity overlays. | |
| **Overlay** | A regular entity that sits on a single tile and modifies its effective runtime properties (walkability, buildability, hazard, speed, surface). Overrides base terrain without mutating the tile. No separate data structure — lives in the entity spatial index. Types: `bridge`, `destructible_wall`, `trap_door`, `spikes`, `conveyor`, `tarpit`, `ice_patch`. | [TDD_Tiles § Tile-Affecting Entities](TechnicalDesign/TDD_Tiles#tile-affecting-entities) |

## Scenario, Stage & Wave

| Term | Definition | Example | Section |
|------|------------|---------|---------|
| **Scenario** | A named, authored playable mission. Owns screen/corridor composition, wave definitions per stage, completion requirements, and reward tables. | `"Magma Caverns"`, `"The Frozen Pass"` | [TDD_Scenario-Builder § Scenario Definition](TechnicalDesign/TDD_Scenario-Builder#scenario-definition) |
| **Stage** | An explicit integer representing difficulty/progression tier. Each scenario belongs to a stage. Player advances stage by completing scenarios. `stage_unlock` on screens = player needs Stage ≥ N to pass. | Stage 1 (easy), Stage 5 (hard). Same scenario can be played at Stage 3 or Stage 5. | [TDD_Scenario-Builder § Stage Progression](TechnicalDesign/TDD_Scenario-Builder#stage-progression) |
| **Wave** | A single enemy spawn group for a given scenario+stage. AI Director composes the wave dynamically from budget, roster, and counter-pick logic. Wave progress persists across screen transitions within the scenario. | Wave 1: vanguard + line, Wave 2: boss spawn | [TDD_Scenario-Builder § Wave Definitions](TechnicalDesign/TDD_Scenario-Builder#wave-definitions) |
| **Completion requirement** | A composable condition for scenario completion. Types: `clear_all_waves`, `protect_target`, `survive_duration`, `kill_boss`. All requirements must be met to complete. | `{type: "protect_target", target_id: 42}` | [TDD_Scenario-Builder § Completion Requirements](TechnicalDesign/TDD_Scenario-Builder#completion-requirements) |

## Entity & Instance

| Term | Definition | Section |
|------|------------|---------|
| **Entity** | Any game object — tower, enemy, projectile, trap, waypoint, gate, etc. | [TDD_Entity-Instance-System § Architecture Overview](TechnicalDesign/TDD_Entity-Instance-System#architecture-overview) |
| **Entity class** | Hierarchy: `stationary` (tower, trap, structure), `mobile` (vehicle, beast, projectile), `organic` (hero, adventurer, soldier, enemy), `composite` (convoy, wave). | [TDD_Entity-Instance-System § Entity Autonomy & Override Model](TechnicalDesign/TDD_Entity-Instance-System#entity-autonomy--override-model) |
| **Entity definition** | The template/config for an entity type: base stats, attribute map, behavior defaults. Lives in `entity_defs` table. | [TDD_Entity-Instance-System § Entity Definitions](TechnicalDesign/TDD_Entity-Instance-System#entity-definitions) |
| **Entity instance** | A specific deployed entity with a position (`world_tile_x`, `world_tile_y`), current HP, owner, state. Lives in `entity_instances` table. | [TDD_Entity-Instance-System § Layer 2: Instance Registry](TechnicalDesign/TDD_Entity-Instance-System#layer-2-instance-registry) |
| **Modifier** | A temporary or permanent stat adjustment applied to an entity instance. Composable (multiply → add → replace order). Per-stack expiry. | [TDD_Entity-Instance-System § Modifier Definitions](TechnicalDesign/TDD_Entity-Instance-System#modifier-definitions) |
| **Convoy** | A group of enemies with 4 roles: Vanguard (front tank), Line (mid damage), Rear (siege/healer), Flankers (fast side-path). | [TDD_AI-Director § Convoy Composition](TechnicalDesign/TDD_AI-Director#convoy-composition) |

## Persistence & State

| Term | Definition | Section |
|------|------------|---------|
| **Auto-save** | JSONC file written on scenario/screen transitions. Contains player-deployed entities, progression flags, inventory, modifiers. | [TDD_Map-World § Auto-Save Triggers](TechnicalDesign/TDD_Map-World#auto-save-triggers) |
| **GM Config** | Master parameter registry in SQLite3 key-value table. All tunable game parameters. | [TDD_GM-Config § Override System](TechnicalDesign/TDD_GM-Config#override-system) |
| **Placed entity** | An entity authored in the editor and stored in `placed_entities` on a screen instance (static). Contrast with runtime-spawned entities. | [TDD_Map-World § Instance vs Template](TechnicalDesign/TDD_Map-World#instance-vs-template) |
| **Scene** | NOT a gameplay term. Refers exclusively to the graphics/engine layer (scene graph, render pipeline, scene-load boundary between isometric village and side-scroll corridors). | [TDD_Scenario-Builder § What "Scene" Is Not](TechnicalDesign/TDD_Scenario-Builder#what-scene-is-not) |

## Constructs, Material & Rune

| Term | Definition | Example | Section |
|------|------------|---------|---------|
| **Golem** | The umbrella term for **all** 魔石-powered autonomous constructs — bots, drones, and mobile machines (catapults, ballistas, trebuchets, tanks, carts, trains). A 魔石 core *is* the animating principle: machines move because they are animated as golems. Craftsmanship identity comes from the crafting specialist's signature material. | Catapult, Shield-bot, Heavy Mecha Golem | [Bots & Drones](GameDesign/GDD_Gameplay.Bots-Drones) |
| **魔石 (maseki)** | The universal power source and animating fuel for all autonomous constructs, staff tower augments, and golem bodies. **Distinct from 刻印石** — 魔石 is the fuel; runes are not fuel. | "魔石 core capacity", "5 魔石/lv" | [Combat Mechanics § Resource Gathering](GameDesign/GDD_Combat-Mechanics#resource-gathering) |
| **刻印石 (kokuinshi)** | Rune-stones — engraved sigil media for enchantment/runecraft (damage, slow, silence zones, sigil networks). **NOT the same as 魔石**: runes inscribe effects; 魔石 powers constructs. | Rune-etched gem settings, battlefield sigils | [GDD § Enchanter / Runemaster idea](GameDesign/GDD_Ideas-and-Todo#suggestion-2-enchanter--runemaster) |
| **錬金術 (renkinjutsu)** | "Alchemy" — ニア's discipline. Includes stone-golem animation: alchemical 魔石 reagents animate worked stone. ニア is the 錬金術師. | ニア's Stone Golem Frame | [Nia Skill Tree § Alchemical Golems](GameDesign/GDD_Skill_Trees.Characters.Nia) |
| **魔銀 (magin)** | "Mythril" — magic silver; ゲママ's signature forge-metal golem material. | ゲママ's 魔銀 Golem | [Gemama Skill Tree § 魔銀 Golem](GameDesign/GDD_Skill_Trees.Characters.Gemama) |
| **Fairy blessing** | フィーム's "final touch" on golem craftsmanship — a blessing that makes a *special* golem personal, willful, and life-like instead of a mindless robot-machine that only does what it is told. Only special/companion-class bots and drones are blessed. | Recon Drone, companion-class bots | [Helper Bots § Companion Bots](GameDesign/GDD_Gameplay.Helper-Bots#companion-bots-fairy--maids--exactly-one-kind-each) |

### Golem Craftsmanship Ownership

| Golem material | Crafting specialist | Tree branch |
|---|---|---|
| **Mecha** (brass/steel clockwork) | バニラ (Engineer) | [Autonomous Machinery](GameDesign/GDD_Skill_Trees.Characters.Bunnira#tree-overview) |
| **Stone** (alchemical / 錬金術) | ニア (Alchemist) | [Alchemical Golems](GameDesign/GDD_Skill_Trees.Characters.Nia#tree-overview) |
| **Tree** (living wood) | リラ (Architect) | [Fortifications](GameDesign/GDD_Skill_Trees.Characters.Lila#tree-overview) |
| **魔銀** (mythril) | ゲママ (Blacksmith) | [Armor](GameDesign/GDD_Skill_Trees.Characters.Gemama#tree-overview) |

> フィーム crafts nothing — she is the **fairy blessing**: the final touch that gives special golems personality and will. Blessing is orthogonal to material; it applies to companion-class constructs regardless of who forged them.

## Services & RPCs

| Term | Definition | Section |
|------|------------|---------|
| **Coordinate Service** | Transforms between world and screen-local coordinates. RPCs: WorldToScreen, ScreenToWorld, WorldRectToScreens, GetScreenBounds, GetAdjacentScreens. | [TDD_Map-World § Coordinate Service](TechnicalDesign/TDD_Map-World#coordinate-service) |
| **Entity Service** | Entity lifecycle: CreateEntity, DestroyEntity, PlaceTower, GetEntityInfo, etc. | [TDD_Agent-Action-Architecture § EntityService](TechnicalDesign/TDD_Agent-Action-Architecture#entityservice) |
| **Config Service** | Read/write GM Config parameters at runtime. Supports AI agent tuning. | [TDD_Agent-Action-Architecture § ConfigService](TechnicalDesign/TDD_Agent-Action-Architecture#configservice) |
| **AI Director** | Off-screen system that composes enemy waves using budget-based algorithm with counter-pick logic and dynamic escalation. | [TDD_AI-Director § AI Director](TechnicalDesign/TDD_AI-Director#ai-director) |

## Appendix: Obsolete Terms

The following terms appeared in earlier drafts and are **deprecated**. Do not use in new writing:

| Obsolete | Replacement | Reason | Section |
|----------|-------------|--------|---------|
| `tile_x`, `tile_y` (bare) | `world_tile_x`, `world_tile_y` or `local_tile_x`, `local_tile_y` | Ambiguous — could mean either world or local | |
| `range` (bare) | `radius_tiles`, `attack_range_tiles`, `vision_range_tiles` | No unit encoded | |
| `min_x`, `max_x`, `min_y`, `max_y` | `min_world_tile_x`, `max_world_tile_x`, `min_world_tile_y`, `max_world_tile_y` | Ambiguous coordinate system | |
| `scene` (gameplay context) | `screen transition` / `scenario transition` | Collides with graphics engine term | |
| `stage` (plain English "phase") | `scenario` / `gameplay phase` / `encounter` | Collides with technical Stage tier | |
| `is_damageable` | `tile_class = 'destructible'` | Replaced by discriminated tile_class | |
