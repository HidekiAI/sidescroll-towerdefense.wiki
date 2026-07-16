All numeric, mechanical, and progression parameters in SSTD are tweakable by the Game Master (GM) through an in-game config screen or a configuration file. This page documents every tunable constant and its default value.

> The config system is designed so the GM can adjust pacing, difficulty, and capacity curves without touching game code. Want a quick Level-10 cap campaign with tight inventory? Change  and . Prefer a degenerate infinite-hoarding sandbox? Crank the weight-per-slot curve. Everything below is a default — none of it is hard-coded.

### Factory Defaults and Reset Mechanism

Every config table includes a `default_value` column that stores the original factory default. This enables:

1. **Reset to Factory Defaults**: Players can restore all config values to original settings
2. **Safe Experimentation**: GMs can tweak values knowing they can always revert
3. **Preset Management**: Store multiple configuration presets

**Reset SQL**:
```sql
-- Reset all config values to factory defaults
UPDATE inventory SET value = default_value;
UPDATE exp SET value = default_value;
UPDATE sp SET value = default_value;
-- ... repeat for all config tables

-- Reset specific table
UPDATE towers SET value = default_value WHERE key LIKE 'range%';
```

**Initialization Pattern**: When inserting config values, set `default_value` equal to the initial `value`:
```sql
INSERT INTO inventory (key, value, default_value, descriptionID) VALUES
    ('startingSlots', '8', '8', 'inventory.startingSlots.desc');
```

---

## Inventory (Dimensional Item Box)

| Parameter | Default | Description |
|---|---|---|
| startingSlots | 8 | Base slot count at Level 1 |
| slotLevelThresholds | 5,10,15,20 | Levels at which slot count increases |
| slotIncrements | 1,2,3,4 | Slots granted at each threshold (index matches above) |
| baseWeightPerSlot | 10 | KG each slot can hold at Level 1 |
| weightMultiplierPerLevel | 2 | Multiplier applied to weight-per-slot per level (e.g. Level 2 = 20kg, Level 3 = 40kg, etc.) |
| bagWeightFull | 5 | KG a fully occupied bag weighs (nested as a slot in the parent bag) |
| bagWeightEmpty | 1 | KG an empty bag weighs |
| maxBagDepth | 3 | Maximum recursive bag depth (0 or an integer) |
| globalItemSearch | true | Whether a global item search UI is available |

---

## Experience & Leveling

| Parameter | Default | Description |
|---|---|---|
|  |  | ExP required to reach Level 1 from Level 0 |
|  |  | ExP required to reach Level 2 from Level 1 |
|  |  | Each level's ExP ceiling is multiplied by this factor over the previous |
|  |  | ExP awarded per tower/unit kill into the global pool |
|  |  | ExP awarded per scenario clear into the global pool |
|  |  | Maximum ExP buff multiplier (e.g. x10) |
|  |  | Hard level cap for all entities |
|  |  | 魔王-specific level cap (can differ from general cap) |
|  |  | Whether ExP distribution is manual (true) or automatic (false) |

---

| Parameter | Default | Description |
|---|---|---|
|  |  | Skill Points awarded per level-up |
|  |  | Fraction of SP forfeited on branch dissolution (25%) |
|  |  | Fraction of SP refunded (1 - taxRate) |
|  |  | Whether stat buffs from dissolved nodes are stripped on respec |

---

## Support Staff Ranks (Title Milestones)

Support staff rank thresholds are configurable per entity, allowing GMs to adjust how quickly artisans unlock advanced skill branches.

| Parameter | Default | Description |
|---|---|---|
|  |  | ゲママ's rank progression thresholds |
|  |  | ニア's rank thresholds |
|  |  | リラ's rank thresholds |
|  |  | バニラ's rank thresholds |
|  |  | フィーム's rank thresholds |
|  |  | エララ's rank thresholds |
|  |  | セラフィナ's rank thresholds |

### Schema

```sql
CREATE TABLE support_ranks_gm (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,           -- JSON array of rank objects
    default_value TEXT NOT NULL,   -- Default JSON value for reset
    descriptionID TEXT REFERENCES localization(id),
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Example Rows

```sql
INSERT INTO support_ranks_gm (key, value, default_value, descriptionID, updated_at) VALUES
    ('gemama', 
     '[{"rank":"blacksmith","level":1},{"rank":"master_blacksmith","level":20},{"rank":"grand_blacksmith","level":40}]',
     '[{"rank":"blacksmith","level":1},{"rank":"master_blacksmith","level":20},{"rank":"grand_blacksmith","level":40}]',
     'support_ranks.gemama.desc',
     CURRENT_TIMESTAMP);
