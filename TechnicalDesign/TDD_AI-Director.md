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

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `aiDirector.baseEnemyPoints` | int | 100 | Base budget for wave composition |
| `aiDirector.difficultyMultiplier.easy` | float | 0.7 | Easy difficulty multiplier |
| `aiDirector.difficultyMultiplier.normal` | float | 1.0 | Normal difficulty multiplier |
| `aiDirector.difficultyMultiplier.hard` | float | 1.4 | Hard difficulty multiplier |
| `aiDirector.distanceScalingFactor` | float | 0.2 | Budget increase per screen from village |
| `aiDirector.waveScalingFactor` | float | 0.1 | Budget increase per wave number |
| `aiDirector.hpScalingPerScreen` | float | 0.2 | Enemy HP increase per screen |
| `aiDirector.damageScalingPerScreen` | float | 0.2 | Enemy damage increase per screen |
| `aiDirector.expScalingPerScreen` | float | 0.2 | Enemy ExP share increase per screen |
| `aiDirector.consecutiveWipeThreshold` | int | 3 | Waves wiped before escalation |
| `aiDirector.vanguardBudgetFraction` | float | 0.35 | Fraction of budget for vanguard |
| `aiDirector.lineBudgetFraction` | float | 0.25 | Fraction of budget for line |
| `aiDirector.rearBudgetFraction` | float | 0.25 | Fraction of budget for rear |
| `aiDirector.flankerBudgetFraction` | float | 0.15 | Fraction of budget for flankers |
| `aiDirector.counterPickThreshold` | int | 3 | Min tower count to trigger counter-pick |
