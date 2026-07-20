> This document provides a step-by-step guide for game designers to add new skill nodes, branches, and dependencies to the SSTD skill system. It covers the complete workflow from data definition to runtime effects and validation.

---

## Overview

The skill system follows a data-driven architecture where all skill definitions live in SQLite tables. Designers can add new skills by inserting records into these tables following specific patterns. The system automatically validates prerequisites, enables nodes when conditions are met, and applies effects at runtime.

## Quick Reference: Skill Node Lifecycle

1. **Definition** → Designer inserts skill metadata into `skill_nodes`
2. **Prerequisites** → Designer defines gates in `skill_node_prerequisites`
3. **Validation** → System checks references and prevents cycles
4. **Runtime State** → Player purchases/levels nodes in `entity_skill_states`
5. **Effect Application** → Game systems query node states and apply effects

---

## Step 1: Defining New Entities (Characters/Structures)

Before adding skill nodes, ensure the entity exists:

```sql
-- Check if entity exists
SELECT key, id FROM entities WHERE key = 'new_mage';

-- If not, create it
INSERT INTO entities (key, name_id, entity_type) VALUES
    ('new_mage', 'entity.new_mage.name', 'support_staff');
```

**Key Columns:**
- `key`: Unique identifier used in code (e.g., 'new_mage')
- `name_id`: Localization key for display name
- `entity_type`: 'support_staff', 'player', or 'structure'

## Step 2: Assigning Skill Categories

Entities need access to skill categories:

```sql
-- Grant category to entity
INSERT INTO skill_category_grants (entity_id, skill_category_id, min_rank_id)
SELECT 
    e.id,
    c.id,
    NULL  -- or rank_id if category is rank-gated
FROM entities e, skill_categories c
WHERE e.key = 'new_mage' 
  AND c.key = 'elemental_magic';
```

## Step 3: Creating Skill Nodes

### Basic Node Definition

```sql
-- Insert a new skill node
INSERT INTO skill_nodes (
    entity_id,
    category_id,
    node_key,
    display_name_id,
    description_id,
    max_level,
    base_sp_cost,
    sp_cost_per_level,
    sort_order,
    icon_asset
) 
SELECT 
    (SELECT id FROM entities WHERE key = 'new_mage'),
    (SELECT id FROM skill_categories WHERE key = 'elemental_magic'),
    'new_mage.fire_bolt',                -- Unique node identifier
    'skill.new_mage.fire_bolt.name',     -- Localization key for name
    'skill.new_mage.fire_bolt.desc',     -- Localization key for description
    5,                                   -- Maximum level
    3,                                   -- SP cost for level 1
    1,                                   -- Additional SP per level
    10,                                  -- UI sort order
    'icons/skills/fire_bolt.png'         -- Optional icon path
;
```

### Node Key Convention
- Format: `{entity_key}.{skill_name}`
- Examples: `gemama.fire_handling`, `nia.powder_base`
- Must be unique per entity

### Cost Calculation Formula
```
Total SP for level N = base_sp_cost + (N-1) * sp_cost_per_level
Example: base=3, per_level=1, level=5 → 3 + 4*1 = 7 SP total
```

## Step 4: Defining Prerequisites (Gates)

### Prerequisite Types Reference

| Type | Purpose | Required Columns |
|------|---------|------------------|
| `sp_cost` | SP availability check | (none) |
| `branch_progression` | Parent node requirement | `ref_node` |
| `tier_requirement` | 魔王 ascension tier | `req_value` |
| `scenario_clear` | Scenario completion | `ref_scenario` |
| `hidden_threshold` | Hidden metric | `threshold_key`, `req_value` |
| `exp_bank_saturation` | Banked ExP | `req_value` |
| `rank_requirement` | Support staff rank | `req_value` (rank id) |
| `cross_entity_skill` | Other entity's skill level | `ref_entity`, `ref_node`, `req_value` |
| `cross_entity_node` | Other entity owns node | `ref_entity`, `ref_node` |

### Example Prerequisites

```sql
-- 1. Branch progression (parent node must be purchased)
INSERT INTO skill_node_prerequisites (
    skill_node_id, prereq_type, ref_node, sort_order
)
SELECT 
    sn.id,
    'branch_progression',
    (SELECT id FROM skill_nodes WHERE node_key = 'new_mage.basic_magic'),
    10
FROM skill_nodes sn 
WHERE sn.node_key = 'new_mage.fire_bolt';

-- 2. Cross-entity skill requirement (another entity's skill level)
INSERT INTO skill_node_prerequisites (
    skill_node_id, prereq_type, ref_entity, ref_node, req_value, sort_order
)
SELECT 
    sn.id,
    'cross_entity_skill',
    (SELECT id FROM entities WHERE key = 'nia'),
    (SELECT id FROM skill_nodes WHERE node_key = 'nia.powder_base'),
    2,  -- Required level
    20
FROM skill_nodes sn 
WHERE sn.node_key = 'new_mage.fire_bolt';

-- 3. Rank requirement (support staff title milestone)
INSERT INTO skill_node_prerequisites (
    skill_node_id, prereq_type, req_value, sort_order
)
SELECT 
    sn.id,
    'rank_requirement',
    (SELECT id FROM support_ranks WHERE entity_id = 
        (SELECT id FROM entities WHERE key = 'new_mage') 
     AND rank_key = 'archmage'),
    30
FROM skill_nodes sn 
WHERE sn.node_key = 'new_mage.fire_bolt';
```

