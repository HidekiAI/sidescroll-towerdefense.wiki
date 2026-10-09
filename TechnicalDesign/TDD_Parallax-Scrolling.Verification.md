# TDD Parallax Scrolling: Traceability and Verification

> **TL;DR:** Every GDD requirement on scrolling and parallax maps to a section or is out of
> scope with a reason (section 1). Each behavioural claim of the design has a **planned** test,
> and each test names the mutation that must turn it red before it is trusted (section 2). No
> test exists yet; U12 waits for the simulator. Part of
> [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling). Detail below.

---

## 1. GDD traceability

`Main` = [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling), `Math` / `Data` = its sub-pages.

| Requirement (source) | Covered by |
|---|---|
| Screen 60 x 33 tiles at 32 px = 1920 x 1056 ([TDD_Map-World](TDD_Map-World)) | Math section 1 |
| View 1920 x 1080; the 24 px overhang is the next row ([GDD_World-Layout](GDD_World-Layout#minimap)) | Math section 3 one-row map; Main section 5 |
| The overhang must not be drawn as a highlight or cue (GDD_World-Layout) | Main section 5: it shows the next row, or the backdrop fill; nothing marks it (G7 checks the fill colour) |
| Main view is one screen wide, 1:1 (GDD_Combat-Mechanics Blueprint 2A) | Main section 4: game `zoom = 1` |
| Both axes move, horizontal dominates ([GDD_Art-Direction](GDD_Art-Direction#parallax-background)) | Math section 2, section 4; `vertical_damping <= 1` |
| Maps 2-3 screens wide, corridors deeper; westward = negative x (GDD_World-Layout, TDD_Map-World) | Math section 5 bounds from the map rectangle |
| Maps up to two rows high (GDD_World-Layout, GDD_Combat-Mechanics Blueprint 2B) | Math section 3 two-row example, section 5 fills |
| Screen seams invisible, world coordinates continuous (TDD_Map-World) | Math section 1: one world space, no per-screen camera |
| Camera starts on the player's last screen or the scenario start (TDD_Map-World) | Main section 4 |
| Camera follows the player on both axes, teleport is a cut ([GDD_World-Layout](GDD_World-Layout), rule confirmed by @me 2026-10-09) | Main section 4 |
| Teleport is instant, may cross corridors ([GDD_Gameplay.Teleportation](GDD_Gameplay.Teleportation)) | Main section 4 cut; Data section 3 stack swap |
| Each client sees only its own viewport (GDD_World-Layout EvE/ZvZ) | Main section 3: one `ViewState` per viewport, nothing global |
| Runtime camera clamped, editor camera free ([TDD_Agent-Action-Architecture](TDD_Agent-Action-Architecture)); editor bound = map + one screen (@me 2026-10-09) | Math section 5; Main section 4 |
| Depth-layered, no scanline, holes are alpha (GDD_Art-Direction) | Data section 1, section 4 (RGBA PNG) |
| Holes carry the biome: sky through a cloud gap, glow through a broken ridge (GDD_Art-Direction) | Data section 1: holes are PNG alpha, drawn back-to-front by draw_order; which biome shows through is art-pass content |
| Backdrop factors < 1, deepest slowest (GDD_Art-Direction) | Data section 4 plane and ordering rules |
| Five layers + foreground per palette (GDD_Art-Direction) | Data section 1 (plus Sun = 7, the cap) |
| Foreground in front of tiles, factor > 1 (GDD_Art-Direction) | Data section 2 `plane: front`, section 4 |
| Low sun that does not travel (GDD_Art-Direction palettes, #90) | Data section 1 Sun at `"inf"`; Math section 4 |
| Palette separate from gameplay biome (GDD_Art-Direction) | Data section 3 `biome_defaults.json` only proposes |
| Backdrop per corridor (TDD_Map-Hierarchy) | Data section 3 (per world in v1, per corridor when the archive has corridors) |
| Art self-generated (GDD_Art-Direction) | Main section 6 step 2: `gen-backdrop` emits `stack.json` |
| Editor loads the whole world ([TDD_World-Archive](TDD_World-Archive)) | Main section 3 `WorldView` draws every screen in view |
| Editor free scroll with live parallax, zoom (@me 2026-10-09) | Main section 3, section 4 |
| Mouse wheel is the brush radius in the editor ([TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling)) | Main section 4: zoom on Ctrl+wheel and `+`/`-` |
| Players backtrack in both directions ([GDD_World-Layout](GDD_World-Layout), [GDD_Game-Loop](GDD_Game-Loop)) | Math section 5: bounds are symmetric, the function has no direction |
| Editor: screen spinner and minimap pick a screen ([TDD_World-Editor](TDD_World-Editor)) | Main section 4 "Jump": they now move the camera instead of switching the edited screen |
| Editor composes backdrops statically ([TDD_Parallax-Background](TDD_Parallax-Background) section 4.2) | **Superseded** by live parallax (@me 2026-10-09), Main section 4 |
| Editor layer list UI (`LayerList`, add/remove/reorder, visible, opacity) | Data section 3: edits an embedded stack (copy-on-write); visible/opacity are editor prefs |
| Parallax verified in the Simulator tab, with a scroll limit | Main section 6 step 4: the Simulator uses `WorldView`; the limit is gone (Math section 5) |
| Editor stays responsive and headless-safe ([TDD_Map-Screen-Editor](TDD_Map-Screen-Editor)) | Math section 7 "Headless"; redraw only on `ViewState` change |
| Editor window 1920 x 1080 | `ref_view_px` (Data section 1); other sizes handled by Math section 7 "Resize" |
| Backdrop art to editable tiles (#76) | unchanged; Main section 5 |
| Fixed 60 Hz tick ([TDD_Physics](TDD_Physics)) | Main section 3: the camera follows the interpolated render position, between ticks |
| Sub-tile mask, 30 degree slopes, entity AABB, cosmetic projectiles, animation never collides (TDD_Physics, [TDD_Tile-Sub-Tile-Resolution](TDD_Tile-Sub-Tile-Resolution)) | Main section 5: collision is untouched by this design; backdrops never collide |
| Tile `z_depth` overlays (Sub-Tile section 8.6) | Data section 2: name and meaning kept |
| Special `gravity_direction` maps (TDD_Physics) | **Out of scope:** the camera's "down" stays screen-down; revisit when such a map exists |
| Server is authoritative ([TDD_World-Editor](TDD_World-Editor)) | Main section 5: camera and parallax are client-only |
| Physics deterministic, kinematic, tile-based, Rust ([TDD_Physics](TDD_Physics)) | Main section 5 |
| **Out of scope - minimap** (toggle, ladder `d = 4/8/16`, panel 480 x 264, window clamp, dots, zoom trigger; [GDD_World-Layout](GDD_World-Layout#minimap)) | the minimap has its own GDD section and a separate future TDD. Only contact point: its view rectangle is read from the main `ViewState` |
| **Out of scope - art:** palettes and muted contrast (art pass), animated backdrops and day/night (no GDD requirement), village isometric view (separate pipeline, [TDD_Map-Village](TDD_Map-Village)) | - |

## 2. Tests (plan)

None of these tests exist yet; this run was design only and ran no test. Each one is
**trusted only after it has been seen to fail under its mutation** (the
[restack lesson](TDD_Parallax-Restack-2026-09-30): a GREEN probe once watched a hidden strip).
Values are chosen so that the expected result differs from the starting state.

### 2.1 Rust, `cargo test -p sstd-core parallax`

| # | Claim | Test | Mutation that must turn it red |
|---|---|---|---|
| U1 | Registration holds for any window | anchor `(960, 540)` (non-zero, so the mutation shows); camera at anchor; views 800 x 800, 1920 x 1080, 2560 x 1440; all six layers give the same `art_screen_left` | replace `anchor` with `0` in (1): layers then differ by `anchor_x * (1 - rate)`, e.g. Sky 864 px vs Hills 480 px |
| U2 | Shift ratio equals the rate | camera `+1000` px: each layer moves `-1000 * rate` px | use `1 - rate` |
| U3 | A body at infinity is fixed | Sun placement is identical over 50 camera positions, both axes | parse `"inf"` as `9` |
| U4 | Vertical coverage | two-row map, camera y from 540 to 1572 step 1, zoom `1` and `0.25`: sky art plus fills covers every screen row | set Sky `fill_above` to `transparent` |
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
| G11 | Corridor swap on teleport | teleport into a corridor with another stack: stack and anchor both change in the cut frame; the destination at its anchor matches U1 | swap the stack but keep the old anchor |
| G6 | Game camera rules | game `CameraController` refuses `zoom != 1`; a teleport moves `cam_center` to the destination in one frame and swaps the stack in that same frame | add a tween; allow zoom |

### 2.3 Godot with a renderer: pixels

Run windowed (or under a virtual display on Linux CI); read `SubViewport.get_texture().get_image()`.

| # | Claim | Test | Mutation |
|---|---|---|---|
| G5 | Zoomed tiling has the right period (resolves the Math section 7 unknown) | zoom `1` and `0.25`: the Sky pattern repeats every 1920 px and 480 px on screen | remove the `draw_set_transform` scale: period at `0.25` reads 1920 |
| G7 | The 24 px overhang shows the backdrop | one-row map: the bottom 24 screen rows are the Sky `fill_below` colour, not the clear colour | set the fill to `transparent` |
| S1 | Whole frames match | golden frames at anchor, `+1000` x, and top row via gRPC `capture_screenshot` ([TDD_GRPC-Editor-Control](TDD_GRPC-Editor-Control)), small per-pixel tolerance | change one `parallax_depth`; the diff must exceed the tolerance |
