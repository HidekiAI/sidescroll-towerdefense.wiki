## Enemy Hazards

### Sappers

Enemy type that targets infrastructure — prioritizes towers, walls, transport vehicles, and refueling stations over units. Requires counter-strategy: armored haulers, patrol units, or dedicated interdiction.

### Caltrop Droppers

Area denial deployables that slow and damage enemies on contact. Can be placed by player units or dropped as retrofits on existing traps. Scales with tech tier (rusty caltrops → poisoned → magically sharpened).

## Player Hazards

### Traps

Expandable beyond セラフィナ's alarm system:

- **Pit traps** — instant-kill on fall, but one-use; requires terrain preparation
- **Spike traps** — damage over time while enemy is pinned; reusable after reset
- **Snare traps** — root enemy in place for duration; enables focus fire

### Poison Multiplier

Stacking poison damage amplification mechanic. Each successive poison application on the same target multiplies the tick damage (e.g., 1× → 2× → 4× → 8×). Synergizes with [ニア's Toxin branch](GDD_Skill_Trees.Characters.Nia) and slows from traps/terrain.

## Terrain Hazards

See [Teleportation & Multi-Screen](GDD_Gameplay.Teleportation) for teleporter-pit integration.

- **Quicksand** — roots enemies, reduces accuracy
- **Fog** — reduces enemy vision and accuracy; protects allied stealth units. This is atmospheric fog (a visibility and accuracy modifier), **not fog-of-war**: the game has no fog-of-war concept, because it is not an RTS played against another player. Fog-of-war is fun in PvP, which the design does not have and most likely never will. Render it on its own layer above the tiles, never by lowering a tile's alpha: that alpha is the collider, so a "foggy" tile is a hole in the floor. Lifting the fog is one change to the layer's alpha, not a re-cut of the art ([TDD_Physics](TDD_Physics) ground profile).
- **Fire patches** — damage over time, can spread to nearby enemies
