All active entities—including the primary hero, support specialists, domestic staff, and deployed defense assets—operate under a standardized RPG ruleset. Leveling metrics differentiate organic characters from manufactured defenses.

### Core Attributes Matrix

- **Health Points (HP):** Baseline structural or biological integrity. If a Support Specialist drops to 0 HP, permadeath triggers, resulting in an immediate Game Over.
- **Mana or Magic Points (MP):** Expended to activate specialized spells, tactical barriers, or high-tier transmutations.
- **Stamina (STA):** Manages mechanical execution or biological exertion thresholds (sprinting, working, active manual repairs).
    - _Mechanical Exemption:_ Deployed defense towers and mobile clockwork machinery (Catapults, Trebuchets, Tanks) **do not possess Stamina (STA)** and function indefinitely at optimal capacity.
- **Automatic Growth:** Levels are achieved automatically as an entity's Experience Point (ExP) gauge hits its specified ceiling. Each successive Level increases the overall ExP ceiling geometrically, steepening the leveling progression curve. Upon crossing an ExP ceiling, metrics such as HP, MP, and INT scale upward automatically.
- **ExP Multipliers:** Specific high-tier modifiers or strategic gacha rewards grant temporary ExP buffs (default **x10**, configurable via `exp.buffMaxMultiplier`), accelerating level growth windows.

### Master Entity Attribute & Currency Matrix

| Stat / Attribute               | Target Entities                     | Core Mechanics & Tactical Constraints                                                                                                                                                                                                                                                                            |
| :----------------------------- | :---------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **HP** _(Health Points)_       | All Entities (Organic & Mechanical) | Represents physical or structural lifecycle integrity. If a Support Specialist drops to 0 HP, permadeath triggers an immediate Game Over. Auto-scales upward upon character level-up.                                                                                                                            |
| **MP** _(Mana / Magic Points)_ | Organic Characters & Magical Units  | The tactical fuel tank consumed to cast active spells, trigger high-tier engineering transmutations, project energy barriers, or activate alchemical formulas. Auto-scales upward upon character level-up.                                                                                                       |
| **STA** _(Stamina)_            | Organic Characters Only             | Manages the physical exertion threshold for movement, sprinting, and real-time structural repair windows. Deployed defense towers and mobile clockwork machinery (Catapults, Tanks) **do not possess Stamina** and are entirely exempt from exhaustion.                                                          |
| **INT** _(Intelligence)_       | Organic Characters                  | A core mental attribute that auto-scales upward upon leveling up. Dictates the underlying effectiveness, potency, and capability caps of magical, engineering, and alchemical tech tree nodes.                                                                                                                   |
| **ExP** _(Experience Points)_  | All Entities (Shared Pool)          | Accumulated collectively during field combat (default +1 per tower kill, +100 per scenario clear, configurable via `exp.globalPoolSharePerKill` / `exp.globalPoolSharePerClear`) into an inverted global pool. Once an entity's custom geometric ceiling is met, they level up automatically. Can be accelerated by ExP buffs (default x10, configurable via `exp.buffMaxMultiplier`) and is distributed manually by the player in the overworld menu. |
| **SP** _(Skill Points)_        | Organic Characters                  | A permanent progression currency awarded upon hitting character level-up milestones. SP is spent manually like cash to purchase individual nodes across branching tech trees during pre-level assembly windows. Refunding nodes carries a tax penalty (default 25%, configurable via `respec.taxRate`). |

## ExP System: Three Tiers

ExP flows through three distinct tiers: **Radius (field) → Group (convoy/party) → Clan (village-wide)**. Each has its own rules for distribution, banking, and leveling.

### Tier 1: Radius ExP (Field Combat)

ExP generated from kills, tower destructions, and trap triggers is awarded to nearby friendlies within a **radius**, not to a predefined group. This avoids juggling group membership per entity.

- When an Ogre destroys a tower (single-player) or a convoy destroys a tower (PvP/PvE), the ExP is distributed to all friendly entities within a configurable **ExP radius** (default: 1 screen).
- Entities outside the radius gain nothing from that event — positioning matters.
- **Auto level-up**: if the radius ExP causes a friendly entity's ExP gauge to meet or exceed its ceiling, it levels up immediately. The **remainder carries over** — ExP does not reset to 0. If the entity had 90/100 and gains 30, it levels up and keeps 20 toward the next level.
- **No banking on radius/group ExP**: an entity can only gain **one level-up per ExP event**. If the incoming ExP would be enough to jump from level 5 to level 7, only level 6 triggers; the remaining ExP carries over but cannot trigger a second consecutive level-up from the same event. This prevents a single big kill from turbo-charging one entity past multiple thresholds.
- For enemies: radius ExP means the front-line vanguard gains more ExP than the rear-line catapult, making them tougher over a long march — but the entire convoy stays roughly close if they advance together.

