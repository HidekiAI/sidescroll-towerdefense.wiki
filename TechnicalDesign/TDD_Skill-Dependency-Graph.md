> The skill system in SSTD models every node, prerequisite, entity grant, and rank across all characters and the 魔王 in a unified relational schema. This design document defines the complete data model, the dependency resolver algorithm, and the UI traceable-chain display.

---

## Schema

### Entity Registry

Every skill-capable entity — support staff, the 魔王, and structures (e.g. catapults as skill-bearing entities) — lives in a single  table.

```sql
CREATE TABLE entities (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,   -- 'gemama', 'nia', 'lila', 'bunnira',
                                            -- 'feemu', 'elara', 'serafina',
                                            -- 'maou', 'catapult', 'trebuchet'
    name_id         TEXT NOT NULL REFERENCES localization(id),  -- localization key, e.g. 'entity.gemama.name' → "Gemama" / "ゲママ"
    entity_type_id  INTEGER NOT NULL REFERENCES entity_types(id),  -- ENUM: support_staff, player, structure, tower, trap, enemy, beast
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Skill Categories

Skills are grouped into logical families. An entity can only see and purchase nodes from categories it has been granted.

```sql
CREATE TABLE skill_categories (
    id      INTEGER PRIMARY KEY,
    key     TEXT NOT NULL UNIQUE,   -- 'blacksmithing', 'alchemy', 'architecture',
                                    -- 'clockwork_engineering', 'fairy_magic',
                                    -- 'maid_operations', 'maou_ascension'
    name_id TEXT NOT NULL REFERENCES localization(id)  -- localization key, e.g. 'category.blacksmithing.name' → "Blacksmithing" / "鍛冶"
);

