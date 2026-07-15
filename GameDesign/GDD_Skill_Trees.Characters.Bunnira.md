> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Engineer/Bunnira%20-%20%E3%83%90%E3%83%8B%E3%83%A9%20%EF%BC%88%E3%82%A6%E3%82%B5%E8%80%B3%E6%97%8F%20%E5%B7%A5%E5%AD%A6%E8%80%85%20%E3%82%A8%E3%83%B3%E3%82%B8%E3%83%8B%E3%82%A2%EF%BC%89.png)

## Bunnira — Clockwork Engineer / Mechanic

**Role:** Gears, electricity, and autonomous machinery. Installs maseki cores into autonomous units and designs lightning conduits for tower defense.

### Tree Overview

```
Root: Basic Clockwork Assembly (Free)
│
├─ Branch 1: Clockwork (Mobility & Precision)
│  ├─ A: Gear Precision [3+1/lv SP]
│  │  └─ B: Payload Balancing [4+2/lv SP] ── Gear Lv3
│  │     └─ C: Rapid Assembly [5+2/lv SP, 1 maseki/lv] ── Payload Lv2
│  │        └─ D: Tension Calculus [8 SP, 3 maseki] ── Rapid Lv2 → Gemama Tool Durability Lv3
│  │
├─ Branch 2: Lightning (Energy & Conduits)
│  ├─ A: Copper Winding [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Lightning Rod [4+2/lv SP, 2 maseki/lv] ── Winding Lv3
│  │     ├─ C1: Capacitor Bank [6+3/lv SP, 3 maseki/lv]
│  │     │  └─ D1: Storm Generator [10 SP, 8 maseki] ── C1 Lv2 [Tier 4]
│  │     └─ C2: Arc Splitter [5+2/lv SP, 2 maseki/lv]
│  │        └─ D2: Tesla Field [8 SP, 5 maseki] ── C2 Lv2 → Lila Barrier Field Lv3
│  │
├─ Branch 3: Autonomous Machinery (Catapults, Tanks, Golems)
│  ├─ A: Chassis Fabrication [3+1/lv SP, 2 maseki/lv]
│  │  └─ B: Maseki Core Calibration [5+2/lv SP, 3 maseki/lv] ── Chassis Lv3
│  │     ├─ C1: Golem Frame [8+4/lv SP, 5 maseki/lv] → Nia Toxin Refinement Lv3
│  │     │  ├─ D1: Heavy Golem [6 SP, 4 maseki] ── C1 Lv2
│  │     │  └─ D2: Fast Golem [6 SP, 4 maseki] ── C1 Lv2
│  │     ├─ C2: Siege Automation [10 SP, 6 maseki] ── B Lv3 → Lila Barrier Lv3
│  │     └─ C3: Tank Treads [6+3/lv SP, 4 maseki/lv]
│  │        └─ D3: Armored Division [10 SP, 6 maseki] ── C3 Lv2 → Gemama Armor Plating Lv3
```

### Cost Matrix

