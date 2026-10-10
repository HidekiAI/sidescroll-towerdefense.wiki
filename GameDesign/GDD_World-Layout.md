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
- **Camera:** the main view is always 1:1 and exactly one screen wide; it never zooms. It follows the player on both axes, so climbing to an upper row moves the view up with them, and it stops at the map's edges. On a window that is not 1920 x 1080 the game renders at 1920 x 1080 and scales to fit, letterboxing when the aspect differs, so the view is one screen wide on every monitor. Screen seams are never visible. A teleport is a cut, not a pan. The backdrop keeps its depth while the view moves: distant layers drift slowly, near ones faster, and the sun or moon stays still. (Technical spec: [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling).)

### Minimap (Side-Scrolling Defense Zones)

A minimap overlay for the side-scrolling zones. Toggled with **M** or the **Minimap** button on the HUD. The game **keeps running live** behind it -- it is a glance, not a pause, so the view rectangle and every dot update in real time.

![Minimap schematic: a scrolling window over a map's full vertical extent](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/GameDesign/assets/minimap_schematic.png)

> **MOCKUP, not a screenshot** -- no minimap exists to capture yet. Editable source: [`GameDesign/assets/minimap_schematic.svg`](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/GameDesign/assets/minimap_schematic.svg). It is drawn in *screen units*, not pixels, so it stays correct at every zoom level below.

**Extent.** The map's full vertical extent, across the map's full width. That is **one `screen_y` row** for a standard encounter map, and **up to two rows** for the panoramic maps in [GDD_Combat-Mechanics](GDD_Combat-Mechanics) Blueprint 2 (`4 Screens Wide: 1 High ---> 2 High ---> 1 High`). Both cases are covered by one rule -- each axis takes `min(map, window)` -- so a 1-row map simply leaves the panel's spare height empty rather than needing its own code path.

**The window scrolls, and it has exactly three zoom levels.** One screen of world occupies `1920 / d` px on the panel, where `d` is the scale divisor: `d = 4` is the most zoomed-in level, `d = 16` the most zoomed-out. At every level the window centres on the player and follows them on both axes:

```text
px_per_screen   = (1920 / d) x (1056 / d)     (one uniform scale, both axes)
screens_shown_w = (panel_w * d) / 1920
shown_w         = min(map_w, window_w)
left            = clamp(player_x - shown_w / 2, 0, map_w - shown_w)
shown_h         = min(map_h, window_h)        (same rule, vertical)
top             = clamp(viewport_top - shown_h / 2, 0, map_h - shown_h)
```

`left` and `top` are each clamped at both ends, so at a map edge the window stops against the border instead of sliding off it, and it still shows `shown_w` of map. Panel B in the diagram is the three clamp states.

Recommended panel **480 x 264** px, which yields a **1 / 2 / 4** screens-wide ladder:

| level | `d` | one screen on the panel | shown (wide x tall) | on a 3-screen-wide map |
|---|---|---|---|---|
| zoom in | 4 | 480 x 264 | 1 x 1 | **scrolls** -- the map is 1440 px |
| normal | 8 | 240 x 132 | 2 x 2 | **scrolls** -- the map is 720 px |
| zoom out | 16 | 120 x 66 | 4 x 4 | fits whole -- the map is 360 px |

Two properties this panel is chosen to guarantee:

- **The normal level scrolls on a standard encounter map.** Standard maps span 2 to 3 screens wide, so a 2-screens-wide window is genuinely narrower than a 3-screen map and `left` actually moves. This page previously carried that question as an unresolved open item; the zoom ladder settles it in favour of the scrolling design, because a static whole-map strip would leave `left` and `top` as dead code.
- **The normal level's 2 x 2 window fits Blueprint 2's 2-High extent exactly**, so a two-row map needs no vertical scrolling at the default zoom.

**Scaling is uniform on both axes, and the panel height is what guarantees it.** `panel_h` must be a multiple of `1056 / d_zoom_in`, where `d_zoom_in` is the *most* zoomed-in level. Here that is `1056 / 4 = 264`, and every level then divides evenly -- 264, 132, 66 -- so terrain is never squashed and the minimap never has a separate x-scale and y-scale. A panel height that is **not** a multiple of 264 is the one thing that would force a mismatch, which is why the panel width is the free dimension and the height is not.

**What is drawn.** A terrain silhouette of the map, plus one dot per entity: **blue = ally**, **red = enemy**, **grey/white = neutral**. Allies and neutrals are shown everywhere in the window. See the open item below for enemies.

**Vertical extent is a rule, not a visual cue.** The viewport is 1920 x 1080 px and one screen is 1920 x 1056 px, so the view already **straddles the next `screen_y` row by 24 px**. That is 2.3% of a screen -- invisible at any minimap scale. The row straddled is therefore defined as *the row containing the top edge of the viewport*, and the 24 px overhang is simply part of the neighbouring row. It must not be drawn as a highlight, because a player cannot see it and would be reading a cue that is not there.

**Constraint carried over from the EvE / ZvZ design.** [TDD_World-Editor](TDD_World-Editor) requires that "none can see what another bot sees unless their viewports overlap", and that no client knows another client exists. A minimap is an information channel, so its contents must be derived from what the *owning* client's own viewport legitimately covers, never from server-global truth. In single-player this is invisible; it is recorded here so that adding a second player later cannot silently leak a rival's tower positions.

#### Open: the panel size

The 480 x 264 px panel above is a **recommendation, not a decision** -- it is the smallest panel that keeps the normal level scrolling on a standard map while satisfying the height constraint, and it is 25% x 24% of a 1920 x 1080 viewport. What *is* decided is the shape of the answer: three levels, 2x steps each way, one uniform scale, and `panel_h` a multiple of `1056 / d_zoom_in`. Widening the panel only widens the window; it does not change the ladder's ratio or the uniform-scale rule.

#### Open: how zoom is triggered

Wheel or keys are both defensible and neither is decided. A mouse wheel is the conventional choice but risks being consumed by the live game behind the overlay, since the minimap does not pause it; discrete keys avoid that but need bindings that do not collide with the combat hotkeys already listed in [GDD_Gameplay.Towers](GDD_Gameplay.Towers).

#### Open: the Alarm tower

The decided "red dot = enemy" conflicts with an existing promise. [GDD_Gameplay.Towers](GDD_Gameplay.Towers) lists the Alarm's *entire* effect as:

> | **Alarm** | Triggers alarm when enemy passes; undetected unless enemy has thief class | **Reveals enemy position on minimap** | Unlimited (passive) |

If every enemy is a red dot at all times, the Alarm has no effect -- the minimap grants it for free, and the tower row becomes wrong.

**Recommended resolution, not yet approved:** make the reveal *the thing the Alarm extends*. Without it, enemies are drawn **only inside the view rectangle**. With it, enemies are drawn across the **entire minimap window**, including the screens ahead and behind. That reading is a literal fit to "reveals enemy position on minimap", it makes the scrolling window worth having, and it leaves the Alarm with a real effect. It also keeps the thief-class clause meaningful: a thief is what makes the reveal itself detectable.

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
