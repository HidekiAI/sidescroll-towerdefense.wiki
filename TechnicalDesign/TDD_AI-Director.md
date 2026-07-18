## AI Director

The off-screen AI director composes enemy convoys adaptively.

### Input Data

```sql
inputs:
  - player_tower_composition: [{element, count, avg_tier}]
  - previous_wave_stats: {destroyed_towers: int, survived_units: [{type, count}], damage_taken: int}
  - difficulty: {easy, normal, hard}
  - distance_from_village: int (in screens)
  - available_enemy_roster: [{unit_type, tier_gate}]
  - wave_number: int
```

### Wave Composition Algorithm

```sql
Algorithm: ComposeWave(inputs)
  budget = calculate_budget(difficulty, distance, wave_number)
    -- budget = base_enemy_points × difficulty_mult × (1 + 0.2 × distance) × (1 + 0.1 × wave_number)
    -- base_enemy_points: configurable (aiDirector.baseEnemyPoints, default 100)
    -- difficulty_mult: easy 0.7, normal 1.0, hard 1.4

  composition = []

  -- 1. Counter-pick against player elements
  counter_units = select_counter_units(player_tower_composition)
    -- If player has many ice towers → add fire-resistant units to pool
    -- If player has many anti-mechanical (lightning) → add organic-heavy pool
    -- Algorithm: for each player element E with count > threshold, add units with resistance to E
  add_to_available_pool(counter_units)

  -- 2. Assign roles within budget
  vanguard = select_units(budget × 0.35, high_hp, slow)
  line     = select_units(budget × 0.25, standard, damage_dealers)
  rear     = select_units(budget × 0.25, siege, healers)
  flankers = select_units(budget × 0.15, fast, low_hp)

  composition = build_convoy(vanguard, line, rear, flankers)

  -- 3. Merge surviving units from previous waves
  if has_survivors(previous_wave):
    merged_convoy = merge_convoys(composition, previous_wave_survivors)
    -- survivors appear at the position they ended the previous wave
  else:
    merged_convoy = composition

  return merged_convoy
```

### Convoy Composition

A convoy has 4 roles:

| Role | Position | HP Priority | Speed Priority | Count (per budget) |
|---|---|---|---|---|
| Vanguard | Front | High | Slow | 1-3 units |
| Line | Middle | Medium | Medium | 3-8 units |
| Rear | Back | Low-Medium | Medium | 1-3 units |
| Flankers | Side paths | Low | Very fast | 0-3 units |

### Speed Formula

```sql
convoy_speed = min(speed of all VANGUARD units)
-- If no vanguard: use slowest unit in LINE
-- If no line either: use slowest unit overall
-- Ranged units in REAR that match the speed of VANGUARD: "well-orchestrated wave"
-- If ranged unit is faster than front: it lags behind
-- If ranged unit is slower than front: front must slow down
```

### Wave Scaling

```sql
difficulty_multiplier:
  easy:   0.7
  normal: 1.0
  hard:   1.4

distance_scaling:  1 + 0.2 × screens_from_village
wave_scaling:      1 + 0.1 × wave_number

effective_enemy_hp = base_hp × difficulty_mult × distance_scaling
effective_enemy_damage = base_damage × difficulty_mult × distance_scaling
enemy_exp_share = base_exp × 1.2^distance_from_village
```

### Counter-Pick Logic

```sql
for each element E in player_tower_composition where count(E) > threshold:
  if E == ice:       add_to_pool(fire-resistant units, trolls)
  if E == lightning: add_to_pool(organic-heavy units, grounded constructs)
  if E == fire:      add_to_pool(fire-resistant units, fast units that close distance quickly)
  if E == poison:    add_to_pool(constructs, autonomous weapons, trolls)
  if E == acid:      add_to_pool(unarmored units, fast flankers)
  if E == boulders:  add_to_pool(flying units, fast flankers)
```

### Dynamic Escalation

If a player destroys 100% of waves for 3+ consecutive waves, the AI director escalates:

```sql
if consecutive_wave_wipes >= 3:
  escalation_level += 1
  -- Adds one of:
  --   "healer_buff": add +1 healer per wave
  --   "tier_bump": raise all enemy tiers by 1
  --   "flanker_rush": add +2 flankers per wave
  --   "boss_wave": force a boss-type vanguard (war mammoth, lesser dragon)
```

### Available Roster

Enemy roster availability is gated by distance:

| Screen Distance | Available Units |
|---|---|
| 1-2 | Human foot soldiers, archers, light cavalry |
| 3-4 | Elven archers, mages, dwarven vanguard, calvary |
| 5-7 | Lesser dragons, wyverns, catapults, ogre mercs |
| 8+ | War mammoths, full siege train, hero-class units |

