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

Waypoints are **always unidirectional** (→). There is no bidirectional waypoint link. To create a loop, the final waypoint must connect back to the first via a teleporter, or the path ends and the unit stops at the last waypoint.

### Autonomous Vehicle Movement Modes

Autonomous vehicles (ballistas, catapults, trebuchets, tanks, golems) move in one of two modes:

#### 1. Radius-Bound (Guard Mode)

Tied to a tower's guard radius. Two behavior subtypes:

- **Aggressive**: vehicle pushes to the maximum edge of the guard radius, engaging enemies as far out as possible. Leaves the tower exposed if the vehicle is destroyed at range.
- **Defensive**: vehicle pulls back close to the tower, only attacking enemies that threaten the tower or itself. Safer but covers less ground.

The tower's guard radius uses a **paired invisible waypoint** system. Since two waypoints cannot occupy the same slot (unlike a teleporter and waypoint, which can share a slot), a special **invisible waypoint** entity bundles two waypoints into one:

- **WI1** = `{W1a, W1b}` — at one end of the diameter.
- **WI2** = `{W2a, W2b}` — at the opposite end of the diameter.
- Internally the unidirectional path is: **W1a → W2a → W2b → W1b → W1a** (loop).
- Visually the route appears as **WI1 ↔ WI2** (bidirectional), but internally it is always unidirectional — the invisible waypoint handles the internal routing.
- The vehicle continuously cycles this loop while in guard mode. Loop diameter expands as guard radius stat is upgraded.

#### 2. Waypoint-Bound (Patrol / Convoy Mode)

Vehicles follow explicit waypoint chains rather than tethering to a single tower.

