# TDD: Enum & Lookup Tables

> This document defines all enum and lookup tables used across SSTD. These tables replace TEXT columns with INTEGER FK references, eliminating typos and enabling cross-table validation.

---

## Design Principles

1. **Every enum is a table** — no CHECK constraints, no inline strings
2. **Natural key + integer ID** — `key TEXT UNIQUE` for human readability, `id INTEGER` for FK references
3. **Localization-ready** — `display_name_id` references `localization(id)` for i18n
4. **Shared enums** — when multiple tables need the same values, one enum table serves all
5. **Immutable at runtime** — enum tables are read-only; changes require schema migration

---

## Ownership Types

**Replaces:** `entity_instances.owner`, `entity_instances.captured_from`

```sql
CREATE TABLE ownership_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'player.1', 'player.2', 'enemy', 'neutral'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO ownership_types (key, description) VALUES
('player.1', 'First player (human or AI agent)'),
('player.2', 'Second player (multiplayer)'),
('enemy',    'Hostile entity (beasts, rival faction)'),
('neutral',  'Unaligned entity (NPCs, environmental)');
```

**Usage:**
```sql
-- entity_instances.owner
ALTER TABLE entity_instances ADD COLUMN owner_id INTEGER NOT NULL REFERENCES ownership_types(id);

-- entity_instances.captured_from
ALTER TABLE entity_instances ADD COLUMN captured_from_id INTEGER REFERENCES ownership_types(id);
```

---

## Entity State Types

**Replaces:** `entity_instances.state`

```sql
CREATE TABLE entity_state_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'active', 'disabled', 'destroyed'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO entity_state_types (key, description) VALUES
('active',    'Fully functional, can perform actions'),
('disabled',  'Temporarily non-functional (repairable)'),
('destroyed', 'Permanently non-functional (salvageable)');
```

**Usage:**
```sql
-- entity_instances.state
ALTER TABLE entity_instances ADD COLUMN state_id INTEGER NOT NULL REFERENCES entity_state_types(id);
```

---

## Config Domains

**Replaces:** `config_override_values.domain`, `entity_defs.config_domain`

```sql
CREATE TABLE config_domains (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'tower', 'trap', 'enemy', 'beast', 'exp', etc.
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO config_domains (key, description) VALUES
('tower',       'Tower configuration (stats, ranges, costs)'),
('trap',        'Trap configuration (damage, radius, cooldown)'),
('enemy',       'Enemy configuration (HP, speed, abilities)'),
('beast',       'Beast configuration (魔石 abilities)'),
('exp',         'Experience and leveling system'),
('difficulty',  'Difficulty scaling parameters'),
('inventory',   'Inventory and item system'),
('gacha',       'Gacha and rarity system'),
('combat',      'Combat elements and combos'),
('transport',   'Transport and logistics'),
('teleporter',  'Teleporter network'),
('waypoint',    'Waypoint routing'),
('multiplayer', 'Multiplayer and PvP settings'),
('training',    'Training Center and guild hall'),
('localization','Language and translation settings');
```

**Usage:**
```sql
-- config_override_values.domain
ALTER TABLE config_override_values ADD COLUMN domain_id INTEGER NOT NULL REFERENCES config_domains(id);

-- entity_defs.config_domain
ALTER TABLE entity_defs ADD COLUMN config_domain_id INTEGER REFERENCES config_domains(id);
```

---

## Modifier Categories

**Replaces:** `entity_def_modifier_slots.category`, `modifier_defs.category`

```sql
CREATE TABLE modifier_categories (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'defense', 'speed', 'status', 'element', etc.
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO modifier_categories (key, description) VALUES
('defense',  'Defense modifiers (armor, protection, shields)'),
('speed',    'Speed modifiers (movement, attack speed, acceleration)'),
('status',   'Status modifiers (stun, slow, poison, burn)'),
('element',  'Element modifiers (fire, ice, lightning, poison)'),
('buff',     'Positive status effects (haste, shield, regen)'),
('debuff',   'Negative status effects (weakness, vulnerability)'),
('damage',   'Damage modifiers (physical, magical, element)'),
('radius',   'Range and area modifiers (attack range, detection radius)'),
('capacity', 'Capacity modifiers (inventory, ammo, fuel)'),
('resource', 'Resource modifiers (cost reduction, yield bonus)');
```

