## Teleporter Cost Formula

```sql
fuel_cost = base_rate × load_mass × range_multiplier ÷ generator_efficiency
```

| Variable | Description | Default |
|---|---|---|
| baseFuelCost | Fuel consumed per unit-mass-per-unit-distance | 1.0 (configurable via ) |
| loadMassMultiplier | 魔石 units being teleported | Per event |
| rangeMultiplier | Distance penalty | See Range Tiers |
| generatorEfficiency | Fuel efficiency (lower = better) | 1.0 base, improves toward 0.1 |

### Range Tiers & Multipliers

| Range | Max Screens | Multiplier | Unlock Condition |
|---|---|---|---|
| Adjacent | 1 | ×1 | Base receiver |
| Short | 2 | ×2 | バニラ Capacitor Lv1 + リラ Phase Modulation Lv1 |
| Long | 4 | ×4 | バニラ Capacitor Lv3 + リラ Phase Modulation Lv3 |
| Global | Unlimited | ×8 | バニラ Capacitor Lv5 + リラ Phase Modulation Lv5 |

### Load Capacity Tiers

| Tier | Max 魔石 Per Event | Unlock Condition |
|---|---|---|
| 1 | 10 | Base receiver |
| 2 | 50 | ゲママ Large Forging Lv2 + バニラ Stable Coil Lv2 |
| 3 | 200 | ゲママ Large Forging Lv4 + バニラ Stable Coil Lv4 |
| 4 | Unlimited | ゲママ Large Forging Lv5 + バニラ Stable Coil Lv5 |

### Aperture Tiers

| Tier | Can Teleport | Unlock Condition |
|---|---|---|
| 1 (Cart) | Carts, small crates, haulers (folded) | Base receiver |
| 2 (Biped) | Humanoid units, wolves/fenrir, small autonomous machinery | リラ Barrier Field Lv2 + バニラ Clockwork Lv3 |
| 3 (Chassis) | Catapults, ballista platforms, golems, ogre haulers | ゲママ Forge Lv3 + バニラ Frame Lv4 |
| 4 (Colossal) | Tanks, trebuchets, giant golems, dragon-class beasts | Requires 3 synchronized receivers on target screen |

Overload: exceeding load capacity causes phase bleed — partial 魔石 loss or pad damage. Formula:

```sql
phase_bleed_pct = (excess_mass / load_capacity) × 100
-- e.g., teleporting 60 through a tier-2 (50) pad → (10/50) × 100 = 20% loss
```

## Network Topology

### Link Types

| Type | Routing Behavior | Visual |
|---|---|---|
| Bidirectional | Units can teleport both ways between A and B | Solid double-arrow line |
| Unidirectional | Units can only go A→B | Dashed arrow line |
| Bridge | Pad relays traffic between two other pads; not a destination | Thin dotted line + relay icon |
| Endpoint | Final destination; no relay routing beyond | Solid circle marker |

### Bridge Routing Algorithm

```
Route(A → C) via bridge B:
  if exists_direct_link(A, C) → use it
  if exists_relay_path(A, C) via bridges:
    pick shortest hop path (Dijkstra on graph where edges = link range)
    sum fuel cost across all hops
  if no path → unreachable, show error
```

## Hybrid Waypoint-Teleporter Loops

- A teleporter pad and a waypoint can share the same tile (different entity types with separate routing tables).
- When a unit arrives at a position with both a teleporter pad and a waypoint, it checks: teleporter link first (if available and destination exists), then waypoint chain.
- **Ping-pong prevention**: if the teleporter link back to the previous position is unidirectional, the unit cannot return via teleporter and must proceed via waypoint or stop.
- Detection: the game engine scans for tile-coincident teleporter-waypoint pairs on placement and auto-suggests route continuation links.

## Spaghetti Prevention Logic

1. **Auto-layout**: on new pad placement, suggest optimal links based on shortest path + existing topology.
2. **Link filtering**: toggle layers (bidirectional, unidirectional, bridges, all).
3. **Route preview**: on unit selection + destination click, highlight exact hop path with fuel cost and transit time.
4. **Conflict warning**: if a new link creates crossed/redundant/contradictory routes, warn before committing.
5. **Named waypoints**: pads can be labelled ("Mine Express", "Tower Cluster C").
6. **Bridge collapse**: pure-relay bridges can be visually collapsed into a ghost link between the two real endpoints.

<a id="gm-config"></a>

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| tp_baseFuelCost | float | 1.0 | Base fuel cost per unit-mass per unit-distance |
| tp_rangeMultiplierT1 | float | 1.0 | Multiplier for adjacent-screen teleport |
| tp_rangeMultiplierT2 | float | 2.0 | 2-screen teleport multiplier |
| tp_rangeMultiplierT3 | float | 4.0 | 4-screen teleport multiplier |
| tp_rangeMultiplierT4 | float | 8.0 | Unlimited-range teleport multiplier |
| tp_maxEfficiency | float | 1.0 | Starting generator efficiency |
| tp_minEfficiency | float | 0.1 | Best possible efficiency |
| tp_loadCapacityT1 | int | 10 | Tier 1 max 魔石 per event |
| tp_loadCapacityT2 | int | 50 | Tier 2 max 魔石 per event |
| tp_loadCapacityT3 | int | 200 | Tier 3 max 魔石 per event |
| tp_loadCapacityT4 | int | 2147483647 | Tier 4 (effectively unlimited) |
| tp_apertureConditionT2 | string | "リラ Barrier Field Lv2 + バニラ Clockwork Lv3" | Unlock condition for aperture tier 2 |
| tp_apertureConditionT3 | string | "ゲママ Forge Lv3 + バニラ Frame Lv4" | Unlock condition for aperture tier 3 |
| tp_apertureSyncCount | string | "multi_pad_sync:3" | Requires 3 synchronized receivers |
| tp_autoDetectSharing | boolean | true | Auto-detect teleporter-waypoint tile sharing |

## SQL Tables

```sql
CREATE TABLE teleporter_pads (
    id INTEGER PRIMARY KEY,
    world_tile_x INTEGER NOT NULL,
    world_tile_y INTEGER NOT NULL,
    generator_id INTEGER REFERENCES generators(id),
    range_tier INTEGER DEFAULT 1,
    load_tier INTEGER DEFAULT 1,
    aperture_tier INTEGER DEFAULT 1,
    efficiency FLOAT DEFAULT 1.0,
    label_id TEXT REFERENCES localization(id)  -- player-assigned label, localized
);

CREATE TABLE teleporter_links (
    id INTEGER PRIMARY KEY,
    source_pad_id INTEGER REFERENCES teleporter_pads(id),
    dest_pad_id INTEGER REFERENCES teleporter_pads(id),
    link_type_id INTEGER NOT NULL REFERENCES link_types(id),  -- ENUM: bidirectional, unidirectional, bridge, endpoint
    is_active BOOLEAN DEFAULT 1
);
```
