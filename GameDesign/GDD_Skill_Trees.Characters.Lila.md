> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Architect/Lira%20-%20%E3%83%AA%E3%83%A9%20%EF%BC%88%E3%82%A8%E3%83%AD%E3%83%95%20%E5%BB%BA%E7%AF%89%E8%80%85%20%E3%82%A2%E3%83%BC%E3%82%AD%E3%83%86%E3%82%AF%E3%83%88%EF%BC%89.png)

## リラ — Elf Architect

**Role:** Barriers, fortifications, deployment logistics, and living-wood constructs. Designs the physical defense network — tower placement, barrier fields, the fortress core, and tree golems.

### Tree Overview

```
Root: Basic Surveying (Free)
│
├─ Branch 1: Barriers (Defense Fields & Wards)
│  ├─ A: Structural Reinforcement [3+1/lv SP]
│  │  └─ B: Barrier Field [4+2/lv SP] ── Reinforcement Lv3
│  │     ├─ C1: Reflective Ward [5+2/lv SP, 2 魔石/lv]
│  │     │  └─ D1: Fortress Core [10 SP, 6 魔石] ── Ward Lv2 → Gemama Alloy Smelting Lv2
│  │     ├─ C2: Energy Siphon [4+2/lv SP, 1 魔石/lv]
│  │     │  └─ D2: Mana Battery [8 SP, 4 魔石] ── Siphon Lv2
│  │     └─ C3: Reinforced Membrane [3+1/lv SP, 1 魔石/lv]
│  │        └─ D3: Self-Repair [6 SP, 3 魔石] ── Membrane Lv3
│  │
├─ Branch 2: Fortifications (Structures & Upgrades)
│  ├─ A: Construction Mastery [3+1/lv SP]
│  │  └─ B: Tower Frame [4+2/lv SP, 1 魔石/lv] ── Mastery Lv3
│  │     ├─ C1: Bulkhead Reinforcement [5+2/lv SP, 2 魔石/lv]
│  │     │  └─ D1: Grand Blueprint [10 SP, 6 魔石] ── Bulkhead Lv2 [Grand Architect]
│  │     ├─ C2: Quick Assembly [3+1/lv SP]
│  │     │  └─ D2: Village Network [8 SP, 4 魔石] ── Quick Lv3 → Elara Workshop Organization Lv3
│  │     └─ C3: Tree Golem [6+3/lv SP, 2 魔石/lv] ── Tower Frame Lv2
│  │
├─ Branch 3: Deployment (Unit Placement & Routing)
│  ├─ A: Strategic Positioning [3+1/lv SP]
│  │  └─ B: Deployment Algorithm [5+2/lv SP] ── Positioning Lv3
│  │     └─ C: Rally Point [4+2/lv SP] ── Algorithm Lv2
│  │        └─ D: Emergency Redeploy [8 SP] ── Rally Lv3
```

### Cost Matrix

