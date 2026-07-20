# GDD: Combat Mechanics

> Deterministic resolution system for all entity-vs-entity combat — towers, catapults, ballistas, archers, traps, enemies, and projectiles. No RNG hit/miss. When an action resolves, damage is applied fully and predictably.

---

## Core Philosophy

Combat in SSTD is **fully deterministic**. There is no accuracy stat, no dodge chance, no critical hit roll, no evasion. If an entity is within range and its action fires, the target takes the full calculated damage.

**Why:** Strategy games where a tower misses at a critical moment feel unfair. Eliminating RNG from combat means every placement, every upgrade, and every buff decision has a predictable outcome — players win or lose based on planning, not luck.

---

## Action Resolution

### Trigger Conditions

An entity's combat action fires when all of the following are true:

1. **In range** — target is within the entity's `radius_tiles` range (measured from center of attacker tile to center of target tile, in tile units, then converted to pixel distance).
2. **Line of sight** — no blocking terrain (wall tiles) between attacker and target. Optional per entity def — some projectiles (catapult arc) ignore LoS.
3. **Cooldown ready** — entity's `action_cooldown_ticks` has elapsed since last action.
4. **Target valid** — target is a valid enemy/ally per entity's target filter (e.g., tower targets enemies, healer targets allies).

### Damage Formula

All modifiers are resolved before the damage value is calculated:

```
base_damage = attacker.attack_power
  × (1 + sum(attack_buffs) - sum(attack_debuffs))
  × element_multiplier(target.element)
  × (1 - target.damage_reduction)
  - target.flat_armor (min 0)
  = final_damage
```

- **Element multiplier** — defined in [TDD_Combat-Elements](TDD_Combat-Elements.md). Each (attacker element, target element) pair has a fixed multiplier. No randomness.
- **Damage reduction** — percentage-based (e.g., 0.5 = 50% absorbed). Sources: armor buffs, defensive stances, zone effects.
- **Flat armor** — subtracted after percentage reduction. Sources: equipment, entity def base stats.
- **Reflect** — if target has reflect (e.g., 0.25 = 25%), `attacker takes final_damage × reflect` in addition to the target taking `final_damage × (1 - reflect)`.

All buffs, debuffs, and modifiers are computed **at the moment of action resolution**, not at the start of the turn. This means a buff applied mid-action-chain (e.g., a support unit buffing damage before the tower fires) takes effect immediately.

### Damage Application

```
target.current_hp -= final_damage
if target.current_hp <= 0:
    target.destroy()
```

- **No damage variance** — no ±X% spread, no critical hit multiplier, no glancing blow. The damage number is the exact damage dealt.
- **Overkill** — excess damage is lost. No damage bleed-through to adjacent entities.
- **Destruction triggers** — on death, the entity's `on_destroy` effect fires (e.g., explosion, splitting, loot drop). Defined in entity def.

---

## Projectile & Action Types

| Type | Behavior | LoS Required | Example |
|---|---|---|---|
| **Hitscan** | Damage applied instantly at action moment. No travel time. | Yes | Arrow tower, lightning turret |
| **Projectile** | Damage applied on impact after travel time. Predictable trajectory. | Optional | Ballista bolt, catapult boulder |
| **Beam** | Continuous damage each tick while target is in range and facing. | Yes | Flame thrower, laser |
| **Area** | Damage applied to all entities within blast radius at impact point. | Requires target LoS | Catapult splash, mine explosion |
| **Melee** | Damage applied instantly when target enters attack range. | No | Trap, spike, 魔王 melee |

All types resolve **deterministically** — travel time is predictable, splash radius is fixed, beam tick rate is constant. No scatter, no spread, no random deviation.

---

## Buffs, Debuffs & Modifiers

### Modifier Stacking Order

When multiple modifiers affect the same stat, they resolve in this order (as defined in [TDD_Entity-Instance-System](../TechnicalDesign/TDD_Entity-Instance-System.md)):

```
1. Multiply (all sources multiplied together)
2. Add (all flat bonuses summed)
3. Replace (overrides final value, highest replace wins)
```

### Modifier Sources

| Source | Duration | Example |
|---|---|---|
| Entity definition base stats | Permanent | `attack_power: 300` |
| Upgrade level | Permanent (per scenario) | Tower level 3 → +50% damage |
| Equipment | Permanent while equipped | Elemental orb → fire damage |
| Skill tree node | Permanent (per run) | ゲママ's Forge → +armor |
| Aura / zone | While in area | Safe zone → 0 damage |
| Temporary buff | Duration-limited | バニラ's Overcharge → +attackspeed 15s |
| Debuff | Duration-limited | Enemy slow → -movement 10s |
| Environmental | Tile-dependent | Standing on mud → +incoming damage |

---

## Edge Cases

### Simultaneous Actions

When two entities have actions that resolve on the same tick:
1. All damage values are computed based on pre-action state.
2. All damage is applied simultaneously.
3. If both would kill each other, both die (trade).

This prevents first-strike advantage within a single tick. Order only matters across ticks.

### Reflected Damage

Reflect does not chain. If entity A has reflect and entity B also has reflect, and A attacks B:
- A takes reflect damage from B's reflect.
- B does NOT take reflect damage from A's reflect (the reflect damage is not itself reflectable).

Reflect bypasses shields and invulnerability. It is a direct HP drain on the attacker.

### Damage Over Time (DOT)

DOT effects (poison, burn, etc.) tick at fixed intervals (defined in entity def, e.g., "10 damage every 3 ticks"). Each tick is a deterministic action — no save, no resist chance. Duration is fixed. Stacking: multiple DOT sources on the same target each tick independently.

---

## Related Pages

- [Defense Mechanics](GDD_Defense-Mechanics.md) — towers, units, traps, resources
- [Combat Elements](TDD_Combat-Elements.md) — element effectiveness table, combos
- [Entity Instance System](../TechnicalDesign/TDD_Entity-Instance-System.md) — modifier resolution, stat formulas
- [Tower Stats](../TechnicalDesign/TDD_Tower-Stats.md) — per-tower stat table, upgrade axes
- [Trap System](../TechnicalDesign/TDD_Trap-System.md) — trap damage, detection
- [AI Director](../TechnicalDesign/TDD_AI-Director.md) — enemy wave composition, counter-pick
- [Terminology](../Terminology.md) — canonical term definitions
