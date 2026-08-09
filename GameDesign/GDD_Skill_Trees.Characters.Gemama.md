> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Blacksmith/ゲママ%20-%20%E3%82%B2%E3%83%9E%E3%83%9E%20%EF%BC%88%E3%83%89%E3%83%AF%E3%83%BC%E3%83%95%20%E9%8D%9B%E5%86%B6%E5%B1%8B%20%E3%83%96%E3%83%A9%E3%83%83%E3%82%AF%E3%82%B9%E3%83%9F%E3%82%B9%EF%BC%89.png)

## ゲママ — Dwarf Blacksmith

**Role:** Metallurgy, ballistics, and armor for all mechanical entities. Every other engineer depends on ゲママ's forge for durable components.

### Tree Overview

```
Root: Basic Forge Operation (Free)
│
├─ Branch 1: Fire Handling (Forge & Tooling)
│  ├─ A: Anvil Temper [3+1/lv SP]
│  │  └─ B: Alloy Smelting [4+2/lv SP] ── Temper Lv3
│  │     └─ C: High-Grade Fuel [5+2/lv SP, 1 魔石/lv] ── Alloy Lv2
│  │        └─ D: 魔石 Forging [8 SP, 4 魔石] ── Fuel Lv2 → Nia Basic Toxin Refinement Lv3
│  │
├─ Branch 2: Armor (Protection & Reinforcement)
│  ├─ A: Tool Durability [3+1/lv SP]
│  │  └─ B: Armor Plating [4+2/lv SP] ── Durability Lv3
│  │     ├─ C1: Diamond Socketing [6+3/lv SP, 2 魔石/lv]
│  │     │  └─ D1: Masterwork Socket [8 SP, 4 魔石] ── C1 Lv2 [Grand Blacksmith]
│  │     ├─ C2: Barding Forge [5+2/lv SP, 2 魔石/lv]
│  │     │  └─ D2: Heavy Barding [8 SP, 4 魔石] ── C2 Lv2
│  │     ├─ C3: Reactive Plating [4+2/lv SP, 1 魔石/lv]
│  │     │  └─ D3: Explosive Reactive Armor [8 SP, 4 魔石] ── C3 Lv2
│  │     └─ C4: 魔銀 Golem [8+4/lv SP, 5 魔石/lv] ── Armor Plating Lv3, 魔石 Forging
│  │
├─ Branch 3: Ballistics (Ranged Weaponry)
│  ├─ A: Ballista Frame [3+1/lv SP, 1 魔石/lv]
│  │  └─ B: Ranged Weapon Calibration [5+2/lv SP, 2 魔石/lv] ── Frame Lv3
│  │     └─ C: Explosive Tip [6+3/lv SP, 3 魔石/lv] ── Calibration Lv2 → Nia Black Powder Base Lv3
│  │        └─ D: Siege Cannon [10 SP, 6 魔石] ── Explosive Tip Lv2
```

### Cost Matrix

