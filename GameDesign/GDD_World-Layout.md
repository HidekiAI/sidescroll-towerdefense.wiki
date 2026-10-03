## World Layout & Navigation

The game splits its perspective between the peaceful development of the hub and the high-stakes execution of field defense.

### The Main Village Hub (Top-Down / Isometric)

- **Structure:** The central hub features the primary base building (starting as a primitive hut and evolving into a fortified stone keep) surrounded by four primary exits aligned to the cardinal directions: **North, East, South, and West**.
- **Specialist Quarters:** Dedicated workspaces for the Architect, Engineer, Blacksmith, and Alchemist populate the village grounds. These spaces visually upgrade from crude workshops to state-of-the-art labs as the specialists level up.

### The Overworld Movement Map

- **Layout:** Modeled after classic global progression maps (e.g., _Super Mario_ world maps). The game world is a continuous, stretching road network mapped entirely along the N, E, S, and W axes.
- **Real-Time Backtracking:** To progress, the player must physically walk, run, or teleport along these roads. For example, if you are defending a checkpoint 3 screens deep to the North, but your established frontline 6 screens deep to the West flashes an alert, you must physically travel back across the paths to handle the crisis.

### Side-Scrolling Defense Zones

When entering an active corridor checkpoint, the view transitions into a side-scroller.

- **Scale:** Standard encounter maps span **2 to 3 screens wide**, allowing players to scout ahead, fortify layouts, and fall back if a position is overrun.
- **Topography & Verticality:** Maps feature complex layers mimicking classic tactical platformers (_Abuse, Super Metroids, Lemmings, Prince of Persia_). Levels include:
    - _Deep Caves:_ Distinct upper and lower subterranean pathways requiring separate defensive clusters.
    - _High Ridges:_ Natural hills requiring players to climb heights to construct dedicated anti-air batteries against descending enemy gunships.

### Minimap (Side-Scrolling Defense Zones)

A minimap overlay for the side-scrolling zones. Toggled with **M** or the **Minimap** button on the HUD. The game **keeps running live** behind it -- it is a glance, not a pause, so the view rectangle and every dot update in real time.

![Minimap schematic: a scrolling window over one screen_y row](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/GameDesign/assets/minimap_schematic.png)

> **MOCKUP, not a screenshot** -- no minimap exists to capture yet. Editable source: [`GameDesign/assets/minimap_schematic.svg`](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/GameDesign/assets/minimap_schematic.svg). It is drawn in *screen units*, not pixels, so it stays correct whichever scale below is chosen.

**Extent.** Exactly one `screen_y` row of the encounter map, across the map's full width.

**The window scrolls, it does not scale.** The minimap panel is a fixed pixel size showing a fixed number of screens `X`. It centres on the player and follows them horizontally:

```text
map_w      = world extent of the current screen_y row, in px
window_w   = X * px_per_screen            (fixed, never derived from map_w)
shown_w    = min(map_w, window_w)         (panel A when the map is the smaller)
left       = clamp(player_x - shown_w / 2, 0, map_w - shown_w)
```

`left` is clamped at both ends, so at the left or right edge the window stops against the map border instead of sliding off it, and it still shows `shown_w` of map. Panel B in the diagram is the three clamp states.

**What is drawn.** A terrain silhouette of the row, plus one dot per entity: **blue = ally**, **red = enemy**, **grey/white = neutral**. Allies and neutrals are shown everywhere in the window. See the open item below for enemies.

**Vertical extent is a rule, not a visual cue.** The viewport is 1920 x 1080 px and one screen is 1920 x 1056 px, so the view already **straddles the next `screen_y` row by 24 px**. That is 2.3% of a screen -- invisible at any minimap scale. The row shown is therefore defined as *the row containing the top edge of the viewport*, and the 24 px overhang is simply part of the neighbouring row. It must not be drawn as a highlight, because a player cannot see it and would be reading a cue that is not there.

#### Open: the scale (px per screen)

This is the one number that changes everything else, and it is not yet decided. It is deliberately not guessed at here.

| px per screen | px per tile | A full-width 1920 px window shows | A 2-screen map | A 3-screen map |
|---|---|---|---|---|
| 60 | 1 | 32 screens | 120 px | 180 px |
| 120 | 2 | 16 screens | 240 px | 360 px |
| 240 | 4 | 8 screens | 480 px | 720 px |
| 480 | 8 | 4 screens | 960 px | 1440 px |

**The consequence that matters:** this page says encounter maps span **2 to 3 screens wide**. At *every* scale in the table, a 2-3 screen map fits inside a full-width window, so `shown_w = map_w` always holds and **the scrolling behaviour never engages**. Panel B would be unreachable code.

So the scale and the window width cannot be decided independently. Either the window is made deliberately narrower than the map -- e.g. 60 px/screen with a 240 px window, giving `X = 4` against a 3-screen map that is 180 px and *does* overflow -- or the scrolling and clamping are dropped and the minimap is a static whole-row strip. Both are defensible; they are different features. **Decide which before building.**

#### Open: the Alarm tower

The decided "red dot = enemy" conflicts with an existing promise. [GDD_Gameplay.Towers](GDD_Gameplay.Towers) lists the Alarm's *entire* effect as:

> | **Alarm** | Triggers alarm when enemy passes; undetected unless enemy has thief class | **Reveals enemy position on minimap** | Unlimited (passive) |

If every enemy is a red dot at all times, the Alarm has no effect -- the minimap grants it for free, and the tower row becomes wrong.

**Recommended resolution, not yet approved:** make the reveal *the thing the Alarm extends*. Without it, enemies are drawn **only inside the view rectangle**. With it, enemies are drawn across the **entire minimap row**, including the screens ahead and behind. That reading is a literal fit to "reveals enemy position on minimap", it makes the scrolling window worth having, and it leaves the Alarm with a real effect. It also keeps the thief-class clause meaningful: a thief is what makes the reveal itself detectable.

If instead enemies are always visible everywhere, then the Alarm's effect has to be rewritten to something else, and that is a change to `GDD_Gameplay.Towers`, not to this page.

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
- **Specialist Sub-Stations:** The 4 support buildings are spaced cleanly around the corners, showcasing structural identifiers matching their heights and trade kits (リラ's blueprints, ゲママ's gems, バニラ's clockwork gears, ニア's distillation test tubes).

![](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/images/gameplay/village.png)
