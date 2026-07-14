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

## Skill Trees & Respec

| Parameter | Default | Description |
|---|---|---|
| `sp.perLevel` | `3` | Skill Points awarded per level-up |
| `respec.taxRate` | `0.25` | Fraction of SP forfeited on branch dissolution (25%) |
| `respec.refundRate` | `0.75` | Fraction of SP refunded (1 - taxRate) |
| `respec.buffSanitization` | `true` | Whether stat buffs from dissolved nodes are stripped on respec |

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
| `ascension.statPreservation` | `true` | Whether HP/MP/INT carry over through ascension |
| `ascension.tiers` | `["Maou Demon", "Maho Arch Demon", "Demon Lord"]` | Ordered list of class tier names |
| `ascension.tierLevelCaps` | `[50, 100, 999]` | Level cap before next ascension is available (index matches tiers) |

---

---

## Localization Database

Every configurable parameter in the GM Config has a `descriptionID` that acts as a foreign key into a shared **`localization`** table. This localization table is part of the same `gm_config.db` database and serves double duty — it also powers all UI text, item names, skill descriptions, and dialogue across the entire game.

### Schema

```sql
CREATE TABLE localization (
    id TEXT PRIMARY KEY,
    en TEXT NOT NULL,
    jp TEXT NOT NULL,
    fr TEXT DEFAULT NULL,
    ko TEXT DEFAULT NULL,
    zh TEXT DEFAULT NULL
    -- New languages added as additional columns
);
```

The `id` column uses dot-path naming that mirrors the config key it describes:

| localization.id | Corresponds to | Purpose |
|---|---|---|
| `inventory.startingSlots.desc` | `inventory.startingSlots` | Config tooltip (English & Japanese) |
| `respec.taxRate.desc` | `respec.taxRate` | Config tooltip |
| `enemy.majin.name` | — | Enemy display name |
| `skill.maou.fireball.label` | — | Skill tree node label |
| `dialogue.nia.intro` | — | NPC dialogue line |

### Relationship with GM Config

```
gm_config.db
├── inventory          ─── descriptionID ───┐
├── exp                ─── descriptionID ───┤
├── respec             ─── descriptionID ───┤
├── difficulty         ─── descriptionID ───┤
├── ...                ─── descriptionID ───┤
│                                           │
└── localization       ◄────────────────────┘
      (shared lookup for ALL game text)
```

Every domain table references `localization.id` via its `descriptionID` column. A `JOIN` at runtime resolves the description in the player's chosen language:

```sql
-- Get GM-facing labels in the current locale
SELECT c.key, c.value, l.jp AS description
FROM inventory c
JOIN localization l ON c.descriptionID = l.id;
```

### Language Extensibility

Adding a new language means adding one column to `localization`:

```sql
ALTER TABLE localization ADD COLUMN es TEXT DEFAULT NULL;  -- Spanish
```

No schema changes to any of the domain tables. The game client selects the column based on the player's locale setting at startup or via the options menu. If the column is `NULL` for a given key, the client falls back to `en`.

### Beyond GM Config — Global Localization

The `localization` table is not limited to config descriptions. It holds every localizable string in the game:

| Category | id pattern | Example |
|---|---|---|
| Config tooltips | `{table}.{key}.desc` | `inventory.startingSlots.desc` |
| UI labels | `ui.{screen}.{element}` | `ui.pause.resumeGame` |
| Skill tree nodes | `skill.{char}.{node}.label` | `skill.nia.healingPotency.label` |
| Character names | `char.{name}.displayName` | `char.lila.displayName` |
| Item names | `item.{rarity}.{name}` | `item.ssr.fireballCatapult` |
| Enemy names | `enemy.{faction}.{type}` | `enemy.human.knight` |
| Dialogue | `dialogue.{char}.{lineId}` | `dialogue.nia.intro` |
| Tutorial hints | `tutorial.{stage}.{hint}` | `tutorial.westEntrance.buildArcher` |

This means the GM Config's localization system is not an isolated feature — it's the same pipeline that renders every string the player sees. A GM can localize a config change description in the same database where they'd add a new item name or rewrite NPC dialogue.

---

## Config Storage & Access

The GM Config lives in a **SQLite3** database (`gm_config.db`) in the game's data directory. Each domain gets its own table, with rows per parameter:

### Schema Overview

```sql
-- Localization table: holds descriptions for every config key in all supported languages.
-- New languages are added as new columns (fr, ko, zh, etc.).
CREATE TABLE localization (
    id TEXT PRIMARY KEY,                -- e.g. 'inventory.startingSlots.desc'
    en TEXT NOT NULL,                    -- English description
    jp TEXT NOT NULL,                    -- Japanese description
    fr TEXT DEFAULT NULL,                -- French  (example, extend as needed)
    ko TEXT DEFAULT NULL,                -- Korean
    zh TEXT DEFAULT NULL                 -- Chinese
);

-- Each config domain table references localization.id for its description.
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
CREATE TABLE ascension (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    descriptionID TEXT REFERENCES localization(id)
);
```

### Example Rows

```sql
-- Localization entries (en + jp required; additional languages optional)
INSERT INTO localization VALUES (
    'inventory.startingSlots.desc',
    'Base slot count at Level 1',
    'レベル1での基本スロット数'
);
INSERT INTO localization VALUES (
    'inventory.startingWeightPerSlot.desc',
    'Kilograms each slot can hold at Level 1',
    'レベル1で1スロットあたりの収納重量（kg）'
);
INSERT INTO localization VALUES (
    'respec.taxRate.desc',
    'Fraction of SP forfeited on branch dissolution (default 25%)',
    'ブランチ破棄時に没収されるSPの割合（デフォルト25％）'
);
INSERT INTO localization VALUES (
    'ascension.tierLevelCaps.desc',
    'Comma-separated level caps per ascension tier',
    '各進化ティアのレベルキャップ（カンマ区切り）'
);

-- Config values reference the localization IDs
INSERT INTO inventory (key, value, descriptionID) VALUES
    ('startingSlots', '8', 'inventory.startingSlots.desc'),
    ('startingWeightPerSlot', '10', 'inventory.startingWeightPerSlot.desc'),
    ('weightPerSlotLevelScale', '2.0', 'inventory.weightPerSlotLevelScale.desc');

INSERT INTO respec (key, value, descriptionID) VALUES
    ('taxRate', '0.25', 'respec.taxRate.desc'),
    ('buffSanitization', 'true', 'respec.buffSanitization.desc');

INSERT INTO ascension (key, value, descriptionID) VALUES
    ('tierLevelCaps', '50,100,999', 'ascension.tierLevelCaps.desc');
```

### Querying with Descriptions

```sql
-- English
SELECT i.key, i.value, l.en
FROM inventory i
JOIN localization l ON i.descriptionID = l.id;

-- Japanese (for an in-game config screen)
SELECT i.key, i.value, l.jp
FROM inventory i
JOIN localization l ON i.descriptionID = l.id;
```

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
