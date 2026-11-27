# TDD: Parallax and Scrolling (editor and game)

> **TL;DR:** Stop configuring Godot's `Parallax2D`. One pure function in `sstd-core` places
> every backdrop layer from the view (camera centre, zoom, viewport size), the map's anchor and
> the layer's depth. The editor and the game call the same function; in Godot both use one
> shared `WorldView` scene. Godot 4.7 stays for the editor; the not-yet-built game client may be
> Godot, Bevy or Fyrox (an open option, decided at implementation step 4), because only the
> drawing step is engine-specific. Collision stays in the Rust tile-grid engine. This fixes #88 (stagger), #90 (moving sun), #99 (clipped bands) and the 240 px
> vertical limit by construction. Section 6: steps 1-2 (Rust only) are code-complete, steps 3-7
> remain; sub-pages hold the detail.

Supersedes the rendering, coverage, data and config parts of
[TDD_Parallax-Background](TDD_Parallax-Background) (its section 3, section 3.3, section 4, section 4.2 draw path, section 7).
Its layer model (section 2), hole rules and art generator (section 4.1) still apply. Issues: #68, #87, #88,
#90, #91, #99, #100, #101.

| Sub-page | Holds |
|---|---|
| [Evaluation](TDD_Parallax-Scrolling.Evaluation) | why approaches A-D failed; engine options and the decision |
| [Math](TDD_Parallax-Scrolling.Math) | the function, registration, repeat, coverage, zoom, worked examples |
| [Data](TDD_Parallax-Scrolling.Data) | `stack.json`, world `backdrop.json`, names, validation, migration |
| [Verification](TDD_Parallax-Scrolling.Verification) | GDD traceability; tests with their mutations |

---

## 1. Why

Four attempts (A-D in [Evaluation](TDD_Parallax-Scrolling.Evaluation)) each fixed one symptom
and met the next. They share one root: where a `Parallax2D` layer lands depends on engine
state SSTD does not own (the camera's canvas, its centred `half_viewport * rate` term,
`screen_offset`, `repeat_times`). Each fix was a measurement of that state for one window size.
Meanwhile the Map Editor never showed parallax, and no game renderer exists yet.

## 2. Decisions