**Usage:**
```sql
-- entity_def_modifier_slots.category
ALTER TABLE entity_def_modifier_slots ADD COLUMN category_id INTEGER NOT NULL REFERENCES modifier_categories(id);

-- modifier_defs.category
ALTER TABLE modifier_defs ADD COLUMN category_id INTEGER NOT NULL REFERENCES modifier_categories(id);
```

---

## Modifier Operations

**Replaces:** `modifier_defs.operation`

```sql
CREATE TABLE modifier_operations (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'add', 'multiply', 'replace'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO modifier_operations (key, description) VALUES
('add',      'Additive: result = base + value'),
('multiply', 'Multiplicative: result = base × value'),
('replace',  'Replacement: result = value (ignores base)');
```

**Usage:**
```sql
-- modifier_defs.operation
ALTER TABLE modifier_defs ADD COLUMN operation_id INTEGER NOT NULL REFERENCES modifier_operations(id);
```

---

## Modifier Sources

**Replaces:** `instance_modifiers.source`

```sql
CREATE TABLE modifier_sources (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'upgrade', 'buff', 'debuff', 'trait', 'environment'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO modifier_sources (key, description) VALUES
('upgrade',     'Permanent upgrade (skill tree, rank)'),
('buff',        'Temporary positive effect (spell, item)'),
('debuff',      'Temporary negative effect (enemy ability)'),
('trait',       'Innate characteristic (passive ability)'),
('environment', 'Environmental effect (weather, terrain)'),
('scenario',    'Scenario-specific modifier (event trigger)');
```

**Usage:**
```sql
-- instance_modifiers.source
ALTER TABLE instance_modifiers ADD COLUMN source_id INTEGER NOT NULL REFERENCES modifier_sources(id);
```

---

## Entity Classes

**Replaces:** `entity_defs.entity_class`

```sql
CREATE TABLE entity_classes (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'stationary', 'mobile', 'organic', 'trap', 'composite'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO entity_classes (key, description) VALUES
('stationary', 'Fixed position, no movement (towers, structures)'),
('mobile',     'Can move freely (vehicles, flying units)'),
('organic',    'Living entity (enemies, support staff, beasts)'),
('trap',       'Triggered by proximity (mines, spike traps)'),
('composite',  'Multi-part entity (teleporter pads, transport routes)');
```

**Usage:**
```sql
-- entity_defs.entity_class
ALTER TABLE entity_defs ADD COLUMN entity_class_id INTEGER NOT NULL REFERENCES entity_classes(id);
```

---

## Entity Types

**Replaces:** `entities.entity_type`

```sql
CREATE TABLE entity_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'tower', 'trap', 'structure', 'enemy', 'support_staff', 'player', 'beast'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO entity_types (key, description) VALUES
('tower',         'Defensive tower (attacks enemies)'),
('trap',          'Proximity-triggered hazard'),
('structure',     'Non-attacking building (wall, gate, storage)'),
('enemy',         'Hostile unit (beasts, rival faction)'),
('support_staff', 'Player-controlled support character'),
('player',        'Player character (hero unit)'),
('beast',         '魔石-summoned creature');
```

**Usage:**
```sql
-- entities.entity_type
ALTER TABLE entities ADD COLUMN entity_type_id INTEGER NOT NULL REFERENCES entity_types(id);
```

---

## Prerequisite Types

**Replaces:** `skill_node_prerequisites.prereq_type`

```sql
CREATE TABLE prereq_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'sp_cost', 'branch_progression', etc.
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO prereq_types (key, description) VALUES
('sp_cost',              'Spend skill points to unlock'),
('branch_progression',   'Requires X nodes in same branch'),
('tier_requirement',     'Requires specific tier reached'),
('rank_requirement',     'Requires support staff rank'),
('scenario_clear',       'Requires specific scenario completed'),
('hidden_threshold',     'Requires hidden metric value'),
('exp_bank_saturation',  'Requires ExP bank at capacity'),
('cross_entity_skill',   'Requires skill on different entity'),
('cross_entity_node',    'Requires specific node on different entity');
```

**Usage:**
```sql
-- skill_node_prerequisites.prereq_type
ALTER TABLE skill_node_prerequisites ADD COLUMN prereq_type_id INTEGER NOT NULL REFERENCES prereq_types(id);
```

---

## Link Types

**Replaces:** `teleporter_links.link_type`

