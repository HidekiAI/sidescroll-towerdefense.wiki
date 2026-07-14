> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Maids/Elara%20-%20%E3%82%A8%E3%83%A9%E3%83%A9%20%EF%BC%88%E4%BA%BA%E9%96%93%20%E3%83%A1%E3%82%A4%E3%83%89%EF%BC%89.png)

## Elara — Head Maid (Logistics)

**Role:** Workshop logistics, resource synthesis, cooldown management, and team coordination. Keeps the village operations running smoothly so the other staff can focus on crafting.

### Tree Overview

```
Root: Maid Protocol (Free)
│
├─ Branch 1: Logistics (Resource & Workshop)
│  ├─ A: Workshop Organization [3+1/lv SP]
│  │  └─ B: Resource Synthesis [4+2/lv SP, 1 maseki/lv] ── Workshop Lv3
│  │     └─ C: Cooldown Reduction [5+2/lv SP] ── Synthesis Lv3
│  │        └─ D: Supply Chain [8 SP, 3 maseki] ── Cooldown Lv2 → Bunnira Rapid Assembly Lv2
│  │
└─ Branch 2: Efficiency (Passive Boosts)
     ├─ A: Parallel Processing [3+1/lv SP]
     │  └─ B: Quality Assurance [4+2/lv SP] ── Parallel Lv3
     │     └─ C: Extended Shift [5+2/lv SP, 1 maseki/lv] ── Quality Lv2
     │        └─ D: Grand Coordination [8 SP, 4 maseki] ── Extended Lv2 → Serafina Guard Radius Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Workshop Organization | 5 | 3+1/lv | — | Root |
| Resource Synthesis | 5 | 4+2/lv | 1/lv | Workshop Organization Lv3 |
| Cooldown Reduction | 3 | 5+2/lv | — | Resource Synthesis Lv3 |
| Supply Chain | 1 | 8 | 3 | Cooldown Reduction Lv2, → Bunnira Rapid Assembly Lv2 |
| Parallel Processing | 5 | 3+1/lv | — | Root |
| Quality Assurance | 3 | 4+2/lv | — | Parallel Processing Lv3 |
| Extended Shift | 3 | 5+2/lv | 1/lv | Quality Assurance Lv2 |
| Grand Coordination | 1 | 8 | 4 | Extended Shift Lv2, → Serafina Guard Radius Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Supply Chain | → Bunnira Rapid Assembly Lv2 |
| Grand Coordination | → Serafina Guard Radius Lv3 |

Also required by:

| Node on other tree | Requires Elara node |
|---|---|
| Lila — Village Network | → Elara Workshop Organization Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~90 SP |
| Single branch maxed (Logistics) | ~45 SP |
| Single branch maxed (Efficiency) | ~40 SP |
