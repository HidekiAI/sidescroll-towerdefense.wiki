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

## Topic: SQLite3 Integrity & AI Agent Integration

> **Status:** Open — awaiting decision
> **Date:** 2026-07-18
> **Context:** How to handle external modifications, cheating, and AI agent tweaking

### The Problem

We want AI agents (LLMs) to assist with gameplay tweaking — monitoring, suggesting, and applying balance changes in real-time. This requires a clean API, not file edits.

### Core Principles

| Data Type | Format | Read When | Modified By |
|-----------|--------|-----------|-------------|
| Config templates | `.sqlite3` | App start (once) | Git commits only |
| Scenario progression | `.jsonc` | Scenario start | Game on completion |
| Runtime state | Memory | Every frame | gRPC API (AI agents, debug console) |

### SQLite3 Integrity Rules

| Change Type | Detection | Behavior |
|-------------|-----------|----------|
| Schema change (column add/remove) | Version mismatch (MAJOR/MINOR bump) | **CRASH** — incompatible version |
| Data change (rows added/removed) | Checksum of row count? | **IGNORE** — already loaded into memory |
| External edit between sessions | Next app start loads new values | **OK** — picks up new defaults |

**Rule:** SQLite3 is read ONCE at app start. Never reloaded mid-scenario. External edits are fine between sessions.

### Can JSONC Have Whole Rows?

**Yes.** JSONC can contain:
```jsonc
{
  "scenario_progression": {
    "completed": ["magma_fissures", "frozen_peaks"],
    "skill_points": 42,
    "inventory": [...]
  },
  "config_overrides": {
    "difficulty.enemyHpMultiplier": 0.6,
    "tower.ballista.attackRange": 10
  }
}
```

But JSONC is for **progression and overrides**, not for replacing SQLite3 schema tables.

### AI Agent Integration via gRPC

```
┌─────────────────────────────────────────────────────────────┐
│  AI AGENT (LLM)                                            │
│  - Monitors gameplay metrics                                │
│  - Suggests balance changes                                 │
│  - Applies tweaks via gRPC                                  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  gRPC API (Runtime State)                                   │
│  - GetGameState() → current metrics                         │
│  - SetConfigOverride(domain, key, value) → runtime tweak    │
│  - ApplyInstanceModifier(instance_id, mod_key, value)       │
│  - ExportOverrides() → generate JSONC                       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  GAME ENGINE (Memory)                                       │
│  - All instance data, positions, modifiers                  │
│  - Persisted to JSONC on auto-save — crash loses last transition │
│  - Changes via gRPC are logged for export                   │
└─────────────────────────────────────────────────────────────┘
```

### AI Agent Workflow

1. **Observe** — Agent calls `GetGameState()` to read metrics
2. **Analyze** — Agent determines "mine carts feel too slow"
3. **Suggest** — Agent proposes `maxSpeed 1.0 → 2.0`
4. **Apply** — Agent calls `SetConfigOverride('transport', 'mine_cart.maxSpeed', '2.0')`
5. **Test** — Player continues, agent monitors impact
6. **Export** — If satisfied, agent calls `ExportOverrides()` → generates JSONC
7. **Commit** — Designer reviews JSONC, updates SQLite3 default_value

### AI Agent Tuning the AI Director

The AI Director (enemy wave composer) has tunable parameters that the AI Agent can help optimize:

```
┌─────────────────────────────────────────────────────────────┐
│  AI AGENT (LLM)                                            │
│  - Observes wave outcomes (kills, survivals, player HP)     │
│  - Analyzes difficulty curve (too easy? too hard?)          │
│  - Suggests AI Director parameter adjustments               │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  gRPC API                                                   │
│  - GetAIDirectorConfig() → current parameters               │
│  - SetAIDirectorParam(key, value) → runtime override        │
│  - GetWaveStats(wave_number) → outcome metrics              │
│  - ExportAIDirectorConfig() → generate JSONC                │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  AI DIRECTOR (Game System)                                  │
│  - Composes enemy convoys adaptively                        │
│  - Uses tunable parameters for budget, roles, counter-picks │
│  - Parameters stored in ai_director_config table            │
└─────────────────────────────────────────────────────────────┘
```

