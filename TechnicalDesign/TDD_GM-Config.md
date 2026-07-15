All numeric, mechanical, and progression parameters in SSTD are tweakable by the Game Master (GM) through an in-game config screen or a configuration file. This page documents every tunable constant and its default value.

> The config system is designed so the GM can adjust pacing, difficulty, and capacity curves without touching game code. Want a quick Level-10 cap campaign with tight inventory? Change `maxLevel` and `inventory.startingSlots`. Prefer a degenerate infinite-hoarding sandbox? Crank the weight-per-slot curve. Everything below is a default — none of it is hard-coded.

---

## Inventory (Dimensional Item Box)

| Parameter | Default | Description |
|---|---|---|
| `inventory.startingSlots` | `8` | Base slot count at Level 1 |
| `inventory.slotLevelThresholds` | `[5, 10, 20, 40, 70]` | Levels at which slot count increases |
| `inventory.slotCountPerThreshold` | `[16, 24, 32, 48, 64]` | Slots granted at each threshold (index matches above) |
| `inventory.startingWeightPerSlot` | `10` | KG each slot can hold at Level 1 |
| `inventory.weightPerSlotLevelScale` | `2.0` | Multiplier applied to weight-per-slot per level (e.g. Level 2 = 20kg, Level 3 = 40kg, etc.) |
| `inventory.bagWeightWhenFull` | `1` | KG a fully occupied bag weighs (nested as a slot in the parent bag) |
| `inventory.bagWeightWhenEmpty` | `0.1` | KG an empty bag weighs |
| `inventory.maxNestingDepth` | `unlimited` | Maximum recursive bag depth (`unlimited` or an integer) |
| `inventory.globalSearchEnabled` | `false` | Whether a global item search UI is available |

---

## Experience & Leveling

| Parameter | Default | Description |
|---|---|---|
| `exp.baseExPToLevel1` | `100` | ExP required to reach Level 1 from Level 0 |
| `exp.baseExPToLevel2` | `300` | ExP required to reach Level 2 from Level 1 |
| `exp.geometricScaleFactor` | `1.5` | Each level's ExP ceiling is multiplied by this factor over the previous |
| `exp.globalPoolSharePerKill` | `1` | ExP awarded per tower/unit kill into the global pool |
| `exp.globalPoolSharePerClear` | `100` | ExP awarded per scenario clear into the global pool |
| `exp.buffMaxMultiplier` | `10` | Maximum ExP buff multiplier (e.g. x10) |
| `exp.maxLevel` | `999` | Hard level cap for all entities |
| `exp.maxLevelMaou` | `999` | Maou-specific level cap (can differ from general cap) |
| `exp.distributionManual` | `true` | Whether ExP distribution is manual (true) or automatic (false) |

---

| Parameter | Default | Description |
|---|---|---|
| `sp.perLevel` | `3` | Skill Points awarded per level-up |
| `respec.taxRate` | `0.25` | Fraction of SP forfeited on branch dissolution (25%) |
| `respec.refundRate` | `0.75` | Fraction of SP refunded (1 - taxRate) |
| `respec.buffSanitization` | `true` | Whether stat buffs from dissolved nodes are stripped on respec |

---

## Support Staff Ranks (Title Milestones)

Support staff rank thresholds are configurable per entity, allowing GMs to adjust how quickly artisans unlock advanced skill branches.

| Parameter | Default | Description |
|---|---|---|
| `support_ranks.gemama` | `[{"rank":"blacksmith","level":1},{"rank":"master_blacksmith","level":20},{"rank":"grand_blacksmith","level":40}]` | Gemama's rank progression thresholds |
| `support_ranks.nia` | `[{"rank":"alchemist","level":1},{"rank":"senior_alchemist","level":25},{"rank":"grand_alchemist","level":50}]` | Nia's rank thresholds |
| `support_ranks.lila` | `[{"rank":"architect","level":1},{"rank":"master_architect","level":20},{"rank":"grand_architect","level":50}]` | Lila's rank thresholds |
| `support_ranks.bunnira` | `[{"rank":"engineer","level":1},{"rank":"senior_engineer","level":25},{"rank":"chief_clockworker","level":50}]` | Bunnira's rank thresholds |
| `support_ranks.fheem` | `[{"rank":"fairy_spark","level":1},{"rank":"fairy_radiance","level":30},{"rank":"fairy_sovereign","level":60}]` | Fheem's rank thresholds |
| `support_ranks.elara` | `[{"rank":"maid","level":1},{"rank":"head_maid","level":25}]` | Elara's rank thresholds |
| `support_ranks.serafina` | `[{"rank":"maid_guard","level":1},{"rank":"blade_maid","level":30}]` | Serafina's rank thresholds |

