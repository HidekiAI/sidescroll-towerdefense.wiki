# TDD Parallax Scrolling: Traceability and Verification

> **TL;DR:** Every GDD requirement on scrolling and parallax maps to a section or is out of
> scope with a reason (section 1). Each behavioural claim of the design has a **planned** test,
> and each test names the mutation that must turn it red before it is trusted (section 2). No
> test exists yet; U12 waits for the simulator. Part of
> [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling). Detail below.

---

## 1. GDD traceability

`Main` = [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling), `Math` / `Data` = its sub-pages.
`ID` is the requirement number of the evidence audit done for this run (`R` camera and
scrolling, `P` parallax visuals, `E` editor view, `X` physics; `C` contradictions are on the
main page section 7). Every R1-R21, P1-P13, E1-E10 and X1-X12 appears exactly once.

| ID | Requirement (source) | Covered by |
|---|---|---|
| R1 | Screen 60 x 33 tiles at 32 px = 1920 x 1056 ([TDD_Map-World](TDD_Map-World)) | Math section 1 |
| R2 | View 1920 x 1080; the 24 px overhang is the next row and must not be drawn as a cue ([GDD_World-Layout](GDD_World-Layout#minimap)) | Math section 3 one-row map; Main section 5: it shows the next row, or the backdrop fill; nothing marks it (G7 checks the fill colour) |
| R3 | Main view is one screen wide, 1:1 (GDD_Combat-Mechanics Blueprint 2A); any window size letterboxes (@me 2026-10-09) | Main section 4: game `zoom = 1`, logical 1920 x 1080; Math section 7 "Window" |
| R4 | Both axes move, horizontal dominates ([GDD_Art-Direction](GDD_Art-Direction#parallax-background)) | Math section 2, section 4; `vertical_damping <= 1` |
| R5 | Maps 2-3 screens wide, corridors deeper (GDD_World-Layout) | Math section 5 bounds from the map rectangle |
| R6 | Maps up to two rows high (GDD_World-Layout, GDD_Combat-Mechanics Blueprint 2B) | Math section 3 two-row example, section 5 fills |
| R7 | Screen seams invisible, world coordinates continuous, partial screens shown (TDD_Map-World) | Math section 1: one world space, no per-screen camera |
| R8 | Camera starts on the player's last screen or the scenario start (TDD_Map-World) | Main section 4 |
| R9 | Camera follows the player on both axes ([GDD_World-Layout](GDD_World-Layout), rule confirmed by @me 2026-10-09) | Main section 4; G13 |
| R10-R14, R21 | **Out of scope - minimap** (toggle, ladder `d = 4/8/16`, panel 480 x 264, window clamp, dots, zoom trigger; [GDD_World-Layout](GDD_World-Layout#minimap)) | the minimap has its own GDD section and a separate future TDD. Only contact point: its view rectangle is read from the main `ViewState` |
| R15, R19 | Each client sees only its own viewport (GDD_World-Layout EvE/ZvZ); several viewports (agents, GM), no split screen | Main section 3: one `ViewState` per viewport, nothing global |
| R16 | Players backtrack in both directions; westward = negative x ([GDD_World-Layout](GDD_World-Layout), [GDD_Game-Loop](GDD_Game-Loop), TDD_Map-World) | Math section 5: bounds are symmetric, columns may be negative, the function has no direction |
| R17 | Teleport is instant, may cross corridors ([GDD_Gameplay.Teleportation](GDD_Gameplay.Teleportation)); camera cut (@me 2026-10-09) | Main section 4 cut; Data section 3 stack swap; Math section 7 "Cut frame" |
| R18 | Village to corridor is a scene load, village camera pans freely ([TDD_Map-Village](TDD_Map-Village)) | **Out of scope:** separate rendering pipeline; this design starts after the scene load |
| R20 | Runtime camera clamped, editor camera free ([TDD_Agent-Action-Architecture](TDD_Agent-Action-Architecture)); editor bound = map + one screen (@me 2026-10-09) | Math section 5; Main section 4; U11, U20 |
| P1 | Depth-layered, no scanline, holes are alpha (GDD_Art-Direction) | Data section 1, section 4 (RGBA PNG) |
| P2 | Backdrop factors < 1, deepest slowest (GDD_Art-Direction) | Data section 4 plane and ordering rules |
| P3, P5, P11, P12 | **Out of scope - art:** muted contrast and palette content (art pass), animated backdrops and day/night (no GDD requirement) | - |
| P4 | Five layers + foreground per palette (GDD_Art-Direction) | Data section 1 (plus Sun = 7, the cap) |
| P6 | Foreground in front of tiles, factor > 1 (GDD_Art-Direction) | Data section 2 `plane: front`, section 4 |
| P7 | Holes carry the biome: sky through a cloud gap, glow through a broken ridge (GDD_Art-Direction) | Data section 1: holes are PNG alpha, drawn back-to-front by draw_order; which biome shows through is art-pass content |
| P8 | Palette separate from gameplay biome (GDD_Art-Direction) | Data section 3 `biome_defaults.json` only proposes |
| P9 | Backdrop per corridor (TDD_Map-Hierarchy, TDD_Parallax-Background section 4) | Data section 3 (per world in v1, per corridor at Main section 6 step 7) |
| P10 | Low sun that does not travel (GDD_Art-Direction palettes, #90) | Data section 1 Sun tagged `{ "kind": "infinite" }`; Math section 4; U3, U21 |
| P13 | Art self-generated (GDD_Art-Direction) | Main section 6 step 2: `gen-backdrop` emits `stack.json`; U18, U22 |
| E1 | Editor edits one screen at a time; screen spinner and minimap pick a screen ([TDD_World-Editor](TDD_World-Editor)) | **Superseded** in part: Main section 4 "Jump" moves the camera; Math section 7 "Editor world" keeps the active screen for add/delete/move/clone |
| E2 | Editor loads the whole world ([TDD_World-Archive](TDD_World-Archive)) | Main section 3 `WorldView` draws every screen in view; Math section 7 "Editor world" |
| E3 | Editor composes backdrops statically ([TDD_Parallax-Background](TDD_Parallax-Background) section 4.2) | **Superseded** by live parallax (@me 2026-10-09), Main section 4 |
| E4 | Editor layer list UI (`LayerList`, add/remove/reorder, visible, opacity) | Data section 3: edits an embedded stack (copy-on-write); visible/opacity are editor prefs |
| E5 | Parallax verified in the Simulator tab, with a scroll limit | Main section 6 step 4: the Simulator uses `WorldView`; the limit is gone (Math section 5) |
| E6 | Editor free scroll designed, not built (`CameraService.ScrollTo`) | Main section 4: free pan; `ScrollTo` sets `cam_center` |
| E7 | Editor zoom unspecified; mouse wheel is the brush radius ([TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling)) | Main section 4: ladder on Ctrl+wheel and `+`/`-` (@me 2026-10-09); G14 |
| E8 | Editor stays responsive and headless-safe ([TDD_Map-Screen-Editor](TDD_Map-Screen-Editor)) | Math section 7 "Headless"; redraw only on `ViewState` change; visible-screen culling |
| E9 | Editor window 1920 x 1080 | `ref_view_px` (Data section 1); other sizes handled by Math section 7 "Resize" |
| E10 | Backdrop art to editable tiles (#76) | unchanged; Main section 5 |
| X1, X12 | Physics deterministic, kinematic, tile-based, Rust, runs outside Godot ([TDD_Physics](TDD_Physics), TDD_Simulator-Service-Contract) | Main section 5; U12 |
| X2 | Fixed 60 Hz tick ([TDD_Physics](TDD_Physics)) | Main section 3: the camera follows the interpolated render position, between ticks |
| X3-X5, X7, X8, X10 | Tile and sub-tile collision, 30 degree slopes, entity AABB, cosmetic projectiles, animation never collides (TDD_Physics, [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution)) | Main section 5: collision is untouched by this design; backdrops never collide |
| X6 | Tile `z_depth` overlays do not collide (Sub-Tile section 8.6) | Data section 2: name and meaning kept |
| X9 | Special `gravity_direction` maps (TDD_Physics) | **Out of scope:** the camera's "down" stays screen-down; revisit when such a map exists |
| X11 | Server is authoritative ([TDD_World-Editor](TDD_World-Editor)) | Main section 5: camera and parallax are client-only |

## 2. Tests (plan)

Section 2.1's Rust tests exist as of the step-1 and step-2 landings: U1-U11, U13-U17 and U19-U23 run
in `sstd-core` (`cargo test -p sstd-core`), and U18/U22 run in `gen-backdrop` (28 green) - the two
rows that name that crate. U12 still waits for the sim; sections 2.2 and 2.3 (G/S, Godot) are
unbuilt until steps 4-5. Every test is **trusted only after it has been seen to fail under its
mutation** (the [restack lesson](TDD_Parallax-Restack-2026-09-30): a GREEN probe once watched a
hidden strip); the step-2 tests were mutation-checked one at a time, six mutations and six caught.
Values are chosen so that the expected result differs from the starting state.

### 2.1 Rust, `cargo test -p sstd-core parallax`

| # | Claim | Test | Mutation that must turn it red |
|---|---|---|---|
| U1 | Registration holds for any window, both axes | anchor `(960, 1572)` (non-zero on both axes, so the mutation shows); camera at anchor; views 800 x 800, 1920 x 1080, 2560 x 1440; all seven layers give `art_screen_left = (ref_left - 960) * zoom + view_w / 2` and `art_screen_top = (ref_top - 540) * zoom + view_h / 2` | replace `anchor` with `0` in (1): layers then differ by `anchor * (1 - rate)`, e.g. x: Sky 864 px vs Hills 480 px; y: Sky `1572 * 0.92 = 1446` vs Hills `1572 * 0.58 = 912` |
| U2 | Shift ratio equals the rate | camera `+1000` px: each layer moves `-1000 * rate` px | use `1 - rate` |
| U3 | A body at infinity is fixed | Sun placement is identical over 50 camera positions, both axes | read the `infinite` tag as a finite depth of `9` |
| U4 | Vertical coverage | two-row map; game range: camera y from 540 to 1572 step 1 at zoom `1`; editor range (bound y `[-1056, 3168]`): zoom `2` y `-786..2898` (half view 270), zoom `1` y `-516..2628`, zoom `0.5` y `24..2088`, zoom `0.25` the fixed centre `1104` (view 4320 > bound 4224), each stepped by 1: sky art plus fills covers every screen row. The fixture is built in code and calls `place_layer` directly, bypassing `validate` (which would reject the mutated fixture before the test ran) | set Sky `fill_above` to `transparent` |
| U5 | Horizontal coverage | copies cover `[0, view_w)` for the zoom ladder and 1000 random camera x values | `copy_count - 1` |
| U6 | Repeat is seamless in motion | camera moved by `period_px / rate` gives the same placement | drop `rem_euclid` |
| U7 | Each validation rule fires | one bad fixture per rule in Data section 4, each must be rejected with its journal line | delete the rule: its fixture loads |
| U8 | Migration is lossless | today's `manifest.json` -> `stack.json`: all twelve rates within `1e-4` | swap `vertical_damping` and `rate_x` |
| U9 | Small-map bound | one-row map: camera centre y stays 540 at every player y | remove the small-map branch |
| U10 | Map rectangle | screens `"-2,0"`, `"0,0"`, `"0,1"` give `[-3840, 1920) x [0, 2112)` | use `max_col` without `+ 1` |
| U11 | Editor margin bound | editor bound = map rectangle grown by 1920 x 1056 per side; game bound = map rectangle | margin `0` in the editor |
| U12 | Simulation ignores the camera (blocked until the Phase 2 sim exists) | run one scenario twice with two different camera paths; the sim state hash is equal at every tick | feed the camera position into an observation the sim reads |
| U13 | Pixel snap | `snap(10.5) = 11`, `snap(-10.5) = -10`, `snap(10.49) = 10`; each layer snaps independently | use `round()` (ties away from zero) or snap only once for all layers |
| U14 | Default anchor | screens `"0,0"`, `"0,1"`, view 1920 x 1080: anchor = `(960, 1572)` (column 0, bottom row, clamped) | take the top row |
| U15 | Front-plane ceiling | `parallax_depth -0.5` on `front` loads; `-0.51` is rejected with its journal line | drop the ceiling rule |
| U16 | Every celestial layer is fixed | a stack with `Moon` instead of `Sun` passes U3 unchanged | special-case the name `Sun` |
| U17 | A fill needs an opaque edge row | a fixture whose `fill_below` is opaque while the PNG's bottom row has one pixel at alpha 0 is rejected with `rule=fill_edge_opaque`; the same PNG with `fill_below: transparent` loads | check only the corner pixels of the row |
| U18 | `sun.png` alpha matches the old blend | `gen-backdrop` sun: every pixel RGB `[255, 250, 238]`; alpha `217` at the centre and at `0.65 * r`; `0` at `dist >= r`; alpha-over on a flat `[138, 152, 172]` sky equals the old `lerp` within 1 level at 20 sample points | use `1 - disc` for alpha, or drop the `0.85` |
| U19 | Anchor override is clamped | map `"0,0"`, `"0,1"` (1920 x 2112): the anchor bound at zoom 1 is x in `[960, 960]`, y in `[540, 1572]`; `anchor (5000, -300)` loads as `(960, 540)` with one `parallax.anchor CLAMP` line; `anchor (960, 1000)` loads unchanged | skip the clamp: U1 at the raw anchor then needs a camera the bound forbids |
| U20 | Game camera is clamped to the map | two-row map, player at world y `3000`: `cam_center_y = 1572`; player at `-500`: `540`; x likewise at both edges | drop the clamp (camera y reads 3000) |
| U22 | Fills are the real edge-row mean (`gen-backdrop` test) | for every emitted layer, `fill_above` equals the per-channel mean of the PNG's row 0 (rounded) when that row is fully opaque, else `transparent`; same for `fill_below` and the last row. For the sky the test also asserts the mean lies within 20 levels of the gradient end `[138, 152, 172]` (the haze clamp) | emit the gradient constant instead of the mean; or compute the mean over row 1 |
| U23 | Camera snap puts tiles and backdrops on one grid | fractional player position `(1000.4, 700.6)`, zoom `1`: `ViewState.cam_center = (1000, 701)`; the tile layer offset and every layer's `first_copy_left_px` / `screen_top_px` are integers; at zoom `2`, `cam_center` is a multiple of `0.5` and screen offsets are integers; at zoom `0.5` the camera is not rounded | skip the camera rounding: the tile offset is `-0.4` while the backdrops are integers |
| U21 | Sun under zoom: fixed on pan, scaled on zoom | for each zoom in `2 / 1 / 0.5 / 0.25` and 50 camera positions the Sun placement is constant; across zooms its left is `(1241 - 960) * zoom + 960` (`1522 / 1241 / 1101 / 1030`) and `scale = zoom` | read the `infinite` tag as a finite depth of `9`; or drop `zoom` from (3) for `rate 0` layers |

### 2.2 Godot, headless (`godot --headless --script`): wiring, not pixels

Headless has no renderer (Math section 7), so these tests prove the **data path** only. None
of them may be cited as proof that something is drawn; G5, G7 and S1 do that.

| # | Claim | Test | Mutation |
|---|---|---|---|
| G1 | The draw nodes receive the right placements | instantiate `WorldView`; `BackPlane` and `FrontPlane` are `visible`; `ParallaxDraw.last_placements()` equals the bridge result for the same `ViewState` | set `BackPlane.visible = false`; skip one layer |
| G2 | Editor and game agree | Map Editor and Simulator `WorldView`s given one `ViewState` return equal placements | pass a constant zoom in the editor |
| G3 | UI never moves (lesson of #89) | after camera moves and zooms, every editor `Control` keeps its global rect | move the `Camera2D` out of the SubViewport |
| G4 | Old worlds load | a world with only `layers.json` loads `neutral_default`, writes prefs, logs one line per retired path | skip the legacy reader |
| G8 | Zoom about the cursor | cursor at screen `(1500, 300)`, zoom 1 -> 0.5: the world point under the cursor is the same before and after (within 0.5 px) | zoom about the view centre |
| G9 | Resize | setting the SubViewport to 1280 x 720 updates `view_w_px`, `view_h_px` and queues exactly one redraw | read the size once at startup |
| G10 | Paint mapping | world with screens `"0,0"` and `"1,0"`: a stroke from world px `(1900, 500)` to `(1940, 500)` edits tiles in screens `"0,0"` and `"1,0"`; a stroke in the margin logs `editor.paint SKIP no_screen` and edits nothing | map strokes to the screen of the stroke start |
| G11 | Corridor swap on teleport (**deferred** to Main section 6 step 7: the archive has no corridors yet) | teleport into a corridor with another stack: stack and anchor both change in the cut frame; the destination at its anchor matches U1 | swap the stack but keep the old anchor |
| G6 | Game camera rules | game `CameraController` refuses `zoom != 1`; a teleport moves `cam_center` to the destination in one frame and swaps the stack in that same frame | add a tween; allow zoom |
| G13 | Game camera follows on both axes | two-row map, player render position moved from `(960, 1572)` to `(2000, 700)` over 10 frames: `cam_center` equals the clamped player position each frame on **both** axes, with no lag | follow x only (y stays 1572); or follow the tick position instead of the interpolated one (lag of one tick) |
| G14 | Editor zoom ladder | Ctrl+wheel up/down and `+` / `-` step through exactly `2 / 1 / 0.5 / 0.25` and stop at the ends; plain wheel changes the brush radius and not the zoom | allow `0.75`; let plain wheel zoom |
| G16 | Visible-screen culling | map 3 x 2 screens, camera at world `(2000, 1000)`; at each zoom of the ladder the set of drawn `ScreenGridDisplay`s equals the screens whose rectangle intersects the view rectangle (Math section 7 "Editor world"): zoom 2 (view 960 x 540, x 1520..2480, y 730..1270) -> 4 screens; zoom 1 (x 1040..2960, y 460..1540) -> 4; zoom 0.5 (x 80..3920, y -80..2080) -> all 6; zoom 0.25 -> all 6; a screen one world px outside the view is not drawn | draw every screen; or cull with the zoom-1 view size at every zoom |
| G17 | One stroke, one undo | a stroke across the `"0,0"` / `"1,0"` seam then Undo restores both screens; the undo stack length grew by exactly 1 | record one undo entry per screen touched |
| G15 | Rejected stack falls back | a world whose embedded stack fails one rule opens with `neutral_default`, logs the rule line and one `parallax.load FALLBACK` line, and the status HUD shows it; no crash | return the rejected stack anyway; or `assert()` on failure |

### 2.3 Godot with a renderer: pixels

Run windowed (or under a virtual display on Linux CI); read `SubViewport.get_texture().get_image()`.

| # | Claim | Test | Mutation |
|---|---|---|---|
| G5 | Zoomed tiling has the right period (resolves the Math section 7 unknown); no edge bleed at zoom `>= 1` | zoom `1`: a whole-period pan (19200 px, the smallest pan that is whole-period for all six strips — rates k/10, k = 1, 2, 3, 5, 7, 13) reproduces the frame within a measured 152 px residual, budget 160. Zoom `0.25`: the frame repeats every 480 px (`1920 x 0.25`) across probe row 620. Edge probe at zoom `1`: the screen row just above the Hills art top (row 695 at the anchor) reads the cloud or sky pixel behind it, with no component of the Hills bottom-row colour | remove the `draw_set_transform` scale: the zoom-0.25 period check reads 1205 mismatches (measured 2026-10-19). A whole-period pan does **not** kill it — `first_copy_left_px` sits at the same phase either way, so the pan form is unfalsifiable. `ParallaxDraw.texture_filter = LINEAR` is a no-op at zoom `1`, where the strips draw 1:1: still asserted, no mutant behind it |
| G19 | Game stretch set at runtime, editor untouched | starting the game scene sets the window's `content_scale_size = (1920, 1080)`, mode `canvas_items`, aspect `keep`; a 1920 x 1200 window reports a 1920 x 1080 content area with 60 px bars; the editor scene leaves `content_scale_mode = disabled` | put the stretch in `project.godot`: the editor panel letterboxes |
| G7 | The 24 px overhang shows the backdrop | one-row map: the bottom 24 screen rows read the ground colour `#2E3834` (measured 2026-10-19), not the clear colour | set the fill to `transparent` — **measured ineffective for G7 itself**: the overhang colour is ground-coloured art, so this mutation leaves G7 green. The fill mutation is killed by G12's first check instead |
| G12 | Fills draw with their layer, in `draw_order` | anchor override so the camera sits 1000 px below the anchor (Math section 7 case): rows 480..1080 at a column with no foreground art read the Forest `fill_below` colour; row 470 reads Forest art | draw all fills before all art: **measured a bit-identical frame** (0 of 2073600 pixels differ, five cameras x three zooms, measured 2026-10-19), so this mutation is a rendering no-op and cannot be killed at these cameras. The killable half is skipping the `fill_below` draw, which turns the first check red |
| S1 | Whole frames match | golden frames at anchor, `+1000` x, and top row **read by script** (`SubViewport.get_texture().get_image()`), with the MCP screenshot as the human-facing check ([TDD_GRPC-Editor-Control](TDD_GRPC-Editor-Control)); small per-pixel tolerance | change one `parallax_depth`; the diff must exceed the tolerance |
| G18 | Editor pan and clamp (issue #119) | a middle drag `(dx, dy)` at zoom `1` moves `cam_center` by exactly `(-dx, -dy)`, and by `(-dx / 0.5, -dy / 0.5)` at zoom `0.5`; one arrow press, and one key echo, move `view_px / (8 * zoom)`; a drag past the bound stops at `bound +- view / (2 * zoom)` on that axis **at every rung where the view is narrower than the bound** (`2`, `1`, `0.5` on a fixture that registers enough screens), and lands on `bound_low + view / 2` where the view is wider (`0.25` on that same fixture, which is Math section 5's small-bound form and the branch the editor shares with the game); every centre it lands on is snapped per Math section 2 (a multiple of `1 / zoom` while zoom is `>= 1`, unsnapped below `1`); a middle release outside the rect and a tab switch mid-drag each clear the drag latch; pan and zoom still work on a `WorldView` with no store injected (unclamped) **and** on a store with no screens registered (clamped to the origin screen plus the margin, because `bounds()` returns `Rect2i(0, 0, 1, 1)` for an empty store); every editor `Control` keeps its global rect (G3 re-asserted); `is_processing_input()` is true; an arrow press is marked handled once pushed through the viewport, and a non-arrow key is not | pan with the sign inverted; pan in screen px instead of dividing by zoom; drop the one-screen margin; drop the half-view inset; `set_process_input(false)`; drop the snap; snap at every rung including `0.5` / `0.25`; gate the release on rect containment; return a one-screen bound when no store is injected; drop the small-bound branch so `0.25` clamps to a range the view does not fit in; drop the consume call on the pan arrows (issue #120), so a left / right press moves the `TabBar` selection instead of stopping at the camera |
| G20 | Start and jump (issue #119) | entering the Simulator tab puts `cam_center` at the active screen's centre for screens `(0, 0)` and `(1, 0)`; picking a different screen and entering again re-centres; a pick made **inside the Placement tab** also re-centres (the Placement tab carries its own `_screen_id`, copied from the Map tab only on entry, so the Simulator must read it from the tab the user actually left) | centre on `(0, 0)` always; centre on the screen's top-left corner instead of its centre; read `map_editor._screen_id` unconditionally |

**Measured 2026-10-19 (issue #107, step 4 landing).** The rows above carry their own corrections; these
are the findings that no single row can hold. Detail and full measurements: code repo
`docs/PLAN-2026-10-16-parallax-step4.md` section 4.3.2.

- **S1's mechanism was changed from gRPC to the scripted texture read.** gRPC `capture_screenshot`
  needs grpcurl plus a running server that do not exist in this environment, and a PNG cannot be
  inspected by the image-less model writing the gate. The committed assertion is a **full-frame
  coverage invariant** (0 clear-colour pixels in the anchored frame), re-derivable anywhere. Golden
  frames were deliberately **not** committed: the render is GPU-produced and not bit-reproducible
  across machines, so a stored baseline could not be honestly re-baselined.
- **The zoom-1 pan residual of 152 px is a data property, not a code defect.** `stack.json` carries
  `parallax_depth` rounded to 4 decimal places (2.3333, 0.4286, -0.2308), so Foreground's rate is
  1.30000522 rather than 1.3; that is 0.9984 px of drift over a 19200 px pan, which `snap()`
  (`floor(v + 0.5)`) turns into a genuine 1 px shift on rows 1015..1033. A search over
  P = 19200m ± 12 (m <= 400) found **no** pan where all six layers are whole-period, so an exact
  reproduce assertion is unachievable with the current data. Depth precision belongs to
  `tools/gen-backdrop`.
- **The per-layer periods differ, so whole-frame zoom-0.25 periodicity does not hold.** At zoom 0.25
  the six strips have `period_px` 1920; `sun.png` is a single non-tiling sprite with 130. A full-frame
  480-periodicity check measures 1590 mismatches (the sun band rows 455..485, plus 1-5-per-row
  copy-coverage edges in rows 595..661), which is why G5 probes a single row (620), and why row 250 —
  flat, variation 0 — would have been a vacuous probe.
- **Pan invariance depends on the DELTA being whole-period**, not on the absolute camera position:
  capturing at the scene default `(0, 0)` and then panning to 960 + 19200 gives a delta of 20160
  (Sky drifts one period + 96) and a large false diff that reads as a rendering defect.
- **The generated Sky fill values differ from the Data page's pre-generation estimate** (`#8896AAFF` /
  `#C2CAD0FF` emitted, against the `#8A98AC` / `#C4CCD2` estimate): both are within the ±20-level
  tolerance that [TDD_Parallax-Scrolling.Data](TDD_Parallax-Scrolling.Data) section 3 already
  documents, so the estimate needs no correction — but any gate must read the emitted values, never
  the estimate.
- **A latent defect in the drawer, not fixed and not gated:** the fill rects are screen-space by
  construction yet are drawn under the **previous** layer's transform (the transform persists), so
  only each plane's first layer actually paints a screen-space fill. With the `neutral_default` stack
  this is invisible — every fill is the same ground colour and the front-plane foreground art covers
  the same band — and the one-line fix measured as a rendering no-op, so it wants its own ticket and a
  stack whose mid-layer fill colour differs from the ground.
