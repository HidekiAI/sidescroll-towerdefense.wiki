> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Maids/Seraphina%20-%20%E3%82%BB%E3%83%A9%E3%83%95%E3%82%A3%E3%83%8A%20%EF%BC%88%E4%BA%BA%E9%96%93%20%E3%83%A1%E3%82%A4%E3%83%89%E6%88%A6%E5%A3%AB%EF%BC%89.png)

## Serafina — Battle Maid / Perimeter Guard

**Role:** Close-quarters combat, alarms, traps, and staff protection. Serafina ensures the support staff can work without interruption from rushers and infiltrators.

### Tree Overview

```
Root: Basic Combat Training (Free)
│
├─ Branch 1: Perimeter CQC (Guarding & Interception)
│  ├─ A: Guard Radius [3+1/lv SP]
│  │  └─ B: Intercept Protocol [4+2/lv SP] ── Guard Lv3
│  │     ├─ C1: Full Guard [6+3/lv SP] ── Intercept Lv2 → Gemama Armor Plating Lv3
│  │     │  └─ D1: Final Stand [10 SP] ── C1 Lv2
│  │     └─ C2: Patrol Route [4+2/lv SP] ── Intercept Lv2
│  │        └─ D2: Unbreakable Perimeter [10 SP] ── C2 Lv3 → Lila Fortress Core
│  │
├─ Branch 2: Tactical Response (Traps & Alarms)
│  ├─ A: Trap Mastery [3+1/lv SP]
│  │  └─ B: Alarm System [4+2/lv SP] ── Trap Lv3
│  │     ├─ C3: Flanking Maneuver [5+2/lv SP] ── Alarm Lv2
│  │     │  └─ D3: Pincer Attack [8 SP] ── C3 Lv2
│  │     └─ C4: Quick Reflexes [3+1/lv SP] ── Alarm Lv2
│  │        └─ D4: Rapid Response [8 SP] ── C4 Lv3
```

### Cost Matrix

| Node | Max Lv | SP | Maseki | Effect | Prerequisites |
|---|---|---|---|---|---|
| Basic Combat Training | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Serafina's ATK and DEF each increase by 10% per level. The foundation of her entire kit — without baseline stats, her intercepts and traps lack the power to stop serious threats. | Root |
| Guard Radius | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | The range at which Serafina protects nearby staff expands by 10% per level. A larger guard radius means she can cover more artisans simultaneously — essential for protecting spread-out workshop positions. | Basic Combat Training Lv3 |
| Intercept Protocol | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Once per wave, Serafina automatically stuns the first rusher that enters her guard radius for 1/1.5/2 seconds. A guaranteed stop on the first threat — buys time for your towers to retarget. | Guard Radius Lv3 |
| C1: Full Guard | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Guard radius expands to cover 100% of all staff positions on the map. While covering each staff member, Serafina takes 10%/20%/30% less damage per staff member protected. The more artisans she guards, the tankier she gets. Requires Gemama's armor plating to withstand the concentrated fire. | Intercept Protocol Lv2, → Gemama Armor Plating Lv3 |
| D1: Final Stand | 1 | 10 | — | If Serafina would take lethal damage, she instead becomes invulnerable for 5 seconds. Triggers once per map. A last-resort save that can turn a near-wipe into a recovery — your most expensive staff member refuses to die. | Full Guard Lv2 |
| C2: Patrol Route | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Guard radius follows a patrol pattern that covers 2× the total area, rotating every 8/6/4 seconds. Covers more ground than a static guard position — ideal for maps with multiple approach paths. | Intercept Protocol Lv2 |
| D2: Unbreakable Perimeter | 1 | 10 | — | Guard radius expands to the full map width for 10 seconds. All staff inside take 50% less damage during this window. Once per wave. Lila's Fortress Core absorbs the damage spikes during the invulnerability window — without it, the sudden damage surge overwhelms the barrier. | Patrol Route Lv3, → Lila Fortress Core |
| Trap Mastery | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Trap damage increases by 10% per level and trap trigger radius increases by 5% per level. Bigger, deadlier traps means more area denial with fewer resources spent. | Root |
| Alarm System | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Traps reveal stealthed enemies within 20%/30%/40% of the trap's explosion radius for 5 seconds. Counters invisible threats that would otherwise bypass your entire defense line. | Trap Mastery Lv3 |
| C3: Flanking Maneuver | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Serafina gains +20%/35%/50% ATK when attacking enemies from behind (their facing direction is away from her). Positioning matters — flanking turns her from a guard into an assassin. | Alarm System Lv2 |
| D3: Pincer Attack | 1 | 8 | — | When a trap triggers, Serafina instantly teleports to the target. Turns your traps into summon points — place a trap, and the moment something steps on it, Serafina is there to finish the job. | Flanking Maneuver Lv2 |
| C4: Quick Reflexes | 3 | 3,+1/lv (5) - L1:3; L2:1; L3:1 | — | Serafina automatically dodges the first 1/2/3 incoming attacks per wave. Free damage avoidance that keeps her alive through opening volleys and lets her focus on protecting staff instead of herself. | Alarm System Lv2 |
| D4: Rapid Response | 1 | 8 | — | When an alarm trap triggers, all staff gain +30% movement speed for 10 seconds. Gets your artisans moving to safe positions faster — especially useful when the alarm warns of a back-line breach. | Quick Reflexes Lv3 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Full Guard | → Gemama Armor Plating Lv3 |
| Unbreakable Perimeter | → Lila Fortress Core |

Also required by:

| Node on other tree | Requires Serafina node |
|---|---|
| Elara — Grand Coordination | → Serafina Guard Radius Lv3 |

### SP Budget

| Category | SP |
|---|---|
| Full tree maxed | ~100 |
| Perimeter branch maxed | ~55 |
| Tactical branch maxed | ~50 |