### Schema

```sql
CREATE TABLE support_ranks_gm (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,           -- JSON array of rank objects
    descriptionID TEXT REFERENCES localization(id)
);
```

### Example Rows

```sql
INSERT INTO support_ranks_gm (key, value, descriptionID) VALUES
    ('gemama', '[{"rank":"blacksmith","level":1},{"rank":"master_blacksmith","level":20},{"rank":"grand_blacksmith","level":40}]',
     'support_ranks.gemama.desc');
```

The JSON is parsed at game start to seed the runtime `support_ranks` table. Ranks are read-only during gameplay — a GM who changes thresholds mid-save must trigger a rank recalculation for the affected entity.

---

## Waypoints

| Parameter | Default | Description |
|---|---|---|
| `waypoint.baseRange` | `32` | Max distance between waypoints in slots (1 screen = 64 slots) |
| `waypoint.rangeUpgradeSteps` | `[32, 48, 64, 96, 0]` | Upgrade thresholds (0 = unlimited) |
| `waypoint.maintenanceCostPerWaypoint` | `5` | Maseki consumed per waypoint per maintenance cycle |
| `waypoint.maintenanceInterval` | `10` | Turns between maintenance cycles |

### Schema

```sql
CREATE TABLE waypoints (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
```

---

## Towers

| Parameter | Default | Description |
|---|---|---|
| `tower.baseVisibilityRange` | `10` | Base detection range (in game units) |
| `tower.baseAttackRange` | `8` | Base engagement range (must be ≤ visibility) |
| `tower.baseGuardRadius` | `12` | Base mobile unit tether radius |
| `tower.baseFiringRate` | `1.0` | Shots per second |
| `tower.baseDurability` | `100` | Base hit points |
| `tower.baseShield` | `0` | Base shield HP (0 = no shield); separate from durability |
| `tower.shieldRegenPerSec` | `1` | Shield HP regenerated per second out of combat |
| `tower.baseMasekiCapacity` | `50` | Base ammo/fuel gauge size |
| `tower.baseMasekiCostPerAction` | `2` | Maseki consumed per shot |
| `tower.baseDebuffStrength` | `1.0` | Multiplier for poison tick, slow %, sleep duration, burn length |
| `tower.baseProtection` | `0.0` | Flat damage reduction (0.0 = 0%); can be negative (vulnerability) |
| `tower.baseElementAffinity` | `0` | Default element type ID (0 = none) |
| `tower.shieldBlockPct` | `0.30` | Fraction of incoming damage absorbed by shield |
| `tower.repairCostMult` | `1.0` | Multiplier on base repair maseki cost |
| `tower.repairTimeMult` | `1.0` | Multiplier on base repair time (per repairer) |
| `tower.repairerOverhead` | `1.0` | Additional time multiplier per extra repairer beyond the first (1.0 = 2 repairers = 2× time) |
| `tower.conversionCostMult` | `1.0` | Multiplier on element conversion cost |
| `tower.extensionSlotPenalty` | `0.2` | Firing rate reduction per extension mounted (0.2 = -20%) |
| `tower.enemyTakeoverEnabled` | `false` | Whether enemies can capture disabled player towers (overridable per difficulty) |
| `tower.comboBonusMult` | `1.0` | Multiplier on multi-element combo bonus effects |
| `tower.upgrade.attackRangePerLevel` | `2` | Attack range slots gained per upgrade level |
| `tower.upgrade.visibilityRangePerLevel` | `2` | Visibility range slots gained per upgrade level |
| `tower.upgrade.guardRadiusPerLevel` | `3` | Guard radius slots gained per upgrade level |
| `tower.upgrade.firingRatePerLevel` | `0.1` | Shots/sec gained per upgrade level |
| `tower.upgrade.durabilityPerLevel` | `100` | HP gained per upgrade level |
| `tower.upgrade.shieldPerLevel` | `50` | Shield gained per upgrade level |
| `tower.upgrade.masekiCapacityPerLevel` | `25` | Maseki gauge gained per upgrade level |
| `tower.upgrade.masekiCostPerLevel` | `-1` | Maseki cost reduction per level (min 1) |
| `tower.upgrade.debuffStrengthPerLevel` | `0.1` | Debuff multiplier gained per upgrade level |
| `tower.upgrade.protectionPerLevel` | `0.05` | Protection gained per upgrade level (additive) |
| `tower.upgrade.repairCostPerLevel` | `0.05` | Repair cost reduction per level (fraction) |
| `tower.upgrade.repairSpeedPerLevel` | `0.10` | Repair time reduction per level (fraction) |

