While base attribute points scale entirely via automated level milestones, tactical maneuvers, compound formulas, and defensive blueprinted systems require explicit human assignment via Skill Trees.

### Support Staff Tree Rules

Each support character (Nia, Bunnira, Gemama, Lila, Fheem, Elara, Serafina) has a dedicated skill tree. The following rules apply to all support staff trees:

- **No branch exclusivity:** Sub-branches (C1, C2, C3 under a parent node) are **organizational groupings**, not exclusive paths. The player can invest in C1 nodes, then C3, then return to C2, without any lock. The only restrictions are prerequisite chains (Node X must be LvY before Node Z unlocks).
- **Contrast with Maou:** The Maou's tree enforces branch exclusivity (the Hidden Loop is required to transcend it). Support staff have no such limitation — they can eventually learn everything in their tree given enough SP.
- **All nodes accessible simultaneously:** If you have the SP and the prerequisites, every node in the tree is purchasable. There is no "pick one path" constraint.
- **Cross-entity gates are the only external blockers:** The only thing that can permanently block a support node (beyond SP/prerequisites) is a dependency on another character's skill level that hasn't been met yet.

See [GDD_Skill_Trees.Characters](GDD_Skill_Trees.Characters) for the full tree index, cross-entity dependency map, and per-character links.

### Cost Matrix Reference

Each character's tree page has a **Cost Matrix** table. Here is what every column and notation means:

| Column | Meaning |
|---|---|
| **Node** | Name of the skill. Prefixes like `C1:`, `D2:` show the sub-branch hierarchy (C = child of B, D = child of C). |
| **Max Lv** | Maximum number of levels this node can be raised to. Each level increases the node's effect. |
| **SP** | Skill Point cost. `3+1/lv` means Lv1 costs 3 SP, then each additional level costs +1 SP (total = base + (maxLv−1) × perLv). A flat `8` is a one-time cost — node has only 1 level. See SP system below. |
| **Maseki** | Maseki consumed per level of this node. `2/lv` means 2 maseki per level invested. `—` means no maseki cost. See maseki resource below. |
| **Effect** | Full tooltip description shown on hover in-game. Explains what the node does mechanically and why you'd invest in it. Localization target. |
| **Prerequisites** | Everything required before this node can be purchased. May include: a parent node at a minimum level, a cross-entity dependency (`→ Character Node LvX`), a title rank (`[Grand Blacksmith]`), or a Maou tier (`[Tier 3]`). |

#### SP (Skill Points)

- Earned on level up: **3 SP per level** (configurable via `sp.perLevel` in GM Config).
- SP is spent to purchase and level skill nodes. **It does not regenerate** — spent SP stays spent unless you respec.
- Example: A node with `3,+1/lv (7) - L1:3; L2:1; L3:1; L4:1; L5:1` costs 3 SP at Lv1, then 1 SP for each subsequent level — 7 SP total to reach Lv5.
- Respeccing refunds SP at a tax penalty (default 25%, see Respec Tax below).

#### Maseki (魔石)

- Maseki is a **universal power source** harvested from fallen mamono (monster girls). Each defeated mamono drops a maseki with species-variant properties (strength, color, size).
- It is also **mineable** from maseki deposits found on certain maps — you don't need to defeat enemies to get it.
- Maseki is consumed by skill nodes that list it in the cost column (`2/lv` per level). It is also used to power autonomous machinery (golems, tanks, unmanned towers) and staff tower augments.
- All staff roles compete for the **same shared maseki pool**. If Nia spends maseki on Powder Amplification, that maseki is unavailable for Bunnira's Golem Frame.
- Maseki dropped by fallen mamono can be fed into another autonomous unit, transferring roughly 50% of the predecessor's stats and ExP as "memory".

#### Prerequisite Notation

| Notation | Meaning |
|---|---|
| `Healing Potency Lv3` | Parent node must be at least level 3 |
| `→ Gemama Fire Handling Lv3` | Cross-entity dependency — Gemama must have Fire Handling at level 3 |
| `[Tier 3]` | Maou must have ascended to tier 3 (下位悪魔レッサーデーモン) |
| `[Grand Blacksmith]` | The support character must have reached the specified title rank (Lv40) |

