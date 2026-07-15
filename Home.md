> **Side-Scrolling Tower Defense (SSTD)** — a genre-blending strategy game that marries top-down/isometric base management with side-scrolling, multi-tiered tactical combat.

## Wiki Index

### Game Design

| Page | Description |
|------|-------------|
| [Executive Summary](GDD_Executive-Summary) | Core pillars & genre overview |
| [World Layout](GDD_World-Layout) | Village hub, overworld map, side-scrolling zones + Blueprint 1 ASCII layout |
| [Character Roster](GDD_Character-Roster) | Support specialists, supporting cast, character art |
| [RPG Attribute Engine](GDD_RPG-Attribute-Engine) | Stats matrix, leveling, Inverted Global ExP Pool |
| [Skill Trees](GDD_Skill_Trees.General) | SP system, respec tax, class evolution, Maou lineage + Blueprint 3 ASCII layout |
| [Character Skill Trees](GDD_Skill_Trees.Characters) | Index of all 8 skill trees with cross-entity dependency map |
| — [Nia (Alchemist)](GDD_Skill_Trees.Characters.Nia) | Potions, Powders, Toxins — healing, explosives, chemical warfare |
| — [Bunnira (Engineer)](GDD_Skill_Trees.Characters.Bunnira) | Clockwork, Lightning, Autonomous Machinery — mobility, energy, golems |
| — [Gemama (Blacksmith)](GDD_Skill_Trees.Characters.Gemama) | Fire Handling, Armor, Ballistics — forging, plating, siege weapons |
| — [Lila (Architect)](GDD_Skill_Trees.Characters.Lila) | Barriers, Fortifications, Deployment — shielding, structures, logistics |
| — [Fheem (Fairy)](GDD_Skill_Trees.Characters.Fheem) | Angel Axis / Devil Axis — protection or offense (mutually exclusive) |
| — [Elara (Head Maid)](GDD_Skill_Trees.Characters.Elara) | Logistics, Efficiency — workshop management, team coordination |
| — [Serafina (Battle Maid)](GDD_Skill_Trees.Characters.Serafina) | Perimeter CQC, Tactical Response — combat guard, alarms, traps |
| — [Maou (Player)](GDD_Skill_Trees.Characters.Maou) | 4 tier-gated branches — personal combat, demon magic, calamity form |
| [Defense Mechanics](GDD_Defense-Mechanics) | Towers, mobile units, traps, enemies, resources + Blueprint 2 ASCII layout |
| [Game Loop](GDD_Game-Loop) | Core structural flow, hardcore permadeath rules |
| [Gameplay Systems](GDD_Gameplay) | Towers, transport, tower reload, hazards, teleportation, multiplayer, economy — sub-page index |
| [Progression & Gacha](GDD_Progression-Gacha) | Reward system, difficulty scaling, dynamic escalation |
| [Story](GDD_Story) | Premise, narrative integration of mechanics |
| [Maou Progression](GDD_Maou-Progression) | Dimensional Item Box, Kantei Appraisal system |
| [Art Direction](GDD_Art-Direction) | Steampunk-nature blend, Timberborn reference, Lila's dark elf aesthetic, biome palette |
| [Appendix](GDD_Appendix) | Image asset index tables |

### Technical Design

| Page | Description |
|------|-------------|
| [GM Config](TDD_GM-Config) | Master parameter registry: inventory, ExP, towers, mines, beasts, difficulty, respec, gacha, ascension (SQLite3 schema) |
| [Localization System](TDD_Localization-System) | Multi-language text pipeline: config tooltips, help screens, hover-text, UI, dialogue (SQLite3 + locale fallback) |
| [Skill Dependency Graph](TDD_Skill-Dependency-Graph) | Unified SQLite3 schema, dependency resolver algorithm, cross-entity prerequisite engine, support staff rank/title milestone system, UI traceable-chain tooltip; cross-entity dependency map |
| [Waypoint System](TDD_Waypoint-System) | Slot constraint, invisible-waypoint paired entity, guard radius loop, waypoint SQL schema |
| [Teleporter Network](TDD_Teleporter-Network) | Cost formula, range/load/aperture tiers, network topology (bidirectional/unidirectional/bridge/endpoint), bridge routing, hybrid loops, spaghetti prevention |
| [Transport Infrastructure](TDD_Transport-Infrastructure) | Tech tiers, hauler sub-tiers, fuel economy table, road/track tiers, combined speed formula, refueling stations, stranded recovery |
| [ExP System](TDD_ExP-System) | 3-tier distribution (radius/group/clan), entity type leveling rules (organic/autonomous/beast), banking rules, distribution templates |
| [Tower Stats](TDD_Tower-Stats) | 11-stat table with defaults, upgrade axes per level, 3-range constraint, state machine (active/disabled/repaired/captured), shield mechanics, repair formulas |
| [Combat Elements](TDD_Combat-Elements) | 12-element definitions, effectiveness table, 7 multi-element combos, conversion cost formula, element tier system (Lv1–Lv9), extension mechanics |
| [Trap System](TDD_Trap-System) | 5 trap types with capacities, poison multiplier (2^N), thief detection algorithm, enemy trap rules, refuel/replenish costs |
| [AI Director](TDD_AI-Director) | Budget-based wave composition, convoy role allocation, speed formula, counter-pick logic, dynamic escalation, roster gating |
| [Training Center](TDD_Training-Center) | Apprentice level formulas, parallel training, guild hall boukensha integration, revive mechanics per rarity |
| [Multiplayer Modes & Agent Architecture](TDD_Multiplayer-Modes) | Agent-Action gRPC architecture, protobuf service definition, transport layer (TCP/Unix socket/loopback/pipe), HumanAgent client, AIAgent, ML training sandbox, self-play, curriculum learning; PvP/PvE/co-op map configurations |
