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
| baseXP | 100 | ExP required to reach Level 1 from Level 0 |
| level1XP | 200 | ExP required to reach Level 2 from Level 1 |
| xpMultiplierPerLevel | 1.5 | Each level's ExP ceiling is multiplied by this factor over the previous |
| xpPerKill | 10 | ExP awarded per tower/unit kill into the global pool |
| xpPerScenario | 100 | ExP awarded per scenario clear into the global pool |
| maxXPMultiplier | 10 | Maximum ExP buff multiplier (e.g. x10) |
| hardLevelCap | 100 | Hard level cap for all entities |
| maouLevelCap | 200 | 魔王-specific level cap (can differ from general cap) |
| manualDistribution | true | Whether ExP distribution is manual (true) or automatic (false) |

---

| Parameter | Default | Description |
|---|---|---|
| spPerLevel | 3 | Skill Points awarded per level-up |
| taxRate | 0.25 | Fraction of SP forfeited on branch dissolution (25%) |
| refundRate | 0.75 | Fraction of SP refunded (1 - taxRate) |
| buffSanitization | true | Whether stat buffs from dissolved nodes are stripped on respec |

---

## Support Staff Ranks (Title Milestones)

Support staff rank thresholds are configurable per entity, allowing GMs to adjust how quickly artisans unlock advanced skill branches.

| Parameter | Default | Description |
|---|---|---|
| gemama | 10,25,50,75,100 | ゲママ's rank progression thresholds |
| nia | 10,25,50,75,100 | ニア's rank thresholds |
| lila | 10,25,50,75,100 | リラ's rank thresholds |
| bunnira | 10,25,50,75,100 | バニラ's rank thresholds |
| feemu | 10,25,50,75,100 | フィーム's rank thresholds |
| elara | 10,25,50,75,100 | エララ's rank thresholds |
| serafina | 10,25,50,75,100 | セラフィナ's rank thresholds |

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
| waypointActivationCost | 50 | SP cost to activate a new waypoint |
| waypointRecallCost | 10 | SP cost to recall to a waypoint |
| maxWaypoints | 20 | Maximum number of waypoints that can be active |
| waypointCooldown | 60 | Cooldown in seconds between waypoint uses |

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
| baseDetectionRange | 100 | Base detection range (in game units) |
| baseEngagementRange | 90 | Base engagement range (must be ≤ visibility) |
| baseGuardRadius | 50 | Base mobile unit tether radius |
| baseAttackSpeed | 1.0 | Shots per second |
| baseHP | 500 | Base hit points |
| baseShieldHP | 0 | Base shield HP (0 = no shield); separate from durability |
| shieldRegenPerSec | 5 | Shield HP regenerated per second out of combat |
| baseAmmo | 100 | Base ammo/fuel gauge size |
| manaCostPerShot | 1 | 魔石 consumed per shot |
| debuffMultiplier | 1.0 | Multiplier for poison tick, slow %, sleep duration, burn length |
| protection | 0.0 | Flat damage reduction (0.0 = 0%); can be negative (vulnerability) |
| defaultElement | 0 | Default element type ID (0 = none) |
| shieldAbsorption | 0.5 | Fraction of incoming damage absorbed by shield |
| repairCostMultiplier | 1.0 | Multiplier on base repair 魔石 cost |
| repairTimeMultiplier | 1.0 | Multiplier on base repair time (per repairer) |
| extraRepairerPenalty | 1.0 | Additional time multiplier per extra repairer beyond the first (1.0 = 2 repairers = 2× time) |
| elementConversionCost | 1.5 | Multiplier on element conversion cost |
| extensionFireRatePenalty | 0.2 | Firing rate reduction per extension mounted (0.2 = -20%) |
| enemyCaptureEnabled | true | Whether enemies can capture disabled player towers (overridable per difficulty) |
| comboBonusMultiplier | 1.0 | Multiplier on multi-element combo bonus effects |
| rangePerLevel | 10 | Attack range slots gained per upgrade level |
| visionPerLevel | 10 | Visibility range slots gained per upgrade level |
| guardRadiusPerLevel | 5 | Guard radius slots gained per upgrade level |
| attackSpeedPerLevel | 0.1 | Shots/sec gained per upgrade level |
| hpPerLevel | 50 | HP gained per upgrade level |
| shieldPerLevel | 10 | Shield gained per upgrade level |
| ammoPerLevel | 10 | 魔石 gauge gained per upgrade level |
| manaCostReductionPerLevel | 0.1 | 魔石 cost reduction per level (min 1) |
| debuffPerLevel | 0.1 | Debuff multiplier gained per upgrade level |
| protectionPerLevel | 0.05 | Protection gained per upgrade level (additive) |
| repairCostReductionPerLevel | 0.05 | Repair cost reduction per level (fraction) |
| repairTimeReductionPerLevel | 0.05 | Repair time reduction per level (fraction) |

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
| maxResourcesPerMine | 1000 | Base 魔石 capacity of a single mine node |
| difficultyCapacityMultiplier | 1.0 | Capacity multiplier per difficulty (hard has scarcer mines) |
| resourceExtractedPerTrip | 10 | 魔石 extracted per miner per trip (affects depletion speed; shared mines deplete twice as fast with 2 miners) |
| replenishDelayTurns | 5 | Number of turns before an exhausted mine begins replenishing |
| replenishFraction | 0.10 | Fraction of original capacity restored after recovery (0.10 = 10%) |
| maxReplenishCount | 3 | Maximum times a mine can replenish before becoming permanently inert ( or an integer) |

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
| statTransferFraction | 0.5 | Fraction of predecessor stats/ExP transferred when a 魔石 is used to power a new beast |
| unhitchedSpeed | 1.0 | Beast movement speed while unhitched (relative to unit baseline) |
| hitchedSpeedBonus | 0.5 | Speed added to attached siege unit while the beast is hitched |
| breathAttackCooldown | 5 | Seconds between breath attacks (fire, wind blade, ice fang) |
| maxStamina | 100 | Maximum stamina; drains while hitched, recovers while unhitched |
| staminaDrainPerSec | 2 | Stamina lost per second while hitched |
| staminaRegenPerSec | 5 | Stamina recovered per second while unhitched |
| crystalDropRate | 0.3 | Probability that a killed 魔物 drops a 魔石 (1.0 = always) |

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
| rareDropRateEasy | 0.15 | Rare item drop rate on Easy |
| superRareDropRateEasy | 0.05 | Super Rare drop rate on Easy |
| ssrDropRateEasy | 0.01 | SSR drop rate on Easy |
| urDropRateEasy | 0.001 | UR drop rate on Easy |
| enemyHpMultiplierEasy | 0.8 | Enemy HP multiplier on Easy |
| enemyMpMultiplierEasy | 0.8 | Enemy MP multiplier on Easy |
| enemySpMultiplierEasy | 0.8 | Enemy SP multiplier on Easy |
| enemyLevelUpEnabledEasy | false | Whether enemies level up mid-path on Easy |
| rareDropRateNormal | 0.10 | |
| superRareDropRateNormal | 0.03 | |
| ssrDropRateNormal | 0.005 | |
| urDropRateNormal | 0.0005 | |
| enemyHpMultiplierNormal | 1.0 | |
| enemyMpMultiplierNormal | 1.0 | |
| enemySpMultiplierNormal | 1.0 | |
| enemyLevelUpEnabledNormal | false | |
| rareDropRateHard | 0.05 | |
| superRareDropRateHard | 0.01 | |
| ssrDropRateHard | 0.002 | |
| urDropRateHard | 0.0001 | |
| enemyHpMultiplierHard | 1.5 | |
| enemyMpMultiplierHard | 1.5 | |
| enemySpMultiplierHard | 1.5 | |
| enemyLevelUpEnabledHard | true | |
| patrolExpPerScreen | 10 | ExP a patrolling enemy gains per screen traversed toward the village |