- **Players**: must place at least 2 waypoints (start + end). Since waypoints are unidirectional, the vehicle travels from start to end and stops. To create continuous patrol, chain the last waypoint back to the first via a teleporter link (see [Hybrid Waypoint-Teleporter Loops](#hybrid-waypoint-teleporter-loops)) or set the vehicle to reverse and traverse the chain backward.
- **Enemies**: the endpoint waypoint is invisible at the player's village. Enemy convoys march toward it automatically.
- Waypoint chains can route across multiple screens for long-range patrols.

### Mode-Specific Infrastructure

| Mode | Waypoint Type | Behavior |
|---|---|---|
| Hauler / Worker | Foot-path waypoints | Sack → wheel-barrow → 1-man pull cart → beast-pulled cart. Initial carrying capacity scales with hauler tier. Waypoints are simple marked ground nodes. |
| Harvester (road) | Road waypoints | Laid out along the path. Distance between waypoints affects travel time and fuel consumption per segment. Shorter segments = more stops but finer route control. |
| Harvester (rail) | Rail waypoints / signals | Rail tracks laid as connected waypoint segments. Signals prevent collision if multiple trains share the line. |
| Conveyor / Pipeline | Conveyor segments / pipe joints | Tracks laid as continuous segments. Each segment has a max throughput; upgrading replaces segments with higher-capacity belts/pipes. |
| Teleporter | Transceiver / receiver nodes | Each transceiver pair defines a teleport link. Upgrade increases max range between transceivers, reducing the number of hops needed for long distances. |

### Waypoint Distance & Slot System

The world is divided into **slots**. A standard screen is **64 slots wide**.

- **Base waypoint range**: 32 slots (half a screen). Configurable via GM Config.
- **Upgrade path**: skill tree nodes increase max waypoint range: 32 → 48 → 64 → 96 → unlimited slots.
- **Example**: to patrol from the midpoint of screen 3 to ¾ of screen 5:
  - Total span ≈ 2.25 screens = 144 slots.
  - At 32-slot range: needs 5 waypoints (144 ÷ 32 ≈ 4.5, rounded up).
  - At 48-slot range: needs 3 waypoints.
  - At 64-slot range: needs 3 waypoints (2 full screens + partial).
  - At 96-slot range: needs 2 waypoints.
- Shorter waypoint segments = more infrastructure nodes, more maintenance, but finer route control.
- Longer segments = fewer nodes, less maintenance, but a single sapper attack on one segment cuts the entire route.

### Waypoint Maintenance

Each waypoint requires periodic **battery maseki delivery** to remain active. Haulers must visit waypoints on a maintenance route to replenish them.

- More waypoints = more maintenance trips = more hauler workload.
- Upgrading waypoint range reduces the number of waypoints, reducing maintenance burden — a key strategic reason to invest in range upgrades beyond patrol coverage.
- Waypoint maintenance integrates with [Elara's Logistics](GDD_Skill_Trees.Characters.Elara) auto-scheduling.

### Fueling Stations at Waypoints

Any waypoint can have a **refueling station** attached. Refueling stations consume maseki from a local buffer and auto-fill passing transports. See [Transport Fuel Economy](GDD_Gameplay.Transport#transport-fuel-economy-maseki-consomes-maseki).

- Placing fueling stations at closer intervals reduces the risk of stranded transports but costs more infrastructure maseki.
- Strategic placement: fuel stations closer to mines means long-haul trains don't eat their own cargo; fuel stations closer to base means shorter emergency rescue distance.

### Waypoint Chains

Set routes for autonomous transports: mine → refueling station → storage depot → processing building → tower cluster. Compatible with [Elara's Logistics](GDD_Skill_Trees.Characters.Elara) for auto-scheduling and route optimization.

---

## Teleporter Network Topology

Teleporter pads form a **routable network**. Unlike physical waypoints (linear chains), teleporter links can be arranged in any topology — but each link adds routing complexity.

### Link Types

| Type | Behavior | Visual |
|---|---|---|
| **Bidirectional** | Units can teleport both ways between pad A and pad B | Solid double-arrow line |
| **Unidirectional** | Units can only go from pad A to pad B, not back | Dashed arrow line |
| **Bridge** | Pad relays traffic between two other pads without being a destination itself | Thin dotted line + relay icon |
| **Endpoint** | Pad is a final destination — no relay routing beyond it | Solid circle marker |

### Topology Examples

**Bridge (T1 ↔ T2 ↔ T3)**: T2 is a bridge between T1 and T3. Units at T1 can reach T3 by hopping through T2. T2 does not need to be a destination — it just passes traffic. Bridges reduce the number of direct links needed.

**Direct endpoint (T1 →← T4)**: T1 and T4 are in range. A direct bidirectional link connects them, skipping intermediate pads entirely. Faster but requires the range upgrade to support the distance.

**Hybrid (T2 → T4, T4 ↔ T1)**: T2 has a unidirectional link to T4 (one-way express). T4 has a bidirectional link with T1. This creates a one-way shortcut from T2 to T4 while keeping T1 and T4 connected both ways.

### Spaghetti Risk & UI Design

Teleporter networks can rapidly become **spaghetti** — a mess of overlapping lines, crossed links, and forgotten unidirectional routes. The UI must prevent this:

1. **Auto-layout by default**: when placing a new teleporter pad, the game suggests optimal link wiring based on existing pads, range, and direction of traffic flow. Manual override available.
2. **Link filtering**: toggle visibility by layer (bidirectional only, unidirectional, bridges, all). Prevents visual overload.
3. **Route preview**: when selecting a unit and clicking a destination pad, the game highlights the exact hop path (e.g., T1 → T2 (bridge) → T3 → T4). Shows estimated fuel cost and transit time.
4. **Spaghetti warning**: if a new link would create a crossing, redundant, or contradictory route (e.g., two conflicting unidirectional links), the UI warns the player before committing.
5. **Named waypoints**: pads can be labelled ("Mine Express", "Tower Cluster C", "Refueling Hub") to keep the map readable.
6. **Collapse long chains**: bridges that are purely relays can be visually collapsed into a single ghost link between the two real endpoints.

### Hybrid Waypoint-Teleporter Loops

Waypoints and teleporter pads can be **interleaved** in a single route chain. The key rule: a teleporter link and a waypoint link share a slot if their pads/waypoints occupy the same position.

**Example loop**: `T2 → T1` (teleporter, **unidirectional**) + `W1 → W2 → W3 → W4` (waypoint chain, unidirectional)

Setup:
- T1 and W1 are on the **same slot**.
- T2 and W4 are on the **same slot**.
- The teleporter link is **unidirectional** from T2 to T1 only. If it were bidirectional, the unit would teleport back and forth infinitely (ping-pong) — T2 → T1 → T2 → T1 … — and never traverse the waypoint chain.
- Result: a continuous loop `T1 (=W1) → W1 → W2 → W3 → W4 (=T2) → (teleport: T2 → T1) → T1 (=W1) → W1 → W2 → …`

The unit path:
1. Spawns at T1. Since T1 = W1 slot, it picks up the waypoint chain starting at W1.
2. Walks W1 → W2 → W3 → W4.
3. Reaches W4, which is on the same slot as T2. The unidirectional link T2 → T1 lets it teleport back to T1.
4. Arrives at T1 (= W1 slot). Since teleporter has no return link (unidirectional), it cannot teleport back — it must proceed via waypoint chain. Picks up W1 → W2 → … and repeats.

This creates a **patrol circuit** without needing a continuous physical path — the teleporter bridges the gap between the end and start of the waypoint chain. The game detects slot-coincident teleporter-waypoint pairs and auto-suggests the link as a route continuation option.

### Who Can Use Teleporter Networks

Bipeds, beasts, and mobile entities can use teleporter pads instead of waypoints. Autonomous vehicles operating in **convoy mode** can be assigned a teleporter route as their waypoint chain — the teleporter network and waypoint network are interchangeable for routing purposes. The unit automatically pathfinds through whichever network is faster / cheaper at the time of departure.
