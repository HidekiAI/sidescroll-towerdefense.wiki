## World Layout & Navigation

The game splits its perspective between the peaceful development of the hub and the high-stakes execution of field defense.

### The Main Village Hub (Top-Down / Isometric)

- **Structure:** The central hub features the primary base building (starting as a primitive hut and evolving into a fortified stone keep) surrounded by four primary exits aligned to the cardinal directions: **North, East, South, and West**.
- **Specialist Quarters:** Dedicated workspaces for the Architect, Engineer, Blacksmith, and Alchemist populate the village grounds. These spaces visually upgrade from crude workshops to state-of-the-art labs as the specialists level up.

### The Overworld Movement Map

- **Layout:** Modeled after classic global progression maps (e.g., _Super Mario_ world maps). The game world is a continuous, stretching road network mapped entirely along the N, E, S, and W axes.
- **Real-Time Backtracking:** To progress, the player must physically walk, run, or teleport along these roads. For example, if you are defending a checkpoint 3 screens deep to the North, but your established frontline 6 screens deep to the West flashes an alert, you must physically travel back across the paths to handle the crisis.

### Side-Scrolling Defense Zones

When entering an active path checkpoint, the view transitions into a side-scroller.

- **Scale:** Standard encounter maps span **2 to 3 screens wide**, allowing players to scout ahead, fortify layouts, and fall back if a position is overrun.
- **Topography & Verticality:** Maps feature complex layers mimicking classic tactical platformers (_Abuse, Super Metroids, Lemmings, Prince of Persia_). Levels include:
    - _Deep Caves:_ Distinct upper and lower subterranean pathways requiring separate defensive clusters.
    - _High Ridges:_ Natural hills requiring players to climb heights to construct dedicated anti-air batteries against descending enemy gunships.

---

## Blueprint 1: Main Village Hub (Top-Down / Isometric View)

This layout visualizes the tactical management mode where players coordinate base upgrades and run back and forth between the active cardinal highway expansions.

### Widescreen Screen Space Allocation Matrix

```text
+---------------------------------------------------------------------------------------+
| [Top UI] Resources: Wood | Stone | Cement | Chemicals || Global Group ExP Pool: 1,450 |
+---------------------------------------------------------------------------------------+
|                                  | NORTH HIGHWAY |                                    |
|                                  |   [Locked]    |                                    |
|                                  +-------+-------+                                    |
|                                          |                                            |
|                 +----------------+       |       +----------------+                   |
|                 | LILA'S STUDIO  |       |       | GEMAMA'S FORGE |                   |
|                 | (Architect)    |       |       | (Blacksmith)   |                   |
|                 +----------------+       |       +----------------+                   |
|                                          |                                            |
|  WEST HIGHWAY   <------------------- CENTRAL HUT -------------------> EAST HIGHWAY    |
| [Active Level]                       (Town Keep)                             [Locked] |
|                                          |                                            |
|                 +----------------+       |       +----------------+                   |
|                 | BUNNIRA'S YARD |       |       | NIA'S LAB      |                   |
|                 | (Engineer)     |       |       | (Alchemist)    |                   |
|                 +----------------+       |       +----------------+                   |
|                                          |                                            |
|                                  +-------+-------+                                    |
|                                  | SOUTH HIGHWAY |                                    |
|                                  |   [Locked]    |                                    |
+---------------------------------------------------------------------------------------+
| [Bottom UI]  [Hero Level: 12]  [Skill Trees]  [Gacha Drawer]  [Overworld Map Mode]    |
+---------------------------------------------------------------------------------------+
```

### Key Visual Assets & Focal Points

- **The Center Keep:** A evolving stone structure shifting from a thatched roof hut to a masonry castle depending on the overall village level checkpoint metrics.
- **The Four Highways:** Wide cobblestone roads leading directly out to the map borders. The **West Highway** shows glowing activation symbols indicating an operational, active front line.
- **Specialist Sub-Stations:** The 4 support buildings are spaced cleanly around the corners, showcasing structural identifiers matching their heights and trade kits (Lila's blueprints, Gemama's gems, Bunnira's clockwork gears, Nia's distillation test tubes).

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/gameplay/village.png)