CREATE TABLE skill_category_grants (
    id                INTEGER PRIMARY KEY,
    entity_id         INTEGER NOT NULL REFERENCES entities(id),
    skill_category_id INTEGER NOT NULL REFERENCES skill_categories(id),
    min_rank_id       INTEGER REFERENCES support_ranks(id),  -- nullable; NULL = available at base rank
    UNIQUE(entity_id, skill_category_id)
);
```

A category grant can be rank-gated: ゲママ's  sub-category is only visible once she reaches . For the 魔王,  is always NULL (魔王 has no profession ranks — uses tier gating on nodes instead).

### Skill Nodes

A node belongs to exactly one entity and one category. It may be a multi-level skill (e.g. Fire Handling can be leveled from 1 to 5).

```sql
CREATE TABLE skill_nodes (
    id              INTEGER PRIMARY KEY,
    entity_id       INTEGER NOT NULL REFERENCES entities(id),
    category_id     INTEGER NOT NULL REFERENCES skill_categories(id),
    node_key        TEXT NOT NULL,          -- 'gemama.fire_handling'
    display_name_id TEXT NOT NULL,          -- localization key
    description_id  TEXT NOT NULL,          -- localization key
    max_level       INTEGER NOT NULL DEFAULT 1 CHECK (max_level >= 1),
    base_sp_cost    INTEGER NOT NULL CHECK (base_sp_cost >= 0),
    sp_cost_per_level INTEGER NOT NULL DEFAULT 0,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    icon_asset      TEXT,
    UNIQUE(entity_id, node_key)
);
```

 is the cost for the first point;  is the additional cost per level after level 1 (so Fire Handling Lv.3 might cost 3 + 2 + 2 = 7 SP total).

### Prerequisites (Gates)

All gate types share a single table. The resolver iterates them and checks each by type.

```sql
CREATE TABLE skill_node_prerequisites (
    id                INTEGER PRIMARY KEY,
    skill_node_id     INTEGER NOT NULL REFERENCES skill_nodes(id) ON DELETE CASCADE,

    prereq_type_id    INTEGER NOT NULL REFERENCES prereq_types(id),  -- ENUM: sp_cost, branch_progression, tier_requirement, etc.

    -- Polymorphic reference columns
    ref_entity      INTEGER REFERENCES entities(id),
    ref_node        INTEGER REFERENCES skill_nodes(id),
    req_value       INTEGER,      -- tier number, ExP amount, rank id, level threshold
    threshold_key   TEXT,         -- 'clockwork_affinity', 'powder_resilience'
    ref_scenario    INTEGER REFERENCES scenarios(id),
    sort_order      INTEGER NOT NULL DEFAULT 0,  -- for chain-walk ordering

    UNIQUE(skill_node_id, prereq_type_id,
           COALESCE(ref_entity, 0), COALESCE(ref_node, 0))
);
```

**** is the new gate for title milestones — the entity must hold a rank with id >=  before the node can be purchased. This is separate from  (which applies exclusively to the 魔王's ascension tiers).

<a id="support-ranks-config"></a>
### Support Staff Ranks (Title Milestones)

Support staff ranks are auto-granted at level thresholds. A rank gates category visibility ( on ) and individual nodes ( in ).

```sql
CREATE TABLE support_ranks (
    id              INTEGER PRIMARY KEY,
    entity_id       INTEGER NOT NULL REFERENCES entities(id),
    rank_key        TEXT NOT NULL,          -- 'blacksmith', 'master_blacksmith', 'grand_blacksmith'
    display_name_id TEXT NOT NULL,          -- localization key
    level_threshold INTEGER NOT NULL,       -- auto-granted when entity level >= this
    sort_order      INTEGER NOT NULL DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(entity_id, rank_key)
);
```

The  defines the rank progression for the entity. The resolver fetches  to determine the entity's current rank id.

### Entity State (Runtime)

```sql
CREATE TABLE entity_skill_states (
    id            INTEGER PRIMARY KEY,
    entity_id     INTEGER NOT NULL REFERENCES entities(id),
    skill_node_id INTEGER NOT NULL REFERENCES skill_nodes(id),
    level         INTEGER NOT NULL DEFAULT 0 CHECK (level >= 0),
    purchased     INTEGER NOT NULL DEFAULT 0 CHECK (purchased IN (0, 1)),
    UNIQUE(entity_id, skill_node_id)
);
```

 tracks the current skill level (0 = not owned).  is a convenience flag —  implies purchased, but having both allows queries like "which nodes are purchased but not leveled" during design debugging.

### 魔王 State (for tier + ExP bank lookups)

```sql
CREATE TABLE maou_state (
    id                INTEGER PRIMARY KEY,
    current_tier      INTEGER NOT NULL DEFAULT 1,      -- FK into ascension tier index
    current_level     INTEGER NOT NULL DEFAULT 1,
    banked_exp        INTEGER NOT NULL DEFAULT 0,
    unspent_sp        INTEGER NOT NULL DEFAULT 0,
    updated_at        DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Scenarios (for scenario-clear gates)

```sql
CREATE TABLE scenarios (
    id      INTEGER PRIMARY KEY,
    key     TEXT NOT NULL UNIQUE,   -- 'magma_fissures', 'crystal_caverns'
    name_id TEXT NOT NULL REFERENCES localization(id)  -- localization key, e.g. 'scenario.magma_fissures.name' → "Magma Fissures" / "マグマの裂け目"
);

CREATE TABLE completed_scenarios (
    id          INTEGER PRIMARY KEY,
    scenario_id INTEGER NOT NULL REFERENCES scenarios(id),
    cleared_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(scenario_id)
);
```

### Hidden Metrics (for hidden threshold gates)

```sql
CREATE TABLE hidden_metrics (
    id            INTEGER PRIMARY KEY,
    metric_key    TEXT NOT NULL UNIQUE,  -- 'clockwork_affinity', 'powder_resilience'
    current_value INTEGER NOT NULL DEFAULT 0,
    updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## Seed Data Examples

### Entities

```sql
INSERT INTO entities (key, name_id, entity_type_id) VALUES
    ('gemama',  'entity.gemama.name',  (SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('nia',     'entity.nia.name',     (SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('lila',    'entity.lila.name',    (SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('bunnira', 'entity.bunnira.name', (SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('feemu',   'entity.feemu.name',   (SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('elara',   'entity.elara.name',   (SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('serafina','entity.serafina.name',(SELECT id FROM entity_types WHERE key = 'support_staff')),
    ('maou',    'entity.maou.name',    (SELECT id FROM entity_types WHERE key = 'player')),
    ('catapult','entity.catapult.name',(SELECT id FROM entity_types WHERE key = 'structure')),
    ('trebuchet','entity.trebuchet.name',(SELECT id FROM entity_types WHERE key = 'structure'));
```

### Categories & Grants

```sql
INSERT INTO skill_categories (key, name_id) VALUES
    ('blacksmithing',         'category.blacksmithing.name'),
    ('alchemy',               'category.alchemy.name'),
    ('architecture',          'category.architecture.name'),
    ('clockwork_engineering', 'category.clockwork_engineering.name'),
    ('fairy_magic',           'category.fairy_magic.name'),
    ('maid_operations',       'category.maid_operations.name'),
    ('maou_ascension',        'category.maou_ascension.name');

INSERT INTO skill_category_grants (entity_id, skill_category_id, min_rank_id) VALUES
    -- Gemama gets blacksmithing at base rank; masterwork_forging at Master (rank 2)
    (1, 1, NULL),   -- gemama → blacksmithing
    (2, 2, NULL),   -- nia → alchemy
    (3, 3, NULL),   -- lila → architecture
    (4, 4, NULL),   -- bunnira → clockwork_engineering
    (5, 5, NULL),   -- feemu → fairy_magic
    (6, 6, NULL),   -- elara → maid_operations
    (7, 6, NULL),   -- serafina → maid_operations
    (8, 7, NULL);   -- maou → maou_ascension
```

### Ranks

```sql
INSERT INTO support_ranks (entity_id, rank_key, display_name_id, level_threshold, sort_order) VALUES
    -- Gemama
    (1, 'blacksmith',       'rank.gemama.blacksmith',        1,  1),
    (1, 'master_blacksmith','rank.gemama.master_blacksmith', 20, 2),
    (1, 'grand_blacksmith', 'rank.gemama.grand_blacksmith',  40, 3),
    -- Nia
    (2, 'alchemist',         'rank.nia.alchemist',         1,  1),
    (2, 'senior_alchemist',  'rank.nia.senior_alchemist',  25, 2),
    (2, 'grand_alchemist',   'rank.nia.grand_alchemist',   50, 3),
    -- Lila
    (3, 'architect',          'rank.lila.architect',          1,  1),
    (3, 'master_architect',   'rank.lila.master_architect',  20, 2),
    (3, 'grand_architect',    'rank.lila.grand_architect',   50, 3),
    -- Bunnira
    (4, 'engineer',            'rank.bunnira.engineer',           1,  1),
    (4, 'senior_engineer',     'rank.bunnira.senior_engineer',   25, 2),
    (4, 'chief_clockworker',   'rank.bunnira.chief_clockworker', 50, 3),
    -- Feemu (ranks reflect bond, not industry)
    (5, 'fairy_spark',         'rank.feemu.fairy_spark',         1,  1),
    (5, 'fairy_radiance',      'rank.feemu.fairy_radiance',     30, 2),
    (5, 'fairy_sovereign',     'rank.feemu.fairy_sovereign',    60, 3),
    -- Elara
    (6, 'maid',                'rank.elara.maid',         1,  1),
    (6, 'head_maid',           'rank.elara.head_maid',   25, 2),
    -- Serafina
    (7, 'maid_guard',          'rank.serafina.maid_guard',     1,  1),
    (7, 'blade_maid',          'rank.serafina.blade_maid',    30, 2);
```

### Nodes (Example Seed Data)

The full seed data for all ~140 skill nodes across 8 characters lives in the GDD character tree files. Below are representative examples demonstrating the pattern:

```sql
INSERT INTO skill_nodes (entity_id, category_id, node_key, display_name_id, description_id, max_level, base_sp_cost, sp_cost_per_level, sort_order) VALUES
    -- Gemama: Blacksmithing (3 branches: Fire, Armor, Ballistics)
    (1, 1, 'gemama.fire_handling',     'skill.gemama.fire_handling.name',    'skill.gemama.fire_handling.desc',    5, 3, 1, 10),
    (1, 1, 'gemama.anvil_temper',      'skill.gemama.anvil_temper.name',     'skill.gemama.anvil_temper.desc',     3, 4, 2, 20),
    (1, 1, 'gemama.masterwork_socket', 'skill.gemama.masterwork_socket.name','skill.gemama.masterwork_socket.desc',1, 8, 0, 30),
    (1, 1, 'gemama.reinforced_armor',  'skill.gemama.reinforced_armor.name', 'skill.gemama.reinforced_armor.desc',  5, 3, 1, 40),
    (1, 1, 'gemama.ballistic_frame',   'skill.gemama.ballistic_frame.name',  'skill.gemama.ballistic_frame.desc',   3, 4, 2, 50),

    -- Nia: Alchemy (3 branches: Potions, Powders, Toxins)
    (2, 2, 'nia.powder_base',           'skill.nia.powder_base.name',        'skill.nia.powder_base.desc',         3, 3, 1, 10),
    (2, 2, 'nia.splash_rejuvenation',  'skill.nia.splash_rejuvenation.name', 'skill.nia.splash_rejuvenation.desc',  1, 5, 0, 20),
    (2, 2, 'nia.toxin_refinement',     'skill.nia.toxin_refinement.name',    'skill.nia.toxin_refinement.desc',    5, 3, 1, 30),

    -- Catapult structure nodes
    (9, 4, 'catapult.fireball',        'skill.catapult.fireball.name',       'skill.catapult.fireball.desc',       3, 5, 3, 10);
```

**Full seed data sources** (per-character GDD files):
| Character | File | Node Count |
|---|---|---|
| バニラ | [GDD_Skill_Trees.Characters.Bunnira](../GameDesign/GDD_Skill_Trees.Characters.Bunnira) | 19 |
| エララ | [GDD_Skill_Trees.Characters.Elara](../GameDesign/GDD_Skill_Trees.Characters.Elara) | 13 |
| フィーム | [GDD_Skill_Trees.Characters.Feemu](../GameDesign/GDD_Skill_Trees.Characters.Feemu) | 19 |
| ゲママ | [GDD_Skill_Trees.Characters.Gemama](../GameDesign/GDD_Skill_Trees.Characters.Gemama) | 16 |
| リラ | [GDD_Skill_Trees.Characters.Lila](../GameDesign/GDD_Skill_Trees.Characters.Lila) | 16 |
| 魔王 | [GDD_Skill_Trees.Characters.Maou](../GameDesign/GDD_Skill_Trees.Characters.Maou) | ~25 |
| ニア | [GDD_Skill_Trees.Characters.Nia](../GameDesign/GDD_Skill_Trees.Characters.Nia) | 17 |
| セラフィナ | [GDD_Skill_Trees.Characters.Serafina](../GameDesign/GDD_Skill_Trees.Characters.Serafina) | 13 |

These files contain the complete cost matrices (Max Lv, SP formula, 魔石 cost, Effect, Prerequisites) for every node. The data should be migrated into the  and  tables at implementation time.

### Cross-Entity Dependency Map

The following is the complete dependency web across all entities (rows = source node, columns = dependency target). This data should seed  with :

| Source Character | Source Node | Depends On | Target Node | Min Level |
|---|---|---|---|---|
| バニラ | Cart Framework | ニア | Chemical Preservation | 1 |
| バニラ | Rail Forging | ゲママ | Rail Forging | 2 |
| バニラ | Linear Motor Drive | リラ | Route Planning | 2 |
| バニラ | Capacitor Bank Lv3 | リラ | Barrier Field Lv3 | 3 |
| バニラ | Capacitor Bank Lv3 | — | (self: バニラ Clockwork Lv3) | 3 |
| バニラ | Aperture 2 (Biped) | リラ | Barrier Field Lv2 | 2 |
| バニラ | Aperture 3 (Chassis) | ゲママ | Forge Lv3 | 3 |
| ゲママ | Rail Forging | バニラ | Cart Framework | 1 |
| ゲママ | Pipe Forging | ニア | Chemical Stabilization | 1 |
| ゲママ | Alloy Smelting | バニラ | Copper Winding | 2 |
| ゲママ | 魔石 Teleport Array | リラ | Barrier Field Lv3 | 3 |
| ゲママ | 魔石 Teleport Array | バニラ | Capacitor Bank Lv3 | 3 |
| ニア | Chemical Preservation | ゲママ | Pipe Forging | 1 |
| ニア | Pressure Sealing | ゲママ | Conduit Crafting | 1 |
| ニア | Toxin Refinement → Poison Smoke | ゲママ | Fire Handling | 2 |
| ニア | 魔石 Teleport Array | リラ | Barrier Field Lv3 | 3 |
| ニア | 魔石 Teleport Array | バニラ | Capacitor Bank Lv3 | 3 |
| リラ | Route Planning | バニラ | Cart Framework | 1 |
| リラ | Structural Reinforcement | ゲママ | Stone Cutting | 2 |
| リラ | Barrier Field Lv3 | バニラ | Capacitor Bank Lv3 | 3 |
| リラ | Phase Modulation | バニラ | Capacitor Bank | 1 |
| リラ | Deployment Speed | セラフィナ | Perimeter Protocols | 2 |
| 魔王 | (All T3+ nodes) | リラ | Barrier Field Lv3 | 3 |
| 魔王 | (All T3+ nodes) | バニラ | Capacitor Bank Lv3 | 3 |
| 魔王 | (All T5+ nodes) | ゲママ | Alloy Smelting Lv3 | 3 |
| 魔王 | (All T7+ nodes) | ニア | Chemical Stabilization Lv5 | 5 |
| フィーム | (Angel nodes) | リラ | Structural Reinforcement | 1 |
| フィーム | (Devil nodes) | ニア | Toxin Refinement | 1 |
| エララ | Auto-scheduling | リラ | Route Planning | 1 |
| セラフィナ | Alarm Coordination | エララ | Facility Logistics | 1 |
| セラフィナ | Guard Maneuvers | フィーム | Protection Pulse | 1 |

This map is also documented in [GDD_Skill_Trees.Characters](../GameDesign/GDD_Skill_Trees.Characters).

### Prerequisites

```sql
-- Catapult Fireball requires Gemama Fire Handling Lv.3 (cross-entity skill gate)
INSERT INTO skill_node_prerequisites (skill_node_id, prereq_type_id, ref_entity, ref_node, req_value, sort_order) VALUES
    (4, (SELECT id FROM prereq_types WHERE key = 'cross_entity_skill'), 1, 1, 3, 10);
-- Catapult Fireball also costs SP (checked against base_sp_cost implicitly by resolver)
INSERT INTO skill_node_prerequisites (skill_node_id, prereq_type_id) VALUES
    (4, (SELECT id FROM prereq_types WHERE key = 'sp_cost'));

-- Gemama Fire Handling Lv.3+ requires Gemama Anvil Temper Lv.1 (branch progression)
INSERT INTO skill_node_prerequisites (skill_node_id, prereq_type_id, ref_node, sort_order) VALUES
    (1, (SELECT id FROM prereq_types WHERE key = 'branch_progression'), 2, 10);

-- Gemama Masterwork Socketing requires Grand Blacksmith rank (rank_requirement)
INSERT INTO skill_node_prerequisites (skill_node_id, prereq_type_id, req_value) VALUES
    (3, (SELECT id FROM prereq_types WHERE key = 'rank_requirement'), 3);   -- rank id 3 = grand_blacksmith
```

---

## Dependency Resolver

The resolver is a recursive function that returns the lock state for a given skill node. Pseudocode:

```
function resolve(node_id, entity_override = null):
    node = SELECT * FROM skill_nodes WHERE id = node_id
    target = entity_override ?? node.entity_id  -- cross-entity lookups pass override

    prerequisites = SELECT * FROM skill_node_prerequisites
                    WHERE skill_node_id = node_id
                    ORDER BY sort_order

    failed_gates = []

    for prereq in prerequisites:
        match prereq.prereq_type:
            'sp_cost':
                available = SELECT unspent_sp FROM maou_state
                base = node.base_sp_cost
                current_level = SELECT level FROM entity_skill_states
                                 WHERE entity_id = target
                                   AND skill_node_id = node_id
                total_cost = base + max(0, current_level) * node.sp_cost_per_level
                if available < total_cost:
                    failed_gates.push({type: 'sp_cost', detail: 'Need {total_cost} SP'})

            'branch_progression':
                parent_state = SELECT purchased FROM entity_skill_states
                                WHERE entity_id = target
                                  AND skill_node_id = prereq.ref_node
                if NOT parent_state.purchased:
                    parent_node = SELECT node_key, display_name_id FROM skill_nodes
                                   WHERE id = prereq.ref_node
                    failed_gates.push({type: 'branch_progression', node: parent_node})

            'tier_requirement':
                maou = SELECT current_tier FROM maou_state
                if maou.current_tier < prereq.req_value:
                    failed_gates.push({type: 'tier_requirement', detail: 'Need tier {req_value}'})

            'rank_requirement':
                current_rank_id = SELECT sr.id FROM support_ranks sr
                                   WHERE sr.entity_id = target
                                     AND sr.level_threshold <= (
                                         SELECT level FROM entity_progress
                                          WHERE entity_id = target
                                     )
                                   ORDER BY sr.sort_order DESC
                                   LIMIT 1
                if current_rank_id < prereq.req_value:
                    failed_gates.push({type: 'rank_requirement', detail: 'Need rank id {req_value}'})

            'scenario_clear':
                cleared = SELECT COUNT(*) FROM completed_scenarios
                           WHERE scenario_id = prereq.ref_scenario
                if cleared == 0:
                    scenario = SELECT name FROM scenarios WHERE id = prereq.ref_scenario
                    failed_gates.push({type: 'scenario_clear', scenario: scenario.name})

            'hidden_threshold':
                metric = SELECT current_value FROM hidden_metrics
                          WHERE metric_key = prereq.threshold_key
                if metric.current_value < prereq.req_value:
                    failed_gates.push({type: 'hidden_threshold',
                                       key: prereq.threshold_key,
                                       detail: 'Need {req_value} (currently {value})'})

            'exp_bank_saturation':
                maou = SELECT banked_exp FROM maou_state
                if maou.banked_exp < prereq.req_value:
                    failed_gates.push({type: 'exp_bank_saturation', detail: 'Need {req_value} banked ExP'})

            'cross_entity_skill':
                other_level = SELECT level FROM entity_skill_states
                               WHERE entity_id = prereq.ref_entity
                                 AND skill_node_id = prereq.ref_node
                if other_level < prereq.req_value:
                    other_node = SELECT node_key, display_name_id FROM skill_nodes
                                  WHERE id = prereq.ref_node
                    other_entity = SELECT name FROM entities WHERE id = prereq.ref_entity
                    failed_gates.push({type: 'cross_entity_skill',
                                       entity: other_entity.name,
                                       node: other_node.display_name,
                                       detail: '{entity} {node} Lv.{req_value} (currently Lv.{level})'})

            'cross_entity_node':
                other_state = SELECT purchased FROM entity_skill_states
                               WHERE entity_id = prereq.ref_entity
                                 AND skill_node_id = prereq.ref_node
                if NOT other_state.purchased:
                    other_node = SELECT ...  -- same as above

    if failed_gates is empty:
        return {state: 'available', node: node}
    else:
        return {state: 'locked', node: node, gates: failed_gates}
```

The resolver does **not** recurse into  or  gates during a single call — that would make it unpredictably expensive. Instead, the **UI layer** calls  for the target node, then offers a "Trace chain" button that walks  links iteratively:

```
function trace_chain(node_id):
    chain = []
    current_id = node_id
    while current_id is not null:
        prereqs = SELECT * FROM skill_node_prerequisites
                   WHERE skill_node_id = current_id
                     AND prereq_type IN ('branch_progression',
                                          'cross_entity_skill',
                                          'cross_entity_node',
                                          'tier_requirement',
                                          'rank_requirement')
        if prereqs is empty: break
        first = prereqs[0]  -- sort_order ASC
        chain.append({node: current_id, gate: first})
        current_id = first.ref_node
    return chain
```

---

## UI: Traceable Chain Tooltip

The user-facing information must be digestible at a glance. Every locked node uses the following tooltip hierarchy:

```
+------------------------------------------------------+
| FIREBALL CLUSTER                     (Dimmed + icon) |
| Cost: 5 SP                                           |
+------------------------------------------------------+
| 🔒 Requires:                                         |
|   Gemama — Fire Handling Lv.3 (currently Lv.1)       |
|   [▶ Trace chain]                                    |
|                                                      |
|   └─ Gemama: Fire Handling Lv.3                      |
|        ├─ Gemama: Anvil Temper Lv.1 (missing)        |
|        └─ Branch progression — buy Anvil Temper      |
|                                                      |
|   └─ 魔王 Tier 2 (satisfied ✓)                      |
+------------------------------------------------------+
```

Each broken link is shown with the entity portrait (or a generic icon for structures), the missing skill, and the current vs. required value. Satisfied links in the chain are shown dimmed with a checkmark — the player can see the full path and exactly which link is broken.

The trace is **not** computed eagerly for every node on screen (too expensive). Instead:

1. **Initial render** — the resolver runs a single depth for all visible nodes. Nodes show their immediate unsatisfied gate (e.g. "Requires: ゲママ — Fire Handling Lv.3").
2. **On hover / "Trace chain" click** — the client calls the iterative  and renders the full breadcrumb.

For the  visibility filter: if a category is rank-gated, all nodes in that category are excluded from the initial tree render (not just greyed out — invisible). The entity's tree UI only loads nodes from categories where the current rank satisfies .

---

## Circular Dependency Detection

Insert-time trigger prevents cycles:

```sql
-- SQLite does not have native recursive triggers, so this is enforced
-- at the application layer. Pseudocode for the INSERT guard:
function validate_no_cycle(new_prereq):
    visited = Set()
    queue = [(new_prereq.ref_node, new_prereq.skill_node_id)]
    while queue is not empty:
        (current_id, origin_id) = queue.pop()
        if current_id == origin_id:
            raise CycleDetected("Inserting this prerequisite creates a circular dependency")
        if current_id in visited: continue
        visited.add(current_id)
        children = SELECT skill_node_id FROM skill_node_prerequisites
                    WHERE ref_node = current_id
        for child in children:
            queue.push((child, origin_id))
```

This runs as a constraint check before every  or  on .

---

## Why a Single  Table

| Concern | Unified Table | Per-Entity Tables |
|---|---|---|
| Cross-entity prerequisite query |  — one table, no switching | Need to UNION all entity tables or hardcode lookups |
| Adding a new support character |  +  with their entity_id | Need  + migrate resolver |
| Dependency resolver simplicity | One query, one loop, one state-check per gate type | Resolver must switch on entity type to know which table to query |
| Rank gates |  prereq_type works identically for all entities | Would need per-table rank columns or JOINs against a rank table anyway |
| Tree UI rendering |  | Same query, just with a table name that depends on entity |
| Migration cost | Well-defined schema changes; one migration script | N scripts, N schema reviews |

The unified approach is strictly simpler to implement, query, and maintain. The single  column provides all the isolation the resolver needs.

---

## GM Config Entries

The rank thresholds are pulled from GM Config rather than hardcoded, allowing GMs to adjust pacing:

```sql
INSERT INTO support_ranks_gm (entity_key, rank_key, level_threshold, description_id) VALUES
    ('gemama', 'master_blacksmith',  '20', 'support_ranks.gemama.master_blacksmith.desc'),
    ('gemama', 'grand_blacksmith',   '40', 'support_ranks.gemama.grand_blacksmith.desc');
```

See the [GM Config](TDD_GM-Config) page for the general config storage approach.

---

## Designer Workflow

For a step-by-step guide on adding new skill nodes, branches, and dependencies, see [TDD_Skill-Designer-Guide.md](./TDD_Skill-Designer-Guide.md). That document provides:

- Complete SQL examples with natural key references
- Prerequisite type reference table  
- Validation checklist
- Runtime effect implementation patterns
- Template files and validation tools

The companion files `skill-validator.sh` and `skill-template.sql` in this directory provide practical tools for designers to validate and create new skill definitions.
