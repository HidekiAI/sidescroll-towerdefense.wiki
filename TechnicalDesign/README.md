# Technical Design Documents

This directory contains the Technical Design Documents (TDDs) for SSTD.

## Tools

- [`generate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate.sh) — Generates SQL templates for new skill trees
- [`validate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/validate.sh) — Validates SQL syntax and checks for errors

## Index

| # | Document | Covers |
|---|---|---|
| 1 | [`TDD_Skill-Dependency-Graph`](TDD_Skill-Dependency-Graph) | Main schema, algorithm, SP config, rank config |
| 2 | [`TDD_Skill-Designer-Guide`](TDD_Skill-Designer-Guide) | Workflow for adding new skills |
| 3 | [`TDD_Skill-Designer-Templating`](TDD_Skill-Designer-Templating) | Evolution roadmap, CLI → TUI → Web |
| 4 | [`TDD_GM-Config`](TDD_GM-Config) | Master index, override system, per-system links |
| 5 | [`TDD_Localization-System`](TDD_Localization-System) | Multi-language text, ID conventions |
| 6 | [`TDD_ExP-System`](TDD_ExP-System) | Experience distribution, GM config |
| 7 | [`TDD_Tower-Stats`](TDD_Tower-Stats) | Base stats, upgrade axes, per-tower modifiers |
| 8 | [`TDD_Teleporter-Network`](TDD_Teleporter-Network) | Cost formula, range/load/aperture tiers |
| 9 | [`TDD_Transport-Infrastructure`](TDD_Transport-Infrastructure) | Hauler tiers, fuel economy, roads/tracks |
| 10 | [`TDD_Combat-Elements`](TDD_Combat-Elements) | Element definitions, effectiveness, combos |
| 11 | [`TDD_Trap-System`](TDD_Trap-System) | Trap types, poison, thief detection |
| 12 | [`TDD_AI-Director`](TDD_AI-Director) | Wave composition, beast config |
| 13 | [`TDD_Multiplayer-Modes`](TDD_Multiplayer-Modes) | Agent architecture, hardcore, ascension |
| 14 | [`TDD_Training-Center`](TDD_Training-Center) | Support-bot leveling, guild hall |
| 15 | [`TDD_Waypoint-System`](TDD_Waypoint-System) | Tile constraints, guard radius |
| 16 | [`TDD_Tile-Deduplication`](TDD_Tile-Deduplication) | Duplicate-tile detection, grayscale scan, A3 + deep prune tiers |
| 17 | [`TDD_GPUI-View`](TDD_GPUI-View) | (#268) SSTD View architecture v3: Godot-free GPUI renderer, world.zip TileSets, custom camera and input |
| 18 | [`TDD_SSTD-Framework-Prototypes`](TDD_SSTD-Framework-Prototypes) | (#268) Step-by-step P0-P5 prototypes for the proprietary side-scroller framework, one DrawList for TileSets + parallax |
| 19 | [`Prototype-Journal`](Prototype-Journal) | Living version-pinned log of prototype runs, test results, successes and failures across GPUI upgrades |

## Design Principles

- **Data-driven**: All in SQLite tables, no hardcoded numbers
- **Natural keys**: Reference by `key` not numeric `id`
- **Subquery pattern**: `(SELECT id FROM ... WHERE key = 'name')`
- **Override system**: Presets layer on top without altering originals
- **Factory defaults**: `default_value` column for one-click reset
- **Per-instance modifiers**: Multipliers/buffs instead of cloning configs

## Related

See `GameDesign/` directory for character skill trees and GDDs.