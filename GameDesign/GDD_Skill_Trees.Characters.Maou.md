> See [General Rules](GDD_Skill_Trees.General) for general tree rules (SP, respec, visual states, Hidden Loop). The Maou's tree differs from support staff in that **tier gates enforce branch exclusivity** — see notes below.

---

![](images/CharacterSheets/DemonLord/Maou-sama.png)

## Maou — Demon Lord (Player Character)

**Role:** Personal combat, calamity transformation, and village-wide buffs via tier-gated power forms. The Maou's tree is the deepest and most expensive, spanning 4 tier thresholds.

### Tree Overview

```
Root: Demon Essence (Free)
│
├─ Tier 1: Basic Form [at Maou Demon]
│  ├─ A: Domination Aura [3+1/lv SP]
│  │  └─ B: Command Voice [5+2/lv SP] ── Aura Lv3
│  │     ├─ C1: Tyrant's Might [8+4/lv SP] ── Voice Lv2 → Bunnira Storm Generator
│  │     │  └─ D1: Absolute Dominion [12 SP] ── C1 Lv2 [Tier 5]
│  │     └─ C2: Mass Hysteria [6+3/lv SP] ── Voice Lv2
│  │        └─ D2: Panic Cascade [10 SP] ── C2 Lv3 [Tier 3]
│  │
│  └─ Category B: ExP Conduit [3+1/lv SP]
│     └─ B2: Shared Power [5+2/lv SP] ── Conduit Lv3
│        └─ C3: Overflow Well [8 SP] ── Shared Lv2
│
├─ Tier 3: Evolved Form [下位悪魔レッサーデーモン]
│  ├─ A: Demon's Wrath [4+2/lv SP]
│  │  └─ B: Flame Cascade [6+3/lv SP] ── Wrath Lv3
│  │     ├─ C4: Inferno [10+5/lv SP] ── Cascade Lv2
│  │     └─ C5: Ice Storm [6+3/lv SP] ── Wrath Lv3
│  │        └─ D5: Permafrost [10+5/lv SP] ── Storm Lv2
│  │
│  └─ Category B: Dark Resilience [3+1/lv SP]
│     └─ B2: Tenacious Soul [5+2/lv SP] ── Resilience Lv3
│        └─ C6: Unyielding [8 SP] ── Tenacious Lv2
│
├─ Tier 5: Greater Form [上位悪魔グレーターデーモン]
│  ├─ A: Dark Pact [5+2/lv SP, 2 maseki/lv]
│  │  ├─ C7: Health Siphon [8+4/lv SP] ── Pact Lv2
│  │  │  └─ D7: Vampiric Touch [12 SP] ── Siphon Lv2
│  │  └─ C8: Mana Shield [6+3/lv SP] ── Pact Lv2
│  │     └─ D8: Arcane Ward [10 SP] ── Shield Lv2
│  │
│  └─ Category B: Calamity Prelude [4+2/lv SP, 3 maseki/lv]
│     └─ B2: Cataclysm Charge [8+4/lv SP] ── Prelude Lv2
│        └─ C9: Calamity Form [15 SP, 10 maseki] ── Charge Lv2 [Tier 7]
│
└─ Tier 7: Calamity Form [Tier Name TBD]
   ├─ A: Annihilation [10+5/lv SP, 5 maseki/lv]
   │  └─ B: Total Extinction [15 SP, 10 maseki] ── Annihilation Lv2
   │
   └─ Category B: Rebirth [10+5/lv SP, 5 maseki/lv]
      └─ B2: Eternal Return [15 SP, 10 maseki] ── Rebirth Lv2
```

### Maou Branch Exclusivity Note

