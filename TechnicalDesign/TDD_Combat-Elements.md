## Element Type Definitions

| ID | Element | Damage Type | Effect | Effective Against | Ineffective Against |
|---|---|---|---|---|---|
| 1 | Boulders | Physical | AoE splash, knockback | Ground units | Flying |
| 2 | Fire | Magical (fire) | DoT, panic, anti-regeneration | Organic, beasts | Fire-resistant, trolls |
| 3 | Ice | Magical (ice) | Freeze, slow, attack speed reduction | Fast units, flying | Fire-based, trolls |
| 4 | Thunder/Lightning | Magical (electric) | Chain damage, stun | Mechanical | Grounded constructs |
| 5 | Laser | Physical (piercing) | Instant-hit, high penetration, no projectile | All (ignores evasion) | Shielded (reduced) |
| 6 | Random Teleport | Utility | Teleports target to random map location | Groups (splits them) | Boss-type (immune) |
| 7 | Curse | Magical (dark) | Random debuff (weakness/silence/confusion/fear) | Organic | Constructs |
| 8 | Poison | Chemical | DoT, stacking multiplier | Beasts, humanoids, lightly-armored | Trolls, constructs, autonomous |
| 9 | Sleep | Chemical | Enemy stops, becomes vulnerable | Humanoids, beasts | Undead, constructs, autonomous |
| 10 | Fatigue | Chemical | Attack speed reduction, accuracy drop | Biological units | Autonomous, constructs |
| 11 | Acid | Chemical | Armor degradation, DoT | Armored units, constructs | Unarmored units |
| 12 | Water | Magical (water) | Wet status (conductivity enabler), slow | Fire-based | Water-resistant |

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

```sql
conversion_cost = base_cost × (1 + abs(tier_new - tier_old) × tier_penalty)
-- base_cost = 50 maseki (configurable: element.conversionBaseCost)
-- tier_penalty = 0.2 per tier difference (configurable: element.conversionTierPenalty)

Example: Converting Fire (tier 4) to Ice (tier 2):
  cost = 50 × (1 + |2 - 4| × 0.2) = 50 × 1.4 = 70 maseki
```

## Multi-Element Combos

Combo trigger: tower fires elements in sequence within a configurable window (`combo.sequenceWindow` default 1.0 second).

| Combo | Sequence | Bonus Effect | Config Key | Default Bonus |
|---|---|---|---|---|
| Electrocution | Water → Lightning | +N% damage, longer stun | `combo.electrocution.bonus` | 1.5 |
| Firestorm | Fire → Wind | +N% burn damage, faster DoT ticks | `combo.firestorm.bonus` | 1.3 |
| Napalm | Oil → Fire | +N turns extra burn, area spread | `combo.napalm.bonusTurns` | 3 |
| Flash Freeze | Water → Ice | +N% slow duration | `combo.flashFreeze.bonus` | 1.5 |
| Corrosion | Acid → Lightning | +N% armor reduction | `combo.corrosion.bonus` | 1.4 |
| Toxic Cloud | Poison → Wind | +N% AoE radius, faster DoT ticks | `combo.toxicCloud.bonus` | 1.3 |
| Shrapnel | Boulders → Fire | +N% AoE splash | `combo.shrapnel.bonus` | 1.4 |

Each combo requires a specific upgrade node in the relevant support staff's skill tree. Higher combo tiers increase the bonus multiplier.

```sql
combo_damage = base_damage × bonus_multiplier[combo_tier]
-- combo_tier ranges 1-5, unlocked via skill tree nodes
```

## Element Tier System

Elements have 9 tiers (Lv1-Lv9). Each tier increases:

```
Tier effects per level:
  - DoT tick rate: +10% per tier
  - Duration: +1 second per tier
  - AoE radius: +1 slot per 3 tiers
  - Debuff strength: +0.1 multiplier per tier

Unlock: each tier requires the corresponding support staff's skill tree node
  - Fire/Gemama: Fire Handling Lv1-Lv9
  - Lightning/Bunnira: Clockwork Lightning Lv1-Lv9
  - Poison/Nia: Toxin Refinement Lv1-Lv9
  - Barrier/Lila: Structural Barrier Lv1-Lv9
  - etc.
```

## Extensions (Secondary Weapons)

```sql
-- Extension does not consume maseki but has reduced stats
extension_damage   = primary_damage × 0.3
extension_range    = primary_range × 0.5
extension_firerate = primary_firerate × 0.5

-- Each extension reduces primary firing rate:
primary_firerate_penalty = 1.0 - (N_extensions × 0.2)
```

No maseki cost, but ammo-limited (type-dependent).

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `element.conversionBaseCost` | int | 50 | Base maseki cost for element conversion |
| `element.conversionTierPenalty` | float | 0.2 | Additional cost per tier difference |
| `element.effectiveMultiplier` | float | 1.5 | Damage multiplier when effective |
| `element.ineffectiveMultiplier` | float | 0.5 | Damage multiplier when ineffective |
| `combo.sequenceWindow` | float | 1.0 | Time window (seconds) for combo trigger |
| `combo.electrocution.bonus` | float | 1.5 | Damage multiplier |
| `combo.firestorm.bonus` | float | 1.3 | Damage multiplier |
| `combo.napalm.bonusTurns` | int | 3 | Extra burn duration turns |
| `combo.flashFreeze.bonus` | float | 1.5 | Slow duration multiplier |
| `combo.corrosion.bonus` | float | 1.4 | Armor reduction multiplier |
| `combo.toxicCloud.bonus` | float | 1.3 | AoE radius multiplier |
| `combo.shrapnel.bonus` | float | 1.4 | AoE splash multiplier |
| `combo.tierDamagePerLevel` | float | 0.2 | Bonus multiplier per combo tier |
