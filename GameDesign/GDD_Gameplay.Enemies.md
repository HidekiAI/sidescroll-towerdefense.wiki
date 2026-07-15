## Wave System

### Wave Timer & Forecast

- A visible timer at the top center of the screen counts down to the next wave.
- During the countdown, a **forecast** displays what the next wave contains:
  - Enemy types and levels (e.g., Ogre Lv3, Mage Lv5)
  - Known abilities visible on enemies (e.g., Fire Lv1, Ice Storm Lv3)
  - Estimated threat indicators (e.g., Catapult Lv2 — Range: 10 slots)
- Forecast is based on scouting intelligence — if the player has no scout units or alarm traps in range, the forecast may be incomplete or inaccurate.
- Between waves, the player can reposition units, refuel towers, and repair damage based on what the forecast reveals.

### Wave Scaling

Wave composition scales with:
- Difficulty setting (Easy / Normal / Hard)
- Distance from village (deeper paths = harder waves)
- Number of surviving enemy convoys from previous waves (if a convoy wasn't destroyed, it merges into the next wave)

---

## Convoy Mechanics

Enemies do not attack as independent units — they travel in **clusters / convoys** that stampede along the path in formation.

### Convoy Speed

- Convoy speed is determined by the **slowest unit in the front of the formation**.
- If a Catapult (speed 1) is at the front and an Ogre (speed 3) is behind it, the Ogre is forced to match speed 1.
- If the Ogre is at the front, it races ahead and the Catapult lags far behind, arriving separately.
- **Strategic implication**: enemy convoy formation matters. A well-orchestrated wave places tough melee units at the front to absorb tower fire while ranged/siege units behind them advance safely at the same speed. A poorly composed wave lets fast glass cannons outrun their tank line and get picked off.

### Convoy Roles

| Role | Position | Behavior |
|---|---|---|
| **Vanguard** | Front | High HP, slow. Absorbs tower fire, triggers traps. |
| **Line** | Middle | Standard units — damage dealers, mages, archers. |
| **Rear** | Back | Siege (catapults, ballistas), healers, support. |
| **Flankers** | Side paths | Fast units that break off to flank tower positions. |

### Enemy Commander / AI Director

An off-screen AI director composes convoys based on:
- Player's tower composition (counters player's element choices)
- Previous wave performance (if player crushed the last wave with ice towers, the director adds fire-resistant units)
- Available enemy roster (not all unit types are available at all stages)

---

## Enemy Factions & Races

The enemy is the **anti-Maou human alliance** — kingdoms, guilds, and crusaders who refuse to accept a peaceful demon lord. They are exclusively humanoid races and human-tamed beasts. No mamono, no majin.

### Humanoid Races

| Race | Typical Role | Notes |
|---|---|---|
| **Human** | All roles (vanguard, mage, siege, healer) | Most versatile, most common |
| **Elf** | Archer, mage, scout | High accuracy, magic affinity, low HP |
| **Dwarf** | Vanguard, siege engineer, blacksmith | High HP, slow, resistant to magic |
| **Jujin (usagi-zoku)** | Flanker, thief, scout | Rabbit-eared; very fast, low HP, high evasion |
| **Jujin (neko-zoku)** | Flanker, assassin, thief | Cat-eared; night vision, climb terrain, critical hits |

### Tamed Beasts

Beasts under human control. Limited to species a human army could reasonably tame:

| Beast | Role | Notes |
|---|---|---|
| **Warhorse** | Cavalry, messenger | Fast, low combat stats |
| **Lesser Dragon (Earth)** | Heavy vanguard, siege-breaker | Armored, slow, breath attack (earth/crystal shards) |
| **Lesser Dragon (Sky)** | Anti-air, flanker | Flying, fast, breath attack (wind blade) |
| **Wyvern** | Anti-air, rapid response | Flying, poison stinger, less armored than dragons |
| **Wilderbeast** | Stampede vanguard | 4-legged herd beast; charges in groups, low individual HP |
| **Fire Newt** | Flanker, area denial | Small, fast, leaves fire trail; amphibious |
| **War Mammoth** | Super-heavy vanguard | Extremely high HP, slow, carries siege tower on back; rare |

### What Is NOT in the Enemy Roster

The following are **Maou-gun exclusive** — only a demon lord can command them:

- Dark elves (defected to Maou's side)
- Majin (demon people)
- Seirei (spirits)
- Orcs and Ogres (bound by demon pacts)
- Nine-tail fox, Fenril, and other high-tier magical beasts
- Dragons (above lesser — ancient, elder, etc.)
- Mamono (monster girls — chaotic, cannot be tamed by humans)

---

## Faction Comparison

| Aspect | Maou-gun (Player) | Anti-Maou Alliance (Enemy) |
|---|---|---|
| **Races** | Dark elf, majin, seirei, orc, ogre, beastfolk | Human, elf, dwarf, jujin |
| **Beasts** | Nine-tail fox, fenril, greater dragons, mamono | Lesser dragons, wyverns, wilderbeast, fire newts, war mammoths |
| **Magic** | Demon magic, seirei pact magic, maseki-infused | Holy magic, elemental magic, rune craft |
| **Tech** | Steampunk × nature-magic hybrid | Traditional medieval siege (catapults, trebuchets, battering rams) |
| **Morale** | Defending home (higher morale) | Attacking foreign land (lower morale, but zealot bonuses) |
| **Commander** | Maou (player) | Human king / Holy church / Hero party |

---

## GM Config Integration

See [GM Config](TDD_GM-Config) for tunable enemy parameters — speeds, HP scaling, convoy formation rules, wave composition weights, and AI director aggression.
