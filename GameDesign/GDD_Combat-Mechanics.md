# GDD: Combat & Defense Mechanics

> Deterministic resolution system for all entity-vs-entity combat — towers, catapults, ballistas, archers, traps, enemies, and projectiles. No RNG hit/miss. When an action resolves, damage is applied fully and predictably.
>
> Also covers defensive structures, unit roles, resource gathering, enemy factions, and open design questions absorbed from the former GDD_Defense-Mechanics.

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

## Resource Gathering

During active side-scrolling gameplay, players must harvest raw components to feed the war machine:

- **Basic Tier:** Trees (Wood) and Rocks (Stone).
- **Intermediate Tier:** Cement (Structural mortar).
- **Advanced Tier:** Raw Chemicals (Processed exclusively by ニア into gunpowder and elemental compounds).
- **Special Tier — 魔石 (魔石):** Magical stones harvested from ore veins and dropped by fallen 魔物. Each 魔石 carries inherent properties (strength, color, size) determined by its source. 魔石 is the universal power source for all autonomous entities and the fuel for every staff's tower augments. Each support staff role uses 魔石 differently:
    - _Alchemist (ニア):_ Refines 魔石 into reactive compounds for poison smoke, chemical weapons, and healing tonics.
    - _Blacksmith (ゲママ):_ Forges 魔石 into weapon alloys for ballista bolts, armor plating, and melee upgrades.
    - _Architect (リラ):_ Infuses 魔石 into blueprints and mortar for structural barriers, shielding fields, and tower reinforcement.
    - _Engineer (バニラ):_ Installs refined 魔石 cores into autonomous machinery (catapults, tanks, trebuchets, golems, unmanned towers) as the animating intelligence and power source for lightning conduits.
    - _Mining Reward:_ Each 魔石 node the player mines permanently increases the 魔王's base strength and global production rate, making active harvesting a progression mechanic rather than a chore.

---

## Defensive Structures & Unit Roles

- **Fixed Structures:** Towers, heavy artillery platforms, and infantry barracks are strictly restricted to **designated building slots** built into the map landscape.
- **Mobile Units:** Once deployed, mobile defense networks operate on custom tethering mechanics:
    - _Archers:_ Bound to a defensive radius around their assigned tower or fortification slot.
    - _Autonomous Machinery (Catapults, Trebuchets, Tanks):_ Free-roaming AI entities. If unchecked, they can trek across all 3 screens directly to the enemy's spawn lines to spawn-camp oncoming waves.
- **Traps and Alarms:** Players can freely run the width of the map to plant manual pressure plates, early-warning alarms, and tripwires directly at enemy entry points. High-difficulty levels feature multiple spawning vectors.

---

## The Enemy Factions

- **Human Renegades:** Utilizing organized military tactics matching the player's standard structural scale.
- **Monsters (Majin & Mamono):**
    - _Minion Spawners:_ Massive bio-organic beasts that continuously spit out fast-moving, low-health minions to overwhelm path choke-points.
    - _Fire-Breathing Turtles:_ Heavy biological tanks capable of absorbing immense artillery fire while melting forward fortifications with close-range flame breath.

---

## Blueprint 2: Side-Scroll Tower Defense Map

This visualization maps the dimensional shift into side-scrolling combat. It contrasts the immediate focused camera zone against the multi-screen, variable-height terrain overview.

### A. The 1-Screen Tactical Focused Camera (1920x1080 Native View)

```

+------------------------------------------------------------------------------------+
| [Top UI] HP: 100% | MP: 75% | Wave 4/10 || [Alert: Active Assault on West Pathway] |
+------------------------------------------------------------------------------------+
|                                                                                    |
|                                                                                    |
|       (Archer Tower) [Slot]                                                        |
|             |===|                                                                  |
|             |   |      [Archer Unit Radius]                                        |
|             |___|    <--------------------->                                       |
|               |          (Archer Model)                                            |
|===============|=======================================      /~~~~~~~~~~~~~~~~~~~~~~\
|               |                                       \____/  [Lower Cave Entrance]|
|  [Slot Open]  |   (Player Vanguard)                                                |
|   |=======|   |        \o/ -> (Swinging Sword)     (Minion AI)   (Mamono Spawner)  |
|___|_______|___|________/_\___________________________oo___oo_______[  MASSIVE  ]___|
+------------------------------------------------------------------------------------+
| [Command UI] Deploy Mobile Machinery | Place Trap | Check Alarms | Fall Back to Hub|
+------------------------------------------------------------------------------------+

```

