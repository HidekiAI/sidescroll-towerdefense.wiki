> See [GDD_Character-Skill-Trees](GDD_Character-Skill-Trees) for the full tree index and cross-entity dependency map. See [GDD_Skill-Trees](GDD_Skill-Trees) for general system rules (SP, respec tax, visual states).

---

![](images/CharacterSheets/Blacksmith/Gemama%20-%20%E3%82%B2%E3%83%9E%E3%83%9E%20%EF%BC%88%E3%83%89%E3%83%AF%E3%83%BC%E3%83%95%20%E9%8D%9B%E5%86%B6%E5%B1%8B%20%E3%83%96%E3%83%A9%E3%83%83%E3%82%AF%E3%82%B9%E3%83%9F%E3%82%B9%EF%BC%89.png)

## Gemama — Blacksmith / Weaponsmith

**Role:** Metallurgy, ballistics, forging, and armor. Forges maseki into weapon alloys for ballista bolts, armor plating, and melee upgrades.

### Tree Overview

```
Root: Basic Metallurgy (Free)
│
├─ Branch 1: Fire Handling (Forge & Temper)
│  ├─ A: Fire Handling [3+1/lv SP]
│  │  └─ B: Anvil Temper [4+2/lv SP, 1 maseki/lv] ── Fire Lv3
│  │     └─ C: Alloy Smelting [5+2/lv SP, 2 maseki/lv] ── Anvil Lv2
│  │        └─ D: Maseki Forging [8 SP, 5 maseki] ── Alloy Lv2 → Nia Basic Toxin Refinement Lv3
│  │
├─ Branch 2: Armor & Defense
│  ├─ A: Tool Durability [3+1/lv SP]
│  │  └─ B: Armor Plating [4+2/lv SP, 1 maseki/lv] ── Tool Lv3
│  │     ├─ C: Diamond Socketing [6+3/lv SP, 2 maseki/lv] ── Armor Lv3
│  │     └─ D: Barding Forge [5+2/lv SP, 3 maseki/lv] ── Armor Lv3
│  │
├─ Branch 3: Ballistics (Siege Weapons)
│  ├─ A: Ballista Frame [3+1/lv SP, 1 maseki/lv]
│  │  └─ B: Precision Windage [4+2/lv SP, 2 maseki/lv] ── Ballista Lv3
│  │     └─ C: Explosive Tip [6+3/lv SP, 3 maseki/lv] ── Windage Lv3 → Nia Black Powder Base Lv3
│  │        └─ D: Masterwork Socket [10 SP, 6 maseki] ── Explosive Lv2 [Grand Blacksmith]
```

### Cost Matrix

| Node | Max Lv | SP Cost | Maseki | Prerequisites |
|---|---|---|---|---|
| Fire Handling | 5 | 3+1/lv | — | Root |
| Anvil Temper | 3 | 4+2/lv | 1/lv | Fire Handling Lv3 |
| Alloy Smelting | 3 | 5+2/lv | 2/lv | Anvil Temper Lv2 |
| Maseki Forging | 1 | 8 | 5 | Alloy Smelting Lv2, → Nia Basic Toxin Refinement Lv3 |
| Tool Durability | 5 | 3+1/lv | — | Root |
| Armor Plating | 5 | 4+2/lv | 1/lv | Tool Durability Lv3 |
| Diamond Socketing | 3 | 6+3/lv | 2/lv | Armor Plating Lv3 |
| Barding Forge | 3 | 5+2/lv | 3/lv | Armor Plating Lv3 |
| Ballista Frame | 5 | 3+1/lv | 1/lv | Root |
| Precision Windage | 5 | 4+2/lv | 2/lv | Ballista Frame Lv3 |
| Explosive Tip | 3 | 6+3/lv | 3/lv | Precision Windage Lv3, → Nia Black Powder Base Lv3 |
| Masterwork Socket | 1 | 10 | 6 | Explosive Tip Lv2, [Grand Blacksmith] |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Maseki Forging | → Nia Basic Toxin Refinement Lv3 |
| Explosive Tip | → Nia Black Powder Base Lv3 |
| Masterwork Socket | [Grand Blacksmith] |

Also required by:

| Node on other tree | Requires Gemama node |
|---|---|
| Nia — Mass Production | → Gemama Anvil Temper Lv1 |
| Nia — Fireball Cluster | → Gemama Fire Handling Lv3 |
| Bunnira — Tension Calculus | → Gemama Tool Durability Lv3 |
| Lila — Fortress Core | → Gemama Alloy Smelting Lv2 |
| Serafina — Full Guard | → Gemama Armor Plating Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~130 SP |
| Single branch maxed (Fire Handling) | ~40 SP |
| Single branch maxed (Armor) | ~45 SP |
| Single branch maxed (Ballistics) | ~55 SP |
