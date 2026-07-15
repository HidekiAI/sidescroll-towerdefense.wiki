## Teleporter Pads

Player-placed teleporters linking screens; instant travel between connected points.

### Teleporter Cost Model

Teleporting is **not free** — each pad requires a generator that consumes mass amounts of power + maseki fuel. Teleport cost is governed by three independent upgrade axes:

#### 1. Generator (Power + Fuel Burn)

- Each teleporter pad needs an attached generator building.
- Generator consumes maseki as fuel to charge the teleport. The base burn rate is proportional to the **mass** of what is teleported and the **range**.
- Generator tier upgrades reduce fuel consumption per unit-mass-per-unit-distance but require more advanced materials (higher-tier maseki, Gemama-forged conduits).

#### 2. Range (Transmitter Distance)

- Base teleporter has a maximum range of 1 screen. Cannot reach beyond adjacent screens.
- Range upgrades (Bunnira's capacitor tech + Lila's phase modulation): 2 screens → 4 screens → unlimited (any pad on the network).
- Each range tier increases the generator's fuel consumption multiplier — a 4-screen jump costs more fuel than two 2-screen hops.
- Strategic trade-off: direct long jump costs more fuel but saves intermediate pad infrastructure.

#### 3. Load Capacity (Throughput Per Tick)

- Receiver/transceiver has a max load per teleport event: 10 maseki base → 50 → 200 → unlimited.
- Capacity upgrades require larger receiver rings (Gemama forging) and stabilized phase coils (Bunnira).
- Teleporting a full hauler's load (100 maseki) in one shot requires high-capacity receiver; otherwise the hauler must make multiple micro-teleports (each incurring its own fuel cost).
- Overloading the receiver (exceeding capacity) causes a phase bleed — partial maseki loss or damage to the pad.

#### 4. Unit Type (Receiver Aperture Size)

Not just raw mass — the teleporter's receiver aperture physically limits what **shape and size** of unit can pass through. Aperture upgrades gate which unit classes can be teleported:

| Aperture Tier | Can Teleport | Unlock Condition |
|---|---|---|
| 1 (Cart) | Carts, small crates, haulers (folded) | Base receiver |
| 2 (Biped) | Humanoid units (staff, archers), beasts (wolf, fenrir), small autonomous machinery | Lila Barrier Field Lv2 + Bunnira Clockwork Lv3 |
| 3 (Chassis) | Catapults, ballista platforms, golems, ogre haulers | Gemama Forge Lv3 + Bunnira Frame Lv4 |
| 4 (Colossal) | Tanks, trebuchets,巨型 golems, dragon-class beasts | Requires multi-pad synchronized array (3 receivers on target screen) |

- A unit too large for the current aperture **cannot teleport** — player must walk it across screens or upgrade the aperture.
- Aperture upgrade cost scales non-linearly: tier 1→2 is moderate, 2→3 is expensive (larger receiver ring needs rare alloys), 3→4 is a major project (multi-pad sync, dedicated generator bank).
- Fuel cost still uses `load_mass` in the formula — a catapult has high mass regardless of aperture. Aperture is a binary gate, not a cost multiplier.

#### Cost Formula (Conceptual)

```
fuel_cost = base_rate × load_mass × range_multiplier ÷ generator_efficiency
```

- `load_mass`: units of maseki being teleported
- `range_multiplier`: 1× (adjacent screen), 2× (2 screens), 4× (4 screens), 8× (global)
- `generator_efficiency`: 1.0 (base), improves with upgrades toward 0.1
- Result: teleporting 100 maseki across 4 screens on a base generator = `1 × 100 × 4 ÷ 1.0 = 400` fuel cost (uneconomical). Upgraded generator at 0.1 efficiency: `1 × 100 × 4 ÷ 0.1 = 40` — viable only with investment.

### Offensive / Utility Uses

- **Enemy pit teleporters** — teleport enemies into insta-kill pits (terrain hazard synergy with [Hazards & Terrain](GDD_Gameplay.Hazards)); generator still needs fuel per enemy teleported
- **Maseki teleporter** — teleport mined maseki directly to your location instead of hauling it physically (endgame transport tier; see [Transport & Logistics](GDD_Gameplay.Transport))
- **Rapid response** — teleport defensive units between screens to handle breakthrough threats; unit mass sets the fuel cost

## Multi-Screen Scenario Travel

When the next scenario is multiple screens away, the player has strategic options:

1. **Walk the full distance** — towers on intermediate screens engage passing enemies; slow but maximizes defensive coverage and resource gathering
2. **Teleport directly** — skip to the destination screen; fast but leaves intermediate screens undefended
3. **Hybrid** — teleport first to set up and replenish on the target screen, then let previous screens' towers catch anything that slips through, then slow-push forward

## Waypoint System

Every physical transport mode relies on waypoints — placed nodes along the path that define the route, distance, and stop behavior.

### Mode-Specific Infrastructure

| Mode | Waypoint Type | Behavior |
|---|---|---|
| Hauler / Worker | Foot-path waypoints | Sack → wheel-barrow → 1-man pull cart → beast-pulled cart. Initial carrying capacity scales with hauler tier. Waypoints are simple marked ground nodes. |
| Harvester (road) | Road waypoints | Laid out along the path. Distance between waypoints affects travel time and fuel consumption per segment. Shorter segments = more stops but finer route control. |
| Harvester (rail) | Rail waypoints / signals | Rail tracks laid as connected waypoint segments. Signals prevent collision if multiple trains share the line. |
| Conveyor / Pipeline | Conveyor segments / pipe joints | Tracks laid as continuous segments. Each segment has a max throughput; upgrading replaces segments with higher-capacity belts/pipes. |
| Teleporter | Transceiver / receiver nodes | Each transceiver pair defines a teleport link. Upgrade increases max range between transceivers, reducing the number of hops needed for long distances. |

### Waypoint Distance Upgrades

- **All modes**: base max distance between waypoints is 1 screen. Upgrades (character skill tree nodes) increase max distance to 2 → 4 → unlimited screens.
- Shorter waypoint segments are more expensive per-screen (more infrastructure nodes) but give finer-grained control over fueling stops and route flexibility.
- Longer segments reduce infrastructure cost but increase risk — a sapper attack on a single long segment cuts the entire route.

### Fueling Stations at Waypoints

Any waypoint can have a **refueling station** attached. Refueling stations consume maseki from a local buffer and auto-fill passing transports. See [Transport Fuel Economy](GDD_Gameplay.Transport#transport-fuel-economy-maseki-consomes-maseki).

- Placing fueling stations at closer intervals reduces the risk of stranded transports but costs more infrastructure maseki.
- Strategic placement: fuel stations closer to mines means long-haul trains don't eat their own cargo; fuel stations closer to base means shorter emergency rescue distance.

### Waypoint Chains

Set routes for autonomous transports: mine → refueling station → storage depot → processing building → tower cluster. Compatible with [Elara's Logistics](GDD_Skill_Trees.Characters.Elara) for auto-scheduling and route optimization.