### B. Zoomed-Out Panoramic Map Framework (4 Screens Wide: 1 High ──► 2 High ──► 1 High)

This structural map outlines how vertical elevation changes dictate tactical combat placement.

```

SCREEN 1: THE HUB GATEWAY     SCREEN 2: THE RIDGE ASCENT     SCREEN 3: THE HIGH PEAK LAYER    SCREEN 4: VALLEY DEPLOYMENT
       (Level Baseline: 1 High)      (Transitioning 1 -> 2 High)          (Level Elevation: 2 High)       (Descent Back to 1 High)
+-----------------------------+------------------------------+--------------------------------+------------------------------+
|                             |                              |    [ANTI-AIR RADAR PLATFORM]   |                              |
|                             |                              |            |======|            |                              |
|                             |                              |   [Slot]   |  AA  |            |                              |
|                             |                  /~~~~~~~~~~~|===|========|______|~~~~~~~~~~~~|~~~~~~~~~~\                   |
|                             |                 /            |                                            \                  |
|                             |     /~~~~~~~~~~/             |   [UPPER PLATFORM SLOT]                     \                 |
|                             |    /  (Hills)                |         |=======|                            \                |
| [VILLAGE WEST EXIT GATEWAY] |   /                          |=========|=======|=============================\               |
|            |==|             |  /                           |                                            \  [MONSTER SPAWN] |
|            |  |             | /                            |   [LOWER SUBTERRANEAN CAVE LAYOUT]          \     [ VANGUARD ]|
|____________|__|_____________|/_____________________________|______________________________________________|________________|

```

> **Note:** Blueprint 2 is an illustrative concept layout. The final tile grid is defined in [TDD_Tiles](../TechnicalDesign/TDD_Tiles.md) with pixel coordinates and screen templates.

---

## Open Design Questions

These questions were raised during the design session and remain unresolved. They are captured here to document what needs to be answered before implementation.

### Beast Haulers

Beasts native to the 魔王's world (silver wolf, fenrir, nine-tail fox, etc.) can be harnessed to wheeled siege equipment to extend its effective range within the tower's defense radius. An ogre hauler pulls slowly (+1 speed) and releases to melee; a beast pulls fast (+3 speed) and releases to use breath attacks (fire, wind blade, ice).

#### Beast Types & Elements

- **Which beasts exist?** — Silver wolf (wind blade?), fenrir (ice fang?), nine-tail fox (fire breath?). Is there a 1:1 mapping of beast species to breath element, or can a beast have multiple elements?
- **Ogre as baseline?** — Ogres are slower but melee-capable. Do they also have elemental attacks at higher ranks, or are they strictly physical?

#### Acquisition

- **How are beasts obtained?** — Tamed mid-map from rare encounter spawns? Summoned via 魔王's demon lord power? Purchased/gacha'd between maps? Reward from scenario completion?
- **Acquisition risk?** — If tamed mid-map, does the beast join immediately as a controllable unit, or does it need to survive the map to be added to the roster?
- **Beast cost?** — Is there a resource/gold/SP cost to acquire, equip, or maintain a beast on the roster?

#### Harness Configuration

- **Multiple harness points?** — Can two beasts be chained to a single catapult for +6 speed (extreme reach extension but zero defense while hitched), or is it always 1:1?
- **Per-tower limit?** — Is there a maximum number of beasts assignable to a single tower/siege unit at once?
- **Per-map limit?** — Can the player deploy every owned beast across different towers, or is there a global beast cap per map?

#### Beast Stamina & Combat