<a id="gm-config"></a>
## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| ai_baseEnemyPoints | int | 100 | Base budget for wave composition |
| ai_easyMultiplier | float | 0.7 | Easy difficulty multiplier |
| ai_normalMultiplier | float | 1.0 | Normal difficulty multiplier |
| ai_hardMultiplier | float | 1.4 | Hard difficulty multiplier |
| ai_budgetPerScreen | float | 0.2 | Budget increase per screen from village |
| ai_budgetPerWave | float | 0.1 | Budget increase per wave number |
| ai_hpPerScreen | float | 0.2 | Enemy HP increase per screen |
| ai_damagePerScreen | float | 0.2 | Enemy damage increase per screen |
| ai_expPerScreen | float | 0.2 | Enemy ExP share increase per screen |
| ai_escalationWipeThreshold | int | 3 | Waves wiped before escalation |
| ai_budgetVanguardFraction | float | 0.35 | Fraction of budget for vanguard |
| ai_budgetLineFraction | float | 0.25 | Fraction of budget for line |
| ai_budgetRearFraction | float | 0.25 | Fraction of budget for rear |
| ai_budgetFlankerFraction | float | 0.15 | Fraction of budget for flankers |
| ai_counterPickThreshold | int | 3 | Min tower count to trigger counter-pick |

<a id="beast-config"></a>
## Beasts & 魔石 Config

| Key | Type | Default | Description |
|---|---|---|---|
| ai_beastSpawnRate | float | 0.2 | Chance per tick for a beast to spawn (0–1) |
| ai_crystalDropRate | float | 0.3 | Chance a beast drops a crystal on defeat |
| ai_crystalPowerBase | int | 50 | Base power value for crystals |
| ai_crystalPowerVariance | int | 100 | Random power variance for crystals |
| ai_beastRespawnTime | int | 300 | Seconds for beasts to respawn after defeat |
| ai_maxBeastsPerScreen | int | 5 | Max concurrent beasts on a single screen |
| ai_beastLevelScaling | float | 1.1 | Beast level multiplier per screen distance |
| ai_beastHPMultiplier | float | 1.0 | Global beast HP multiplier |
| ai_beastDamageMultiplier | float | 1.0 | Global beast damage multiplier |
| ai_crystalShardDrop | int | 3 | Base crystal shards dropped per kill |

---

## AI Agent Integration

> The AI Director's parameters can be tuned by an external AI agent (LLM) via **ConfigService** (see [TDD_Agent-Action-Architecture.md](TDD_Agent-Action-Architecture.md#5-configservice)).

### Tunable Parameters for AI Agent

The AI Agent can observe wave outcomes and suggest adjustments to these parameters:

| Parameter | Type | Default | What Agent Observes | Suggestion Logic |
|-----------|------|---------|---------------------|------------------|
| `ai_baseEnemyPoints` | int | 100 | Wave survival rate | If >80% survive → increase; if <30% → decrease |
| `ai_budgetVanguardFraction` | float | 0.35 | Tank-to-damage ratio | Too many tanks → reduce vanguard |
| `ai_counterPickThreshold` | int | 3 | Player element spam | Spamming one element → lower threshold |
| `ai_escalationWipeThreshold` | int | 3 | Difficulty spikes | Escalation too frequent → increase threshold |

### gRPC API (via ConfigService)

```protobuf
// Defined in ConfigService (TDD_Agent-Action-Architecture)
rpc GetConfig(Empty) returns (ConfigSnapshot);
rpc SetConfigParam(SetConfigParamRequest) returns (ConfigParamResult);
rpc GetAIDirectorConfig(Empty) returns (AIDirectorConfig);
rpc SetAIDirectorParam(SetAIDirectorParamRequest) returns (ConfigParamResult);
rpc ExportOverrides(Empty) returns (ExportResult);

// Wave metrics via MetaService (TDD_Agent-Action-Architecture)
rpc GetWaveStats(WaveStatsRequest) returns (WaveStats);  // MetaService
```

### AI Agent Workflow

```
1. Agent calls MetaService.GetWaveStats(5) → 90% survival
2. Agent calls ConfigService.GetAIDirectorConfig() → ai_baseEnemyPoints = 100
3. Agent calls ConfigService.SetAIDirectorParam('baseEnemyPoints', '130')
4. Player plays wave 6 — agent calls MetaService.GetWaveStats(6)
5. If balanced → agent calls ConfigService.ExportOverrides() → JSONC
6. Designer reviews JSONC → updates SQLite3 config
```

### Why ConfigService Instead of Direct SQLite3 Edits?

| Approach | Problem |
|----------|---------|
| Edit .sqlite3 during gameplay | Requires reload, breaks state |
| Cheat engine / memory editing | Undetectable, no audit trail |
| **ConfigService (gRPC)** | Clean, logged, exportable, auditable |