---

## Hardcore Rules

| Parameter | Default | Description |
|---|---|---|
| permadeath | false | Whether support specialist death triggers Game Over |
| maouReviveEnabled | true | Whether the 魔王 can revive after falling in battle |
| noSaveInCombat | true | Whether saving is allowed during active combat |
| revertOnFailure | true | Whether failure reverts to last cleared overworld checkpoint |

---

## Gacha

| Parameter | Default | Description |
|---|---|---|
| highestRarityTier | SSR,UR | Highest rarity tier present in the pool (R, SR, SSR, UR) |
| pityCounter | 90 | Number of pulls without SSR/UR before pity forces a drop |
| pityForcedRarity | SSR | Rarity forced by pity trigger |
| realMoneyPurchases | false | Whether real-money purchases are enabled |

---

## Class Ascension (魔王 Lineage)

| Parameter | Default | Description |
|---|---|---|
| resetLevelOnAscension | true | Whether 魔王 level resets to 1 on class evolution |
| tiers | 悪魔族デーモン,下位悪魔レッサーデーモン,上位悪魔グレーターデーモン,上位悪魔騎士ディアブルシュバリエ,上位魔将アークデーモン,悪魔公デーモンロード,魔神マジン,悪魔王デヴィルロード,金属性悪魔族メタルデーモン | Ordered list of class tier names |
| tierLevelCaps | 10,20,35,50,75,100,150,200,999 | Level cap before next ascension is available (index matches tiers) |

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
