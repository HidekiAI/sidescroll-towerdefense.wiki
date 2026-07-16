## Core ExP Formula

```sql
exp_to_level(N) = base_exp × N^geometric_exponent
-- Default: base_exp = 100, exponent = 1.5
-- Level 1→2: 100, Level 2→3: 283, Level 3→4: 520, etc.
```

## ExP Sources

| Source | ExP Value | Config Key |
|---|---|---|
| Per tower kill | +1 | `xpPerTowerKill` |
| Per scenario clear | +100 | `xpPerScenarioClear` |
| Per enemy kill (by ally) | +1 | `xpPerEnemyKill` |
| Scenario completion bonus | +50 per screen past first | `xpCompletionBonus` |

## Three-Tier Distribution Model

### Tier 1: Radius ExP

```
Algorithm: RadiusExP(event_position, event_value, entities)
  for each entity E within EXP_RADIUS of event_position:
    gain = event_value / count(entities_in_radius)
    E.exp += gain
    if E.exp >= E.exp_ceiling:
      E.level += 1 (max 1 per event)
      E.exp = E.exp - E.exp_ceiling (carry over remainder)
      E.exp_ceiling = ceiling_function(E.level)

Constraints:
  - EXP_RADIUS default = 1 screen (configurable: exp.radiusExP.defaultRadius)
  - Only 1 level-up per ExP event (remainder carries over but cannot trigger a second)
  - Enemies: vanguard units gain more radius ExP than rear-line (they are closer to the action)
```

### Tier 2: Group ExP

```
Algorithm: GroupExP(group_objective_completed, group_members)
  bonus = flat_bonus (configurable: exp.groupExP.flatBonus)
  for each member M within GROUP_FORMATION_RADIUS (configurable: exp.groupExP.formationRadius):
    split = bonus / count(members_in_radius)
    M.exp += split
    (same level-up rules as Radius ExP)

Notes:
  - Group ExP does not require proximity to the kill event — only proximity to the group formation
  - Rear-line catapults get the same split as vanguard if in formation radius
  - Same no-banking, carry-over, 1-level-up-per-event rules as Radius ExP
```

### Tier 3: Clan ExP

```
Algorithm: ClanExP(scenario_end)
  pool = accumulate all excess ExP not consumed by Radius/Group distributions across the scenario
  pool += scenario_clear_bonus
  pool ×= difficulty_multiplier (easy: 0.8, normal: 1.0, hard: 1.2)
  Player can bank pool across multiple scenarios (no cap)

Distribution Templates:
  1. Auto-level lowest first
  2. All to 魔王
  3. Support specialists only
  4. Beasts & vehicles only
  5. Custom ratio (per-category percentages)
  6. Manual (per-entity)

Banking rules:
  - Clan ExP can accumulate indefinitely
  - Player spends manually on overworld screen
  - Multiple level-ups possible from a single distribution (unlike Radius/Group ExP)
```

## Entity Type Leveling

### Organic Units (Level Up)

| Attribute | Progression |
|---|---|
| HP | Reset to full on level-up; max HP increases per level |
| MP | Reset to full on level-up; max MP increases per level |
| INT | Scales automatically per level |
| STA | Scales automatically per level |
| ExP ceiling | Geometric:  |

Enemy organics gain Group ExP as their convoy destroys towers. Shared across the convoy.

### Autonomous Vehicles / Machinery (No Level Up)

| Attribute | Behavior |
|---|---|
| HP | Fixed at factory; lost from damage; cannot regenerate naturally |
| MP/魔石 fuel | Fixed; consumed during operation; refueled at stations/repairers |
| ExP | Zero. Never gained. |
| Level | Fixed. Never changes. |
| Repair | Repairer restores HP and refuels 魔石 in range |
| Upgrade | Must be done at factory/village before deployment |

Affected entities: ballistas, catapults, trebuchets, tanks, golems, carts, trains, enemy siege equipment.

### Beasts / Tamed Animals (Heal Only, No Level Up)

| Attribute | Behavior |
|---|---|
| HP | Can be healed by healing towers, mage group heals, potions, repairers |
| MP | Natural, fixed |
| INT | Fixed (for behavior AI) |
| ExP | Zero. Never gained. |
| Level | Fixed. Never changes. |
| Base stat improvement | Only through beast-training center upgrades (support staff skill trees) |

Affected entities: warhorses, lesser dragons, wyverns, wilderbeast, fire newts, war mammoths, player-side beasts (9-tail fox, fenril, etc.).

<a id="gm-config"></a>

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `baseXP` | int | 100 | ExP required for Level 1→2 |
| `xpMultiplierPerLevel` | float | 1.5 | ExP ceiling growth exponent |
| `xpPerTowerKill` | int | 1 | ExP per tower kill |
| `xpPerScenarioClear` | int | 100 | ExP per scenario clear |
| `maxXPMultiplier` | int | 10 | Max ExP buff multiplier |
| `xpShareRadius` | int | 1 | Default ExP radius in screens |
| `maxLevelUpsPerSource` | int | 1 | Max 1 level-up per ExP event |
| `xpFlatBonus` | int | 50 | Flat bonus for group objective completion |
| `formationShareRadius` | int | 2 | Max distance in slots for group share |
| `difficultyExPMultiplierEasy` | float | 0.8 | Clan ExP multiplier for Easy |
| `difficultyExPMultiplierNormal` | float | 1.0 | Clan ExP multiplier for Normal |
| `difficultyExPMultiplierHard` | float | 1.2 | Clan ExP multiplier for Hard |
