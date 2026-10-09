# TDD Parallax Scrolling: Evaluation of Past Approaches and Engine Choice

> **TL;DR:** Do not try a fifth `Parallax2D` configuration. All four past attempts failed on the
> same root: `Parallax2D` computes a layer's position from engine state we do not own (the
> camera's canvas, its centred anchor, `screen_offset`, `repeat_times`), so every fix was a
> measurement of engine internals. Keep Godot 4.7 for UI and drawing; own the parallax math.
> Part of [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling). Detail below.

---

## 1. Past approaches

State audited 2026-10-09 against the code repo `trunk` and the issue tracker.

| | Approach | What broke | Root cause | Verdict |
|---|---|---|---|---|
| A | `Camera2D` + three layers sliced from a video (#74) | Never rendered: the strip was `visible = false`; sprites centred on `(0,0)`, no `repeat_size` | The probe asserted static node properties and never instantiated the scene, so it was GREEN while nothing was drawn | **Retired.** Lesson kept: test the instantiated, visible tree |
| B | Tutorial restack: 6 generated layers, `Camera2D` in the root viewport (#68) | The camera rewrote the root `canvas_transform`; the whole editor UI moved into one quadrant and both scrollbars drew 0 px (#89) | A `Camera2D` transforms its entire viewport canvas, and every editor `Control` lives in that canvas | **Retired.** Lesson: the world view must not share a canvas with UI |
| C | No camera; write `scroll_offset = scrub * rate` per layer (#89, #98) | Bands wrapped at different phases (#88 stagger); ground bands clipped in a windowed tab (#99); scrub direction flipped | Without a camera `screen_offset` stays 0, so the engine's wrap uses a different reference than the art's registration; `-291` was a per-window-size measurement | **Retired.** It used the tutorial's phase property as a driver |
| D | `SubViewport` + its own `Camera2D` (#101), bars write `camera.position` | Half done: framing (B3), test rewrite (B4) and the sign of the registration term (M-1) are open; `test_parallax_backdrop.gd` is red | Isolation is fixed (lesson B), but registration still depends on the engine's centred-camera term `half_viewport * rate`, which differs per layer and per window size (#88) | **Keep the isolation, drop `Parallax2D`.** The SubViewport idea is right; the registration term is what keeps failing |

Two findings that no ticket records yet:

- The #101 plan and the session checkpoint in the code repo say B1 and B2 sit on an unpushed
  branch. They are on `trunk`; no such branch exists. (Docs not edited: code repo read-only.)
- The Map Editor never showed parallax. It draws the retired video-sliced art, stretched to one
  screen (6400 px squeezed to 1920 px), with no scroll (#87).

## 2. Is Godot 4.7 overkill?

What SSTD uses Godot for today, and what it does not:

| Godot feature | Used? | Evidence |
|---|---|---|
| UI (`Control`, `TabContainer`, `ItemList`, dialogs) | **Heavily** - the whole editor | [TDD_Map-Screen-Editor](TDD_Map-Screen-Editor), [TDD_World-Editor](TDD_World-Editor) |
| 2D drawing (`CanvasItem` custom draw) | Yes - tile grid, overlays | `tile_grid_display.gd` `_draw()` |
| Physics (`CharacterBody2D`, `TileMap` collision, Box2D-style solver) | **No** - none in any scene or script | [TDD_Physics](TDD_Physics): "Kinematic only", own tile-grid lookup |
| `Parallax2D` | Simulator only, never finished | section 1 |
| GDExtension (Rust bridge) | Yes - import, config DB, gRPC, hot loops | `crates/sstd-editor-bridge` |

So Godot is overkill only for physics, and SSTD already does not use its physics. The cost
that matters is the editor UI, which is all Godot.

## 3. Engine options

Score per cell: `5` = solved with no new risk, `4` = solved with known small work, `3` =
workable with a real cost or an open unknown, `2` = large cost, `1` = an open bug or a rewrite.
Total = sum of the seven rows (max 35).

| Criterion | O1 Finish `Parallax2D` (#101) | **O2 Godot 4.7, owned parallax** | O3 Bevy + egui | O4 macroquad + egui |
|---|---|---|---|---|
| Parallax | **1** Engine-owned; registration is the open bug | **5** One pure function, unit-tested | **3** None built in; own code, tiling API unverified | **3** None built in; own code |
| Tile collision | **5** Not affected (custom, `sstd-core`) | **5** Same | **5** Same | **5** Same |
| Editor UI | **5** Kept | **5** Kept | **1** Full rewrite in egui | **1** Full rewrite in egui |
| Headless simulation | **5** Rust `sstd-core`, engine-free | **5** Same | **5** Same | **5** Same |
| Editor live parallax | **2** Needs a `Camera2D` per editor view as well | **5** Same function, any view state | **3** Own code | **3** Own code |
| Testable without a window | **2** No: needs an instantiated scene and camera group | **5** `cargo test` on the function, plus one scene test | **3** Partly | **3** Partly |
| Migration cost | **3** Low, but open-ended (third redo of framing) | **4** Medium: new Rust module `sstd-core::parallax` (function, validation, migration, tests), one bridge method, a `WorldView` scene with two `ParallaxDraw` nodes and a `CameraController` per client; removes the 6 `Parallax2D` nodes, `backdrop_preview.tscn` and the 240 px clamp | **1** Very high | **1** Very high |
| **Total** | **23** | **34** | **21** | **21** |

**Decision: O2.** The parallax math is four lines; owning it removes the registration and
coverage bugs, and the editor and the game call the same function. Collision and simulation
are engine-free in every option, so they do not decide the engine. O3/O4 buy nothing for
parallax or collision and cost the whole editor. O2 relies on three documented Godot
mechanisms: a [SubViewport](https://docs.godotengine.org/en/stable/classes/class_subviewport.html)
owns its canvas, so its camera cannot move editor UI; a
[CanvasLayer](https://docs.godotengine.org/en/stable/classes/class_canvaslayer.html) is not
moved by a `Camera2D` unless `follow_viewport_enabled`, so a backdrop plane stays where the
function puts it; and
[CanvasItem.draw_texture_rect](https://docs.godotengine.org/en/stable/classes/class_canvasitem.html#class-canvasitem-method-draw-texture-rect)
with `tile = true` repeats a texture across a rect, which is all the repeat a layer needs.
Two revisit points, not one: the **game client** engine (O2 or the O3a split of section 4) is
decided at implementation step 4, when the client is actually started; the **editor** stays
O2 for good unless a standalone Rust client (the `--render-only` client of
[TDD_Multiplayer-Modes](TDD_Multiplayer-Modes)) is built and @me then wants the editor to
follow it, which is the full O3. The Rust parallax module (see
[Math](TDD_Parallax-Scrolling.Math)) is reusable in every case.

## 4. The Bevy route (kept open as an option, @me 2026-10-09)

@me is open to [Bevy](https://bevy.org/) instead of Godot. The O3 row above prices a **full**
switch. One fact makes a cheaper split possible: **no game renderer exists yet**, so a game
client can be written in Bevy without rewriting anything, while the Godot editor stays.

| | O2 Godot for both | O3a Bevy game client, Godot editor | O3 Bevy for both |
|---|---|---|---|
| Parallax function | `sstd-core::parallax` | same crate, called directly (no bridge) | same crate |
| Stack data, camera rules, U-tests | shared | shared | shared |
| Game client | Godot `WorldView` | Bevy: `Camera2d`, one tiled sprite entity per layer, positioned each frame from `place_layer` | Bevy |
| Editor | Godot (exists) | Godot (exists) | rewrite in egui (`bevy_egui`) |
| Simulation | Rust, engine-free | Rust in the same process as the client (no gRPC hop needed for a local game) | same |
| Parity risk | none (one renderer) | two renderers draw the same placements; S1 goldens per engine | none |
| Main cost | `WorldView` + `ParallaxDraw` | a Bevy client crate (input, sprites, UI/HUD, audio) | the whole editor |

What makes the split safe is decision D2: the math, the data and the validation live in Rust
with no engine types, so both front ends consume the same `Placement` values and G2 parity
holds by construction at the data level. Only the drawing step is per engine.

**Unverified (to check against the pinned Bevy version before choosing):** that Bevy's sprite
image mode can tile a texture across a sprite larger than the image (the role
`draw_texture_rect(tile = true)` plays in Godot), and how the API is named in that version;
Bevy is pre-1.0 and renames APIs between minor releases.

**When to take it:** when the game client work starts (implementation step 4) and the HUD, input and
audio needs are known. Choosing it then changes only step 4 and S1; steps 1-3 and 5-7 are
identical. Until then O2 stays the plan, because the editor is the only renderer being built.
This is the game-client revisit point of section 3; the editor's is separate and later.

The node this design stops using, for reference:
[Parallax2D](https://docs.godotengine.org/en/stable/classes/class_parallax2d.html)
(`scroll_scale`, `screen_offset`, `repeat_size`, `repeat_times`: the engine-owned state of
section 1).
