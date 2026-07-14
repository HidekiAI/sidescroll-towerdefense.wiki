> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Fairy-Assistant/Feemu%20-%20%E3%83%95%E3%82%A3%E3%83%BC%E3%83%A0%20%EF%BC%88%E5%A6%96%E7%B2%BE%20%E3%83%95%E3%82%A7%E3%82%A2%E3%83%AA%E3%83%BC%20%EF%BC%8B%20%E5%8F%8C%E5%AD%90%E3%81%AE%E8%89%AF%E5%BF%83%EF%BC%89.png)

## Fheem — Tiny Fairy (Dual Axis)

**Role:** Magical interface and guide. Dual-axis specialization tree — choose **Angel Axis** (protection, restoration, agility) or **Devil Axis** (offense, hexes, vulnerability). Mutually exclusive per map; respec tax applies to switch.

### Tree Overview

```
Root: Fairy Bond (Free — choose Angel or Devil)
│
├─ ANGEL AXIS (Protection & Restoration)
│  ├─ A: Protective Shielding [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Restoration Pulse [4+2/lv SP, 2 maseki/lv] ── Shield Lv3
│  │     └─ C: Agility Field [5+2/lv SP] ── Pulse Lv3
│  │        └─ D: Sanctuary [10 SP, 6 maseki] ── Agility Lv2 → Lila Barrier Field Lv3
│  │
└─ DEVIL AXIS (Offense & Hexes)
     ├─ A: Destructive Multiplier [3+1/lv SP, 1 maseki/lv]
     │  └─ B: Status Hex [4+2/lv SP, 2 maseki/lv] ── Multiplier Lv3
     │     └─ C: Vulnerability Curse [5+2/lv SP, 2 maseki/lv] ── Hex Lv3
     │        └─ D: Annihilation Aura [10 SP, 8 maseki] ── Curse Lv2 → Nia Chemical Cascade
```

### Cost Matrix

#### Angel Axis

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Protective Shielding | 5 | 3+1/lv | 1/lv | Root (Angel) |
| Restoration Pulse | 5 | 4+2/lv | 2/lv | Protective Shielding Lv3 |
| Agility Field | 3 | 5+2/lv | — | Restoration Pulse Lv3 |
| Sanctuary | 1 | 10 | 6 | Agility Field Lv2, → Lila Barrier Field Lv3 |

#### Devil Axis

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Destructive Multiplier | 5 | 3+1/lv | 1/lv | Root (Devil) |
| Status Hex | 5 | 4+2/lv | 2/lv | Destructive Multiplier Lv3 |
| Vulnerability Curse | 3 | 5+2/lv | 2/lv | Status Hex Lv3 |
| Annihilation Aura | 1 | 10 | 8 | Vulnerability Curse Lv2, → Nia Chemical Cascade |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Sanctuary | → Lila Barrier Field Lv3 |
| Annihilation Aura | → Nia Chemical Cascade |

### SP Budget

| Category | SP |
|---|---|
| Full Angel Axis maxed | ~55 SP |
| Full Devil Axis maxed | ~50 SP |
