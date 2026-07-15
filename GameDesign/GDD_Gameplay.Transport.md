## Maseki Transport Progression

**Tech tiers** (global upgrade path, not character-specific):

1. **Hauler (early)** — basic worker foot-hauls maseki from mine to storage/towers; slow, vulnerable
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

---

## Transport Fuel Economy (Maseki Consumes Maseki)

- **Transports burn maseki to move**: haulers, carts, trains, and even teleporter arrays consume a portion of their carried maseki as fuel. A train hauling 100 maseki might burn 10 getting from mine to base — net delivery is 90.
- **Stranded transports**: if a transport runs out of fuel mid-route, it stops in place. Stranded carts/trains block tracks and become targets for sappers. Player must send a rescue hauler with emergency fuel or risk losing the shipment + the vehicle.
- **Refueling stations**: unlockable structures placed along transport routes. Transports auto-dock and refill a small reserve tank from a local maseki buffer. Stations need their own maseki stockpile delivered by lower-tier transports (turtles all the way down).
- **Railroad still needs fuel**: even the advanced linear-motor train and teleporter array consume maseki — teleporter might use maseki as a phase-conduction medium (low consumption but still non-zero). No truly free transport; the cost just shrinks per unit moved as tech advances.

### Tier Fuel Efficiency

| Tier | Fuel Burn | Notes |
|---|---|---|
| Hauler | 15% of carried load per trip | Inefficient, but cheap to build |
| Cart | 10% | |
| Train | 5% | Economy of scale |
| Maglev | 2% | |
| Teleporter | Varies | Range × load-mass × generator efficiency; see [Teleporter Cost Model](GDD_Gameplay.Teleportation#teleporter-cost-model) |

### Gameplay Tension

Expand mine → need more transports → transports consume more maseki → less net maseki for towers → need bigger mine or better efficiency tech. Classic Factorio-esque feedback loop.

### Emergent Strategies

- Build refueling stations closer to mines so long-haul trains don't eat their own cargo
- Sacrifice a full hauler as emergency fuel cache for stranded main convoy
- Buffer storage at refueling stations doubles as emergency tower ammo reserve
