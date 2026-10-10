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
    domain_id   INTEGER NOT NULL REFERENCES config_domains(id),  -- ENUM: tower, trap, enemy, beast, exp, etc.
    key         TEXT NOT NULL,                 -- config key within that domain
    value       TEXT NOT NULL,                 -- override value (polymorphic serialized)
    UNIQUE(override_id, domain_id, key)
);
```

### Preset Templates

| Preset | Intended Use | Typical Changes |
|---|---|---|
| **Easy** | Casual / story-focused | `difficulty.multiplier=0.5`, `[PERSON_NAME]`, `difficulty.enemy_hp_multiplier=0.6`, `economy.mine_spawn_rate=0.8` |
| **Hell-mode** | Veteran challenge | `difficulty.multiplier=3.0`, `hardcore.permadeath=true`, `hardcore.ironman=true`, `difficulty.enemy_level_up_enabled=true`, `difficulty.loot_quantity_multiplier=0.3` |
| **PvP** | Player-vs-player balance | `hardcore.permadeath=false`, `hardcore.single_save=false`, `hardcore.no_pause=true`, `economy.gacha_pull_cost=50`, flat stat ceilings for all towers |

### Resolution Order

1. Factory default (`default_value` column)
2. Active override (`config_override_values` where `override.active = 1`)
3. Runtime buff/debuff (per-instance modifiers)

---

## Coordinate System & Distance

All distances, ranges, and dimensions are measured in **tiles** (1 tile = 1 grid cell).

### Tile Grid Dimensions

| Config Key | Default | Description |
|---|---|---|
| `grid.max_tiles_per_screen_x` | 60 | Width of every screen in tiles (1920 ÷ 32) |
| `grid.max_tiles_per_screen_y` | 33 | Height of every screen in tiles (1056px; the 1080px view overhangs 24px into the next row, see [GDD_World-Layout](GDD_World-Layout#minimap)) |
| `grid.tile_width_in_pixels` | 32 | Pixel width of one tile (power of 2) |
| `grid.tile_height_in_pixels` | 32 | Pixel height of one tile (power of 2) |

### Render Buffer (Camera Viewport)

| Config Key | Default | Description |
|---|---|---|
| `grid.max_viewport_pixels_x` | 1920 | Render buffer width in pixels |
| `grid.max_viewport_pixels_y` | 1080 | Render buffer height in pixels |

The render buffer is independent of screen tile dimensions — a screen may be partially visible. In windowed mode, the buffer stretches to fill the window.

Conversion: `pixels = tiles × grid.tile_width_in_pixels`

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

All tables reference this via `rarity_id INTEGER REFERENCES gacha_rarities(id)`.

**Consumers:** [`guild_revive_cooldowns.rarity_id`](TDD_Training-Center#revive-mechanics)
(Guild Hall / Training Center per-rarity revive cooldowns). Seeded in the config
store by population `005` (R/SR/SSR/UR), see `crates/sstd-core/src/config.rs`.

---

## Per-System Config Index

Each subsystem TDD below has a **GM Config** section with its full parameter table, schema, and seed data.

| System | Config TDD Section | Design Doc |
|---|---|---|
| **Entity Instance System** | [`TDD_Entity-Instance-System`](TDD_Entity-Instance-System) | — |
| Inventory (Dimensional Item Box) | _(TDD_Maou-Progression not yet created)_ | [GDD_Maou-Progression](GDD_Maou-Progression) |
| Experience & Leveling | [`TDD_ExP-System#gm-config`](TDD_ExP-System#gm-config) | [GDD_RPG-Attribute-Engine](GDD_RPG-Attribute-Engine) |
| Skill Points & Respec | [`TDD_Skill-Dependency-Graph#gm-config`](TDD_Skill-Dependency-Graph#gm-config) | [GDD_Skill_Trees.General](GDD_Skill_Trees.General) |
| Support Staff Ranks | [`TDD_Skill-Dependency-Graph#support-ranks-config`](TDD_Skill-Dependency-Graph#support-ranks-config) | [GDD_Skill_Trees.Characters](GDD_Skill_Trees.Characters) |
| Waypoints | [`TDD_Waypoint-System#gm-config`](TDD_Waypoint-System#gm-config) | — |
| Towers (base stats) | [`TDD_Tower-Stats#gm-config`](TDD_Tower-Stats#gm-config) | [GDD_Gameplay.Towers](GDD_Gameplay.Towers) |
| Towers (per-instance modifiers) | [`TDD_Tower-Stats#per-tower-modifiers`](TDD_Tower-Stats#per-tower-modifiers) | [GDD_Combat-Mechanics](GDD_Combat-Mechanics) |
| Mines & Resources | [`TDD_Transport-Infrastructure#mines-config`](TDD_Transport-Infrastructure#mines-config) | [GDD_Gameplay.Economy](GDD_Gameplay.Economy) |
| Beasts & 魔石 | [`TDD_AI-Director#beast-config`](TDD_AI-Director#beast-config) | [GDD_Gameplay.Enemies](GDD_Gameplay.Enemies) |
| Difficulty & Loot | [`TDD_Tower-Stats#difficulty-config`](TDD_Tower-Stats#difficulty-config) | [GDD_Progression-Gacha](GDD_Progression-Gacha) |
| Hardcore Rules | [`TDD_Multiplayer-Modes#hardcore-config`](TDD_Multiplayer-Modes#hardcore-config) | [GDD_Game-Loop](GDD_Game-Loop) |
| Gacha | [`TDD_Training-Center#gm-config`](TDD_Training-Center#gm-config) | [GDD_Progression-Gacha](GDD_Progression-Gacha) |
| Class Ascension (魔王 Lineage) | [`TDD_Multiplayer-Modes#ascension-config`](TDD_Multiplayer-Modes#ascension-config) | [GDD_Skill_Trees.Characters.Maou](GDD_Skill_Trees.Characters.Maou) |
| Teleporter Network | [`TDD_Teleporter-Network#gm-config`](TDD_Teleporter-Network#gm-config) | [GDD_Gameplay.Teleportation](GDD_Gameplay.Teleportation) |
| Transport Infrastructure | [`TDD_Transport-Infrastructure#gm-config`](TDD_Transport-Infrastructure#gm-config) | [GDD_Gameplay.Transport](GDD_Gameplay.Transport) |
| Combat Elements & Combos | [`TDD_Combat-Elements#gm-config`](TDD_Combat-Elements#gm-config) | [GDD_Combat-Elements](#) _(planned)_ |
| Trap System | [`TDD_Trap-System#gm-config`](TDD_Trap-System#gm-config) | [GDD_Combat-Mechanics](GDD_Combat-Mechanics) |
| AI Director | [`TDD_AI-Director#gm-config`](TDD_AI-Director#gm-config) | [GDD_Gameplay.Enemies](GDD_Gameplay.Enemies) |
| Training Center & Guild Hall | [`TDD_Training-Center#gm-config`](TDD_Training-Center#gm-config) | — |
| Multiplayer Modes | [`TDD_Multiplayer-Modes#gm-config`](TDD_Multiplayer-Modes#gm-config) | [GDD_Gameplay.Multiplayer](GDD_Gameplay.Multiplayer) |
| Localization | [`TDD_Localization-System#gm-config`](TDD_Localization-System#gm-config) | — |

---

## Data Format Convention

> **Static = SQLite3, Dynamic = JSONC, Transient = Memory**

| Data Type | Format | Persisted? | Reason |
|-----------|--------|------------|--------|
| Config templates | `.sqlite3` | Yes | Read-only at runtime, never changes |
| Enum/lookup tables | `.sqlite3` | Yes | Constants, never change at runtime |
| Override presets | `.sqlite3` | Yes | Pre-defined scenarios (Easy/Hell/PvP) |
| Scenario progression | `.jsonc` | Yes | Which scenarios are completed, skill points, inventory |
| Instance data | Memory + JSONC (auto-save) | Yes on transition | Positions, modifiers, HP/MP — persisted on scenario/road transition, current frame lost on crash |
| Session state | Memory | **No** | Current wave progress, active buff expiry timers, projectile positions — transient |

**Rule of thumb:** If it's defined before the game starts → SQLite3. If it tracks permanent progression or player-deployed entities → JSONC (auto-saved on transitions). If it's frame-level transient state → Memory.

**Hardcore rule:** No manual saves. Auto-save on every scenario/road/screen transition. Crash between transitions = replay from last auto-save. No save-scumming.

See [TDD_Entity-Instance-System D14-D15](TDD_Entity-Instance-System#design-decisions) for full rationale (revised: auto-save on transitions, entities persist).

---

## Schema Pattern

Each config domain uses a uniform table pattern. The TDD pages above define the exact keys for each domain.

> Config tables are **templates** — they define defaults, not runtime state. There is no `value` column (overrides and modifiers set values) and no `updated_at` (configs don't change at runtime). See [TDD_Entity-Instance-System](TDD_Entity-Instance-System) for the full instancing architecture.

```sql
-- Standard config table pattern (template only, no runtime value)
CREATE TABLE <domain>_config (
    key             TEXT PRIMARY KEY,
    default_value   TEXT NOT NULL,             -- factory default for reset
    description_id  TEXT REFERENCES localization(id)
);
```

### Resolution: Config → Override → Instance Modifier

> For the full entity instancing system (templates, modifiers, instances, resolution formula), see [TDD_Entity-Instance-System](TDD_Entity-Instance-System).

```
value = config.default_value
  → overridden by config_override_values (if active)
    → overridden by instance_modifiers (if instance_id matches)
      → final runtime value
```

### Example Rows

```sql
-- Global config (template — no "value" column)
INSERT INTO config (key, default_value, description_id) VALUES
    ('inventory.starting_slots', '8', 'inventory.starting_slots.desc'),
    ('inventory.starting_weight_per_slot', '10', 'inventory.starting_weight_per_slot.desc');

-- Override preset: Easy mode halves enemy HP
INSERT INTO config_overrides (name, description, active) VALUES
    ('easy', 'Casual mode: reduced enemy stats', 0);

INSERT INTO config_override_values (override_id, domain_id, key, value) VALUES
    ((SELECT id FROM config_overrides WHERE name = 'easy'),
     (SELECT id FROM config_domains WHERE key = 'difficulty'), 'difficulty.enemy_hp_multiplier', '0.6');

-- Per-instance modifier: Tower #5 has a +2 range upgrade
-- (uses instance_modifiers table from TDD_Entity-Instance-System)
INSERT INTO instance_modifiers (instance_id, modifier_def_id, source_id) VALUES
    (5, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.defense.upgrade.range'), (SELECT id FROM modifier_sources WHERE key = 'upgrade'));
```

---

## Factory Defaults and Reset

Config tables only store `default_value` — there is no `value` column to reset. Resetting means clearing overrides and modifiers:

```sql
-- Deactivate all overrides
UPDATE config_overrides SET active = 0;

-- Remove all per-instance modifiers
DELETE FROM instance_modifiers;

-- (Optional) Remove expired modifiers
DELETE FROM instance_modifiers WHERE expires_at IS NOT NULL AND expires_at < datetime('now');
```

The effective value for any entity reverts to `config.default_value` once overrides and modifiers are cleared.

---

## Designer Workflow: Live Tuning

> **Philosophy:** Designers tweak in-game (temporary), then commit to config (permanent).

### The Problem

Designers need to:
1. Test values in real-time while playing
2. Find values that "feel right"
3. Make those values permanent in the config

### The Solution: Runtime Overrides → Export → Commit

```
┌─────────────────────────────────────────────────────────────┐
│  1. PLAY (Runtime Overrides)                                │
│     Designer tweaks values via debug console or UI          │
│     Values stored in config_override_values (active=1)      │
│     Session-only — not persisted to SQLite3                 │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  2. EXPORT (Generate SQL)                                   │
│     Tool reads active overrides → generates INSERT stmts    │
│     Designer reviews, adjusts, saves as .sql file           │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  3. COMMIT (Update Config)                                  │
│     Designer applies .sql to SQLite3 config                 │
│     Updates default_value columns (permanent change)        │
│     Commits to git — all players get new defaults           │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  4. RESET (Clear Overrides)                                 │
│     Deactivate all runtime overrides                        │
│     Game now uses new default values from SQLite3           │
│     Clean slate for next tuning session                     │
└─────────────────────────────────────────────────────────────┘
```

### Step 1: Play with Runtime Overrides

**Debug console commands:**
```
/config set difficulty.enemy_hp_multiplier 0.6
/config set tower.ballista.attack_range 10
/config set transport.mine_cart.max_speed 2.0
```

**In-game UI:** Slider controls for common values (HP, damage, speed, range)

**Storage:** Active overrides in `config_override_values` table (same as Easy/Hell/PvP presets)

### Step 2: Export Current Overrides

**Tool:** `export_overrides.sh`

```bash
./export_overrides.sh world.sqlite3 > my_tweaks.sql
```

**Output:**
```sql
-- Live tuning exports — 2026-07-18
-- Designer: Hideki

INSERT INTO config_overrides (name, description, active) VALUES
    ('live_tuning', 'Exported from debug session', 0);

INSERT INTO config_override_values (override_id, domain_id, key, value) VALUES
    ((SELECT id FROM config_overrides WHERE name = 'live_tuning'),
     (SELECT id FROM config_domains WHERE key = 'difficulty'), 'difficulty.enemy_hp_multiplier', '0.6'),
    ((SELECT id FROM config_overrides WHERE name = 'live_tuning'),
     (SELECT id FROM config_domains WHERE key = 'tower'), 'tower.ballista.attack_range', '10'),
    ((SELECT id FROM config_overrides WHERE name = 'live_tuning'),
     (SELECT id FROM config_domains WHERE key = 'transport'), 'transport.mine_cart.max_speed', '2.0');
```

### Step 3: Commit to Config

**Designer reviews the .sql, then applies:**

```sql
-- Update permanent defaults (not overrides!)
UPDATE config SET default_value = '0.6' WHERE key = 'difficulty.enemy_hp_multiplier';
UPDATE config SET default_value = '10' WHERE key = 'tower.ballista.attack_range';
UPDATE config SET default_value = '2.0' WHERE key = 'transport.mine_cart.max_speed';

-- Commit to git
-- All players now get new defaults
```

### Step 4: Reset Overrides

```sql
-- Clear all runtime overrides
UPDATE config_overrides SET active = 0;
DELETE FROM config_override_values WHERE override_id IN (
    SELECT id FROM config_overrides WHERE name = 'live_tuning'
);

-- Game now uses new defaults from SQLite3
```

### Why This Works

| Concern | Solution |
|---------|----------|
| **Temporary tweaks** | Runtime overrides (session-only) |
| **Permanent changes** | Update SQLite3 default_value columns |
| **Collaboration** | .sql files are diffable, committable |
| **Rollback** | Git revert, or restore previous default_value |
| **Multiple designers** | Each can have own override preset |

### Debug Console API

```
/config list                      -- Show all active overrides
/config get <domain.key>          -- Get current resolved value
/config set <domain.key> <value>  -- Set runtime override
/config reset                     -- Clear all overrides
/config export                    -- Generate .sql export
/config commit                    -- Apply overrides to SQLite3 defaults
```

---

## Tower Occupation Rules

Every tower occupies **exactly 1 tile**. No tower upgrades or expansions increase its footprint. This is a hard constraint:

```
tower.footprint_slots = 1  (always, for all tower types, all upgrade levels)
```

Multi-tile expansion is explicitly disallowed because:
- Adjacent towers would be blocked from placement
- Upgrade paths could invalidate neighboring tower positions
- Pathfinding around towers would become unpredictable

### Tower Instantiation

When a tower is instantiated, it does **not** clone the entire attribute set from config. Instead, the entity instance system resolves attributes at runtime:

1. Read base values from `entity_def_attributes` (template)
2. Apply any active override from `config_override_values`
3. Apply per-instance modifiers from `instance_modifiers`

This means 50 identical Ballista towers share the same config rows; only their modifiers (buffs, upgrades, debuffs) create rows. See [TDD_Entity-Instance-System](TDD_Entity-Instance-System) for the full resolution formula, modifier composition order, and per-stack expiry mechanics.

### Modifier Operators

| Operator | Behavior | Example |
|---|---|---|
| `add` | `base + (value × stacks)` | `attackRange + (2 × 3)` = +6 range from 3 stacks |
| `multiply` | `base × (value × stacks)` | `baseDamage × (1.5 × 1)` = 50% more damage |
| `replace` | `value × stacks` | `elementAffinity = 3` (force Fire element) |

> Composition order: **add before multiply** — additive buffs are scaled by multipliers, producing a larger final value. See D6 in [TDD_Entity-Instance-System](TDD_Entity-Instance-System).

---

## GM Config Screen

The in-game config screen exposes:

1. **Config Browser**: Navigate domains, view default values and descriptions
2. **Override Manager**: Create/edit/activate override presets
3. **Instance Modifier Viewer**: Debug per-entity modifications (stacks, sources, expiry)
4. **Reset Panel**: Deactivate overrides and clear modifiers to restore factory defaults

---

## Quick Reference Cheatsheet

| System | Key Config Keys |
|---|---|
| **Inventory** | `inventory.starting_slots`, `inventory.base_weight_per_slot`, `inventory.max_bag_depth` |
| **Leveling** | `experience.base_xp`, `experience.xp_multiplier_per_level`, `experience.hard_level_cap` |
| **Towers** | `tower.base_detection_range`, `tower.base_damage`, `tower.attack_speed` |
| **Economy** | `economy.mine_spawn_rate`, `economy.resource_regen_rate`, `economy.gacha_pull_cost` |
| **Difficulty** | `difficulty.multiplier`, `difficulty.loot_quality_multiplier`, `hardcore.permadeath` |
| **Coordinates** | `grid.tile_width_in_pixels`, `grid.tile_height_in_pixels` |
