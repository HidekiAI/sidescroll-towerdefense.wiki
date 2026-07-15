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
   ├─ GDD_Skill_Trees.Characters.Fheem
   ├─ GDD_Skill_Trees.Characters.Elara
   ├─ GDD_Skill_Trees.Characters.Serafina
   └─ GDD_Skill_Trees.Characters.Maou
```

**Start here** to find a character's tree page. For the general rule system (gate types, visual states, SP mechanics, respec tax, Hidden Loop, cascading dependency resolution), see [GDD_Skill_Trees.General](GDD_Skill_Trees.General).

---

## Character Tree Index

| Page | Role | Branches | SP |
|---|---|---|---|
| [Nia](GDD_Skill_Trees.Characters.Nia) | Alchemist — compounds, toxins, healing | Potions, Powders, Toxins | ~180 (all) |
| [Bunnira](GDD_Skill_Trees.Characters.Bunnira) | Engineer — gears, electricity, golems | Clockwork, Lightning, Autonomous | ~175 (all) |
| [Gemama](GDD_Skill_Trees.Characters.Gemama) | Blacksmith — metallurgy, ballistics, armor | Fire Handling, Armor, Ballistics | ~165 (all) |
| [Lila](GDD_Skill_Trees.Characters.Lila) | Architect — barriers, fortifications, deployment | Barriers, Fortifications, Deployment | ~165 (all) |
| [Fheem](GDD_Skill_Trees.Characters.Fheem) | Fairy — Angel (protect) / Devil (offense) | Angel Axis, Devil Axis | ~100/axe |
| [Elara](GDD_Skill_Trees.Characters.Elara) | Head Maid — workshop ops, coordination | Logistics, Efficiency | ~100 (all) |
| [Serafina](GDD_Skill_Trees.Characters.Serafina) | Battle Maid — CQC, alarms, traps | Perimeter, Tactical | ~100 (all) |
| [Maou](GDD_Skill_Trees.Characters.Maou) | Demon Lord — personal combat, calamity | 4 tier-gated (T1→T3→T5→T7) | ~200 (all) |

With 3 SP per level and most support staff capping around Level 40–50, the player cannot max every tree — they must choose which characters and which branches to prioritize.

---

## Cross-Entity Dependency Map

Nodes on one tree that require progress in another tree:

| Source Node | Requires |
|---|---|
| Nia — Mass Production | → Gemama Anvil Temper Lv1 |
| Nia — Fireball Cluster | → Gemama Fire Handling Lv3 |
| Nia — Cluster Bombs | → Bunnira Gear Precision Lv3 |
| Nia — Chemical Cascade | → Bunnira Lightning Lv3 |
| Nia — Catalyst Research | [Tier 3] |
| Bunnira — Tension Calculus | → Gemama Tool Durability Lv3 |
| Bunnira — Storm Generator | [Tier 4] |
| Bunnira — Tesla Field | → Lila Barrier Field Lv3 |
| Bunnira — Golem Frame | → Nia Basic Toxin Refinement Lv3 |
| Bunnira — Siege Automation | → Lila Barrier Lv3 |
| Bunnira — Armored Division | → Gemama Armor Plating Lv3 |
| Gemama — Maseki Forging | → Nia Basic Toxin Refinement Lv3 |
| Gemama — Explosive Tip | → Nia Black Powder Base Lv3 |
| Gemama — Masterwork Socket | [Grand Blacksmith] |
| Lila — Fortress Core | → Gemama Alloy Smelting Lv2 |
| Lila — Grand Blueprint | [Grand Architect] |
| Lila — Village Network | → Elara Workshop Organization Lv3 |
| Fheem — Sanctuary | → Lila Barrier Field Lv3 |
| Fheem — Annihilation Aura | → Nia Chemical Cascade |
| Fheem — Total Annihilation | [Tier 5] |
| Elara — Shift Scheduling | → Bunnira Rapid Assembly Lv2 |
| Elara — Grand Coordination | → Serafina Guard Radius Lv3 |
| Serafina — Full Guard | → Gemama Armor Plating Lv3 |
| Serafina — Unbreakable Perimeter | → Lila Fortress Core |
| Maou — Tyrant's Might | → Bunnira Storm Generator |

---

## SP Budget Estimates

| Character | All Nodes Maxed | Notes |
|---|---|---|
| Nia | ~180 SP | 3 branches, heavy maseki costs on Powders |
| Bunnira | ~175 SP | 3 branches, expensive late nodes in Autonomous |
| Gemama | ~165 SP | 3 branches, Armor sub-branches add cost |
| Lila | ~165 SP | 3 branches, Barrier sub-branches add cost |
| Fheem | ~100 SP | Single axis only (half tree), expensive capstones |
| Elara | ~100 SP | 2 branches, cheaper nodes |
| Serafina | ~100 SP | 2 branches, cheaper nodes |
| Maou | ~200 SP | 4 tier-gated branches, expensive capstones |
