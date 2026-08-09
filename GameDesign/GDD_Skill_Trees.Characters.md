```
GDD_Skill_Trees.General          ← General tree rules (gate types, SP, respec, visual states,
│                           class vs profession, Hidden Loop, cascading dependencies)
│
└─ GDD_Skill_Trees.Characters    ← THIS PAGE — index, dependency map, SP budgets
   │
   ├─ GDD_Skill_Trees.Characters.Nia        ← Per-character trees (hierarchy + cost matrix +
   ├─ GDD_Skill_Trees.Characters.Bunnira       effects + dependencies + SP breakdown)
   ├─ GDD_Skill_Trees.Characters.Gemama
   ├─ GDD_Skill_Trees.Characters.Lila
   ├─ GDD_Skill_Trees.Characters.Feemu
   ├─ GDD_Skill_Trees.Characters.Elara
   ├─ GDD_Skill_Trees.Characters.Serafina
   └─ GDD_Skill_Trees.Characters.魔王
```

**Start here** to find a character's tree page. For the general rule system (gate types, visual states, SP mechanics, respec tax, Hidden Loop, cascading dependency resolution), see [GDD_Skill_Trees.General](GDD_Skill_Trees.General).

---

## Character Tree Index

| Page | Role | Branches | SP |
|---|---|---|---|
| [ニア](GDD_Skill_Trees.Characters.Nia) | Alchemist — compounds, toxins, healing, stone golems | Potions, Powders, Toxins, Alchemical Golems | ~197 (all) |
| [バニラ](GDD_Skill_Trees.Characters.Bunnira) | Engineer — gears, electricity, mecha-golems | Clockwork, Lightning, Autonomous | ~175 (all) |
| [ゲママ](GDD_Skill_Trees.Characters.Gemama) | Blacksmith — metallurgy, ballistics, armor, 魔銀 golems | Fire Handling, Armor, Ballistics | ~181 (all) |
| [リラ](GDD_Skill_Trees.Characters.Lila) | Architect — barriers, fortifications, deployment, tree golems | Barriers, Fortifications, Deployment | ~177 (all) |
| [フィーム](GDD_Skill_Trees.Characters.Feemu) | Fairy — Angel (protect) / Devil (offense) | Angel Axis, Devil Axis | ~100/axe |
| [エララ](GDD_Skill_Trees.Characters.Elara) | Head Maid — workshop ops, coordination | Logistics, Efficiency | ~100 (all) |
| [セラフィナ](GDD_Skill_Trees.Characters.Serafina) | Battle Maid — CQC, alarms, traps | Perimeter, Tactical | ~100 (all) |
| [魔王](GDD_Skill_Trees.Characters.Maou) | Demon Lord — personal combat, calamity | 4 tier-gated (T1→T3→T5→T7) | ~200 (all) |

With 3 SP per level and most support staff capping around Level 40–50, the player cannot max every tree — they must choose which characters and which branches to prioritize.

---

## Cross-Entity Dependency Map

Nodes on one tree that require progress in another tree:

| Source Node | Requires |
|---|---|
| ニア — Mass Production | → ゲママ Anvil Temper Lv1 |
| ニア — Fireball Cluster | → ゲママ Fire Handling Lv3 |
| ニア — Cluster Bombs | → バニラ Gear Precision Lv3 |
| ニア — Chemical Cascade | → バニラ Lightning Lv3 |
| ニア — Catalyst Research | [Tier 3] |
| バニラ — Tension Calculus | → ゲママ Tool Durability Lv3 |
| バニラ — Storm Generator | [Tier 4] |
| バニラ — Tesla Field | → リラ Barrier Field Lv3 |
| バニラ — Mecha Golem Frame | → ニア Basic Toxin Refinement Lv3 |
| バニラ — Siege Automation | → リラ Barrier Lv3 |
| バニラ — Armored Division | → ゲママ Armor Plating Lv3 |
| ゲママ — 魔石 Forging | → ニア Basic Toxin Refinement Lv3 |
| ゲママ — Explosive Tip | → ニア Black Powder Base Lv3 |
| ゲママ — Masterwork Socket | [Grand Blacksmith] |
| リラ — Fortress Core | → ゲママ Alloy Smelting Lv2 |
| リラ — Grand Blueprint | [Grand Architect] |
| リラ — Village Network | → エララ Workshop Organization Lv3 |
| フィーム — Sanctuary | → リラ Barrier Field Lv3 |
| フィーム — Annihilation Aura | → ニア Chemical Cascade |
| フィーム — Total Annihilation | [Tier 5] |
| エララ — Shift Scheduling | → バニラ Rapid Assembly Lv2 |
| エララ — Grand Coordination | → セラフィナ Guard Radius Lv3 |
| セラフィナ — Full Guard | → ゲママ Armor Plating Lv3 |
| セラフィナ — Unbreakable Perimeter | → リラ Fortress Core |
| 魔王 — Tyrant's Might | → バニラ Storm Generator |

---

## SP Budget Estimates

| Character | All Nodes Maxed | Notes |
|---|---|---|
| ニア | ~197 SP | 4 branches, heavy 魔石 costs on Powders |
| バニラ | ~175 SP | 3 branches, expensive late nodes in Autonomous |
| ゲママ | ~181 SP | 3 branches, Armor sub-branches add cost, 魔銀 golem |
| リラ | ~177 SP | 3 branches, Barrier sub-branches add cost, tree golem |
| フィーム | ~100 SP | Single axis only (half tree), expensive capstones |
| エララ | ~100 SP | 2 branches, cheaper nodes |
| セラフィナ | ~100 SP | 2 branches, cheaper nodes |
| 魔王 | ~200 SP | 4 tier-gated branches, expensive capstones |

> **Golem craftsmanship canon:** golems are the umbrella for all 魔石-powered autonomous constructs (see [Terminology § Golem](Terminology)). Craftsmanship identity by specialist signature material — バニラ **mecha**, ニア **stone** (錬金術), リラ **tree**, ゲママ **魔銀** (mythril). フィーム crafts nothing — her **fairy blessing** is the final touch that gives select golems personality and will.
