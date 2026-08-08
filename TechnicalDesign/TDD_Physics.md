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

Everything in this document — slope decomposition, surface traction, mass loading, momentum exchange, ice sliding, conveyor override, projectile bounce, escape ramps — is **arithmetic with lookup tables**. None of it requires a rigid body solver.

| Feature | What SSTD Actually Computes | Would Box2D/Rapier Help? |
|---------|---------------------------|--------------------------|
| Tile speed modifier | `speed × multiplier` (table lookup) | No — per-body friction, can't change mid-step per tile |
| Slope decomposition | `speed × cos(30°)` (elementary trig) | No — would need custom joint or motor |
| Ice sliding | `vel × 0.85` per tick (exponential decay) | No — friction model tuned per-contact, not per-tick |
| Surface traction | `accel × 0.3` (ice), `× 1.5` (tarpit) (scalar mult) | No — friction = μN, not a direct scalar |
| Mass loading | `accel / (1 + mass_scale)` (division) | No — mass affects forces, not direct velocity |
| Conveyor | `pos += forced_vel × dt` (position override) | No — would fight constraint solver |
| Escape ramp | `vel -= 800 × dt` (linear decel) | No — needs custom controller |
| Wall bounce | `vx = -vx × 0.6` (negation) | No — restitution only on full collision solve |
| Momentum ramming | `ratio = m1v1 / (m1v1 + m2v2)` (one division) | No — needs contact manifold + impulse solver |
| Downhill bonus | `mass × g × sin(θ) × dt` (trig + mult) | No — gravity already applied, can't add per-body bonus |
| Tile change per frame | Sample tile, recompute mult (array lookup) | No — changing body friction each frame is a hack |
| Time scale | `speed × time_scale` (one mult) | No — engine time step hacks, stability issues |
| Determinism | No solver, no iteration, no floating-point jitter | Hard — need fixed timestep, identical solver settings, no nondeterminism |

**Each one of these features is 1-5 lines of arithmetic.** A physics engine would require creating rigid bodies, configuring friction/restitution materials, managing contact listeners, fighting the constraint solver, and tuning stability settings — for zero gameplay gain.

**Recommendation:** Custom kinematic physics. Reserve a physics engine only if later needs demand it (physics-based puzzles, destructible debris simulation, player-controlled character with complex collision). Even then, sandbox it to that subsystem — the core movement system stays kinematic and deterministic.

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

Entities may define `acceleration_pps2` and `deceleration_pps2` in their entity def. These are the base values on flat terrain with normal surface:

```
// Acceleration (ramp up toward max)
current_speed = min(current_speed + acceleration_pps2 × dt, max_speed_pps)

// Deceleration (braking toward stop)
current_speed = max(current_speed - deceleration_pps2 × dt, 0)
```

If not defined, the entity snaps to `max_speed_pps` instantly (no acceleration curve).

#### Surface & Slope Modifiers on Accel/Brake

```
effective_accel = base_accel × surface_traction × slope_factor
effective_brake = base_decel × surface_traction × slope_factor
```

Where:

| Surface | `surface_traction` | Effect on accel/brake |
|---------|-------------------|----------------------|
| Normal | 1.0 | Standard |
| Ice | 0.3 | Poor traction — long acceleration ramp, very long braking distance |
| Mud | 0.6 | Reduced traction — sluggish accel, long brake |
| Tarpit | 1.5 | High grip — quick accel, very short brake (at cost of low max speed) |
| Rail | 1.0 (dry), 0.5 (wet/icy) | Steel-on-steel traction depends on weather |

And `slope_factor`:
| Slope Direction | `slope_factor` |
|----------------|----------------|
| Flat | 1.0 |
| Uphill (climbing) | `cos(angle) - (mass_scale × sin(angle))` |
| Downhill (descending) | `cos(angle) + (mass_scale × sin(angle))` |

Where `mass_scale` = current load / max capacity (0..1). A fully loaded minecart has `mass_scale = 1.0`, meaning:
- **Uphill**: `cos(30°) - 1.0 × sin(30°) = 0.87 - 0.5 = 0.37` — severely reduced acceleration
- **Downhill**: `cos(30°) + 1.0 × sin(30°) = 0.87 + 0.5 = 1.37` — gravity-assisted acceleration

#### Ice Downhill on 30° Slope

On ice, the combination of poor traction and gravity creates extreme downhill behavior:

