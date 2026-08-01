## Element Type Definitions

> **Implementation status:** The engine currently implements **6 elements** — `physical`, `fire`, `ice`, `lightning`, `holy`, `dark` (see `Element` enum in `sstd-core/src/entity.rs` and `editor/schemas/entity_defs.schema.json`). The remaining rows below are **design targets** (8 planned). The design maps `Boulders` → `physical` and `Thunder/Lightning` → `lightning`; `holy` and `dark` are engine additions. Wind and Oil are referenced in combo examples only (not in the table).

| ID | Element (code key) | Damage Type | Effect | Effective Against | Ineffective Against | Implemented |
|---|---|---|---|---|---|---|
| 1 | `physical` (design: Boulders) | Physical | AoE splash, knockback | Ground units | Flying | ✅ |
| 2 | `fire` | Magical (fire) | DoT, panic, anti-regeneration | Organic, beasts | Fire-resistant, trolls | ✅ |
| 3 | `ice` | Magical (ice) | Freeze, slow, attack speed reduction | Fast units, flying | Fire-based, trolls | ✅ |
| 4 | `lightning` (design: Thunder/Lightning) | Magical (electric) | Chain damage, stun | Mechanical | Grounded constructs | ✅ |
| 5 | `holy` | Magical (holy) | — | Undead, dark-aligned | — | ✅ |
| 6 | `dark` | Magical (dark) | — | Holy-aligned | — | ✅ |
| 7 | Laser | Physical (piercing) | Instant-hit, high penetration, no projectile | All (ignores evasion) | Shielded (reduced) | ⬜ planned |
| 8 | Random Teleport | Utility | Teleports target to random map location | Groups (splits them) | Boss-type (immune) | ⬜ planned |
| 9 | Curse | Magical (dark) | Random debuff (weakness/silence/confusion/fear) | Organic | Constructs | ⬜ planned |
| 10 | Poison | Chemical | DoT, stacking multiplier | Beasts, humanoids, lightly-armored | Trolls, constructs, autonomous | ⬜ planned |
| 11 | Sleep | Chemical | Enemy stops, becomes vulnerable | Humanoids, beasts | Undead, constructs, autonomous | ⬜ planned |
| 12 | Fatigue | Chemical | Attack speed reduction, accuracy drop | Biological units | Autonomous, constructs | ⬜ planned |
| 13 | Acid | Chemical | Armor degradation, DoT | Armored units, constructs | Unarmored units | ⬜ planned |
| 14 | Water | Magical (water) | Wet status (conductivity enabler), slow | Fire-based | Water-resistant | ⬜ planned |

## Element Effectiveness Formula

```sql
damage_multiplier = base_damage × effectiveness_multiplier

effectiveness_multiplier:
  Effective against:      1.5
  Neutral:               1.0
  Ineffective against:   0.5
  Immune:                0.0

protection_reduction:
  effective_damage = damage × (1 - target_protection_vs_element)
```

## Conversion System

> **Implementation status:** Not yet implemented — design target. Config keys listed below use the `element_` snake_case prefix; the `element.conversionBaseCost` dotted form in the formula is deprecated notation.

```sql
conversion_cost = base_cost × (1 + abs(tier_new - tier_old) × tier_penalty)
-- base_cost = 50 魔石 (configurable: element_conversionBaseCost)
-- tier_penalty = 0.2 per tier difference (configurable: element_conversionTierPenalty)

Example: Converting Fire (tier 4) to Ice (tier 2):
  cost = 50 × (1 + |2 - 4| × 0.2) = 50 × 1.4 = 70 魔石
```

## Multi-Element Combos

> **Implementation status:** Not yet implemented. Combos reference elements beyond the current 6-element enum (`Water`, `Wind`, `Oil`, `Acid`, `Poison`), so they are design targets pending element expansion.

Combo trigger: tower fires elements in sequence within a configurable window ( default 1.0 second).

| Combo | Sequence | Bonus Effect | Config Key | Default Bonus |
|---|---|---|---|---|
| Electrocution | Water → Lightning | +N% damage, longer stun |  | 1.5 |
| Firestorm | Fire → Wind | +N% burn damage, faster DoT ticks |  | 1.3 |
| Napalm | Oil → Fire | +N turns extra burn, area spread |  | 3 |
| Flash Freeze | Water → Ice | +N% slow duration |  | 1.5 |
| Corrosion | Acid → Lightning | +N% armor reduction |  | 1.4 |
| Toxic Cloud | Poison → Wind | +N% AoE radius, faster DoT ticks |  | 1.3 |
| Shrapnel | `physical` (design: Boulders) → Fire | +N% AoE splash |  | 1.4 |

Each combo requires a specific upgrade node in the relevant support staff's skill tree. Higher combo tiers increase the bonus multiplier.

```sql
combo_damage = base_damage × bonus_multiplier[combo_tier]
-- combo_tier ranges 1-5, unlocked via skill tree nodes
```

## Element Tier System

> **Implementation status:** Not yet implemented — design target. Requires the full 14-element roster and skill-tree tier nodes.

Elements have 9 tiers (Lv1-Lv9). Each tier increases:

```
Tier effects per level:
  - DoT tick rate: +10% per tier
  - Duration: +1 second per tier
  - AoE radius: +1 tile per 3 tiers
  - Debuff strength: +0.1 multiplier per tier

Unlock: each tier requires the corresponding support staff's skill tree node
  - Fire/Gemama: Fire Handling Lv1-Lv9
  - Lightning/Bunnira: Clockwork Lightning Lv1-Lv9
  - Poison/Nia: Toxin Refinement Lv1-Lv9
  - Barrier/Lila: Structural Barrier Lv1-Lv9
  - etc.
```

## Extensions (Secondary Weapons)

> **Implementation status:** Not yet implemented — design target.

```sql
-- Extension does not consume 魔石 but has reduced stats
extension_damage   = primary_damage × 0.3
extension_range    = primary_range × 0.5
extension_firerate = primary_firerate × 0.5

-- Each extension reduces primary firing rate:
primary_firerate_penalty = 1.0 - (N_extensions × 0.2)
```

No 魔石 cost, but ammo-limited (type-dependent).

<a id="gm-config"></a>
## GM Config Parameters

> **Implementation status:** Design target — none of these keys are seeded in the current `config` table (see `sstd-core/src/config.rs`).

| Key | Type | Default | Description |
|---|---|---|---|
| element_conversionBaseCost | int | 50 | Base 魔石 cost for element conversion |
| element_conversionTierPenalty | float | 0.2 | Additional cost per tier difference |
| element_effectiveMultiplier | float | 1.5 | Damage multiplier when effective |
| element_ineffectiveMultiplier | float | 0.5 | Damage multiplier when ineffective |
| element_comboTriggerWindow | float | 1.0 | Time window (seconds) for combo trigger |
| element_comboElectrocutionDmg | float | 1.5 | Damage multiplier |
| element_comboFirestormDmg | float | 1.3 | Damage multiplier |
| element_comboNapalmExtraTurns | int | 3 | Extra burn duration turns |
| element_comboFlashFreezeMult | float | 1.5 | Slow duration multiplier |
| element_comboCorrosionMult | float | 1.4 | Armor reduction multiplier |
| element_comboToxicCloudMult | float | 1.3 | AoE radius multiplier |
| element_comboShrapnelMult | float | 1.4 | AoE splash multiplier |
| element_comboTierMultiplier | float | 0.2 | Bonus multiplier per combo tier |
