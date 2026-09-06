## Transport Tech Tiers

| Tier | Name | Unlock | Cargo (base) | Speed (base) |
|---|---|---|---|---|
| 1 | Hauler | Baseline | 10 → 20 → 40 → 80 | Slow |
| 2 | 魔石 Cart | Cart Framework (バニラ) | 200 | Medium |
| 3 | 魔石 Train | Rail Forging (ゲママ) | 1000 | Fast |
| 4 | Linear-Motor Train | Linear Motor Drive (バニラ) | 1000 | Very fast |
| 5 | 魔石 Teleporter | 魔石 Teleport Array (リラ + バニラ) | Instant | Instant |

### Hauler Sub-Tiers

| Sub-Tier | Carry Capacity | Speed Modifier | Unlock |
|---|---|---|---|
| Sack | 10 | ×1.0 | Baseline |
| Wheel-barrow | 20 | ×1.2 | ニア Preservation Lv1 |
| 1-man pull cart | 40 | ×1.5 | バニラ Cart Framework Lv1 |
| Beast-pulled cart | 80 | ×2.0 | ゲママ Beast Harness Lv1 |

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

> These are transport-infrastructure quality tiers granting **hauler speed/fuel
> bonuses** — intentionally NOT terrain-surface modifiers. Tile movement modifiers
> live in `surface_types` / code `SurfaceType` (see
> [TDD_Enum-Tables](TDD_Enum-Tables#surface-types)); road tiers will be implemented
> as a transport-system enum (forward design), never as `SurfaceType` variants.
> Reconciliation: issue #25.

| Tier | Surface | Speed Bonus | Fuel Efficiency Bonus | Materials |
|---|---|---|---|---|
| 1 | Dirt path | +0% | +0% | None (baseline) |
| 2 | Gravel | +10% | +5% | Stone |
| 3 | Stone pavers | +25% | +10% | Cut stone (ゲママ) |
| 4 | Concrete | +40% | +15% | Cement + リラ Structural Reinforcement |
| 5 | Asphalt | +50% | +20% | Chemical binders (ニア) |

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

Where  = reduced burn from road/track bonuses applied as a multiplier to the base fuel burn percentage.

## Stranded Transport Recovery

- When a transport's fuel gauge reaches 0 mid-route, it stops and becomes a **blocked entity** on the path.
- Stranded transports block the tile for other units.
- Player must send a rescue hauler with emergency fuel (at minimum: enough fuel to reach the nearest refueling station).
- If the stranded transport is carrying 魔石 cargo, that cargo is accessible to enemy sappers (they can steal it).
- If destroyed while stranded, the cargo is lost (no refund).

<a id="mines-config"></a>
## Refueling Stations

```sql
CREATE TABLE refueling_stations (
    id INTEGER PRIMARY KEY,
    world_tile_x INTEGER NOT NULL,
    world_tile_y INTEGER NOT NULL,
    waypoint_id INTEGER REFERENCES waypoints(id),
    maseki_buffer INTEGER DEFAULT 0,
    buffer_capacity INTEGER DEFAULT 500,
    auto_refill_threshold FLOAT DEFAULT 0.2,  -- refill when gauge < 20%
    refill_rate INTEGER DEFAULT 10  -- 魔石 per tick transferred to passing transport
);
```

<a id="gm-config"></a>

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|---|
| hauler_capacity_t1 | int | 10 | Sack carry capacity |
| hauler_capacity_t2 | int | 20 | Wheel-barrow carry capacity |
| hauler_capacity_t3 | int | 40 | Pull cart carry capacity |
| hauler_capacity_t4 | int | 80 | Beast-pulled cart carry capacity |
| hauler_capacity_t5 | int | 200 | 魔石 cart carry capacity |
| hauler_capacity_t6 | int | 1000 | Train carry capacity |
| fuel_burn_t1 | float | 0.15 | Fuel burn fraction |
| fuel_burn_t2 | float | 0.12 | Fuel burn fraction |
| fuel_burn_t3 | float | 0.10 | Fuel burn fraction |
| fuel_burn_t4 | float | 0.08 | Fuel burn fraction |
| fuel_burn_t5 | float | 0.10 | Fuel burn fraction |
| fuel_burn_t6 | float | 0.05 | Fuel burn fraction |
| fuel_burn_maglev | float | 0.02 | Fuel burn fraction |
| road_speed_bonus_t1 | float | 0.0 | Road speed bonus (0=0%) |
| road_speed_bonus_t2 | float | 0.10 | Road speed bonus |
| road_speed_bonus_t3 | float | 0.25 | Road speed bonus |
| road_speed_bonus_t4 | float | 0.40 | Road speed bonus |
| road_speed_bonus_t5 | float | 0.50 | Road speed bonus |
| road_fuel_bonus_t1 | float | 0.0 | Road fuel efficiency bonus |
| road_fuel_bonus_t2 | float | 0.05 | Road fuel efficiency bonus |
| road_fuel_bonus_t3 | float | 0.10 | Road fuel efficiency bonus |
| road_fuel_bonus_t4 | float | 0.15 | Road fuel efficiency bonus |
| road_fuel_bonus_t5 | float | 0.20 | Road fuel efficiency bonus |
| track_speed_bonus_t1 | float | 0.0 | Track speed bonus |
| track_speed_bonus_t2 | float | 0.20 | Track speed bonus |
| track_speed_bonus_t3 | float | 0.40 | Track speed bonus |
| track_speed_bonus_t4 | float | 0.60 | Track speed bonus |
| track_speed_bonus_t5 | float | 1.00 | Track speed bonus |
| track_fuel_bonus_t1 | float | 0.0 | Track fuel efficiency bonus |
| track_fuel_bonus_t2 | float | 0.10 | Track fuel efficiency bonus |
| track_fuel_bonus_t3 | float | 0.20 | Track fuel efficiency bonus |
| track_fuel_bonus_t4 | float | 0.30 | Track fuel efficiency bonus |
| track_fuel_bonus_t5 | float | 0.50 | Track fuel efficiency bonus |
| refuel_station_capacity | int | 500 | Default buffer capacity |
| refuel_rate | float | 0.20 | Refill when fuel below 20% |
| refuel_range | int | 10 | 魔石 per tick transferred |
