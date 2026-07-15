## Maseki Transport Progression

**Tech tiers** (global upgrade path, not character-specific):

1. **Hauler (early)** — basic worker foot-hauls maseki in a sack from mine to storage/towers; slow, low capacity, vulnerable. Carrying capacity upgrades within this tier:
   - Sack (baseline) — carry 10 maseki per trip
   - Wheel-barrow — carry 20, slightly faster
   - 1-man pull cart — carry 40
   - Beast-pulled cart — carry 80, faster still, beast can defend itself
2. **Maseki Cart (mid)** — horse/cart vehicle; faster, more capacity, slightly tougher
3. **Maseki Train (late)** — rail system; high capacity, predictable route, requires track laying
4. **Linear-Motor Train (advanced)** — frictionless maglev; very fast, silent, energy-efficient
5. **Maseki Teleporter (endgame)** — instantaneous point-to-point maseki transfer; no travel time, no risk

### Skill Branch: Logistics Transport

Cross-character branch available to Nia, Bunnira, Gemama, and Lila (the 4 core support staff). Each contributes a unique unlock:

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

### Skill Branch: Mining Extraction

Parallel branch governing which mining model is available and its upgrade tiers. Owned by the same 4 core support staff:

| Node | Unlock | Owner |
|---|---|---|
| Basic Mining | Unlock worker mining (WC3/SC2 model) | Baseline (no prereq) |
| Cart Harvester | Upgrade to road-based harvester cart (C&C model) | Bunnira (Cart Framework + clockwork coupling) |
| Rail Harvester | Upgrade harvester to rail-based; dedicated track between mine and processing | Gemama (Rail Forging + ore-grade alloy wheels) |
| Train Mega-Hauler | Upgrade to multi-car train harvester; massive per-trip capacity | Bunnira (Linear Motor Drive) + Lila (Route Planning for collision-free signaling) |
| Pipe Conveyor | Unlock conveyor/pipeline extraction (Factorio model); continuous flow | Gemama (Pipe Forging, Conduit Crafting) |
| Pressurized Pipeline | Upgrade conveyor throughput via pressure vessels and chemical seals | Nia (Chemical Stabilization, Toxin Refinement → pressure sealing compounds) |
| Maseki Teleport Array | Upgrade pipeline to instantaneous teleport; zero travel time | Lila (Barrier Field Lv3) + Bunnira (Capacitor Bank Lv3) |

**Upgrading between branches:** Harvester and Conveyor are not permanently locked — a mine on the harvester branch can be converted to conveyor (or vice versa) if the player can afford the conversion cost (maseki + materials + downtime while the old infrastructure is dismantled and the new one built). Conversion cost scales with the current tier — swapping a train mega-hauler to a pressurized pipeline is expensive; swapping a road cart to a basic pipe conveyor is cheap. This lets players pivot as their economy and tactical needs shift. A player can also run different mines on different models simultaneously.

**Cross-deps:** Each node requires the owning character's relevant skill tree level. Rail Harvester requires Gemama Rail Forging Lv2. Train Mega-Hauler requires Bunnira Linear Motor Drive Lv2 + Lila Route Planning Lv2.

---

## Transport Fuel Economy (Maseki Consumes Maseki)

- **Transports burn maseki to move**: haulers, carts, trains, and even teleporter arrays consume a portion of their carried maseki as fuel. A train hauling 100 maseki might burn 10 getting from mine to base — net delivery is 90.
- **Stranded transports**: if a transport runs out of fuel mid-route, it stops in place. Stranded carts/trains block tracks and become targets for sappers. Player must send a rescue hauler with emergency fuel or risk losing the shipment + the vehicle.
- **Refueling stations**: unlockable structures placed along transport routes. Transports auto-dock and refill a small reserve tank from a local maseki buffer. Stations need their own maseki stockpile delivered by lower-tier transports (turtles all the way down).
- **Railroad still needs fuel**: even the advanced linear-motor train and teleporter array consume maseki — teleporter might use maseki as a phase-conduction medium (low consumption but still non-zero). No truly free transport; the cost just shrinks per unit moved as tech advances.

### Tier Fuel Efficiency

| Tier | Fuel Burn | Notes |
|---|---|---|
| Hauler (sack) | 15% of carried load per trip | Baseline worker |
| Hauler (wheel-barrow) | 12% | Improved efficiency |
| Hauler (pull cart) | 10% | |
| Hauler (beast-pulled) | 8% | Beast feeds itself partly; less maseki overhead |
| Cart | 10% | |
| Train | 5% | Economy of scale |
| Maglev | 2% | |
| Teleporter | Varies | Range × load-mass × generator efficiency; see [Teleporter Cost Model](GDD_Gameplay.Teleportation#teleporter-cost-model) |

## Infrastructure Quality (Roads & Tracks)

The surface vehicles travel on directly affects speed, fuel efficiency, and throughput. Upgrading roads and tracks is a parallel investment layer — independent of the vehicles themselves.

### Road Tiers (Affects Haulers, Carts, Harvester Road Vehicles)

| Tier | Surface | Speed Bonus | Fuel Efficiency Bonus | Notes |
|---|---|---|---|---|
| 1 | Dirt path | +0% | +0% | Baseline; erodes in rain (slow) |
| 2 | Gravel | +10% | +5% | Cheap upgrade, moderate durability |
| 3 | Stone pavers | +25% | +10% | Durable, moderate cost (Gemama stone-cutting) |
| 4 | Concrete | +40% | +15% | Fast, smooth; requires Lila's Structural Reinforcement |
| 5 | Asphalt | +50% | +20% | Smoother than concrete; requires Nia's chemical binders |

### Track Tiers (Affects Trains, Rail Harvesters)

| Tier | Track Type | Speed Bonus | Fuel Efficiency Bonus | Propulsion | Notes |
|---|---|---|---|---|---|
| 1 | Wooden rail | +0% | +0% | Cable-pulled (stationary engine) | Slow, cheap; cables limit route length |
| 2 | Iron rail | +20% | +10% | Steam locomotive | Standard rail; requires Gemama Rail Forging |
| 3 | Steel rail | +40% | +20% | Combustion engine | Faster, more durable; requires Gemama Alloy Smelting |
| 4 | Hardened alloy rail | +60% | +30% | Electric / diesel | High speed; requires Bunnira copper winding |
| 5 | Magnetic linear-motor track | +100% | +50% | Maglev (frictionless) | Maximum speed; requires Bunnira Linear Motor Drive + Lila precise surveying |

### Strategic Implications

- **Efficiency of getting maseki to storage is a key gameplay metric.** A concrete road + steel rail network can double or triple effective throughput compared to dirt paths + wooden rails, without building a single new vehicle.
- Road and track upgrades are **area-of-effect** — upgrading a road segment between mine and processing building speeds every vehicle using that route.
- Upgrades cost maseki + materials + specialist time (Lila for surveying/paving, Gemama for rail forging, Nia for chemical binders, Bunnira for electrical components).
- **Layered investment**: vehicles, fuel, and infrastructure are three independent axes. A maglev train on a dirt path is wasted potential; a steam locomotive on a maglev track is also wasted. Players must balance all three.

### Gameplay Tension

Expand mine → need more transports → transports consume more maseki → less net maseki for towers → need bigger mine or better efficiency tech. Classic Factorio-esque feedback loop.

### Emergent Strategies

- Build refueling stations closer to mines so long-haul trains don't eat their own cargo
- Sacrifice a full hauler as emergency fuel cache for stranded main convoy
- Buffer storage at refueling stations doubles as emergency tower ammo reserve