```sql
CREATE TABLE link_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'bidirectional', 'unidirectional', 'bridge', 'endpoint'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO link_types (key, description) VALUES
('bidirectional',  'Two-way travel (A↔B)'),
('unidirectional', 'One-way travel (A→B only)'),
('bridge',         'Requires activation to travel'),
('endpoint',       'Terminal node (no outgoing links)');
```

**Usage:**
```sql
-- teleporter_links.link_type
ALTER TABLE teleporter_links ADD COLUMN link_type_id INTEGER NOT NULL REFERENCES link_types(id);
```

---

## Value Types

**Replaces:** `attribute_defs.value_type`

```sql
CREATE TABLE value_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'int', 'float', 'bool', 'enum'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO value_types (key, description) VALUES
('int',   'Integer value (0, 1, -5, 100)'),
('float', 'Floating-point value (0.5, 3.14, -1.0)'),
('bool',  'Boolean value (true/false, 1/0)'),
('enum',  'Enumerated value (references another enum table)');
```

**Usage:**
```sql
-- attribute_defs.value_type
ALTER TABLE attribute_defs ADD COLUMN value_type_id INTEGER NOT NULL REFERENCES value_types(id);
```

---

## Gacha Rarities

**Replaces:** inline rarity strings in gacha / Guild Hall (冒険者) systems: R, SR, SSR, UR.

