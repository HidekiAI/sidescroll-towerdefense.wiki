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

These ideas have been documented in dedicated game design pages. See:

- [Hazards & Terrain](GDD_Gameplay.Hazards) — sappers, caltrops, traps, poison multiplier
- [Teleportation & Multi-Screen](GDD_Gameplay.Teleportation) — teleporter pads, waypoints, scenario travel
- [Transport & Logistics](GDD_Gameplay.Transport) — maseki transport tiers, fuel economy, refueling stations, stranded transports
- [Tower Ammo / Reload](GDD_Gameplay.TowerReload) — gauge-bar, container progression, reload scheduling
- [Economy](GDD_Gameplay.Economy) — storage depots, dismantle/scrap, save points, gacha

## Structural Notes

- **Gemama** is the most depended-on character (6 cross-entity requirements from 4 characters) — forge investment unlocks Nia, Bunnira, Lila, and Serafina simultaneously
- **Maou tier gates** (T3, T4, T5, T7) are hard walls on multi-character progression
- **Fheem** and **Serafina** are leaf nodes in the dependency graph — zero cross-entity outbound requirements
- **Maseki divide**: Nia, Bunnira, Gemama, Lila, Maou compete for maseki; Fheem, Elara, Serafina consume zero