### Important: Natural Key Pattern

Always use **subqueries with natural keys** (`key` columns) instead of hardcoding IDs:
- ✅ `(SELECT id FROM entities WHERE key = 'nia')`
- ❌ `2` (hardcoded entity_id)

## Step 5: Creating Skill Branches

Branches are organizational groupings defined by prerequisite chains:

```sql
-- Example: Three-level branch (Root → Intermediate → Advanced)
-- 1. Root node
INSERT INTO skill_nodes (...) VALUES (...);
-- 2. Intermediate node depends on root
INSERT INTO skill_node_prerequisites (...) VALUES 
    (intermediate_node_id, 'branch_progression', root_node_id, ...);
-- 3. Advanced node depends on intermediate  
INSERT INTO skill_node_prerequisites (...) VALUES 
    (advanced_node_id, 'branch_progression', intermediate_node_id, ...);
```

### Branch Naming Convention
Use alphabetical hierarchy in `sort_order`:
- A nodes: 10-19 (foundation)
- B nodes: 20-29 (intermediate) 
- C nodes: 30-39 (advanced)
- D nodes: 40-49 (master)

## Step 6: Circular Dependency Prevention

The system validates prerequisites before insertion:

```sql
-- Pseudocode from TDD_Skill-Dependency-Graph.md lines 517-530
function validate_no_cycle(new_prereq):
    visited = Set()
    queue = [(new_prereq.ref_node, new_prereq.skill_node_id)]
    while queue is not empty:
        (current_id, origin_id) = queue.pop()
        if current_id == origin_id:
            raise CycleDetected("Circular dependency")
        if current_id in visited: continue
        visited.add(current_id)
        children = SELECT skill_node_id FROM skill_node_prerequisites
                    WHERE ref_node = current_id
        for child in children:
            queue.push((child, origin_id))
```

**Designer Responsibility:** Ensure your prerequisite chains don't create loops.

---

## Runtime: Checking Node State and Effects

### 1. Is Node Enabled/Purchased?

```sql
-- Check if node is purchased for an entity
SELECT level, purchased 
FROM entity_skill_states
WHERE entity_id = (SELECT id FROM entities WHERE key = 'player_entity')
  AND skill_node_id = (SELECT id FROM skill_nodes WHERE node_key = 'target.node_key');
```

**Return values:**
- `level = 0, purchased = 0`: Not owned
- `level > 0, purchased = 1`: Purchased and leveled
- `level = 0, purchased = 1`: Purchased but not leveled (edge case)

### 2. Is Node Available (All Prerequisites Met)?

Use the dependency resolver (simplified):

```sql
-- Check all prerequisites for a node
SELECT 
    sn.node_key,
    es.level as current_level,
    CASE 
        WHEN EXISTS (
            -- Check for failed prerequisites
            SELECT 1 FROM skill_node_prerequisites snp
            WHERE snp.skill_node_id = sn.id
              AND NOT prerequisite_condition_met(snp, target_entity_id)
        ) THEN 'locked'
        ELSE 'available'
    END as availability
FROM skill_nodes sn
LEFT JOIN entity_skill_states es ON es.skill_node_id = sn.id 
    AND es.entity_id = target_entity_id
WHERE sn.node_key = 'target.node_key';
```

### 3. What Happens When Node is Enabled?

Skill effects are implemented in **game systems**, not the database. The database only tracks state.

**Common effect patterns:**

#### A. Attribute Modifiers
```rust
// In combat system
fn calculate_attack_damage(entity: &Entity) -> f32 {
    let base_damage = entity.base_attack;
    
    // Check for relevant skill nodes
    if skill_system.node_active(entity.id, "gemama.fire_handling") {
        let level = skill_system.node_level(entity.id, "gemama.fire_handling");
        base_damage * (1.0 + 0.1 * level as f32)  // 10% per level
    } else {
        base_damage
    }
}
```

#### B. Unlocking Abilities
```rust
// In ability system
fn get_available_abilities(entity: &Entity) -> Vec<Ability> {
    let mut abilities = base_abilities();
    
    if skill_system.node_purchased(entity.id, "new_mage.fire_bolt") {
        abilities.push(Ability::FireBolt {
            level: skill_system.node_level(entity.id, "new_mage.fire_bolt"),
        });
    }
    
    abilities
}
```

