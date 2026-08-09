# GDD: Bots & Drones

> Canonical design document for **all autonomous constructs** in SSTD — every manufactured, non-organic helper in the game. This page is the umbrella; the helper NPC classes (repairers, healers, haulers) are specified in detail in [Helper Bots](GDD_Gameplay.Helper-Bots).

## Definition

- **Nothing organic in the field.** The only organic beings in SSTD are the village NPCs (support specialists, maids, the fairy), the 魔王, and the [冒険者 exception](GDD_Gameplay.Towers#guild-hall--冒険者-gacha-heroes). **Every mobile entity, guard, and field unit is a bot or drone powered by 魔石.** There are no organic soldiers, guards, or generic adventurers deployed in battle — the 冒険者 (hired Gacha Heroes) are the sole exception, and they fight surrounded by their own bot retinue.
- **Bot** — any manufactured, autonomous, non-organic entity that operates on 魔石 and has an HP bar as *structural integrity* rather than life. Bots are built, not born; they serve as utility, logistics, and combat assets.
- **Golem — the umbrella term.** Every bot, drone, and mobile machine (catapult, ballista, trebuchet, tank, cart, train) is a golem: a 魔石-powered autonomous construct. A 魔石 core *is* the animating principle — the reason a catapult rolls or a tank treads is that it is animated as a golem. Craftsmanship identity comes from the specialist's signature material: バニラ **mecha**, ニア **stone** (錬金術), リラ **tree**, ゲママ **魔銀** (mythril).
- **Fairy blessing.** A crafted golem is a **mindless robot-machine** — it does exactly what it is told. フィーム's blessing is the **final touch** that makes a *special* golem personal, willful, and life-like. Only special bots and drones are blessed (companion-class golems) — mass-produced units stay soulless.
- **Drone** — a bot with a **hovering/airborne** form factor (repairers, menders, scouts). **Ground bots** use wheels, legs, or tracks (haulers, watchers, shield-golems). Form factor is a locomotion/visual property, not a different ruleset — every bot shares the same fuel, HP, and repair rules.
- Bots are not "alive." There is no bot permadeath and no bot-triggered Game Over. A destroyed bot can be replaced, repaired, or rebuilt.

## Bot Taxonomy

| Branch | Form Factor | Examples | Spec |
|---|---|---|---|
| **Hover drones** | Airborne, hovering | Repairer-drone, Healer-drone, Scout-watch | [Helper Bots](GDD_Gameplay.Helper-Bots) |
| **Hauler bots** | Ground (wheels/tracks) | Hauler-bots, supply carts, mineral mules | [Helper Bots](GDD_Gameplay.Helper-Bots), [Transport & Logistics](GDD_Gameplay.Transport) |
| **Mobile weapons** | Ground (tracks/wheels) | Catapult, Ballista, Trebuchet, Tank, Golem | [Combat & Defense Mechanics](GDD_Combat-Mechanics) |
| **Mage-bots** | Ground (walker) or hover | Mobile debuff tower (Slow-bot, Poison-bot, Freeze-bot, Teleport-bot) | [Bots & Drones § Mage-bots](#mage-bots-mobile-debuff-towers) |
| **Shield-bot / stone-golem** | Ground (walker) | Shield-bot (Nia stone-golem) | [Helper Bots § Shield-Bot](GDD_Gameplay.Helper-Bots#shield-bot--stone-golem) |
| **Stationary constructs** | Static | Tower casings, refinery machines, refuel stations, teleporter pads | [Towers](GDD_Gameplay.Towers), [Economy](GDD_Gameplay.Economy) |
| **Golem frame** | Walker | Gear Golem (boss encounter) | [バニラ Skill Tree](GDD_Skill_Trees.Characters.Bunnira) |
| **Companion bots** | Singular, unique | Fairy Recon Drone (フィーム), Luck-bots (エララ/セラフィナ) | [Helper Bots § Companion Bots](GDD_Gameplay.Helper-Bots#companion-bots-fairy--maids--exactly-one-kind-each) |

> Every row above is a **bot** under the umbrella: manufactured, HP-based, 魔石-fueled, repairable. "Organic" applies only to 魔王, support specialists, beasts, 冒険者, and enemies.

### Production Line Distinction

Bots split into two production classes (see [Helper Bots § Companion vs Factory-Line](GDD_Gameplay.Helper-Bots#companion-bots-vs-factory-line-worker-bots)):

- **Companion bots** — singular per maid (エララ's Luck-bot, セラフィナ's sentinel); handcrafted, personal, unique.
- **Factory-line worker bots** — Specialist-owned batches (Warcraft-Peon style), themed per craft; population is a balance lever (see [Bot Budget & 魔石 Economy Balance](GDD_Gameplay.Helper-Bots#bot-budget--魔石-economy-balance)).

## Mage-bots (Mobile Debuff Towers)

A **mage-bot** is a mobile, tower-like debuff emplacement that **convoys with the mobile weapons** (catapults, ballistas, trebuchets) instead of firing projectiles itself. It is the "mobile tower" equivalent fought with casting rather than ordnance:

- **Role**: applies **status/debuff casts** — **slow**, **poison**, **freeze**, and **teleport** — the same element categories a [tower](GDD_Gameplay.Towers#elemental-attack-types) applies, but mobile and proximity-based instead of a fixed emplacement.
- **Convoy behavior**: stays within the mobile-weapon formation's radius (see [Guard Radius](GDD_Gameplay.Towers#ranges)); casts on targets the weapons decide to engage; never leads the push, never advances alone.
- **Height**: same overall shape/size as standard bots (**1.5 tiles** / 48px drawn), so it reads as a field unit, not a structure. It is *tower-like in function*, not in silhouette.
- **Fuel/HP**: standard bot rules (魔石 fuel, HP as integrity, repairable, hauler-recovery) — see [Unified Bot Rules](#unified-bot-rules-applies-to-all-bots).
- **Build**: produced on the factory line, バニラ enabling the casting core, ニア supplying the reactive compounds (ice/poison) — see [Bot Manufacturing](#bot-manufacturing--deployment).

### Mage-bot cast ↔ tower element mapping

| Cast | Effect | Tower element equivalent |
|---|---|---|
| **Slow** | Movement debuff (duration-limited) | Ice / slow family |
| **Poison** | DoT, stacking | Poison family (DOT) |
| **Freeze** | Freeze/slow + attack-speed reduction | Ice family |
| **Teleport** | Warps target away (displacement) | Random Teleport (see [element table](GDD_Gameplay.Towers#elemental-attack-types)) |

> A mage-bot typically mounts **one element per cast**; stacking elements costs 魔石 modules (see [Element Affinity](GDD_Gameplay.Towers#elemental-attack-types)). A specialist ゲママ can forge a multi-element heavy mage-bot.

## Scale & Height Reference

Scale is defined in **drawn height (tiles/px)**; footprint (collision) is a separate property (see [Unified Bot Rules](#unified-bot-rules-applies-to-all-bots) and [Entity Bounding Box](../TechnicalDesign/TDD_Physics.md#entity-bounding-box)). Default entity sprite size is 1.5 tiles ([SpriteSet](../TechnicalDesign/TDD_SpriteSet.md#entity-sprite-metadata)). `1 tile = 32px` (`grid.tile_width_in_pixels` / `grid.tile_height_in_pixels`).

| Entity | Drawn height | px @ 32px/tile | Notes |
|---|---|---|---|
| **Critter / familiar** (mini recon) | 0.5 tile | 16 | Hover micro-drone silhouette |
| **Standard bot / drone / mage-bot** | **1.5 tiles** | 48 | Base unit silhouette (incl. companion bots) |
| **Mobile weapon** (ballista, catapult) | 1.5–2 tiles | 48–64 | Wide art |
| **Stone golem (Shield-bot)** | **2–2.5 tiles** | 64–80 | Taller than standard bots, bulky |
| **Tower** | **2.5 tiles** | 80 | Tallest defensive silhouette |
| **Trebuchet (siege)** | 2.5 tiles | 80 | Tall, wide art |

> **Rationale**: standard bots (incl. mage-bots) stay at 1.5 tiles so they read as **units, not dots** — a 1-tile bot at 32px still reads, but the mass of small drones means we keep them in one silhouette band. The stone-golem shares tower-scale visual weight (mobile tower silhouette).

### Height Chart (PNG — renders everywhere)

![Entity Height Chart](GameDesign/assets/scale_height_chart.png)

<details>
<summary>SVG source (editable `GameDesign/assets/scale_height_chart.svg`)</summary>

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="680" viewBox="0 0 1240 680" font-family="sans-serif">
  <rect x="0" y="0" width="1240" height="680" fill="#ffffff"/>
  <text x="30" y="40" font-size="26" font-weight="bold" fill="#1f2328">SSTD — Entity Height Chart</text>
  <text x="30" y="66" font-size="13" fill="#57606a">Drawn silhouette height. 1 tile = 32 px in-game; chart renders 1 tile = 70 px. Collision footprint separate (1×1).</text>
  <line x1="90" y1="390" x2="90" y2="600" stroke="#8b949e" stroke-width="2"/>
  <line x1="90" y1="565" x2="1230" y2="565" stroke="#d0d7de" stroke-width="1" stroke-dasharray="6 4"/>
  <line x1="90" y1="530" x2="1230" y2="530" stroke="#d0d7de" stroke-width="1" />
  <line x1="90" y1="495" x2="1230" y2="495" stroke="#d0d7de" stroke-width="1" stroke-dasharray="6 4"/>
  <line x1="90" y1="460" x2="1230" y2="460" stroke="#d0d7de" stroke-width="1" />
  <line x1="90" y1="425" x2="1230" y2="425" stroke="#d0d7de" stroke-width="1" stroke-dasharray="6 4"/>
  <line x1="90" y1="390" x2="1230" y2="390" stroke="#d0d7de" stroke-width="1" />
  <line x1="20" y1="600" x2="1240" y2="600" stroke="#1f2328" stroke-width="3"/>
  <rect x="161.7" y="565" width="120" height="35" rx="10" fill="#6e7781"/>
  <text x="221.7" y="551" font-size="13" font-weight="bold" text-anchor="middle" fill="#1f2328">Critter / familiar</text>
  <text x="221.7" y="624" font-size="12" text-anchor="middle" fill="#57606a">0.5 tile · 16px</text>
  <rect x="345" y="495" width="120" height="105" rx="10" fill="#58a6ff"/>
  <text x="405" y="481" font-size="13" font-weight="bold" text-anchor="middle" fill="#1f2328">Standard bot / drone / mage-bot</text>
  <text x="405" y="624" font-size="12" text-anchor="middle" fill="#57606a">1.5 tiles · 48px</text>
  <rect x="528.3" y="460" width="120" height="140" rx="10" fill="#d29922"/>
  <text x="588.3" y="446" font-size="13" font-weight="bold" text-anchor="middle" fill="#1f2328">Mobile weapon (ballista/catapult)</text>
  <text x="588.3" y="624" font-size="12" text-anchor="middle" fill="#57606a">1.5–2 tiles · 48–64px</text>
  <rect x="711.7" y="460" width="120" height="140" rx="10" fill="#8250df"/>
  <text x="771.7" y="446" font-size="13" font-weight="bold" text-anchor="middle" fill="#1f2328">Stone golem (Shield-bot)</text>
  <text x="771.7" y="624" font-size="12" text-anchor="middle" fill="#57606a">2–2.5 tiles · 64–80px</text>
  <rect x="895" y="425" width="120" height="175" rx="10" fill="#e5533b"/>
  <text x="955" y="411" font-size="13" font-weight="bold" text-anchor="middle" fill="#1f2328">Tower</text>
  <text x="955" y="624" font-size="12" text-anchor="middle" fill="#57606a">2.5 tiles · 80px</text>
  <rect x="1078.3" y="425" width="120" height="175" rx="10" fill="#cf222e"/>
  <text x="1138.3" y="411" font-size="13" font-weight="bold" text-anchor="middle" fill="#1f2328">Trebuchet (siege)</text>
  <text x="1138.3" y="624" font-size="12" text-anchor="middle" fill="#57606a">2.5 tiles · 80px</text>
</svg>
```

</details>

## Unified Bot Rules (applies to all bots)

All bot classes (drones, haulers, mobile weapons, golem frames) follow the **Autonomous Vehicles / Machinery** rules in [RPG Attribute Engine § Entity Type Leveling Rules](GDD_RPG-Attribute-Engine#entity-type-leveling-rules), plus this umbrella:

1. **Fuel — 魔石**: bots burn 魔石 to operate. Zero fuel = hard-stop (inert, movable only via haul-back).
2. **HP as integrity**: HP represents material damage. 0 HP = destroyed (replaceable via factory). Damage is repairable.
3. **No leveling**: no ExP, no field level-up; stats are fixed at the factory. Upgrades happen at the workshop/factory before deployment.
4. **No stamina**: bots operate indefinitely on fuel (no fatigue).
5. **Auto-replenish**: bots refuel automatically when passing within refuel range of a refuel station or depot.
6. **Bot-to-bot repair**: repairer-bots can repair any damaged/inert bot; healer-bots repair organic allies only.
7. **Recovery**: an out-of-fuel bot can be towed/hauled by a hauler-bot back to a refuel station/depot.

The concrete helper-class behaviors are specified in [Helper Bots](GDD_Gameplay.Helper-Bots); the fuel economy math lives in [Transport & Logistics](GDD_Gameplay.Transport) and the refuel station config in [TDD_Transport-Infrastructure](../TechnicalDesign/TDD_Transport-Infrastructure).

## Bot Manufacturing & Deployment

- Bots are designed and manufactured by **バニラ (Clockwork Engineer)** through her autonomous machinery line, with ゲママ forging structural components and リラ/ニア contributing enabling branches (transport, energy, chemical). See [バニラ Skill Tree](GDD_Skill_Trees.Characters.Bunnira) (Clockwork / Lightning / Autonomous Machinery).
- **Bots are manufactured at the factory/workshop** and **programmed/trained at the Training Center** for role specialization. The Training Center's [support-bot formulas](../TechnicalDesign/TDD_Training-Center) derive a bot's role level from the support characters that sponsor it — it is a **programming/training line for bots**, not a human-staff academy. See [Training Center (TDD)](../TechnicalDesign/TDD_Training-Center).
- A produced bot becomes an **entity instance** in the world ([TDD_Entity-Instance-System](../TechnicalDesign/TDD_Entity-Instance-System)).

> **Reconciliation with Training Center**: [TDD_Training-Center](../TechnicalDesign/TDD_Training-Center) describes support-bot roles (weapon repair, thief, scout, guard/mercenary) with `repairBotCount`. Under this GDD, **the repair craft and the production line are one and the same** — every "staff", repairer, or helper on and around the field is a bot. There is **no organic apprentice line** anywhere in SSTD:
> - **Bots** (this page + Helper Bots): any manufactured rig — drone/golem/hauler — HP-based, repairable by repairer-bots.
> - **Repair craft** (Weapon Repair Bots, ゲママ-programmed): the repair *craft* system housed in [Support-Bot Repair System](GDD_Repair-Bots) / [TDD_Repair-System](../TechnicalDesign/TDD_Repair-System).

## Strategic Impact

- Bots add a logistics/automation layer to the economy loop — drones remove micro-management, but their fuel demand competes with the tower budget (see [Economy](GDD_Gameplay.Economy)).
- Bot-heavy arms = smoother economy but more infrastructure for sappers to target (see [Hazards & Terrain](GDD_Gameplay.Hazards)).
- Bot destruction returns a partial scrap refund (see [Economy § Dismantle](GDD_Gameplay.Economy#dismantle--scrap-refund)).
- バニラ level gates bot production tier and refuel station capacity (see [Helper Bots § Engineer Scaling](GDD_Gameplay.Helper-Bots#refuel-station-capacity--engineer-scaling)).

## Open Questions

| # | Question | Default |
|---|---|---|
| D1 | Do destroyed bots drop/return 魔石 scrap? | Partial refund via dismantle |
| D2 | Do enemy factions field their own bots under the same taxonomy? | Yes — shared genus, different owners |

## See Also

- [Helper Bots (GDD)](GDD_Gameplay.Helper-Bots) — concrete spec for repairer/healer/hauler helper NPCs (drones & ground)
- [Transport & Logistics (GDD)](GDD_Gameplay.Transport) — fuel economy, refuel stations, stranded transports
- [Refuel Infrastructure (TDD)](../TechnicalDesign/TDD_Transport-Infrastructure) — refueling config, hauler tiers
- [RPG Attribute Engine](GDD_RPG-Attribute-Engine) — autonomous leveling rules
- [Combat & Defense Mechanics](GDD_Combat-Mechanics) — autonomous weapons, projectile types, 魔石
- [Towers & Defense](GDD_Gameplay.Towers) — disabled/repair/capture, shield mechanics
- [バニラ Skill Tree](GDD_Skill_Trees.Characters.Bunnira) — 魔石 cores, golems, autonomous machinery
- [Economy (GDD)](GDD_Gameplay.Economy) — depots, processing, dismantle/scrap
- [Training Center (TDD)](../TechnicalDesign/TDD_Training-Center) — support-bot programming/training line (levels = f(support characters))
- [Repair System (TDD)](../TechnicalDesign/TDD_Repair-System) — repair formula

---

*Umbrella page for manufactured helpers signed off by player: helper NPCs = bots/drones, fuel-based, HP-based.<br>Polish/typo pass desirable, but content intent is final.*