| Node | Max Lv | SP | Maseki | Effect | Prerequisites |
|---|---|---|---|---|---|
| Gear Precision | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Increases the movement speed of all autonomous machinery by 5% per level. Every point makes your golems, tanks, and siege engines arrive at the frontline faster — crucial for repositioning between waves. | Root |
| Payload Balancing | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Reduces scatter on catapult and trebuchet shots by 10% per level. Without this, your siege engines spray randomly. At Lv3 they cluster shots tight enough to hit a single elite target reliably. | Gear Precision Lv3 |
| Rapid Assembly | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 1/lv | Cuts machinery deployment time by 10% per level — build your workshop constructs before the next wave arrives, not after. Speed matters when you only have the pre-wave window to set up. | Payload Balancing Lv2 |
| Tension Calculus | 1 | 8 | 3 | Trebuchets gain +30% maximum range, letting them hit deep into enemy territory — spawn points, back-line casters, and approaching reinforcements. Requires Gemama's durable tooling to machine the stress-bearing components. | Rapid Assembly Lv2, → Gemama Tool Durability Lv3 |
| Copper Winding | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 1/lv | Lightning conduit efficiency increases by 10% per level. Every point here makes the next lightning node hit harder for the same maseki cost. The backbone of any electrical build. | Root |
| Lightning Rod | 5 | 4,+2/lv (12) - L1:4; L2:2; L3:2; L4:2; L5:2 | 2/lv | Tower augment: attacks chain to +1 additional enemy per level. Turns a single-target tower into a mini-clearing tool. At Lv5 your tower arcs through 6 enemies per shot — devastating against infantry swarms. | Copper Winding Lv3 |
| C1: Capacitor Bank | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 3/lv | Lightning stuns struck enemies for 0.5/1.0/1.5 seconds. Stops rushers dead in their tracks and buys your towers extra volleys. The stun duration makes this invaluable against fast melee units that close distance quickly. | Lightning Rod Lv3 |
| D1: Storm Generator | 1 | 10 | 8 | All lightning towers gain +50% damage while a storm is active — a global weather effect that turns your entire defense grid lethal. Requires Maou Tier 4 to manifest the demonic energy that drives the storm. | Capacitor Bank Lv2, [Tier 4] |
| C2: Arc Splitter | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Lightning forks to +2/+3/+4 additional targets per level. Each fork deals reduced damage, but the total area coverage is unmatched. Excellent when paired with Lila's Barrier Field — the barrier holds them in place while the forks clear. | Lightning Rod Lv3 |
| D2: Tesla Field | 1 | 8 | 5 | Tower emits a continuous area lightning field that deals 5% of its ATK per second to all nearby enemies. Transforms your tower from a shooter into a death-zone generator. Lila's barrier studies are required to contain the field safely. | Arc Splitter Lv2, → Lila Barrier Field Lv3 |
| Chassis Fabrication | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 2/lv | Increases machinery HP by 10% per level and maseki core capacity by 10% per level. Every autonomous unit needs a sturdy frame — this is the foundation for all your construct lines. | Root |
| Maseki Core Calibration | 5 | 5,+2/lv (13) - L1:5; L2:2; L3:2; L4:2; L5:2 | 3/lv | Autonomous units gain +15% self-direction range per level — they patrol farther from their rally point, make smarter target decisions, and waste less time wandering. Keeps your army fighting efficiently without constant micro. | Chassis Fabrication Lv3 |
| C1: Golem Frame | 3 | 8,+4/lv (16) - L1:8; L2:4; L3:4 | 5/lv | Unlocks golem construction. Base stats (HP, ATK, armor) scale per level of this node. The golem chassis itself is a blank slate — where you take it depends on Heavy or Fast variant. Nia's toxin refinement is required to etch the maseki core conduits. | Maseki Core Calibration Lv3, → Nia Basic Toxin Refinement Lv3 |
| D1: Heavy Golem | 1 | 6 | 4 | Golem variant: 2× HP, 0.7× speed, taunt aura. The immovable wall. Enemies are forced to attack the Heavy Golem while your towers fire freely. Pick this when your formation lacks a dedicated tank. | Golem Frame Lv2 |
| D2: Fast Golem | 1 | 6 | 4 | Golem variant: 0.6× HP, 1.5× speed, flanking AI. The Fast Golem bypasses frontline enemies to hit back-line casters and siege units. Its AI prioritizes ranged threats — perfect for disrupting enemy formations. | Golem Frame Lv2 |
| C2: Siege Automation | 1 | 10 | 6 | Unmanned towers operate at 100% efficiency without a guard assigned. This frees Serafina and other staff for other duties — one of the biggest force-multipliers in the tech tree. Requires Lila's barrier interlock protocols for safety. | Maseki Core Calibration Lv3, → Lila Barrier Lv3 |
| C3: Tank Treads | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 4/lv | Unlocks Tank: an armored mobile artillery unit. HP scales +20%/lv, armor +10%/lv. Tanks are slower than golems but hit harder and survive longer — siege weapons that roll with the front line. | Maseki Core Calibration Lv3 |
| D3: Armored Division | 1 | 10 | 6 | Deploy 2 tanks per build slot instead of 1. Doubles your armored battalion without taking extra deployment slots. Gemama's armor plating is required to standardize the heavy-grade steel across the fleet. | Tank Treads Lv2, → Gemama Armor Plating Lv3 |

### Why Gemama's Tool Durability?

Tension Calculus calculates the extreme stress limits of a trebuchet's throwing arm under heavy payloads. Without Gemama's durable tools (Tool Durability Lv3), the precision machining required for the tension gears cannot hold tolerances — the arm would fracture under the calculated load. Gemama's durability node ensures Bunnira's prototypes don't self-destruct on first fire.

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Tension Calculus | → Gemama Tool Durability Lv3 |
| Storm Generator | [Tier 4] |
| Tesla Field | → Lila Barrier Field Lv3 |
| Golem Frame | → Nia Basic Toxin Refinement Lv3 |
| Siege Automation | → Lila Barrier Lv3 |
| Armored Division | → Gemama Armor Plating Lv3 |

Also required by:

| Node on other tree | Requires Bunnira node |
|---|---|
| Nia — Chemical Cascade | → Bunnira Lightning Lv3 |
| Nia — Cluster Bombs | → Bunnira Gear Precision Lv3 |
| Elara — Supply Chain | → Bunnira Rapid Assembly Lv2 |
| Maou — Tyrant's Might | → Bunnira Storm Generator |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed (all sub-branches) | ~175 |
| Clockwork branch maxed | ~40 |
| Lightning (one path) maxed | ~45–55 |
| Autonomous (one path) maxed | ~55–70 |
