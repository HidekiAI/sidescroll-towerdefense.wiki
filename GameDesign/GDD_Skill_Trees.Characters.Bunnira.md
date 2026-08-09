> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Engineer/バニラ%20-%20%E3%83%90%E3%83%8B%E3%83%A9%20%EF%BC%88%E3%82%A6%E3%82%B5%E8%80%B3%E6%97%8F%20%E5%B7%A5%E5%AD%A6%E8%80%85%20%E3%82%A8%E3%83%B3%E3%82%B8%E3%83%8B%E3%82%A2%EF%BC%89.png)

## バニラ — Clockwork Engineer / Mechanic

**Role:** Gears, electricity, and autonomous machinery. Installs 魔石 cores into autonomous units and designs lightning conduits for tower defense.

### Tree Overview

```
Root: Basic Clockwork Assembly (Free)
│
├─ Branch 1: Clockwork (Mobility & Precision)
│  ├─ A: Gear Precision [3+1/lv SP]
│  │  └─ B: Payload Balancing [4+2/lv SP] ── Gear Lv3
│  │     └─ C: Rapid Assembly [5+2/lv SP, 1 魔石/lv] ── Payload Lv2
│  │        └─ D: Tension Calculus [8 SP, 3 魔石] ── Rapid Lv2 → Gemama Tool Durability Lv3
│  │
├─ Branch 2: Lightning (Energy & Conduits)
│  ├─ A: Copper Winding [3+1/lv SP, 1 魔石/lv]
│  │  └─ B: Lightning Rod [4+2/lv SP, 2 魔石/lv] ── Winding Lv3
│  │     ├─ C1: Capacitor Bank [6+3/lv SP, 3 魔石/lv]
│  │     │  └─ D1: Storm Generator [10 SP, 8 魔石] ── C1 Lv2 [Tier 4]
│  │     └─ C2: Arc Splitter [5+2/lv SP, 2 魔石/lv]
│  │        └─ D2: Tesla Field [8 SP, 5 魔石] ── C2 Lv2 → Lila Barrier Field Lv3
│  │
├─ Branch 3: Autonomous Machinery (Catapults, Tanks, Mecha-Golems)
│  ├─ A: Chassis Fabrication [3+1/lv SP, 2 魔石/lv]
│  │  └─ B: 魔石 Core Calibration [5+2/lv SP, 3 魔石/lv] ── Chassis Lv3
│  │     ├─ C1: Mecha Golem Frame [8+4/lv SP, 5 魔石/lv] → Nia Toxin Refinement Lv3
│  │     │  ├─ D1: Heavy Mecha Golem [6 SP, 4 魔石] ── C1 Lv2
│  │     │  └─ D2: Fast Mecha Golem [6 SP, 4 魔石] ── C1 Lv2
│  │     ├─ C2: Siege Automation [10 SP, 6 魔石] ── B Lv3 → Lila Barrier Lv3
│  │     └─ C3: Tank Treads [6+3/lv SP, 4 魔石/lv]
│  │        └─ D3: Armored Division [10 SP, 6 魔石] ── C3 Lv2 → Gemama Armor Plating Lv3
```

### Cost Matrix