### Schema

```sql
CREATE TABLE towers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
```

---

## Mines & Resources

| Parameter | Default | Description |
|---|---|---|
| `mine.baseCapacity` | `1000` | Base maseki capacity of a single mine node |
| `mine.difficultyCapacityMult` | `{"easy": 1.5, "normal": 1.0, "hard": 0.75}` | Capacity multiplier per difficulty (hard has scarcer mines) |
| `mine.miningLoad` | `10` | Maseki extracted per miner per trip (affects depletion speed; shared mines deplete twice as fast with 2 miners) |
| `mine.recoveryTurns` | `5` | Number of turns before an exhausted mine begins replenishing |
| `mine.replenishFraction` | `0.10` | Fraction of original capacity restored after recovery (0.10 = 10%) |
| `mine.maximumReplenishes` | `unlimited` | Maximum times a mine can replenish before becoming permanently inert (`unlimited` or an integer) |

### Schema

```sql
CREATE TABLE mines (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
```

---

## Beasts & Maseki

| Parameter | Default | Description |
|---|---|---|
| `beast.inheritanceRate` | `0.50` | Fraction of predecessor stats/ExP transferred when a maseki is used to power a new beast |
| `beast.baseMoveSpeed` | `1.0` | Beast movement speed while unhitched (relative to unit baseline) |
| `beast.hitchedSpeedBonus` | `3.0` | Speed added to attached siege unit while the beast is hitched |
| `beast.breathCooldown` | `5.0` | Seconds between breath attacks (fire, wind blade, ice fang) |
| `beast.staminaMax` | `100` | Maximum stamina; drains while hitched, recovers while unhitched |
| `beast.staminaDrainPerSec` | `2` | Stamina lost per second while hitched |
| `beast.staminaRecoverPerSec` | `5` | Stamina recovered per second while unhitched |
| `beast.masekiDropChance` | `1.0` | Probability that a killed mamono drops a maseki (1.0 = always) |

### Schema

```sql
CREATE TABLE beasts_gm (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
```

---

## Difficulty & Loot

