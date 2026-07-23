# TODO

Open items tracked across the SSTD wiki. Each item has a status, priority, and link to its planning/design doc.

## How to use

- Pick an item, change status to `in_progress`, do the work, change to `done`
- Items are grouped by area, not by urgency — prioritize as you see fit

---

## This Session (2026-07-23)

| # | Item | Status | Doc |
|---|---|---|---|
| TS1 | Field naming audit: tile_x→world_x/local_tile_x, range→radius_tiles, etc. across 8 TDD files | `done` | [Terminology](Terminology) |
| TS2 | Fixed column ruler alignment in 3-way fork ASCII diagrams | `done` | TDD_Map-World |
| TS3 | Removed orphaned code fence trapping Screen Stitching heading | `done` | TDD_Map-World |
| TS4 | Added tile_class discriminator (standard/destructible) with CHECK constraint | `done` | TDD_Map-World |
| TS5 | Added Coordinate Service section (5 RPCs) | `done` | TDD_Map-World |
| TS6 | Edgeway tiles clarification (regular tiles, not portals) | `done` | TDD_Map-World |
| TS7 | Written full Scenario Builder (was placeholder): scenario_defs, wave_defs, completion requirements, stage progression, reward tables, unlock chaining | `done` | TDD_Scenario-Builder |
| TS8 | Created Terminology glossary at wiki root (global, spans GDD+TDD) | `done` | [Terminology](Terminology) |
| TS9 | GDD audit pass: fixed ambiguous "stage" → "scenario"/"gameplay", "path" → "corridor" across 5 GDD files | `done` | GDD_Executive-Summary, GDD_Defense-Mechanics, GDD_Game-Loop, GDD_World-Layout, GDD_Gameplay.Multiplayer |
| TS10 | ExP System reconciliation: reward table reference, stage multiplier, cleaned GM Config keys | `done` | TDD_ExP-System |
| TS11 | Moved Terminology from TechnicalDesign/ to wiki root | `done` | Home, Terminology |
| TS12 | Home page restructuring: Terminology as top-level global link, Scenario Builder no longer placeholder | `done` | Home |
| TS13 | Added Section column to Terminology tables pointing to dedicated doc headings | `done` | Terminology |
| TS14 | Created standalone TDD_Tiles page: grid, schema, terrain/surface/hazard/zone types, coordinates, constraints, spatial queries | `done` | TDD_Tiles |
| TS15 | Created GDD_Gemama-Enchant: Walk-By Enchantment aura mechanic, apprentice domain | `done` | GDD_Gemama-Enchant |
| TS16 | Created GDD_Apprentice-Repair: repair formula (linear/log), config keys, TypeScript script deferral (Phase 5+) | `done` | GDD_Apprentice-Repair |
| TS17 | Created TDD_Repair-System: Rust API, edge cases, populate_002 template | `done` | TDD_Repair-System |
| TS18 | Created TDD_gRPC-Architecture: three-context gRPC (Editor/Simulator/Game), CCMV constraint | `done` | TDD_gRPC-Architecture |
| TS19 | Created TDD_Tile-Art: PNG storage, PixelCanvas, 3×3 tiled preview, hybrid workflow, 64×64→32×32 migration | `done` | TDD_Tile-Art |
| TS20 | Updated tile grid defaults: 30×16→60×33, tile 64×64→32×32 across TDD_Tiles, TDD_Map-World, TDD_GM-Config | `done` | TDD_Tiles, TDD_Map-World, TDD_GM-Config |
| TS21 | Added Config Population Versioning rules to TDD_Schema-Versioning | `done` | TDD_Schema-Versioning |
| TS22 | Documented mouse_filter=IGNORE fix in entity/scene editors | `done` | editor/scenes/*.tscn |
| TS23 | Home page restructuring: added Gemama Enchant, Apprentice Repair, Repair System, gRPC Architecture, Tile Art Pipeline | `done` | Home |

---

## Design Decisions (Pending)

| # | Item | Status | Doc | Notes |
|---|---|---|---|---|
| D1 | `trap_detectionLevelFormula` — keep as formula string or validate at load? | `pending` | [Planning](TechnicalDesign/Planning_Remaining-Items#1-trap_detectionlevelformula) | Options A/D |
| D2 | `tp_apertureSyncCount` — split into two keys? | `pending` | [Planning](TechnicalDesign/Planning_Remaining-Items#2-tp_aperturesynccount) | Option B recommended |
| D3 | TDD_Skill Python → shell scripts? | `done` | [Planning](TechnicalDesign/Planning_Remaining-Items#3-tdd_skill-python-references) | Option C chosen, scripts in ~/tmp/sstd-tools/validators/ |
| D4 | Entity Instance Override System — modifier immutability vs scenario overrides | `open` | [Discussion](TechnicalDesign/Discussion_Entity-Instance-Overrides.md) | 3 options: A (allow overrides), B (immutable modifiers), C (hybrid presets) |
| D5 | Schema versioning + checksums | `done` | [TDD_Schema-Versioning](TechnicalDesign/TDD_Schema-Versioning) | SemVer + SHA256 of table structure |
| D6 | All TEXT columns → INTEGER FK to enum tables | `done` | [TDD_Enum-Tables](TechnicalDesign/TDD_Enum-Tables) | 11 new enum tables, eliminates typos |
| D7 | Ownership types: player.1/player.2/enemy/neutral | `done` | [TDD_Enum-Tables](TechnicalDesign/TDD_Enum-Tables#ownership-types) | FK to ownership_types table |
| D8 | Scenario stage numbering — explicit (designer sets) not auto-count | `done` | [TDD_Scenario-Builder](TechnicalDesign/TDD_Scenario-Builder) | S5: manual |
| D9 | Scenario rewards — base + scaling formula, not fixed table only | `done` | [TDD_Scenario-Builder](TechnicalDesign/TDD_Scenario-Builder#rewards) | S6: base_exp × stage/wave multipliers |
| D10 | Wave definition inheritance — cascade down to lower stage if not overridden | `done` | [TDD_Scenario-Builder](TechnicalDesign/TDD_Scenario-Builder#open-questions) | S7: cascade |
| D11 | Scene is not a gameplay term — use "screen transition" instead | `done` | [Terminology](Terminology#what-scene-is-not) | Eliminated from gameplay context |
| D14 | Three storage tiers: SQLite3 static, JSONC auto-save, memory transient | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#design-decisions) | Revised — entities persist |
| D15 | Auto-save on transitions, no manual saves | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#design-decisions) | Revised — no save-scumming, but world persists |
| D16 | needsRefresh visual dirty flag — on-screen only | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#runtime-update-model) | Decouples logic from rendering |
| D17 | nextTurn scheduling — entities skip when not their turn | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#runtime-update-model) | Off-screen delay ×4, far ×10 |
| D18 | needsAttention event-driven wakeup — resets nextTurn to NOW | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#runtime-update-model) | Events: damage, aggro, env, switch, gRPC |
| D19 | Entity caps: 500 world, 100 scenario, 30 screen, 50 player | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#runtime-update-model) | Hard caps for CPU budget |
| D20 | 30 entities/frame max, off-screen capped at 10 | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#runtime-update-model) | Remaining deferred to next frame |
| D21 | Entity FSMs use direct PerceptionHandle, not gRPC | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#entity-perception-dual-interface) | One engine impl, two callers — zero-cost for entities |
| D22 | Entity behaviors are TypeScript scripts (QuickJS), Rust calls per nextTurn | `done` | [Entity-Instance](TechnicalDesign/TDD_Entity-Instance-System#typescript-entity-scripts) | Scripts <1ms with profiler. Shared per entity_type. Deterministic, no I/O. |

---

## Schema & Data (Completed)

| # | Item | Status | Commit |
|---|---|---|---|
| S1 | Override table schema + presets (Easy/Hell/PvP) | `done` | `dceff37` |
| S2 | Gacha.Rarity enum table (`gacha_rarities`) | `done` | `dceff37` |
| S3 | Lineage tiers enum table (`lineage_tiers`) | `done` | `e4dcee5` |
| S4 | Languages enum table (`languages`) | `done` | `2b185a6` |
| S5 | Death penalties enum table (`death_penalties`) | `done` | `e483a39` |
| S6 | Tower 1-slot occupation rule documented | `done` | `dceff37` |
| S7 | Tower modifier system (multiply/add/replace) documented | `done` | `dceff37` |
| S8 | Zero CSV strings in config tables | `done` | `e483a39` |
| S9 | 11 new enum tables (ownership_types, entity_state_types, config_domains, etc.) | `done` | TDD_Enum-Tables |
| S10 | Schema versioning system (schema_version + schema_checksums) | `done` | TDD_Schema-Versioning |

---

## GM Config (Completed)

| # | Item | Status | Commit |
|---|---|---|---|
| G1 | Per-System Config Index with bidirectional GDD links | `done` | `dceff37` |
| G2 | AI Director beast-config parameters (10 keys) | `done` | `dceff37` |
| G3 | Multiplayer hardcore-config parameters (11 keys) | `done` | `dceff37` |
| G4 | Localization GM Config section (5 keys) | `done` | `dceff37` |
| G5 | Waypoint System GM Config section (8 keys) | `done` | `e483a39` |
| G6 | tileWidthInPixels / tileHeightInPixels config | `done` | `dceff37` |

---

## Tooling

| # | Item | Status | Notes |
|---|---|---|---|
| T1 | Shell validators drafted | `done` | In `~/tmp/sstd-tools/validators/` |
| T2 | Shell validators moved to wiki repo | `pending` | Move from ~/tmp to TechnicalDesign/tools/ |
| T3 | [`validate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/validate.sh) / [`generate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate.sh) updates | `pending` | Update existing scripts to use new shell validators |

---

## Discussion Order (Maps → Screens → Tiles)

Design discussions must cascade top-down through the spatial hierarchy. Do not go deeper until the level above is concrete and agreed upon.

| Step | Level | What to settle | Status |
|---|---|---|---|---|
| 1 | **Screens within Maps** | How screens compose a map — screen stitching, edge profiles, overworld-to-scenario mapping, teleporter bypass | `done` |
| 2 | **Screen (structure)** | Screen template schema, tile grid, edge profiles, biome, elevation, dimension constants in GM Config | `done` |
| 3 | **Tile / Slot** | Atomic unit — decide terminology (`tile` vs `slot`), terrain types, walkable/buildable flags, elevation data, surface modifiers | `done` |
| 4 | **Maps (global re-evaluation)** | After steps 1–3 are solid, re-evaluate the overall Map definition with complete bottom-up understanding | `done` |
| 5 | **Scenario / Stage / Scene** | Tie maps to combat zone — settle terminology (`scenario` vs `stage` vs `scene`), wave definitions, completion requirements, stage progression, corridor-to-encounter binding | `done` |
| 6 | **Cross-doc audit & glossary** | Field naming audit (tile_x→world_x, range→radius_tiles, etc.), terminology glossary, GDD audit pass, corridor rewrite, reward tables, ExP reconciliation | `done` |

Existing hierarchy reference: [TDD_Map-World → Corridor & Screen](TechnicalDesign/TDD_Map-World#hierarchy), [TDD_Map-Village](TechnicalDesign/TDD_Map-Village) — isometric village hub

---

## Future Work (Not Yet Started)

| # | Item | Status | Notes |
|---|---|---|---|
| F1 | Gacha rarity references in other tables (use `rarity_id` FK) | `pending` | Training Center uses rarity enum — verify FK |
| F2 | Skill dependency WHERE clause vs Rust fn — already resolved (SQL pseudocode) | `done` | Resolver is SQL-based, documented in TDD_Skill-Dependency-Graph |
| F3 | Teleporter variable values — already has defaults | `done` | All keys have defaults in GM Config table |
| F4 | **Wiki link rot** — pages in `TechnicalDesign/` and `GameDesign/` subdirectories redirect to Home. GitHub wiki may not render subdirectory pages. Fix: move all `.md` to wiki root or restructure wiki repo layout. Affects all cross-references. | `pending` | Investigate: does GitHub wiki flatten page names or support subdirectories? Current links using `(TechnicalDesign/Page)` format. |

---

## Open Design Discussions

| # | Topic | Status | Doc |
|---|-------|--------|-----|
| DD1 | Entity Instance Override System — modifier immutability vs scenario overrides | `open` | [Discussion](TechnicalDesign/Discussion_Entity-Instance-Overrides.md) |
| DD2 | SQLite3 integrity & AI Agent gRPC API | `open` | [Discussion](TechnicalDesign/Discussion_Entity-Instance-Overrides.md#topic-sqlite3-integrity--ai-agent-integration) |
| DD3 | Agent-Action Architecture — 8 gRPC services, perception, LoS, camera views, scoped skills | `open` | [TDD](TechnicalDesign/TDD_Agent-Action-Architecture.md) |
| DD4 | Map-World — Teleporter network, screen stitching, data lifecycle (revised) | `open` | [TDD](TechnicalDesign/TDD_Map-World.md) |
| DD5 | Entity Runtime Update Model — needsRefresh, nextTurn, needsAttention, limits | `open` | [TDD](TechnicalDesign/TDD_Entity-Instance-System) |
| DD6 | Scenario/Stage/Wave hierarchy, reward tables, stage progression | `done` | [TDD_Scenario-Builder](TechnicalDesign/TDD_Scenario-Builder) |

---

*Last updated: 2026-07-23 (session: GDD Gemama/Apprentice repair, TDD Repair System, gRPC architecture, CCMV, Tile Art pipeline, config population versioning, tile size update 64→32, mouse_filter fix)