### Unlocking Skills

A skill node becomes available for purchase when all of its prerequisite conditions are met. A node may be locked by multiple gates simultaneously — all must be cleared before it can be bought.

| Gate Type | What It Checks | Example |
|---|---|---|
| **SP Cost** | Do you have enough unspent Skill Points? | Node costs 5 SP, player holds 8 SP → available. |
| **Branch Progression** | Have you purchased the parent node in the tree? | Cannot buy Splash Rejuvenation (Node B) without Healing Potency (Node A). |
| **Tier Requirement** | Is the Maou's ascension tier high enough? | Fireball Cluster (Node D) requires Tier 2 (下位悪魔レッサーデーモン). Node is visible but greyed out with a lock icon and a tooltip: "Requires: 下位悪魔レッサーデーモン". |
| **Scenario Clear** | Has the player defeated a specific enemy or completed a specific map? | Powder Amplification branch remains locked until the Crystal Crawler is defeated. The lock displays the unlock condition: "Defeat the Crystal Crawler in the Magma Fissures." |
| **Hidden Threshold** | Does a hidden cumulative metric exceed a threshold? | Gear Golem summoning requires 40+ Clockwork affinity — a value that rises as the player invests in Bunnira-related nodes across multiple skill trees. No UI shows this number. |
| **ExP Bank Saturation** | Has the player accumulated enough banked ExP while capped? | The Hidden Loop path (see below) activates only when the ExP bank passes an undocumented threshold and all nodes in the active branch are maxed. |
| **Cross-Entity Dependency** | Does a different entity (artisan, structure, etc.) meet a skill-level requirement on its own tree? | Blacksmith Gemama must have **Fire Handling Lv.3** before the catapult structure's **Fireball Cluster** node becomes purchasable. Until Gemama reaches Lv.3, the catapult node shows a tooltip: "Requires: Gemama — Fire Handling Lv.3". |

When a node is locked by any gate, it appears in a distinct visual state so the player can immediately distinguish "not enough SP" from "requires a higher tier" from "defeat a specific enemy first":

| Visual State | Meaning | Player Action |
|---|---|---|
| **Fully lit, no icon** | Purchasable now | Spend SP to unlock. |
| **Fully lit, chain icon** | Purchasable but the parent node is not yet bought | Buy the parent node first. |
| **Dimmed, lock icon + tier badge** | Locked by ascension tier | Ascend to the required tier. |
| **Dimmed, question-mark icon + condition text** | Locked by a scenario or hidden threshold | Fulfill the displayed condition (or discover it, for hidden thresholds). |
| **Dimmed, portrait icon + traceable chain tooltip** | Locked by a cross-entity dependency | Another artisan or structure lacks the required skill level. UI shows the broken link: "Gemama — Fire Handling Lv.3 (currently Lv.1)". |
| **Flickering (subtle pulse animation)** | Hidden Loop eligibility | The player has triggered the undocumented branch-unlock condition — the system is bending. |

### Human Interaction Parameters

- **Skill Points (SP):** Earned upon leveling up (default 3 SP per level, configurable via `sp.perLevel`). SP serves as a distinct resource spent to navigate and buy nodes within character progression trees.
- **Modification Windows:** Tree adjustment is restricted to the pre-level setup interface at the absolute start of a scenario map. Once a node is purchased, the character is locked to that branch path for the duration of the match.
- **Branch Reversion & Retraction:** Players can manually dissolve active nodes starting from the tip down to a specified reversion node to unlock a different branch structure.
    - _The Respec Tax:_ Dissolving chosen nodes refunds the spent SP but applies a strict tax penalty (default **25%**) on all investments along the terminated branch. The exact rate is configurable by the GM (see [GM Config](TDD_GM-Config)).
    - _Anti-Exploit Buff Sanitization:_ When a player rolls back a branch, a thorough rollback protocol sanitizes the character sheet. All physical attribute increases (such as permanent HP, MP, or status bonuses built into high-cost node properties) are cleanly stripped instantly. This prevents structural exploits where a player could buy a high-cost node for the stat boost and then attempt to migrate the metrics over to an alternate path.