| Parameter | Default | Description |
|---|---|---|
| `difficulty.easy.dropRateR` | `0.40` | Rare item drop rate on Easy |
| `difficulty.easy.dropRateSR` | `0.15` | Super Rare drop rate on Easy |
| `difficulty.easy.dropRateSSR` | `0.05` | SSR drop rate on Easy |
| `difficulty.easy.dropRateUR` | `0.01` | UR drop rate on Easy |
| `difficulty.easy.enemyHpMult` | `1.0` | Enemy HP multiplier on Easy |
| `difficulty.easy.enemyMpMult` | `1.0` | Enemy MP multiplier on Easy |
| `difficulty.easy.enemySpMult` | `1.0` | Enemy SP multiplier on Easy |
| `difficulty.easy.dynamicEscalation` | `false` | Whether enemies level up mid-path on Easy |
| `difficulty.normal.dropRateR` | `0.30` | |
| `difficulty.normal.dropRateSR` | `0.10` | |
| `difficulty.normal.dropRateSSR` | `0.02` | |
| `difficulty.normal.dropRateUR` | `0.005` | |
| `difficulty.normal.enemyHpMult` | `1.5` | |
| `difficulty.normal.enemyMpMult` | `1.5` | |
| `difficulty.normal.enemySpMult` | `1.0` | |
| `difficulty.normal.dynamicEscalation` | `false` | |
| `difficulty.hard.dropRateR` | `0.20` | |
| `difficulty.hard.dropRateSR` | `0.05` | |
| `difficulty.hard.dropRateSSR` | `0.01` | |
| `difficulty.hard.dropRateUR` | `0.002` | |
| `difficulty.hard.enemyHpMult` | `2.5` | |
| `difficulty.hard.enemyMpMult` | `2.5` | |
| `difficulty.hard.enemySpMult` | `2.0` | |
| `difficulty.hard.dynamicEscalation` | `true` | |
| `difficulty.dynamicEscalation.expGainPerScreen` | `50` | ExP a patrolling enemy gains per screen traversed toward the village |

---

## Hardcore Rules

| Parameter | Default | Description |
|---|---|---|
| `hardcore.supportPermadeath` | `true` | Whether support specialist death triggers Game Over |
| `hardcore.playerRevives` | `true` | Whether the Maou can revive after falling in battle |
| `hardcore.midScenarioSave` | `false` | Whether saving is allowed during active combat |
| `hardcore.revertToCheckpoint` | `true` | Whether failure reverts to last cleared overworld checkpoint |

---

## Gacha

| Parameter | Default | Description |
|---|---|---|
| `gacha.maxRarity` | `UR` | Highest rarity tier present in the pool (`R`, `SR`, `SSR`, `UR`) |
| `gacha.pityTimer` | `50` | Number of pulls without SSR/UR before pity forces a drop |
| `gacha.pityForcedRarity` | `SSR` | Rarity forced by pity trigger |
| `gacha.realMoneyMonetization` | `false` | Whether real-money purchases are enabled |

---

## Class Ascension (Maou Lineage)

| Parameter | Default | Description |
|---|---|---|
| `ascension.levelReset` | `true` | Whether Maou level resets to 1 on class evolution |
| `ascension.tiers` | `["悪魔族デーモン", "下位悪魔レッサーデーモン", "上位悪魔グレーターデーモン", "上位悪魔騎士ディアブルシュバリエ", "上位魔将アークデーモン", "悪魔公デーモンロード", "魔神マジン", "悪魔王デヴィルロード", "金属性悪魔族メタルデーモン"]` | Ordered list of class tier names |
| `ascension.tierLevelCaps` | `[10, 20, 35, 50, 75, 100, 150, 200, 999]` | Level cap before next ascension is available (index matches tiers) |

---

## Localization

Each config domain table references a `descriptionID` foreign key into the shared `localization` table. See the [Localization System](TDD_Localization-System) page for the full schema, language-extensibility model, and usage across UI, help screens, hover-text, and dialogue.

---

## Domain-Specific TDDs

The following TDDs contain the full parameter tables for their respective domains. The GM Config mirrors the parameters listed in each TDD — this page serves as the master cross-reference:

| Domain | TDD | Config Prefixes |
|---|---|---|
| Teleporter Network | [TDD_Teleporter-Network](TDD_Teleporter-Network) | `teleporter.*` |
| Transport & Infrastructure | [TDD_Transport-Infrastructure](TDD_Transport-Infrastructure) | `transport.*` |
| ExP System | [TDD_ExP-System](TDD_ExP-System) | `exp.*` |
| Tower Stats & Upgrades | [TDD_Tower-Stats](TDD_Tower-Stats) | `tower.*` |
| Combat Elements & Combos | [TDD_Combat-Elements](TDD_Combat-Elements) | `element.*`, `combo.*` |
| Trap System | [TDD_Trap-System](TDD_Trap-System) | `trap.*`, `thief.*` |
| AI Director | [TDD_AI-Director](TDD_AI-Director) | `aiDirector.*` |
| Training Center & Guild Hall | [TDD_Training-Center](TDD_Training-Center) | `trainingCenter.*`, `guildHall.*` |
| Multiplayer Modes | [TDD_Multiplayer-Modes](TDD_Multiplayer-Modes) | `pvp.*`, `coop.*`, `mine.*` |