#### C. Production Modifiers
```rust
// In workshop system
fn calculate_production_time(recipe: &Recipe, workshop: &Workshop) -> Duration {
    let base_time = recipe.base_time;
    
    if skill_system.node_active(workshop.owner_id, "gemama.high_grade_fuel") {
        let level = skill_system.node_level(workshop.owner_id, "gemama.high_grade_fuel");
        base_time / (1.0 + 0.2 * level as f32)  // 20% faster per level
    } else {
        base_time
    }
}
```

## Step 7: Testing Your New Skills

### Validation Checklist

Before committing new skill definitions:

1. **Reference Validation**
   ```bash
   # Check all referenced entities exist
   grep -o "WHERE key = '[^']*'" your_skill_inserts.sql | \
     cut -d"'" -f2 | \
     xargs -I {} sqlite3 game.db "SELECT 1 FROM entities WHERE key = '{}'"
   ```

2. **Circular Dependency Check**
   ```bash
   # Use the system's validation tool
   skill-validator check-cycles your_skill_inserts.sql --db game.db
   ```

3. **Localization Key Verification**
   ```bash
   # Ensure localization keys are defined
   grep -o "'[^']*\\.name'" your_skill_inserts.sql | \
     xargs -I {} echo "Checking {}"
   ```

### In-Game Testing

1. **Load test database** with new skills
2. **Verify UI display**: Nodes appear in correct categories
3. **Test prerequisite chains**: Lock/unlock behavior
4. **Verify effects**: Gameplay changes as expected
5. **Check balance**: SP costs feel appropriate

---

## Common Patterns and Examples

### Pattern 1: Multi-Level Skill with Scaling Effects

```sql
-- Fire Bolt: 5 levels, each increases damage by 15%
INSERT INTO skill_nodes (...) VALUES (
    'new_mage.fire_bolt', 5, 3, 1, ...
);

-- Game system implementation:
fn fire_bolt_damage(level: u32) -> f32 {
    let base = 50.0;
    base * (1.0 + 0.15 * level as f32)
}
```

### Pattern 2: Branching Paths (Non-Exclusive)

```sql
-- C1, C2, C3 under same parent B
-- All can be purchased independently
INSERT INTO skill_node_prerequisites VALUES
    (c1_node_id, 'branch_progression', b_node_id, ...),
    (c2_node_id, 'branch_progression', b_node_id, ...),
    (c3_node_id, 'branch_progression', b_node_id, ...);
```

### Pattern 3: Cross-Entity Synergy

```sql
-- New mage needs alchemist's powder
INSERT INTO skill_node_prerequisites VALUES
    (new_mage_node_id, 'cross_entity_skill', nia_entity_id, nia_powder_node_id, 2, ...);
    
-- Game effect: Fire bolt causes powder explosions
if skill_system.node_active(caster, "new_mage.fire_bolt") 
   && skill_system.node_active(target, "nia.powder_coating") {
    apply_explosion_effect();
}
```

---

## Troubleshooting

### Problem: Node not appearing in UI
**Check:**
1. Entity has category grant: `SELECT * FROM skill_category_grants WHERE entity_id = ?`
2. Category is not rank-gated: `SELECT min_rank_id FROM skill_category_grants`
3. Node's `sort_order` is within visible range

### Problem: Node always locked
**Check:**
1. All prerequisites defined correctly
2. Cross-entity references use correct keys
3. Required levels are achievable (not higher than `max_level`)

### Problem: Effect not applying
**Check:**
1. Node is actually purchased (`purchased = 1`)
2. Game system queries the correct node key
3. Effect code handles level 0 (unpurchased) case

---

## Designer Workflow Summary

1. **Plan** skill tree on paper/diagram
2. **Write** SQL INSERT statements using natural key subqueries
3. **Validate** with `skill-validator` tool
4. **Test** in isolated test database
5. **Integrate** into main game database
6. **Document** effects for gameplay programmers
7. **Verify** in-game behavior matches design

## SQL Template Library

```sql
-- Template: New skill node with prerequisites
-- {{ENTITY}}, {{CATEGORY}}, {{NODE_KEY}}, {{DISPLAY_NAME}}, {{DESCRIPTION}}
-- {{MAX_LEVEL}}, {{BASE_COST}}, {{PER_LEVEL_COST}}, {{SORT_ORDER}}

INSERT INTO skill_nodes (...) SELECT ...;

-- {{PREREQ_TYPE}}, {{REF_ENTITY}}, {{REF_NODE}}, {{REQ_VALUE}}
INSERT INTO skill_node_prerequisites (...) SELECT ...;
```

---

## Related Documents

- [TDD_Skill-Dependency-Graph.md](./TDD_Skill-Dependency-Graph.md) - Core schema and resolver
- [GDD_Skill_Trees.General.md](../GameDesign/GDD_Skill_Trees.General.md) - Design principles
- [TDD_GM-Config.md](./TDD_GM-Config.md) - Configurable parameters
- Character-specific skill trees in [GDD_Skill_Trees.Characters.md](../GameDesign/GDD_Skill_Trees.Characters.md)

---

> **Remember**: The database defines **what** skills exist and **when** they're available. Game code defines **what happens** when skills are active. Designers control the former; programmers implement the latter.