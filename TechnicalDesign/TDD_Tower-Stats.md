## Base Stats Table

Every tower has these 11 upgradable stats:

| # | Stat | Type | Description | Default | Config Key |
|---|---|---|---|---|---|
| 1 | AttackRange | int (slots) | Max engagement distance | 8 | `tower.baseAttackRange` |
| 2 | VisibilityRange | int (slots) | Max detection distance (≥ AttackRange) | 10 | `tower.baseVisibilityRange` |
| 3 | GuardRadius | int (slots) | Mobile unit tether radius | 12 | `tower.baseGuardRadius` |
| 4 | FiringRate | float (shots/sec) | Shots per second | 1.0 | `tower.baseFiringRate` |
| 5 | Durability | int | Hit points | 500 | `tower.baseDurability` |
| 6 | Shield | int | Ablative layer above durability | 100 | `tower.baseShield` |
| 7 | MasekiCapacity | int | Max fuel/ammo gauge | 50 | `tower.baseMasekiCapacity` |
| 8 | MasekiCostPerAction | int | Maseki consumed per shot/sec | 2 | `tower.baseMasekiCost` |
| 9 | ElementAffinity | int | Element type ID | 0 (none) | `tower.elementAffinity` |
| 10 | DebuffStrength | float | Poison tick, slow %, sleep duration multiplier | 1.0 | `tower.baseDebuffStrength` |
| 11 | Protection | float | Damage reduction vs specific element types | 0.0 | `tower.baseProtection` |

## Range System

Three independent ranges with the constraint:

```
VisibilityRange ≥ AttackRange
GuardRadius is independent (no constraint vs AttackRange or VisibilityRange)
```

### Upgrade Axes

| Axis | Per-Level Improvement | Owner | Config Key |
|---|---|---|---|
| AttackRange | +2 slots | Lila | `tower.upgrade.attackRangePerLevel` |
| VisibilityRange | +2 slots | Lila + Bunnira | `tower.upgrade.visibilityRangePerLevel` |
| GuardRadius | +3 slots | Lila | `tower.upgrade.guardRadiusPerLevel` |
| FiringRate | +0.1 shots/sec | Bunnira | `tower.upgrade.firingRatePerLevel` |
| Durability | +100 HP | Gemama | `tower.upgrade.durabilityPerLevel` |
| Shield | +50 | Lila | `tower.upgrade.shieldPerLevel` |
| MasekiCapacity | +25 | Bunnira | `tower.upgrade.masekiCapacityPerLevel` |
| MasekiCostPerAction | -1 (min 1) | Bunnira + Nia | `tower.upgrade.masekiCostPerLevel` |
| DebuffStrength | +0.1 | Nia | `tower.upgrade.debuffStrengthPerLevel` |
| Protection | +0.05 (additive) | Gemama + Lila | `tower.upgrade.protectionPerLevel` |
| RepairCost | -5% per level | Gemama | `tower.upgrade.repairCostPerLevel` |
| RepairSpeed | -10% time per level | Gemama + Training Center | `tower.upgrade.repairSpeedPerLevel` |

## Tower State Machine

```
States: ACTIVE → DISABLED → CAPTURED or REPAIRED
         ↓
      DESTROYED (only for traps/mobile units; towers never destroyed)

ACTIVE:
  - Fires at enemies in range
  - Applies element effect
  - Commands mobile units in guard radius
  - Consumes maseki per action

DISABLED (when Durability reaches 0):
  - Stops firing
  - Becomes neutral husk
  - Blocks path movement (if footprint is large)
  - Does NOT block projectiles
  - Can be reclaimed by either side via repairer

REPAIRED (player sends repairer):
  - Durability restored to full
  - Returns to ACTIVE state
  - Repair cost scales with damage level

CAPTURED (enemy sends repairer, Hard mode only):
  - Becomes enemy tower
  - Retains structural tier
  - Element/weapon may be incompatible → player must reconfigure
```

## Shield Mechanics

```sql
damage_to_durability = incoming_damage - (incoming_damage × shield_block_pct)

-- shield_block_pct defaults to 0.30 (30%), configurable via tower.shieldBlockPct
-- Shield regeneration: +N per second out of combat (configurable: tower.shieldRegenPerSec)
```

## Disable & Repair Formulas

```sql
repair_cost = base_repair_cost × (1 - damage_level × 0.2)  -- more damaged = more expensive
repair_time = base_repair_time × N_repairers  -- N repairers = N × base time
-- Rationale: coordination overhead, limited workspace
```

## Capture Rules

| Scenario | Can Capture? | Notes |
|---|---|---|
| Player captures disabled enemy tower | Yes | Send repairer; retains tier; may need element replacement |
| Enemy captures disabled player tower | Difficulty toggle | Easy/Normal: disabled. Hard: enabled. PvP: lobby toggle. |
| Capture traps | No | Traps must be destroyed or decommissioned |
| Capture teleporter pads | Same as towers | Follows same difficulty/rules as tower capture |

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `tower.baseAttackRange` | int | 8 | Base attack range in slots |
| `tower.baseVisibilityRange` | int | 10 | Base visibility range in slots |
| `tower.baseGuardRadius` | int | 12 | Base guard radius in slots |
| `tower.baseFiringRate` | float | 1.0 | Base shots per second |
| `tower.baseDurability` | int | 500 | Base HP |
| `tower.baseShield` | int | 100 | Base shield HP |
| `tower.baseMasekiCapacity` | int | 50 | Base maseki gauge |
| `tower.baseMasekiCost` | int | 2 | Base maseki per shot/second |
| `tower.baseDebuffStrength` | float | 1.0 | Base debuff multiplier |
| `tower.baseProtection` | float | 0.0 | Base damage reduction |
| `tower.shieldBlockPct` | float | 0.30 | Shield blocks this fraction of damage |
| `tower.shieldRegenPerSec` | int | 5 | Shield regen per second out of combat |
| `tower.repairerOverhead` | int | 1 | N repairers = N × base time |
| `tower.enemyTakeoverEnabled` | boolean | false | Can enemies capture player towers? |
| `tower.upgrade.attackRangePerLevel` | int | 2 | Slots gained per upgrade level |
| `tower.upgrade.visibilityRangePerLevel` | int | 2 | Slots gained per upgrade level |
| `tower.upgrade.guardRadiusPerLevel` | int | 3 | Slots gained per upgrade level |
| `tower.upgrade.firingRatePerLevel` | float | 0.1 | Shots/sec gained per upgrade level |
| `tower.upgrade.durabilityPerLevel` | int | 100 | HP gained per upgrade level |
| `tower.upgrade.shieldPerLevel` | int | 50 | Shield gained per upgrade level |
| `tower.upgrade.masekiCapacityPerLevel` | int | 25 | Maseki gauge gained per upgrade level |
| `tower.upgrade.masekiCostPerLevel` | int | -1 | Maseki cost reduction per level |
| `tower.upgrade.debuffStrengthPerLevel` | float | 0.1 | Debuff multiplier gained per level |
| `tower.upgrade.protectionPerLevel` | float | 0.05 | Protection gained per level (additive) |
| `tower.upgrade.repairCostPerLevel` | float | 0.05 | Repair cost reduction per level (fraction) |
| `tower.upgrade.repairSpeedPerLevel` | float | 0.10 | Repair time reduction per level (fraction) |