- **Node Pricing Hierarchy:** Progression trees feature tiered point allocations balancing mechanical scale against utility. For instance, a basic node may cost 3 SP, while an adjacent elite sibling costs 5 SP but unlocks a vastly more powerful trait. If a player holds 10 SP, they can buy the 5 SP node, the 3 SP sibling, and a subsequent 2 SP sub-node. Note that node costs are examples — actual prices are defined per node and configurable via GM Config. If they roll back the elite path, the configured tax penalty accurately processes against the 5 SP base.

### Specialist Tech Tree Classifications

Each support character and the Maou has a dedicated skill tree with branches, nodes, costs, and cross-entity dependency gates. See the [GDD_Skill_Trees.Characters](GDD_Skill_Trees.Characters) index page for links to each character's full tree. Below is a summary of each character's domain:

- **The Clockwork Engineer (Bunnira):** Technical paths governing mobile locomotion physics, payload balancing matrix adjustments for heavy catapults, defensive armor layering formulas, and trebuchet tension modifications.
- **The Human Alchemist (Nia):** Trees covering black powder amplification properties, explosion radius extensions, potion strength scales, chemical compound reactions, and defensive rejuvenation gas metrics.
- **The Forest Architect (Lila):** Node branches detailing fort mortar reinforcements, slot allocation extension blueprints, structure assembly frame efficiency, and deployment speed modifications.
- **The Blacksmith (Gemama):** Pathways navigating raw metallurgy tolerances, tool durability upgrades, diamond/gemstone socketing matrix systems, and weapon carbon integrity levels.
- **The Tiny Fairy (Fheem):** A dual-pathed specialization tree. The _Angel Axis_ unlocks protective shielding, restoration pulses, and localized agility fields. The _Devil Axis_ unleashes offensive status hexes, destructive damage multipliers, and localized vulnerabilities.
- **The Head Maid (Elara):** Nodes managing operational facility logistics, workshop cooldown reductions, and resource synthesis speeds.
- **The Battle Maid (Serafina):** Nodes governing perimeter close-quarters combat, alarm systems, trap coordination, and guard maneuvers to protect fragile support personnel.

### Class Evolution & Reincarnation Mechanics

The class system functions as a prestige loop, allowing characters to evolve their forms while retaining core power. When a character resets their class, their level reverts to 1, but base statistics like HP, MP, and INT remain unchanged. For example, a player character may start as Maoh Demon Level 1, evolve to Maoh Arch Demon Level 1, and eventually ascend to Demon Lord Level 1. This system encourages continuous growth, with each evolution tier unlocking higher potential and more specialized skill-tree branches.

> **Key clarification:** Level resets to 1. **HP, MP, INT, and all other stats do not reset.** Reaching Level 1 in a new tier means you carry the full weight of every prior tier's accumulated growth. You are never weaker after an ascension — only stronger from the moment you land.

- **The Clockwork Engineer (Bunnira):** Technical paths governing mobile locomotion physics, payload balancing matrix adjustments for heavy catapults, defensive armor layering formulas, and trebuchet tension modifications.
- **The Human Alchemist (Nia):** Trees covering black powder amplification properties, explosion radius extensions, potion strength scales, chemical compound reactions, and defensive rejuvenation gas metrics.
- **The Forest Architect (Lila):** Node branches detailing fort mortar reinforcements, slot allocation extension blueprints, structure assembly frame efficiency, and deployment speed modifications.
- **The Blacksmith (Gemama):** Pathways navigating raw metallurgy tolerances, tool durability upgrades, diamond/gemstone socketing matrix systems, and weapon carbon integrity levels.
- **The Tiny Fairy (Fheem):** A dual-pathed specialization tree. The _Angel Axis_ unlocks protective shielding, restoration pulses, and localized agility fields. The _Devil Axis_ unleashes offensive status hexes, destructive damage multipliers, and localized vulnerabilities.
- **The Head Maid (Elara):** Nodes managing operational facility logistics, workshop cooldown reductions, and resource synthesis speeds.
- **The Battle Maid (Serafina):** Nodes governing perimeter close-quarters combat, alarm systems, trap coordination, and guard maneuvers to protect fragile support personnel.

