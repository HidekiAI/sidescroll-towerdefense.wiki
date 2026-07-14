While base attribute points scale entirely via automated level milestones, tactical maneuvers, compound formulas, and defensive blueprinted systems require explicit human assignment via Skill Trees.

### Human Interaction Parameters

- **Skill Points (SP):** Earned upon leveling up (default 3 SP per level, configurable via `sp.perLevel`). SP serves as a distinct resource spent to navigate and buy nodes within character progression trees.
- **Modification Windows:** Tree adjustment is restricted to the pre-level setup interface at the absolute start of a scenario map. Once a node is purchased, the character is locked to that branch path for the duration of the match.
- **Branch Reversion & Retraction:** Players can manually dissolve active nodes starting from the tip down to a specified reversion node to unlock a different branch structure.
    - _The Respec Tax:_ Dissolving chosen nodes refunds the spent SP but applies a strict tax penalty (default **25%**) on all investments along the terminated branch. The exact rate is configurable by the GM (see [GM Config](../TechnicalDesign/GM-Config)).
    - _Anti-Exploit Buff Sanitization:_ When a player rolls back a branch, a thorough rollback protocol sanitizes the character sheet. All physical attribute increases (such as permanent HP, MP, or status bonuses built into high-cost node properties) are cleanly stripped instantly. This prevents structural exploits where a player could buy a high-cost node for the stat boost and then attempt to migrate the metrics over to an alternate path.
- **Node Pricing Hierarchy:** Progression trees feature tiered point allocations balancing mechanical scale against utility. For instance, a basic node may cost 3 SP, while an adjacent elite sibling costs 5 SP but unlocks a vastly more powerful trait. If a player holds 10 SP, they can buy the 5 SP node, the 3 SP sibling, and a subsequent 2 SP sub-node. Note that node costs are examples — actual prices are defined per node and configurable via GM Config. If they roll back the elite path, the configured tax penalty accurately processes against the 5 SP base.

### Specialist Tech Tree Classifications

### Class Evolution & Reincarnation Mechanics

The class system functions as a prestige loop, allowing characters to evolve their forms while retaining core power. When a character resets their class, their level reverts to 1, but base statistics like HP, MP, and INT remain unchanged. For example, a player character may start as Maoh Demon Level 1, evolve to Maoh Arch Demon Level 1, and eventually ascend to Demon Lord Level 1. This system encourages continuous growth, with each evolution tier unlocking higher potential and more specialized skill-tree branches.

- **The Clockwork Engineer (Bunnira):** Technical paths governing mobile locomotion physics, payload balancing matrix adjustments for heavy catapults, defensive armor layering formulas, and trebuchet tension modifications.
- **The Human Alchemist (Nia):** Trees covering black powder amplification properties, explosion radius extensions, potion strength scales, chemical compound reactions, and defensive rejuvenation gas metrics.
- **The Forest Architect (Lila):** Node branches detailing fort mortar reinforcements, slot allocation extension blueprints, structure assembly frame efficiency, and deployment speed modifications.
- **The Blacksmith (Gemama):** Pathways navigating raw metallurgy tolerances, tool durability upgrades, diamond/gemstone socketing matrix systems, and weapon carbon integrity levels.
- **The Tiny Fairy (Fheem):** A dual-pathed specialization tree. The _Angel Axis_ unlocks protective shielding, restoration pulses, and localized agility fields. The _Devil Axis_ unleashes offensive status hexes, destructive damage multipliers, and localized vulnerabilities.
- **The Maids (Elara & Serafina):** Nodes managing operational facility logistics, workshop cooldown reductions, resource synthesis speeds, and perimeter close-quarters combat guard maneuvers to protect fragile support personnel.

### Maou Class Ascension & Lineage Evolution System

While support specialists develop through their distinct trade professions, the Maou progresses through a unique **Lineage Evolution Class System**. This system reflects the physical and magical transformation of the Demon King's core vessel as they absorb the energy of defeated invaders.

#### The Ascension Loop Mechanics

- **The Evolutionary Milestone:** Upon hitting a specific level milestone within their current evolutionary tier, the Maou can initiate a **Class Ascension** at the central village hub.
- **The Level-Floor Reset:** The moment the Maou evolves into a higher class tier, their current character level **resets completely back to Level 1**.
- **The Geometric ExP Ceiling Reset:** Because the character's numerical level drops back to 1, the geometric ExP ceiling requirement resets to its baseline minimum (configurable via `exp.baseExPToLevel1`). This allows the Maou to level up rapidly during subsequent map encounters, taking full advantage of pooled group experience and ExP buffs (max multiplier configurable via `exp.buffMaxMultiplier`).

#### Stat Persistence & Over-Soul Growth

- **Permanent Attribute Preservation:** Unlike standard RPG level-wipes, Class Ascension does _not_ penalize the player's underlying power. All previously accumulated Health Points (HP), Mana/Magic Points (MP), Intelligence (INT), and auxiliary status modifiers **remain exactly as-is**.
- **The Stat Stacking Engine:** A Level 1 _Maou Arch Demon_ carries the exact same massive, end-tier stats of a max-level base _Maou Demon_. When this new tier levels up from Level 1 to Level 2, the automatic growth algorithms apply stat increments on top of that massive, preserved foundation, resulting in exponential, infinite late-game power scaling.

#### Example Progression Path

1. **Tier 1: Maou Demon** (Levels 1–50, caps configurable via `ascension.tierLevelCaps`) ──► _Hits cap, triggers Ascension._
2. **Tier 2: Maho Arch Demon** (Level 1) ──► _Level drops to 1, but retains 100% of Tier 1's max-level stats._
3. **Tier 3: Demon Lord** (Level 1) ──► _Level drops to 1 again, retaining the combined stat growth of Tiers 1 and 2._

This gives the player an incredibly satisfying loop: you clear a tough zone, reset your class, and suddenly you're tearing through waves at Level 1 like an absolute monster because your stats stayed maxed out.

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
    - Governs specialized, static skill trees that require human interactive points (SP) to progress. Support staff cannot change their profession or reset their baseline level to 1; they scale linearly up to their designated leveling ceilings.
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

![](images/gameplay/skilltree.png)
