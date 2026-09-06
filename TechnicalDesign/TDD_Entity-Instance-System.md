# TDD: Entity Instance System

> This document defines how SSTD entities are templated via GM-Config, modified by generic modifiers, and instantiated at runtime with per-instance metadata.

---

## Problem Statement

SSTD has multiple entity types (towers, traps, mobile weapons, enemies, support staff, beasts) that share overlapping attributes but differ in behavior. The game needs:

1. **Shared defaults** — a Ballista tower defined once, not cloned per instance
2. **Per-instance deltas** — Tower #5 has +3 moral from guards, Tower #7 does not
3. **Generic modifiers** — `modifier.defense.hero.moral` applies to towers, catapults, and walls alike
4. **Lifecycle management** — buffs expire, upgrades persist, debuffs tick down

The goal: **config templates are blueprints, instances are deltas, modifiers are the glue.**

---

## Architecture Overview

<details><summary>PlantUML Source</summary>

```plantuml
@startuml
skinparam packageStyle rectangle

package "Layer 1: Config Templates (GM-Config)" {
  [entity_defs] as ED
  [entity_def_attributes] as EDA
  [entity_def_modifier_slots] as EDMS
  [modifier_defs] as MD
  [attribute_defs] as AD
}

package "Layer 2: Instance Registry" {
  [entity_instances] as EI
  [instance_modifiers] as IM
  [instance_status] as IS
}

package "Layer 3: Runtime Resolution" {
  [resolver] as R
  [resolved_values] as RV
}

ED --> R : base attributes
EDA --> R : default values
EDMS --> R : slot categories + priority
MD --> R : modifier definitions
AD --> R : attribute metadata
EI --> R : instance identity
IM --> R : per-instance overrides
IS --> R : current HP/MP/etc

R --> RV

@enduml
```

</details>

![Architecture Overview](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/tdd-entity-instance/arch-overview.png)

### Data Flow

```
1. Designer defines: entity_def "tower.ballista" with base attributes
2. Designer defines: modifier_def "modifier.defense.hero.moral" (additive, +1 per stack)
3. Player places tower at tile (10, 3) → entity_instance #31 created
4. Guard unit assigned → instance_modifier added: moral +3
5. Resolver reads: base(5) + override(0) + modifier(+3) = 8
6. Buff expires after 30s → modifier removed → resolver reads: base(5) + override(0) = 5
```

---

## Entity Autonomy & Override Model

Every entity has **two layers of behavior control**:

```
                  ┌─────────────────────────────┐
                  │     Override Layer           │
                  │  (gRPC action / direct cmd)  │
                  │  Active? → suspend auto      │
                  │  Inactive → pass through     │
                  └──────────┬──────────────────┘
                             │
                  ┌──────────▼──────────────────┐
                  │  Autonomous Layer            │
                  │  (built-in, minimal, cheap)  │
                  │  patrol / attack-nearest /   │
                  │  flee / detonate / follow    │
                  └─────────────────────────────┘
```

### Autonomous Layer (Default)

Every entity runs a **minimal behavior script** by default — simple FSM, no complex pathfinding or planning:

| Entity Type | Default Behavior | CPU Cost |
|-------------|-----------------|----------|
| Tower | `attack_nearest_in_range` | O(1) per tick |
| Enemy | `patrol_waypoints → attack_tower_on_path` | O(waypoints) per tick |
| Mine | `detonate_on_proximity(radius)` | O(entities_in_radius) on spawn |
| Teleporter pad | `idle (wait for overlap)` | O(1) on overlap event |
| Gate/Door | `locked (state machine)` | O(1), event-triggered |
| Crate/Barrel | `idle (destroy on damage)` | O(1), event-triggered |

These scripts are:
- **Per-entity** — each entity def can specify a `behavior_script` (TypeScript or JSON) that defines its behavior FSM. If omitted, the engine uses a class-default hardcoded behavior.
- **Simple/trivial** — scripts define basic FSM transitions (movement mode, targeting priority, action triggers). Heavy orchestration (wave composition, economy) lives in the AI Director, not per-entity scripts.
- **Cheap** — no allocation, no coroutines, no GC pressure
- **Deterministic** — same inputs → same outputs every frame

### Override Layer (Explicit gRPC Action)

A player or AI agent can **override** the autonomous behavior at any time via gRPC:

```protobuf
// EntityService — direct control overrides
rpc MoveEntity(MoveRequest) returns (Empty);               // "go to (x,y)" — suspends patrol
rpc SetEntityTarget(TargetRequest) returns (Empty);         // "attack that entity"
rpc SetEntityState(StateRequest) returns (Empty);           // "switch to state: idle/flee/aggro"

// BehaviorService — behavior overrides
rpc SetBehavior(BehaviorRequest) returns (Empty);           // "run this behavior instead"
rpc ClearBehavior(EntityId) returns (Empty);                // "resume autonomous default"
```

When an override is active:
1. The autonomous layer is **suspended** (not killed — state preserved)
2. The engine executes the override command until completion or explicit `ClearBehavior`
3. On completion/failure/clear, the entity **resumes** its autonomous behavior from where it left off

### Priority & Conflict Resolution

| Priority | Controller | Override Duration |
|----------|-----------|-------------------|
| 1 (highest) | **GM** (`AdminService`) | Until cleared |
| 2 | **AI Agent** (`BehaviorService`) | Until clear or behavior completes |
| 3 | **Player** (UI → `EntityService`) | Until release (mouse release, deselect) |
| 4 (default) | **Autonomous** (engine script) | Always — lowest priority, fallback |

```
Example: Enemy ogre patrolling (auto)
  → AI agent: SetBehavior(ogre, "chase_player")
  → Ogre chases instead of patrolling (auto suspended)
  → AI agent: ClearBehavior(ogre)
  → Ogre resumes patrol from last waypoint (auto restored)
```

### Design Rules

| # | Rule | Rationale |
|---|------|-----------|
| **A1** | Autonomous behaviors are always CPU-cheap | Entity count scales to hundreds; complex AI is for AI Director, not per-entity |
| **A2** | Override always restores autonomous state | Player/AI action is temporary; entity never gets stuck |
| **A3** | Entity behaviors are TypeScript scripts — Rust calls TS as callbacks per nextTurn | TS compiled to JS runs in embedded runtime (QuickJS). Scripts must execute in <1ms — profiler logs warning if exceeded. Heavy ops (spatial queries, pathfinding) handled by Rust engine, not scripts. |
| **A4** | Autonomous behavior is deterministic | Same initial conditions → same outcome; essential for test-play and replay |
| **A5** | Override operations are gRPC calls | Same interface for human UI and AI agents — consistent, auditable, rate-limited |

---

### Entity Definitions

Each entity type has a **template row** in `entity_defs`. This is the blueprint — never cloned, always referenced.

> **Enum FK pattern:** All TEXT columns that represent fixed sets (entity_class, config_domain, state, owner, etc.) are replaced with INTEGER FK references to enum tables. See [TDD_Enum-Tables](TDD_Enum-Tables) for full schema.

