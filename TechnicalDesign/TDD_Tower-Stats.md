## Base Stats Table

Every tower has these 11 upgradable stats:

| # | Stat | Type | Description | Default | Config Key |
|---|---|---|---|---|---|
| 1 | AttackRange | int (slots) | Max engagement distance | 8 | `attackRange` |
| 2 | VisibilityRange | int (slots) | Max detection distance (≥ AttackRange) | 10 | `visionRange` |
| 3 | GuardRadius | int (slots) | Mobile unit tether radius | 12 | `guardRadius` |
| 4 | FiringRate | float (shots/sec) | Shots per second | 1.0 | `firingRate` |
| 5 | Durability | int | Hit points | 500 | `hitPoints` |
| 6 | Shield | int | Ablative layer above durability | 100 | `shieldHP` |
| 7 | MasekiCapacity | int | Max fuel/ammo gauge | 50 | `ammoCapacity` |
| 8 | MasekiCostPerAction | int | 魔石 consumed per shot/sec | 2 | `manaCostPerShot` |
| 9 | ElementAffinity | int | Element type ID | 0 (none) | `elementAffinity` |
| 10 | DebuffStrength | float | Poison tick, slow %, sleep duration multiplier | 1.0 | `debuffMultiplier` |
| 11 | Protection | float | Damage reduction vs specific element types | 0.0 | `protection` |

## Range System

Three independent ranges with the constraint:

```
VisibilityRange ≥ AttackRange
GuardRadius is independent (no constraint vs AttackRange or VisibilityRange)
```

### Upgrade Axes

| Axis | Per-Level Improvement | Owner | Config Key |
|---|---|---|---|
| AttackRange | +2 slots | リラ | `rangePerLevel` |
| VisibilityRange | +2 slots | リラ + バニラ | `visionPerLevel` |
| GuardRadius | +3 slots | リラ | `guardRadiusPerLevel` |
| FiringRate | +0.1 shots/sec | バニラ | `attackSpeedPerLevel` |
| Durability | +100 HP | ゲママ | `damagePerLevel` |
| Shield | +50 | リラ | `shieldPerLevel` |
| MasekiCapacity | +25 | バニラ | `ammoPerLevel` |
| MasekiCostPerAction | -1 (min 1) | バニラ + ニア | `costReductionPerLevel` |
| DebuffStrength | +0.1 | ニア | `debuffPerLevel` |
| Protection | +0.05 (additive) | ゲママ + リラ | `protectionPerLevel` |
| RepairCost | -5% per level | ゲママ | `repairCostReductionPerLevel` |
| RepairSpeed | -10% time per level | ゲママ + Training Center | `repairTimeReductionPerLevel` |

<a id="difficulty-config"></a>
## Tower State Machine

```
States: ACTIVE → DISABLED → CAPTURED or REPAIRED
         ↓
      DESTROYED (only for traps/mobile units; towers never destroyed)

ACTIVE:
  - Fires at enemies in range
  - Applies element effect
  - Commands mobile units in guard radius
  - Consumes 魔石 per action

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

<a id="gm-config"></a>
## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `attackRange` | int | 8 | Base attack range in tiles |
| `visionRange` | int | 10 | Base visibility range in tiles |
| `guardRadius` | int | 12 | Base guard radius in tiles |
| `baseAttackSpeed` | float | 1.0 | Base shots per second |
| `hitPoints` | int | 500 | Base HP |
| `shieldHP` | int | 100 | Base shield HP |
| `ammoCapacity` | int | 50 | Base 魔石 gauge |
| `manaCostPerShot` | int | 2 | Base 魔石 per shot/second |
| `debuffMultiplier` | float | 1.0 | Base debuff multiplier |
| `protection` | float | 0.0 | Base damage reduction |
| `shieldBlockPct` | float | 0.30 | Shield blocks this fraction of damage |
| `shieldRegenPerSec` | int | 5 | Shield regen per second out of combat |
| `repairerCount` | int | 1 | N repairers = N × base time |
| `enemyCaptureEnabled` | boolean | false | Can enemies capture player towers? |
| `rangePerLevel` | int | 2 | Slots gained per upgrade level |
| `visionPerLevel` | int | 2 | Slots gained per upgrade level |
| `guardRadiusPerLevel` | int | 3 | Slots gained per upgrade level |
| `attackSpeedPerLevel` | float | 0.1 | Shots/sec gained per upgrade level |
| `damagePerLevel` | int | 100 | HP gained per upgrade level |
| `shieldPerLevel` | int | 50 | Shield gained per upgrade level |
| `ammoPerLevel` | int | 25 | 魔石 gauge gained per upgrade level |
| `costReductionPerLevel` | int | -1 | 魔石 cost reduction per level |
| `debuffPerLevel` | float | 0.1 | Debuff multiplier gained per level |
| `protectionPerLevel` | float | 0.05 | Protection gained per level (additive) |
| `repairCostReductionPerLevel` | float | 0.05 | Repair cost reduction per level (fraction) |
| `repairTimeReductionPerLevel` | float | 0.10 | Repair time reduction per level (fraction) |

<a id="per-tower-modifiers"></a>
## Per-Tower Modifiers
