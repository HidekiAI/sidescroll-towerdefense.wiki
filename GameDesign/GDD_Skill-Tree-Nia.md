> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Alchemist/Nia%20-%20%E3%83%8B%E3%82%A2%20%EF%BC%88%E4%BA%BA%E9%96%93%20%E9%8C%AC%E9%87%91%E8%A1%93%E5%B8%AB%2B%E7%A7%91%E5%AD%A6%E8%80%85%20%2B%E5%8C%96%E5%AD%A6%E8%80%85%EF%BC%89.png)

## Nia — Human Alchemist / Chemist

**Role:** Compounds, toxins, healing, and explosives. Refines maseki into reactive compounds for poison smoke, chemical weapons, and healing tonics.

### Tree Overview

```
Root: Basic Alchemy Extraction (Free)
│
├─ Branch 1: Potions (Healing & Restoration)
│  ├─ A: Healing Potency [3+1/lv SP]
│  │  └─ B: Splash Rejuvenation [5+2/lv SP] ── Heal Lv3
│  │     ├─ B1: Lingering Gas [2+1/lv SP, 2 maseki/lv] ── Splash Lv2
│  │     └─ C: Mass Production [8 SP] ── Heal Lv5 → Gemama Anvil Temper Lv1
│  │
├─ Branch 2: Powders (Explosives & Offense)
│  ├─ A: Black Powder Base [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Powder Amplification [5+2/lv SP, 2 maseki/lv] ── Powder Lv3
│  │     └─ C: Fireball Cluster [5+3/lv SP, 3 maseki/lv] ── Amplification Lv2 → Gemama Fire Handling Lv3
│  │        └─ D: Catalyst Research [8 SP, 5 maseki] ── Fireball Lv2 [Tier 3]
│  │
├─ Branch 3: Toxins (Poison & Chemical Warfare)
│  ├─ A: Basic Toxin Refinement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Poison Smoke [4+2/lv SP, 2 maseki/lv] ── Toxin Lv3
│  │     └─ C: Neurotoxin Concentrate [6+3/lv SP, 3 maseki/lv] ── Smoke Lv3
│  │        └─ D: Chemical Cascade [10 SP, 8 maseki] ── Neurotoxin Lv2 → Bunnira Lightning Lv3
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Healing Potency | 5 | 3+1/lv | — | Root |
| Splash Rejuvenation | 3 | 5+2/lv | — | Healing Potency Lv3 |
| Lingering Gas | 3 | 2+1/lv | 2/lv | Splash Rejuvenation Lv2 |
| Mass Production | 1 | 8 | — | Healing Potency Lv5, → Gemama Anvil Temper Lv1 |
| Black Powder Base | 5 | 3+1/lv | 1/lv | Root |
| Powder Amplification | 3 | 5+2/lv | 2/lv | Black Powder Base Lv3 |
| Fireball Cluster | 3 | 5+3/lv | 3/lv | Powder Amplification Lv2, → Gemama Fire Handling Lv3 |
| Catalyst Research | 1 | 8 | 5 | Fireball Cluster Lv2, [Tier 3] |
| Basic Toxin Refinement | 5 | 3+1/lv | 1/lv | Root |
| Poison Smoke | 5 | 4+2/lv | 2/lv | Basic Toxin Refinement Lv3 |
| Neurotoxin Concentrate | 3 | 6+3/lv | 3/lv | Poison Smoke Lv3 |
| Chemical Cascade | 1 | 10 | 8 | Neurotoxin Concentrate Lv2, → Bunnira Lightning Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Mass Production | → Gemama Anvil Temper Lv1 |
| Fireball Cluster | → Gemama Fire Handling Lv3 |
| Chemical Cascade | → Bunnira Lightning Lv3 |
| Catalyst Research | [Tier 3] |

Also required by:

| Node on other tree | Requires Nia node |
|---|---|
| Gemama — Maseki Forging | → Nia Basic Toxin Refinement Lv3 |
| Gemama — Explosive Tip | → Nia Black Powder Base Lv3 |
| Bunnira — Golem Frame | → Nia Basic Toxin Refinement Lv3 |
| Fheem — Annihilation Aura | → Nia Chemical Cascade |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~150 SP |
| Single branch maxed (Potions) | ~40 SP |
| Single branch maxed (Powders) | ~45 SP |
| Single branch maxed (Toxins) | ~55 SP |