**Example AI Director Parameters:**

| Parameter | Default | AI Agent Might Suggest |
|-----------|---------|----------------------|
| `baseEnemyPoints` | 100 | "Increase to 120 — player clearing waves too easily" |
| `vanguardFraction` | 0.35 | "Reduce to 0.25 — too many tanks, not enough damage" |
| `counterPickThreshold` | 3 | "Lower to 2 — player spams ice towers, needs more counters" |
| `survivorMergeBonus` | 1.2 | "Increase to 1.5 — survivors should feel more threatening" |

**Workflow:**
1. Agent observes: "Wave 5 had 90% survival rate — too easy"
2. Agent suggests: "Increase `baseEnemyPoints` from 100 to 130"
3. Agent applies via gRPC: `SetAIDirectorConfig('baseEnemyPoints', '130')`
4. Player plays wave 6 — agent monitors new outcome
5. If balanced → agent exports config → designer commits to SQLite3

### Why Not Edit SQLite3 Directly?

| Approach | Problem |
|----------|---------|
| Edit .sqlite3 during gameplay | Requires reload, breaks state, detectable |
| Cheat engine / memory editing | Undetectable, no audit trail |
| **gRPC API** | Clean, logged, exportable, auditable |

---

## Topic: Agent-Action Architecture

> **Status:** Superseded by [TDD_Agent-Action-Architecture.md](TDD_Agent-Action-Architecture.md)
> **Date:** 2026-07-18

The Agent-Action Architecture has moved to a standalone TDD organized by **gRPC service boundary**:

| Service | Actions | Auth | Rate | LoS |
|---------|---------|------|------|-----|
| **EntityService** | PlaceTower, SellEntity, UpgradeEntity | Player | 10/s | Yes |
| **BehaviorService** | SetTargetPriority, SetWaypoint, SetStance | Player | 10/s | Yes |
| **PerceptionService** | InspectEntity, ListVisible, GetTerrainInfo | Player | 50/s | Yes |
| **MetaService** | GetGameState, GetWaveStats | Player | 50/s | No |
| **ConfigService** | SetConfigParam, ExportOverrides | Agent | 10/s | No |
| **CameraService** | SwitchCamera, GetCameraView | Agent | 10/s | N/A |
| **AdminService** | ForceWave, OverrideEntity | GM | 100/s | No |

See [TDD_Agent-Action-Architecture.md](TDD_Agent-Action-Architecture.md) for full proto definitions, lifecycle descriptions, performance analysis, and open questions Q8–Q12.

### Open Questions

**Q5: Should we detect external SQLite3 edits?**
- Option A: Ignore (already loaded into memory)
- Option B: Warn in logs (but don't crash)
- Option C: Crash if schema checksum mismatches

**Q6: Should JSONC overrides be merged with SQLite3 defaults?**
- Currently: config_override_values table in SQLite3
- Alternative: JSONC file with overrides, merged at runtime

**Q7: gRPC API scope?**
- Minimal: Get/Set config overrides only
- Full: Get/Set instance modifiers, positions, game state
- Read-only: Agent can observe but not modify

---

## Next Steps

1. Decide Q1 (modifier override mechanism)
2. Decide Q5-Q7 (SQLite3 integrity, JSONC, gRPC scope)
3. Update TDD_Entity-Instance-System.md with:
   - Updated resolution formula
   - New examples for scenario-specific tweaks
   - Clarification on modifier immutability
4. Update TDD_GM-Config.md if Option C chosen (new table)
5. Create TDD_AI-Agent-Integration.md with gRPC API spec
