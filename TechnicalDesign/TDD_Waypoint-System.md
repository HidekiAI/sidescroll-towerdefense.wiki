## Tile Constraint

- No two waypoints may occupy the same tile.
- Exception: a teleporter pad and a waypoint **can** share a tile (they are different entity types with separate routing tables).

## Invisible Waypoints (Paired Entity)

For loops requiring a waypoint to connect back to itself (e.g., tower guard radius patrol), a special **invisible waypoint** entity bundles two internal waypoints into one visible node:

**WI** =  — two internal waypoints at the same position, sharing a tile because they are children of a single invisible-waypoint entity.

### Guard Radius Loop Example

- **WI1** =  at one end of the tower's diameter.
- **WI2** =  at the opposite end.
- Internal unidirectional path:  (loop).
- Visual display:  — appears bidirectional but is internally unidirectional.

### Why Not 4 Regular Waypoints?

A 4-waypoint loop () would require W4 and W1 to share a tile for the return link, which violates the tile constraint. The invisible waypoint solves this by collocating the pair under a single entity.

## Implementation Notes

- Invisible waypoints are not player-placeable — they are created automatically by the game engine when:
  - A tower is placed (creates WI1/WI2 for guard radius).
  - A teleporter link loops back to a waypoint chain start.
- The  SQL table includes an  boolean and a  referencing the paired WI entity:

```sql
CREATE TABLE waypoints (
    id INTEGER PRIMARY KEY,
    world_tile_x INTEGER NOT NULL,
    world_tile_y INTEGER NOT NULL,
    is_invisible BOOLEAN DEFAULT 0,
    parent_id INTEGER REFERENCES waypoints(id),
    maintenance_timer INTEGER DEFAULT 0
);
```

- Routing logic treats WI as a single hop: when a unit reaches WI1, it is routed through the internal W1a→W2a path automatically, then W2b→W1b to complete the loop. The unit never sees the internal waypoints — they are resolved at the routing layer.

<a id="gm-config"></a>
## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| wp_maxWaypointsPerTower | int | 2 | Waypoints auto-created per tower (guard radius loop) |
| wp_maintenanceInterval | int | 600 | Seconds between maintenance cycles |
| wp_maintenanceCost | int | 5 | 魔石 per maintenance cycle per waypoint |
| wp_decayRate | float | 0.01 | Durability lost per tick when unmaintained |
| wp_autoLinkRange | int | 5 | Max distance (slots) for auto-linking new waypoints |
| wp_maxLinksPerWaypoint | int | 4 | Max outgoing links from a single waypoint |
| wp_sharedSlotAllowed | boolean | true | Allow waypoint + teleporter pad on same tile |
| wp_invisibleWaypointEnabled | boolean | true | Enable auto-created invisible waypoints for guard loops |