- **Climbing**: `effective_accel = base_accel × 0.3 × 0.37` = ~11% of base acceleration. The entity creeps uphill at best. If it stops, it cannot resume climbing without external help.
- **Descending**: `effective_brake = base_decel × 0.3 × 1.37` = ~41% of base deceleration. Braking distance is ~2.4× longer than flat normal. The entity rockets downhill and struggles to stop.
- **Stopped**: Gravity slide takes over (see [Ice Slope Sliding](#ice-slope-sliding-formula)). The cart slides until it hits flat ground or a wall.

Compare to mud downhill: `effective_brake = base_decel × 0.6 × 1.37` = ~82% of base — much more controllable.

### Slope Movement

All elevation changes use a **30° gradient** (1 tile rise per ~1.73 tiles horizontal). When an entity moves across a slope, the effective horizontal speed is reduced because一部分 of the movement budget goes to vertical displacement.

#### Slope Speed Decomposition

```
slope_angle_deg = 30
slope_angle_rad = slope_angle_deg × π / 180

// Horizontal component of movement on a slope
horizontal_speed = effective_speed × cos(slope_angle_rad)
vertical_speed   = effective_speed × sin(slope_angle_rad)

// Result: at 30°, ~87% of speed goes to horizontal, ~50% to vertical
// Moving 640 pps on flat → 554 pps horizontal + 320 pps vertical on 30° slope
```

This applies per tick while the entity is on a slope tile (tile where `elevation_tiles` differs from the previous tile). The entity's pixel Y position changes each tick to follow the slope profile.

#### Surface Interaction on Slopes

| Surface | Climbing Effect | Descending Effect | Sliding |
|---------|----------------|-------------------|---------|
| **Normal** | Standard slope decomposition | Standard slope decomposition | No sliding when stopped |
| **Ice** (1.2×) | Speed bonus applies, but **reduced traction** — entity slips back `gravity × sin(angle) × tick` per tick if not actively climbing | Speed bonus applies + gravity assist. Entity accelerates downhill. | Slides downhill when stopped at `ice_friction_decay` until flat ground |
| **Mud** (0.5×) | Slow climb. 0.5× speed mult makes uphill very slow. No sliding. | 0.5× speed mult + gravity assist partially cancels. | No slide — mud grips |
| **Tarpit** (0.3×) | Extremely slow climb — entity may be unable to ascend. | Slow descent. Gravity assist negated by stickiness. | No slide — tarpit stops all sliding immediately |

#### Ice Slope Sliding Formula

When an entity stops on an icy slope (intended velocity = 0), gravity pulls it downhill:

```
slide_accel = gravity_pps2 × sin(slope_angle_rad) × ice_friction_decay × (1 + mass_scale × 0.5)

// Per tick while on icy slope with no input:
velocity_x += slide_accel × cos(slope_angle_rad) × dt
velocity_y += slide_accel × sin(slope_angle_rad) × dt

// Stop sliding when entity reaches flat ground (elevation change = 0)
// or when captured by a waypoint/tether
// or when hitting a wall tile at the bottom (collision stop)
```

A full minecart on an icy 30° hill slides ~1.5× faster than an empty one. This makes runaway carts a real danger — design catch points or escape ramps at the base of long icy descents.

#### Tarpit Stickiness

Tarpit applies an additional **anti-slide force** that overrides all sliding:
- On flat: entity stops instantly when input stops (no deceleration curve)
- On slope: entity stays in place when stopped (no gravity slide)
- Climbing speed reduced to 0.3× base (but the entity can still move with input)

---

### Vehicle Loading (Minecart)

Minecarts and other haulers have a `capacity` (max load in 魔石 units). Their current `load` affects physics:

```
mass_scale = current_load / max_capacity  // 0 = empty, 1 = full

effective_accel = base_accel / (1 + mass_scale)
effective_brake = base_decel × (1 + mass_scale × 0.5)
max_speed_pps   = base_max_speed / (1 + mass_scale × 0.3)
```

A full cart:
- Accelerates slower (50% of empty acceleration)
- Brakes harder (75% more braking power — more weight = more friction)
- Has lower top speed (~77% of empty)

This interacts with slope physics: a full cart climbing a 30° hill has severely reduced acceleration (weight fights gravity). On descent, the extra weight assists acceleration but also improves braking traction (more weight on wheels).

#### Stopping Distance Examples (30° slope, 640 pps initial speed)

| Condition | Braking Distance | Notes |
|-----------|-----------------|-------|
| Flat, normal | ~5 tiles | Quick stop |
| Flat, ice | ~18 tiles | Slides forever |
| Downhill 30°, normal | ~8 tiles | Gravity fights brakes |
| Downhill 30°, ice | ~30+ tiles | Nearly unstoppable — design escape ramps |
| Downhill 30°, mud | ~11 tiles | Manageable |
| Downhill 30°, tarpit | ~3 tiles | Sticky grip, instant stop |
| Uphill 30°, normal | ~3 tiles | Gravity assists braking |
| Uphill 30°, ice | ~7 tiles | Still slides back |

---

## Surface Load Capacity (Weight & Collapse)

### Concept

Certain walkable surfaces (bridges, wooden platforms, rope bridges) can support only a limited weight. An entity whose `weight` exceeds the surface's `max_weight` causes the surface to collapse — destroying the surface entity and dropping the entity to the terrain below.

### Entity Weight

Every entity definition may specify a `weight` value:

| Entity | weight | Notes |
|---|---|---|
| Adventurer (humanoid) | 1.0 | Light — can cross any bridge |
| Soldier (armored) | 2.0 | Medium — most bridges hold |
| Repairer (bot) | 0.8 | Light — smallest load |
| Minecart (empty) | 3.0 | Heavy — requires reinforced bridge |
| Minecart (full) | 5.0+ | Very heavy — needs stone bridge |
| Catapult | 8.0 | Extremely heavy — most bridges collapse |
| Mammoth | 15.0 | Destroys all but the strongest bridges |

Weight is authored per entity def in `EntityDefEditor.weight` (default 0.0 = weightless, never triggers collapse).

### Surface Max Weight

Walkable surface entities (bridge, platform) define `max_weight`:

| Surface | max_weight | Collapses under |
|---|---|---|
| Rope bridge | 2.0 | Armored soldier, minecarts, catapults |
| Wooden bridge | 5.0 | Full minecart, catapults |
| Stone bridge | 10.0 | Catapult (just barely), mammoths |
| Reinforced bridge | 20.0 | Everything safe |
| Ground (terrain) | 0.0 (unlimited) | Never collapses |

`max_weight = 0.0` means unlimited (default for terrain tiles). `max_weight > 0.0` triggers the collapse check.

### Collapse Resolution

Every physics tick, after position update:

```
for each entity on a walkable surface entity (bridge, platform):
    if surface.max_weight > 0.0 and entity.weight > surface.max_weight:
        // Surface collapses
        destroy(surface)
        // Entity falls to underlying terrain
        entity.world_pixel_y += fall_distance
        // If underlying tile is non-walkable, entity takes fall damage
        if not is_walkable(underlying_tile):
            apply_damage(entity, fall_damage(underlying_elevation_delta))
```

**Collapse consequences:**
1. The surface entity is destroyed (removed from spatial index)
2. The entity drops to the tile below (underlying terrain type)
3. If the underlying tile is air, lava, or water — the entity takes fall damage proportional to the drop height
4. Other entities on the same surface at the time of collapse also fall
5. The collapsed bridge tile reverts to its underlying terrain (no bridge entity → tile-affecting entity removed → terrain resolves to base terrain)

### Weight-Value Interaction

Weight also affects slope physics (see [Slope Factor](#surface--slope-modifiers-on-accelbrake)):

```
slope_factor (uphill) = cos(angle) - (mass_scale × sin(angle))
// where mass_scale = entity.weight / reference_weight (GM Config, default 5.0)
```

A heavy entity climbing a 30° slope is penalized more severely than a light one. This naturally discourages catapults from taking steep routes — they should use gentle slopes or reinforced bridges.

### GM Config Parameters

| Config Key | Default | Description |
|---|---|---|
| `weight_reference_pps` | 5.0 | Reference weight for slope mass_scale calculation |
| `fall_damage_per_tile` | 10 | HP damage per tile of free fall |
| `fall_damage_min_tiles` | 3 | No fall damage for drops under this height |

---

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

Combat hit resolution is **predetermined at action trigger moment** ([GDD_Combat-Mechanics](../GameDesign/GDD_Combat-Mechanics)): if the target is in range and cooldown is ready, the action hits 100% of the time. The projectile animation that follows is **cosmetic** — the damage is already counted. The trajectory simulation below determines *when* the visual impact plays and *where* splash/bounce effects are centered, but not *whether* the primary target is hit.

```
// Each tick, advance projectile position for visual feedback
x_t = start_x + vx × t
y_t = start_y + vy × t + 0.5 × g × t²

// Visual AABB check — triggers splash/destroy animation timing
if aabb_contains(target_aabb, x_t, y_t):
    apply_splash(x_t, y_t, splash_radius_tiles)    // cosmetic splash center
    if bounce_count > 0:
        handle_bounce()
    else:
        destroy(projectile_visual)

// Tile collision for bounce visuals
tile_x = floor(x_t / grid.tile_width_in_pixels)
tile_y = floor(y_t / grid.tile_height_in_pixels)

if is_wall(tile_x, tile_y) and bounce_count > 0:
    handle_bounce()
elif is_wall(tile_x, tile_y):
    apply_splash(x_t, y_t, splash_radius_tiles)
    destroy(projectile_visual)

// Destroy visual if below floor level
if y_t > floor_pixel_y:
    if bounce_count > 0 and floor_is_bounceable:
        handle_bounce()
    else:
        apply_splash(x_t, y_t, splash_radius_tiles)
        destroy(projectile_visual)
```

Splash damage AoE position is computed from the projectile's impact point for visual consistency, but the actual damage application is resolved at the action trigger moment. See [GDD_Combat-Mechanics § Action Resolution](../GameDesign/GDD_Combat-Mechanics#action-resolution) for the deterministic hit flow.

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

980 px/s² = ~30.6 tiles/s² (at 32 px/tile), which is close to Earth gravity scaled to pixel units. Adjustable per scenario via config override.

---

## Collision & Overlap

**Important:** Combat hit resolution is **not** determined by physics collision. All entity-vs-entity combat actions are resolved at trigger time — 100% hit if in range and cooldown ready ([GDD_Combat-Mechanics](../GameDesign/GDD_Combat-Mechanics)). The collision system below handles:
- **Movement blocking** — entities cannot walk through each other or walls
- **Vehicle ramming** — momentum-based collision damage between vehicles
- **Projectile visuals** — collision detection for projectile animations is cosmetic; the hit outcome is already predetermined

### Entity-Entity Collision

Collision is **tile-level and explicit** — no continuous collision detection, no overlap resolution, no push-apart forces:

| Interaction | Detection | Resolution |
|------------|-----------|------------|
| Tower placement | Tile occupancy check | Reject if occupied |
| Mobile entity overlaps stationary | AABB check | Stop movement, pathfind around |
| Mobile-mobile overlap (non-vehicle) | AABB check | Both stop, re-path next tick |
| Vehicle-vehicle head-on | AABB check + velocity dot product | Momentum exchange — see [Vehicle Ramming](#vehicle-ramming) |
| Vehicle hits entity (non-vehicle) | AABB check | Entity takes collision damage, vehicle continues at reduced speed |
| Projectile visual hits entity (non-bounce) | AABB contains point | Destroy projectile visual, trigger splash animation. Damage already applied at action trigger. |
| Projectile visual hits entity (bounce) | AABB contains point | Decrement `bounce_count`, continue flight. Destroy visual when `bounce_count = 0`. Splash animation at each wall bounce. |
| Projectile visual hits wall (non-bounce) | Tile collision | Destroy projectile visual, play impact effect at wall position |
| Projectile visual hits wall (bounce) | Tile collision | Reflect velocity × `bounce_restitution`, decrement `bounce_count`. Splash animation at impact point. |

#### Vehicle Ramming

When two mobile vehicles (entities with `mass_scale > 0`) collide head-on (velocity vectors face each other with dot product < -0.7), a **momentum exchange** resolves the collision instead of a simple stop.

**Momentum calculation:**

```
momentum_a = mass_scale_a × abs(velocity_a) + collision_bonus_a
momentum_b = mass_scale_b × abs(velocity_b) + collision_bonus_b

total_momentum = momentum_a + momentum_b
```

Where `collision_bonus` comes from downhill gravity assist:

| Terrain | `collision_bonus` |
|---------|------------------|
| Flat | 0 |
| Downhill (active descent) | `mass_scale × gravity_pps2 × sin(slope_angle) × dt × 2` |
| Uphill (climbing) | `-mass_scale × gravity_pps2 × sin(slope_angle) × dt` |

**Resolution by momentum ratio:**

```
momentum_ratio_a = momentum_a / total_momentum  // 0..1
momentum_ratio_b = momentum_b / total_momentum  // 0..1

if momentum_ratio_a > 0.7:
    // A dominates — B is destroyed or pushed aside
    destroy(B)
    A.speed *= 0.7                           // A loses some speed
    apply_damage(A, collision_damage × (1 - momentum_ratio_a))

elif momentum_ratio_b > 0.7:
    // B dominates — A is destroyed
    destroy(A)
    B.speed *= 0.7
    apply_damage(B, collision_damage × (1 - momentum_ratio_b))

else:
    // Mutual stop — both take damage proportional to relative velocity
    relative_v = abs(velocity_a - velocity_b)  // closing speed in pps
    collision_damage = relative_v × 0.01       // scaled to HP range
    apply_damage(A, collision_damage × momentum_ratio_b)
    apply_damage(B, collision_damage × momentum_ratio_a)
    A.speed = 0
    B.speed = 0
    // Both re-path next tick
```

#### Example: Ballista Charges Downhill Into Catapult

**Setup:**
- Ballista (empty): `mass_scale = 0.3`, `speed = 500 pps` (downhill, 30°)
- Ballista downhill bonus: `0.3 × 980 × sin(30°) × dt × 2 = 0.3 × 980 × 0.5 × 0.017 × 2 = ~5.0`
- Catapult (loaded): `mass_scale = 0.8`, `speed = 200 pps` (climbing, 30°)
- Catapult uphill penalty: `-0.8 × 980 × sin(30°) × dt = -0.8 × 980 × 0.5 × 0.017 = ~-6.7`

```
momentum_ballista = 0.3 × 500 + 5.0 = 155.0
momentum_catapult = 0.8 × 200 - 6.7 = 153.3
total = 308.3

ratio_ballista = 155.0 / 308.3 = 0.503  // ~50%
ratio_catapult = 153.3 / 308.3 = 0.497  // ~50%

// Both under 0.7 → mutual stop
// Ballista takes damage × 0.497, catapult takes damage × 0.503
// Both stop, both take similar damage — near tie
```

If the ballista were **fully loaded** (`mass_scale = 1.0`) charging downhill:

```
momentum_ballista = 1.0 × 500 + 16.7 = 516.7
ratio_ballista = 516.7 / 670.0 = 0.771  // > 0.7 → ballista dominates

// Catapult is destroyed
// Ballista continues at 500 × 0.7 = 350 pps
// Ballista takes 23% of collision damage
```

This creates a tactical layer: **positioning and momentum matter**. A downhill charge with a heavy cart can destroy an uphill climber. Light scouts should avoid head-on collisions with heavy haulers.

### Tile Collision

Entities cannot enter non-walkable tiles. After each position update:

```
tile_x = floor(world_pixel_x / grid.tile_width_in_pixels)
tile_y = floor(world_pixel_y / grid.tile_height_in_pixels)

if not is_walkable(tile_x, tile_y):
    // Slide along the obstructed axis
    // Attempt movement on X only, then Y only, to find valid position
    ...
```

### Entity Bounding Box

All entities use a tile-aligned AABB for **movement blocking and vehicle ramming**, derived from their entity def `width_tiles` × `height_tiles`. The AABB is **purely cosmetic for combat** — hit/miss is determined by range + LoS at action trigger time, not by AABB overlap ([GDD_Combat-Mechanics](../GameDesign/GDD_Combat-Mechanics)). The AABB is always centered on the entity's pixel position:

```
min_px = world_pixel_x - (width_tiles × grid.tile_width_in_pixels) / 2
max_px = world_pixel_x + (width_tiles × grid.tile_width_in_pixels) / 2
min_py = world_pixel_y - (height_tiles × grid.tile_width_in_pixels) / 2
max_py = world_pixel_y + (height_tiles × grid.tile_width_in_pixels) / 2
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
| `ice_slide_mass_factor` | 0.5 | Additional slide acceleration per unit mass_scale on icy slopes |
| `escape_ramp_decel` | 800 | Deceleration applied by escape ramp tiles (pixels/s²) — stops runaway carts |
| `collision_damage_scale` | 0.01 | Damage multiplier for vehicle ramming (`relative_velocity × scale`) |
| `ramming_dominance_threshold` | 0.7 | Momentum ratio above which the dominant vehicle destroys the other |

Movement speed modifiers for surface types and tile-affecting entities are defined in their respective enum tables (see [TDD_Enum-Tables](TDD_Enum-Tables#surface-types) and [TDD_Tiles § Tile-Affecting Entities](TDD_Tiles#tile-affecting-entities)).

---

## Related Pages

- [TDD_Tiles § Surface Types](TDD_Tiles#surface-types) — speed modifier definitions
- [TDD_Tiles § Tile-Affecting Entities](TDD_Tiles#tile-affecting-entities) — conveyor, tarpit, ice_patch
- [TDD_Tiles § Time Scale & Tick Conversion](TDD_Tiles#time-scale--tick-conversion) — per-second to per-tick conversion
- [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution) — sub-tile collision masks, tile sets, z-depth
- [TDD_GM-Config](TDD_GM-Config) — master parameter registry
- [TDD_Enum-Tables](TDD_Enum-Tables#surface-types) — surface types DDL
- [Discussion_Entity-Instance-Overrides](Discussion_Entity-Instance-Overrides) — friction modifier, acceleration design
- [GDD_Combat-Mechanics](../GameDesign/GDD_Combat-Mechanics) — projectile types, splash damage
