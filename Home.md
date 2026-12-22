> **Side-Scrolling Tower Defense (SSTD)** — a genre-blending strategy game that marries isometric village management with side-scrolling, multi-tiered tactical combat.

## Wiki Index

- **[TODO](TODO)** — Open items, design decisions, and task tracker
- **[Terminology](Terminology)** — Canonical glossary spanning both GDD and TDD docs: coordinate/spatial terms, tile class, entity hierarchy, scenario/stage/wave, field naming rules, deprecated terms

### Game Design

| Page | Description |
|------|-------------|
| [Executive Summary](GDD_Executive-Summary) | Core pillars & genre overview |
| [World Layout](GDD_World-Layout) | Village hub (isometric), mine corridors (side-scroll), zone progression, **minimap overlay**, Blueprint 1 ASCII layout |
| [Character Roster](GDD_Character-Roster) | Support specialists, supporting cast, character art |
| [RPG Attribute Engine](GDD_RPG-Attribute-Engine) | Stats matrix, leveling, Inverted Global ExP Pool |
| [Skill Trees](GDD_Skill_Trees.General) | SP system, respec tax, class evolution, Maou lineage + Blueprint 3 ASCII layout |
| [Character Skill Trees](GDD_Skill_Trees.Characters) | Index of all 8 skill trees with cross-entity dependency map |
| — [ニア (Alchemist)](GDD_Skill_Trees.Characters.Nia) | Potions, Powders, Toxins — healing, explosives, chemical warfare |
| — [バニラ (Engineer)](GDD_Skill_Trees.Characters.Bunnira) | Clockwork, Lightning, Autonomous Machinery — mobility, energy, mecha-golems |
| — [ゲママ (Blacksmith)](GDD_Skill_Trees.Characters.Gemama) | Fire Handling, Armor, Ballistics — forging, plating, siege weapons |
| — [リラ (Architect)](GDD_Skill_Trees.Characters.Lila) | Barriers, Fortifications, Deployment — shielding, structures, logistics |
| — [フィーム (Fairy)](GDD_Skill_Trees.Characters.Feemu) | Angel Axis / Devil Axis — protection or offense (mutually exclusive) |
| — [エララ (Head Maid)](GDD_Skill_Trees.Characters.Elara) | Logistics, Efficiency — workshop management, team coordination |
| — [セラフィナ (Battle Maid)](GDD_Skill_Trees.Characters.Serafina) | Perimeter CQC, Tactical Response — combat guard, alarms, traps |
| — [魔王 (Player)](GDD_Skill_Trees.Characters.Maou) | 4 tier-gated branches — personal combat, demon magic, calamity form |
| [Combat & Defense Mechanics](GDD_Combat-Mechanics) | Deterministic resolution, no RNG, damage formula, projectile types, buff/debuff stacking, edge cases + resource gathering, unit roles, enemy factions, Blueprint 2, open design questions |
| [Game Loop](GDD_Game-Loop) | Core structural flow, hardcore permadeath rules |
| [Gameplay Systems](GDD_Gameplay) | Towers, transport, tower reload, hazards, teleportation, multiplayer, economy — sub-page index |
| — [Towers](GDD_Gameplay.Towers) | Strictly defensive: never move, never advance. Drawn 2.5 tiles tall on a 1×1 footprint — drawn height is separate from collision |
| — [Transport](GDD_Gameplay.Transport) | 魔石 haul progression: tech tiers, hauler sub-tiers, capacity, fuel economy, road/track tiers |
| — [Tower Reload](GDD_Gameplay.TowerReload) | Gauge-bar mechanic: towers fire until the gauge empties, then a hauler/cart/train must refill the 魔石 container |
| — [Hazards](GDD_Gameplay.Hazards) | Enemy hazards incl. sappers, which target infrastructure over units and need a counter-strategy |
| — [Teleportation](GDD_Gameplay.Teleportation) | Player-placed teleporter pads linking screens, with the teleporter cost model |
| — [Multiplayer](GDD_Gameplay.Multiplayer) | Single-player baseline (1 corridor, linear progression) and the multiplayer modes layered on top |
| — [Enemies](GDD_Gameplay.Enemies) | Wave system: wave timer and forecast, wave composition |
| — [Economy](GDD_Gameplay.Economy) | Mining and processing: refinery buffer as the throughput bottleneck, plus mining-model tech progression |
| [Bots & Drones](GDD_Gameplay.Bots-Drones) | Umbrella taxonomy for all manufactured constructs (drones, haulers, mobile weapons, companion bots) |
| — [Helper Bots](GDD_Gameplay.Helper-Bots) | Repairers/healers/haulers as bots, luck-bots (エララ/セラフィナ), refuel cycle, bot budget economy |
| [Progression & Gacha](GDD_Progression-Gacha) | Reward system, difficulty scaling, dynamic escalation |
| [Story](GDD_Story) | Premise, narrative integration of mechanics |
| [魔王 Progression](GDD_Maou-Progression) | Dimensional Item Box, 鑑定 Appraisal system |
| [Art Direction](GDD_Art-Direction) | Steampunk-nature blend, Timberborn reference, リラ's dark elf aesthetic, biome palette |
| [Gemama Enchant](GDD_Gemama-Enchant) | Enchant-drone proxy aura mechanic, stacking damage buff, strategic positioning |
| [Support-Bot Repair](GDD_Repair-Bots) | Repair formula, config keys, constant formula vs optional TypeScript script (Phase 5+) |
| [Appendix](GDD_Appendix) | Image asset index tables |
| [AI Content Workflows](GDD_AI-Content-Workflows) | Text instructs LLM agents to generate tilesets then maps via OpenRouter: designer workflows, editorial guardrails, approval gate, provenance |
| [Simulator HUD — WASD Hint & Health Indicator](GDD_Simulator-HUD) | UI readouts for prototype usability: "Use WASD to move avatar" hint and placeholder "HP 100" health indicator in the Simulator tab |
| [Ideas & Todo](GDD_Ideas-and-Todo) | Working backlog: pending ideas, design decisions, open questions tracked outside issues |