| Node | Max Lv | SP | 魔石 | Effect | Prerequisites |
|---|---|---|---|---|---|
| Gear Precision | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Increases the movement speed of all autonomous machinery by 5% per level. Every point makes your golems, tanks, and siege engines arrive at the frontline faster — crucial for repositioning between waves. | Root |
| Payload Balancing | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Reduces scatter on catapult and trebuchet shots by 10% per level. Without this, your siege engines spray randomly. At Lv3 they cluster shots tight enough to hit a single elite target reliably. | Gear Precision Lv3 |
| Rapid Assembly | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 1/lv | Cuts machinery deployment time by 10% per level — build your workshop constructs before the next wave arrives, not after. Speed matters when you only have the pre-wave window to set up. | Payload Balancing Lv2 |
| Tension Calculus | 1 | 8 | 3 | Trebuchets gain +30% maximum range, letting them hit deep into enemy territory — spawn points, back-line casters, and approaching reinforcements. Requires ゲママ's durable tooling to machine the stress-bearing components. | Rapid Assembly Lv2, → ゲママ Tool Durability Lv3 |
| Copper Winding | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 1/lv | Lightning conduit efficiency increases by 10% per level. Every point here makes the next lightning node hit harder for the same 魔石 cost. The backbone of any electrical build. | Root |
| Lightning Rod | 5 | 4,+2/lv (12) - L1:4; L2:2; L3:2; L4:2; L5:2 | 2/lv | Tower augment: attacks chain to +1 additional enemy per level. Turns a single-target tower into a mini-clearing tool. At Lv5 your tower arcs through 6 enemies per shot — devastating against infantry swarms. | Copper Winding Lv3 |
| C1: Capacitor Bank | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 3/lv | Lightning stuns struck enemies for 0.5/1.0/1.5 seconds. Stops rushers dead in their tracks and buys your towers extra volleys. The stun duration makes this invaluable against fast melee units that close distance quickly. | Lightning Rod Lv3 |
| D1: Storm Generator | 1 | 10 | 8 | All lightning towers gain +50% damage while a storm is active — a global weather effect that turns your entire defense grid lethal. Requires 魔王 Tier 4 to manifest the demonic energy that drives the storm. | Capacitor Bank Lv2, [Tier 4] |
| C2: Arc Splitter | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Lightning forks to +2/+3/+4 additional targets per level. Each fork deals reduced damage, but the total area coverage is unmatched. Excellent when paired with リラ's Barrier Field — the barrier holds them in place while the forks clear. | Lightning Rod Lv3 |
| D2: Tesla Field | 1 | 8 | 5 | Tower emits a continuous area lightning field that deals 5% of its ATK per second to all nearby enemies. Transforms your tower from a shooter into a death-zone generator. リラ's barrier studies are required to contain the field safely. | Arc Splitter Lv2, → リラ Barrier Field Lv3 |
| Chassis Fabrication | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 2/lv | Increases machinery HP by 10% per level and 魔石 core capacity by 10% per level. Every autonomous unit needs a sturdy frame — this is the foundation for all your construct lines. | Root |
| 魔石 Core Calibration | 5 | 5,+2/lv (13) - L1:5; L2:2; L3:2; L4:2; L5:2 | 3/lv | Autonomous units gain +15% self-direction range per level — they patrol farther from their rally point, make smarter target decisions, and waste less time wandering. Keeps your army fighting efficiently without constant micro. | Chassis Fabrication Lv3 |
| C1: Mecha Golem Frame | 3 | 8,+4/lv (16) - L1:8; L2:4; L3:4 | 5/lv | Unlocks mecha-golem construction — the Engineer's signature brass/steel clockwork line. Base stats (HP, ATK, armor) scale per level of this node. The mecha chassis itself is a blank slate — where you take it depends on Heavy or Fast variant. ニア's toxin refinement is required to etch the 魔石 core conduits. | 魔石 Core Calibration Lv3, → ニア Basic Toxin Refinement Lv3 |
| D1: Heavy Mecha Golem | 1 | 6 | 4 | Mecha-golem variant: 2× HP, 0.7× speed, taunt aura. The immovable wall. Enemies are forced to attack the Heavy Mecha Golem while your towers fire freely. Pick this when your formation lacks a dedicated tank. | Mecha Golem Frame Lv2 |
| D2: Fast Mecha Golem | 1 | 6 | 4 | Mecha-golem variant: 0.6× HP, 1.5× speed, flanking AI. The Fast Mecha Golem bypasses frontline enemies to hit back-line casters and siege units. Its AI prioritizes ranged threats — perfect for disrupting enemy formations. | Mecha Golem Frame Lv2 |
| C2: Siege Automation | 1 | 10 | 6 | Unmanned towers operate at 100% efficiency without a guard assigned. This frees セラフィナ and other staff for other duties — one of the biggest force-multipliers in the tech tree. Requires リラ's barrier interlock protocols for safety. | 魔石 Core Calibration Lv3, → リラ Barrier Lv3 |
| C3: Tank Treads | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 4/lv | Unlocks Tank: an armored mobile artillery unit. HP scales +20%/lv, armor +10%/lv. Tanks are slower than golems but hit harder and survive longer — siege weapons that roll with the front line. | 魔石 Core Calibration Lv3 |
| D3: Armored Division | 1 | 10 | 6 | Deploy 2 tanks per build slot instead of 1. Doubles your armored battalion without taking extra deployment slots. ゲママ's armor plating is required to standardize the heavy-grade steel across the fleet. | Tank Treads Lv2, → ゲママ Armor Plating Lv3 |

### Why ゲママ's Tool Durability?

Tension Calculus calculates the extreme stress limits of a trebuchet's throwing arm under heavy payloads. Without ゲママ's durable tools (Tool Durability Lv3), the precision machining required for the tension gears cannot hold tolerances — the arm would fracture under the calculated load. ゲママ's durability node ensures バニラ's prototypes don't self-destruct on first fire.

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Tension Calculus | → ゲママ Tool Durability Lv3 |
| Storm Generator | [Tier 4] |
| Tesla Field | → リラ Barrier Field Lv3 |
| Mecha Golem Frame | → ニア Basic Toxin Refinement Lv3 |
| Siege Automation | → リラ Barrier Lv3 |
| Armored Division | → ゲママ Armor Plating Lv3 |

Also required by:

| Node on other tree | Requires バニラ node |
|---|---|
| ニア — Chemical Cascade | → バニラ Lightning Lv3 |
| ニア — Cluster Bombs | → バニラ Gear Precision Lv3 |
| エララ — Supply Chain | → バニラ Rapid Assembly Lv2 |
| 魔王 — Tyrant's Might | → バニラ Storm Generator |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed (all sub-branches) | ~175 |
| Clockwork branch maxed | ~40 |
| Lightning (one path) maxed | ~45–55 |
| Autonomous (one path) maxed | ~55–70 |