### Tier 2: Group ExP (Convoy / Party)

Entities traveling together in a convoy or party share an additional **group ExP pool** on top of radius ExP.

- When a group objective is completed (e.g., the convoy reaches a checkpoint, captures a tower, clears a screen), a flat group ExP bonus is split among all group members within the group's formation radius.
- Group ExP follows the same rules as radius ExP: no banking, remainder carries over, one level-up per event.
- Group ExP does not require being within kill radius — a rear-line catapult still gets group ExP if the vanguard clears a checkpoint.

### Tier 3: Clan ExP (Village-Wide / End-of-Scenario)

Clan ExP is a **village-wide pool** accumulated over the entire scenario (across all screens, all waves). It is distributed at the **end of each scenario** (or optionally per-wave in long scenarios).

- Clan ExP **can bank** — the player can let it accumulate across multiple scenarios and spend it in bulk. This is the only tier where jumping from level 5 to level 7 in one shot is possible.
- Clan ExP is **not automatic**. The player spends it manually on the overworld screen.
- To avoid per-entity micro (I do not want to find all dragons and level each one individually), the player selects from **distribution templates**:

| Template | Behavior |
|---|---|
| **Auto-level lowest first** | Distributes Clan ExP to the lowest-level entities first, promoting them until all ExP is spent or all entities are equalized |
| **All to player (Maou)** | Funnels 100% of Clan ExP into the Maou |
| **Support specialists only** | Distributes only among Lila, Gemama, Bunnira, Nia, Elara, Serafina, Fheem |
| **Beasts & vehicles only** | Distributes only among beasts, golems, and autonomous vehicles |
| **Custom ratio** | Player sets percentages per category (e.g., 40% supports, 30% Maou, 20% towers, 10% beasts) |
| **Manual** | Per-entity allocation for fine control |

- Clan ExP is the strategic resource for long-term progression. Radius and group ExP handle immediate field growth; Clan ExP lets the player correct weak points and invest in village infrastructure.

---

## Entity Type Leveling Rules

Not all entities gain ExP and level up. The rules differ by entity type:

### Organic Units (Level Up)

Includes: Maou, support specialists, boukensha, and **enemy humanoids** (humans, elves, dwarves, jujin).

- Have HP, MP, INT, STA, ExP.
- Gain ExP from combat (kills, damage dealt, objectives completed).
- **Enemy organic units** gain **group ExP** as their convoy destroys towers and traps. The whole convoy shares the ExP pool.
- On level-up:
  - HP and MP are **reset to full** (isekai-style full heal on level-up).
  - All stats (HP max, MP max, INT, etc.) increase automatically per the [Core Attributes Matrix](#core-attributes-matrix).
- This means an enemy convoy that breaks through multiple screens and destroys several towers will be significantly stronger by the time it reaches the village — a comeback mechanic that punishes leaky defenses.

### Autonomous Vehicles / Machinery (No Level Up)

Includes: ballistas, catapults, trebuchets, tanks, golems, carts, trains, and all enemy siege equipment.

- Have HP and MP (or maseki fuel gauge). Do **not** have INT or STA.
- **Gain zero ExP.** Cannot level up. Stats are fixed from the moment they leave the factory/manufacturer.
- Continue to lose HP (from damage) and MP/maseki (from fuel consumption) and cannot naturally regenerate.
- Can be **repaired** if a repairer is in range — restores HP and refuels maseki.
- Cannot be upgraded in the field. Any upgrade must be done at the factory/village before deployment.
- Applies to both player and enemy vehicles.

### Beasts / Tamed Animals (Heal Only, No Level Up)

Includes: warhorses, lesser dragons, wyverns, wilderbeast, fire newts, war mammoths, and all player-side beasts (9-tail fox, fenril, etc.).

- Have HP, MP, and natural INT (for behavior AI). Do **not** gain ExP.
- Stats are fixed from the moment they leave the farm / beast-training center.
- **Can be healed** — by healing towers, mage group heals, potions, or repairers (mechanical beasts).
- Cannot level up or gain new abilities after deployment.
- Exception: the beast-training center can be upgraded (via support staff skill trees) to produce stronger baseline beasts, but individual beasts never grow.
