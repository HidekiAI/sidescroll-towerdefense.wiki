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

## Inverted Global Group ExP Pool

Field combat rewards strategy rather than individual final-hit tallies by leveraging a pooled distribution model.

### The Pool Mechanics

When tactical encounters occur, ExP is generated collectively. If a side-scrolling map session contains 10 active combat elements (e.g., the Player, 4 Support units, 2 Maids, 1 Fairy, and 2 Towers), the gained experience is not linearly split 10 ways. It follows an asymmetric gathering mechanic:

- **Direct Gain Constraints:** An operational Tower or Catapult gains ExP per direct target neutralized (default +1, configurable via `exp.globalPoolSharePerKill`). Back-line non-combatants or specialists stationed away from danger gain 0 ExP directly from active field kills.
- **Scenario Completion Clear:** Successfully holding a front or completing a map yields a massive global lump sum (default +100 ExP, configurable via `exp.globalPoolSharePerClear`) into the shared account.

### Manual Distribution Protocol

The total consolidated sum of collected ExP is handed over to the player during the overworld strategic management phase. The player is granted absolute authority to allocate the pool down to the individual digit:

- **Combat Focus:** Funnel the entire session's accumulated ExP straight into operational frontline towers to rapidly boost their firing speeds and baseline HP.
- **Infrastructure Focus:** Channel 100% of the map's total ExP into the Forest Architect (Lila) so she can clear structural level barriers and unlock new facility layouts.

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