Canonical schema + seed: [`gacha_rarities`](TDD_GM-Config#gacha-rarity-enum) in
TDD_GM-Config (single source). Seeded in the config store by population `005`.

```sql
-- Consumers reference it via FK:
-- guild_revive_cooldowns.rarity_id  INTEGER REFERENCES gacha_rarities(id)
```

---

## Cross-Reference Matrix

| Enum Table | Used By (Column) | TDD |
|------------|------------------|-----|
| `ownership_types` | `entity_instances.owner_id`, `entity_instances.captured_from_id` | Entity Instance |
| `entity_state_types` | `entity_instances.state_id` | Entity Instance |
| `config_domains` | `config_override_values.domain_id`, `entity_defs.config_domain_id` | GM Config, Entity Instance |
| `modifier_categories` | `entity_def_modifier_slots.category_id`, `modifier_defs.category_id` | Entity Instance |
| `modifier_operations` | `modifier_defs.operation_id` | Entity Instance |
| `modifier_sources` | `instance_modifiers.source_id` | Entity Instance |
| `entity_classes` | `entity_defs.entity_class_id` | Entity Instance |
| `entity_types` | `entities.entity_type_id` | Skill Dependency |
| `prereq_types` | `skill_node_prerequisites.prereq_type_id` | Skill Dependency |
| `link_types` | `teleporter_links.link_type_id` | Teleporter Network |
| `value_types` | `attribute_defs.value_type_id` | Entity Instance |
| `gacha_rarities` | `guild_revive_cooldowns.rarity_id` | GM Config (canonical), Training Center |

---

## Migration Notes

### On New Database

All enum tables are created during initial schema setup. No migration needed.

### On Existing Database

```sql
-- 1. Create enum tables
-- 2. Populate with existing TEXT values
-- 3. Add new INTEGER columns
-- 4. Migrate data: UPDATE ... SET new_col = (SELECT id FROM enum_table WHERE key = old_text_col)
-- 5. Drop old TEXT columns
-- 6. Add NOT NULL constraints
```

**Tool:** `migrate_enums.sh` — automates steps 2-6 for a given database file.

---

## Terrain Types

**Replaces:** `TerrainTile.terrain_type` string

```sql
CREATE TABLE terrain_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'ground', 'wall', 'air', 'water', 'spikes', 'bridge', 'tarpit'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO terrain_types (key, description) VALUES
('ground',  'Solid surface — walkable and buildable'),
('wall',    'Impassable vertical barrier'),
('air',     'Empty space — non-walkable, non-buildable'),
('water',   'Liquid — slow movement, non-buildable'),
('spikes',  'Hazard floor — damages entities on contact'),
('bridge',  'Walkable surface over air/water — buildable'),
('tarpit',  'Slow zone — heavy movement penalty'),
('lava',    'Lethal liquid — damages entities each tick'),
('ice',     'Slippery surface — reduced friction'),
('conveyor', 'Forced movement direction');
```

---

## Surface Types

**Replaces:** `TerrainTile.surface` string

```sql
CREATE TABLE surface_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'normal', 'ice', 'mud', 'conveyor_left', 'conveyor_right'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT,
    speed_modifier  REAL NOT NULL DEFAULT 1.0,
    glide_decay     REAL NOT NULL DEFAULT 0.80,  -- kinetic friction: along-surface speed fraction kept per tick
    static_friction_pps2 REAL NOT NULL DEFAULT 1200  -- tangential accel a stopped body resists
);

INSERT INTO surface_types (key, description, speed_modifier, glide_decay, static_friction_pps2) VALUES
('normal',         'Standard terrain', 1.0, 0.80, 1200),
('ice',            'Low friction — entities slide', 1.2, 0.85, 60),
('mud',            'Heavy movement penalty', 0.5, 0.60, 1800),
('conveyor_left',  'Forced movement left', 1.5, 0.80, 1200),
('conveyor_right', 'Forced movement right', 1.5, 0.80, 1200);
```

> **The two friction columns serve [TDD_Physics § Ground Contact & Friction Gliding](TDD_Physics#ground-contact--friction-gliding).**
> `glide_decay` is the per-tick fraction of along-surface speed kept while gliding unpowered; `static_friction_pps2` is the
> tangential acceleration a stopped body resists before it starts to slide. Ice's `glide_decay` is the same tuning as the
> existing `ice_friction_decay` GM key, so the two must not be set independently. Tarpit (a tile-affecting entity) and rail
> (a transport road tier) supply the same two terms for their own surfaces and are not `surface_types` rows.

> **Terrain surfaces vs transport road tiers are separate concerns** (issue #25):
> `surface_types` / code `SurfaceType` (`crates/sstd-core/src/terrain.rs`, currently
> `normal`/`ice`/`mud`) modify entity **movement** on a tile. The `conveyor_left` /
> `conveyor_right` rows are conveyor-system surfaces and will be added to `SurfaceType`
> when the conveyor system is implemented. The transport **road tiers** (Dirt -> Asphalt,
> hauler speed/fuel bonuses) belong to the transport system documented in
> [TDD_Transport-Infrastructure](TDD_Transport-Infrastructure#road-tiers-affects-haulers-carts-road-harvesters),
> NOT to `SurfaceType`.

---

## Hazard Types

**Replaces:** `TerrainTile.hazard` string

```sql
CREATE TABLE hazard_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'none', 'lava', 'spikes', 'poison', 'void', 'pit'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO hazard_types (key, description) VALUES
('none',         'No hazard'),
('lava',         'Burning damage each tick'),
('spikes',       'Contact damage'),
('poison',       'Damage-over-time effect'),
('void',         'Instant kill on contact'),
('pit',          'Fall damage — entity removed from screen');
```

---

## Zone Types

**Replaces:** `TerrainTile.zone` string

```sql
CREATE TABLE zone_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'normal', 'no_build', 'safe_zone', 'spawn_zone', 'pvp_zone'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO zone_types (key, description) VALUES
('normal',     'No special rules'),
('no_build',   'Towers and traps cannot be placed here'),
('safe_zone',  'No damage — entity invulnerable while in zone'),
('spawn_zone', 'Enemy spawn area — outside player build range'),
('pvp_zone',   'Player-vs-player enabled');
```

---

## Biome Types

**Replaces:** `CorridorDefinition.biome`, `Screen.biome` string

```sql
CREATE TABLE biome_types (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,        -- 'grassland', 'cave', 'dungeon', 'volcano', 'crystal', 'factory'
    display_name_id TEXT REFERENCES localization(id),
    description     TEXT
);

INSERT INTO biome_types (key, description) VALUES
('grassland', 'Surface open terrain — moderate cover'),
('cave',      'Underground tunnels — tight corridors, low ceiling'),
('dungeon',   'Enclosed structured rooms — complex geometry'),
('volcano',   'Lava-filled chambers — hazard-heavy'),
('crystal',   'Reflective caverns — line-of-sight twists'),
('factory',   'Industrial interior — conveyor belts, machinery');
```

> Canonical gameplay biome enum (matches `BiomeType` in `crates/sstd-core/src/terrain.rs`).
> The GDD art palette ([GDD_Art-Direction](GDD_Art-Direction#biome-palette)) is a separate
> **visual** taxonomy with an explicit palette->biome mapping — do not rename gameplay
> biomes to art-palette names. Reconciliation: issue #24.
