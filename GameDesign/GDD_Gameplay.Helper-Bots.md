# GDD: Helper Bots (Repairers, Menders, Haulers)

> Design intent: every "helper NPC" in SSTD — repairers, menders, haulers, and similar supporting workers — is a **bot**, not a living being. This page is the canonical source for what they are, how they behave, and how they stay operational.

## Core Principle

- **All helper NPCs are bots.** Repairers, menders, haulers, and other support units are manufactured, autonomous machines — **hovering drones** (repairers, menders) or **wheeled/tracked ground units** (haulers). There are no organic, staff-like helper NPCs roaming the battlefield.
- **They are not "alive".** They are HP-based constructs. Their HP represents structural/machine integrity, not life. There is no permadeath for bots and no permadeath-triggered Game Over when one is destroyed — a destroyed bot can be replaced, repaired, or rebuilt. This differs sharply from organic Support Specialists (see [RPG Attribute Engine § Entity Type Leveling Rules](GDD_RPG-Attribute-Engine#entity-type-leveling-rules)).
- **Humanoid-shaped NPCs are still bots.** Even a bot given a humanoid casing is a machine — HP-based, fuel-burning, repairable. Appearance does not imply life; all of them are clockwork/魔石-driven constructs built by [バニラ (Engineer)](GDD_Skill_Trees.Characters.Bunnira)'s autonomous machinery line.
- **Nothing organic in the field.** The only organic beings are the village NPCs and the 魔王. Every mobile entity, guard, and field unit is a bot/drone. Consequently the role formerly called "healer" is split into **repairer** (structure HP of bots) and **mender** (HP of organic NPCs/魔王 when they enter combat). See [Bots & Drones § Definition](GDD_Gameplay.Bots-Drones#definition).

## Bot Helper Roster (by Role)

| Bot | Form Factor | Role |
|---|---|---|
| **Repairer-bot** | Hovering drone | Restores HP and refuels 魔石 on damaged/disabled machines (towers, vehicles, other bots). See [TDD_Repair-System](../TechnicalDesign/TDD_Repair-System) for the repair formula. |
| **Mender-bot** | Hovering drone | Restores HP on organic NPCs/魔王 when they enter the field (the former "healer" role). Bots cannot mend themselves. |
| **Hauler-bot** | Ground unit (cart/track) | Ferries 魔石 between mines, depots, refuel stations, and towers. Replenishes refuel stations. |
| **Shield-bot** | Ground walker (stone-golem) | High-tier defensive bot — damage absorption then HP soak. See [Shield-Bot (Stone-Golem)](#shield-bot-stone-golem). |
| **Other helper bots** | Drone or ground | Scavengers, cleaner-bots, watch-bots — same fuel/repair rules apply. |

> **Terminology change:** because no organic field units exist, the "healer" class is replaced by **repairer** (bot structure HP) and **mender** (organic NPC HP). ニア (Alchemist) remains the sole organic source of potion healing for the 魔王/party; mender-bots are the automated 魔石-driven analogue.

## Companion Bots vs Factory-Line Worker Bots

Every Specialist and Maid commands helper bots, but they are **not** produced the same way:

| Class | Owner | Count | Theming |
|---|---|---|---|
| **Companion bots** | Fairy (フィーム) and Maids (エララ, セラフィナ) | **Exactly 1 kind** — fairy and maids only have **one** bot each | Unique, handcrafted, personal, non-replaceable in flavor |
| **Factory-line worker bots** | Technologist Specialists (バニラ, リラ, ニア, ゲママ) | **Multiple kinds** — the bot roster grows from each Specialist's **skill tree** | Mass-produced, themed per craft, driven by skill-tree unlocks |

### Companion Bots (Fairy & Maids — exactly one kind each)

Fairy and the maids each command exactly one companion bot. The fairy and maids only have **one kind** of bot — the difference is the fairy's skill tree heavily enhances her single drone, while each maid's luck-bot is a fixed personal construct.

| Owner | Companion Bot | Buff Line |
|---|---|---|
| **フィーム (Fairy)** | **Recon Drone** | Recon + stealth-augment drone — the fairy's only bot. Hovers to scout; **stealth**: hovering atop a structure (e.g. a [teleporter post](GDD_Gameplay.Teleportation#teleporter-pads)) cloaks it from enemies. Her skill tree enhances this one drone; if destroyed, she can craft a new one but it takes **several turns**. |
| **エララ (Head Maid, younger)** | **Luck-bot (Economy)** | **Drop-item & gacha luck** — raises drop rates / loot quality and improves gacha fortunes. Ties into [Elara Skill Tree](GDD_Skill_Trees.Characters.Elara) (Logistics / Efficiency). |
| **セラフィナ (Battle Maid, elder)** | **Luck-bot (Combat)** | **Defense + offense luck** — battlefield boon: a small defensive bonus plus offense luck (vantage, better damage rolls/occasions). Ties into [Serafina Skill Tree](GDD_Skill_Trees.Characters.Serafina) (Perimeter CQC / Tactical Response). |

> All three companion bots (Recon Drone, two Luck-bots) are **companion-class bots**: singular, handcrafted, personal. The two Luck-bots buff thematically distinct axes — drop/gacha luck (エララ, economy) vs defense/offense luck (セラフィナ, combat). The fairy's Recon Drone is the stealth/recon companion instead of a luck-bot.

> **Fairy blessing:** companion-class bots are golems **blessed by フィーム** — her final touch makes them personal and willful rather than mindless robot-machines. Mass-produced factory-line bots are never blessed; that is what separates a companion from a disposable tool.

### Factory-Line Worker Bots (Technologists — Multiple, skill-tree-driven)

Technologist Specialists (**バニラ, リラ, ニア, ゲママ**) produce helper bots in batches and the **variety** of bot kinds they can field comes from their **skill trees** — more skill nodes = more bot kinds. All of them follow the same fuel/HP/repair rules; what differs is visual theme and unlocked variety:

| Specialist | Bot Theme | Skill-Tree-Driven Variety |
|---|---|---|
| **リラ (Forest Architect, Elf)** | Botanical — tree-stump body, root-like legs | Walking tree-stump drones with root legs; [Tree Golem](GDD_Skill_Trees.Characters.Lila) |
| **バニラ (Clockwork Engineer)** | Brass/gear — hovering drone | [Gear drones; Mecha Golem Frame → Heavy/Fast Mecha Golem; Tank; Catapult](GDD_Skill_Trees.Characters.Bunnira) — each from the Autonomous Machinery / Clockwork branches |
| **ニア (Alchemist / 錬金術師)** | Stone — alchemical (錬金術) stone-golem | [Stone Golem Frame → Shield-bot](GDD_Skill_Trees.Characters.Nia) — from the Alchemical Golems branch |
| **ゲママ (Blacksmith)** | Forge — 魔銀 forged golem | [魔銀 (mythril) Golem](GDD_Skill_Trees.Characters.Gemama) — high-armor heavy guardian |

> Confirmed: all four golem lines are decided — mecha (バニラ), stone (ニア), tree (リラ), 魔銀 (ゲママ). The Shield-bot is the anchor of ニア's line — see next section.

## Shield-Bot (Stone-Golem)

The **Shield-bot** is ニア's high-tier defensive bot, built as an **alchemical (錬金術) stone-golem** (**2–2.5 tiles / 64–80px drawn** — see [Scale & Height Reference](GDD_Gameplay.Bots-Drones#scale--height-reference)). It is both a **bot** (HP + 魔石 fuel) and a **shield**:

![Entity height chart (stone-golem at 2–2.5 tiles)](GameDesign/assets/scale_height_chart.png)

> PNG render. Editable source: [`GameDesign/assets/scale_height_chart.svg`](GameDesign/assets/scale_height_chart.svg) — collapsed block (see [Bots & Drones § Scale](GDD_Gameplay.Bots-Drones#height-chart-png--renders-everywhere)).

- **Damage absorption**: absorbs incoming damage up to its absorption reservoir **multiple times**; when absorption is exhausted (shield depleted / out of 魔石), it falls back to tanking with its **own HP** — its stone-golem frame can take hits directly.
- **High-cost construct**: requires skill investments across **three specialists** — ニア (stone-golem frame), plus ゲママ's armor line and the **Engineer's** magic-stone sockets — so its build is gated by multiple skill trees. Consequently it is a **high-level bot**, not a mass-produced peon.
- **Gacha rarity**: if Shield-bots appear in **[gacha](GDD_Progression-Gacha)**, they start at **Rare (R)** — with an **SR (Super Rare)** variant at 3-stone, attack-capable tier (below).

### Stone-Notching & Magic-Stone Sockets (Engineer's Hidden Addition)

A separate unlock from ニア's base line — the **Engineer's** skill tree can add **magic-stone sockets** to the stone-golem (fire stone, water stone, etc.) so the Shield-bot can **attack**, not merely block:

- **Up to 3 magic-stone notches** mounted on the golem.
- These elemental sockets come from バニラ's skill tree and are **somewhat hidden** — only discovered via a **special quest**.

### Shield-bot rarity tiers

| Tier | Notches | Capability | Gacha Rarity |
|---|---|---|---|
| Stone-golem (base) | 0 | Shield/absorb only | **Rare (R)** |
| Stone-golem w/ 1-2 stone notches | 1-2 | Shield + attack | **Rare (R)** *(decision pending — may hold at R or bump)* |
| **Stone-golem w/ 3 stone notches** | 3 | Full attack set (fire/water/etc) | **SR (Super Rare)** — and a hidden-quest unlock |

## Bot Budget & 魔石 Economy Balance

Factory-line bots are multiples-by-design, so their population is a real economic lever — not flavor. The player must balance three quantities:

```
net_魔石_income = mining_魔石_production − transport_fuel − tower_fuel − bot_fuel
```

- **Mining 魔石 production** — per-trip yield × miner/extraction throughput (see [Transport & Mining Extraction](GDD_Gameplay.Transport#skill-branch-mining-extraction), [Economy § Mining Models](GDD_Gameplay.Economy#mining--processing)).
- **Bot 魔石 consumption** — every bot burns 魔石 per operation/move (see [Fuel & Refuel Cycle](#fuel--refuel-cycle) below).
- **Bot count** — each factory-line batch adds N bots, each an ongoing fuel sink.

### Budgeting Rule (Design Intent)

- **Per-bot ROI**: a factory bot must pay back its own fuel cost (hauling more than it burns, repairing value ≥ refuel cost). A bot that barely moves but still burns 魔石 is a **net drain**.
- **Scale limit**: bot population is implicitly capped by sustainable mining output — over-budgeting bots starves towers/transport of 魔石; under-budgeting stalls replenishment of refuel stations and repairs.
- **"Peon ratio"**: the designer's default tuning target is that bot operating cost is a *meaningful but minority* share of mining production (e.g., ~10-25% at defaults), leaving the rest for towers/upgrades — subject to GM-config tuning, not a fixed GDD number. **Default values live in [TDD_Transport-Infrastructure](../TechnicalDesign/TDD_Transport-Infrastructure) / [GM Config](../TechnicalDesign/TDD_GM-Config).**
- **Balance consequence**: growing bots requires growing mining (or transport efficiency), otherwise the whole loop starves — a first-order strategy tension that sits beside the [Gameplay Tension](GDD_Gameplay.Transport#gameplay-tension) feedback loop.

## Fuel & Refuel Cycle

Every bot runs on **魔石** and consumes it as it operates (movement, repair, heal, haul). This follows the same fuel economy as all autonomous machinery in [Combat & Defense Mechanics § Special Tier 魔石](GDD_Combat-Mechanics#special-tier-魔石) and [Transport & Logistics](GDD_Gameplay.Transport#transport-fuel-economy-魔石-consumes-魔石).

### Auto-Replenish on Passing a Refuel Station / Depot

- Bots **auto-replenish every time they pass by a refuel station or depot** — no manual action, no dock/undock dance.
- Any bot crossing within refuel range of a station or depot refills its fuel gauge up to the station's current capacity (config `refuel_rate` / `refuel_range` in [TDD_Transport-Infrastructure § Refueling Stations](../TechnicalDesign/TDD_Transport-Infrastructure#refueling-stations)).
- A bot that reaches the station **while the station buffer is empty** cannot refuel there — it must route to another station/depot or be rescued.

### Hauler-Bots Replenish the Refuel Stations

- **Hauler-bots keep refuel stations stocked.** Stations have a local 魔石 buffer that empties as bots refuel from them; hauler-bots deliver 魔石 from mines/processing/depots to top the buffer back up ("turtles all the way down" — see [Transport & Logistics](GDD_Gameplay.Transport#transport-fuel-economy-魔石-consumes-魔石)).
- A station with a full buffer accepts no more deliveries; a station at 0 cannot refuel anything.
- Hauler-bots themselves burn 魔石 while hauling, so a hauler delivering to a far station may need to refuel at the very station it is stocking — this is intended and creates the refuel-loop economy.

### Out-of-Fuel Recovery

- A bot whose fuel hits 0 **stops in place** (malfunctions) — it is HP-intact but immobile and cannot operate.
- **Hauler-bots can haul out-of-fuel bots** (and other disabled machines) back to a refuel station/depot. This is the bot-equivalent of the stranded-transport rescue in [TDD_Transport-Infrastructure § Stranded Transport](../TechnicalDesign/TDD_Transport-Infrastructure#stranded-transport).
- Hauling costs 魔石 and blocks the hauler's cargo bay while towing.

### Refuel Station Capacity & Engineer Scaling

- **Each refuel station has a capacity** (max 魔石 buffer).
- **Capacity is upgradable and scales with the Engineer's level.** As バニラ (Engineer) advances her level, the player can upgrade stations to larger buffers. This is a **design intent** — the GDD-level rule is: station capacity tier = f(バニラ level). The exact per-level table belongs to [バニラ's skill tree](GDD_Skill_Trees.Characters.Bunnira) / the refueling-station config in [TDD_Transport-Infrastructure](../TechnicalDesign/TDD_Transport-Infrastructure#refueling-stations) (currently a static `refuel_station_capacity`, default 500 — to become level-scaled).

## Bot-to-Bot Support

Because bots are HP-based machines, **bots can service each other**:

- **Repairer-bots can repair malfunctioned repairer-bots.** A damaged or disabled repairer is serviced like any other machine — restore its HP and refuel it.
- **Mender-bots cannot repair bots** (they mend organic NPCs only). Bots take repairs, not mends.
- **Hauler-bots haul disabled bots** (out-of-fuel or destroyed-chassis) to a refuel station/depot for refuel/repair.
- There is no bot hierarchy — any bot can be a repair target for a repairer-bot; there is no "healer of healers" — that is what the repairer-bot is for.

## Leveling Rules

Bots follow the **Autonomous Vehicles / Machinery** rules in [RPG Attribute Engine](GDD_RPG-Attribute-Engine#autonomous-vehicles--machinery-no-level-up):

- Have **HP** and a **魔石 fuel gauge**. No INT, no STA.
- **Gain zero ExP** — cannot level up in the field. Stats are fixed from the factory.
- Cannot self-repair or self-refuel. Must be repaired (repairer-bot) and refueled (station/depot).
- Upgrades happen at the factory/village before deployment.

```
    Hauler-bot  ──  delivers 魔石 ──▶  Refuel Station (buffer capacity ∝ Engineer level)
        ▲                                    │
        │                                    ▼ auto-refuel on pass
        │                              Repairer-bot / Mender-bot / Hauler-bot
        │                                    │
        └── tows out-of-fuel bots ◀──────────┘
```

## Design Conflicts Resolved

- **Character Roster note** ("ニア serves as the sole source of healing since standard medics do not exist") is amended: **standard medics are mender-bots**. ニア remains the sole *organic/alchemical* healer; mender-bots are the automated, 魔石-driven HP-restorer for organic NPCs.

## Open Questions

| # | Question | Default |
|---|---|---|
| B1 | Does a destroyed bot drop/return 魔石 scrap? | Partial refund via dismantle (see [Economy § Dismantle & Scrap Refund](GDD_Gameplay.Economy#dismantle--scrap-refund)) |
| B2 | Are factory-line bot spawns unlimited (auto-rebuilt at village) or limited per screen? | Auto-rebuilt at village, limited by production throughput; population further capped by bot-budget economy |
| B3 | Does バニラ level also gate bot *tier* (speed/capacity), not just station capacity? | Yes — higher Engineer level unlocks better bot chassis |
| B4 | Can enemies capture or sabotage helper bots? | Yes — sappers target bots like any autonomous unit |
| B5 | **エララ's Luck-bot (Economy)** — exact drop/gacha buff values | TBD — see [Elara Skill Tree](GDD_Skill_Trees.Characters.Elara) |
| B6 | **セラフィナ's Luck-bot (Combat)** — exact defense/offense buff values | TBD — see [Serafina Skill Tree](GDD_Skill_Trees.Characters.Serafina) |
| B7 | Is a destroyed companion bot rebuildable? | **Fairy's Recon Drone — YES, but takes several turns** to rebuild. Maids' Luck-bots — subject to revision (flavor: one-of-a-kind). |
| B8 | Are 1-2 stone-notched Shield-bots still Rare? | Yes → Rare (R) for 0-notch; 1-2 notch still Rare by default (design intent), revisit at balance |
| B9 | **Shield-bot 3-notch = SR.** Confirm the SR placement + hidden-quest unlock framing | Confirmed direction — 3 notch = **SR (Super Rare)** |
| B10 | Confirm ニア / ゲママ worker-bot aesthetics (glass-vial / anvil forge) | Draft directions — pending confirmation |

## See Also

- [Bots & Drones (GDD)](GDD_Gameplay.Bots-Drones) — umbrella taxonomy for all autonomous constructs
- [Transport & Logistics](GDD_Gameplay.Transport) — fuel economy, refueling stations, stranded transports, mining extraction
- [TDD_Transport-Infrastructure](../TechnicalDesign/TDD_Transport-Infrastructure) — refueling station config, hauler tiers, rescue
- [Economy](GDD_Gameplay.Economy) — depots, dismantle/scrap, processing buffer, mining models
- [RPG Attribute Engine](GDD_RPG-Attribute-Engine) — autonomous vehicle leveling rules
- [Repair System](../TechnicalDesign/TDD_Repair-System) — repair formula and Rust API
- [Character Roster](GDD_Character-Roster) — バニラ (Engineer) as bot manufacturer, ニア healing note
- [バニラ (Engineer) Skill Tree](GDD_Skill_Trees.Characters.Bunnira) — autonomous machinery branch