| Node | Max Lv | SP | 魔石 | Effect | Prerequisites |
|---|---|---|---|---|---|
| Anvil Temper | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Every level raises overall forge quality by 10% — your weapons hit harder, your armor absorbs more, and your tools break less often. The foundation skill that every other forge node builds on. | Root |
| Alloy Smelting | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Alloy strength increases by 15% per level, making armor plating and structural frames tougher. Without this, your high-end equipment has the durability of tin foil. | Anvil Temper Lv3 |
| High-Grade Fuel | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 1/lv | Forge production speed increases by 20% per level — more output per pre-wave window. Lets you gear up your entire staff before the first enemy reaches the line. | Alloy Smelting Lv2 |
| 魔石 Forging | 1 | 8 | 4 | Unlocks the ability to work 魔石 into alloys, granting autonomous units +1 extra augment slot. ニア's toxin refinement is required to stabilize the 魔石 for forging — raw 魔石 is too volatile to hammer directly. | High-Grade Fuel Lv2, → ニア Basic Toxin Refinement Lv3 |
| Tool Durability | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Tools last 15% longer per level, and workshop upgrade costs drop by 5% per level. Saves resources over the long run and is a prerequisite for every other engineer's precision work. | Root |
| Armor Plating | 5 | 4,+2/lv (12) - L1:4; L2:2; L3:2; L4:2; L5:2 | — | Armor HP increases by 10% per level and armor value by 10% per level. The universal defense upgrade — applies to towers, autonomous units, beasts, and vehicles alike. | Tool Durability Lv3 |
| C1: Diamond Socketing | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 2/lv | Cut a gem socket into armor that grants 10%/20%/30% resistances against a chosen element. Pick the element that matches the next wave type — fire for magma maps, ice for frozen maps, etc. | Armor Plating Lv3 |
| D1: Masterwork Socket | 1 | 8 | 4 | Doubles the effect of the socketed gem and allows a second gem to be installed. Only a Grand Blacksmith (Lv40) has the steady hand required for this level of precision. | Diamond Socketing Lv2, [Grand Blacksmith] |
| C2: Barding Forge | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Beast and autonomous unit armor increases by 15%/25%/40% per level. Keeps your mobile army alive when they charge into enemy fire — especially important for golems and haulers that operate outside tower coverage. | Armor Plating Lv3 |
| D2: Heavy Barding | 1 | 8 | 4 | Barded units gain 1% HP regeneration per second. Sustained healing between waves keeps your army topped up without consuming potions — a massive resource saver over a long map. | Barding Forge Lv2 |
| C3: Reactive Plating | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | 1/lv | Armor plates are rigged to explode when broken, dealing 50%/75%/100% of the unit's armor HP as area damage to nearby enemies. Turns your frontline into a minefield — they kill you, they pay. | Armor Plating Lv3 |
| D3: Explosive Reactive Armor | 1 | 8 | 4 | Reactive armor explosions also stagger nearby enemies for 2 seconds. The stagger interrupts attack animations and buys your towers extra volleys against approaching melee units. | Reactive Plating Lv2 |
| C4: 魔銀 Golem | 3 | 8,+4/lv (16) - L1:8; L2:4; L3:4 | 5/lv | Unlocks 魔銀 (mythril) golem construction — the Blacksmith's signature heavy guardian, forged from 魔銀 alloy worked with 魔石. Slow, high armor, command-grade durability; the golem body each unit of forged 魔石 can arm. | Armor Plating Lv3, 魔石 Forging |
| Ballista Frame | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | 1/lv | Tower augment: constructs a ballista tower whose base ATK scales +15% per level. The ballista is a long-ranged, single-target killer — excellent for picking off elites before they reach your line. | Root |
| Ranged Weapon Calibration | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Ballista range grows by 10% per level and reload time shrinks by 10% per level. More range means safer positioning; faster reload means more bolts downrange before the wave closes. | Ballista Frame Lv3 |
| Explosive Tip | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | 3/lv | Ballista bolts explode on impact, dealing splash damage with a radius that grows 15% per level. Turns your precision sniper tower into an area-clearing tool. ニア's black powder base is required to fill the explosive payload. | Ranged Weapon Calibration Lv2, → ニア Black Powder Base Lv3 |
| Siege Cannon | 1 | 10 | 6 | The ballista is rebuilt as a cannon: 3× damage, half the fire rate, and double the explosion radius. Massive overkill damage per shot — ideal for one-shotting elite units and boss enemies. | Explosive Tip Lv2 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| 魔石 Forging | → ニア Basic Toxin Refinement Lv3 |
| Explosive Tip | → ニア Black Powder Base Lv3 |
| Masterwork Socket | [Grand Blacksmith] |

Also required by:

| Node on other tree | Requires ゲママ node |
|---|---|
| ニア — Mass Production | → ゲママ Anvil Temper Lv1 |
| ニア — Fireball Cluster | → ゲママ Fire Handling Lv3 |
| バニラ — Tension Calculus | → ゲママ Tool Durability Lv3 |
| リラ — Fortress Core | → ゲママ Alloy Smelting Lv2 |
| セラフィナ — Full Guard | → ゲママ Armor Plating Lv3 |
| バニラ — Armored Division | → ゲママ Armor Plating Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed (all sub-branches) | ~181 |
| Fire Handling branch maxed | ~40 |
| Armor (one path) maxed | ~45–55 |
| Ballistics branch maxed | ~50 |
