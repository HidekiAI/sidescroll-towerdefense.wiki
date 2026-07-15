> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Alchemist/Nia%20-%20%E3%83%8B%E3%82%A2%20%EF%BC%88%E4%BA%BA%E9%96%93%20%E9%8C%AC%E9%87%91%E8%A1%93%E5%B8%AB%2B%E7%A7%91%E5%AD%A6%E8%80%85%20%2B%E5%8C%96%E5%AD%A6%E8%80%85%EF%BC%89.png)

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
│  │     ├─ C1: Fireball Cluster [5+3/lv SP, 3 maseki/lv] → Gemama Fire Handling Lv3
│  │     │  └─ D1: Catalyst Research [8 SP, 5 maseki] ── C1 Lv2 [Tier 3]
│  │     ├─ C2: Explosive Payload [5+3/lv SP, 3 maseki/lv]
│  │     │  └─ D2: Cluster Bombs [8 SP, 5 maseki] ── C2 Lv2 → Bunnira Gear Precision Lv3
│  │     └─ C3: Incendiary Rounds [4+2/lv SP, 2 maseki/lv]
│  │        └─ D3: Napalm [6 SP, 4 maseki] ── C3 Lv3
│  │
├─ Branch 3: Toxins (Poison & Chemical Warfare)
│  ├─ A: Basic Toxin Refinement [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Poison Smoke [4+2/lv SP, 2 maseki/lv] ── Toxin Lv3
│  │     └─ C: Neurotoxin Concentrate [6+3/lv SP, 3 maseki/lv] ── Smoke Lv3
│  │        └─ D: Chemical Cascade [10 SP, 8 maseki] ── Neuro Lv2 → Bunnira Lightning Lv3
```

### Cost Matrix

| Node | Max Lv | SP | Maseki | Effect | Prerequisites |
|---|---|---|---|---|---|
| Healing Potency | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Increases the healing power of all potions crafted in the workshop by 10% per level. Keeps frontline tanks alive through sustained barrages. At max rank, a single potion restores half a unit's HP bar. | Root |
| Splash Rejuvenation | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Potions develop a splash effect, restoring 25%/50%/75% of the main heal to adjacent allies. Best used at chokepoints where your melee units naturally cluster together. | Healing Potency Lv3 |
| Lingering Gas | 3 | 2,+1/lv (4) - L1:2; L2:1; L3:1 | 2/lv | Healing clouds linger for 2/4/6 seconds after the potion lands, damaging any enemy that walks through the area. Turns your heal zones into no-go terrain — enemies pay for every step. | Splash Rejuvenation Lv2 |
| Mass Production | 1 | 8 | — | Doubles the potion yield from every crafting batch, effectively halving the resource cost per bottle. Requires Gemama's tempered tools to handle the accelerated mold pressure. | Healing Potency Lv5, → Gemama Anvil Temper Lv1 |
| Black Powder Base | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 1/lv | Expands explosion radius by 10% per level and raises base explosive damage by 10% per level. The foundation of every offensive powder — no big bangs without it. | Root |
| Powder Amplification | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Amplifies explosive payloads with a multiplicative damage bonus: 1.5× at Lv1, 2.0× at Lv2, 2.5× at Lv3. Each point here makes every future explosive node hit disproportionately harder. | Black Powder Base Lv3 |
| C1: Fireball Cluster | 3 | 5,+3/lv (11) - L1:5; L2:3; L3:3 | 3/lv | Catapult augment: launches a spread of fireballs instead of a single stone. Gains +1 projectile per level — Lv3 fires a 3-shot burst. Devastating against tightly packed infantry waves. Gemama's forge mastery is required to cast the fireball chambers. | Powder Amplification Lv2, → Gemama Fire Handling Lv3 |
| D1: Catalyst Research | 1 | 8 | 5 | Unlocks Catalyst Shard forging — a consumable that doubles all ExP gain for the next two ascension cycles. A strategic investment for players who want to accelerate through higher Maou tiers faster. | Fireball Cluster Lv2, [Tier 3] |
| C2: Explosive Payload | 3 | 5,+3/lv (11) - L1:5; L2:3; L3:3 | 3/lv | Catapult augment: shells burst into shrapnel on impact, dealing 25%/50%/75% splash damage to surrounding enemies. Ideal for clearing clustered formations where a single-target hit would be wasteful. | Powder Amplification Lv2 |
| D2: Cluster Bombs | 1 | 8 | 5 | Explosive shells split into 3 sub-munitions mid-flight, each seeking a separate target. Turns a single shot into a mini-barrage. Precision gearing from Bunnira is needed to time the separation mechanism. | Explosive Payload Lv2, → Bunnira Gear Precision Lv3 |
| C3: Incendiary Rounds | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | 2/lv | Catapult augment: shells ignite targets, dealing fire damage over 3/5/7 seconds. The cheapest powder sub-branch with no cross-entity gates — a self-sufficient pick for players who want to invest purely in Nia's tree. | Powder Amplification Lv2 |
| D3: Napalm | 1 | 6 | 4 | Incendiary rounds leave burning pools on impact that persist for several seconds. Enemies walking through the fire take additional tick damage. Excellent for zoning choke points and slowing advancing waves. | Incendiary Rounds Lv3 |
| Basic Toxin Refinement | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 1/lv | Increases poison damage per tick by 10% per level. The entry point for chemical warfare — without this, your toxins tickle instead of melt. | Root |
| Poison Smoke | 5 | 4,+2/lv (12) - L1:4; L2:2; L3:2; L4:2; L5:2 | 2/lv | Tower augment: the tower emits a billowing poison cloud that continuously damages enemies inside. Cloud radius grows by 10% per level. The core defensive aura of Nia's kit — place it at the front line and watch HP bars drain. | Basic Toxin Refinement Lv3 |
| Neurotoxin Concentrate | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 3/lv | Poison also saps enemy movement speed by 10%/20%/30%. Turns your smoke zones into slow-fields — enemies struggle through taking double damage from extended exposure. | Poison Smoke Lv3 |
| Chemical Cascade | 1 | 10 | 8 | Poison + Lightning combo reaction: enemies that are both poisoned and shocked explode on death, dealing area damage to nearby foes. Unlocks a devastating cross-element synergy that requires Bunnira's Lightning branch to function. | Neurotoxin Concentrate Lv2, → Bunnira Lightning Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Mass Production | → Gemama Anvil Temper Lv1 |
| Fireball Cluster | → Gemama Fire Handling Lv3 |
| Cluster Bombs | → Bunnira Gear Precision Lv3 |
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
| Full tree maxed | ~180 (all sub-branches) |
| Potions branch maxed | ~40 |
| Powders (one path) maxed | ~45–55 |
| Toxins branch maxed | ~55 |
