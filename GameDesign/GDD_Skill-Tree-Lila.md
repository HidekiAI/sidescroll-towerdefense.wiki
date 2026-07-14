> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Architect/Lira%20-%20%E3%83%AA%E3%83%A9%20%EF%BC%88%E3%82%A8%E3%83%AD%E3%83%95%20%E5%BB%BA%E7%AF%89%E8%80%85%20%E3%82%A2%E3%83%BC%E3%82%AD%E3%83%86%E3%82%AF%E3%83%88%EF%BC%89.png)

## Lila — Forest Architect

**Role:** Structural reinforcement, shielding, and deployment logistics. Infuses maseki into blueprints and mortar for barriers, tower reinforcement, and emergency blueprints.

### Tree Overview

```
Root: Basic Blueprinting (Free)
│
├─ Branch 1: Barriers (Defensive Shielding)
│  ├─ A: Structural Reinforcement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Barrier Field [4+2/lv SP, 2 maseki/lv] ── Structure Lv3
│  │     └─ C: Reflective Ward [6+3/lv SP, 3 maseki/lv] ── Barrier Lv3
│  │        └─ D: Fortress Core [10 SP, 8 maseki] ── Ward Lv2 → Gemama Alloy Smelting Lv2
│  │
├─ Branch 2: Fortifications (Structural Upgrades)
│  ├─ A: Mortar Reinforcement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Slot Allocation [5+2/lv SP] ── Mortar Lv3
│  │     └─ C: Maseki Infusion [5+2/lv SP, 3 maseki/lv] ── Slot Lv2
│  │        └─ D: Grand Blueprint [10 SP, 6 maseki] ── Infusion Lv3 [Grand Architect]
│  │
├─ Branch 3: Deployment (Logistics & Speed)
│  ├─ A: Assembly Efficiency [3+1/lv SP]
│  │  └─ B: Resource Allocation [4+2/lv SP] ── Assembly Lv3
│  │     └─ C: Emergency Dispatch [5+2/lv SP, 2 maseki/lv] ── Resource Lv2
│  │        └─ D: Village Network [8 SP, 4 maseki] ── Dispatch Lv2 → Elara Workshop Organization Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Structural Reinforcement | 5 | 3+1/lv | 1/lv | Root |
| Barrier Field | 5 | 4+2/lv | 2/lv | Structural Reinforcement Lv3 |
| Reflective Ward | 3 | 6+3/lv | 3/lv | Barrier Field Lv3 |
| Fortress Core | 1 | 10 | 8 | Reflective Ward Lv2, → Gemama Alloy Smelting Lv2 |
| Mortar Reinforcement | 5 | 3+1/lv | 1/lv | Root |
| Slot Allocation | 3 | 5+2/lv | — | Mortar Reinforcement Lv3 |
| Maseki Infusion | 5 | 5+2/lv | 3/lv | Slot Allocation Lv2 |
| Grand Blueprint | 1 | 10 | 6 | Maseki Infusion Lv3, [Grand Architect] |
| Assembly Efficiency | 5 | 3+1/lv | — | Root |
| Resource Allocation | 3 | 4+2/lv | — | Assembly Efficiency Lv3 |
| Emergency Dispatch | 3 | 5+2/lv | 2/lv | Resource Allocation Lv2 |
| Village Network | 1 | 8 | 4 | Emergency Dispatch Lv2, → Elara Workshop Organization Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Fortress Core | → Gemama Alloy Smelting Lv2 |
| Grand Blueprint | [Grand Architect] |
| Village Network | → Elara Workshop Organization Lv3 |

Also required by:

| Node on other tree | Requires Lila node |
|---|---|
| Bunnira — Siege Automation | → Lila Barrier Lv3 |
| Fheem — Sanctuary | → Lila Barrier Field Lv3 |
| Serafina — Unbreakable Perimeter | → Lila Fortress Core |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~130 SP |
| Single branch maxed (Barriers) | ~50 SP |
| Single branch maxed (Fortifications) | ~50 SP |
| Single branch maxed (Deployment) | ~35 SP |
