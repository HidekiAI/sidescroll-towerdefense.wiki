## Transport Tech Tiers

| Tier | Name | Unlock | Cargo (base) | Speed (base) |
|---|---|---|---|---|
| 1 | Hauler | Baseline | 10 → 20 → 40 → 80 | Slow |
| 2 | Maseki Cart | Cart Framework (Bunnira) | 200 | Medium |
| 3 | Maseki Train | Rail Forging (Gemama) | 1000 | Fast |
| 4 | Linear-Motor Train | Linear Motor Drive (Bunnira) | 1000 | Very fast |
| 5 | Maseki Teleporter | Maseki Teleport Array (Lila + Bunnira) | Instant | Instant |

### Hauler Sub-Tiers

| Sub-Tier | Carry Capacity | Speed Modifier | Unlock |
|---|---|---|---|
| Sack | 10 | ×1.0 | Baseline |
| Wheel-barrow | 20 | ×1.2 | Nia Preservation Lv1 |
| 1-man pull cart | 40 | ×1.5 | Bunnira Cart Framework Lv1 |
| Beast-pulled cart | 80 | ×2.0 | Gemama Beast Harness Lv1 |

## Fuel Economy

### Transport Fuel Burn

| Transport Type | Burn (% of carried load per trip) |
|---|---|
| Hauler (sack) | 15% |
| Hauler (wheel-barrow) | 12% |
| Hauler (pull cart) | 10% |
| Hauler (beast-pulled) | 8% |
| Cart | 10% |
| Train | 5% |
| Maglev | 2% |
| Teleporter | Formula-based (see TDD_Teleporter-Network) |

## Infrastructure Quality

### Road Tiers (affects haulers, carts, road harvesters)

| Tier | Surface | Speed Bonus | Fuel Efficiency Bonus | Materials |
|---|---|---|---|---|
| 1 | Dirt path | +0% | +0% | None (baseline) |
| 2 | Gravel | +10% | +5% | Stone |
| 3 | Stone pavers | +25% | +10% | Cut stone (Gemama) |
| 4 | Concrete | +40% | +15% | Cement + Lila Structural Reinforcement |
| 5 | Asphalt | +50% | +20% | Chemical binders (Nia) |

### Track Tiers (affects trains, rail harvesters)

| Tier | Track Type | Speed Bonus | Fuel Efficiency Bonus | Propulsion |
|---|---|---|---|---|
| 1 | Wooden rail | +0% | +0% | Cable-pulled (stationary engine) |
| 2 | Iron rail | +20% | +10% | Steam locomotive |
| 3 | Steel rail | +40% | +20% | Combustion engine |
| 4 | Hardened alloy rail | +60% | +30% | Electric/diesel |
| 5 | Maglev track | +100% | +50% | Frictionless maglev |

### Combined Speed Formula

```sql
effective_speed = base_speed × (1 + road_bonus + track_bonus) × (1 + fuel_efficiency_savings)
```

Where `fuel_efficiency_savings` = reduced burn from road/track bonuses applied as a multiplier to the base fuel burn percentage.

## Stranded Transport Recovery

- When a transport's fuel gauge reaches 0 mid-route, it stops and becomes a **blocked entity** on the path.
- Stranded transports block the slot for other units.
- Player must send a rescue hauler with emergency fuel (at minimum: enough fuel to reach the nearest refueling station).
- If the stranded transport is carrying maseki cargo, that cargo is accessible to enemy sappers (they can steal it).
- If destroyed while stranded, the cargo is lost (no refund).

## Refueling Stations

```sql
CREATE TABLE refueling_stations (
    id INTEGER PRIMARY KEY,
    slot_x INTEGER NOT NULL,
    slot_y INTEGER NOT NULL,
    waypoint_id INTEGER REFERENCES waypoints(id),
    maseki_buffer INTEGER DEFAULT 0,
    buffer_capacity INTEGER DEFAULT 500,
    auto_refill_threshold FLOAT DEFAULT 0.2,  -- refill when gauge < 20%
    refill_rate INTEGER DEFAULT 10  -- maseki per tick transferred to passing transport
);
```

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `transport.haulCapacity.sack` | int | 10 | Sack carry capacity |
| `transport.haulCapacity.wheelbarrow` | int | 20 | Wheel-barrow carry capacity |
| `transport.haulCapacity.pullCart` | int | 40 | Pull cart carry capacity |
| `transport.haulCapacity.beastCart` | int | 80 | Beast-pulled cart carry capacity |
| `transport.cartCapacity` | int | 200 | Maseki cart carry capacity |
| `transport.trainCapacity` | int | 1000 | Train carry capacity |
| `transport.fuelBurn.haulerSack` | float | 0.15 | Fuel burn fraction |
| `transport.fuelBurn.haulerWheelbarrow` | float | 0.12 | Fuel burn fraction |
| `transport.fuelBurn.haulerPullCart` | float | 0.10 | Fuel burn fraction |
| `transport.fuelBurn.haulerBeastCart` | float | 0.08 | Fuel burn fraction |
| `transport.fuelBurn.cart` | float | 0.10 | Fuel burn fraction |
| `transport.fuelBurn.train` | float | 0.05 | Fuel burn fraction |
| `transport.fuelBurn.maglev` | float | 0.02 | Fuel burn fraction |
| `transport.roadSpeed.dirt` | float | 0.0 | Road speed bonus (0=0%) |
| `transport.roadSpeed.gravel` | float | 0.10 | Road speed bonus |
| `transport.roadSpeed.stone` | float | 0.25 | Road speed bonus |
| `transport.roadSpeed.concrete` | float | 0.40 | Road speed bonus |
| `transport.roadSpeed.asphalt` | float | 0.50 | Road speed bonus |
| `transport.roadEfficiency.dirt` | float | 0.0 | Road fuel efficiency bonus |
| `transport.roadEfficiency.gravel` | float | 0.05 | Road fuel efficiency bonus |
| `transport.roadEfficiency.stone` | float | 0.10 | Road fuel efficiency bonus |
| `transport.roadEfficiency.concrete` | float | 0.15 | Road fuel efficiency bonus |
| `transport.roadEfficiency.asphalt` | float | 0.20 | Road fuel efficiency bonus |
| `transport.trackSpeed.wooden` | float | 0.0 | Track speed bonus |
| `transport.trackSpeed.iron` | float | 0.20 | Track speed bonus |
| `transport.trackSpeed.steel` | float | 0.40 | Track speed bonus |
| `transport.trackSpeed.alloy` | float | 0.60 | Track speed bonus |
| `transport.trackSpeed.maglev` | float | 1.00 | Track speed bonus |
| `transport.trackEfficiency.wooden` | float | 0.0 | Track fuel efficiency bonus |
| `transport.trackEfficiency.iron` | float | 0.10 | Track fuel efficiency bonus |
| `transport.trackEfficiency.steel` | float | 0.20 | Track fuel efficiency bonus |
| `transport.trackEfficiency.alloy` | float | 0.30 | Track fuel efficiency bonus |
| `transport.trackEfficiency.maglev` | float | 0.50 | Track fuel efficiency bonus |
| `transport.refuelingStation.bufferCapacity` | int | 500 | Default buffer capacity |
| `transport.refuelingStation.autoRefillThreshold` | float | 0.20 | Refill when fuel below 20% |
| `transport.refuelingStation.refillRate` | int | 10 | Maseki per tick transferred |
