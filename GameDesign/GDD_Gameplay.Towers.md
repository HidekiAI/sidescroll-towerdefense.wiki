## Tower Role: Defense Only

Towers are **strictly defensive** — they never move, never advance, never go on the offensive. Their purpose is to hold ground, protect the village, and support mobile units operating within their radius.

> **Scale (drawn height)**: towers are drawn at **2.5 tiles (80px @ 32px/tile)** but still occupy a **1×1 tile footprint** — drawn height is separate from collision footprint. The stone-golem Shield-bot shares this height as a "mobile tower" silhouette. See the full [Scale & Height Reference](GDD_Gameplay.Bots-Drones#scale--height-reference). Visual benchmark:
>
> ![Entity height chart (towers at 2.5 tiles)](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/GameDesign/assets/scale_height_chart.png)

Offensive firepower comes from **mobile weapons**: ballistas, catapults, trebuchets, beast-hauled armored tanks. These are autonomous or semi-autonomous units that operate within a tether radius of the tower(s) they are assigned to guard. They can push forward, but never leave the defensive umbrella.

There are **no watchtowers** — recon and detection are handled by alarm traps and scout units, not by tower placement.

---

## Tower Stats & Upgrades

### Base Stats

Every tower has the following stats, all upgradeable:

| Stat | Description |
|---|---|
| **Attack Range** | Maximum distance the tower can engage enemies |
| **Visibility Range** | How far the tower can detect enemies (for targeting and alarm); can exceed attack range |
| **Guard Radius** | Maximum distance autonomous mobile units can stray from this tower while remaining under its command |
| **Firing Rate** | Shots per interval; upgradeable |
| **Durability** | Hit points; when depleted the tower is **disabled** (not destroyed) |
| **Shield** | Separate ablative layer above durability; regenerates over time or via repairer |
| **魔石 Capacity** | Maximum fuel/ammo gauge; larger = more shots before reload |
| **魔石 Cost Per Action** | 魔石 consumed per shot or per second of continuous fire |
| **Element Affinity** | Determines damage type and status effects |
| **Debuff Strength** | Poison tick, slow %, sleep duration, burn length — per element |
| **Protection** | Damage reduction vs specific element types (e.g., fire resistance) |

### Ranges

Three independent range stats, each upgradeable:

- **Visibility Range** — detection. Shots cannot be fired at targets beyond visibility range. Affected by terrain (fog, obstacles reduce), upgrades (リラ's optics, バニラ's sensors), enemy stealth (thief-class can slip through unless alarm traps placed).
- **Attack Range** — engagement. Must be ≤ visibility range. Upgradeable separately — a tower can see farther than it can shoot.
- **Guard Radius** — command. Mobile units tether to this radius. Upgradeable separately — a tower can command units farther than it can shoot.

### Durability & Disabling

Towers **do not disappear** when disabled. A disabled tower:
- Stops firing and applying its element
- Becomes a neutral husk — can be reclaimed by either side
- Blocks path movement if its footprint is large enough
- Does not block projectiles (projectiles pass through)

To restore a disabled tower, the player must send a **repairer** unit.

### Shields

- A shield is an **ablative layer** separate from durability.
- Shields regenerate over time (out of combat) or can be recharged by repairers.
- Shields block a percentage of incoming damage before it reaches durability.
- Different shield types (リラ's barrier, バニラ's energy field, ゲママ's physical plating) have different regen rates and damage type resistances.

### Elemental Attack Types

Base attack elements a tower can be built or converted to:

| Element | Effect | Notes |
|---|---|---|
| **Boulders** | Physical impact, AoE splash, knockback | Ignores resistances; ineffective vs flying |
| **Fire** | Damage over time, panic, anti-regeneration | Bonus vs organic; ineffective vs fire-resistant |
| **Ice** | Freeze, slow, attack speed reduction | Bonus vs fast/flying; ineffective vs fire-based |
| **Thunder / Lightning** | Chain damage between enemies, stun chance | Bonus vs mechanical; less effective vs grounded constructs |
| **Laser** | Instant-hit, high penetration, no projectile travel | Ignores evasion; long charge-up time |
| **Random Teleport** | Teleports target enemy to a random location on the map | Utility — can separate enemy from its group; chance-based |
| **Curse** | Random debuff on hit (weakness, silence, confusion, fear) | Stacking; duration based on debuff strength stat |
| **Poison** | Damage over time, stacking multiplier | Ineffective vs trolls, constructs, autonomous weapons |
| **Sleep** | Enemy stops moving, becomes vulnerable | Broken on damage; ineffective vs undead, constructs |
| **Fatigue** | Attack speed reduction, accuracy drop | All biological units |
| **Acid** | Armor degradation, damage over time | Bonus vs armored units, constructs |
| **Water** | Wet status (conductivity enabler for lightning combos), slow | No direct damage; combo enabler |

### Conversions

A tower's element can be **converted** to another element at a cost (魔石 + materials + downtime). Examples:
- Fire → Ice (replace furnace with cryo-chamber)
- Boulders → Laser (mechanical to optical)
- Poison → Acid (chemical retooling)

Conversion cost scales with the tier difference between old and new element. Converting a high-tier fire tower to low-tier ice is cheaper than upgrading the ice tier afterward.

### Multi-Element Combos

Towers can be upgraded to fire **sequential multi-element attacks**. When two elements are combined in sequence, they produce a bonus effect:

| Combo | Sequence | Bonus Effect |
|---|---|---|
| **Electrocution** | Water → Lightning | +N% damage (water conducts lightning); stunned longer |
| **Firestorm** | Fire → Wind | +N% burn damage (wind feeds oxygen); DoT ticks faster |
| **Napalm** | Oil → Fire | +N turns extra burn duration (oil sticks); area spread |
| **Flash freeze** | Water → Ice | +N% slow duration (wet targets freeze deeper) |
| **Corrosion** | Acid → Lightning | +N% armor reduction (electricity accelerates corrosion) |
| **Toxic cloud** | Poison → Wind | +N% AoE radius (wind spreads gas); DoT ticks faster |
| **Shrapnel** | Boulders → Fire | +N% AoE splash (heated rocks fragment on impact) |

Each combo requires a specific upgrade node in the relevant support staff's skill tree. Higher combo tiers increase the bonus multiplier.

### Extensions

Extensions are **secondary weapon systems** mounted on a tower operating on a separate resource pool:

- **Example**: Archer platform on a boulder-throwing tower. When the tower's 魔石 runs empty, the archer continues firing (infinite arrows, no 魔石 cost) at greatly reduced damage and range.
- Extensions do not consume 魔石 but have their own limitations (ammo type, range, damage).
- A tower can have multiple extensions, but each reduces the primary weapon's firing rate (crew distraction).
- Extensions are unlocked via support staff skill trees (ゲママ for weapon mounts, バニラ for clockwork auxiliary arms).

### Upgrade Axes Summary

| Axis | Improves | Owner |
|---|---|---|
| Attack Range | Engagement distance | リラ (optics, structural platforms) |
| Visibility Range | Detection distance | リラ + バニラ (sensors) |
| Guard Radius | Mobile unit tether range | リラ (command relay) |
| Firing Rate | Shots per interval | バニラ (gears, clockwork) |
| Durability | Hit points | ゲママ (armor, reinforcement) |
| Shield | Ablative layer | リラ (barrier) |
| 魔石 Capacity | Fuel gauge size | バニラ (capacitor/reservoir) |
| 魔石 Cost Per Action | Fuel efficiency | バニラ + ニア (efficiency tuning) |
| Debuff Strength | Poison/sleep/fatigue ticks | ニア (chemical refinement) |
| Protection | Damage type resistance | ゲママ (plating) + リラ (barrier tuning) |
| Repair Cost | 魔石 + materials to repair | ゲママ (salvage efficiency) |
| Repair Speed | Time per repair unit | ゲママ (tool refinement) + Training Center level |
| Conversions | Element swap cost | Skill tree investment |
| Multi-element combos | Bonus effect multiplier | Cross-character skill synergy |

---

## Repair & Capture

### Repairing Your Own Towers

- Send a repairer unit to the disabled tower.
- Repair cost depends on damage level (configurable in GM Config).
- Repair time depends on damage level and **number of repairers** assigned:
  - 1 repairer: base repair time
  - 2 repairers: 2× base repair time (coordination overhead — they get in each other's way)
  - 3 repairers: 3× base repair time
  - N repairers: N × base repair time
  - Rationale: limited workspace on a single tower; more bodies add confusion, not speed.
- **Guards are essential** during repair — a disabled tower is a vulnerable point. Enemies can attack the repairers. Assigning mobile units (archers, golems) to guard the repair site is standard practice.

### Capturing Enemy Towers

- Enemy towers (defense towers on enemy paths) do not disappear when disabled.
- Player can **take over** a disabled enemy tower by sending a repairer to claim it.
- Once claimed, the tower becomes the player's — same repair costs and time apply.
- The tower retains its structural tier but its element/weapon may need to be replaced if incompatible with the player's tech tree.
- **Cannot capture traps** — traps must be destroyed if discovered. Thieves can decommission them (see below).

### Enemy Takeover (Configurable)

By default, enemies **cannot** take over player towers or teleporters. This is a difficulty toggle:

- **Easy / Normal**: enemy takeover disabled. Player towers are safe from capture.
- **Hard**: enemy takeover enabled. Enemy repairers/mechanics can claim disabled player towers and teleporters.
- **End-game scenarios**: some late scenarios may enable takeover regardless of difficulty.
- **PvP**: both players can toggle the takeover rule in the lobby settings.

Traps are the exception — **no one can capture traps**. They must be destroyed if discovered, by either side.

---

## Tower Elements

Towers can emit elemental effects as their primary or secondary attack. Each element has different effectiveness against different enemy types:

| Element | Effect | Effective Against | Ineffective Against |
|---|---|---|---|
| **Fire** (torch, oil) | Damage over time, panic | Beasts, humanoids, organic units | Trolls (regenerates), golems (stone), fire-resistant enemies |
| **Ice** (freeze, slow) | Movement speed reduction, attack speed slow | Fast units, flying units, humanoids | Trolls (thick hide), fire-based enemies (melt) |
| **Poison** (gas cloud) | Damage over time, stacking | Beasts, humanoids, lightly-armored | Trolls (immune), autonomous mobile weapons (no biology), constructs |
| **Sleep** (gas) | Enemy stops moving, becomes vulnerable | Humanoids, beasts | Undead, constructs, autonomous weapons |
| **Fatigue** (liquid spray) | Attack speed reduction, accuracy drop | All biological units | Autonomous weapons, constructs |
| **Acid** (liquid) | Armor degradation, damage over time | Armored units, towers, constructs | Units with no armor (wasted potential) |

Element strength is divided into tiers (e.g., Poison Lv1–Lv9). Higher tiers increase damage tick rate, duration, and area of effect. Element tier is unlocked through the corresponding support staff's skill tree (ニア for chemical/poison, バニラ for lightning/shock, ゲママ for fire/forge, リラ for barrier/kinetic).

---

## Traps

### Trap Mechanics

- Traps are deployed on the ground, not on tower slots.
- Each trap has a **capacity** — number of uses before it needs refueling, repair, or replenishment.
- Example: a caltrop trap might have capacity 10 (10 enemies trigger it before it's scattered and needs resetting).
- Traps can be **refueled** (for chemical/gas traps), **repaired** (for mechanical traps like spike pits), or **replenished** (for consumable traps like caltrops).
- Trap replenishment consumes 魔石 and sometimes specific materials (chemicals for gas traps, metal for spike traps).

### Trap Types

| Trap | Detection | Effect | Capacity |
|---|---|---|---|
| **Alarm** | Triggers alarm when enemy passes; undetected unless enemy has thief class | Reveals enemy position on minimap | Unlimited (passive) |
| **Mine** (explosive) | Undetected unless enemy has thief class | Area damage on trigger | 1 use (single explosion) |
| **Caltrops** | Visible (obvious) | Slows + damages enemies walking over | 10 triggers |
| **Spike Pit** | Hidden (terrain blend) | Damage + root until enemy escapes | 3 triggers (pit fills) |
| **Gas Emitter** | Visible (small canister) | Releases poison/sleep/fatigue cloud on trigger | 5 triggers (gas canister empty) |

### Thieves & Detection

- **Thief-class humanoids** (enemy or player) can detect traps within a certain radius.
- For enemies, thieves are essential to convoys — without them, supply carts and siege units blunder into player mines and alarms.
- For the player, thieves are needed to:
  - **Decommission enemy traps** (render them harmless, no resources recovered)
  - **Detect hidden mines** before your units walk over them
  - Scout enemy tower placements safely
- Thieves can operate alone (stealthy but vulnerable) or with **escorts** (safer but less stealthy). Sending a thief with an escort guard means the escort may trigger traps that the thief would have detected.

### Enemy Traps

- Enemies can deploy mines and traps on their paths, just like the player.
- Enemy traps are invisible to the player unless the player has a thief unit in range.
- Player must use thieves to decommission enemy traps, or sacrifice a cheap unit to trigger them intentionally.
- The only way to permanently clear an enemy trap is to decommission it (thief) or trigger it. There is no other removal.

---

## Mobile Weapons (Defensive-Offensive)

Mobile weapons are the player's offensive arm, but they are **not free-roaming** — they operate within the **guard radius** of a tower:

| Unit | Role | Notes |
|---|---|---|
| Ballista | Anti-armor, anti-tower ranged | Slow, high damage per shot |
| Catapult | Area damage, anti-cluster | Slow firing, lobs projectiles over walls |
| Trebuchet | Siege, anti-tower | Longest range, slowest, highest damage |
| Beast-hauled tank | Armored breakthrough | Mobile, tough, short-to-mid range; beast provides mobility + attack |

All mobile units are **autonomous** by default (follow AI behavior) but can be manually controlled for precision.

### Movement Modes

Mobile units operate in one of two movement modes:

**Radius-Bound (Guard Mode)** — tethered to a tower's guard radius. Two behavior subtypes:
- **Aggressive**: pushes to the max edge of the guard radius, engaging enemies as far out as possible. Higher risk (vehicle may be destroyed at range, exposing the tower).
- **Defensive**: pulls back close to the tower, only attacking enemies that threaten the tower or itself. Safer but covers less ground.
- If the tower is disabled, the vehicle becomes idle or returns to base.

**Waypoint-Bound (Patrol / Convoy Mode)** — follows explicit waypoint chains instead of tethering to a single tower.
- See [Waypoint System](GDD_Gameplay.Teleportation#waypoint-system) for placement, distance, and maintenance rules.
- The tower's guard radius is functionally an **invisible waypoint circle** — the tower is the center, the radius is the diameter. In guard mode, the vehicle patrols within this circle. In patrol mode, waypoints define explicit paths across multiple screens.

---

## Unit Training & Recruitment

### Training Center (Support-Bot Programming Line)

All disposable non-combat and support units — repair-bots, thief-bots, scout-bots, guard/mercenary-bots — are **programmed/trained** at a single **Training Center** building in the village. These are **bots**, not organic staff: `魔石`-powered, HP-based, no life (see [Bots & Drones](GDD_Gameplay.Bots-Drones)).

- **One building, multiple disciplines.** The Training Center functions like a university with parallel faculties. Training archers does not block training thieves — all disciplines run simultaneously.
- **Support-bot system.** Bot role level and skills are derived from the corresponding support character's level and skill tree:
  - Weapon Repair Bot = f(ゲママ level, リラ level) — better repair speed, cheaper costs
  - Thief Bot (decommission) = f(セラフィナ level, エララ level) — better trap detection range, faster decommission
  - Guard/Mercenary Bot = f(魔王 level, フィーム level) — better combat stats, better escort AI
- **Disposable.** These bots gain no ExP, have no persistence, and do not revive. If they are destroyed, manufacture/program more. No named heroes, no attachments.
- **Cost.** Programming consumes 魔石 + time (parallel, not queued). Higher-level support characters unlock higher-tier support bots at the Training Center.

### Guild Hall & 冒険者 (Gacha Heroes)

For players who want **persistent, named units** that gain ExP, revive on death, and have unique skills, there is the **Guild Hall**.

- Players post a **quest request** at the Guild Hall to hire 冒険者 (adventurers).
- 冒険者 are obtained via the [gacha system](GDD_Progression-Gacha) — rarities R, SR, SSR, UR.
- 冒険者 are the **exception** to the "nothing organic in the field" rule ([Bots & Drones § Definition](GDD_Gameplay.Bots-Drones#definition)): these are the few hint-menturable heroes that *can* die in the field. Unlike the Training Center bots, 冒険者:
  - **Gain ExP** and level up
  - **Revive on death** (with a cooldown or revival fee) — and only in rare cases actually lose life
  - Have **unique skills** determined by their rarity and type
  - Are **persistent** across scenarios (unless permanently killed by hardcore rules)
- **They fight through an entourage of bots.** A 冒険者 on the field is almost always surrounded by their own handcrafted bot retinue (guards, shields, drones). The bot entourage takes the sacrificial hits; only in rare, high-leverage moments does the organic hero itself risk life. When a hero's HP would be spent, the bot retinue absorbs it first.
- **Integration:** a UR 冒険者 thief paired with a Training Center thief-bot = detection radius bonus. An SSR 冒険者 guard escorting a repairer-bot = the repairer takes reduced damage if attacked.

## Summary: Tower vs Trap vs Mobile

| Aspect | Tower | Trap | Mobile Weapon |
|---|---|---|---|
| Purpose | Defense, element emission, unit command | Area denial, detection, debuff | Offense, siege, breakthrough |
| Permanent | Yes (disabled, not destroyed) | No (consumed/destroyed) | Yes (can be destroyed) |
| Captureable | Yes (by repairer) | No | No |
| Needs refuel/reload | Ammo gauge | Capacity-based | Fuel (魔石) |
| Detection | Always visible | Hidden (thief needed) | Always visible |
