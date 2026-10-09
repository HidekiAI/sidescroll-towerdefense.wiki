# TDD Parallax Scrolling: Traceability and Verification

> **TL;DR:** Every GDD requirement on scrolling and parallax maps to a section or is out of
> scope with a reason (section 1). Every design claim has a test, and every test names the
> mutation that must turn it red before it is trusted (section 2). Part of
> [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling). Detail below.

---

## 1. GDD traceability

`Main` = [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling), `Math` / `Data` = its sub-pages.

| Requirement (source) | Covered by |
|---|---|
| Screen 60 x 33 tiles at 32 px = 1920 x 1056 ([TDD_Map-World](TDD_Map-World)) | Math Âsection 1 |
| View 1920 x 1080; the 24 px overhang is the next row ([GDD_World-Layout](GDD_World-Layout#minimap)) | Math Âsection 3 one-row map; Main Âsection 5 |
| Main view is one screen wide, 1:1 (GDD_Combat-Mechanics Blueprint 2A) | Main Âsection 4: game `zoom = 1` |
| Both axes move, horizontal dominates ([GDD_Art-Direction](GDD_Art-Direction#parallax-background)) | Math Âsection 2, Âsection 4; `vertical_damping <= 1` |
| Maps 2-3 screens wide, corridors deeper; westward = negative x (GDD_World-Layout, TDD_Map-World) | Math Âsection 5 bounds from the map rectangle |
| Maps up to two rows high (GDD_World-Layout, GDD_Combat-Mechanics Blueprint 2B) | Math Âsection 3 two-row example, Âsection 5 fills |
| Screen seams invisible, world coordinates continuous (TDD_Map-World) | Math Âsection 1: one world space, no per-screen camera |
| Camera starts on the player's last screen or the scenario start (TDD_Map-World) | Main Âsection 4 |
| Camera follows the player on both axes (GDD_World-Layout, added this run) | Main Âsection 4 |
| Teleport is instant, may cross corridors ([GDD_Gameplay.Teleportation](GDD_Gameplay.Teleportation)) | Main Âsection 4 cut; Data Âsection 3 stack swap |
| Each client sees only its own viewport (GDD_World-Layout EvE/ZvZ) | Main Âsection 3: one `ViewState` per viewport, nothing global |
| Runtime camera clamped, editor camera free ([TDD_Agent-Action-Architecture](TDD_Agent-Action-Architecture)) | Main Âsection 4 |
| Depth-layered, no scanline, holes are alpha (GDD_Art-Direction) | Data Âsection 1, Âsection 4 (RGBA PNG) |
| Backdrop factors < 1, deepest slowest (GDD_Art-Direction) | Data Âsection 4 plane and ordering rules |
| Five layers + foreground per palette (GDD_Art-Direction) | Data Âsection 1 (plus Sun = 7, the cap) |
| Foreground in front of tiles, factor > 1 (GDD_Art-Direction) | Data Âsection 2 `plane: front`, Âsection 4 |
| Low sun that does not travel (GDD_Art-Direction palettes, #90) | Data Âsection 1 Sun at `"inf"`; Math Âsection 4 |
| Palette separate from gameplay biome (GDD_Art-Direction) | Data Âsection 3 `biome_defaults.json` only proposes |
| Backdrop per corridor (TDD_Map-Hierarchy) | Data Âsection 3 (per world in v1, per corridor when the archive has corridors) |
| Art self-generated (GDD_Art-Direction) | Main Âsection 6 step 2: `gen-backdrop` emits `stack.json` |
| Editor loads the whole world ([TDD_World-Archive](TDD_World-Archive)) | Main Âsection 3 `WorldView` draws every screen in view |
| Editor free scroll with live parallax, zoom (@me 2026-10-09) | Main Âsection 3, Âsection 4 |
| Mouse wheel is the brush radius in the editor ([TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling)) | Main Âsection 4: zoom on Ctrl+wheel and `+`/`-` |
| Physics deterministic, kinematic, tile-based, Rust ([TDD_Physics](TDD_Physics)) | Main Âsection 5 |
| **Out of scope:** minimap (own GDD section), palettes and muted contrast (art pass), animated backdrops and day/night (no GDD requirement), village isometric view (separate pipeline, [TDD_Map-Village](TDD_Map-Village)) | - |

## 2. Tests

Every test is shown to fail under its mutation before it is trusted (see the
[test falsifiability rule](TDD_Parallax-Restack-2026-09-30) lesson: a GREEN probe once watched a
hidden strip). Values are chosen so that the expected result differs from the starting state.

### 2.1 Rust, `cargo test -p sstd-core parallax`

| # | Claim | Test | Mutation that must turn it red |
|---|---|---|---|
| U1 | Registration holds for any window | camera at anchor; views 800 x 800, 1920 x 1080, 2560 x 1440; all six layers give the same `art_screen_left` | replace `anchor` with `0` in (1): spread becomes `half_view * (1 - rate)`, the #88 values |
| U2 | Shift ratio equals the rate | camera `+1000` px: each layer moves `-1000 * rate` px | use `1 - rate` |
| U3 | A body at infinity is fixed | Sun placement is identical over 50 camera positions, both axes | parse `"inf"` as `9` |
| U4 | Vertical coverage | two-row map, camera y from 540 to 1572 step 1, zoom `1` and `0.25`: sky art plus fills covers every screen row | set Sky `fill_above` to `transparent` |
| U5 | Horizontal coverage | copies cover `[0, view_w)` for the zoom ladder and 1000 random camera x values | `copy_count - 1` |
| U6 | Repeat is seamless in motion | camera moved by `period_px / rate` gives the same placement | drop `rem_euclid` |
| U7 | Each validation rule fires | one bad fixture per rule in Data Âsection 4, each must be rejected with its journal line | delete the rule: its fixture loads |
| U8 | Migration is lossless | today's `manifest.json` -> `stack.json`: all twelve rates within `1e-4` | swap `vertical_damping` and `rate_x` |
| U9 | Bounds | one-row map: camera centre y stays 540 at every player y | remove the small-map branch |

### 2.2 Godot, headless (`godot --headless --script`)

| # | Claim | Test | Mutation |
|---|---|---|---|
| G1 | The backdrop is actually drawn | instantiate `WorldView`; `BackPlane` and `FrontPlane` are `visible`; `ParallaxDraw.last_placements()` equals the bridge result for the same `ViewState` | set `BackPlane.visible = false`; skip one layer |
| G2 | Editor and game agree | Map Editor and Simulator `WorldView`s given one `ViewState` return equal placements | pass a constant zoom in the editor |
| G3 | UI never moves (lesson of #89) | after camera moves and zooms, every editor `Control` keeps its global rect | move the `Camera2D` out of the SubViewport |
| G4 | Old worlds load | a world with only `layers.json` loads `neutral_default`, writes prefs, logs one line per retired path | skip the legacy reader |

### 2.3 Screenshots (gRPC `capture_screenshot`, [TDD_GRPC-Editor-Control](TDD_GRPC-Editor-Control))

S1: golden frames at three camera positions (anchor, `+1000` x, top row), compared with a small
per-pixel tolerance. Mutation: change one `parallax_depth`; the diff must exceed the tolerance.
