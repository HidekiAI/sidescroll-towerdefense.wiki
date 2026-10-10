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

Three engines are compared side by side on the same rows and scale: **Godot 4.7** (O1 as it
is used today, O2 as this design uses it), **Bevy** (O3) and **Fyrox** (O5). macroquad (O4) is
a minor row: a rendering framework without a scene graph or editor, kept for completeness.
Score per cell: `5` = solved with no new risk, `4` = solved with known small work, `3` =
workable with a real cost or an open unknown, `2` = large cost, `1` = an open bug or a rewrite.
Total = sum of the seven rows (max 35). Section 4 scores the same three engines again, split
by role (game client, editor).

**Scoring rule (corrected after iteration 6):** a row scores only what differs per engine. The
parallax function and its `cargo test` live in engine-free `sstd-core` (D2), so they score the
same for every engine that calls them; the editor rewrite is counted once (Editor UI), not
again under migration; and an unverified draw path scores `3` in every engine.

| Criterion | O1 Finish `Parallax2D` (#101) | **O2 Godot 4.7, owned parallax** | O3 Bevy + egui | O4 macroquad + egui (minor) | O5 Fyrox |
|---|---|---|---|---|---|
| Parallax math and its tests | **1** Engine-owned; registration is the open bug; needs an instantiated scene to test | **5** Shared `sstd-core::parallax`, `cargo test` | **5** Same crate | **5** Same crate | **5** Same crate |
| Layer drawing (per engine) | **1** `Parallax2D` repeat and registration are the bugs of section 1 | **3** `draw_texture_rect(tile = true)` is documented; its interplay with `draw_set_transform` is unverified (spike G5) | **3** sprite tiling mode unverified for the pinned version | **3** own tiled-quad code | **3** `Rectangle` texture wrap unverified |
| Tile collision | **5** Not affected (custom, `sstd-core`) | **5** Same | **5** Same | **5** Same | **5** Same (Fyrox physics unused, like Godot's) |
| Editor UI (the only row that prices the editor rewrite) | **5** Kept | **5** Kept | **1** Full rewrite in egui | **1** Full rewrite in egui | **1** Full rewrite in `fyrox-ui` or as a FyroxEd plugin (section 4) |
| Headless simulation | **5** Rust `sstd-core`, engine-free | **5** Same | **5** Same | **5** Same | **5** Same |
| Compile-time checking and unit tests | **1** GDScript only: no ahead-of-time compiler; typed GDScript moves some errors to parse or load time, scene and property errors stay runtime (#68 history) | **3** Math, data and validation `rustc`-checked (gdext bridge); scene wiring, node paths, signals and the draw and camera scripts stay runtime-checked GDScript | **4** Logic and types `rustc`-checked; asset paths, entity and handle lookups, egui IDs and shaders stay runtime | **4** Same | **4** Logic, types and `Script` impls `rustc`-checked; asset paths, scene and node handles and shaders stay runtime |
| Migration cost (excluding the editor) | **3** Low, but open-ended (third redo of framing) | **4** New Rust module, one bridge method, a `WorldView` scene with two `ParallaxDraw` nodes and a `CameraController` per client; removes the 6 `Parallax2D` nodes, `backdrop_preview.tscn` and the 240 px clamp | **2** Same Rust module plus a new game-client crate (input, sprites, HUD, audio) | **2** Same | **2** Same |
| **Total** | **21** | **30** | **25** | **25** | **25** |

Arithmetic: O1 `1+1+5+5+5+1+3 = 21`; O2 `5+3+5+5+5+3+4 = 30`; O3, O4, O5 each
`5+3+5+1+5+4+2 = 25`. Iteration 6 had O2 37 and the Rust engines 26, because it scored the
shared function as a Godot advantage and counted the editor rewrite three times; the gap is
now 5 points: Editor UI `+4` and migration `+2` for O2, less compile-time checking `-1`. The O3a / O5a
splits of section 4 (Rust game client, Godot editor) score the compile-time row `4` for the
game client and `3` for the editor.

**Compile-time checking and unit tests, honestly (@me 2026-10-09: the beauty of a native Rust
engine is that bugs are caught at compile time, and the code can be unit-tested).** With a Rust
engine the game-client and editor code itself is `rustc`-checked and runs under plain
`cargo test`: a camera controller or a draw system is tested like any other Rust function, in
milliseconds, with no engine window. In O2 only the Rust half gets that; the Godot half is tested
by launching `godot --headless` scenes (the G tests), which is slower and only finds what
the run happens to execute. GDScript has no ahead-of-time compiler: the project's own typing rule (explicit
types everywhere) turns some mistakes into parse errors when Godot loads the script, which is
the closest it gets, and the #68 history is a list of scene, property and node-path failures
that only showed at runtime. The middle path already exists: Godot plus gdext
(`crates/sstd-editor-bridge`) lets logic move into Rust, and this design puts the parallax
function, the data model and the validation there (D2), so O2 scores `3` rather than `1`. What
stays runtime-checked in O2 is the Godot side: scene wiring, node paths, signals and the
`ParallaxDraw` and `CameraController` scripts. A Rust engine checks and unit-tests all of the
code; what stays runtime in every engine, Rust or not, is asset paths, scene and node handles,
UI IDs and shaders, which is why the Rust engines score `4`, not `5`.

**Decision: O2, unchanged by the corrected re-total** (30 against 25). The parallax math is
four lines; owning it removes the registration and coverage bugs, and the editor and the game
call the same function. Collision, simulation and the parallax math are engine-free in every
option, so they do not decide the engine. O3/O4/O5 buy more compile-time checking for the
Godot side (`4` against `3`) and cost the whole editor. **Open for @me:** if compile-time
checking is weighed as a gate rather than one row of seven, the step-4 game-client question
tilts to a Rust client (O3a or O5a, section 4) while the editor still stays O2. This page does
not make that call. O2 relies on three documented Godot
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
follow it, which is the full O3 or O5. The Rust parallax module (see
[Math](TDD_Parallax-Scrolling.Math)) is reusable in every case.

## 4. The Rust-engine routes: Bevy and Fyrox (kept open as options, @me 2026-10-09)

@me is open to [Bevy](https://bevy.org/) or [Fyrox](https://fyrox-book.github.io/)
([repo](https://github.com/FyroxEngine/Fyrox)) instead of Godot. The O3 and O5 columns above
price a **full** switch. One fact makes a cheaper split possible: **no game renderer exists
yet**, so a game client can be written in a Rust engine without rewriting anything, while the
Godot editor stays.

| | O2 Godot for both | O3a Bevy game client, Godot editor | O5a Fyrox game client, Godot editor | O3 / O5 Rust for both |
|---|---|---|---|---|
| Parallax function | `sstd-core::parallax` | same crate, called directly (no bridge) | same | same crate |
| Stack data, camera rules, U-tests | shared | shared | shared | shared |
| Game client | Godot `WorldView` | Bevy: `Camera2d`, one tiled sprite entity per layer, positioned each frame from `place_layer` | Fyrox: a 2D scene with an orthographic `Camera` and one textured `Rectangle` node per layer, positioned each frame from `place_layer` inside a Rust `Script` | Bevy or Fyrox |
| Editor | Godot (exists) | Godot (exists) | Godot (exists) | Bevy: rewrite in egui (`bevy_egui`). Fyrox: rewrite in `fyrox-ui`, or as a plugin inside FyroxEd, the engine's own scene editor |
| Simulation | Rust, engine-free | Rust in the same process as the client (no gRPC hop needed for a local game) | same | same |
| Parity risk | none (one renderer) | two renderers draw the same placements; S1 goldens per engine | same | none |
| Main cost | `WorldView` + `ParallaxDraw` | a Bevy client crate (input, sprites, UI/HUD, audio) | a Fyrox client crate (same list) | the whole editor |

What makes the split safe is decision D2: the math, the data and the validation live in Rust
with no engine types, so both front ends consume the same `Placement` values and G2 parity
holds by construction at the data level. Only the drawing step is per engine.

**The three engines by role**, same 1-5 scale and scoring rule as section 3 (game client out
of 20, editor out of 10):

| Role and criterion | Godot 4.7 | Bevy | Fyrox |
|---|---|---|---|
| Game client: layer drawing | **3** `draw_texture_rect(tile = true)` documented; transform interplay unverified (G5) | **3** sprite tiling unverified | **3** `Rectangle` texture wrap unverified |
| Game client: compile-time checking and unit tests | **3** function and data in Rust via gdext; scene, HUD and camera scripts runtime-checked | **4** logic and types checked; assets, handles, shaders runtime | **4** same, `Script` impls included |
| Game client: HUD and input toolkit | **5** `Control` nodes, used today | **3** `bevy_ui` or egui, immediate-mode HUD | **3** `fyrox-ui`, retained-mode; maturity for a game HUD unverified |
| Game client: cost | **4** the `WorldView` scene of D5, nothing else new | **2** a new client crate (input, sprites, HUD, audio) | **2** same list |
| **Game client total** | **15** | **12** | **12** |
| Editor: UI toolkit (prices the rewrite, once) | **5** exists (`TabContainer`, `ItemList`, dialogs) | **1** rewrite in egui from a blank window | **1** rewrite in `fyrox-ui`, possibly inside FyroxEd; unmeasured, so scored as a rewrite |
| Editor: compile-time checking and unit tests | **3** bridge logic in Rust; editor scripts GDScript | **4** logic and types checked; assets and UI IDs runtime | **4** same |
| **Editor total** | **8** | **5** | **5** |

Arithmetic: game client Godot `3+3+5+4 = 15`, Bevy `3+4+3+2 = 12`, Fyrox `3+4+3+2 = 12`;
editor Godot `5+3 = 8`, Bevy `1+4 = 5`, Fyrox `1+4 = 5`. The game-client gap is 3 points:
HUD toolkit `+2` and new-crate cost `+2` for Godot, less compile-time checking `-1`, which is why the step-4 choice stays open. Bevy and Fyrox
tie on both roles; what separates them is the editor route below, and the two tiling spikes.

**Fyrox against Bevy, for SSTD.** Fyrox is a scene-graph engine (nodes, like Godot) with its
own editor, FyroxEd, and its own UI library, `fyrox-ui`, documented in the
[Fyrox book](https://fyrox-book.github.io/); scripts are Rust types implementing the engine's
`Script` trait, so scene logic is `rustc`-checked as well. That matters for the **editor**
question: a Fyrox editor would not start from a blank egui window but from FyroxEd plus
`fyrox-ui`, which is the only route in this table where a Rust editor could cost less than a
full rewrite. It stays scored `1` on "Editor UI" until that is measured. As a **game client**
(O5a) it is on par with O3a: the drawing step is one node per layer, the rest is shared.
**Unverified, version-specific (check against the pinned Fyrox release before choosing):**
whether `Rectangle` (or a tile-map node) can wrap a texture across a node wider than the
image, whether FyroxEd accepts a tile-painting plugin, and the hot-reload and 2D-camera API
names; Fyrox is pre-1.0 and its API moves between minor releases.

**Unverified (to check against the pinned Bevy version before choosing):** that Bevy's sprite
image mode can tile a texture across a sprite larger than the image (the role
`draw_texture_rect(tile = true)` plays in Godot), and how the API is named in that version;
Bevy is pre-1.0 and renames APIs between minor releases.

**When to take a Rust client:** when the game client work starts (implementation step 4) and
the HUD, input and audio needs are known; choose Bevy or Fyrox then, after both tiling spikes.
Choosing either changes only step 4 and S1; steps 1-3 and 5-7 are identical. Until then O2
stays the plan, because the editor is the only renderer being built. This is the game-client
revisit point of section 3; the editor's is separate and later, and the compile-time weighting
question of section 3 is @me's to answer first.

The node this design stops using, for reference:
[Parallax2D](https://docs.godotengine.org/en/stable/classes/class_parallax2d.html)
(`scroll_scale`, `screen_offset`, `repeat_size`, `repeat_times`: the engine-owned state of
section 1).