### Maou Class Ascension & Lineage Evolution System

While support specialists develop through their distinct trade professions, the Maou progresses through a unique **Lineage Evolution Class System**. This system reflects the physical and magical transformation of the Demon King's core vessel as they absorb the energy of defeated invaders.

#### The Ascension Loop Mechanics

- **The Evolutionary Milestone:** Each ascension tier has a level cap (`ascension.tierLevelCaps`, configurable in GM Config). Upon hitting that cap, the Maou becomes eligible for **Class Ascension** at the central village hub.
- **Ascension Is Optional, Not Automatic:** Reaching the tier cap does not force an ascension. The player may choose to remain at the current tier indefinitely. All existing gameplay — combat, resource gathering, defense waves — continues normally.
- **ExP Banking While Capped:** Even if the player stays at the tier cap, ExP continues to accumulate into a bank. Nothing is wasted. The bank is applied retroactively upon ascension.
- **Skill Progression Lock:** Certain high-tier skill tree nodes and skill level increases are gated behind ascension tiers. While the player remains in a lower tier, these nodes appear **greyed out** in the UI — visible but unpurchasable. The ExP bank may be overflowing, but that specific branch cannot be touched until the player ascends and unlocks the tier requirement.
- **The Level-Floor Reset:** The moment the Maou evolves into a higher class tier, their current character level **resets completely back to Level 1**.
- **The Geometric ExP Ceiling Reset:** Because the character's numerical level drops back to 1, the geometric ExP ceiling requirement resets to its baseline minimum (configurable via `exp.baseExPToLevel1`). This allows the Maou to level up rapidly during subsequent map encounters, taking full advantage of pooled group experience, the accumulated ExP bank, and ExP buffs (max multiplier configurable via `exp.buffMaxMultiplier`).

#### Stat Persistence & Over-Soul Growth

- **Permanent Attribute Preservation:** Unlike standard RPG level-wipes, Class Ascension does _not_ penalize the player's underlying power. All previously accumulated Health Points (HP), Mana/Magic Points (MP), Intelligence (INT), and auxiliary status modifiers **remain exactly as-is**.
- **The Stat Stacking Engine:** A Level 1 上位悪魔グレーターデーモン carries the exact same massive, end-tier stats of a max-level 下位悪魔レッサーデーモン plus the full weight of 悪魔族デーモン before it. When this new tier levels up from Level 1 to Level 2, the automatic growth algorithms apply stat increments on top of that massive, preserved foundation, resulting in exponential, infinite late-game power scaling.

#### Example Progression Path

1. **Tier 1: 悪魔族デーモン** — Level 1→10. At Level 10 the player may choose to ascend. They could also stay and keep banking ExP. Greyed-out tier-2 nodes are visible but locked.
2. **Tier 2: 下位悪魔レッサーデーモン** — Upon ascension, level drops to 1. HP/MP/INT remain unchanged. The banked ExP is applied, accelerating the climb to Level 20.
3. **Tier 3: 上位悪魔グレーターデーモン** — Level drops to 1 again, retaining the combined stat growth of all prior tiers.

This gives the player an incredibly satisfying loop: you clear a tough zone, sit at the cap banking ExP, and when you finally ascend, you're tearing through waves at Level 1 like an absolute monster because your stats stayed maxed out and the bank immediately pushes you several levels.

#### The Cheat Loop: Exploit as Feature

The interaction between ascension tier gating and the respec system creates a natural exploit pathway. Consider:

1. Player ascends to a new tier, unlocking access to high-tier skill branches.
2. Player purchases expensive nodes in that branch, gaining their stat buffs.
3. Player respeccs (paying the tax), reverting to a lower-tier branch.
4. Because `respec.buffSanitization` strips stat buffs from reverted nodes, this normally prevents abuse. But some buffs — particularly tier-gated passive bonuses — may linger if the sanitization logic doesn't account for cross-tier interactions.