| # | Decision | Why |
|---|---|---|
| D1 | Keep Godot 4.7 for the editor; the game client may be Bevy or Fyrox (option, @me) | Godot physics is unused anyway; its value is the editor UI. No game renderer exists yet, so a Rust game client rewrites nothing; decide at step 4. Godot, Bevy and Fyrox are scored side by side in Evaluation sections 3-4 (30 / 25 / 25 overall; by role 15 / 12 / 12 game client, 8 / 5 / 5 editor) |
| D2 | Own the parallax math in `sstd-core::parallax` (Rust, no Godot types) | testable with `cargo test`; reusable by a future Rust render client |
| D3 | Registration at an explicit anchor, about the view centre | all layers line up at the anchor for every window size: no stagger (Math section 3) |
| D4 | Vertical coverage by per-layer edge fills; the camera is bounded by the map only | any map height and zoom is covered; the 240 px clamp is deleted (Math section 5) |
| D5 | One `WorldView` scene for the editor, the Simulator and the game, while the game client is Godot (D1) | one code path; the camera lives in a `SubViewport`, so it cannot move UI (lesson of #89). A Bevy client replaces only this scene (Evaluation section 4) |
| D6 | Backdrops are drawn by one `ParallaxDraw` node per plane, on `CanvasLayer`s | the camera moves the tiles only; backdrop placement is explicit and inspectable |
| D7 | Fields `parallax_depth` / `draw_order` / tile `z_depth` | three quantities, three names (Data section 2) |
| D8 | Sun and moon are their own layer at an infinite `parallax_depth` | rate `0`: fixed on screen, never tiles (#90) |
| D9 | Game `zoom = 1`; editor zoom ladder `2 / 1 / 0.5 / 0.25` | @me 2026-10-09; zoom is optical, so parallax is unchanged in relative terms (Math section 6) |

## 3. Architecture

```
WorldView              (Control, @tool, owns pan/zoom + the poll loop)
+-- SubViewportContainer (stretch = true)  absorbs GUI mouse events -> _input(), not _unhandled_input()
    +-- Viewport       (SubViewport: own canvas, own camera)
        +-- BackPlane      (CanvasLayer, layer = -1)  +-- ParallaxDraw  plane = back
        +-- World          (Node2D: one ScreenGridDisplay per occupied screen at (col*1920, row*1056),
                            entities; a screen draws only when it intersects the view rect)
        +-- Camera2D       position = cam_center, zoom = zoom
        +-- FrontPlane     (CanvasLayer, layer = 1)   +-- ParallaxDraw  plane = front
        +-- Overlay        (CanvasLayer, layer = 2, follow_viewport_enabled = true)
                           editor only: grid, dashed outline, brush cursor
+-- Overlay / StatusLabel  (Control siblings, outside the container)
```

A `CanvasLayer` is not moved by the `Camera2D`, so only `World` follows the camera. The
editor's overlays sit on `Overlay`, above the front plane, so foreground art never hides the
grid or the cursor; `follow_viewport_enabled` makes that layer track the camera like `World`
([CanvasLayer](https://docs.godotengine.org/en/stable/classes/class_canvaslayer.html#class-canvaslayer-property-follow-viewport-enabled)).
The game has no `Overlay`; its HUD lives outside the `SubViewport`. `ScreenGridDisplay` is
the existing `tile_grid_display.gd` draw code under a positioned parent; culling, filtering at
zoom `< 1`, undo across seams and the active screen: [Math](TDD_Parallax-Scrolling.Math)
section 7 "Editor world".
`ParallaxDraw._draw()` asks the bridge for placements and draws each layer with
`draw_texture_rect(texture, rect, tile = true)` (`texture_repeat` enabled), plus its fill
rectangles. It redraws when the `ViewState` changes, not every frame.

```plantuml
@startuml
actor Player
participant "Rust sim\n(sstd-core)" as Sim
participant "CameraController\n(game or editor)" as Cam
participant "SstdBridge" as Bridge
participant "sstd-core::parallax" as Par
participant "ParallaxDraw\n(back, front)" as Draw
participant "Camera2D + World" as World
Player -> Sim : input (game)
Sim -> Cam : player render position (interpolated)
Player -> Cam : pan / zoom / screen jump (editor)
Cam -> Cam : clamp to map bounds -> ViewState
Cam -> World : position, zoom
Cam -> Draw : ViewState changed
Draw -> Bridge : parallax_placements(view, anchor, stack, plane)
Bridge -> Par : place_layer() per layer
Par --> Draw : placements
Draw -> Draw : draw fills + tiled textures
@enduml
```

Each viewport owns one `ViewState` (a player, a bot agent, the GM camera, a future split
screen). Nothing is global, which is what the EvE/ZvZ visibility rule needs.

## 4. Camera rules

| Rule | Game | Editor |
|---|---|---|
| Follow | player render position, both axes (@me 2026-10-09) | none; free pan by middle drag and arrow keys (the two scrollbars #107 removed are not replaced — section 4.1) |
| Bounds | the map rectangle (Math section 5) | the map rectangle plus one screen of margin on every side (@me 2026-10-09) |
| Window | always `1920 x 1080` logical px, scaled to the window with the aspect kept, letterboxed when it differs (@me 2026-10-09; the game scene sets `Window.content_scale_*` to `canvas_items` + `keep` at runtime, the shared project file stays unchanged): one screen wide on every monitor, so `view_w/h_px` is constant. `cam_center` is snapped to a multiple of `1 / zoom` world px so tiles and backdrops share one screen pixel grid (Math section 2; unsnapped at zoom `< 1`) | the `WorldView` panel is any size, no letterbox; `view_w/h_px` = panel size (Math section 7 "Window"); snapping as Math section 2 |
| Zoom | always `1` | ladder `2 / 1 / 0.5 / 0.25` on Ctrl+wheel and `+` / `-` (plain wheel stays brush radius); zoom keeps the world point under the cursor fixed by moving `cam_center` |
| Start | player's last screen, or the scenario start screen | the screen chosen in the screen spinner or minimap |
| Jump | teleport = cut (@me 2026-10-09): camera snaps, stack swaps on the same frame if the corridor's stack differs (textures preloaded on entering the teleporter's screen, Math section 7 "Cut frame") | spinner or minimap pick moves `cam_center` to that screen's centre and makes it the active screen for add / delete / move / clone |
| Parallax | always on | always on (live preview); per-layer `visible`/`opacity` from editor prefs |
| Bad stack | falls back to `neutral_default`, one `FALLBACK` journal line, never crashes (Data section 4) | same, plus the failure shown in the status HUD |
| Edit target | - | the cell under the cursor (@me 2026-10-09): world px -> world tile `(floor(world_px_x / 32), floor(world_px_y / 32))` -> screen `(floor(tile_col / 60), floor(tile_row / 33))` + local tile. A stroke that crosses a seam edits both screens. A cell with no screen (margin or an empty L-shape cell) is not painted; it logs `editor.paint SKIP no_screen cell=<col,row>` |

Screen seams are invisible: the camera works in world pixels and never snaps to screens while
following. The gRPC `CameraService.ScrollTo` of
[TDD_Agent-Action-Architecture](TDD_Agent-Action-Architecture) sets `cam_center`; a zoom RPC is
a follow-up there. Input, resize, HiDPI and headless behaviour: [Math](TDD_Parallax-Scrolling.Math) section 7.

### 4.1 Editor camera input (the contract)

#107 deleted the scrollbars together with the `Parallax2D` wiring they drove, so until issue
#119 the Simulator had no camera control at all: no pan, no zoom, no jump. This is the contract
that builds the other two controls of the table above and restores the first.

**Ownership.** `WorldView` owns pan and zoom, because it owns the `Camera2D` and the poll loop
that re-queries the bridge whenever `cam_center`, `zoom` or the view size changes
(`_poll_view_state`): one write through `move_camera_to()` is the whole of the wiring. `main.gd`
owns exactly one thing, the Start and Jump rows below.

**Input map.** Pointer events act only while the `WorldView` is visible and the pointer is
inside its rect; keys act only while it is visible and **no visible text-entry Control has
focus**. The visible qualifier matters: a `SpinBox` on a hidden tab can still be the focus owner,
and treating that as "typing" would block arrow-pan for the rest of the session after any other
tab's field was focused. A visible `SpinBox` does consume the arrow keys, which is the case the
guard exists for.

| Event | Effect |
|---|---|
| middle-button drag | pan by `-motion.relative / zoom` (grab the world: drag right, the world moves right), then clamp and snap (Math section 2) |
| `ui_left` / `ui_right` / `ui_up` / `ui_down`, key echo included | pan one step of `view_px / (8 * zoom)` world px |
| Ctrl+wheel up / down | next / previous rung of the zoom ladder, anchored on the cursor |
| `+` / `-` | the same rung step, anchored on the view centre |
| plain wheel | untouched: it stays the Map tab's brush radius (G14) |

The handler is `_input()`, not `_unhandled_input()`: the `SubViewportContainer` has
`stretch = true` and consumes GUI mouse events, so a middle press never reaches unhandled input.

**Consumed arrows (issue #120).** An arrow that pans is marked handled with
`get_viewport().set_input_as_handled()`, so it stops at the Simulator. This is not tidiness:
`ui_left` / `ui_right` are also the focused `TabBar`'s focus-navigation actions, so an unconsumed
press pans the camera *and* moves the tab selection. It reads as a half-broken control because
the Simulator is the right-most tab — right-arrow has no tab to move to, and only left-arrow
visibly jumps away. The consume happens whether or not the camera actually moved: an arrow at
the editor bound is still an arrow the Simulator handled. A key that matches no arrow is left
alone, and the zoom inputs are not consumed because nothing else claims them.

**Latch.** A drag is latched on the middle press (inside the rect only) and cleared on the
release **wherever the pointer is**, and it is also cleared on every frame in which the view is
not visible. `visibility_changed` cannot do that second job: a `TabContainer` hides the *page*,
not the `WorldView` inside it, so the node's own `visible` never changes and the signal never
fires. `_process` still runs while the page is hidden, so the clear belongs there, and without it
a drag that spans a tab switch resumes panning when the tab comes back.

**Bounds.** The editor bound is the map rectangle grown by one screen on every side (Math
section 5), derived on demand from `ScreenStore.bounds()` and the screen size in the grid config
and never cached, so add / move / clone of a screen needs no invalidation.
`ScreenStore.bounds()` seeds its min/max at `(0, 0)`, so `(0, 0)` is always inside the
rectangle; that is the screen grid's own convention, not a defect in the bound. It also means a
store with **no screens registered** returns `Rect2i(0, 0, 1, 1)`, so a world that has not been
authored yet gets the origin screen plus the one-screen margin and the ordinary clamp — pan and
zoom work inside it. Only a `WorldView` with no store or no grid config injected at all (the
scene opened bare, before `main.gd` wires it) skips the clamp. The clamp is
`CameraController.clamp_center()`, the same function the game camera uses, promoted from private
to `static` so there is one copy; its small-bound case is Math section 5's rule.

**Zoom** is the ladder only, never an intermediate value, with the anchored centre move and the
new `Camera2D.zoom` written in the same frame so the poll sees one change. Formula and the
optical-zoom argument: Math section 6. Snapping follows Math section 2 exactly: `cam_center` is
kept on a multiple of `1 / zoom` world px while zoom is `>= 1` (whole px at `1`, half px at `2`),
and **not** snapped on the `0.5` / `0.25` rungs, where the screen-pixel grid is already coarser
than a world pixel.

**Start and Jump are one rule.** The camera is observable only while the Simulator tab is
showing, and a spinner or minimap pick cannot be made while it is showing, so both rows are
*entering the Simulator tab centres the camera on the active screen*. That is deliberately
always rather than remembering a pan from an earlier tab visit: the tab is not a persistent
viewport, and the Start row defines its subject as the screen chosen in the spinner or minimap.
No signal is added to the map or placement editor — their picks end in
`set_value_no_signal`, so `value_changed` alone would miss them.

**Which screen is "active".** The two editors each hold a `_screen_id`, and `main.gd` copies
Map's into Placement on entering the Placement tab, never the reverse. The Simulator therefore
reads the id from the tab the user actually left: Placement's when the previous tab was
Placement, otherwise Map's. Reading, not copying, keeps the two editors' state as it is today and
makes a pick made inside the Placement tab reach the camera (G20).

**The game is untouched.** `CameraController` still follows its target and still refuses
`zoom != 1` (G6); nothing in this contract reaches the game scene.

## 5. Physics and simulation boundary

- Collision is the tile grid: `is_walkable` plus the 4-bit `sub_tile_mask`, resolved by the
  kinematic Rust engine of [TDD_Physics](TDD_Physics). No Godot physics node is used, now or in
  this design.
- Backdrop and foreground layers never collide. The only route from art to collision is the
  explicit image-to-tiles import (#76).
- Camera and parallax are render state of one client. They are never part of the simulation
  state, its hash or its replay, so they cannot affect determinism.
- The 24 px of the 1080 px view below a 1056 px screen is the next row (GDD_World-Layout); on a
  one-row map it shows the backdrop fill, not a UI border.

## 6. Implementation order (one ticket per step, filed 2026-10-10)

One issue per step, so each step lands and closes on its own. The epic hub #68 stays open until
all seven land. The first slice is steps 1-3, Rust only, with no Godot scene change.

Status column: the design's own progress record. `code-complete` means built and green on an
unpushed branch, awaiting review and the merge back; `landed` would mean on the default branch. The
commit reference lives on the step's ticket, never here (a wiki page carries issue numbers, not
hashes).

| Step | Ticket | Work | Closes | Status |
|---|---|---|---|---|
| 1 | #104 | `sstd-core::parallax`: `place_layer`, `validate`, fallback, manifest migration, tests U1-U11, U13-U17, U19-U21 (U12 when the sim exists) | #91 | **code-complete** 2026-10-13 (the `Depth` wire form switched 2026-10-11) |
| 2 | #105 | `gen-backdrop` emits `stack.json` with fills from the real edge rows, a 1080 px sky without the disc, and `sun.png`; U18, U22 | #90 | **code-complete** 2026-10-15 (`gen-backdrop` 28 tests, `sstd-core` 134) |
| 3 | #106 | `SstdBridge.parallax_placements` | - | **landed** on `trunk` (issue #106 still open) |
| 4 | #107 | `WorldView` + `ParallaxDraw`; the Simulator uses it; `Parallax2D` and `backdrop_preview.tscn` removed; game camera controller and stretch settings; G1, G3, G5, G6, G7, G9, G12, G13, G15, S1 | #88, #99, #101 | **landed** 2026-10-19 (issue #107 closed) |
| 5 | #108 | Map Editor on `WorldView`: `ScreenGridDisplay` per screen with culling, free scroll, zoom ladder, live parallax, paint mapping, `Overlay`; G2, G10, G16, G17 (the zoom path itself is step 8's) | #87, #100 | pending |
| 6 | #109 | World archive `backdrop.json` + legacy `layers.json` reader; G4 | - | pending |
| 7 | #110 | **Deferred until the archive has corridors** ([TDD_World-Archive](TDD_World-Archive) work, not this design): per-corridor stack and anchor override, teleport preload and swap; G11 | - | deferred by design |
| 8 | #119 | Simulator camera: pan (middle drag, arrow keys), editor bound (map + one screen), the zoom ladder anchored on the cursor, start/jump on tab activation. Input contract section 4.1, math in Math sections 6.1/6.2; G8, G14, G18, G20 | - | **landed** on `trunk` (issue #119 closed) |

## 7. Resolved and open questions

`C<n>` is the numbering of the GDD/TDD contradiction audit done for this run (25 items, summarised in
[the post-mortem](PostMortem_Parallax-Scrolling-2026-10-09) section 2). Items not listed are out of scope.

| Question (from the GDD/TDD audit) | Outcome |
|---|---|
| C1: what the 24 px is (GDD_World-Layout vs TDD_Map-World "UI border") | **Resolved** for the 24 px: the next row (section 5); TDD_Map-World wording corrected. **Open** (@me): Blueprint 2A's Top UI and Command UI bars (GDD_Combat-Mechanics) are far taller than 24 px; whether they overlay the 1080 view or shrink it is a HUD decision outside this design. The function takes `view_h_px`, so either answer works |
| C2: sky height 1080 + 240 vs a 1056 px screen | **Resolved:** sky is 1080 (the reference view); fills cover the rest |
| C3: 240 px vertical clamp vs two-row maps | **Resolved:** clamp deleted; bounds come from the map |
| C4: is there a main-view zoom (`repeat_times`); is Blueprint 2B "Zoomed-Out Panoramic Map" a view mode | **Resolved:** editor only (D9); copies derived per frame. Blueprint 2B is a diagram of a two-row map, not a game zoom (game is always 1:1, @me) |
| C7: camera-driven vs `scroll_offset`-driven layers | **Resolved:** neither; placements are computed (D2, D6) |
| C8: moving, tiling sun | **Resolved:** D8 |
| C9: `z_depth` / `depth` name clash | **Resolved:** D7 |
| C10: where the stack is stored and bound | **Resolved:** Data section 3 |
| C11: one stack per biome vs many-to-many palettes | **Resolved:** world chooses; `biome_defaults.json` proposes |
| What the camera does on a teleport, and to the backdrop | **Resolved** (@me 2026-10-09): cut, stack swap on the same frame (section 4) |
| Mouse wheel wanted for both zoom and brush radius | **Resolved:** wheel stays brush radius; editor zoom is Ctrl+wheel and `+` / `-` (section 4) |
| Two foreground mechanisms (tile `z_depth +1` vs front plane) | **Resolved:** both kept, different rates (Data section 2) |
| Does compile-time checking outweigh the other six criteria (Evaluation section 3)? Godot scores `3` there, Bevy and Fyrox `4`; the totals still favour Godot (30 vs 25) | **Open** (@me): if weighed as a gate, the step-4 game client becomes a Rust client (Bevy or Fyrox, after both tiling spikes); the editor stays Godot either way |
| Letterbox scale filter on non-integer scales such as 1440p (`LINEAR` soft, `NEAREST` uneven, integer scale with 320 / 180 px bars) | **Open** (@me): design assumes `LINEAR` (Math section 7) |
| How two local co-op players share one screen | **Open** (@me): one `ViewState` per viewport supports split screen; the GDD has no split-screen rule |
| Minimap window size (SVG 5 screens vs text 1/2/4) and its vertical follow target | **Open:** minimap TDD, not this page |
| Village hub has a parallax palette but an isometric view | **Open** (@me): keep as art reference or drop the row |
| Do N/S corridors scroll horizontally or vertically | **Open** (@me): this design supports both; the GDD must say |
| Stale grid sizes (30 x 16, 20 x 15, 64 px) in other pages | **Open:** separate cleanup, not parallax |

Run record: [PostMortem_Parallax-Scrolling-2026-10-09](PostMortem_Parallax-Scrolling-2026-10-09).