| Node | Max Lv | SP | 魔石 | Effect | Prerequisites |
|---|---|---|---|---|---|
| Structural Reinforcement | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | All structure HP increases by 10% per level. Walls, towers, barriers — everything you build lives longer. The bedrock of every defense grid. | Root |
| Barrier Field | 5 | 4,+2/lv (12) - L1:4; L2:2; L3:2; L4:2; L5:2 | — | Tower augment: the tower projects a barrier that absorbs 10% of incoming damage per level. Every point of barrier HP is damage your towers don't take — essential for keeping expensive siege towers alive through heavy fire. | Structural Reinforcement Lv3 |
| C1: Reflective Ward | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | The barrier reflects 20%/35%/50% of absorbed damage back at the attacker. Turns defense into offense — enemies that focus your barrier take their own damage back. Excellent against slow, hard-hitting elites. | Barrier Field Lv3 |
| D1: Fortress Core | 1 | 10 | 6 | A central structure that extends its barrier field to all towers in range, with an extra 30% damage absorption. One core can shield your entire defensive line. ゲママ's alloys are required for the core's structural frame. | Reflective Ward Lv2, → ゲママ Alloy Smelting Lv2 |
| C2: Energy Siphon | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | 1/lv | The barrier absorbs mana from incoming attacks, granting 1/2/3 SP-equivalent per wave. A passive income of skill points — over a long map this can fund an extra node or two. | Barrier Field Lv3 |
| D2: Mana Battery | 1 | 8 | 4 | Siphoned energy stores as 魔石 charge (max 10). Once per wave, you can spend the stored charge to power one 魔石 ability without consuming from your pool. Excellent for 魔石-hungry builds. | Energy Siphon Lv2 |
| C3: Reinforced Membrane | 3 | 3,+1/lv (5) - L1:3; L2:1; L3:1 | 1/lv | Barrier HP increases by 30%/60%/100% per level. No special effects, no frills — just a thicker wall. The cheapest 魔石 cost in the barriers branch, ideal for budget builds that need raw durability. | Barrier Field Lv3 |
| D3: Self-Repair | 1 | 6 | 3 | When the barrier has taken no damage for 5 seconds, it regenerates 5% of its max HP per second. Keeps your barrier healthy between waves without spending resources on repairs. | Reinforced Membrane Lv3 |
| Construction Mastery | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Tower build cost drops by 10% per level and build speed increases by 10% per level. A must-have for early-game economy — cheaper towers means more towers, faster. | Root |
| Tower Frame | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | 1/lv | Tower base HP grows by 20% per level, and each level adds support for one additional augment. Augments are what make towers special — more slots = more flexibility. | Construction Mastery Lv3 |
| C1: Bulkhead Reinforcement | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Tower armor increases by 15%/25%/40% per level. Raw defense for structures that sit in the front line and take the heaviest punishment — your ballistas and catapults will thank you. | Tower Frame Lv2 |
| D1: Grand Blueprint | 1 | 10 | 6 | Towers can equip 2 augments simultaneously instead of 1. This doubles the per-tower value and is the single most powerful upgrade in リラ's tree. Only a Grand Architect (Lv40) can design dual-augment blueprints. | Bulkhead Reinforcement Lv2, [Grand Architect] |
| C2: Quick Assembly | 3 | 3,+1/lv (5) - L1:3; L2:1; L3:1 | — | Structure deploy time shrinks by 15%/30%/50% per level. When the wave counter is ticking and you need a tower up NOW, this is the node that lets you build faster than the enemy advances. | Tower Frame Lv2 |
| D2: Village Network | 1 | 8 | 4 | Towers share ammunition and resources — a fully stocked tower automatically supplies adjacent towers. Creates supply chains that keep your entire line firing without individual restocking. エララ's workshop organization makes the logistics viable. | Quick Assembly Lv3, → エララ Workshop Organization Lv3 |
| C3: Tree Golem | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 2/lv | Unlocks tree-golem construction — the Architect's signature line. Living-wood constructs grown from the village's great tree and animated by 魔石-infused sap; the upscaled guardian form of リラ's tree-stump drones. | Tower Frame Lv2 |
| Strategic Positioning | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Tower placement radius expands by 10% per level, unlocking more tactical positions. Some of the best spots — cliffs, narrows, chokepoint edges — are locked behind higher placement range. | Root |
| Deployment Algorithm | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Towers auto-deploy in an optimal rotation pattern, increasing overall efficiency by 15%/25%/40%. Less time spent manually positioning means more time managing the rest of your defense. | Strategic Positioning Lv3 |
| Rally Point | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Mobile units gain a +10%/20%/30% speed boost when near their designated rally tower. Keeps your roaming army from drifting out of position when the next wave hits. | Deployment Algorithm Lv2 |
| Emergency Redeploy | 1 | 8 | — | Once per 3 waves, instantly un-place and re-place one tower during an active wave. A panic button for when you placed a tower in a bad spot or need to adapt mid-wave. | Rally Point Lv3 |

### The Grand Architect Title

Grand Blueprint is gated behind the [Grand Architect] rank (see [General Rules](GDD_Skill_Trees.General) — Title Milestones, requires Lv40). This is the only way to equip two augments on a single tower, dramatically increasing per-tower value at the cost of heavy investment in リラ's progression. Without it, each tower is limited to one augment, forcing the player to build more towers instead.

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Fortress Core | → ゲママ Alloy Smelting Lv2 |
| Grand Blueprint | [Grand Architect] |
| Village Network | → エララ Workshop Organization Lv3 |

Also required by:

| Node on other tree | Requires リラ node |
|---|---|
| フィーム — Sanctuary | → リラ Barrier Field Lv3 |
| セラフィナ — Unbreakable Perimeter | → リラ Fortress Core |
| バニラ — Tesla Field | → リラ Barrier Field Lv3 |
| バニラ — Siege Automation | → リラ Barrier Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed (all sub-branches) | ~177 |
| Barriers (one path) maxed | ~40–60 |
| Fortifications (one path) maxed | ~40–50 |
| Deployment branch maxed | ~40 |