### Technical Design

| Page | Description |
|------|-------------|
| [GM Config](TDD_GM-Config) | Master parameter registry: inventory, ExP, towers, mines, beasts, difficulty, respec, gacha, ascension (SQLite3 schema) |
| [Entity Instance System](TDD_Entity-Instance-System) | Config templates → modifier system → per-instance resolution: entity defs, modifier defs, instance registry, per-stack expiry, composition order, runtime update model (needsRefresh/nextTurn/needsAttention), entity limits, auto-save persistence |
| [Entity Instance Overrides (discussion)](Discussion_Entity-Instance-Overrides) | Open design discussion (2026-07-18): how to handle scenario-specific per-instance tweaks |
| [Parallax Restack (decision record)](TDD_Parallax-Restack-2026-09-30) | Decision record (2026-09-30): why #68 restacks on the official 2D Parallax tutorial, why art is self-generated rather than sourced, and the two defects a GREEN probe could not see |
| [Godot 4 Learnings](Godot4-Learnings) | Engineering ledger of measured Godot 4 behaviour: nested-Control anchors, `layout_mode` sizing nothing, TabContainer hiding an unselected child, `await` in `_notification()`, `auto_accept_quit`, headless having no renderer, `project.godot` drift, ZIPPacker 4.7 directory entries, GDScript parse pitfalls, and what the Godot MCP bridge actually does |
| [Localization System](TDD_Localization-System) | Multi-language text pipeline: config tooltips, help screens, hover-text, UI, dialogue (SQLite3 + locale fallback) |
| [Skill Designer Templating](TDD_Skill-Designer-Templating) | Evolution from CLI → TUI → Web UI for 5-minute skill creation; interactive templates, validation, export |
| [Skill Designer Guide](TDD_Skill-Designer-Guide) | Step-by-step guide for adding new skill nodes, branches, and dependencies; complete workflow from SQL inserts to runtime effects |
| [Skill Dependency Graph](TDD_Skill-Dependency-Graph) | Unified SQLite3 schema, dependency resolver algorithm, cross-entity prerequisite engine, support staff rank/title milestone system, UI traceable-chain tooltip; cross-entity dependency map |
| [Waypoint System](TDD_Waypoint-System) | Tile constraint, invisible-waypoint paired entity, guard radius loop, waypoint SQL schema |
| [Teleporter Network](TDD_Teleporter-Network) | Cost formula, range/load/aperture tiers, network topology (bidirectional/unidirectional/bridge/endpoint), bridge routing, hybrid loops, spaghetti prevention |
| [Transport Infrastructure](TDD_Transport-Infrastructure) | Tech tiers, hauler sub-tiers, fuel economy table, road/track tiers, combined speed formula, refueling stations, stranded recovery |
| [ExP System](TDD_ExP-System) | 3-tier distribution (radius/group/clan), entity type leveling rules (organic/autonomous/beast), banking rules, distribution templates |
| [Tower Stats](TDD_Tower-Stats) | 11-stat table with defaults, upgrade axes per level, 3-range constraint, state machine (active/disabled/repaired/captured), shield mechanics, repair formulas |
| [Web-Spider Ballista](TDD_Web-Spider-Ballista) | Design spec: a `tower`-class entity that is a giant spider and spits web (freeze / clog), not bolts |
| [LuckBot Companion](TDD_LuckBot) | `sstd-core/src/luckbot.rs` — luck stat, aura radius, crit-chance and weighted-rarity tuning, seeded rolls |
| [Luck Gear](TDD_Luck-Gear) | `sstd-core/src/items.rs` — Ring of Luck: drop-luck bonus and a crit-deflect roll, both enemies can wear it |
| [Death / Revive System](TDD_Death-Revive-System) | `sstd-core/src/resurrection.rs` — pure revive resolution over `PlayerProfile + ReviveConfig`; permanent death is the only hard failure, no negative levels |
| [Combat Elements](TDD_Combat-Elements) | 12-element definitions, effectiveness table, 7 multi-element combos, conversion cost formula, element tier system (Lv1–Lv9), extension mechanics |
| [Trap System](TDD_Trap-System) | 5 trap types with capacities, poison multiplier (2^N), thief detection algorithm, enemy trap rules, refuel/replenish costs |
| [AI Director](TDD_AI-Director) | Budget-based wave composition, convoy role allocation, speed formula, counter-pick logic, dynamic escalation, roster gating |
| [Agent-Action Architecture](TDD_Agent-Action-Architecture) | 8 gRPC service-aligned action system: EntityService, BehaviorService, PerceptionService, MetaService, ConfigService, CameraService, EditorService, AdminService; transport-agnostic; MCP-like scoped skills; editor chat workflows; Q8–Q15 |
| [Training Center](TDD_Training-Center) | Support-bot level formulas, parallel training, guild hall 冒険者 integration, revive mechanics per rarity |
| [Multiplayer Modes & Agent Architecture](TDD_Multiplayer-Modes) | Agent-Action gRPC architecture, protobuf service definition, transport layer (TCP/Unix socket/loopback/pipe), HumanAgent client, AIAgent, ML training sandbox, self-play, curriculum learning; PvP/PvE/co-op map configurations |
| [Enum & Lookup Tables](TDD_Enum-Tables) | All enum/lookup tables: ownership_types, entity_state_types, config_domains, modifier_categories, modifier_operations, modifier_sources, entity_classes, entity_types, prereq_types, link_types, value_types |
| [Village Structure](TDD_Map-Village) | Isometric free-scroll village hub: 6 placeable structures, Edgeways → corridors, no tile grid, scene-load transition to side-scroll zones |
| [Corridor & Screen Structure](TDD_Map-World) | Side-scroll corridor chains: screen templates, tile grid (60×33), slopes (30° standard), Edgeway stitching, junction/fork tiles, teleporter network, loading pipeline, spatial query RPCs for AI agents |
| [Map Screen Editor](TDD_Map-Screen-Editor) | Stamp engine: stamping a large reference image as a deduped 32×32 brush, why a 1088px stamp froze the editor, and the performance guarantees that fixed it |
| [Tile Grid & Terrain](TDD_Tiles) | Atomic tile unit: grid dimensions (60×33, 32×32 px), coordinate system, TerrainTile schema, tile classes, terrain/surface/hazard/zone types, elevation, edgeway tiles, stitching constraints, spatial queries |
| [Terrain Type Hierarchy](TDD_Terrain-Type-Hierarchy) | air/ground inheritance model for terrain types (#65, design): parent_type field, parent-chain merge, root protection, cyclic/invalid-parent validation, inheritance-aware editor UI |
| [Tile Sub-Tile Resolution](TDD_Tile-Sub-Tile-Resolution) | Sub-tile footprints (full/half-width/half-height/quarter), collision mask map (4-bit per tile), surface resolution, sub-tile schema |
| [Collision Map Tooling](TDD_Collision-Map-Tooling) | Editor tooling (#63): bulk re-detect collision masks from tile art, direct quadrant paint, smart-brush auto-detect |
| [Tile Data Structures](TDD_Tile-Data-Structures) | Why three representations (authoring/export/runtime) exist; data flow through the pipeline; sub-tile system rationale — with embedded class diagram |
| [SpriteSet](TDD_SpriteSet) | Entity visual definition: wraps Godot SpriteFrames, anim frames, footprint (width/height_tiles), stats metadata, native-first rendered pipeline |
| [SpriteSet Data Structures](TDD_SpriteSet-Data-Structures) | Why SpriteSet wraps SpriteFrames; no sub-tile stitching rationale; timeline optimization — with embedded class diagram |
| [Map Hierarchy](TDD_Map-Hierarchy) | Why the world is partitioned into Village/Corridor/Screen/Tile; Edgeway as bridge; teleporter network — with embedded class diagram |
| [Parallax Background](TDD_Parallax-Background) | **Partly superseded by Parallax and Scrolling** (rendering, data, config). Still current: layer model, holes, art generator. Original scope: depth-layered two-axis backdrop scroll (no scanline): 5-layer stack (Sky/HighClouds/LowClouds/Hills/Forest) + foreground plane with per-axis factors, `Parallax2D` node contract per the official 2D Parallax tutorial, self-generated art via `tools/gen-backdrop`, corridor-biome backdrop stack schema, holes as alpha cutouts, validation checklist |
| [Parallax and Scrolling](TDD_Parallax-Scrolling) | Owned parallax function (anchor registration, edge fills, zoom) shared by editor and game through one `WorldView` scene; replaces `Parallax2D`; camera rules; `stack.json` + world `backdrop.json`; sub-pages Evaluation, Math, Data, Verification |
| [Parallax and Scrolling post-mortem](PostMortem_Parallax-Scrolling-2026-10-09) | Living record (2026-10-09) of the redesign run: findings, work log, page changes, critic scores, open items |
| [Parallax Signed Depth](TDD_Parallax-Depth) | Why rates are derived rather than authored (field now named `parallax_depth`; the page's `z_depth` is its old name): signed `z_depth` with `scroll_scale.x = 1 / (1 + z_depth)`, zero = play plane, positive = further/slower, negative = nearer/faster, `vertical_damping` for the y axis, the tagged object `{ "kind": "infinite" }` as the representation a body at infinity needs, lossless migration of all twelve current rates, and why `z_depth` rather than `depth` |
| [OpenRouter Gateway](TDD_OpenRouter-Gateway) | gRPC AuthoringService (#69) for agent-driven content generation: OpenRouter Image API client, token-thrift Rust validation, openrouter.* config domain (pop 007), approval gate, generation_log |
| [gRPC Service Index](TDD_gRPC-Service-Index) | **Living** inventory (+ purpose of each service): implemented (1 proto, 1 service, 2 RPCs) vs designed (12 services, ~113 RPCs); 3-layer model (contract > gRPC > protobuf); consolidated proto-file plan; phased rollout order |
| [Scenario Builder](TDD_Scenario-Builder) | Scenario/stage/wave definitions, completion requirements, stage progression, replay at higher difficulty tiers |
| [Schema Versioning](TDD_Schema-Versioning) | Schema version tracking (SemVer), SHA256 checksums of table structure, structural diffing between database files |
| [Physics System](TDD_Physics) | Kinematic movement, projectile arcs (parabolic), terrain-affected physics, collision, gravity |
| [Rust Model Migration](TDD_Model-Migration-Rust) | (#149) Move Physics and Terrain characteristics into the Rust CCMV Model; GDScript DAO transform seam, bridge now / gRPC later, ART -> DATA -> Rust path, config validation, phased falsifiable steps |
| [World Editor](TDD_World-Editor) | Godot 4 + Rust GDExtension: terrain tile editor, entity def editor, map editor, entity placement, simulator |
| [GPUI View (v3)](TDD_GPUI-View) | (#268) Godot-free Rust View architecture: GPUI `paint_image` tile/parallax rendering from `world.zip` + proprietary `.tileset.json`, custom camera and input over `sstd-core`, phased port and retirement gates |
| [SSTD Framework Prototypes](TDD_SSTD-Framework-Prototypes) | (#268) Step-by-step proprietary side-scroller framework prototypes P0-P5: one DrawList and one projection for TileSets and parallax, with falsifiable gates |
| [Prototype Journal](Prototype-Journal) | Living version-pinned log of every P0-P5 prototype run, test result, success and failure, for GPUI upgrade comparison |
| [Saved World Format](TDD_Saved-World) | Self-contained World Archive `.zip` (manifest + screens + world-shared tile bank) + shared Screen JSON schema, world.json pointer, terrain/entity override semantics, Rust validation contract, cross-editor compatibility |
| [World Archive](TDD_World-Archive) | The `.zip` package format itself (#43): four-level vocabulary, override-delta write rules, Rust validation contract |
| [Def Overrides](TDD_Def-Overrides) | Entity/terrain definitions in the world archive as prototype-based partial patches (#67): merge semantics, Rust override types, composition order with the terrain hierarchy |
| [Engineering Audit](Engineering-Audit) | Over-engineering audit ledger (#73): ranked findings (biggest cut first), delta-check greps so future sessions never re-audit the tree |
| [Repair System](TDD_Repair-System) | Repair formula spec (linear/logarithmic), Rust API, edge cases, populate_002 template |
| [gRPC Architecture](TDD_gRPC-Architecture) | Three-context gRPC (Editor/Simulator/Game), CCMV (Config-Control-Model-View) architecture |
| [gRPC Editor Control](TDD_GRPC-Editor-Control) | Screenshot + tab-switch RPCs: headless all-tab capture, tonic channel bridge, EditorService proto |
| [Service Contract & EditorState](TDD_Service-Contract-And-EditorState) | Transport-agnostic headless editor API (#40): EditorService + ConfigService contract, shared EditorState model, CCMV, rollout plan |
| [Simulator Service Contract](TDD_Simulator-Service-Contract) | PLACEHOLDER: Simulator tab = pure gRPC client (50052); sim state/stepping Rust-only in sstd-headless, shared with batch/AI; Godot transport-face caveat; TBD sections |
| [Simulator Ground Layer & Avatar Walk](TDD_Simulator-Ground-Walk) | Ground layer rendering in Simulator from placed tiles; minimal kinematic avatar walk (gravity, ground snap, wall block), whole-tile is_walkable, bridge walk_step; 7x4 slope set (about 29.7 degrees) as an indivisible 7-column run of per-column `slope_up_*` keys drawn directly from the tile art with a per-pixel collision profile since #126, guarded by `test_slope_set.gd`; ref #122 |
| [Tile Art Pipeline](TDD_Tile-Art) | PNG storage, PixelCanvas, 3×3 tiled preview, hybrid external tool workflow, 32×32 migration |
| [Tile Art Pipeline — T2I Iconization](TDD_Tile-Art-Pipeline) | Draft: text-to-image workflow turning real-world reference photos into 32×32 pixel-art tile icons |
| [Tile Duplication Detection](TDD_Tile-Deduplication) | Two-tier prune pipeline: fast grayscale projection + A3 neighbour scan, plus an exhaustive deep pass |
| [Tile Reuse & Stamp Groups](TDD_Tile-Reuse-and-Stamp-Groups) | Reference-only stamp groupings: a 2×2 stamp is 4 tile IDs, not a 64×64 image; region-select→group tool still pending |
| [Terrain Paint Palette](TDD_Terrain-Paint-Palette) | Terrain type picker for collision paint: palette UI, paint both collision + type in one pass |
| [Remaining Items Planning](Planning_Remaining-Items) | Decisions pending: trap formula string, teleporter sync encoding, Python tooling scripts |
