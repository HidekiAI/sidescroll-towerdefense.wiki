> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states) and [GDD_Skill-Trees#maou-class-ascension--lineage-evolution-system](GDD_Skill-Trees) for ascension mechanics.

---

## Maou — Demon Lord (Player Character)

The Maou's tree is unique: branches are gated by **ascension tier** rather than SP alone. Each tier branch unlocks when the Maou reaches that tier. The tree reflects personal combat power and demon lineage, not workshop/tower augments.

### Tree Overview

```
Root: Demon Heart (Free)
│
├─ [Tier 1] Demon Combat
│  ├─ A: Claw Strike [3+1/lv SP]
│  │  └─ B: Dark Pulse [4+2/lv SP, 1 maseki/lv] ── Claw Lv3
│  │     └─ C: Demon Resilience [3+1/lv SP] ── Dark Pulse Lv2
│  │        └─ D: Shadow Step [5+2/lv SP] ── Resilience Lv3
│  │
├─ [Tier 3] Daemon Magic  ← requires 上位悪魔グレーターデーモン
│  ├─ A: Hellfire [5+2/lv SP, 2 maseki/lv] ── Dark Pulse Lv5
│  │  └─ B: Frostbite [5+2/lv SP, 2 maseki/lv] ── Hellfire Lv3
│  │     └─ C: Arcane Surge [6+3/lv SP, 3 maseki/lv] ── Frostbite Lv3
│  │        └─ D: Demon Wings [10 SP, 5 maseki] ── Surge Lv2
│  │
├─ [Tier 5] Overlord Authority  ← requires 上位魔将アークデーモン
│  ├─ A: Domination Aura [6+3/lv SP, 3 maseki/lv]
│  │  ├─ B: Command Voice [8+4/lv SP] ── Domination Lv3
│  │  └─ C: ExP Conduit [5+2/lv SP] ── Domination Lv3
│  │     └─ D: Tyrant's Might [12 SP, 8 maseki] ── Voice Lv2 → Bunnira Storm Generator
│  │
└─ [Tier 7] Calamity Form  ← requires 魔神マジン
     ├─ A: Calamity Aura [8+4/lv SP, 5 maseki/lv]
     │  ├─ B: Void Step [10+5/lv SP, 4 maseki/lv] ── Aura Lv3
     │  └─ C: Soul Harvest [6+3/lv SP] ── Aura Lv3
     │     └─ D: Calamity Form [15 SP, 12 maseki] ── Void Lv2, Harvest Lv3
```

### Cost Matrix

#### Tier 1 — Demon Combat

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Claw Strike | 5 | 3+1/lv | — | Root |
| Dark Pulse | 5 | 4+2/lv | 1/lv | Claw Strike Lv3 |
| Demon Resilience | 5 | 3+1/lv | — | Dark Pulse Lv2 |
| Shadow Step | 3 | 5+2/lv | — | Demon Resilience Lv3 |

#### Tier 3 — Daemon Magic

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Hellfire | 5 | 5+2/lv | 2/lv | Dark Pulse Lv5, [Tier 3] |
| Frostbite | 5 | 5+2/lv | 2/lv | Hellfire Lv3 |
| Arcane Surge | 3 | 6+3/lv | 3/lv | Frostbite Lv3 |
| Demon Wings | 1 | 10 | 5 | Arcane Surge Lv2 |

#### Tier 5 — Overlord Authority

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Domination Aura | 5 | 6+3/lv | 3/lv | [Tier 5] |
| Command Voice | 3 | 8+4/lv | — | Domination Aura Lv3 |
| ExP Conduit | 5 | 5+2/lv | — | Domination Aura Lv3 |
| Tyrant's Might | 1 | 12 | 8 | Command Voice Lv2, → Bunnira Storm Generator |

#### Tier 7 — Calamity Form

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Calamity Aura | 5 | 8+4/lv | 5/lv | [Tier 7] |
| Void Step | 3 | 10+5/lv | 4/lv | Calamity Aura Lv3 |
| Soul Harvest | 5 | 6+3/lv | — | Calamity Aura Lv3 |
| Calamity Form | 1 | 15 | 12 | Void Step Lv2, Soul Harvest Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Tyrant's Might | → Bunnira Storm Generator |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~200 SP |
| Tier 1 (Demon Combat) maxed | ~50 SP |
| Tier 3 (Daemon Magic) maxed | ~55 SP |
| Tier 5 (Overlord Authority) maxed | ~60 SP |
| Tier 7 (Calamity Form) maxed | ~70 SP |
