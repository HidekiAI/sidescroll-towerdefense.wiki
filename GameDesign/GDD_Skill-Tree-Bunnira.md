> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Engineer/Bunnira%20-%20%E3%83%90%E3%83%8B%E3%83%A9%20%EF%BC%88%E3%82%A6%E3%82%B5%E8%80%B3%E6%97%8F%20%E5%B7%A5%E5%AD%A6%E8%80%85%20%E3%82%A8%E3%83%B3%E3%82%B8%E3%83%8B%E3%82%A2%EF%BC%89.png)

## Bunnira — Clockwork Engineer / Mechanic

**Role:** Clockwork, electricity, gears, and autonomous machinery. Installs maseki cores into autonomous units and designs lightning conduits for tower defense.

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
│  │     └─ C: Capacitor Bank [6+3/lv SP, 3 maseki/lv] ── Rod Lv3
│  │        └─ D: Storm Generator [10 SP, 8 maseki] ── Capacitor Lv2 [Tier 4]
│  │
├─ Branch 3: Autonomous Machinery (Catapults, Tanks, Golems)
│  ├─ A: Chassis Fabrication [3+1/lv SP, 2 maseki/lv]
│  │  └─ B: Maseki Core Calibration [5+2/lv SP, 3 maseki/lv] ── Chassis Lv3
│  │     └─ C: Golem Frame [8+4/lv SP, 5 maseki/lv] ── Calibration Lv3 → Nia Toxin Refinement Lv3
│  │        └─ D: Siege Automation [10 SP, 6 maseki] ── Golem Lv2 → Lila Barrier Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Gear Precision | 5 | 3+1/lv | — | Root |
| Payload Balancing | 3 | 4+2/lv | — | Gear Precision Lv3 |
| Rapid Assembly | 3 | 5+2/lv | 1/lv | Payload Balancing Lv2 |
| Tension Calculus | 1 | 8 | 3 | Rapid Assembly Lv2, → Gemama Tool Durability Lv3 |
| Copper Winding | 5 | 3+1/lv | 1/lv | Root |
| Lightning Rod | 5 | 4+2/lv | 2/lv | Copper Winding Lv3 |
| Capacitor Bank | 3 | 6+3/lv | 3/lv | Lightning Rod Lv3 |
| Storm Generator | 1 | 10 | 8 | Capacitor Bank Lv2, [Tier 4] |
| Chassis Fabrication | 5 | 3+1/lv | 2/lv | Root |
| Maseki Core Calibration | 5 | 5+2/lv | 3/lv | Chassis Fabrication Lv3 |
| Golem Frame | 3 | 8+4/lv | 5/lv | Maseki Core Calibration Lv3, → Nia Basic Toxin Refinement Lv3 |
| Siege Automation | 1 | 10 | 6 | Golem Frame Lv2, → Lila Barrier Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Tension Calculus | → Gemama Tool Durability Lv3 |
| Storm Generator | [Tier 4] |
| Golem Frame | → Nia Basic Toxin Refinement Lv3 |
| Siege Automation | → Lila Barrier Lv3 |

Also required by:

| Node on other tree | Requires Bunnira node |
|---|---|
| Nia — Chemical Cascade | → Bunnira Lightning Lv3 |
| Elara — Supply Chain | → Bunnira Rapid Assembly Lv2 |
| Maou — Tyrant's Might | → Bunnira Storm Generator |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~140 SP |
| Single branch maxed (Clockwork) | ~40 SP |
| Single branch maxed (Lightning) | ~50 SP |
| Single branch maxed (Autonomous) | ~60 SP |
