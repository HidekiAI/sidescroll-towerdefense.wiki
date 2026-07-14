[Fixed Slot: Tower/Barracks] ──► Confined Movement (Archers guard tower perimeter) [Open Pathway] ──► Autonomous Movement (Catapults/Tanks trek to enemy lines)

### Resource Gathering

During active side-scrolling stages, players must harvest raw components to feed the war machine:

- **Basic Tier:** Trees (Wood) and Rocks (Stone).
- **Intermediate Tier:** Cement (Structural mortar).
- **Advanced Tier:** Raw Chemicals (Processed exclusively by Nia into gunpowder and elemental compounds).
- **Special Tier — Maseki (魔石):** Magical stones harvested from ore veins and dropped by fallen mamono. Each maseki carries inherent properties (strength, color, size) determined by its source. Maseki is the universal power source for all autonomous entities — every self-directed machine, golem, or construct requires a maseki core to function. Each support staff role uses maseki differently:
    - _Alchemist (Nia):_ Researches new compounds and refines raw maseki into cores.
    - _Blacksmith (Gemama):_ Strengthens weapons and armor by forging maseki into the metal.
    - _Architect (Lila):_ Infuses maseki into tower walls and fortification blueprints for shielding.
    - _Engineer (Bunnira):_ Installs refined maseki cores into autonomous machinery (catapults, tanks, trebuchets, golems, unmanned towers) as the animating intelligence — without a core, the chassis or tower is an inert shell.
    - _Mining Reward:_ Each maseki node the player mines permanently increases the Maou's base strength and global production rate, making active harvesting a progression mechanic rather than a chore.

### Defensive Structures & Unit Roles

- **Fixed Structures:** Towers, heavy artillery platforms, and infantry barracks are strictly restricted to **designated building slots** built into the map landscape.
- **Mobile Units:** Once deployed, mobile defense networks operate on custom tethering mechanics:
    - _Archers:_ Bound to a defensive radius around their assigned tower or fortification slot.
    - _Autonomous Machinery (Catapults, Trebuchets, Tanks):_ Free-roaming AI entities. If unchecked, they can trek across all 3 screens directly to the enemy's spawn lines to spawn-camp oncoming waves.
- **Traps and Alarms:** Players can freely run the width of the map to plant manual pressure plates, early-warning alarms, and tripwires directly at enemy entry points. High-difficulty levels feature multiple spawning vectors.

### The Enemy Factions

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

![](images/gameplay/screen1.png)

### B. Zoomed-Out Panoramic Map Framework (4 Screens Wide: 1 High ──► 2 High ──► 1 High)

This structural map outlines how vertical elevation changes dictate tactical combat placement.

```text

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

![](images/gameplay/screen1-4.png)

### Key Tactical Mechanics in View

- **Fixed Slots vs Open Paths:** Fixed square slots on the high bluffs handle stationary archer structures. The ground paths feature free-roaming autonomous catapult arrays rolling past the mid-screen hills to challenge spawn nodes.
- **Vertical Strategy Layers:** Screen 3 features a dual-split topology. The upper ledge holds anti-air assets targeting oncoming flying targets, while the cave beneath routes subterranean crawling waves.

---

## Open Design Questions

These questions were raised during the design session and remain unresolved. They are captured here to document what needs to be answered before implementation.

### Beast Haulers

Beasts native to the Maou's world (silver wolf, fenrir, nine-tail fox, etc.) can be harnessed to wheeled siege equipment to extend its effective range within the tower's defense radius. An ogre hauler pulls slowly (+1 speed) and releases to melee; a beast pulls fast (+3 speed) and releases to use breath attacks (fire, wind blade, ice).

#### Beast Types & Elements

- **Which beasts exist?** — Silver wolf (wind blade?), fenrir (ice fang?), nine-tail fox (fire breath?). Is there a 1:1 mapping of beast species to breath element, or can a beast have multiple elements?
- **Ogre as baseline?** — Ogres are slower but melee-capable. Do they also have elemental attacks at higher ranks, or are they strictly physical?

#### Acquisition

- **How are beasts obtained?** — Tamed mid-map from rare encounter spawns? Summoned via Maou's demon lord power? Purchased/gacha'd between maps? Reward from scenario completion?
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
- **Equipment integration?** — Does Gemama forge armor barding for beasts? Does Bunnira design harness/tether rigs as a skill branch? Is there a dedicated "Beastmaster" role on the roster, or does each support staff cover beast-related nodes within their existing categories?

#### Maseki Drops & Inheritance

When a beast (ally or enemy mamono) dies, it drops a maseki that reflects its nature — strength, color, and size vary by species and rank. The player can pick these up and use them in two ways:

1. **Crafting fuel** — Maseki feeds the support staff roles listed above (research, forging, shielding, intelligence).
2. **Beast inheritance** — A maseki can be consumed to power another beast on the roster. The new beast inherits a configurable percentage (default 50%, see `beast.inheritanceRate` in GM Config) of the predecessor's stats and banked ExP, carrying forward the "memory" of the fallen.

Open questions:

- **Inheritance decay?** — Does inheritance stacking cause diminishing returns (e.g. second inheritance from the same bloodline is 25% instead of 50%) or is each succession equally potent?
- **Maseki inventory?** — Is maseki a physical item in the Dimensional Item Box (stackable with weight?), or a separate beast-specific currency?

### Golem Crafting — Role Boundary

All autonomous units — catapults, tanks, trebuchets, golems, and unmanned towers — share a common constraint: **they are powered by maseki cores**. An Engineer-built chassis without a refined maseki core is an inert shell; a maseki core without a chassis has no vessel. This is confirmed.

Open question: **who crafts the body?**

- **Engineer (Bunnira)** builds autonomous mechanical frames (gears, chassis, locomotion) — her existing Clockwork Engineering domain. A maseki core is installed post-build to animate it.
- **Alchemist (Nia)** refines the maseki core and could also sculpt the body from alchemical materials, making it a more traditional magical construct rather than a clockwork one.
- **Hybrid model:** Bunnira builds the vessel, Nia provides the soul — a two-staff collaborative craft requiring both skill trees to intersect.

All three models share the same confirmed constraint: **maseki is the universal power source for all autonomous entities, regardless of who builds the body.**