- **Stamina drain?** — Does the +3 speed drain the beast over time while hitched, or is the speed boost always-on? If drained, does the beast fight at reduced effectiveness after releasing?
- **Breath cooldowns?** — Are wind blade, fire breath, and ice fang cooldown-based skills, or auto-attacks? When skills are on cooldown, does the beast fall back to basic melee (bite, claw) or only attack with breath?

#### Roster & Progression

- **Persistence model?** — Are beasts permanent roster units (persistent between maps, level up, have their own skill trees) or acquired mid-map from rare encounter spawns and lost when the wave ends?
- **Beast skill trees?** — If permanent, do beasts have their own skill trees for upgrading breath damage, move speed, stamina, or unlocking new attacks?
- **Beast ranks?** — If beasts are permanent, do they have their own rank/title milestone system (e.g. Fenrir Pup → Fenrir → Great Fenrir) similar to support staff professions?
- **Equipment integration?** — Does ゲママ forge armor barding for beasts? Does バニラ design harness/tether rigs as a skill branch? Is there a dedicated "Beastmaster" role on the roster, or does each support staff cover beast-related nodes within their existing categories?

#### 魔石 Drops & Inheritance

When a beast (ally or enemy 魔物) dies, it drops a 魔石 that reflects its nature — strength, color, and size vary by species and rank. The player can pick these up and use them in two ways:

1. **Crafting fuel** — 魔石 feeds the support staff roles listed above (research, forging, shielding, intelligence).
2. **Beast inheritance** — A 魔石 can be consumed to power another beast on the roster. The new beast inherits a configurable percentage (default 50%, see in GM Config) of the predecessor's stats and banked ExP, carrying forward the "memory" of the fallen.

Open questions:

- **Inheritance decay?** — Does inheritance stacking cause diminishing returns (e.g. second inheritance from the same bloodline is 25% instead of 50%) or is each succession equally potent?
- **魔石 inventory?** — Is 魔石 a physical item in the Dimensional Item Box (stackable with weight?), or a separate beast-specific currency?

### Staff Role Boundaries

The exact boundary between which staff member builds what will be resolved during skill tree design. The intended direction is that each support staff contributes unique tower enhancements from their domain, and **all of them require 魔石**:

| Staff | Role | Example Tower Augment | 魔石 Use |
|---|---|---|---|
| Alchemist / Chemist (ニア) | Compounds, toxins, healing | Poison Smoke Lv1–9 (damage over time aura) | Refines 魔石 into reactive compounds |
| Engineer / Mechanic (バニラ) | Clockwork, electricity, gears | Lightning Lv1–9 (chain damage on hit) | Installs 魔石 as core in autonomous machinery |
| Blacksmith / Weaponsmith (ゲママ) | Metallurgy, ballistics, forging | Ballista Lv1–9 (piercing ranged attack) | Forges 魔石 into weapon alloys |
| Architect (リラ) | Structural reinforcement, shielding | Barrier Lv1–9 (damage reduction field) | Infuses 魔石 into blueprints and mortar |

Each augment is gated behind the staff member's skill tree progression — a Lv9 Barrier requires リラ to have invested deep into her Architecture branch, and enough 魔石 to fuel the refinement.

This means a single tower can carry multiple augments from different staff if the player has invested across all four trees, creating a true collaborative endgame tower. But each augment competes for the same 魔石 resource pool, forcing the player to prioritize which staff to advance and which augments to fuel on each run.

---

## Related Pages

- [Combat Elements](TDD_Combat-Elements.md) — element effectiveness table, combos
- [Entity Instance System](../TechnicalDesign/TDD_Entity-Instance-System.md) — modifier resolution, stat formulas
- [Tower Stats](../TechnicalDesign/TDD_Tower-Stats.md) — per-tower stat table, upgrade axes
- [Trap System](../TechnicalDesign/TDD_Trap-System.md) — trap damage, detection
- [AI Director](../TechnicalDesign/TDD_AI-Director.md) — enemy wave composition, counter-pick
- [Terminology](../Terminology.md) — canonical term definitions