```

**Note:** The `default_value` should be set to the same initial value as `value`. This allows resetting to factory defaults.

The JSON is parsed at game start to seed the runtime  table. Ranks are read-only during gameplay — a GM who changes thresholds mid-save must trigger a rank recalculation for the affected entity.

---

## Waypoints

| Parameter | Default | Description |
|---|---|---|
|  |  | Max distance between waypoints in slots (1 screen = 64 slots) |
|  |  | Upgrade thresholds (0 = unlimited) |
|  |  | 魔石 consumed per waypoint per maintenance cycle |
|  |  | Turns between maintenance cycles |

### Schema

```sql
CREATE TABLE waypoints (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    default_value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
);
```

---

## Towers

| Parameter | Default | Description |
|---|---|---|
|  |  | Base detection range (in game units) |
|  |  | Base engagement range (must be ≤ visibility) |
|  |  | Base mobile unit tether radius |
|  |  | Shots per second |
|  |  | Base hit points |
|  |  | Base shield HP (0 = no shield); separate from durability |
|  |  | Shield HP regenerated per second out of combat |
|  |  | Base ammo/fuel gauge size |
|  |  | 魔石 consumed per shot |
|  |  | Multiplier for poison tick, slow %, sleep duration, burn length |
|  |  | Flat damage reduction (0.0 = 0%); can be negative (vulnerability) |
|  |  | Default element type ID (0 = none) |
|  |  | Fraction of incoming damage absorbed by shield |
|  |  | Multiplier on base repair 魔石 cost |
|  |  | Multiplier on base repair time (per repairer) |
|  |  | Additional time multiplier per extra repairer beyond the first (1.0 = 2 repairers = 2× time) |
|  |  | Multiplier on element conversion cost |
|  |  | Firing rate reduction per extension mounted (0.2 = -20%) |
|  |  | Whether enemies can capture disabled player towers (overridable per difficulty) |
|  |  | Multiplier on multi-element combo bonus effects |
|  |  | Attack range slots gained per upgrade level |
|  |  | Visibility range slots gained per upgrade level |
|  |  | Guard radius slots gained per upgrade level |
|  |  | Shots/sec gained per upgrade level |
|  |  | HP gained per upgrade level |
|  |  | Shield gained per upgrade level |
|  |  | 魔石 gauge gained per upgrade level |
|  |  | 魔石 cost reduction per level (min 1) |
|  |  | Debuff multiplier gained per upgrade level |
|  |  | Protection gained per upgrade level (additive) |
|  |  | Repair cost reduction per level (fraction) |
|  |  | Repair time reduction per level (fraction) |

### Schema

```sql
CREATE TABLE towers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
```

---

## Mines & Resources

| Parameter | Default | Description |
|---|---|---|
|  |  | Base 魔石 capacity of a single mine node |
|  |  | Capacity multiplier per difficulty (hard has scarcer mines) |
|  |  | 魔石 extracted per miner per trip (affects depletion speed; shared mines deplete twice as fast with 2 miners) |
|  |  | Number of turns before an exhausted mine begins replenishing |
|  |  | Fraction of original capacity restored after recovery (0.10 = 10%) |
|  |  | Maximum times a mine can replenish before becoming permanently inert ( or an integer) |

### Schema

```sql
CREATE TABLE mines (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
```

---

## Beasts & 魔石

| Parameter | Default | Description |
|---|---|---|
|  |  | Fraction of predecessor stats/ExP transferred when a 魔石 is used to power a new beast |
|  |  | Beast movement speed while unhitched (relative to unit baseline) |
|  |  | Speed added to attached siege unit while the beast is hitched |
|  |  | Seconds between breath attacks (fire, wind blade, ice fang) |
|  |  | Maximum stamina; drains while hitched, recovers while unhitched |
|  |  | Stamina lost per second while hitched |
|  |  | Stamina recovered per second while unhitched |
|  |  | Probability that a killed 魔物 drops a 魔石 (1.0 = always) |

### Schema

```sql
CREATE TABLE beasts_gm (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
```

---

## Difficulty & Loot

| Parameter | Default | Description |
|---|---|---|
|  |  | Rare item drop rate on Easy |
|  |  | Super Rare drop rate on Easy |
|  |  | SSR drop rate on Easy |
|  |  | UR drop rate on Easy |
|  |  | Enemy HP multiplier on Easy |
|  |  | Enemy MP multiplier on Easy |
|  |  | Enemy SP multiplier on Easy |
|  |  | Whether enemies level up mid-path on Easy |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | |
|  |  | ExP a patrolling enemy gains per screen traversed toward the village |

---

## Hardcore Rules

| Parameter | Default | Description |
|---|---|---|
|  |  | Whether support specialist death triggers Game Over |
|  |  | Whether the 魔王 can revive after falling in battle |
|  |  | Whether saving is allowed during active combat |
|  |  | Whether failure reverts to last cleared overworld checkpoint |

---

## Gacha

| Parameter | Default | Description |
|---|---|---|
|  |  | Highest rarity tier present in the pool (, , , ) |
|  |  | Number of pulls without SSR/UR before pity forces a drop |
|  |  | Rarity forced by pity trigger |
|  |  | Whether real-money purchases are enabled |

---

## Class Ascension (魔王 Lineage)

| Parameter | Default | Description |
|---|---|---|
|  |  | Whether 魔王 level resets to 1 on class evolution |
|  |  | Ordered list of class tier names |
|  |  | Level cap before next ascension is available (index matches tiers) |

---

## Localization

Each config domain table references a  foreign key into the shared  table. See the [Localization System](TDD_Localization-System) page for the full schema, language-extensibility model, and usage across UI, help screens, hover-text, and dialogue.

---

## Domain-Specific TDDs

The following TDDs contain the full parameter tables for their respective domains. The GM Config mirrors the parameters listed in each TDD — this page serves as the master cross-reference:

| Domain | TDD | Config Prefixes |
|---|---|---|
| Teleporter Network | [TDD_Teleporter-Network](TDD_Teleporter-Network) |  |
| Transport & Infrastructure | [TDD_Transport-Infrastructure](TDD_Transport-Infrastructure) |  |
| ExP System | [TDD_ExP-System](TDD_ExP-System) |  |
| Tower Stats & Upgrades | [TDD_Tower-Stats](TDD_Tower-Stats) |  |
| Combat Elements & Combos | [TDD_Combat-Elements](TDD_Combat-Elements) | ,  |
| Trap System | [TDD_Trap-System](TDD_Trap-System) | ,  |
| AI Director | [TDD_AI-Director](TDD_AI-Director) |  |
| Training Center & Guild Hall | [TDD_Training-Center](TDD_Training-Center) | ,  |
| Multiplayer Modes | [TDD_Multiplayer-Modes](TDD_Multiplayer-Modes) | , ,  |

---

## Config Storage & Access

The GM Config lives in a **SQLite3** database () in the game's data directory. Each domain gets its own table, with rows per parameter:

### Schema Overview

```sql
-- Each config domain table references localization.id for its description.
-- See the Localization System page for the localization table schema.
CREATE TABLE inventory (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE exp (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE sp (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE respec (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE difficulty (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE hardcore (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE gacha (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE mines (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE towers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE ascension (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE teleporter_pads (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE teleporter_links (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE transport_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE transport_fuel (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE road_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE track_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE refueling_stations (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE trap_types (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE poison_multipler (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE ai_director (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE training_center (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE guild_hall (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE element_types (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE combos (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE exp_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
CREATE TABLE multiplayer_modes (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    default_value TEXT NOT NULL,
);
```

### Example Rows

```sql
-- Config values reference localization IDs (see Localization-System page)
-- Note: default_value is set equal to initial value for factory reset capability
INSERT INTO inventory (key, value, default_value, descriptionID) VALUES
    ('startingSlots', '8', '8', 'inventory.startingSlots.desc'),
    ('startingWeightPerSlot', '10', '10', 'inventory.startingWeightPerSlot.desc'),
    ('weightPerSlotLevelScale', '2.0', '2.0', 'inventory.weightPerSlotLevelScale.desc');

INSERT INTO respec (key, value, default_value, descriptionID) VALUES
    ('taxRate', '0.25', '0.25', 'respec.taxRate.desc'),
    ('buffSanitization', 'true', 'true', 'respec.buffSanitization.desc');

INSERT INTO ascension (key, value, default_value, descriptionID) VALUES
    ('tierLevelCaps', '10,20,35,50,75,100,150,200,999', '10,20,35,50,75,100,150,200,999', 'ascension.tierLevelCaps.desc'),
    ('tiers', '悪魔族デーモン,下位悪魔レッサーデーモン,上位悪魔グレーターデーモン,上位悪魔騎士ディアブルシュバリエ,上位魔将アークデーモン,悪魔公デーモンロード,魔神マジン,悪魔王デヴィルロード,金属性悪魔族メタルデーモン', '悪魔族デーモン,下位悪魔レッサーデーモン,上位悪魔グレーターデーモン,上位悪魔騎士ディアブルシュバリエ,上位魔将アークデーモン,悪魔公デーモンロード,魔神マジン,悪魔王デヴィルロード,金属性悪魔族メタルデーモン', 'ascension.tiers.desc');
```

Joining against the  table at runtime resolves descriptions in the player's locale. See the [Localization System](TDD_Localization-System) page for the full schema, seed data examples, and locale fallback behavior.

### Access Methods

| Method | Description |
|---|---|
| **SQLite direct** | Query the DB directly with any SQLite client (). Useful for bulk edits or scripting. |
| **In-game Config Screen** | Available from the main menu or pause menu. Reads/writes the same SQLite DB. Values take effect immediately or on next save load depending on the parameter. |
| **Command Override** | In-game console commands for runtime tweaking (e.g. ). These write back to the DB. |
| **Config file import** | A YAML/JSON file () can be loaded as an overlay on top of the SQLite DB. Useful for sharing config presets between GMs. |

### Why SQLite?

- **Relational by nature** — the hierarchy () maps naturally to .
- **No parsing ambiguity** — types are explicit (INTEGER, REAL, TEXT, BOOLEAN stored as INTEGER 0/1).
- **Transactional** — batch edits are atomic; a crash mid-write doesn't corrupt half the config.
- **Tooling** — any GM with  installed can script complex cross-table changes ().
- **Runtime-safe** — the game can hold open a read-only connection while the GM edits via a write connection; no file-locking conflicts like with YAML/JSON.
- **Portable** — a single  file, no dependencies beyond the standard library (SQLite is built into most game engine stacks).
