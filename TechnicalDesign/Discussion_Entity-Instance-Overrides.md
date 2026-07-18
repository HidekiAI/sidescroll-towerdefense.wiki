# Design Discussion: Entity Instance Override System

> **Status:** Open — awaiting decision
> **Date:** 2026-07-18
> **Context:** TDD_Entity-Instance-System extension discussion

---

## Topic: How to Handle Scenario-Specific Tweaks

### Example Use Case: Mine Cart Transport

**Entity:** `mine.transport.mine_cart`

**Attributes (entity_def_attributes):**
- `maxDurability`, `maxCapacity`, `maxSpeed`, `maxAcceleration`, `maxDeceleration`
- `description`: "transport container to haul maseki from mine to the storage building"

**Modifiers (modifier_defs):**
- `transport.friction`: speed multiplier, lower = faster (e.g., 0.25 = ice, 0.75 = normal)
  - Note: braking must be strengthened or entity takes collision damage

**Instance attributes (entity_instances):**
- `slotX`, `slotY`, `speed`, `acceleration`, `capacity`, `HP`
- Deceleration = negative acceleration

### The Problem

Suppose `maxSpeed = 1 slot/second` feels too slow. There are multiple ways to fix it:

| # | Method | Scope | Persistence |
|---|--------|-------|-------------|
| 1 | Edit `maxSpeed` in `entity_def_attributes` | Global, permanent | SQLite (committed to git) |
| 2 | Change `transport.friction` default in `modifier_defs` | Global, permanent | SQLite (committed to git) |
| 3 | Override per-instance at spawn (instance_modifiers) | Per-instance, temporary | SQLite (rows with expires_at) |
| 4 | Override via scenario config (config_override_values) | Scenario-wide, temporary | SQLite (one override active at a time) |

### User's Mental Model

- **Global permanent change** = Edit the SQLite config directly (templates are read-only constants)
- **Scenario-specific** = Use override system (config_override_values table)
- Example: "Speed Cart Challenge" scenario = override maxSpeed for all carts in that scenario

---

## Open Questions

### Q1: Should config_override_values override modifier_defs.base_value?

**Option A: Allow Modifier Overrides**
```sql
-- "Ice World" scenario
INSERT INTO config_override_values (override_id, domain, key, value) VALUES
((SELECT id FROM config_overrides WHERE name = 'ice_world'),
 'modifier', 'transport.friction', '0.25');
```

Resolution: base → config_override → modifier → instance_modifiers

| Pros | Cons |
|------|------|
| Full flexibility | Two sources of truth for modifier values |
| Consistent with attribute override pattern | Debugging requires checking both tables |
| No new definitions per scenario | Resolution gains another merge layer |

**Option B: Modifiers Are Immutable Constants (Recommended)**
```sql
-- Want different friction? Create new modifier definition
INSERT INTO modifier_defs (modifier_key, category, operation, base_value, priority) VALUES
('transport.friction.ice', 'speed', 'multiply', 0.25, 100);
```

| Pros | Cons |
|------|------|
| Single source of truth | More rows in modifier_defs |
| Easier to debug | Swapping requires slot changes |
| Clean mental model | Creating definitions for each variant |

**Option C: Hybrid — Modifier Presets (Separate Table)**
```sql
CREATE TABLE modifier_override_values (
    id            INTEGER PRIMARY KEY,
    override_id   INTEGER NOT NULL REFERENCES config_overrides(id),
    modifier_key  TEXT NOT NULL,
    base_value    TEXT NOT NULL,
    UNIQUE(override_id, modifier_key)
);
```

| Pros | Cons |
|------|------|
| Explicit — separate table | Extra table, extra JOIN |
| Doesn't pollute config_override_values | Still two sources of truth |
| Clear intent | More schema complexity |

### Q2: How many scenarios will need different modifier values?

- If < 5: Option B (immutable modifiers, create new definitions)
- If > 5: Option C (modifier presets table)

### Q3: Should entity_def_modifier_slots reference specific modifier_defs or just categories?

Currently category-based (any modifier in that category can apply). If we want scenario-specific modifier swapping, might need to reference specific modifier_defs.

### Q4: For mine_cart, is transport.friction always a multiplier?

Could it be additive in some scenarios? Affects whether we need multiple definitions.

---

## Naming Discussion

**Question:** What to call "template"?

**Options:**
- "Template" — generic, widely understood
- "Definition" — precise, matches `entity_defs` table name
- "Blueprint" — clear intent

**Current TDD uses:** "entity definition" (`entity_defs` table)

---

## Resolution Formula (Current)

```
resolved_value(I, A) =
    base_value(entity_def_attributes.default_value)
      → × override_multiplier(override_domain, A)     -- if active override exists
      → + override_addend(override_domain, A)          -- if active override exists
      → apply_modifiers(base × override_mult + override_add, modifiers_for(I, A))
```

**Question:** Does this need to change based on Q1 decision?

---

## Next Steps

1. Decide Q1 (modifier override mechanism)
2. Decide Q2-Q4 based on Q1
3. Update TDD_Entity-Instance-System.md with:
   - Updated resolution formula
   - New examples for scenario-specific tweaks
   - Clarification on modifier immutability
4. Update TDD_GM-Config.md if Option C chosen (new table)
