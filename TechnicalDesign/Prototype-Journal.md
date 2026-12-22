# Prototype Journal: v3 SSTD Prototype Progression (P0-P5 on pinned GPUI)

> **Status**: Living log for this v3 progression only - append dated entries, never rewrite a past outcome.
> **Feature request**: [#268](https://github.com/HidekiAI/sidescroll-towerdefense/issues/268) (replace Godot with GPUI as the sole Rust View layer).
> **Prototype design**: [TDD_SSTD-Framework-Prototypes](TDD_SSTD-Framework-Prototypes).
> **Architecture**: [TDD_GPUI-View](TDD_GPUI-View) (View architecture v3).
> **Scope**: The six prototypes P0-P5 of this v3 SSTD progression and every test guarding them. Nothing outside this progression is logged here.
> **Purpose**: Keep a version-pinned record of every success and failure starting at `gpui` 0.3.0, so upgrading GPUI later shows exactly which 0.3.0 limitations were real and which now work.

## 1. Recording rules

Every run of a v3 prototype (P0-P5) or its tests gets one dated entry in section 5, and is indexed under its prototype in section 4. An entry is a fact: what was run, when, by whom, on which pinned version, and what came out. Speculation is marked as speculation and linked to its evidence. Past entries are never edited to erase a failure; a later run on a new version gets its own entry that links back to the old one.

Required fields per entry:

| Field | Why |
|---|---|
| Date + actor | When and by whom (`@me` or coding agent) |
| `gpui` version + `Cargo.lock` pin + Rust version | The exact dependency state being judged |
| Host + display | Linux/Windows/macOS, and `DISPLAY` for pixel captures; a headless run is never evidence for a pixel gate |
| Prototype id + command | Reproducible command and working directory |
| Tests run + counts | Named test functions or suite, passed/failed counts |
| Gate assertion | The specific falsifiable claim being checked |
| Outcome | `PASS`, `FAIL`, or `NOT RUN` - with exact stderr, error text or pixel delta on `FAIL` |
| Mutation check | Which mutation turned the guard red, proving the test could fail |
| What it might mean | Impact on the next prototype; label inference separate from observed fact |

No entry may claim a test covers a path without naming its assertions and the mutation that made it red. A green suite with no mutation check is recorded as `UNVERIFIED`, not `PASS`.

## 2. Version baseline (2026-12-22, observed facts)

Pinned target: `gpui` 0.3.0, Apache-2.0, standalone crate at https://github.com/zed-industries/gpui (https://gpui.rs). Verified online on 2026-12-22 by the coding agent, from upstream `main` sources and `crates/gpui/Cargo.toml`:

- Default `image` feature decodes PNG.
- `crates/gpui/examples/image/image.rs` loads local PNG/JPG, remote URLs and asset images via `gpui::img()`, `ImageSource`, `AssetSource`.
- `crates/gpui/src/window.rs`: `paint_quad` (line 5307), `paint_path` (5421), `paint_image` (5773), `with_content_mask` (4768), `paint_layer` (5158).
- `crates/gpui/src/elements/canvas.rs`: `canvas()` custom paint callback; `crates/gpui/src/elements/img.rs`: async load, cache and animation `frame_index`.
- `crates/gpui/src/scene.rs`: `Quad`, `PolychromeSprite`, `PathPaint`, `Scene::push_layer`; primitives batch per atlas and layer.
- Backends: `gpui_renderer_metal`, `gpui_renderer_d3d11`, `gpui_renderer_wgpu` (Linux wgpu over Vulkan/GLES).

Unresolved at 0.3.0 (to be answered by P0, then re-checked on every upgrade): whether a custom `Element` can pass decoded PNG bytes straight into `paint_image` via a publicly constructible `RenderImage`, or must go through `img()` / `ImageCache` handles. This is the key question whose answer may change on a newer GPUI version.

## 3. Prototype ledger (status on `gpui` 0.3.0)

| Prototype | Gate summary | Test guard | Status on 0.3.0 | Dated entries |
|---|---|---|---|---|
| P0 Atlas | Real-display 60x33 screen from `world.zip` + `.tileset.json`; pixel assertion fails on blank canvas | In-source codec unit tests + real-display pixel capture | NOT RUN (no prototype code yet) | [2026-12-22 baseline](#2026-12-22) |
| P1 Camera | Pointer-to-tile inverse and painted bounds match at 1:1 and zoomed; cull drops off-screen cells | In-source projection tests + camera drag capture | NOT RUN | [2026-12-22 baseline](#2026-12-22) |
| P2 TileSet + parallax | One `DrawList`, anchor registration with 0 px drift at three window sizes, TileSet on a `rate < 1` layer | `place_layer` parity tests + multi-window captures | NOT RUN | [2026-12-22 baseline](#2026-12-22) |
| P3 Walk | Ground snap, wall block, 7x4 slope parity with existing GDScript guards | `step_walker` unit tests + walk capture | NOT RUN | [2026-12-22 baseline](#2026-12-22) |
| P4 Edit | `world.zip` round-trip preserves tiles, flip flags, `.tileset.json`; corrupt input rejected | Codec round-trip and back-to-back save tests | NOT RUN | [2026-12-22 baseline](#2026-12-22) |
| P5 Sim and shell | All five tabs and Simulator run with zero `.gd` / `.tscn` / bridge | `cargo test` + real-display screenshot gates | NOT RUN | [2026-12-22 baseline](#2026-12-22) |

`NOT RUN` means no prototype binary or test exists yet; it is not a claimed failure or pass. When a prototype is implemented, replace this cell with the current version's verdict and link the dated entry that carries the exact output.

## 4. Per-prototype test records (v3 progression)

Each subsection is the durable home for one prototype's tests and outcomes. `NOT RUN` means no code or test exists yet; as each prototype is built, replace the test slots with the exact test names, their assertions and the mutation that made each guard red, then link every dated run from section 5. Never delete a failed 0.3.0 result here - link it so a later GPUI version can be compared against it.

### P0 Atlas - `world.zip` + `.tileset.json` -> 60x33 GPUI screen

- **Gate**: real-display 60x33 screen from proprietary TileSets; blank canvas or changed `terrain_key` changes/fails pixels.
- **Tests**: (none written yet) codec decode, dimension rejection, real-display pixel capture.
- **0.3.0 status**: NOT RUN. Open question: `RenderImage` from decoded bytes vs `img()` handles.
- **Dated entries**: [2026-12-22 baseline](#2026-12-22).

### P1 Camera - `ViewState`/`Anchor` projection and input

- **Gate**: pointer-to-tile inverse matches painted bounds at 1:1 and zoomed; cull drops off-screen cells.
- **Tests**: (none written yet) pointer round-trip, zoom-about-pointer, cull bounds.
- **0.3.0 status**: NOT RUN.
- **Dated entries**: [2026-12-22 baseline](#2026-12-22).

### P2 TileSet + parallax - one `DrawList` and one projection

- **Gate**: 0 px anchor drift at three window sizes; TileSet on a `rate < 1` layer moves at that layer's rate; `Depth::Infinite` pins.
- **Tests**: (none written yet) `place_layer` parity, multi-window captures, ordering by `z_depth`/`draw_order`.
- **0.3.0 status**: NOT RUN. This is the v3 architectural proof.
- **Dated entries**: [2026-12-22 baseline](#2026-12-22).

### P3 Walk - `step_walker` over drawn terrain

- **Gate**: ground snap, wall block and 7x4 slope parity with the retired GDScript guards.
- **Tests**: (none written yet) `step_walker` unit tests with `solid_mask`, walk capture.
- **0.3.0 status**: NOT RUN.
- **Dated entries**: [2026-12-22 baseline](#2026-12-22).

### P4 Edit - brush, typed `tile_data`, `world.zip` round-trip

- **Gate**: tiles, flip flags and `.tileset.json` companions survive save/reload; back-to-back saves stay idempotent; corrupt input rejected.
- **Tests**: (none written yet) codec round-trip, back-to-back save, rejection cases.
- **0.3.0 status**: NOT RUN.
- **Dated entries**: [2026-12-22 baseline](#2026-12-22).

### P5 Sim and shell - five tabs plus Simulator, Godot retired

- **Gate**: all tabs and walk loop run with zero `.gd`, `.tscn` or `sstd-editor-bridge`.
- **Tests**: (none written yet) `cargo test` plus real-display screenshot gates.
- **0.3.0 status**: NOT RUN.
- **Dated entries**: [2026-12-22 baseline](#2026-12-22).

## 5. Dated run log

### 2026-12-22

- **Actor**: coding agent.
- **Version**: `gpui` 0.3.0 target; no Rust prototype code exists, so no `Cargo.lock` pin yet.
- **Host**: Linux, `DISPLAY=:0.0` available.
- **Observed**: online verification of the GPUI API anchors in section 2; issue #268 and TDD_SSTD-Framework-Prototypes + TDD_GPUI-View written and merged to the wiki `master`.
- **Outcome**: baseline recorded; P0-P5 `NOT RUN`.
- **Inference (not observed)**: `paint_image` from decoded bytes may need an `img()` / `ImageCache` handle on 0.3.0; P0 will settle it.

### Template for each prototype run

```markdown
### YYYY-MM-DD - P<n> on gpui <version>

- **Actor**:
- **Version**: gpui <version>; Cargo.lock <hash-free short description or tag>; rustc <version>
- **Host + display**:
- **Command**:
- **Tests (named, passed/failed)**:
- **Gate assertion**:
- **Outcome**: PASS | FAIL | UNVERIFIED
- **Failure context / stderr / pixel delta**:
- **Mutation check**:
- **What it might mean** (label inference):
- **Supersedes / links**:
```

Do not delete a `FAIL` entry when a later upgrade fixes it. Append a new dated entry with `PASS` and a link to the old `FAIL` entry, so the upgrade history is readable as a diff of behaviour.

## 6. Upgrade re-run procedure (same v3 prototype gates)

When `gpui` is bumped past 0.3.0:

1. Record the new version and `Cargo.lock` change in a dated entry before running anything.
2. Run P0-P5 in order, capturing command output and real-display frames; never substitute a headless run for a pixel gate.
3. For each earlier `FAIL` or `UNVERIFIED` entry, append a new entry with the same gate assertion and compare outcomes; state explicitly which 0.3.0 blockers are gone and which remain.
4. Update the section 3 ledger with the new version's verdict, keeping the 0.3.0 row or link intact for history.
5. If a previously passing gate goes red on the new version, file a bug issue in `HidekiAI/sidescroll-towerdefense` and link both entries.

## 7. Related pages and issues

- Issues: #268 (replace Godot with GPUI as the sole Rust View layer), #267 (evaluate RUNE as the renderer/runtime), #85 (headless ZIPPacker directory-entry defect).
- Design: TDD_SSTD-Framework-Prototypes (P0-P5 gates), TDD_GPUI-View (v3 View architecture), TDD_World-Editor (v2 baseline).
- External: https://github.com/zed-industries/gpui , https://gpui.rs .
