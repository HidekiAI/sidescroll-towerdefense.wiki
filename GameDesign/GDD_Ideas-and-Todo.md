> See [Character Roster](GDD_Character-Roster) for existing characters, [Skill Tree Index](GDD_Skill_Trees.Characters) for current node inventory.

## Character Sheet Fixes (Seraphina)

- [ ] Use English text instead of Japanese on the sheet
- [ ] Add CC license and "Created by Gemini" credit
- [ ] Halberd attachment: rear view shows it not tied to anything; fix straps/harness
- [ ] Halberd head: front view missing the axe+spear blade — needs redraw
- [ ] "Polished speciales" — fix garbled description text
- [ ] Redundant pouch/sack (utility + potion) — consolidate into single dimensional item box

## New Character Proposals

### Suggestion 1: Scout / Ranger
**Role:** Reconnaissance, intel, enemy tracking, map traversal.
**Branches:**
- Scouting — vision range, enemy path prediction, wave composition preview, hidden path discovery
- Traps (advanced) — tripwires, snares, caltrops (complements Serafina's alarm traps with non-lethal slowing)
- Long-range — sniper rifle, signal flares (reveal area), tracking darts (debuff + shared vision)
**Cross-deps:** Provides intel to Elara (better supply routing), Serafina (pre-alert for infiltrators), Maou (bonus damage vs tracked targets). Requires Lila's Strategic Positioning.
**Fills gaps:** Scouting/intel (#1), Anti-air (via long-range branch, #10)

### Suggestion 2: Enchanter / Runemaster
**Role:** Magical enhancement of weapons, armor, towers, and units via runes and sigils.
**Branches:**
- Rune Crafting — place persistent runes on battlefield (damage, slow, silence zones independent of towers)
- Enchanting — imbue towers with elemental damage (fire, ice, lightning); weapon enchants for staff/autonomous units
- Sigil Network — connect runes into chains that trigger combos (sigil A + sigil B = explosion)
**Cross-deps:** Requires Gemama's Masterwork Socket for rune-etched gem settings. Requires Lila's Tower Frame for augment slots. Provides enchantments boosting Maou's elemental damage.
**Fills gaps:** Rune magic (#2), Enchanting (#4), Terrain via rune placements (#11)

### Suggestion 3: Chef / Quartermaster
**Role:** Food buffs, morale, temporary combat boosts, secondary economy layer.
**Branches:**
- Cooking — pre-wave feasts grant temporary stat buffs (ATK, DEF, speed, max HP) to all allies
- Preservation — rations extend between-wave durations, reduce spoilage, lengthen buff uptime
- Morale — higher morale increases staff production speed, reduces fear effects, unlocks desperate measures
**Cross-deps:** Requires Nia's Mass Production for bulk food prep. Requires Elara's Supply Chain for food distribution. Morale boosts Maou's Command Voice effectiveness.
**Fills gaps:** Food buffs (#8), Morale system (#14)

### Suggestion 4: Necromancer / Spirit Binder
**Role:** Reanimate fallen enemies, bind spirits to towers, sacrifice units for effects.
**Branches:**
- Reanimation — fallen enemies rise as temporary allied units with degraded stats
- Spirit Binding — bind souls to towers for bonus effects (life leech, death burst, spectral attack)
- Sacrifice — destroy own units for powerful one-time effects (area heal, massive damage, resource refund)
**Cross-deps:** Requires Nia's Chemical Cascade (necromantic compound stabilization). Requires Bunnira's Maseki Core Calibration (spirit-to-machine interface). Corpse fuel reduces maseki costs for Gemama's forge.
**Fills gaps:** Organic summoning (#3), Necromancy (#9), partially Weather via spectral storms (#15)

### Suggestion 5: Geomancer / Terrain Master
**Role:** Battlefield manipulation, wall construction, chasm creation, environmental hazards.
**Branches:**
- Earth Shaping — raise walls, create pits, funnel enemies through chokepoints
- Weather — fog (reduce enemy accuracy + vision), rain (extinguish fire, slow lightning), quicksand (root enemies)
- Tectonic — earthquakes (stun all ground enemies), fissures (instant-kill line)
**Cross-deps:** Requires Lila's Structural Reinforcement for terrain stability. Requires Gemama's Alloy Smelting for earth-boring tool tips. Amplifies Bunnira's Tesla Field and Nia's Poison Smoke zone control.
**Fills gaps:** Terrain manipulation (#11), Weather independent of Maou (#15), partially Dimensional via earth portals (#13)

### Suggestion 6: Chronomancer / Time Mage
**Role:** Temporal manipulation, cooldown reduction, speed control, prediction.
**Branches:**
- Haste — boost ally attack speed, movement speed, tower fire rate
- Slow — reduce enemy attack speed, projectile speed, movement speed
- Rewind — restore tower HP/ammo to previous state, undo unit deaths (limited), reset ability cooldowns
**Cross-deps:** Requires Elara's Automation Matrix for temporal synchronization. Requires Bunnira's Capacitor Bank for time-energy conversion. Extends Maou's Calamity Form duration and reduces global cooldowns.
**Fills gaps:** Time manipulation (#6), partially temporal "portals" (#13)

## Identified Dimension Gaps (No Existing Node Covers)

| # | Missing Dimension | Closest Existing |
|---|---|---|
| 1 | Scouting / Recon / Intel | Serafina's Alarm System (reactive, not proactive) |
| 2 | Rune Magic / Sigil Crafting | Gemama's Diamond Socketing (physical gems only) |
| 3 | Beast Taming / Organic Summoning | Bunnira's Golem Frame (mechanical only) |
| 4 | Enchanting / Magic Item Crafting | Gemama's Masterwork Socket (physical gems only) |
| 5 | Currency / Economy Specialist | Elara (resource efficiency, not gold/economy) |
| 6 | Time Manipulation | Elara's Cooldown Reduction (mild, 10-20%) |
| 7 | Dedicated Siege Commander | Bunnira (siege nodes bundled with golems/lightning) |
| 8 | Chef / Food Buffs | Nia's Potions (healing only, no food) |
| 9 | Necromancy / Undead | Maou's Rebirth (ally revive, not enemy reanimating) |
| 10 | Anti-Air / Flying Defense | None |
| 11 | Terrain Manipulation | Lila's Barrier Field (projected shield, not terrain) |
| 12 | Allied Stealth / Invisibility | Serafina (reveals enemy stealth, not allied) |
| 13 | Dimensional / Portal Magic | Serafina's Pincer Attack (self-teleport only) |
| 14 | Morale / Faction / Diplomacy | None |
| 15 | Weather (non-Maou) | Maou's Storm Generator (self-only, T4 gated) |

## Core Gameplay Ideas

### Hazards & Terrain
- **Sappers** — enemy type that targets infrastructure; requires counter-strategy
- **Caltrop droppers** — area denial deployables that slow/damage enemies on contact
- **Traps** — pit traps, spike traps, snare traps (expand beyond Serafina's alarm system)
- **Poison strength multiplier** — stacking poison damage amplification mechanic (synergizes with Nia's Toxin branch)

### Teleportation & Multi-Screen Movement
- **Teleporter pads** — player-placed teleporters linking screens; instant travel between connected points
- **Enemy pit teleporters** — teleport enemies into insta-kill pits (terrain hazard synergy)
- **Scenario travel**: next scenario is 5 screens away north. Player can either:
  - Walk the full distance (towers on intermediate screens engage passing enemies)
  - Teleport directly to the 6th screen starting point
  - Strategy: teleport first to set up/replenish/upgrade on screen 6, then let screen 5's towers catch anything that slips through, then slow-push forward
- **Maseki teleporter** — teleport mined maseki directly to your location instead of hauling it physically
- **Waypoint system** — set routes for autonomous maseki haulers so they avoid danger and unload at designated storage

### Maseki Transport Progression

**Tech tiers** (global upgrade path, not character-specific):
1. **Hauler (early)** — basic worker foot-hauls maseki from mine to storage/towers; slow, vulnerable
2. **Maseki Cart (mid)** — horse/cart vehicle; faster, more capacity, slightly tougher
3. **Maseki Train (late)** — rail system; high capacity, predictable route, requires track laying
4. **Linear-Motor Train (advanced)** — frictionless maglev; very fast, silent, energy-efficient
5. **Maseki Teleporter (endgame)** — instantaneous point-to-point maseki transfer; no travel time, no risk

**Skill branch: Logistics Transport** — proposed cross-character branch available to Nia, Bunnira, Gemama, and Lila (the 4 core support staff). Each contributes a unique unlock:

| Node | Unlock | Owner |
|---|---|---|
| Basic Hauling | Unlock hauler unit | Nia (chemical preservation for en-route maseki) |
| Cart Framework | Unlock maseki cart + track waypoints | Bunnira (clockwork axle, gear coupling) |
| Rail Forging | Unlock train rails + locomotive | Gemama (rail steel, forged wheels) |
| Route Planning | Unlock optimized routes, waypoint chains, auto-scheduling | Lila (surveying, structural reinforcement for bridges/trestles) |
| Linear Motor Drive | Upgrade train to frictionless maglev | Bunnira (copper winding, capacitor bank tech) |
| Maseki Teleport Array | Unlock instantaneous teleporter pads | Lila (barrier field phase modulation) + Bunnira (capacitor discharge) |
| Maseki Preservation | Reduces maseki decay/loss during transport | Nia (toxin refinement → stabilization compounds) |
| Armored Hauler | Hauler/cart gains armor vs sapper attacks | Gemama (armor plating) |

**Cross-deps:** Each node requires the previous tier + the owning character's relevant skill tree level. Teleporter requires Lila Barrier Field Lv3 + Bunnira Capacitor Bank Lv3.

### Tower Ammo / Fuel Gauge & Reload Mechanic

- **Gauge-bar system**: every tower and defense has a visible ammo/fuel gauge (like a fuel tank in a car). Tower fires until gauge empties, then must be reloaded before it can fire again.
- **Reload cycle**: hauler/cart/train visits tower and refills its maseki container. Reload time depends on container size vs transport throughput.
- **Tech progression**:
  - Early: small container (frequent reloads, hauler keeps busy)
  - Mid: larger container upgrade (more shots per fill, longer intervals between reloads)
  - Late: super-capacity reservoir + high-speed teleporter refill (near-continuous fire)
- **Strategic layer**: player must manage reload schedules — a tower running dry mid-wave is a breach risk. Overlapping reload windows between towers is a failure cascade.
- **Synergy**: Larger containers = less hauler micro but bigger upfront maseki investment. Elara's Logistics branch can auto-schedule reloads; Bunnira's Capacitor Bank can buffer emergency refills.

### Transport Fuel Economy (Maseki Consumes Maseki)

- **Transports burn maseki to move**: haulers, carts, trains, and even teleporter arrays consume a portion of their carried maseki as fuel. A train hauling 100 maseki might burn 10 getting from mine to base — net delivery is 90.
- **Stranded transports**: if a transport runs out of fuel mid-route, it stops in place. Stranded carts/trains block tracks and become targets for sappers. Player must send a rescue hauler with emergency fuel or risk losing the shipment + the vehicle.
- **Refueling stations**: unlockable structures placed along transport routes. Transports auto-dock and refill a small reserve tank from a local maseki buffer. Stations need their own maseki stockpile delivered by... lower-tier transports (turtles all the way down).
- **Railroad still needs fuel**: even the advanced linear-motor train and teleporter array consume maseki — teleporter might use maseki as a phase-conduction medium (low consumption but still non-zero). No truly free transport; the cost just shrinks per unit moved as tech advances.
- **Tier fuel efficiency**:
  - Hauler: burns 15% of carried load per trip (inefficient, but cheap to build)
  - Cart: burns 10%
  - Train: burns 5% (economy of scale)
  - Maglev: burns 2%
  - Teleporter: burns 1% (fixed cost per use, not distance-based)
- **Gameplay tension**: expand mine → need more transports → transports consume more maseki → less net maseki for towers → need bigger mine or better efficiency tech. Classic Factorio-esque feedback loop.
- **Emergent strats**: 
  - Build refueling stations closer to mines so long-haul trains don't eat their own cargo
  - Sacrifice a full hauler as emergency fuel cache for stranded main convoy
  - Buffer storage at refueling stations doubles as emergency tower ammo reserve

### Economy & Progression
- **Mid-game gacha purchasing** — gacha unlocks available mid-run as a resource sink
- **Dismantle tower / scrap refund** — break down placed towers for partial resource return (enables pivoting strategies)
- **Save points** — checkpoints between screens; allow save/load to experiment with strategies
- **Maseki storage facilities** — buildable storage depots (e.g., on screen 5 or at the entrance of screen 6) to stockpile maseki locally
- **Hauler workers** — non-combat units that ferry maseki from storage to individual towers; reduces player micro

## Structural Notes

- **Gemama** is the most depended-on character (6 cross-entity requirements from 4 characters) — forge investment unlocks Nia, Bunnira, Lila, and Serafina simultaneously
- **Maou tier gates** (T3, T4, T5, T7) are hard walls on multi-character progression
- **Fheem** and **Serafina** are leaf nodes in the dependency graph — zero cross-entity outbound requirements
- **Maseki divide**: Nia, Bunnira, Gemama, Lila, Maou compete for maseki; Fheem, Elara, Serafina consume zero