Rather than patching every edge case, **these loopholes are declared as discovered cheats**, celebrated like the overpowered exploits in _Kumo desu ga, Nani ka?_ and similar isekai light novels. The GM Config's `respec.buffSanitization` flag exists to control the sanitizer's strictness, but by design, some combinations will slip through.

This philosophy applies broadly:

| Cheat Pattern | How It Manifests | In-Universe Justification |
|---|---|---|
| **Tier-Gated Stat Linger** | Ascend → buy high-tier passives → respec down → keep some buffs | "The body remembers a higher form. Your cells have already adapted." |
| **ExP Bank Overflow** | Stay capped for 20 extra maps → ascend → instantly jump 15 levels | "You weren't slacking off — you were stockpiling momentum." |
| **Cross-Tier Skill Weaving** | Unlock a skill at tier 3, respec to tier 2, skill stays but can't be re-purchased if lost | "You learned the technique. Forgetting it is a choice." |

The message to the player is clear: **you are the Maou. Cheating the system is part of your lineage.** If you find a way to break the rules, that's not a bug — it's a discovery.

#### Design Intent: The 2-Steps-Forward-1-Step-Back Juggling

Beyond emergent exploits, the tier + skill + respec system is deliberately designed to force **strategic juggling**. Certain enemies, resources, and scenarios are locked behind specific tier + skill combinations, so the player must constantly trade off between what they invest in now and what they need next.

| Scenario | Requirement | Payoff |
|---|---|---|
| **The Crystal Crawler** appears only while you are in **Tier 3 (上位悪魔グレーターデーモン)** and have invested in **Branch 2: Powder Amplification**. | Be at Tier 3 + allocate SP to the Powder branch. | Defeating it drops a **Catalyst Shard** — a permanent material that, once consumed, doubles ExP gain for the next two ascension cycles. |
| **The Gear Golem** is only summoned when your **Clockwork affinity** (a hidden metric tied to specific Engineer skill nodes) exceeds 40. | Invest heavily in Bunnira's Clockwork branch. | Beating it unlocks a workshop upgrade for Bunnira that halves all future respec tax rates for the Maou. |
| **The Phantom Knight** fleet invades only when the player has NOT ascended for 10+ maps while capped. | Stay capped and delay ascension. | Clearing this invasion grants a unique **ExP Bank booster** that increases the bank's retention rate from 100% to 150% (you gain extra ExP upon banking). |

The pattern repeats:

1. **Step forward:** Spec into Branch Y (e.g. Powders) at Tier 3 to spawn the Crystal Crawler.
2. **Collect reward:** Catalyst Shard acquired.
3. **Step back:** Respec out of Powders, pay the tax, reinvest SP into Branch Z (e.g. Clockwork affinity) to trigger the Gear Golem.
4. **Step forward again:** Gear Golem defeated, respec tax halved permanently.
5. **Juggle:** Now with reduced tax, the cost of future juggling is lower, encouraging even more specialization cycling.

This is **2 steps forward, 1 step back** by design. The player is never meant to settle into a single build and ride it to the end. The game actively punishes stagnation by hiding rewards behind tier + skill combinations that cannot all be active simultaneously. To get everything, you must plan your respec cycles, tolerate the tax, and sequence your unlocks like a speedrunner routing a marathon.

#### The Hidden Loop: Transcending Branch Restriction

There is another path. One not shown in any tutorial. One the UI will never suggest.

If a player holds off on ascending — stays capped, keeps fighting, keeps banking ExP — something unusual begins to happen. The skill tree is designed with the assumption that ExP will eventually force an ascension. But if it doesn't...

When every node in the current branch is fully maxed and the ExP bank has swollen far past what any reasonable player would accumulate, the game quietly enables a behavior the UI never documented: **the player can spend banked ExP to unlock and invest in a sub-branch without respeccing**. The greyed-out nodes on adjacent branches flicker — not fully lit, but no longer fully locked.

Continue pushing. Max that second branch too. Then a third. The system was never designed to handle someone who simply refused to tier-up. Each branch you fully saturate lowers the SP cost of the next, creating a compounding unlock cascade.