Unlike support staff trees, the Maou's tree respects **branch exclusivity** within each tier-gated category. Nodes under the same parent that split into sub-branches (e.g. Command Voice → Tyrant's Might vs Mass Hysteria) are exclusive — picking one locks the other unless the Hidden Loop is active (see [GDD_Skill_Trees.General#the-hidden-loop-transcending-branch-restriction](GDD_Skill_Trees.General)). Category B nodes within each tier are always accessible regardless of which A-path was chosen.

### Cost Matrix

| Node | Max Lv | SP | Maseki | Effect | Prerequisites |
|---|---|---|---|---|---|
| Demon Essence | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | ATK increases by 5% per level and max HP increases by 5% per level. The raw stat foundation for the Maou's personal combat — every point here makes you stronger and tankier across all forms. | Root |
| Domination Aura | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | Enemies near the Maou take 5% more damage per level. A passive damage multiplier that applies to all damage sources — your towers, your staff, and your own attacks. The wider your aura, the more enemies melt faster. | Root, [Tier 1] |
| Command Voice | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | All allies within the aura gain +10%/15%/20% ATK. Turns the Maou from a solo fighter into a battlefield commander — your entire army hits harder when you're in the thick of it. | Domination Aura Lv3 |
| C1: Tyrant's Might | 3 | 8,+4/lv (16) - L1:8; L2:4; L3:4 | — | The Maou enters an overdrive state: ATK multiplied by 1.5/2.0/2.5× for 10 seconds. Once per wave. A burst-mode personal damage spike for melting bosses or clearing dense clumps. Requires Bunnira's storm generator to harness atmospheric energy for the boost. | Command Voice Lv2, → Bunnira Storm Generator |
| D1: Absolute Dominion | 1 | 12 | — | Tyrant's Might also applies its ATK multiplier to all allies in the aura. Your entire army shares the overdrive. Requires Maou Tier 5 for the demonic resonance needed to project the buff across an army. | Tyrant's Might Lv2, [Tier 5] |
| C2: Mass Hysteria | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Enemies in the aura flee in terror for 1/2/3 seconds. Each enemy can be panicked only once. Disrupts enemy formations, breaks charge lines, and gives your towers free shots at fleeing backs. | Command Voice Lv2 |
| D2: Panic Cascade | 1 | 10 | — | Fleeing enemies explode on death, panicking nearby enemies who then also explode in a chain reaction. One kill can trigger a cascade that clears an entire wave. Requires Maou Tier 3. | Mass Hysteria Lv3, [Tier 3] |
| ExP Conduit | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | All ExP gained from kills and waves increases by 5% per level. Faster leveling means faster access to higher-tier skills and ascensions. A passive snowball enabler — the earlier you invest, the more it pays back. | Root, [Tier 1] |
| Shared Power | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | Support staff earn 10%/20%/30% of the Maou's ExP from kills. Levels up your artisans passively as the Maou fights — your army grows while you battle. | ExP Conduit Lv3 |
| Overflow Well | 1 | 8 | — | Shared Power works in reverse: support staff ExP gains feed back to the Maou at 15%. Creates a two-way ExP loop that accelerates everyone's growth simultaneously. | Shared Power Lv2 |
| Demon's Wrath | 5 | 4,+2/lv (12) - L1:4; L2:2; L3:2; L4:2; L5:2 | — | Elemental ATK increases by 10% per level. Boosts fire, ice, and all other elemental damage the Maou deals. The entry point for the elemental destruction branch. | Root, [Tier 3] |
| Flame Cascade | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Fire attacks chain to +1 additional target per level at 50% damage. Turns your single-target fire spells into mini-clears that bounce through enemy ranks. | Demon's Wrath Lv3 |
| C4: Inferno | 3 | 10,+5/lv (20) - L1:10; L2:5; L3:5 | — | Flame Cascade leaves burning ground that deals 5%/8%/12% of your ATK as bonus fire damage over time. The burning field persists, zoning enemies and punishing those who stand their ground. | Flame Cascade Lv2 |
| C5: Ice Storm | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Ice attacks slow enemies by 10%/20%/30% for 3 seconds. Crowd control that stacks with other slow effects — enemies wade through molasses while your towers pick them off. | Demon's Wrath Lv3 |
| D5: Permafrost | 3 | 10,+5/lv (20) - L1:10; L2:5; L3:5 | — | Ice Storm freezes enemies below 25% HP solid for 1/2/3 seconds. Frozen enemies can't act and take bonus damage from the next hit. An execute-grade lockdown for finishing off wounded waves. | Ice Storm Lv2 |
| Dark Resilience | 5 | 3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1 | — | DEF increases by 5% per level and status resistance by 5% per level. Keeps the Maou alive through poison, stuns, and heavy physical damage — essential for staying in melee range. | Root, [Tier 3] |
| Tenacious Soul | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | — | When HP drops below 25%, gain 15%/25%/40% damage reduction for 5 seconds. A survival buffer that kicks in when you need it most — turns near-death into a second wind. | Dark Resilience Lv3 |
| Unyielding | 1 | 8 | — | Tenacious Soul activates at 40% HP instead of 25%. A wider safety margin that triggers sooner — you start tanking before you're in critical range. | Tenacious Soul Lv2 |
| Dark Pact | 3 | 5,+2/lv (9) - L1:5; L2:2; L3:2 | 2/lv | Toggle: sacrifice 5% max HP per second to gain 10%/15%/20% ATK. High risk, high reward — turns HP into damage. Toggle off when you need to survive, on when you need to kill. | Root, [Tier 5] |
| C7: Health Siphon | 3 | 8,+4/lv (16) - L1:8; L2:4; L3:4 | — | While Dark Pact is active, heal for 20%/35%/50% of all damage dealt. Sustains the HP cost of the pact — if you deal enough damage, the pact pays for itself. | Dark Pact Lv2 |
| D7: Vampiric Touch | 1 | 12 | — | Health Siphon also heals nearby allies for 25% of the amount siphoned. Your self-damage becomes party-wide healing — a pact that benefits the whole army. | Health Siphon Lv2 |
| C8: Mana Shield | 3 | 6,+3/lv (12) - L1:6; L2:3; L3:3 | — | Dark Pact converts 10%/20%/30% of the HP drain into MP instead. Lets you use the pact without bleeding health as fast — safer for long engagements. | Dark Pact Lv2 |
| D8: Arcane Ward | 1 | 10 | — | Toggling Dark Pact on grants 2 seconds of magic immunity. A brief window of total magic invulnerability that can be used to tank spell barrages. | Mana Shield Lv2 |
| Calamity Prelude | 3 | 4,+2/lv (8) - L1:4; L2:2; L3:2 | 3/lv | A charge meter builds 10%/15%/20% per kill. At 100%, the next attack deals 3× damage. Encourages aggressive play — chain kills to maintain high charge. | Root, [Tier 5] |
| Cataclysm Charge | 3 | 8,+4/lv (16) - L1:8; L2:4; L3:4 | — | Calamity Prelude also charges from ally kills at 30%/50%/70% rate. Your entire army's kills feed your charge meter — you don't need to last-hit to build power. | Calamity Prelude Lv2 |
| C9: Calamity Form | 1 | 15 | 10 | Transform into Calamity Form for 10 seconds: 5× ATK and 2× HP. Once per map. The ultimate transformation — a screen-clearing, boss-melting overdrive. Requires Maou Tier 7 to contain the calamitous energy. | Cataclysm Charge Lv2, [Tier 7] |
| Annihilation | 3 | 10,+5/lv (20) - L1:10; L2:5; L3:5 | 5/lv | Calamity Form base duration extends by +3/+6/+10 seconds per level. More time in the form means more devastation per transformation. | Root, [Tier 7] |
| Total Extinction | 1 | 15 | 10 | Each kill during Calamity Form extends its duration by 1 second. A skilled player can sustain Calamity indefinitely by chaining kills through dense waves. | Annihilation Lv2 |
| Rebirth | 3 | 10,+5/lv (20) - L1:10; L2:5; L3:5 | 5/lv | If the Maou dies during Calamity Form, revive with 20%/35%/50% HP. A failsafe that makes the transformation less punishing — even a failed push doesn't cost you the map. | Root, [Tier 7] |
| Eternal Return | 1 | 15 | 10 | Rebirth also triggers on allies once per ally per map. Your entire army gets a second chance during Calamity Form — no one dies while the calamity rages. | Rebirth Lv2 |

### Cross-Entity Dependencies

| Node | Requires |
|---|---|
| Tyrant's Might | → Bunnira Storm Generator |

Also required by:

| Node on other tree | Requires Maou node |
|---|---|
| Bunnira — Storm Generator | [Tier 4] |
| Nia — Catalyst Research | [Tier 3] |
| Fheem — Total Annihilation | [Tier 5] |
| Various branches across all trees | — individual tier gates noted per node |

### SP Budget

| Category | SP |
|---|---|
| Full tree (all sub-branches, single paths) | ~200 |
| Tier 1 branches maxed | ~50 |
| Tier 3 branches maxed | ~60 |
| Tier 5 branches maxed | ~70 |
| Tier 7 branches maxed | ~50 |
