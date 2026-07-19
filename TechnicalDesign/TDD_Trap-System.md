## Trap Type Definitions

| ID | Name | Detection | Effect | Capacity | Refuel Type | Config Key Prefix |
|---|---|---|---|---|---|---|
| 1 | Alarm | Hidden (thief-class detects) | Reveals enemy position on minimap | Unlimited (passive) | None |  |
| 2 | Mine (explosive) | Hidden (thief-class detects) | Area damage on trigger | 1 use | Replace |  |
| 3 | Caltrops | Visible (obvious) | Slow + damage over area | 10 triggers | Replenish |  |
| 4 | Spike Pit | Hidden (terrain blend) | Damage + root until enemy escapes | 3 triggers | Repair |  |
| 5 | Gas Emitter | Visible (small canister) | Poison/sleep/fatigue cloud on trigger | 5 triggers | Refuel |  |

## Poison Multiplier Formula

```sql
poison_tick = base_poison_damage × 2^(N_successive_applications)

-- Each successive application doubles tick damage:
-- 1st: 1x, 2nd: 2x, 3rd: 4x, 4th: 8x, 5th: 16x, etc.
-- Caps at configurable max (trap.poisonMultiplier.max: default 128x)
-- Resets when target has no poison debuff for N ticks (trap.poisonMultiplier.decayTicks: default 60)
```

## Thief Detection Algorithm

```sql
Algorithm: DetectTraps(thief_unit, traps_in_range)
  for each trap T within THIEF_DETECTION_RADIUS of thief_unit:
    if T is hidden:
      if T.tier <= thief.detection_tier:
        T.revealed = true
        if decommission_mode:
          T.decommissioned = true  (rendered harmless, no resource recovery)
    else:
      T.revealed = true  (visible traps are always revealed)

  thief_detection_radius base: 8 slots (configurable: thief.baseDetectionRadius)
  thief_detection_tier: f(Serafina level, Elara level)

```

## Enemy Trap Rules

| Rule | Behavior |
|---|---|
| Placement | Enemies deploy traps on their paths (same types as player) |
| Visibility | Invisible to player unless thief in range |
| Decommission | Thief can decommission (render harmless, no refund) |
| Triggering | Player can sacrifice cheap unit to trigger intentionally |
| Permanent removal | Only via decommission (thief) or trigger (consumes the trap) |
| Player capture | Not possible — traps cannot be captured by either side |

## Refuel/Repair/Replenish Costs

```sql
-- Caltrops replenish:
replenish_cost = base_replenish_cost × (capacity - remaining_uses) / capacity
  -- Default base_replenish_cost: 5 魔石 (trap.caltrops.replenishCost)

-- Spike Pit repair:
repair_cost = base_repair_cost × (3 - remaining_triggers) / 3
  -- Default base_repair_cost: 15 魔石 (trap.spikePit.repairCost)

-- Gas Emitter refuel:
refuel_cost = base_refuel_cost × (5 - remaining_triggers) / 5
  -- Default base_refuel_cost: 10 魔石 (trap.gasEmitter.refuelCost)

-- Mine replace:
replace_cost = mine_cost  (full cost, configurable: trap.mine.buildCost)
```

<a id="gm-config"></a>
## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| trap_alarmDetectionRange | int | 10 | Alarm detection range in tiles |
| trap_mineExplosionDamage | int | 100 | Mine explosion damage |
| trap_mineExplosionRadius | int | 3 | Mine explosion radius in tiles |
| trap_mineBuildCost | int | 25 | 魔石 cost to build mine |
| trap_caltropsSlowPct | float | 0.30 | Slow percentage |
| trap_caltropsDamagePerTick | int | 5 | Damage per tick |
| trap_caltropsReplenishCost | int | 5 | 魔石 per replenish |
| trap_spikePitDamagePerTick | int | 15 | Damage per tick while pinned |
| trap_spikePitRootDuration | float | 3.0 | Root duration in seconds |
| trap_spikePitRepairCost | int | 15 | 魔石 to repair after use |
| trap_gasEmitterCloudDuration | float | 5.0 | Gas cloud duration in seconds |
| trap_gasEmitterRefuelCost | int | 10 | 魔石 to refuel canister |
| trap_poisonBaseDamage | int | 5 | Base poison tick damage |
| trap_poisonMultiplier | float | 2.0 | Multiplier per successive application |
| trap_poisonMaxMultiplier | int | 128 | Maximum poison multiplier cap |
| trap_poisonDecayTicks | int | 60 | Ticks before poison stack resets |
| trap_baseDetectionRadius | int | 8 | Base trap detection radius in tiles |
| trap_detectionLevelFormula | string | "f(セラフィナ.lv, エララ.lv)" | Formula: level = average of セラフィナ and エララ levels |
