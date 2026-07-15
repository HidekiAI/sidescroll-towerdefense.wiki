## Slot Constraint

- No two waypoints may occupy the same slot.
- Exception: a teleporter pad and a waypoint **can** share a slot (they are different entity types with separate routing tables).

## Invisible Waypoints (Paired Entity)

For loops requiring a waypoint to connect back to itself (e.g., tower guard radius patrol), a special **invisible waypoint** entity bundles two internal waypoints into one visible node:

**WI** = `{Wa, Wb}` — two internal waypoints at the same position, sharing a slot because they are children of a single invisible-waypoint entity.

### Guard Radius Loop Example

- **WI1** = `{W1a, W1b}` at one end of the tower's diameter.
- **WI2** = `{W2a, W2b}` at the opposite end.
- Internal unidirectional path: `W1a → W2a → W2b → W1b → W1a` (loop).
- Visual display: `WI1 ↔ WI2` — appears bidirectional but is internally unidirectional.

### Why Not 4 Regular Waypoints?

A 4-waypoint loop (`W1 → W2 → W3 → W4 → W1`) would require W4 and W1 to share a slot for the return link, which violates the slot constraint. The invisible waypoint solves this by collocating the pair under a single entity.

## Implementation Notes

- Invisible waypoints are not player-placeable — they are created automatically by the game engine when:
  - A tower is placed (creates WI1/WI2 for guard radius).
  - A teleporter link loops back to a waypoint chain start.
- The `waypoints` SQL table includes an `is_invisible` boolean and a `parent_id` referencing the paired WI entity:

```sql
CREATE TABLE waypoints (
    id INTEGER PRIMARY KEY,
    slot_x INTEGER NOT NULL,
    slot_y INTEGER NOT NULL,
    is_invisible BOOLEAN DEFAULT 0,
    parent_id INTEGER REFERENCES waypoints(id),
    maintenance_timer INTEGER DEFAULT 0
);
```

- Routing logic treats WI as a single hop: when a unit reaches WI1, it is routed through the internal W1a→W2a path automatically, then W2b→W1b to complete the loop. The unit never sees the internal waypoints — they are resolved at the routing layer.