```sql
### Entity Definition Schema (with Script Support)

```sql
CREATE TABLE entity_defs (
    id                INTEGER PRIMARY KEY,
    entity_key        TEXT NOT NULL UNIQUE,              -- 'tower.ballista', 'trap.mine', 'enemy.ogre'
    entity_class_id   INTEGER NOT NULL REFERENCES entity_classes(id),  -- ENUM: stationary, mobile, organic, trap, composite
    config_domain_id  INTEGER REFERENCES config_domains(id),           -- ENUM: tower, trap, enemy, beast, etc.
    script_name       TEXT,                              -- path to .ts behavior script (nullable)
    created_at        DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Entity Default Attributes (Normalized)

Default attribute values are stored in a junction table, not JSON. This prevents typos, enforces FK integrity against `attribute_defs`, and makes queries like "all entities with attackRange > 5" straightforward.

```sql
CREATE TABLE entity_def_attributes (
    entity_def_id   INTEGER NOT NULL REFERENCES entity_defs(id),
    attribute_key   TEXT NOT NULL REFERENCES attribute_defs(attribute_key),
    default_value   TEXT NOT NULL,
    PRIMARY KEY (entity_def_id, attribute_key)
);
```

### Entity Modifier Slots (Normalized)

Which modifier categories an entity type can receive, with per-category priority for resolution ordering. This prevents invalid modifier assignments and controls category-level composition order.

```sql
CREATE TABLE entity_def_modifier_slots (
    entity_def_id   INTEGER NOT NULL REFERENCES entity_defs(id),
    category_id     INTEGER NOT NULL REFERENCES modifier_categories(id),  -- ENUM: defense, speed, status, element, etc.
    priority        INTEGER DEFAULT 100,           -- category-level sort order (lower = applied first)
    PRIMARY KEY (entity_def_id, category_id)
);
```

> **Why priority on slots?** A tower might want defense modifiers resolved before speed modifiers. A hero might want status before defense. This gives designers control over category-level ordering without touching individual modifier priorities.

#### Example: entity_defs rows

```sql
INSERT INTO entity_defs (entity_key, entity_class_id, config_domain_id) VALUES
('tower.ballista', (SELECT id FROM entity_classes WHERE key = 'stationary'), (SELECT id FROM config_domains WHERE key = 'tower')),
('enemy.ogre',     (SELECT id FROM entity_classes WHERE key = 'organic'),    (SELECT id FROM config_domains WHERE key = 'enemy')),
('trap.mine',      (SELECT id FROM entity_classes WHERE key = 'trap'),       (SELECT id FROM config_domains WHERE key = 'trap'));
```

#### Example: entity_def_attributes rows

```sql
-- tower.ballista defaults
INSERT INTO entity_def_attributes (entity_def_id, attribute_key, default_value) VALUES
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'attackRange',     '8'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'visionRange',     '10'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'guardRadius',     '12'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'firingRate',      '1.0'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'hitPoints',       '500'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'shieldHP',        '100'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'ammoCapacity',    '50'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'manaCostPerShot', '2'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'elementAffinity', '0'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'debuffMultiplier','1.0'),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 'protection',      '0.0');

-- enemy.ogre defaults
INSERT INTO entity_def_attributes (entity_def_id, attribute_key, default_value) VALUES
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), 'hitPoints',       '800'),
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), 'moveSpeed',       '1.0'),
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), 'damage',          '50'),
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), 'armor',           '20'),
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), 'elementAffinity', '0');

-- trap.mine defaults
INSERT INTO entity_def_attributes (entity_def_id, attribute_key, default_value) VALUES
((SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'), 'damage',          '200'),
((SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'), 'radius',          '2'),
((SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'), 'capacity',        '1'),
((SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'), 'detectionRadius', '3');

-- tower.ballista modifier slots (defense resolved first, then speed, status, element)
INSERT INTO entity_def_modifier_slots (entity_def_id, category_id, priority) VALUES
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), (SELECT id FROM modifier_categories WHERE key = 'defense'),  100),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), (SELECT id FROM modifier_categories WHERE key = 'speed'),    200),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), (SELECT id FROM modifier_categories WHERE key = 'status'),   300),
((SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), (SELECT id FROM modifier_categories WHERE key = 'element'),  400);

-- enemy.ogre modifier slots (buff first, then debuff, status)
INSERT INTO entity_def_modifier_slots (entity_def_id, category_id, priority) VALUES
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), (SELECT id FROM modifier_categories WHERE key = 'buff'),    100),
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), (SELECT id FROM modifier_categories WHERE key = 'debuff'),  200),
((SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'), (SELECT id FROM modifier_categories WHERE key = 'status'),  300);

-- trap.mine modifier slots (damage, then radius)
INSERT INTO entity_def_modifier_slots (entity_def_id, category_id, priority) VALUES
((SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'), (SELECT id FROM modifier_categories WHERE key = 'damage'),  100),
((SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'), (SELECT id FROM modifier_categories WHERE key = 'radius'),  200);
```

### Attribute Definitions

Attributes are metadata about what each config key means, its type, and valid range.

```sql
CREATE TABLE attribute_defs (
    id              INTEGER PRIMARY KEY,
    attribute_key   TEXT NOT NULL UNIQUE,                    -- 'attackRange', 'hitPoints'
    value_type_id   INTEGER NOT NULL REFERENCES value_types(id),  -- ENUM: int, float, bool, enum
    min_value       REAL,
    max_value       REAL,
    unit            TEXT,                                    -- 'slots', 'hp', 'shots/sec', NULL
    description_id  TEXT REFERENCES localization(id)
);
```

#### Example Rows

```sql
INSERT INTO attribute_defs (attribute_key, value_type_id, min_value, max_value, unit) VALUES
('attackRange',     (SELECT id FROM value_types WHERE key = 'int'),   1,    64,   'slots'),
('visionRange',     (SELECT id FROM value_types WHERE key = 'int'),   1,    64,   'slots'),
('guardRadius',     (SELECT id FROM value_types WHERE key = 'int'),   1,    64,   'slots'),
('firingRate',      (SELECT id FROM value_types WHERE key = 'float'), 0.1,  10.0, 'shots/sec'),
('hitPoints',       (SELECT id FROM value_types WHERE key = 'int'),   1,    9999, 'hp'),
('shieldHP',        (SELECT id FROM value_types WHERE key = 'int'),   0,    9999, 'hp'),
('ammoCapacity',    'int',   1,    9999, NULL),
('manaCostPerShot', 'int',   1,    100,  NULL),
('elementAffinity', 'int',   0,    12,   NULL),
('debuffMultiplier','float', 0.0,  10.0, NULL),
('protection',      'float', 0.0,  1.0,  NULL),
('moveSpeed',       'float', 0.1,  10.0, NULL),
('damage',          'int',   0,    9999, NULL),
('armor',           'int',   0,    9999, NULL),
('capacity',        'int',   1,    100,  NULL),
('radius',          'int',   1,    32,   'slots');
```

### Modifier Definitions

Modifiers are **generic, reusable** — a single modifier can apply to multiple entity types.

```sql
CREATE TABLE modifier_defs (
    id              INTEGER PRIMARY KEY,
    modifier_key    TEXT NOT NULL UNIQUE,                     -- 'modifier.defense.hero.moral'
    category_id     INTEGER NOT NULL REFERENCES modifier_categories(id),  -- ENUM: defense, speed, status, element, etc.
    operation_id    INTEGER NOT NULL REFERENCES modifier_operations(id),   -- ENUM: add, multiply, replace
    base_value      REAL NOT NULL,                           -- value per stack
    priority        INTEGER DEFAULT 100,                     -- sort order within same operation (lower = first)
    max_stacks      INTEGER DEFAULT 1,                       -- how many times this can stack
    duration_sec    INTEGER,                                 -- NULL = permanent until removed
    description_id  TEXT REFERENCES localization(id)
);
```

#### Example Rows

```sql
INSERT INTO modifier_defs (modifier_key, category_id, operation_id, base_value, priority, max_stacks, duration_sec) VALUES
('modifier.defense.hero.moral',      (SELECT id FROM modifier_categories WHERE key = 'defense'), (SELECT id FROM modifier_operations WHERE key = 'add'),      1,    100, 5,   NULL),
('modifier.defense.iron_wall',       (SELECT id FROM modifier_categories WHERE key = 'defense'), (SELECT id FROM modifier_operations WHERE key = 'multiply'), 1.5,  200, 1,   NULL),
('modifier.speed.global.haste',      (SELECT id FROM modifier_categories WHERE key = 'speed'),   (SELECT id FROM modifier_operations WHERE key = 'add'),      2,    100, 3,   30),
('modifier.status.poison.tick',      (SELECT id FROM modifier_categories WHERE key = 'status'),  (SELECT id FROM modifier_operations WHERE key = 'add'),      5,    100, 10,  20),
('modifier.element.fire.ignite',     (SELECT id FROM modifier_categories WHERE key = 'element'), (SELECT id FROM modifier_operations WHERE key = 'replace'),  1,    100, 1,   15),
('modifier.debuff.weakness.strike',  (SELECT id FROM modifier_categories WHERE key = 'status'),  (SELECT id FROM modifier_operations WHERE key = 'multiply'), 0.8,  200, 3,   25);
```

#### Modifier Key Namespace

```
modifier.{category}.{context}.{name}

modifier.defense.hero.moral        (hero nearby gives defense)
modifier.defense.iron_wall         (iron wall upgrade)
modifier.speed.global.haste        (temporary speed buff)
modifier.status.poison.tick        (poison DoT)
modifier.element.fire.ignite       (fire element application)
modifier.debuff.weakness.strike    (weakness debuff)
```

---

## Layer 2: Instance Registry

### Entity Instances

When an entity is placed in the world, an **instance row** is created. This stores only the identity and position — not the attribute values (those are resolved at runtime).

> **Ownership FK:** `owner_id` and `captured_from_id` reference `ownership_types(id)` — an enum table with values like `player.1`, `player.2`, `enemy`, `neutral`. This enables multiplayer ownership tracking.

```sql
CREATE TABLE entity_instances (
    id                INTEGER PRIMARY KEY,
    instance_key      TEXT NOT NULL UNIQUE,                    -- 'tower#31', 'enemy#102', 'trap#55'
    entity_def_id     INTEGER NOT NULL REFERENCES entity_defs(id),
    world_tile_x      INTEGER,                                 -- NULL if mobile/off-grid
    world_tile_y      INTEGER,                                 -- NULL if mobile/off-grid
    flip_y            BOOLEAN DEFAULT 0,                       -- ceiling-mounted towers
    state_id          INTEGER NOT NULL REFERENCES entity_state_types(id),  -- ENUM: active, disabled, destroyed
    is_active         BOOLEAN NOT NULL DEFAULT 1,              -- lifecycle flag (soft delete)
    owner_id          INTEGER NOT NULL REFERENCES ownership_types(id),     -- ENUM: player.1, player.2, enemy, neutral
    spawned_at        DATETIME DEFAULT CURRENT_TIMESTAMP,
    expires_at        DATETIME,                                -- NULL = permanent
    captured_at       DATETIME,                                -- when ownership transferred
    captured_from_id  INTEGER REFERENCES ownership_types(id)   -- ENUM: previous owner
);
```

> **`state` vs `is_active`:** These are independent dimensions.
> - `state` = gameplay status: is the tower functional, disabled, destroyed, or captured?
> - `is_active` = lifecycle: is this instance still relevant to the game world?
>
> A destroyed tower has `state='destroyed'` but `is_active=1` — it's physically present, blocks paths, and can be repaired or captured. An expired projectile has `state='destroyed'` and `is_active=0` — it's gone. Deactivating (`is_active=0`) is for cleanup; changing `state` is for gameplay.

#### Example Rows

```sql
INSERT INTO entity_instances (instance_key, entity_def_id, world_tile_x, world_tile_y, flip_y, state_id, is_active, owner_id) VALUES
('tower#31', (SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 10, 3, 0, (SELECT id FROM entity_state_types WHERE key = 'active'),    1, (SELECT id FROM ownership_types WHERE key = 'player.1')),
('tower#32', (SELECT id FROM entity_defs WHERE entity_key = 'tower.ballista'), 12, 3, 0, (SELECT id FROM entity_state_types WHERE key = 'active'),    1, (SELECT id FROM ownership_types WHERE key = 'player.1')),
('enemy#102',(SELECT id FROM entity_defs WHERE entity_key = 'enemy.ogre'),     NULL, NULL, 0, (SELECT id FROM entity_state_types WHERE key = 'active'), 1, (SELECT id FROM ownership_types WHERE key = 'enemy')),
('trap#55',  (SELECT id FROM entity_defs WHERE entity_key = 'trap.mine'),      8, 5, 0, (SELECT id FROM entity_state_types WHERE key = 'active'),     1, (SELECT id FROM ownership_types WHERE key = 'player.1'));

-- Tower #31 is destroyed but still physically present (repairable)
UPDATE entity_instances SET state_id = (SELECT id FROM entity_state_types WHERE key = 'destroyed') WHERE instance_key = 'tower#31';

-- Projectile expired — deactivate for cleanup
UPDATE entity_instances SET is_active = 0 WHERE instance_key = 'projectile#204';

-- Enemy repairs disabled player tower (Hard mode) — ownership transfers
-- Tower goes back to 'active' state, but owner changes to 'enemy'
UPDATE entity_instances
SET state_id = (SELECT id FROM entity_state_types WHERE key = 'active'),
    owner_id = (SELECT id FROM ownership_types WHERE key = 'enemy'),
    captured_at = datetime('now'),
    captured_from_id = (SELECT id FROM ownership_types WHERE key = 'player.1')
WHERE instance_key = 'tower#32' AND state_id = (SELECT id FROM entity_state_types WHERE key = 'disabled');

-- Player reclaims enemy-held tower — ownership restored
UPDATE entity_instances
SET state_id = (SELECT id FROM entity_state_types WHERE key = 'active'),
    owner_id = (SELECT id FROM ownership_types WHERE key = 'player.1'),
    captured_at = NULL,
    captured_from_id = NULL
WHERE instance_key = 'tower#32' AND owner_id = (SELECT id FROM ownership_types WHERE key = 'enemy');

-- Query all player-owned entities (for ExP distribution, targeting, etc.)
SELECT * FROM entity_instances WHERE owner_id = (SELECT id FROM ownership_types WHERE key = 'player.1') AND is_active = 1;
```

### Instance Modifiers

Modifiers are attached to specific instances. Multiple rows per modifier_def are allowed — each row represents one stack/source, enabling per-stack expiry and full traceability.

```sql
CREATE TABLE instance_modifiers (
    id              INTEGER PRIMARY KEY,
    instance_id     INTEGER NOT NULL REFERENCES entity_instances(id),
    modifier_def_id INTEGER NOT NULL REFERENCES modifier_defs(id),
    source_id       INTEGER NOT NULL REFERENCES modifier_sources(id),  -- ENUM: upgrade, buff, debuff, trait, environment, scenario
    is_active       BOOLEAN NOT NULL DEFAULT 1,    -- lifecycle flag (soft delete)
    applied_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    expires_at      DATETIME                      -- NULL = permanent
);
```

> **Why multiple rows instead of a stacks column?** Each stack can have its own `expires_at`. When guard 1 moves away, only that stack drops — guard 2 and 3 remain. This creates deeper strategic decisions: positioning guards matters, losing one guard doesn't wipe all buffs, and the player can reason about individual buff sources. Effective stacks = `COUNT(*)` grouped by instance + modifier_def.

#### Example Rows

```sql
-- Tower #31 has moral +3 from 3 guards (each with independent expiry)
INSERT INTO instance_modifiers (instance_id, modifier_def_id, source_id, expires_at) VALUES
(31, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.defense.hero.moral'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+30 seconds')),
(31, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.defense.hero.moral'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+45 seconds')),
(31, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.defense.hero.moral'), (SELECT id FROM modifier_sources WHERE key = 'environment'), NULL);

-- Tower #31 also has a haste buff
INSERT INTO instance_modifiers (instance_id, modifier_def_id, source_id, expires_at) VALUES
(31, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.speed.global.haste'), (SELECT id FROM modifier_sources WHERE key = 'buff'), datetime('now', '+30 seconds'));

-- Enemy #102 has poison DoT ticking (5 stacks from 5 different poison sources)
INSERT INTO instance_modifiers (instance_id, modifier_def_id, source_id, expires_at) VALUES
(102, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.status.poison.tick'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+20 seconds')),
(102, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.status.poison.tick'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+20 seconds')),
(102, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.status.poison.tick'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+20 seconds')),
(102, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.status.poison.tick'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+20 seconds')),
(102, (SELECT id FROM modifier_defs WHERE modifier_key = 'modifier.status.poison.tick'), (SELECT id FROM modifier_sources WHERE key = 'environment'), datetime('now', '+20 seconds'));
```

#### Effective Stacks Calculation

```sql
-- Count active stacks for a given instance + modifier
SELECT
    im.instance_id,
    md.modifier_key,
    COUNT(*) AS effective_stacks,
    COUNT(*) * md.base_value AS total_value
FROM instance_modifiers im
JOIN modifier_defs md ON im.modifier_def_id = md.id
WHERE im.instance_id = :instance_id
  AND im.is_active = 1
  AND (im.expires_at IS NULL OR im.expires_at > datetime('now'))
GROUP BY im.instance_id, im.modifier_def_id;
```

### Instance Status (Current HP/MP/etc)

Runtime mutable state — changes every frame/tick. Separated from modifiers because these are **current values**, not deltas. Position (pos_x, pos_y, velocity) is **not stored here** — it lives in the game engine's memory and is never persisted to the DB (see Design Decision D9).

```sql
CREATE TABLE instance_status (
    instance_id     INTEGER PRIMARY KEY REFERENCES entity_instances(id),
    current_hp      INTEGER,
    current_mp      INTEGER,
    current_stamina INTEGER,                      -- NULL for mechanical entities
    last_action_at  DATETIME,
    kill_count      INTEGER DEFAULT 0
);
```

---

## Layer 3: Runtime Resolution

### Resolution Formula

For any attribute `A` on instance `I`:

```
resolved_value(I, A) =
    base_value(entity_def_attributes.default_value)
      → × override_multiplier(override_domain, A)     -- if active override exists
      → + override_addend(override_domain, A)          -- if active override exists
      → apply_modifiers(base × override_mult + override_add, modifiers_for(I, A))
```

### Modifier Composition Order

When multiple modifiers target the same attribute on the same instance:

```
1. Collect all active instance_modifiers where modifier_def.category matches the attribute's category
   (exclude rows where is_active = 0 OR expires_at < now)
2. Group by modifier_def_id to get effective_stacks = COUNT(*)
3. Sort by: modifier_defs.priority ASC, MIN(instance_modifiers.id) ASC
   (lower priority first; same priority = first-applied wins)
4. Apply in order:

   result = base
   for mod in sorted_modifier_groups:
       effective_value = mod.base_value × mod.effective_stacks
       if mod.operation == 'add':      result += effective_value
       if mod.operation == 'multiply': result *= effective_value
       if mod.operation == 'replace':  result  = effective_value
   return result
```

> **Why add before multiply?** Additive buffs applied first are then scaled by multipliers, producing a larger final value than the reverse. Example: base=5, add=+3, multiply=×1.5 → `(5+3)×1.5 = 12` vs `(5×1.5)+3 = 10.5`. This rewards players for stacking flat buffs before multipliers — a deliberate design choice that makes additive sources (guard moral, upgrade ranks) more impactful when combined with multiplicative sources (iron wall, enchanted plate).

### Example Resolution

```
Tower #31, attribute: defense

Base (from entity_def_attributes):          5
Override (active "hell_mode"):              ×1.5

Active modifiers (before grouping):
  instance_modifiers rows:
    (31, 'modifier.defense.hero.moral', source='guard_1', priority=100)
    (31, 'modifier.defense.hero.moral', source='guard_2', priority=100)
    (31, 'modifier.defense.hero.moral', source='guard_3', priority=100)
    (31, 'modifier.defense.iron_wall',  source='upgrade', priority=200)

After grouping:
  modifier.defense.hero.moral: effective_stacks=3, base_value=1, total=+3 (priority=100)
  modifier.defense.iron_wall:  effective_stacks=1, base_value=1.5, total=×1.5 (priority=200)

Resolution:
  result = 5                          (base)
  result = 5 × 1.5 = 7.5             (override: hell_mode)
  result = 7.5 + 3 = 10.5            (add: moral, 3 stacks × 1 = +3, priority=100)
  result = 10.5 × 1.5 = 15.75        (multiply: iron_wall, 1 stack × 1.5 = ×1.5, priority=200)

Final defense = 15.75
```

> **Per-stack expiry in action:** If guard_1 moves away (expires_at reached), only that row is deleted. Effective stacks drop from 3 to 2. New resolution: `(7.5 + 2) × 1.5 = 14.25`. The other two guards' contributions remain intact.

### Lifecycle: Modifier Expiry

When `instance_modifiers.expires_at` is reached:

1. Remove the modifier row
2. Recalculate resolved value for affected attributes
3. If the entity's state depends on the modifier (e.g., poison killing at 0 HP), trigger state change

This means **no `updated_at` on config tables** — modifiers are the only source of runtime change, and they self-expire.

---

## Entity Classification

### Class Hierarchy

```
entity_class
├── stationary        (world_tile_x, world_tile_y required; no movement)
│   ├── tower         (attackRange, visionRange, guardRadius, firingRate)
│   ├── trap          (capacity, detectionRadius)
│   └── structure     (barrier, wall, gate)
├── mobile            (world_tile_x, world_tile_y NULL; has moveSpeed, pathing)
│   ├── vehicle       (ammoCapacity, manaCostPerShot; no INT, no STA)
│   ├── beast         (has INT; no STA; can be healed)
│   └── projectile    (damage, speed, element; no HP)
├── organic           (has HP, MP, INT, STA, ExP)
│   ├── hero          (魔王, support staff; permadeath)
│   ├── adventurer    (冒険者; revive on death)
│   ├── soldier       (Training Center units; disposable)
│   └── enemy         (humanoid enemies; gain group ExP)
└── composite         (contains other entities)
    ├── convoy        (ordered list of entities)
    └── wave          (list of convoys)
```

### Attribute Matrix by Class

| Attribute | stationary | mobile | organic | Notes |
|---|---|---|---|---|
| `world_tile_x`, `world_tile_y` | **required** | NULL | NULL (or position) | Stationary entities are grid-locked |
| `flip_y` | ✓ | ✗ | ✗ | Ceiling-mounted towers |
| `hitPoints` | ✓ | ✓ | ✓ | All entities have HP |
| `shieldHP` | ✓ | ✗ | ✗ | Only towers have shields |
| `moveSpeed` | ✗ | **required** | ✓ | Organic units can move |
| `firingRate` | ✓ | ✓ | ✓ | Attack speed |
| `attackRange` | ✓ | ✓ | ✓ | Engagement distance |
| `visionRange` | ✓ | ✓ | ✓ | Detection distance |
| `guardRadius` | ✓ | ✗ | ✗ | Only towers command units |
| `ammoCapacity` | ✓ | ✓ | ✗ | 魔石 fuel gauge |
| `manaCostPerShot` | ✓ | ✓ | ✗ | 魔石 consumption |
| `elementAffinity` | ✓ | ✓ | ✓ | Element type |
| `debuffMultiplier` | ✓ | ✓ | ✓ | Debuff strength |
| `protection` | ✓ | ✓ | ✓ | Damage reduction |
| `damage` | ✓ | ✓ | ✓ | Attack power |
| `armor` | ✓ | ✓ | ✓ | Damage reduction |
| `capacity` | ✓ (trap) | ✗ | ✗ | Trap uses before depletion |
| `detectionRadius` | ✓ (trap) | ✗ | ✗ | Trap detection range |
| `INT` | ✗ | ✗ | **required** | Organic only |
| `STA` | ✗ | ✗ | **required** | Organic only (not mechanical) |
| `ExP` | ✗ | ✗ | ✓ | Organic only (not vehicles/beasts) |

### Validation Rule

When creating an `entity_instance`, validate that the `entity_class` supports the required attributes:

```sql
-- Verify all required attributes exist for this entity class
SELECT ad.attribute_key
FROM attribute_defs ad
WHERE ad.attribute_key IN ('world_tile_x', 'world_tile_y')  -- required for stationary
  AND NOT EXISTS (
      SELECT 1 FROM entity_def_attributes eda
      WHERE eda.entity_def_id = :entity_def_id
        AND eda.attribute_key = ad.attribute_key
  );
```

---

## Instance Creation Flow

<details><summary>PlantUML Source</summary>

```plantuml
@startuml
start

:Player places tower at tile (10, 3);

:Look up entity_def for "tower.ballista";
note right: Reads base attributes\nfrom entity_def_attributes table

:Create entity_instance row;
note right: instance_key = "tower#31"\nworld_tile_x = 10, world_tile_y = 3\nstate = 'active'

:Create instance_status row;
note right: current_hp = 500 (base)\ncurrent_mp = 50 (base)

:Check for auto-applied modifiers;
note right: Does "tower.ballista"\nhave any entity_def_modifier_slots\nthat auto-apply?

if (auto-modifiers exist?) then (yes)
  :Insert instance_modifiers rows;
else (no)
endif

:Resolve all attributes;
note right: For each attribute in entity_def.attributes:\n  base → override → modifiers → final

:Entity is live;

stop
@enduml
```

</details>

![Instance Creation Flow](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/tdd-entity-instance/instance-creation.png)

---

## Modifier Slot System

The `entity_def_modifier_slots` junction table defines which **categories** of modifiers an entity type can receive, and in what order. This prevents invalid modifier assignments and controls category-level composition order.

```
entity_def_modifier_slots for tower.ballista:
  defense  (priority=100)  → modifier.defense.* ✓
  speed    (priority=200)  → modifier.speed.* ✓
  status   (priority=300)  → modifier.status.* ✓
  element  (priority=400)  → modifier.element.* ✓
  debuff                ✗  → NOT in tiles, rejected
```

### Slot Assignment Rules

| Entity Class | Allowed Modifier Slots (priority) |
|---|---|
| `stationary.tower` | `defense(100)`, `speed(200)`, `status(300)`, `element(400)` |
| `stationary.trap` | `damage(100)`, `radius(200)`, `status(300)` |
| `mobile.vehicle` | `speed(100)`, `defense(200)`, `element(300)` |
| `mobile.beast` | `speed(100)`, `defense(200)`, `status(300)`, `element(400)` |
| `organic.hero` | `all` (heroes can receive any modifier — slots are per-entity_def) |
| `organic.enemy` | `buff(100)`, `debuff(200)`, `status(300)` |

### Validation on Modifier Application

```sql
-- Before inserting into instance_modifiers:
-- 1. Check modifier_def.category_id exists in entity_def_modifier_slots for this entity_def
-- 2. Check current active stacks < modifier_def.max_stacks
-- 3. Check instance is active and in a valid state

-- Pseudocode
WITH current_stacks AS (
    SELECT COUNT(*) AS cnt
    FROM instance_modifiers im
    WHERE im.instance_id = :instance_id
      AND im.is_active = 1
      AND im.modifier_def_id = (SELECT id FROM modifier_defs WHERE modifier_key = :modifier_key)
      AND (im.expires_at IS NULL OR im.expires_at > datetime('now'))
)
SELECT CASE
    WHEN EXISTS (
        SELECT 1 FROM entity_def_modifier_slots edms
        WHERE edms.entity_def_id = ei.entity_def_id
          AND edms.category_id = md.category_id
    )
     AND COALESCE(cs.cnt, 0) < md.max_stacks
     AND ei.is_active = 1
     AND ei.state_id = (SELECT id FROM entity_state_types WHERE key = 'active')
    THEN 'allowed'
    ELSE 'rejected'
END
FROM entity_instances ei
JOIN modifier_defs md ON md.modifier_key = :modifier_key
LEFT JOIN current_stacks cs
WHERE ei.instance_key = :instance_key;
```

---

## Cleanup & Garbage Collection

All cleanup uses **soft deletes** (`is_active = 0`) during active gameplay. Hard deletes happen only during idle periods (between waves) to avoid mid-combat write churn.

### Step 1: Soft-Deactivate (during gameplay)

Run every tick or on state change:

```sql
-- Expired modifiers → deactivate
UPDATE instance_modifiers SET is_active = 0
WHERE is_active = 1
  AND expires_at IS NOT NULL AND expires_at < datetime('now');

-- Expired transient instances (projectiles, temporary effects) → deactivate
UPDATE entity_instances SET is_active = 0
WHERE is_active = 1
  AND expires_at IS NOT NULL AND expires_at < datetime('now');

-- Deactivated instance's modifiers → cascade deactivate
UPDATE instance_modifiers SET is_active = 0
WHERE is_active = 1
  AND instance_id IN (SELECT id FROM entity_instances WHERE is_active = 0);
```

### Step 2: Hard Delete (between waves, during idle)

Run once when wave ends or game is paused:

```sql
-- Remove deactivated modifiers (already soft-deleted, safe to hard-delete)
DELETE FROM instance_modifiers WHERE is_active = 0;

-- Remove deactivated instances (projectiles, expired effects)
-- NOTE: Do NOT hard-delete destroyed towers — they stay for repair/capture
DELETE FROM entity_instances
WHERE is_active = 0
  AND state_id != (SELECT id FROM entity_state_types WHERE key = 'destroyed');

-- Clean up status rows for deleted instances
DELETE FROM instance_status
WHERE instance_id NOT IN (SELECT id FROM entity_instances);
```

### State Lifecycle Summary

| Event | `state_id` | `owner_id` | `is_active` | Notes |
|---|---|---|---|---|
| Tower placed | `active` | `player.1` | `1` | Normal operation |
| Tower HP reaches 0 | `disabled` | `player.1` | `1` | Still present, repairable |
| Tower destroyed (overflow damage) | `destroyed` | `player.1` | `1` | Physically present, blocks paths |
| Enemy repairs disabled tower (Hard mode) | `active` | `enemy` | `1` | Ownership transferred, tower functions normally |
| Player reclaims enemy-held tower | `active` | `player.1` | `1` | Ownership restored |
| Projectile expires | `destroyed` | — | `0` | Soft-deleted, hard-cleaned between waves |
| Buff expires | — | — | `0` on modifier row | Modifier deactivated, cleaned between waves |

> **Key insight:** `state_id` describes functionality (can it fire? can it be repaired?). `owner_id` describes allegiance (who gets ExP? who can command it?). These are independent — a tower can be `active` + `owner='enemy'` (functioning enemy tower) or `disabled` + `owner='player.1'` (broken but still player's).

---

## Runtime Update Model

The game loop does **not** process every entity every frame. Entities are scheduled for processing using three flags per entity:

```
                  ┌──────────────────────────────┐
                  │      needsAttention           │
                  │  (event-driven wakeup)        │
                  │  Set when: hit, aggro, env    │
                  │  Effect: nextTurn = NOW       │
                  └──────────┬───────────────────┘
                             │
                  ┌──────────▼───────────────────┐
                  │      nextTurn                 │
                  │  (scheduled processing)       │
                  │  nextTurn > now → SKIP        │
                  │  nextTurn <= now → PROCESS    │
                  │  Then: nextTurn = now + delay │
                  └──────────┬───────────────────┘
                             │
                  ┌──────────▼───────────────────┐
                  │      needsRefresh             │
                  │  (visual dirty flag)          │
                  │  Set when: position, HP,      │
                  │  animation, state changed     │
                  │  Processed ONLY if on-screen  │
                  └──────────────────────────────┘
```

### needsRefresh (Visual Dirty Flag)

An entity's visual representation (sprite position, animation frame, HP bar, damage flash) only updates when `needsRefresh = true`. The flag is:
- **Set** by: position change, HP change, state change, animation step, damage taken
- **Cleared** by: render pass (if on-screen) or viewport enter (if off-screen, batched on scroll-in)
- **Off-screen entities** set `needsRefresh = true` but no render pass occurs. When the camera scrolls to that screen, all dirty entities refresh in one batch.

```
Entity moves off-screen → needsRefresh = true, no render cost
Camera scrolls back → scan dirty entities → render updated positions/HP/state
```

### nextTurn (Scheduled Processing)

Every entity has a `nextTurn` timestamp. The update loop evaluates entities in a priority queue:

```
Loop:
  for each entity where nextTurn <= currentTick:
    process(entity)         // run FSM tick, attack, move, etc.
    entity.nextTurn = currentTick + entity.turn_delay
    entity.needsRefresh = true
```

| Entity Type | Default `turn_delay` | Notes |
|-------------|----------------------|-------|
| Tower | 60 ticks (1s) | Attack cooldown IS turn delay. Only processes when ready to fire. |
| Enemy (patrol) | 10 ticks | Movement step. Off-screen → 60 ticks (slower). |
| Enemy (aggro) | 5 ticks | Chasing player — shorter delay. |
| Mine | ∞ (idle) | Only wakes on proximity event (needsAttention). |
| Teleporter pad | ∞ (idle) | Event-driven. |
| Gate/Door | ∞ (idle) | Event-driven on switch flip. |
| Projectile | 1 tick | Every frame until impact. |

**Off-screen entities** use a multiplied delay:
- On-screen: `turn_delay` as defined
- Off-screen: `turn_delay × 4` (1/4 frequency)
- Multiple screens away: `turn_delay × 10`
- Only `needsAttention` events can override off-screen reduction

### needsAttention (Event-Driven Wakeup)

When a relevant event occurs for an entity, `needsAttention = true` and `nextTurn` is reset to `NOW`:

```
Events that trigger needsAttention:
  - Takes damage (any source)
  - Enemy enters range (tower acquires target)
  - Environmental hazard activates (lava tick on tile)
  - Switch/lever flipped (linked gate opens)
  - Player/AI agent sends gRPC action targeting this entity
  - Teleporter pad receives incoming entity
```

This means:
- A mine sitting idle (`nextTurn = ∞`) explodes instantly when an entity steps within radius → `needsAttention` fires
- A tower with `nextTurn = NOW + 60` (just fired) gets attacked → nextTurn reset to NOW → retaliates immediately instead of waiting 60 ticks
- An off-screen enemy at reduced schedule (`turn_delay × 4 = 40 ticks`) gets damaged → nextTurn = NOW → processes hit immediately, even off-screen

```
Example: Enemy approaches mine

t=0:    Mine placed, nextTurn = ∞, needsAttention = false
t=500:  Enemy walks onto adjacent tile → engine fires needsAttention on mine
        → mine.nextTurn = 500, needsAttention = false
t=500:  Loop processes mine (nextTurn <= now)
        → mine explodes, deals damage to enemy
        → enemy needsAttention = true → enemy.nextTurn = 500
t=500:  Loop processes enemy (nextTurn <= now)
        → enemy takes damage, position updates, needsRefresh = true
```

### Entity Processing Budget

The update loop has a **hard cap** per frame — entities beyond the budget carry over to next frame:

```protobuf
message EntityLimits {
  int32 max_entities_per_world = 1;       // 500 (hard cap)
  int32 max_entities_on_screen = 2;       // 50 (soft — rendering limit)
  int32 max_process_per_frame = 3;        // 30 (entities processed per tick)
  int32 max_off_screen_process = 4;       // 10 (off-screen entities per tick)
}
```

| Limit | Value | Rationale |
|-------|-------|-----------|
| `max_entities_per_world` | **500** | Total entities across all scenarios. Beyond this, entity creation blocks until an entity is destroyed. Prevents memory DoS. |
| `max_entities_on_screen` | **50** | One viewport can display ~50 animated sprites cleanly. Beyond this, sprite batching/merging kicks in. |
| `max_process_per_frame` | **30** | 30 FSM ticks per frame = ~16ms budget on slow CPU. Entities beyond this are deferred to next frame. |
| `max_off_screen_process` | **10** | Off-screen processing is reduced — only needsAttention events and slow patrol updates. |

### Persistence (Revised: Auto-Save on Transitions)

**Entities deployed during gameplay persist across restarts.** The save model:

| Tier | Storage | Content | Persistence |
|------|---------|---------|-------------|
| **Static map** | SQLite3 | Terrain, editor-placed entities (towers, teleporter pads, waypoints, gates, switches) | Committed to git, never changes at runtime |
| **World state** | JSON (auto-save) | Player-deployed entity instances (position, type, HP, owner, state), runtime modifiers, scenario completion flags | Written on scenario/screen transition, read on game load |
| **Transient** | Memory | Current frame state (projectile positions, animation interpolation, active effects, pathfinding queues) | Lost on exit — rebuilt from auto-save |

```
Game Session:
  Start → Load SQLite3 (static map)
       → Load JSON (world state: placed entities, progression)
       → Play → scenario transition → Auto-save JSON
       → Play → quit → Auto-save JSON
       → Restart → Load JSON → entities still there
```

**Revised D15**: No *manual* saves (no save-scumming), but auto-save on every scenario/road/screen transition. Player-deployed entities persist. Only transient FX/pathfinding/projectile state is lost on crash.

> **Format note:** the auto-save file is **plain JSON** (schema + strict parse rules in [TDD_Saved-World § File Format](TDD_Saved-World#file-format-plain-json-not-jsonc) and [§ Saved Game File](TDD_Saved-World#saved-game-file-saved_game_slotjson)). Earlier drafts referenced JSONC (comments); they were rejected to keep a single strict parser and fail loudly on typos.

### Example: Entity Lifecycle with Persistence

```
1. Player places tower in Screen 2, Stage 5
   → entity_instance created in memory: {type: "tower.arrow", world_tile_x: 105, world_tile_y: 7, owner: player.1}
   → nextTurn = now + 60, needsRefresh = true, needsAttention = false

2. Player advances to Stage 7 (scenario transition)
   → Auto-save: all entity_instances serialized to JSON
   → Stage 5 entities frozen in save

3. Player plays Stage 7, quits game
   → Auto-save: Stage 7 entities + Stage 5 previously saved

4. Player restarts
   → Load JSON → Stage 5 entities restored at their exact positions, HP, state
   → Tower at (105, 7) still there
   → Mine at (110, 8) still there (behavior-spawned but persisted on transition)

5. Player returns to Stage 5
   → Load scenario from JSON → all entities resume with their nextTurn schedules
   → Tower continues attack cycle from saved cooldown state
```

### Entity Limits in the World

```protobuf
message EntityCapacities {
  int32 max_per_scenario = 1;     // 100 (per scenario)
  int32 max_per_screen = 2;       // 30  (per screen, including off-screen within scenario)
  int32 max_player_deployed = 3;  // 50  (player can't spam infinite mines)
  int32 total_world = 4;          // 500 (global cap, all scenarios combined)
}
```

Exceeding a limit blocks further entity creation and raises a system event. The AI agent sees this via `MetaService.GetEntityCapacities()`.

---

## Entity Perception (Dual Interface)

Entity autonomous FSMs need to perceive their environment — but they **do not call gRPC**. Instead, they receive a direct engine-internal **PerceptionHandle** that wraps the spatial index:

```
Entity FSM (hardcoded C/Rust)
  └── PerceptionHandle (direct function ptr → spatial index)
       ├── get_visible_entities(range, los)  → Vec<EntityInfo>
       ├── get_visible_allies(range, los)    → Vec<EntityInfo>
       ├── get_visible_enemies(range, los)   → Vec<EntityInfo>
       ├── get_nearest_enemy(range, los)     → Option<EntityInfo>
       ├── get_tile_at(x, y)                 → TerrainTile
       └── check_los(from, to)               → bool
```

Every perception function available to entity FSMs is **identically mirrored** as a gRPC endpoint on `PerceptionService`. This ensures:

| Aspect | Entity FSM (Engine Internal) | AI Agent (gRPC) |
|--------|------------------------------|-----------------|
| **Interface** | `PerceptionHandle` (function ptr) | `PerceptionService` (gRPC stub) |
| **Serialization** | None — zero-cost | Protobuf serialize/deserialize |
| **Latency** | Nanoseconds | Microseconds (loopback) |
| **LoS filter** | Same engine function | Same engine function |
| **Rate limit** | None (engine governs per-tick budget) | 50/s per agent |
| **Available queries** | Identical set | Identical set |

### How an Entity FSM Uses Perception

```
Entity "tower.arrow" turn fires:

1. Engine calls tower.on_tick(perception_handle, delta)
2. FSM calls perception_handle.get_visible_enemies(attack_range=8, los=true)
   → Engine queries spatial index within 8-unit radius
   → Filters by owner != self.owner
   → Checks LoS from tower position to each enemy position
   → Returns Vec<EntityInfo>: [{id: 42, hp: 100, x: 110, y: 8}, ...]
3. FSM picks nearest enemy: id=42
4. FSM calls entity_service.fire_at(id=42)  (direct engine call, not gRPC)
5. Engine creates projectile entity, sets nextTurn delay
```

### Queries Available (Both Interfaces)

```protobuf
// Agent: PerceptionService gRPC
// Entity: PerceptionHandle direct call

// Filtered queries (by owner)
rpc GetVisibleAllies(EntityRangeRequest) returns (EntityList);    // same owner
rpc GetVisibleEnemies(EntityRangeRequest) returns (EntityList);   // different owner
rpc GetNearestVisibleEnemy(EntityRangeRequest) returns (EntityInfo);

// Raw queries (all entities in range, caller filters)
rpc GetEntitiesInRange(RangeRequest) returns (EntityList);
rpc InspectEntity(InspectRequest) returns (EntityInfo);

// Terrain
rpc GetTerrainInfo(TerrainRequest) returns (TerrainInfo);
rpc CheckLineOfSight(LosRequest) returns (bool);

message EntityRangeRequest {
  int64 entity_id = 1;
  float radius_tiles = 2;
  bool los_required = 3;
}
```

### Why Not gRPC for Entities?

| Reason | Detail |
|--------|--------|
| **CPU cost** | 500 entities × protobuf serialize/deserialize per frame = GC thrash, alloc pressure |
| **Latency** | Synchronous gRPC stalls entity processing; async adds complexity for no benefit |
| **Simplicity** | Entity FSM is a direct function call — same code path, no transport layer |
| **Uniformity** | The engine function behind the gRPC handler IS the same function exposed to entity FSMs — one implementation, two callers |

### Design Rule

**A3 (revised)**: Entity FSMs use direct engine calls via `PerceptionHandle`. The gRPC `PerceptionService` wraps the same engine functions for remote agents. There is exactly one implementation of each perception query — shared between entity FSMs and gRPC handlers.

---

## TypeScript Entity Scripts

Entity autonomous behaviors are **TypeScript scripts** called by Rust on each `nextTurn`. This replaces hardcoded FSMs with pluggable, composable logic.

### Architecture

```
Rust Engine (game loop)
  │
  ├── entity.nextTurn <= now?
  │   └── YES → script_name set?
  │       ├── YES → call JS runtime:
  │       │     script = load(entity_defs.script_name)
  │       │     result = script.on_tick(context)     // <1ms or WARN
  │       │     execute(result, engine)               // Rust applies decision
  │       └── NO  → default hardcoded FSM            // fallback for simple entities
  └── entity.nextTurn = now + delay
```

### Schema (Static Template)

```sql
-- Added to entity_defs
ALTER TABLE entity_defs ADD COLUMN script_name TEXT;  -- nullable, e.g. "tower/generic_ranged.ts"
```

If `script_name` is NULL, the entity uses a default hardcoded FSM (mines, teleporter pads, crates — entities with trivial behavior).

### Callback Interface

Each script exports an `on_tick` function that receives a **context** object and returns a **decision**:

```typescript
// scripts/lib/entity_api.ts — types exposed to all entity scripts

interface EntityContext {
  // Identity
  selfId: number;
  selfType: string;          // "tower.arrow"
  selfOwner: number;         // player id

  // Perception (calls into Rust engine — <1μs per call)
  getVisibleEnemies(range: number, los: boolean): EntityInfo[];
  getVisibleAllies(range: number, los: boolean): EntityInfo[];
  getNearestEnemy(range: number, los: boolean): EntityInfo | null;
  getTileAt(x: number, y: number): TileInfo;

  // State
  currentHp: number;
  maxHp: number;
  currentState: string;      // "active", "disabled", "destroyed"
  turnDelay: number;         // default delay for entity_def
  attributes: Record<string, number>;
}

interface EntityDecision {
  action: "idle" | "attack" | "move" | "special" | "deploy";
  targetId?: number;         // entity to attack/heal
  targetX?: number;
  targetY?: number;
  specialAction?: string;    // "deploy_mine", "repair_self", etc.
  nextTurnDelay?: number;    // override default turn delay
}

// Per-entity-type script exports:
export function on_tick(ctx: EntityContext): EntityDecision;
```

### Script Sharing Model

Scripts are **per entity_type** (stored in `entity_defs.script_name`), not per instance. All towers of type `tower.arrow` share one script. Common logic lives in shared libraries:

```
scripts/
├── lib/
│   ├── entity_api.ts           ← types + engine bindings (auto-generated)
│   ├── targeting.ts            ← prioritizeWeakest(), prioritizeClosest()
│   ├── movement.ts             ← patrolWaypoints(), fleeFrom()
│   ├── combat.ts               ← canAttack(), calculateDamage()
│   └── utils.ts                ← distance(), angleBetween()
│
├── tower/
│   ├── generic_ranged.ts       ← tower.arrow, tower.ballista, tower.cannon
│   │                           imports { prioritizeWeakest } from 'lib/targeting'
│   └── mortar.ts               ← tower.mortar (special: lobs over walls)
│
├── enemy/
│   ├── grunt.ts                ← enemy.grunt (patrol + attack nearest tower)
│   ├── flyer.ts                ← enemy.flyer (ignores terrain, attacks backline)
│   └── boss.ts                 ← enemy.boss (multi-phase, spawns minions)
│
├── trap/
│   ├── detonate_on_proximity.ts ← trap.mine, trap.explosive
│   └── slow_field.ts           ← trap.tarpit, trap.ice
│
└── interactive/
    ├── gate.ts                 ← gate.wooden, gate.iron (open/close state machine)
    └── teleporter_pad.ts       ← teleporter.pad (idle, activate on overlap)
```

Example: `tower/generic_ranged.ts`

```typescript
import { prioritizeWeakest } from '../lib/targeting';

export function on_tick(ctx: EntityContext): EntityDecision {
  if (ctx.currentState !== "active") return { action: "idle" };

  const enemy = ctx.getNearestEnemy(ctx.attributes.attackRange, true);
  if (!enemy) return { action: "idle" };

  return {
    action: "attack",
    targetId: enemy.id,
  };
}
```

### Profiler Constraint

Every script invocation is timed. If `on_tick` exceeds **1ms**, a warning is logged:

```
WARN  [EntityScript] tower.generic_ranged on entity #42 took 1.4ms (limit: 1ms)
```

At **10ms**, the script is **aborted** and the entity defaults to `{ action: "idle" }` for that tick:

```
ERROR [EntityScript] tower.generic_ranged on entity #42 ABORTED at 10.2ms — returning idle
```

This ensures a slow script can't stall the game loop. The profiler is always-on, zero-cost when idle (nanotime check only on script entry/exit).

### Why TypeScript, Not Lua/Python

| Concern | TypeScript (QuickJS) | Lua | Python |
|---------|---------------------|-----|--------|
| **Same language as editor UI** | Yes — TS everywhere | No | No |
| **Embedding in Rust** | QuickJS, boa, Deno | rlua, mlua | PyO3 (heavy) |
| **Per-call overhead** | ~2μs (QuickJS) | ~1μs (LuaJIT) | ~10μs |
| **Type safety** | Full TS types → .d.ts | Dynamic | Optional |
| **Tooling** | VSCode, ESLint, TS compiler | Limited | Good |
| **Sandboxing** | QuickJS has built-in sandbox | Lua sandbox possible | Difficult |

TypeScript wins on **ecosystem unity** — the editor, the AI agent, and the entity behaviors all use TypeScript. The per-call overhead (2μs) is negligible compared to the 1ms profiler limit.

### Design Rule Updates

| # | Rule | Rationale |
|---|------|-----------|
| **A3** | Entity behaviors are TypeScript scripts called by Rust on each nextTurn | Same language as editor UI. Scripts <1ms with profiler enforcement. Heavy ops stay in Rust. |
| **A4** | Scripts are deterministic (pure functions of context) | Same context → same decision. Pure inputs/outputs — no mutable state in script. Essential for test-play and replay. |
| **A6** | Scripts are loaded once per entity_type, cached in Rust | No filesystem reads per tick. Script compiled to bytecode at load time. |
| **A7** | Scripts cannot allocate or do I/O | All allocation is in Rust. Script receives pre-allocated context, returns plain object. No filesystem, no network, no random (seed passed in context). |

---

| # | Decision | Rationale |
|---|---|---|
| D1 | No `value` column on config tables | Configs are templates; values live in `entity_def_attributes.default_value`. Overrides set values, not config rows. |
| D2 | No `updated_at` on config tables | Configs don't change at runtime. Only `instance_modifiers` change, and they have `applied_at`. |
| D3 | Modifiers are generic, not per-entity | `modifier.defense.hero.moral` works for towers, catapults, and walls. One modifier definition, many instance assignments. |
| D4 | `entity_def_modifier_slots` as normalized junction table | Prevents invalid modifier assignments, enforces FK integrity, and provides per-category priority for resolution ordering. |
| D5 | `instance_status` separate from modifiers | Current HP/MP are mutable state, not deltas. Separating them avoids conflating "what I am" with "what was applied to me." |
| D6 | Composition order: multiply → add → replace | Deterministic, predictable. Multiply first scales the base, add adjusts, replace overrides. |
| D7 | Entity class hierarchy drives attribute validation | Stationary entities must have world_tile_x/world_tile_y. Organic entities must have INT/STA. Vehicles must not. |
| D8 | Multiple rows per modifier instead of stacks column | Per-stack expiry enables granular strategic decisions (guard 1 leaves, guard 2 stays). Effective stacks = COUNT(*). |
| D9 | Position lives in game engine memory, not DB | Position is frame-by-frame runtime data. Write amplification for zero benefit. Save game only on quest/scenario completion — engine serializes positions to save file if needed, but DB doesn't carry that weight. |
| D10 | Soft deletes with `is_active` flag | All cleanup uses `is_active = 0` during gameplay; hard deletes only between waves during idle. Prevents mid-combat write churn. Destroyed towers keep `is_active = 1` because they're physically present and repairable/capturable. |
| D11 | Ownership via `owner_id` column, not `state_id` | `state_id` = functionality (active/disabled/destroyed). `owner_id` = allegiance (player.1/player.2/enemy/neutral). A captured tower is `state='active'` + `owner='enemy'` — it functions normally under new ownership. ExP, targeting, and commands all query `WHERE owner_id = me`. `captured_at`/`captured_from_id` provide audit trail. |
| D12 | All TEXT columns replaced with INTEGER FK to enum tables | Eliminates typos, enables cross-table validation, supports i18n via `display_name_id`. See [TDD_Enum-Tables](TDD_Enum-Tables) for full schema. |
| D13 | Schema versioning via `schema_version` + `schema_checksums` | Tracks DB version (SemVer), computes SHA256 of table structure (columns, constraints, indexes). Enables structural diffing between database files. See [TDD_Schema-Versioning](TDD_Schema-Versioning). |
| D14 | Three storage tiers: SQLite3 static, JSON auto-save, memory transient | **SQLite3** = constants, configs, templates, enums, terrain, editor-placed entities (read-only at runtime). **JSON** = world state (player-deployed entities, modifiers, progression flags). **Memory** = projectiles, animation interpolation, active pathfinding queues (transient, rebuilt). |
| D15 | Auto-save on scenario/road/screen transition; no manual saves | Player-deployed entities persist across restarts. Only transient FX/pathfinding/projectile state is lost on crash. No save-scumming (no manual save/load). |
| D16 | needsRefresh visual dirty flag — processed only if on-screen | Off-screen entities set needsRefresh=true but no render pass occurs. Batched refresh on camera scroll-in. Decouples game logic from rendering. |
| D17 | nextTurn scheduling — entities skip processing when not their turn | Each entity has a turn_delay. Off-screen: delay ×4. Multiple screens away: delay ×10. Only needsAttention can override. Prevents O(n) per-frame scan. |
| D18 | needsAttention event-driven wakeup — resets nextTurn to NOW | Events: damage taken, aggro range entered, environmental hazard, switch flip, gRPC action targeting. Ensures combat resolves immediately regardless of turn schedule. |
| D19 | Entity caps: 500 world, 100 per scenario, 30 per screen, 50 player-deployed | Hard caps prevent memory DoS. Entity creation blocks until slot frees. Caps are constants (not config) for CPU budget guarantee. |
| D20 | 30 entities processed per frame max; off-screen capped at 10 | Remaining entities deferred to next frame. Ensures ~16ms budget on slow CPU. Off-screen processing only handles needsAttention and slow patrol updates. |
| D21 | Entity FSMs use direct engine calls via PerceptionHandle, not gRPC | gRPC PerceptionService wraps identical engine functions. One implementation, two callers — zero-cost for entities, serialized for agents. |
| D22 | Entity behaviors are TypeScript scripts (QuickJS), called by Rust per nextTurn | Scripts <1ms with profiler. Shared per entity_type, composable via lib imports. Deterministic, no I/O, no allocation. Editor UI and entity logic share language. |

---

## Open Questions

> Most questions resolved (D1–D20). Remaining open items:

| # | Question | Options |
|---|----------|---------|
| **Q19** | Should entity limit caps be configurable per scenario? | A: No — fixed constants for CPU guarantee / B: Yes — JSON override per scenario |
| **Q20** | Should needsAttention have priority tiers? (damage > aggro > environmental) | A: Flat queue (FIFO) / B: Priority queue (damage interrupts first) |
| **Q21** | Auto-save frequency — transitions only, or timed intervals too? | A: Transitions only (scenario/road/screen) / B: Periodic + transitions |
| **Q22** | Off-screen combat resolution — full simulation or simplified? | A: Full simulation (needsAttention handles it) / B: Simplified (batch resolve at screen transition) |

---

## Cross-References

- [TDD_Enum-Tables](TDD_Enum-Tables) — All enum/lookup tables (ownership_types, entity_state_types, config_domains, etc.)
- [TDD_Schema-Versioning](TDD_Schema-Versioning) — Schema version tracking, checksum generation, structural diffing
- [TDD_GM-Config](TDD_GM-Config) — Override system, resolution order, schema pattern
- [TDD_Tower-Stats](TDD_Tower-Stats) — Tower-specific base stats, upgrade axes, per-tower modifiers
- [TDD_Combat-Elements](TDD_Combat-Elements) — Element types, combos, debuff mechanics
- [GDD_RPG-Attribute-Engine](GDD_RPG-Attribute-Engine) — Core attributes, ExP, leveling rules
- [GDD_Gameplay.Towers](GDD_Gameplay.Towers) — Tower roles, repair, capture
- [GDD_Combat-Mechanics](GDD_Combat-Mechanics) — Combat resolution, defense structures, units, resource gathering, enemy factions
