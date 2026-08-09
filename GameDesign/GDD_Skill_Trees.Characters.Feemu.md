> See [General Rules](GDD_Skill_Trees.General) for general tree rules (non-exclusive sub-branches, SP, respec, visual states). See [Character Index](GDD_Skill_Trees.Characters) for the full tree index and cross-entity dependency map.

---

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/CharacterSheets/Fairy-Assistant/フィーム%20-%20%E3%83%95%E3%82%A3%E3%83%BC%E3%83%A0%20%EF%BC%88%E5%A6%96%E7%B2%BE%20%E3%83%95%E3%82%A7%E3%82%A2%E3%83%AA%E3%83%BC%20%EF%BC%8B%20%E5%8F%8C%E5%AD%90%E3%81%AE%E8%89%AF%E5%BF%83%EF%BC%89.png)

## フィーム — Fairy Mage

**Role:** Dual-axis tree chosen at root per map — Angel (protection) or Devil (offense). The other axis is permanently locked for that map. SP is shared across the chosen axis only.

**Golem blessing:** フィーム does not craft golems — she is the **final touch**. Her blessing gives a *special* bot or drone personality and will, turning a mindless robot-machine into a life-like companion ([Fairy blessing](Terminology#fairy-blessing)). Only special/companion golems are blessed.

### Tree Overview

```
Root: Fairy Magic (Free)
│
├─ Angel Axis (Mutually exclusive with Devil)
│  ├─ Branch A: Protective Shielding [3+1/lv SP]
│  │  ├─ C1: Restoration Pulse [4+2/lv SP] ── Shield Lv3
│  │  │  └─ D1: Mass Rejuvenation [8 SP] ── Pulse Lv2
│  │  └─ C2: Aegis Field [5+2/lv SP] ── Shield Lv3
│  │     └─ D2: Sanctuary [10 SP] ── Aegis Lv2 → Lila Barrier Field Lv3
│  │
│  └─ Branch B: Sacred Ground [3+1/lv SP]
│     ├─ C3: Holy Ward [4+2/lv SP] ── Ground Lv3
│     │  └─ D3: Consecration [8 SP] ── Ward Lv2
│     └─ C4: Purification [5+2/lv SP] ── Ground Lv3
│        └─ D4: Divine Barrier [8 SP] ── Purify Lv2
│
└─ Devil Axis (Mutually exclusive with Angel)
   ├─ Branch C: Dark Influence [3+1/lv SP]
   │  ├─ C5: Status Hex [4+2/lv SP] ── Influence Lv3
   │  │  ├─ D5: Vulnerability Curse [6+3/lv SP] ── Hex Lv2
   │  │  └─ D6: Paralytic Hex [6+3/lv SP] ── Hex Lv2
   │  └─ C6: Soul Harvest [5+2/lv SP] ── Influence Lv3
   │     └─ D7: Drain Aura [10 SP] ── Harvest Lv2
   │
   └─ Branch D: Shadow Weave [3+1/lv SP]
      ├─ C7: Night Shroud [4+2/lv SP] ── Weave Lv3
      │  └─ D8: Extended Night [8 SP] ── Shroud Lv2
      └─ C8: Annihilation Aura [10 SP] ── Weave Lv3 → Nia Chemical Cascade
         └─ D9: Total Annihilation [12 SP] ── Aura Lv2 [Tier 5]
```

### Cost Matrix

#### Angel Axis

| Node | Max Lv | SP | 魔石 | Effect | Prerequisites |
|---|---|---|---|---|---|
| Protective Shielding | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Allies within フィーム's aura take 5% less damage per level of this node. Every point of damage reduction compounds across your entire defensive line — the earlier you invest, the more your towers survive heavy waves. | Angel Root |
| C1: Restoration Pulse | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Heals allies in the aura for 5%/8%/12% of their max HP every 5 seconds. Sustained healing that keeps your frontline topped up through prolonged engagements. Complements potions but doesn't replace them. | Protective Shielding Lv3 |
| D1: Mass Rejuvenation | 1 | 8 | — | Restoration Pulse expands from single-target to hitting every ally in the aura simultaneously. Turns フィーム into a walking regeneration zone — your entire army heals together. | Restoration Pulse Lv2 |
| C2: Aegis Field | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | At the start of each wave, all allies in the aura gain a shield equal to 10%/15%/20% of their max HP. Shields absorb the first wave of damage before any health is lost — excellent against opening barrage attacks. | Protective Shielding Lv3 |
| D2: Sanctuary | 1 | 10 | — | Activate to reduce all incoming damage by 50% for 10 seconds. Once per wave cooldown. A panic ult that can save your entire defense from a devastating push. Requires リラ's barrier field knowledge to anchor the sanctuary's dimensional boundaries. | Aegis Field Lv2, → リラ Barrier Field Lv3 |
| Sacred Ground | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Allies standing on sacred ground regenerate 2% of their max HP per second per level. Sacred ground is created under フィーム's position — she becomes a mobile heal zone that follows her movements. | Angel Root |
| C3: Holy Ward | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Sacred ground also reduces magic damage taken by 10%/20%/30%. Essential against caster-heavy waves where physical shields aren't enough. | Sacred Ground Lv3 |
| D3: Consecration | 1 | 8 | — | Sacred ground persists for 30 seconds after フィーム moves away, allowing her to bless a position and leave it protected. Consecrates the area, making it hostile to demonic enemies. | Holy Ward Lv2 |
| C4: Purification | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Allies entering sacred ground are cleansed of poison, curse, and other debuffs. Turns your heal zone into a detox station — essential against status-effect-heavy enemies. | Sacred Ground Lv3 |
| D4: Divine Barrier | 1 | 8 | — | After being cleansed, allies gain 3 seconds of debuff immunity. Prevents re-infection from lingering area effects and gives your units a clean window to push forward. | Purification Lv2 |

#### Devil Axis

| Node | Max Lv | SP | 魔石 | Effect | Prerequisites |
|---|---|---|---|---|---|
| Dark Influence | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Enemies within フィーム's aura take 5% more damage per level. The baseline amplifier for the entire Devil axis — without this, your curses and hexes lack the teeth to finish waves efficiently. | Devil Root |
| C5: Status Hex | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Curses enemies in the aura, reducing all resistances by 5%/10%/15%. Resistance reduction makes every other damage source hit harder — your towers, ニア's poisons, バニラ's lightning — all benefit. | Dark Influence Lv3 |
| D5: Vulnerability Curse | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Cursed enemies take 10%/20%/30% increased damage from all sources. The ultimate force amplifier — every point of damage your defense deals is multiplied. Combine with Annihilation Aura for devastating synergy. | Status Hex Lv2 |
| D6: Paralytic Hex | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Cursed enemies have a 10%/20%/30% chance per attack to freeze in place for 1 second. RNG-based lockdown that can halt entire waves if luck is on your side. Excellent against fast rushers. | Status Hex Lv2 |
| C6: Soul Harvest | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Enemies killed in the aura drop soul orbs that restore 2%/3%/5% SP per wave. A trickle of extra skill points that adds up over long campaigns — your enemies fund your next upgrade. | Dark Influence Lv3 |
| D7: Drain Aura | 1 | 10 | — | The aura continuously drains 1% of each enemy's max HP per second, healing フィーム for 50% of the damage dealt. Turns フィーム into a self-sustaining damage-over-time engine — as long as enemies are near, she doesn't die. | Soul Harvest Lv2 |
| Shadow Weave | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Aura radius expands by 10% per level, and enemies inside suffer 5% accuracy penalty per level. Bigger aura means more enemies affected; accuracy penalty means their attacks miss more often — double value. | Devil Root |
| C7: Night Shroud | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | — | Enemies in the aura have their vision range reduced by 10%/20%/30%. Blinded enemies can't target your back-line towers as effectively — they shoot at whatever is closest instead of your siege engines. | Shadow Weave Lv3 |
| D8: Extended Night | 1 | 8 | — | Night Shroud also silences ranged enemies inside the aura, preventing them from firing entirely. Turns a blob of dangerous archers into harmless bystanders — they have to walk into melee range before they can act. | Night Shroud Lv2 |
| C8: Annihilation Aura | 1 | 10 | — | The aura deals 5% of each enemy's max HP per second as true damage. True damage ignores armor and resistances — this is the ultimate wave-clear tool. Requires ニア's chemical cascade reaction to fuel the aura's devastation. | Shadow Weave Lv3, → ニア Chemical Cascade |
| D9: Total Annihilation | 1 | 12 | — | Annihilation Aura damage doubles against enemies below 25% HP — an execute threshold that melts wounded enemies before they can retreat or heal. Requires 魔王 Tier 5 to channel the demonic energy needed for this intensity. | Annihilation Aura Lv2, [Tier 5] |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Sanctuary | → リラ Barrier Field Lv3 |
| Annihilation Aura | → ニア Chemical Cascade |
| Total Annihilation | [Tier 5] |

Also required by: (none — フィーム is a leaf node; other trees depend on her only through the cross-entity map for synergy, not gates)

### SP Budget (Per Axis)

| Category | SP |
|---|---|
| Full Angel axis maxed | ~100 |
| Full Devil axis maxed | ~110 |