And then, eventually — if the player has the patience to stay on one tier through dozens of maps, maxing branch after branch after branch — every single skill branch in that tier becomes ungreyed. The one-branch "life path" restriction collapses. The Maou, by sheer stubborn refusal to evolve, has mastered every path available at that tier simultaneously.

But there is a wall. The tier itself still has a ceiling — you cannot push further without ascending. Once every branch and sub-branch and sub-sub-branch in the current tier is fully saturated, there are simply no more nodes to buy. The ExP bank continues to swell, but nothing left on this tier will accept it. The only way forward is through the ascension gate.

The beauty is that the player carries every maxed branch forward. When they ascend to the next tier — 下位悪魔レッサーデーモン, then 上位悪魔グレーターデーモン, and beyond — all those maxed-out passives and stat buffs from the previous tier are baked into their permanent stat stack. At the new tier, the branches are fresh, the greyed-out nodes are waiting, and the same loop begins again: hold, bank, saturate, transcend.

#### Cascading Dependency Webs

Cross-entity gates (highlighted above) multiply the complexity: a single skill node on the catapult may depend on Gemama's Fire Handling level, which itself may depend on Gemama's Anvil Temper node, which may depend on the Maou's Tier 2 ascension. The same catapult node could simultaneously require Nia's Powder Amplification branch for the explosive payload. This means a skill tree is no longer a neat hierarchy — it is a **directed acyclic graph spanning multiple entity trees**, where unlocking a single late-game node can require tracing a chain of prerequisites across the blacksmith, the alchemist, the maids, and the Maou's own ascension tier.

Such interdependencies demand careful technical planning at the data layer:

- **Dependency resolution engine:** A directed-graph solver that walks each node's prerequisite list (entity + skill + level) and returns the current lock state — not just for one node but for the entire forest of trees.
- **Cross-entity lookup at runtime:** The skill tree UI must query skill levels across different entity records (e.g. "is Gemama's Fire Handling ≥ 3?") rather than only checking Boolean purchase flags on the current tree.
- **Circular dependency guards:** The resolver must detect and reject cycles — Gemama's Fire Handling cannot depend on Catapult Fireball if Catapult Fireball already depends on Gemama's Fire Handling.
- **Visual diagnostic layer:** When a node is locked by a cross-entity dependency, the tooltip should show the broken link in the chain — not just "Requires: Gemama — Fire Handling Lv.3", but ideally a traceable path: "Catapult Fireball → Gemama Fire Handling → Gemama Anvil Temper → Maou Tier 2". This is a significant UX engineering challenge.

The result is a yarn-ball of dependencies that makes each investment decision feel consequential — touching one thread pulls on half a dozen others. A dedicated dependency-graph service (see [TDD_Skill-Dependency-Graph](TDD_Skill-Dependency-Graph)) is recommended to manage this at scale.

> _There is a rumour among the village artisans. They speak of the Maou who stayed. Who looked at the open gate to the next form and simply... did not walk through. Day after day. Wave after wave. Until the skill trees themselves seemed to give up and lay every branch bare. "Maybe," Lila mutters while adjusting blueprints, "maybe you don't need to become greater. Maybe you just need to become more."_

This is not documented in any help screen. No tooltip hints at it. The only clue is a single idle line from Lila that plays if the player has remained on the same tier for an abnormally long time — and only if the ExP bank exceeds a hidden threshold. The rest is left for the player to discover, share, and mythologise.

### System Architecture: Class vs. Profession Distinction

To maintain a rigid operational boundary between the player character and the AI village units, the game world enforces a strict division between an entity's **Class** and their **Profession**.

```
+--------------------------------------------------------+
|                   SYSTEM ASSIGNMENTS                   |
+---------------------------+----------------------------+
|   MAOU (Player Unit)      |   SUPPORT STAFF (AI Units) |
|   > Demon Tiers (Class)   |   > Trade Vocations (Prof) |
|   > Level Loops (1 -> Max) |   > Linear Progressive Max |
+---------------------------+----------------------------+
```

