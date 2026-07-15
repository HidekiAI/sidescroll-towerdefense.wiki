## Mining & Processing

Regardless of mining model, raw maseki from the mine must pass through a **processing building** (refinery / processing plant) before it can be used by towers, staff, or transport fuel. The processing building has a **storage buffer** with configurable capacity — this is the bottleneck that determines how much raw maseki can accumulate before transport must clear it. The buffer can be upgraded (larger tanks, more silos) to increase capacity, reducing the risk of overflow and extending the window between transport clear-outs.

### Mining Models (Tech Progression)

All three models exist. The player starts with **worker mining** and later chooses a branch: **harvester** or **conveyor/pipeline**. Conveyor is the ultimate endgame because it can be upgraded to **teleporting**.

```
Worker (early)
    ├── Harvester (mid)  — batch-oriented, vehicle-based
    └── Conveyor/Pipeline (mid)  — continuous flow, no vehicles
              └── Teleporter (endgame)  — instantaneous, zero travel time
```

#### 1. Worker Mining (Warcraft/Starcraft model) — Early

- Units (miner workers or haulers) enter the mine, extract a fixed load (`mine.miningLoad`, default 10) per trip, and carry it to the processing building.
- Fast turnaround but low throughput per worker. Scales with number of workers.
- The processing building's storage buffer fills gradually as workers trickle in. Overflow risk if too many workers return simultaneously and buffer is full — excess maseki is lost (wasted).
- Starting technology. No prerequisite.

#### 2. Harvester Mining (C&C model) — Mid

- A cart/harvester vehicle parks at the mine and extracts continuously until its internal cargo bay is full, then returns to the processing building to dump.
- Batch-oriented: fewer trips but each trip delivers a large load (e.g., 100 maseki).
- Processing building must have enough buffer to accept the full harvester dump. If buffer is near-full, the harvester queues and waits — delaying the next mining cycle.
- Unlocked by [Mining Extraction](GDD_Gameplay.Transport#skill-branch-mining-extraction) → Cart Harvester (Bunnira).
- **Upgrade path**: Road cart (Bunnira) → Rail harvester (Gemama) → Train mega-hauler (Bunnira + Lila). Each tier increases cargo capacity and travel speed, reducing round-trip time and per-trip fuel overhead.
  - Road cart: smallest capacity, slowest, cheap. Good for short-hop mines near base.
  - Rail harvester: dedicated rail line between mine and processing building. Faster, larger capacity, but requires track infrastructure (Gemama Rail Forging).
  - Train mega-hauler: multi-car train, massive per-trip capacity, fastest over long distances. Requires full rail network and signals (Lila Route Planning) + Linear Motor Drive (Bunnira).
- Trade-off vs conveyor: harvester scales via **bigger batches** (C&C model), conveyor scales via **continuous flow** (Factorio model). Harvester is better for long-distance mines (one big trip amortizes travel cost), conveyor is better for close-in high-throughput mines.

#### 3. Conveyor/Pipeline Extraction (Factorio model) — Mid → Endgame

- Automated extractors (pumpjacks, drills) feed raw maseki directly into a pipeline or conveyor belt leading to the processing building.
- Continuous flow: throughput is limited by belt speed / pipe diameter, not by unit trips.
- Processing building buffer acts as a surge tank — smooths out flow rate fluctuations. If buffer fills, the extractor backs up and stalls (no waste, but halted production).
- Unlocked by [Mining Extraction](GDD_Gameplay.Transport#skill-branch-mining-extraction) → Pipe Conveyor (Gemama).
- **Upgrade path**: Pipe Conveyor (Gemama) → Pressurized Pipeline (Nia) → **Maseki Teleporter** (Lila + Bunnira, endgame). Teleporter bypasses all physical transport — maseki arrives at the processing building instantly. See [Teleporter Cost Model](GDD_Gameplay.Teleportation#teleporter-cost-model) — fuel cost still applies but travel time and throughput bottlenecks are eliminated.

### Shared Processing in Co-op

In co-op PvE mode, both players can route their raw maseki to a **shared processing building** (or each build their own). The shared building's buffer depletes twice as fast — same dynamic as shared mines. Queueing logic applies: first-come-first-served on dump slots when buffer nears capacity.

## Maseki Storage Depots

Buildable storage facilities (e.g., on screen 5 or at the entrance of screen 6) to stockpile maseki locally. Reduces hauler travel distance — haulers ferry from mine to nearest depot instead of all the way to towers.

See [Transport & Logistics](GDD_Gameplay.Transport) for integration with refueling stations and waypoint routing.

## Dismantle & Scrap Refund

Break down placed towers for partial resource return. Enables pivoting strategies when a wave composition counters your current layout. Refund rate may scale with [Gemama's](GDD_Skill_Trees.Characters.Gemama) salvage efficiency nodes.

## Save Points

Checkpoints between screens; allow save/load to experiment with strategies. Subject to [Hardcore Permadeath Rules](GDD_Game-Loop#hardcore-permadeath-rules) — mid-wave saves prohibited; support specialist death forces full revert.

## Gacha System

See [Progression & Gacha](GDD_Progression-Gacha) for the tactical reward system — randomized chests with item rarities (R/SR/SSR/UR), difficulty-scaled drop rates, and dynamic enemy escalation.

## Hauler Workers

Non-combat units that ferry maseki from storage to individual towers; reduces player micro. Baseline unit for the [transport tech tree](GDD_Gameplay.Transport#maseki-transport-progression). Upgrades through the Logistics Transport skill branch improve capacity, speed, and survivability.
