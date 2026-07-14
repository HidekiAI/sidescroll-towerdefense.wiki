> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Maids/Seraphina%20-%20%E3%82%BB%E3%83%A9%E3%83%95%E3%82%A3%E3%83%8A%20%EF%BC%88%E4%BA%BA%E9%96%93%20%E3%83%A1%E3%82%A4%E3%83%89%E6%88%A6%E5%A3%AB%EF%BC%89.png)

## Serafina — Battle Maid (Combat Guard)

**Role:** Perimeter close-quarters combat, alarm systems, trap coordination, and workshop defense. Protects fragile support personnel from enemy incursions.

### Tree Overview

```
Root: Guard Duty (Free)
│
├─ Branch 1: Perimeter CQC (Close Quarters Combat)
│  ├─ A: Blade Proficiency [3+1/lv SP]
│  │  └─ B: Guard Radius [4+2/lv SP] ── Blade Lv3
│  │     └─ C: Intercept Protocol [5+2/lv SP] ── Radius Lv3
│  │        └─ D: Full Guard [8 SP, 3 maseki] ── Intercept Lv2 → Gemama Armor Plating Lv3
│  │
└─ Branch 2: Tactical Response (Alarms & Countermeasures)
     ├─ A: Early Warning [3+1/lv SP, 1 maseki/lv]
     │  └─ B: Rapid Response [4+2/lv SP] ── Warning Lv3
     │     └─ C: Trap Mastery [5+2/lv SP, 2 maseki/lv] ── Response Lv3
     │        └─ D: Unbreakable Perimeter [10 SP, 6 maseki] ── Trap Lv2 → Lila Fortress Core
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Blade Proficiency | 5 | 3+1/lv | — | Root |
| Guard Radius | 5 | 4+2/lv | — | Blade Proficiency Lv3 |
| Intercept Protocol | 3 | 5+2/lv | — | Guard Radius Lv3 |
| Full Guard | 1 | 8 | 3 | Intercept Protocol Lv2, → Gemama Armor Plating Lv3 |
| Early Warning | 5 | 3+1/lv | 1/lv | Root |
| Rapid Response | 5 | 4+2/lv | — | Early Warning Lv3 |
| Trap Mastery | 3 | 5+2/lv | 2/lv | Rapid Response Lv3 |
| Unbreakable Perimeter | 1 | 10 | 6 | Trap Mastery Lv2, → Lila Fortress Core |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Full Guard | → Gemama Armor Plating Lv3 |
| Unbreakable Perimeter | → Lila Fortress Core |

Also required by:

| Node on other tree | Requires Serafina node |
|---|---|
| Elara — Grand Coordination | → Serafina Guard Radius Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~90 SP |
| Single branch maxed (CQC) | ~45 SP |
| Single branch maxed (Tactical) | ~50 SP |