- **Class (Exclusive to the Maou / Player Character):**
- Defines the biological and magical evolutionary lineage tier of the player (e.g., _Maou Demon_ ──► _Maho Arch Demon_).
- Governs the cyclical leveling loop where numerical levels intentionally collapse back to Level 1 upon ascension while permanently hoarding and stacking raw attribute pools.
- **Profession (Exclusive to the Support Staff / Artisans):**
    - Defines a permanent, un-resettable lifestyle trade and vocational workspace role (Lila as the _Architect_, Nia as the _Alchemist_, etc.).
    - Governs specialized, static skill trees that require human interactive points (SP) to progress. Support staff cannot change their profession or reset their baseline level to 1; they level linearly up to their designated ceilings.
    - **Title Milestones:** At certain level thresholds, the artisan's professional rank upgrades automatically (no player choice, no reset). The rank gates access to advanced skill branches and acts as a prerequisite gate for cross-entity dependency checks.
        - Lv1 → `Blacksmith`, Lv20 → `Master Blacksmith`, Lv40 → `Grand Blacksmith`
        - The exact thresholds are defined per entity in the `support_ranks` table (see [TDD_Skill-Dependency-Graph](TDD_Skill-Dependency-Graph)).
        - A rank upgrade is purely additive — all existing SP investments, node purchases, and level-scaling stats carry forward. The character is never weaker after promotion.
    - _The Permadeath Factor:_ Because a profession represents decades of mastery, these characters are completely irreplaceable. If an artisan's HP hits 0 on a side-scrolling map, they cannot be resurrected or swapped out for another worker—their death triggers an immediate terminal Game Over.

---

## Blueprint 3: Interactive Skill Tree Branch Selection

This design captures the human confirmation interface utilized at the beginning of maps, showcasing the branching budget requirements and safety measures.

### Skill Selection Configuration View

```text

+------------------------------------------------------------------------------------+
| [Tree Menu] Character: NIA (Human Alchemist) || Available SP Budget: 10 Points     |
+------------------------------------------------------------------------------------+
|                                                                                    |
|                         [ROOT NODE: BASIC ALCHEMY EXTRACATION]                     |
|                                       (Allocated)                                  |
|                                            |                                       |
|                     +----------------------+----------------------+                |
|                     |                                             |                |
|           [BRANCH PATH 1: POTIONS]                      [BRANCH PATH 2: POWDERS]   |
|                                                                                    |
|         (Node A: Healing Potency)                      (Node C: Black Powder Base) |
|               Cost: 3 SP                                      Cost: 3 SP           |
|              [ALLOCATED]                                     [AVAILABLE]           |
|                     |                                              |               |
|         (Node B: Splash Rejuvenation)                  (Node D: Fireball Cluster)  |
|               Cost: 5 SP                                      Cost: 5 SP           |
|              [ALLOCATED]                                      [LOCKED]             |
|                     |                                                              |
|         (Sub-Node B1: Lingering Gas)                                               |
|               Cost: 2 SP                                                           |
|              [ALLOCATED]                                                           |
|                                                                                    |
+------------------------------------------------------------------------------------+
| [ACTIVE ACTIVE PROMPT]                                                             |
| > REVERT POTION PATHWAY Node B?                                                    |
| > WARNING: Forfeiting will refund spent SP at a TAX PENALTY (rate set by GM Config). |
| > SANITIZATION ALERT: All passive HP/MP buffs attached to this branch will be      |
|   immediately stripped from Nia's character sheet.                                 |
|                     [ CONFIRM REFUND ]       [ CANCEL SELECTION ]                  |
+------------------------------------------------------------------------------------+

```

### Strategic System Design Details

- **Branch-Lock Visual State:** Active selections glow along the left track, drawing paths down from Node A to Sub-Node B1. Branch 2 remains grayed out, indicating it is currently unselected and blocked unless the player decides to trigger a rollback protocol.
- **The Respec Tax Log:** The bottom execution box breaks down the refund parameters explicitly, tracking the SP deduction alongside the anti-exploit status system verification window. The exact tax rate is drawn from the GM Config.

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/gameplay/skilltree.png)