---

## Config Storage & Access

The GM Config lives in a **SQLite3** database (`gm_config.db`) in the game's data directory. Each domain gets its own table, with rows per parameter:

### Schema Overview

```sql
-- Each config domain table references localization.id for its description.
-- See the Localization System page for the localization table schema.
CREATE TABLE inventory (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id),
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE exp (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE sp (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE respec (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE difficulty (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE hardcore (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE gacha (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE mines (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE towers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE ascension (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE teleporter_pads (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE teleporter_links (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE transport_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE transport_fuel (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE road_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE track_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE refueling_stations (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE trap_types (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE poison_multipler (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE ai_director (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE training_center (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE guild_hall (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE element_types (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE combos (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE exp_tiers (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
CREATE TABLE multiplayer_modes (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
```

### Example Rows

```sql
-- Config values reference localization IDs (see Localization-System page)
INSERT INTO inventory (key, value, descriptionID) VALUES
    ('startingSlots', '8', 'inventory.startingSlots.desc'),
    ('startingWeightPerSlot', '10', 'inventory.startingWeightPerSlot.desc'),
    ('weightPerSlotLevelScale', '2.0', 'inventory.weightPerSlotLevelScale.desc');

INSERT INTO respec (key, value, descriptionID) VALUES
    ('taxRate', '0.25', 'respec.taxRate.desc'),
    ('buffSanitization', 'true', 'respec.buffSanitization.desc');

INSERT INTO ascension (key, value, descriptionID) VALUES
    ('tierLevelCaps', '10,20,35,50,75,100,150,200,999', 'ascension.tierLevelCaps.desc'),
    ('tiers', '悪魔族デーモン,下位悪魔レッサーデーモン,上位悪魔グレーターデーモン,上位悪魔騎士ディアブルシュバリエ,上位魔将アークデーモン,悪魔公デーモンロード,魔神マジン,悪魔王デヴィルロード,金属性悪魔族メタルデーモン', 'ascension.tiers.desc');
```

Joining against the `localization` table at runtime resolves descriptions in the player's locale. See the [Localization System](TDD_Localization-System) page for the full schema, seed data examples, and locale fallback behavior.

### Access Methods

| Method | Description |
|---|---|
| **SQLite direct** | Query the DB directly with any SQLite client (`sqlite3 gm_config.db "SELECT * FROM inventory;"`). Useful for bulk edits or scripting. |
| **In-game Config Screen** | Available from the main menu or pause menu. Reads/writes the same SQLite DB. Values take effect immediately or on next save load depending on the parameter. |
| **Command Override** | In-game console commands for runtime tweaking (e.g. `/gm set inventory.startingSlots 32`). These write back to the DB. |
| **Config file import** | A YAML/JSON file (`gm_config_override.yaml`) can be loaded as an overlay on top of the SQLite DB. Useful for sharing config presets between GMs. |

### Why SQLite?

- **Relational by nature** — the hierarchy (`inventory.startingWeightPerSlot`) maps naturally to `table.column`.
- **No parsing ambiguity** — types are explicit (INTEGER, REAL, TEXT, BOOLEAN stored as INTEGER 0/1).
- **Transactional** — batch edits are atomic; a crash mid-write doesn't corrupt half the config.
- **Tooling** — any GM with `sqlite3` installed can script complex cross-table changes (`UPDATE inventory SET value = value * 2 WHERE key LIKE '%weight%'`).
- **Runtime-safe** — the game can hold open a read-only connection while the GM edits via a write connection; no file-locking conflicts like with YAML/JSON.
- **Portable** — a single `.db` file, no dependencies beyond the standard library (SQLite is built into most game engine stacks).
