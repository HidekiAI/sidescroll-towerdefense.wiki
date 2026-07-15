> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Maids/Elara%20-%20%E3%82%A8%E3%83%A9%E3%83%A9%20%EF%BC%88%E4%BA%BA%E9%96%93%20%E3%83%A1%E3%82%A4%E3%83%89%EF%BC%89.png)

## Elara — Head Maid / Workshop Quartermaster

**Role:** Workshop logistics, team coordination, and resource efficiency. Every other support staff works more effectively when Elara manages the supply lines.

### Tree Overview

```
Root: Workshop Organization (Free)
│
├─ Branch 1: Logistics (Supply & Coordination)
│  ├─ A: Inventory Management [3+1/lv SP]
│  │  └─ B: Supply Chain [4+2/lv SP] ── Inventory Lv3
│  │     ├─ C1: Shift Scheduling [5+2/lv SP] ── Supply Lv2 → Bunnira Rapid Assembly Lv2
│  │     │  └─ D1: Grand Coordination [10 SP] ── C1 Lv2 → Serafina Guard Radius Lv3
│  │     └─ C2: Expedited Delivery [3+1/lv SP] ── Supply Lv2
│  │        └─ D2: Overdrive Protocol [8 SP] ── C2 Lv3
│  │
├─ Branch 2: Efficiency (Speed & Resource Use)
│  ├─ A: Resource Synthesis [3+1/lv SP]
│  │  └─ B: Cooldown Reduction [4+2/lv SP] ── Synthesis Lv3
│  │     ├─ C3: Parallel Processing [5+2/lv SP] ── Cooldown Lv2
│  │     │  └─ D3: Automation Matrix [8 SP] ── C3 Lv2
│  │     └─ C4: Waste Minimization [3+1/lv SP] ── Cooldown Lv2
│  │        └─ D4: Circular Economy [8 SP] ── C4 Lv3
```

### Cost Matrix

| Node | Max Lv | SP | Maseki | Effect | Prerequisites |
|---|---|---|---|---|---|
| Workshop Organization | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | All staff production speed increases by 5% per level within the workshop. Every craftable item — potions, bolts, maseki cores, armor plates — finishes faster. The efficiency backbone of Elara's entire tree. | Root |
| Inventory Management | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Resource storage capacity increases by 20% per level. More storage means fewer trips to refill, more stockpiling between waves, and less waste from overflow. A quiet force multiplier that pays off every single wave. | Root |
| Supply Chain | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Resources automatically distribute from storage to towers within range. Range grows 20%/30%/50% per level. Automates the tedious job of manually restocking every tower — set it once and forget it. | Inventory Management Lv3 |
| C1: Shift Scheduling | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Staff work 10%/20%/30% longer before fatigue slows them down. More uptime from every artisan means more output per wave. Bunnira's rapid assembly line is required to handle the increased workflow pace. | Supply Chain Lv2, → Bunnira Rapid Assembly Lv2 |
| D1: Grand Coordination | 1 | 10 | — | While Elara is deployed, all staff active bonuses are increased by 25%. Every augment, every buff, every production bonus your staff provides gets a quarter boost. Requires Serafina's guard coverage to keep Elara safe while coordinating. | Shift Scheduling Lv2, → Serafina Guard Radius Lv3 |
| C2: Expedited Delivery | 3 | 3,+1/lv (5) - L1:3; L2:1; L3:1 | — | Resource delivery time from workshop to tower shrinks by 15%/30%/50% per level. Gets ammo and potions to the front line faster — when a tower runs dry mid-wave, every second counts. | Supply Chain Lv2 |
| D2: Overdrive Protocol | 1 | 8 | — | Activate to boost all staff speed by 50% for 20 seconds. Once per wave. A burst-mode efficiency spike for emergency resupply or last-minute preps before a boss wave. | Expedited Delivery Lv3 |
| Resource Synthesis | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Craft resource output increases by 10% per level. Every batch of materials yields more finished product — stretches your limited map resources further. | Root |
| Cooldown Reduction | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | All staff ability cooldowns are reduced by 10%/15%/20%. Abilities include everything from Nia's potion crafting to Gemama's forge cycles — faster cooldowns mean more uses per wave. | Resource Synthesis Lv3 |
| C3: Parallel Processing | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Craft 1/2/3 additional units per crafting queue simultaneously. A single queue can now produce multiple items at once — dramatically compressing the pre-wave setup time. | Cooldown Reduction Lv2 |
| D3: Automation Matrix | 1 | 8 | — | One selected tower auto-crafts its own ammunition without player intervention. Set it up once and it restocks itself indefinitely — frees you from the most tedious micro-task in the game. | Parallel Processing Lv2 |
| C4: Waste Minimization | 3 | 3,+1/lv (5) - L1:3; L2:1; L3:1 | — | Resource waste reduced by 10%/20%/30% — unused materials are returned after crafting instead of lost. Every percentage point of waste reduction is pure resource efficiency. | Cooldown Reduction Lv2 |
| D4: Circular Economy | 1 | 8 | — | 25% of all resources spent during a wave return to the pool after the wave ends. A permanent resource rebate that compounds over multiple waves — the longer the map, the more this pays off. | Waste Minimization Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Shift Scheduling | → Bunnira Rapid Assembly Lv2 |
| Grand Coordination | → Serafina Guard Radius Lv3 |

Also required by:

| Node on other tree | Requires Elara node |
|---|---|
| Lila — Village Network | → Elara Workshop Organization Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~100 |
| Logistics branch maxed | ~55 |
| Efficiency branch maxed | ~50 |
