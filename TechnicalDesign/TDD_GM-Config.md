All numeric, mechanical, and progression parameters in SSTD are tweakable by the Game Master (GM) through an in-game config screen or a configuration file. This page is the **master index** — each subsystem has its own dedicated config section in its TDD.

> The config system is designed so the GM can adjust pacing, difficulty, and capacity curves without touching game code. Everything below is a default — none of it is hard-coded.

---

## Override System

Rather than altering original config tables, an `override` table stores **named presets** that layer on top:

```sql
CREATE TABLE config_overrides (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,          -- 'easy', 'hell_mode', 'pvp'
    description TEXT,
    active      BOOLEAN NOT NULL DEFAULT 0,    -- only one override active at a time
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE config_override_values (
    id          INTEGER PRIMARY KEY,
    override_id INTEGER NOT NULL REFERENCES config_overrides(id),
    domain      TEXT NOT NULL,                 -- 'towers', 'exp', 'inventory', etc.
    key         TEXT NOT NULL,                 -- config key within that domain
    value       TEXT NOT NULL,                 -- override value
    UNIQUE(override_id, domain, key)
);
```

### Preset Templates

| Preset | Intended Use | Typical Changes |
|---|---|---|
| **Easy** | Casual / story-focused | `difficultyMultiplier=0.5`, `hardLevelCap=50`, `enemyHpMultiplier=0.6`, `mineSpawnRate=0.8` |
| **Hell-mode** | Veteran challenge | `difficultyMultiplier=3.0`, `permadeath=true`, `ironman=true`, `enemyLevelUpEnabled=true`, `lootQuantityMultiplier=0.3` |
| **PvP** | Player-vs-player balance | `permadeath=false`, `singleSave=false`, `noPause=true`, `gachaPullCost=50`, flat stat ceilings for all towers |

### Resolution Order

1. Factory default (`default_value` column)
2. Active override (`config_override_values` where `override.active = 1`)
3. Runtime buff/debuff (per-instance modifiers)

---

## Coordinate System & Distance

All distances, ranges, and dimensions are measured in **slots** (1 slot = 1 grid cell).

| Config Key | Default | Description |
|---|---|---|
| slotWidthInPixels | 64 | Width of one slot in screen pixels |
| slotHeightInPixels | 64 | Height of one slot in screen pixels |
| screenWidthInSlots | 64 | Visible play area width |
| screenHeightInSlots | 36 | Visible play area height |

Conversion: `pixels = slots × slotWidthInPixels`

---

## Gacha Rarity Enum

```sql
CREATE TABLE gacha_rarities (
    id          INTEGER PRIMARY KEY,
    key         TEXT NOT NULL UNIQUE,          -- 'R', 'SR', 'SSR', 'UR'
    display_name TEXT NOT NULL,                -- 'Rare', 'Super Rare', etc.
    sort_order  INTEGER NOT NULL               -- 0=lowest
);
```

Replace CSV strings with `rarity_id INTEGER REFERENCES gacha_rarities(id)` in all tables.

---

## Per-System Config Index

Each subsystem TDD below has a **GM Config** section with its full parameter table, schema, and seed data.

