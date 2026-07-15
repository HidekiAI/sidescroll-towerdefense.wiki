## Tower Role: Defense Only

Towers are **strictly defensive** — they never move, never advance, never go on the offensive. Their purpose is to hold ground, protect the village, and support mobile units operating within their radius.

Offensive firepower comes from **mobile weapons**: ballistas, catapults, trebuchets, beast-hauled armored tanks. These are autonomous or semi-autonomous units that operate within a tether radius of the tower(s) they are assigned to guard. They can push forward, but never leave the defensive umbrella.

There are **no watchtowers** — recon and detection are handled by alarm traps and scout units, not by tower placement.

---

## Tower Stats

Every tower has the following base stats:

| Stat | Description |
|---|---|
| **Visibility Range** | How far the tower can detect enemies (for targeting and alarm) |
| **Guard Radius** | Maximum distance autonomous mobile units can stray from this tower while remaining under its command |
| **Durability** | Hit points; when depleted, the tower is **disabled** (not destroyed) |
| **Element Affinity** | Fire, Ice, Poison, Gas, Liquid — determines damage type and status effects |

### Visibility Range

Determines how far the tower can spot enemies. Affected by:
- Terrain (fog, obstacles reduce range)
- Upgrades (Lila's surveillance optics, Bunnira's sensor gears)
- Enemy stealth (thief-class humanoids can slip through undetected unless alarm traps are placed)

### Durability & Disabling

Towers **do not disappear** when disabled. A disabled tower:
- Stops firing and applying its element
- Becomes a neutral husk — can be reclaimed by either side
- Blocks path movement if its footprint is large enough
- Does not block projectiles (projectiles pass through)

To restore a disabled tower, the player must send a **repairer** unit.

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

Element strength is divided into tiers (e.g., Poison Lv1–Lv9). Higher tiers increase damage tick rate, duration, and area of effect. Element tier is unlocked through the corresponding support staff's skill tree (Nia for chemical/poison, Bunnira for lightning/shock, Gemama for fire/forge, Lila for barrier/kinetic).

---

## Traps

### Trap Mechanics

- Traps are deployed on the ground, not on tower slots.
- Each trap has a **capacity** — number of uses before it needs refueling, repair, or replenishment.
- Example: a caltrop trap might have capacity 10 (10 enemies trigger it before it's scattered and needs resetting).
- Traps can be **refueled** (for chemical/gas traps), **repaired** (for mechanical traps like spike pits), or **replenished** (for consumable traps like caltrops).
- Trap replenishment consumes maseki and sometimes specific materials (chemicals for gas traps, metal for spike traps).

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

All mobile units are **autonomous** by default (follow AI behavior) but can be manually controlled for precision. They never leave their assigned tower's guard radius — if the tower is disabled, they become idle or return to base.

---

## Unit Training & Recruitment

### Training Center (University Model)

All disposable non-combat and support units — repairers, thieves, scouts, guards, mercenaries — are trained at a single **Training Center** building in the village.

- **One building, multiple disciplines.** The Training Center functions like a university with parallel faculties. Training archers does not block training thieves — all disciplines run simultaneously.
- **Apprentice system.** Unit level and skills are derived from the corresponding support character's level and skill tree:
  - Repairer level = f(Gemama level, Lila level) — better repair speed, cheaper costs
  - Thief level = f(Serafina level, Elara level) — better trap detection range, faster decommission
  - Guard/Mercenary level = f(Maou level, Fheem level) — better combat stats, better escort AI
- **Disposable.** These units gain no ExP, have no persistence, and do not revive. If they die, train more. No named heroes, no attachments.
- **Cost.** Training consumes maseki + time (parallel, not queued). Higher-level support characters unlock higher-tier apprentices at the Training Center.

### Guild Hall & Boukensha (Gacha Heroes)

For players who want **persistent, named units** that gain ExP, revive on death, and have unique skills, there is the **Guild Hall**.

- Players post a **quest request** at the Guild Hall to hire boukensha (adventurers).
- Boukensha are obtained via the [gacha system](GDD_Progression-Gacha) — rarities R, SR, SSR, UR.
- Unlike Training Center units, boukensha:
  - **Gain ExP** and level up
  - **Revive on death** (with a cooldown or revival fee)
  - Have **unique skills** determined by their rarity and type
  - Are **persistent** across scenarios (unless permanently killed by hardcore rules)
- Boukensha are assigned to **guard or escort** duty — protecting repairers, scouting with thieves, or leading mercenary squads.
- **Integration:** a UR boukensha thief paired with a Training Center thief = detection radius bonus. An SSR boukensha guard escorting a repairer = repairer takes reduced damage if attacked.

## Summary: Tower vs Trap vs Mobile

| Aspect | Tower | Trap | Mobile Weapon |
|---|---|---|---|
| Purpose | Defense, element emission, unit command | Area denial, detection, debuff | Offense, siege, breakthrough |
| Permanent | Yes (disabled, not destroyed) | No (consumed/destroyed) | Yes (can be destroyed) |
| Captureable | Yes (by repairer) | No | No |
| Needs refuel/reload | Ammo gauge | Capacity-based | Fuel (maseki) |
| Detection | Always visible | Hidden (thief needed) | Always visible |
