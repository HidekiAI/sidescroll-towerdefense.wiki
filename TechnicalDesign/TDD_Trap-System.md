## Trap Type Definitions

| ID | Name | Detection | Effect | Capacity | Refuel Type | Config Key Prefix |
|---|---|---|---|---|---|---|
| 1 | Alarm | Hidden (thief-class detects) | Reveals enemy position on minimap | Unlimited (passive) | None | `trap.alarm.` |
| 2 | Mine (explosive) | Hidden (thief-class detects) | Area damage on trigger | 1 use | Replace | `trap.mine.` |
| 3 | Caltrops | Visible (obvious) | Slow + damage over area | 10 triggers | Replenish | `trap.caltrops.` |
| 4 | Spike Pit | Hidden (terrain blend) | Damage + root until enemy escapes | 3 triggers | Repair | `trap.spikePit.` |
| 5 | Gas Emitter | Visible (small canister) | Poison/sleep/fatigue cloud on trigger | 5 triggers | Refuel | `trap.gasEmitter.` |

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
  -- Default base_replenish_cost: 5 maseki (trap.caltrops.replenishCost)

-- Spike Pit repair:
repair_cost = base_repair_cost × (3 - remaining_triggers) / 3
  -- Default base_repair_cost: 15 maseki (trap.spikePit.repairCost)

-- Gas Emitter refuel:
refuel_cost = base_refuel_cost × (5 - remaining_triggers) / 5
  -- Default base_refuel_cost: 10 maseki (trap.gasEmitter.refuelCost)

-- Mine replace:
replace_cost = mine_cost  (full cost, configurable: trap.mine.buildCost)
```

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `trap.alarm.detectionRange` | int | 10 | Alarm detection range in slots |
| `trap.mine.damage` | int | 100 | Mine explosion damage |
| `trap.mine.radius` | int | 3 | Mine explosion radius in slots |
| `trap.mine.buildCost` | int | 25 | Maseki cost to build mine |
| `trap.caltrops.slowPct` | float | 0.30 | Slow percentage |
| `trap.caltrops.damagePerTick` | int | 5 | Damage per tick |
| `trap.caltrops.replenishCost` | int | 5 | Maseki per replenish |
| `trap.spikePit.damagePerTick` | int | 15 | Damage per tick while pinned |
| `trap.spikePit.rootDuration` | float | 3.0 | Root duration in seconds |
| `trap.spikePit.repairCost` | int | 15 | Maseki to repair after use |
| `trap.gasEmitter.cloudDuration` | float | 5.0 | Gas cloud duration in seconds |
| `trap.gasEmitter.refuelCost` | int | 10 | Maseki to refuel canister |
| `trap.poisonMultiplier.baseDamage` | int | 5 | Base poison tick damage |
| `trap.poisonMultiplier.stepMultiplier` | float | 2.0 | Multiplier per successive application |
| `trap.poisonMultiplier.maxMultiplier` | int | 128 | Maximum poison multiplier cap |
| `trap.poisonMultiplier.decayTicks` | int | 60 | Ticks before poison stack resets |
| `thief.baseDetectionRadius` | int | 8 | Base trap detection radius in slots |
| `thief.levelToDetectionTierFormula` | string | "f(Serafina.lv, Elara.lv)" | Formula: level = average of Serafina and Elara levels |