| System | Config TDD Section | Design Doc |
|---|---|---|
| Inventory (Dimensional Item Box) | [TDD_ItemBox](#) _(planned)_ | [GDD_ItemBox](#) _(planned)_ |
| Experience & Leveling | [`TDD_ExP-System#gm-config`](TDD_ExP-System#gm-config) | — |
| Skill Points & Respec | [`TDD_Skill-Dependency-Graph#sp-config`](TDD_Skill-Dependency-Graph#sp-config) | — |
| Support Staff Ranks | [`TDD_Skill-Dependency-Graph#support-ranks-config`](TDD_Skill-Dependency-Graph#support-ranks-config) | — |
| Waypoints | [`TDD_Waypoint-System#gm-config`](TDD_Waypoint-System#gm-config) | — |
| Towers (base stats) | [`TDD_Tower-Stats#gm-config`](TDD_Tower-Stats#gm-config) | — |
| Towers (per-instance modifiers) | [`TDD_Tower-Stats#per-tower-modifiers`](TDD_Tower-Stats#per-tower-modifiers) | — |
| Mines & Resources | [`TDD_Transport-Infrastructure#mines-config`](TDD_Transport-Infrastructure#mines-config) | — |
| Beasts & 魔石 | [`TDD_AI-Director#beast-config`](TDD_AI-Director#beast-config) | — |
| Difficulty & Loot | [`TDD_Tower-Stats#difficulty-config`](TDD_Tower-Stats#difficulty-config) | — |
| Hardcore Rules | [`TDD_Multiplayer-Modes#hardcore-config`](TDD_Multiplayer-Modes#hardcore-config) | — |
| Gacha | [`TDD_Progression-Gacha#gm-config`](TDD_Progression-Gacha#gm-config) | [GDD_Progression-Gacha](../GameDesign/GDD_Progression-Gacha) |
| Class Ascension (魔王 Lineage) | [`TDD_Multiplayer-Modes#ascension-config`](TDD_Multiplayer-Modes#ascension-config) | — |
| Teleporter Network | [`TDD_Teleporter-Network#gm-config`](TDD_Teleporter-Network#gm-config) | — |
| Transport Infrastructure | [`TDD_Transport-Infrastructure#gm-config`](TDD_Transport-Infrastructure#gm-config) | — |
| Combat Elements & Combos | [`TDD_Combat-Elements#gm-config`](TDD_Combat-Elements#gm-config) | — |
| Trap System | [`TDD_Trap-System#gm-config`](TDD_Trap-System#gm-config) | — |
| AI Director | [`TDD_AI-Director#gm-config`](TDD_AI-Director#gm-config) | — |
| Training Center & Guild Hall | [`TDD_Training-Center#gm-config`](TDD_Training-Center#gm-config) | — |
| Multiplayer Modes | [`TDD_Multiplayer-Modes#gm-config`](TDD_Multiplayer-Modes#gm-config) | — |
| Localization | [`TDD_Localization-System#gm-config`](TDD_Localization-System#gm-config) | — |

---

## Schema Pattern

Each config domain uses a uniform table pattern. The TDD pages above define the exact keys for each domain.

```sql
-- Standard config table pattern
CREATE TABLE <domain>_config (
    key             TEXT PRIMARY KEY,
    value           TEXT NOT NULL,             -- current runtime value
    default_value   TEXT NOT NULL,             -- factory default for reset
    descriptionID   TEXT REFERENCES localization(id),
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Per-instance modifier table (for towers, units, etc.)
CREATE TABLE <domain>_modifiers (
    instance_id     INTEGER NOT NULL,          -- FK to the instance
    key             TEXT NOT NULL,             -- config key being modified
    operator        TEXT NOT NULL CHECK(operator IN ('multiply', 'add', 'replace')),
    value           TEXT NOT NULL,
    source          TEXT,                      -- 'upgrade', 'buff', 'debuff', 'trait'
    expires_at      DATETIME,                 -- NULL = permanent
    PRIMARY KEY (instance_id, key)
);
```

### Resolution: Config → Override → Instance Modifier

```
value = config.default_value
  → overridden by config_override_values (if active)
    → overridden by <domain>_modifiers (if instance_id matches)
      → final runtime value
```

### Example Rows

```sql
-- Global config
INSERT INTO inventory_config (key, value, default_value, descriptionID) VALUES
    ('startingSlots', '8', '8', 'inventory.startingSlots.desc'),
    ('startingWeightPerSlot', '10', '10', 'inventory.startingWeightPerSlot.desc');

-- Instance modifier: Tower #5 has a +2 range upgrade
INSERT INTO tower_modifiers (instance_id, key, operator, value, source) VALUES
    (5, 'baseDetectionRange', 'add', '2', 'upgrade');

-- Override preset: Easy mode halves enemy HP
INSERT INTO config_overrides (name, description, active) VALUES
    ('easy', 'Casual mode: reduced enemy stats', 0);

INSERT INTO config_override_values (override_id, domain, key, value) VALUES
    ((SELECT id FROM config_overrides WHERE name = 'easy'),
     'difficulty', 'enemyHpMultiplier', '0.6');
```

---

## Factory Defaults and Reset

```sql
-- Reset a single domain
UPDATE <domain>_config SET value = default_value;

-- Reset everything
UPDATE inventory_config SET value = default_value;
UPDATE exp_config SET value = default_value;
-- ... all domain config tables
```

---

## Per-Tower Modifiers (Not Cloning)

When a tower is instantiated, it does **not** clone the entire attribute set. Instead:

1. Read base values from `tower_config`
2. Apply any active override
3. Apply per-instance modifiers from `tower_modifiers`

This means 50 identical towers share the same config row; only their modifiers (buffs, upgrades, debuffs) create rows.

```sql
-- Tower #5 shares config with all Ballista towers
-- Only its unique modifications are stored:
INSERT INTO tower_modifiers (instance_id, key, operator, value, source) VALUES
    (5, 'baseDamage', 'multiply', '1.5', 'upgrade'),
    (5, 'attackSpeed', 'add', '0.2', 'buff_haste');
```

---

## GM Config Screen

The in-game config screen exposes:

1. **Config Browser**: Navigate domains, view/edit key-value pairs
2. **Override Manager**: Create/edit/activate override presets
3. **Instance Modifier Viewer**: Debug per-entity modifications
4. **Reset Panel**: One-click reset per domain or full factory reset

---

## Quick Reference Cheatsheet

| System | Key Config Keys |
|---|---|
| **Inventory** | `startingSlots`, `baseWeightPerSlot`, `maxBagDepth` |
| **Leveling** | `baseXP`, `xpMultiplierPerLevel`, `hardLevelCap` |
| **Towers** | `baseDetectionRange`, `baseDamage`, `attackSpeed` |
| **Economy** | `mineSpawnRate`, `resourceRegenRate`, `gachaPullCost` |
| **Difficulty** | `difficultyMultiplier`, `lootQualityMultiplier`, `permadeath` |
| **Coordinates** | `slotWidthInPixels`, `slotHeightInPixels` |
