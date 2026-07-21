# TDD: Physics System

> Deterministic kinematic physics for all entity movement, projectile arcs, and terrain interaction. No external physics engine — SSTD's physics needs (tile-based movement modifiers, parabolic projectile arcs, AABB collision) are simple and deterministic enough that a full engine (Box2D, Rapier2D) adds unnecessary complexity, non-determinism, and integration burden.

---

## Core Philosophy

- **Fully deterministic** — all physics resolve identically given the same inputs. No floating-point jitter, no solver iteration variance, no random initial conditions.
- **Kinematic only** — no rigid body simulation, no constraint solver, no joint chains. Entities move by explicit velocity assignment per tick.
- **Pixel-based** — all positions in `world_pixel_x/y`, all velocity in `speed_pps` (pixels per second).
- **Tile-aware** — surface types, tile-affecting entities (conveyor, tarpit, ice_patch), and zones modify movement parameters per-tick by sampling the entity's current tile.
- **Time-scaled** — `time_scale` multiplier (default 1.0) scales all physics uniformly. See [Time Scale & Tick Conversion](TDD_Tiles.md#time-scale--tick-conversion).

### Why Not a Physics Engine?

Full 2D physics engines are designed for games with complex collision response, stacking, joints, and impulse-based simulation (platformers, fighting games, physics puzzles). SSTD's physics needs are narrower:

| Need | SSTD Approach | Physics Engine Overhead |
|------|--------------|------------------------|
| Entity movement | `speed_pps × time_scale / tick_rate` per tick | Rigid body creation, friction/ restitution tuning, continuous collision detection |
| Projectile arc | Parametric parabola: `x(t), y(t)` | Body + gravity + velocity + contact filtering |
| Surface modifiers | Per-tick tile sample → multiplier | Per-contact friction material, edge handling |
| Collision | AABB overlap check at resolution | Contact manifold generation, solver iterations |
| Determinism | Trivial — no iterative solver | Requires fixed timestep + deterministic solver settings |

**Recommendation:** Custom kinematic physics. Reserve a physics engine only if later needs demand it (e.g., physics-based puzzles, destructible terrain with debris simulation, player-controlled character with complex collision). Even then, sandbox it to that subsystem.

---

## Movement Physics

### Per-Tick Update

Every mobile entity updates its position each tick:

```
tile_speed_multiplier = get_effective_tile_multiplier(world_tile_x, world_tile_y)
forced_velocity       = get_forced_velocity(world_tile_x, world_tile_y)  // conveyor

effective_pps = base_speed_pps × tile_speed_multiplier
velocity_x    = effective_pps × move_direction_x + forced_velocity.x
velocity_y    = effective_pps × move_direction_y + forced_velocity.y

world_pixel_x += velocity_x × time_scale / tick_rate
world_pixel_y += velocity_y × time_scale / tick_rate
```

- `base_speed_pps` — from entity def `speed_pps`
- `tile_speed_multiplier` — sampled from current tile: surface type (1.0× normal, 1.2× ice, 0.5× mud) + tile-affecting entity overrides (tarpit penalty)
- `forced_velocity` — from conveyor tile-affecting entity (pixels/sec override in a direction)
- `move_direction` — entity's intended heading (normalized vector from AI/pathing)

### Tile Speed Multiplier Resolution

Computed per tick by sampling the entity's current tile position (derived from `world_pixel_x/y`):

```
1. Base surface modifier   — tiles.surface → 1.0 (normal), 1.2 (ice), 0.5 (mud)
2. Tile-affecting entity   — tarpit → 0.3, conveyor → no speed_mult change (uses forced_velocity instead)
3. Zone modifier           — safe_zone, no_build, etc. (movement-neutral except special zones)
4. Min of all applicable   — entity moves at the most restrictive multiplier
```

**Ice surface** (`speed_mult = 1.2`): entity moves faster but with **extended stopping distance**. When the entity's intended velocity drops to zero (arrival at waypoint), it continues sliding at `current_velocity × friction_decay` per tick until below a threshold. The `friction_decay` constant is a GM Config parameter (`ice_friction_decay`, default 0.85 per tick).

### Forced Movement (Conveyor)

A tile-affecting `conveyor` entity defines:
- `forced_direction` — unit vector (left: `(-1, 0)`, right: `(1, 0)`, up: `(0, -1)`, down: `(0, 1)`)
- `forced_speed_pps` — speed in pixels/sec (e.g., 320 pps = 5 tiles/sec)

Entities on a conveyor tile have `forced_velocity` added to their movement each tick. The entity's own movement input is suppressed while on the conveyor (the entity is carried). Exiting the conveyor tile restores normal movement on the next tick.

### Acceleration & Deceleration

Entities may define `acceleration_pps2` and `deceleration_pps2` in their entity def:

```
// Acceleration (ramp up)
current_speed = min(current_speed + acceleration_pps2 × dt, max_speed_pps)

// Deceleration (braking)
current_speed = max(current_speed - deceleration_pps2 × dt, 0)
```

If not defined, the entity snap to `max_speed_pps` instantly (no acceleration curve).

---

## Projectile Physics

### Parabolic Arc

Projectiles with `trajectory = "parabolic"` follow a deterministic parametric arc:

```
// Initial conditions (set at launch)
vx = launch_speed_pps × cos(launch_angle_rad)
vy = launch_speed_pps × sin(launch_angle_rad)
g  = gravity_pps2  // pixels per second² (GM Config, default 980 px/s²)

// Per-tick position (continuous)
t_seconds = tick_number × time_scale / tick_rate

world_pixel_x(t) = start_x + vx × t
world_pixel_y(t) = start_y + vy × t + 0.5 × g × t²
```

- `launch_speed_pps` — from projectile entity def
- `launch_angle_rad` — calculated at fire moment based on target position to achieve impact:
  - Direct fire (flat trajectory): `angle = atan2(target_y - start_y, target_x - start_x)`
  - High arc (over obstacles): two-solution trajectory — choose the higher arc for catapult-style
- `gravity_pps2` — global gravity constant in GM Config

### Arc Types

| Type | Trajectory | LoS | Use Case |
|------|-----------|-----|----------|
| **Linear** | `pos += velocity × dt` | Optional | Ballista bolt, arrow (flat shoot) |
| **Parabolic** | `x(t), y(t)` arc | Ignores LoS | Catapult boulder, mortar shell |
| **Beam** | Instant per-tick damage along line | Required | Laser, flamethrower |

**Linear** projectiles move at constant velocity in a straight line. **Parabolic** projectiles arc over obstacles and always ignore Line of Sight (they fly over walls). **Beam** is not a projectile — it's a per-tick hitscan AoE.

### Impact Detection

```
// Each tick, check if parabola crossed the target AABB
x_t = start_x + vx × t
y_t = start_y + vy × t + 0.5 × g × t²

if aabb_contains(target_aabb, x_t, y_t):
    apply_damage(target, final_damage)
    apply_splash(x_t, y_t, splash_radius_tiles)
    if bounce_count > 0:
        handle_bounce()            // continue flight
    else:
        destroy(projectile)

// Also check tile collision for bouncers
tile_x = floor(x_t / tileWidthInPixels)
tile_y = floor(y_t / tileHeightInPixels)

if is_wall(tile_x, tile_y) and bounce_count > 0:
    handle_bounce()
elif is_wall(tile_x, tile_y):
    apply_splash(x_t, y_t, splash_radius_tiles)
    destroy(projectile)

// Destroy if below floor level (miss)
if y_t > floor_pixel_y:
    if bounce_count > 0 and floor_is_bounceable:
        handle_bounce()            // floor bounce (skip if mud/sand)
    else:
        apply_splash(x_t, y_t, splash_radius_tiles)
        destroy(projectile)
```

Splash damage AoE is a tile-aligned AABB centered at the impact pixel, extending `splash_radius_tiles` in each direction.

### Projectile Bounce & Ricochet

Some projectiles (cannonball, reinforced boulder, magic bolt) can **bounce off walls and floors** instead of being destroyed on impact. This is defined per projectile entity def:

```
bounce_count:    2    // how many times it can bounce before destroyed (0 = no bounce)
bounce_restitution: 0.6  // velocity fraction retained per bounce (0..1)
```

#### Bounce Reflection

When a projectile hits a wall tile, the velocity is reflected across the surface normal with energy loss:

```
// Wall collision (vertical surface — hit left or right wall tile)
vx_post = -vx × bounce_restitution
vy_post =  vy × bounce_restitution

// Floor/ceiling collision (horizontal surface — hit floor or ceiling tile)
vx_post =  vx × bounce_restitution
vy_post = -vy × bounce_restitution

// Corner collision (hit both a wall and floor tile in same tick)
vx_post = -vx × bounce_restitution
vy_post = -vy × bounce_restitution

bounce_count -= 1
```

The projectile re-positions to the tile edge on bounce (not inside the wall) to prevent re-triggering.

#### Bounce Surface Filter

Not all surfaces allow bounce. Configured per tile on the tile-affecting entity or terrain type:

| Surface | Bounceable | Visual |
|---------|-----------|--------|
| Stone wall | Yes | Spark, ricochet sound |
| Dirt wall | No (absorb) | Thud, dust puff |
| Wood wall | Partial (0.3 restitution) | Splinter burst |
| Ice wall | Yes (1.0 restitution) | No energy loss |
| Water surface | Yes (skip — 0.8 restitution) | Skipping stone effect |

A non-bounceable surface destroys the projectile on contact regardless of `bounce_count`.

#### Chain Bounce (Pinball)

If a projectile has `bounce_count > 1` and the environment is tight, it can chain-bounce off multiple walls in a single flight. Each bounce reduces `bounce_count`. Damage is applied **only on the first entity impact** (subsequent bounces pass through already-hit entities), but splash applies on every bounce impact point.

### Gravity Constant

| Config Key | Default | Description |
|-----------|---------|-------------|
| `gravity_pps2` | 980 | Gravitational acceleration in pixels/s² |
| `gravity_direction` | `down` | Direction of gravity (`down`, `up`, `left`, `right` for special maps) |

980 px/s² = ~15.3 tiles/s² (at 64 px/tile), which is close to Earth gravity scaled to pixel units. Adjustable per scenario via config override.

---

## Collision & Overlap

### Entity-Entity Collision

Collision is **tile-level and explicit** — no continuous collision detection, no overlap resolution, no push-apart forces:

| Interaction | Detection | Resolution |
|------------|-----------|------------|
| Tower placement | Tile occupancy check | Reject if occupied |
| Mobile entity overlaps stationary | AABB check | Stop movement, pathfind around |
| Mobile-mobile overlap | AABB check | Both stop, re-path next tick |
| Projectile hits entity (non-bounce) | AABB contains point | Apply damage, apply splash, destroy |
| Projectile hits entity (bounce) | AABB contains point | Apply damage. If `bounce_count > 0`, continue flight. Splash on every wall/floor bounce impact. |
| Projectile hits wall (non-bounce) | Tile collision | Apply splash at impact point, destroy |
| Projectile hits wall (bounce) | Tile collision | Reflect velocity × `bounce_restitution`, decrement `bounce_count`. Splash at impact point. |

### Tile Collision

Entities cannot enter non-walkable tiles. After each position update:

```
tile_x = floor(world_pixel_x / tileWidthInPixels)
tile_y = floor(world_pixel_y / tileHeightInPixels)

if not is_walkable(tile_x, tile_y):
    // Slide along the obstructed axis
    // Attempt movement on X only, then Y only, to find valid position
    ...
```

### Entity Bounding Box

All entities use a tile-aligned AABB for collision, derived from their entity def `width_tiles` × `height_tiles`. The AABB is always centered on the entity's pixel position:

```
min_px = world_pixel_x - (width_tiles × tileWidthInPixels) / 2
max_px = world_pixel_x + (width_tiles × tileWidthInPixels) / 2
min_py = world_pixel_y - (height_tiles × tileWidthInPixels) / 2
max_py = world_pixel_y + (height_tiles × tileWidthInPixels) / 2
```

---

## GM Config Parameters

| Key | Default | Description |
|-----|---------|-------------|
| `gravity_pps2` | 980 | Gravitational acceleration |
| `gravity_direction` | `down` | Gravity vector direction |
| `tick_rate` | 60 | Engine ticks per second |
| `ice_friction_decay` | 0.85 | Velocity fraction retained per tick on ice (after input stops) |
| `ice_stop_threshold` | 0.5 | Pixels/sec below which sliding stops |
| `default_bounce_restitution` | 0.6 | Default velocity fraction retained on bounce (overridable per entity def) |
| `max_bounce_count` | 5 | Hard cap on bounce chain length per projectile |

Movement speed modifiers for surface types and tile-affecting entities are defined in their respective enum tables (see [TDD_Enum-Tables](TDD_Enum-Tables#surface-types) and [TDD_Tiles § Tile-Affecting Entities](TDD_Tiles#tile-affecting-entities)).

---

## Related Pages

- [TDD_Tiles § Surface Types](TDD_Tiles#surface-types) — speed modifier definitions
- [TDD_Tiles § Tile-Affecting Entities](TDD_Tiles#tile-affecting-entities) — conveyor, tarpit, ice_patch
- [TDD_Tiles § Time Scale & Tick Conversion](TDD_Tiles#time-scale--tick-conversion) — per-second to per-tick conversion
- [TDD_GM-Config](TDD_GM-Config) — master parameter registry
- [TDD_Enum-Tables](TDD_Enum-Tables#surface-types) — surface types DDL
- [Discussion_Entity-Instance-Overrides](Discussion_Entity-Instance-Overrides) — friction modifier, acceleration design
- [GDD_Combat-Mechanics](../GameDesign/GDD_Combat-Mechanics) — projectile types, splash damage
