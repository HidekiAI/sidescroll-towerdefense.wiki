# TDD: Rust Model Migration (Physics & Terrain Characteristics)

> Status: Design Target - design only, no code in this ticket
> Ref: [Issue #149](https://github.com/HidekiAI/sidescroll-towerdefense/issues/149)
> Builds on: [TDD_Physics](TDD_Physics), [TDD_Simulator-Ground-Walk](TDD_Simulator-Ground-Walk), [TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling), [TDD_gRPC-Architecture](TDD_gRPC-Architecture) section 5, [TDD_Service-Contract-And-EditorState](TDD_Service-Contract-And-EditorState) section 4, [TDD_gRPC-Service-Index](TDD_gRPC-Service-Index)

## 1. Purpose and non-goals

Move the **Model** side of Config-Control-Model-View (CCMV) out of GDScript and into Rust:
physics state and stepping, terrain characteristics, and the per-pixel ground surface derived from terrain art. GDScript keeps the **View** (nodes, drawing, input, HUD). GDScript reaches the Model through one DAO-style transform seam. **Control** is the existing JSON GDExtension bridge now; a protobuf/gRPC surface follows when a consumer needs it, not before.

The point is abstractions: one owner for the model, so editor UI, external tools and agents read and write the same validated data through the same path.

Non-goals, each needing its own ticket:

- Rec.601 luma cleanup at the seven pre-existing sites, Marching Squares / RDP contour extraction, collision bounds (`bounds_bottom_y`), and graduated fall damage (`fall_damage_per_tile`, `fall_damage_min_tiles` in [TDD_Physics](TDD_Physics)).
- Reopening the #125 legibility cleanup or changing the `walk_step` wire field names (`pos_x`, `pos_y`, etc.).
- Building the gRPC `ModelService` in this ticket; only its design is fixed here.
- Adding a second schema directory or hand-rolled wire structs: `crates/sstd-grpc/proto/` stays the single schema source.

The CCMV separation itself is already specified in [TDD_gRPC-Architecture](TDD_gRPC-Architecture) section 5 and [TDD_Service-Contract-And-EditorState](TDD_Service-Contract-And-EditorState) section 4. This page does not re-argue it; it applies it to the physics/terrain boundary.

## 2. Verified current state (survey, 2026-11-24)

Facts below come from reading the files, not from inference.

| Concern | GDScript today | Rust today |
|---|---|---|
| Profile construction | `editor/scripts/world_view.gd:544-600` `static func build_ground_profile(tiles, tile_w_px, tile_h_px) -> Array` | `crates/sstd-core/src/physics.rs:144-209` private `fn build_ground_profile(tiles: &[Tile], grid: &GridConfig) -> (Vec<Option<f64>>, f64, f64)` |
| Surface sample | `world_view.gd:604-624` `static func ground_y_at(profile, world_left_px, pos_x) -> float`, linear interpolation at `:623-624` | `physics.rs:215-232` private `fn ground_y_at(profile: &[Option<f64>], world_left_px: f64, pos_x: f64) -> Option<f64>`, interpolation at `:229-231` |
| Walker step | `world_view.gd:645-716` `static func step_walker(state, move_x, dt, profile, world_left_px, world_right_px) -> Dictionary`, called per frame from `_update_walker()` at `:840-870` | `physics.rs:266-410` `pub fn step_walker(state: WalkerState, input: &WalkerInput, ...) -> WalkerState`, reached only through the bridge `walk_step` (`crates/sstd-editor-bridge/src/lib.rs:247-250`, `:2363-2398`) |
| Terrain characteristics | `editor/scripts/main.gd:155-183` parses `editor/default_package/terrain_types.json` directly; `:261-272` `_inject_terrain_masks()` converts `solid_mask` to `PackedByteArray` | `crates/sstd-core/src/terrain.rs:164-194` `TerrainTypeDef` owns `solid_mask: Vec<u8>` at `:184` with `#[serde(default = "default_solid_mask")]`; `storage.rs:42-100` `TerrainTypesFile::from_json` validates |

- `world_view.gd:545-546`, `:605-606`, `:647-648` already state that the three static functions **should delegate to Rust physics/bridge logic when exposed, keeping call sites stable**. That is the design's entry point.
- `physics.rs:3-8` states the GDScript walker is the live path and the Rust model is behind `walk_step`; `world_view.gd:119-122` states the same. The GDScript path is authoritative **until Step 5 below flips it**, and the two implementations must not be silently "fixed" to match each other.
- `terrain.rs:175-178` and `:205-252` already contain the integral-float tolerance pattern (`deserialize_sub_tile_mask` accepts `u8`, `u64`, `i64` and integral `f64`) - the pattern is reused, not reinvented.
- `editor/default_package/terrain_types.json` has 14 entries; 7 carry `solid_mask`. All numeric values are integral today. The float trap is still a design constraint because UI edits can re-type an `int` Variant to a `float` Variant (shared lesson recorded against issue #149's design).
- Bridge wire types: `crates/sstd-editor-bridge/src/lib.rs:2335-2361` (`WalkStepReq`, `WalkGrid`, `WalkTile`), with `solid_mask: Vec<u8>` at `:2359-2360`.
- DAO-like precedents: `editor/scripts/screen_store.gd` (`ScreenStore`), `editor/scripts/world_archive.gd` (`WorldArchive`), `editor/scripts/parallax_loader.gd` (`ParallaxLoader`), all `extends RefCounted`. `ParallaxLoader` is the closest fit: it owns request building and bridge calls (`build_request` at `:229`, `query_placements` at `:237`).
- Indentation is mixed across files: `world_view.gd`, `screen_store.gd`, `world_archive.gd` use spaces; `main.gd`, `terrain_editor.gd`, `parallax_loader.gd`, `world_view_ground.gd` use tabs. A new GDScript file uses 4 spaces; edits match the target file.

## 3. Target CCMV ownership

<details>
<summary>PlantUML source</summary>

```puml
@startuml
title SSTD Model migration - ownership and data flow
actor "External tool / agent" as Client
participant "GDScript View\nworld_view.gd, main.gd" as View
participant "GDScript DAO\nModelGateway" as Dao
participant "SstdBridge #[func]\nJSON string in/out" as Bridge
participant "sstd-core Model\nphysics.rs, terrain.rs" as Model
database "sstd_config.sqlite3\nConfigStore" as Config
participant "gRPC ModelService\n(later, design only)" as Grpc

Client -> Grpc : ModelService request
Grpc -> Model : validated command (same Rust types)
View -> Dao : typed Dictionary request
Dao -> Dao : coerce integer fields to int\nnull <-> NAN
Dao -> Bridge : JSON string
Bridge -> Config : validate grid/physics constants
Config --> Bridge : accepted / rejected
Bridge -> Model : deserialized command
Model --> Bridge : structured result
Bridge --> Dao : JSON string
Dao --> View : typed Dictionary / PackedByteArray
View -> View : draw only (no model math)
@enduml
```

</details>

![SSTD model migration CCMV ownership and data flow](https://raw.githubusercontent.com/wiki/HidekiAI/sidescroll-towerdefense/TechnicalDesign/images/tdd-model-migration-rust/ccmv-ownership.png)

| Layer | Owner after migration | Responsibility |
|---|---|---|
| Config | `crates/sstd-core/src/config.rs` + `ConfigStore` | Grid and physics constants; every command validated here first |
| Control | `sstd-editor-bridge::SstdBridge` now, `sstd-grpc::ModelService` later | Accept a request, validate against Config, dispatch to Model, return structured data |
| Model | `crates/sstd-core/src/physics.rs` and `terrain.rs` | `WalkerState`, `WalkerInput`, `GridConfig`, `Tile`, `GroundProfileSnapshot`, `TerrainTypeDef`, `TerrainTypesFile`, all stepping/sampling/merging |
| View | GDScript `world_view.gd`, `world_view_ground.gd`, `main.gd` | Nodes, input, sprite drawing, HUD readouts; no physics math |

The three static functions in `world_view.gd` keep their signatures and become thin proxies over the DAO. `world_view_ground.gd` stays as-is: it is already pure View (draws tile sprites, never reads `solid_mask`).

## 4. Model surface, algorithms and data structures

### 4.1 New Rust type (one shared model type, not a second wire struct)

```rust
// crates/sstd-core/src/physics.rs
// `GroundProfileSnapshot` replaces the anonymous tuple returned by the current
// private builder so both the bridge and the future gRPC service return one shape.
#[derive(Serialize, Deserialize, Clone, Debug, PartialEq)]
pub struct GroundProfileSnapshot {
    pub world_left_px: f64,
    pub world_right_px: f64,
    pub surface_y_by_column: Vec<Option<f64>>,
}
```

`None` means "no walkable surface in this column". JSON uses `null` for `None`; GDScript maps `null` back to `NAN` inside the DAO because the live `ground_y_at` callers test `is_nan()`. That conversion lives in exactly one place, the DAO.

### 4.2 Algorithms and complexity

- `build_ground_profile`: scan each walkable tile's `solid_mask` once, topmost set bit wins (`bit = row * tile_w + col`), empty mask falls back to whole-tile solid. Cost `O(T * P)` where `T` is tile count and `P = tile_w * tile_h` bits (1024 for 32x32). This is the same algorithm as both current implementations; the change is ownership and a named return type, not new math.
- `ground_y_at`: index the snapshot by `(pos_x - world_left_px) / tile_w`, linearly interpolate between neighbouring column Y values. Cost `O(1)` per query against a snapshot, versus `O(T * P)` per query for today's `physics.rs::ground_y_for_column` rescan.
- `step_walker`: one profile build per *load*, then `O(1)` per frame. Today's Rust `step_walker` rebuilds the profile every call (`physics.rs:287`), so moving to a snapshot removes a per-frame `O(T * P)` cost as well as fixing ownership.
- JSON bridge cost is `O(columns)` once at load, never per frame. No per-frame JSON crossing.

### 4.3 Proof-of-concept logic (shape only, to be implemented in Step 2)

```rust
// crates/sstd-core/src/physics.rs
// `fn_surface_or_none` samples the snapshot without rescanning tiles.
let fn_surface_or_none = |snapshot: &GroundProfileSnapshot, pos_x: f64| -> Option<f64> {
    let column_pos = (pos_x - snapshot.world_left_px) / grid.tile_w;
    let column_index = column_pos.floor() as isize;
    let fraction = column_pos - column_index as f64;
    match (
        snapshot.surface_y_by_column.get(column_index as usize).copied().flatten(),
        snapshot.surface_y_by_column.get(column_index as usize + 1).copied().flatten(),
    ) {
        (Some(y_start), Some(y_end)) => Some(y_start + fraction * (y_end - y_start)),
        (Some(y_start), None) => Some(y_start), // cap at a plateau end, never invent a surface
        (None, _) => None,
    }
};
```

The plateau-end case is explicit: extrapolating into a gap would put the avatar on a surface that is not drawn. That matches the live GDScript contract at `world_view.gd:604-624`.

### 4.4 Control surface

Bridge now: reuse the existing `walk_step` JSON shape unchanged for Step 3, and add two `#[func]` calls on `SstdBridge` for the profile, so the DAO has a complete seam:

```text
build_ground_profile(request_json: String) -> String
    in:  {"grid": {"tile_w": f64, "tile_h": f64}, "tiles": [{"world_tile_x": i32,
          "world_tile_y": i32, "is_walkable": bool, "solid_mask": [u8]}]}
    out: {"world_left_px": f64, "world_right_px": f64,
          "surface_y_by_column": [f64 | null, ...]}

walk_step(request_json: String) -> String            (already exists, unchanged)
    out: {"walker": {"pos_x": f64, "pos_y": f64, "vel_x": f64, "vel_y": f64,
          "grounded": bool, "hp": f64, "fall_start_y": f64}}

ground_y_at(request_json: String) -> String
    in:  {"profile": <snapshot>, "pos_x": f64}
    out: {"y": f64 | null}
```

gRPC later: one `model.proto` in `crates/sstd-grpc/proto/`, package `sstd.model`, service `ModelService`, RPCs `BuildGroundProfile`, `GroundYAt`, `StepWalker`, `ImportTerrainTypes` mapped 1:1 to the Rust model calls. Ship it with all four registry pieces in one commit (proto, `include_proto!`, `proto/README.md` row, [TDD_gRPC-Service-Index](TDD_gRPC-Service-Index) row) per the single-schema rule. A service that only touches Rust needs no `EditorCommand` mpsc; one that touches Godot state uses the existing mpsc pattern from `crates/sstd-grpc/src/lib.rs:25-33`. No service is built until a consumer asks.

## 5. GDScript DAO transform seam

New `editor/scripts/model_gateway.gd`, `class_name ModelGateway extends RefCounted`, 4-space indented, following `ParallaxLoader`'s shape (own bridge reference, own request building, one result decoder). Public methods:

| Method | Contract |
|---|---|
| `set_bridge(bridge: Object) -> void` | Store the `SstdBridge` instance; resolve lazily as `ParallaxLoader::_resolve_bridge()` does |
| `build_profile(tiles: Array, grid: Dictionary) -> Dictionary` | Coerce `grid.tile_w`/`tile_h` and tile fields to their declared types, stringify, call bridge, decode snapshot, keep `null` as `null` |
| `ground_y(profile: Dictionary, pos_x: float) -> float` | Decode `null` to `NAN` at this boundary; all View callers keep `is_nan()` checks |
| `step_walker(state: Dictionary, input: Dictionary, tiles: Array, grid: Dictionary, dt: float) -> Dictionary` | Bridge `walk_step`; returns the walker Dictionary |
| `import_terrain_types(terrain_file: Dictionary) -> Dictionary` | Coerce every integer field to `int` **before** `JSON.stringify`; call existing `import_terrain_types`; decode |

The integer coercion is a trust boundary, not a stylistic choice: Godot writes a float Variant as `15.0`, and serde rejects `15.0` for `i32`/`u8`. Fields to coerce: `elevation_tiles`, `hazard_damage_per_tick`, `destructible_hp`, `sub_tile_mask`, every `solid_mask` byte, and `world_tile_x`/`world_tile_y` in walk tiles. `main.gd::_load_framework_defaults` and `_inject_terrain_masks` switch to this DAO; `world_view.gd::set_terrain_masks` keeps its signature but sources from the DAO result.

Rust side, add matching `deserialize_with` tolerant readers for the integer fields named above, copying the installed `deserialize_sub_tile_mask` pattern: accept integral floats (`fract() == 0.0`), reject fractional or out-of-range values. `#[serde(deny_unknown_fields)]` stays, so a typo still fails closed. Re-save any world artifact already polluted with float-typed integers; verify the shipped default file is integral with `jq` before touching it.

## 6. ART -> DATA -> Rust model

Decision: **no new GDScript art tool.** `tools/import-tiles/src/main.rs` already performs ART (`editor/assets/tiles/slope_up_{0..6}_32x32.png`) -> DATA (`solid_mask` bytes in `editor/default_package/terrain_types.json`) and is proven by 8 passing unit tests (**MEASURED** 2026-11-24: `cargo test -p import-tiles` -> `8 passed; 0 failed`). Extending that tool with a `--emit-terrain-model` mode is the shortest path that satisfies @me's "ART -> DATA -> rust-model" requirement. A GDScript art tool is added only if an editor-only art workflow appears later (MEASURED 2026-11-24: `grep -rnE 'derive_solid_mask|solid_mask' editor/scripts --include=*.gd` shows only mask consumption at `world_view.gd:51,560-561,745-750` and `main.gd:268-271`; no PNG-derivation tool exists in GDScript).

The tool's output contract: a `TerrainTypesFile` JSON that `TerrainTypesFile::from_json` accepts without a single tolerant reader firing. That makes the tool and the reader independently checkable: the tool must emit integers, the reader tolerates legacy floats.

## 7. Config validation (CCMV)

Before any Model call, `SstdBridge` validates against `sstd_config.sqlite3`. Today `physics.rs` hard-codes `GRAVITY_PPS2` (`:23`), `DEFAULT_AVATAR_SPEED_PPS` (`:26`), `GROUND_SNAP_PX` (`:39`) and the fall-damage pair `FALL_DAMAGE_THRESHOLD_PX` (`:32`) / `FALL_DAMAGE_POINTS` (`:35`), and `world_view.gd:31-40` hard-codes matching values. Per the project's config rule, add a population script (`config.rs::populate_006`, version bump only if the editor gains a general save-config-overrides UI (MEASURED 2026-11-24: `grep -rn set_config_value editor/scripts --include=*.gd` finds only `main.gd:135` seeding defaults and `main.gd:323` storing `last_map_path`; no arbitrary override-save UI was found, so a future capability is UNVERIFIED)) with keys `physics.walker_speed_pps`, `physics.walker_gravity_pps2`, `physics.ground_snap_px`, `physics.fall_damage_threshold_px`; `ConfigStore` is the runtime source of truth, struct `Default` remains a fallback only. Grid width/height already exist as `grid.tile_width_in_pixels` / `grid.tile_height_in_pixels` (`config.rs:79`). A request whose grid disagrees with Config is rejected at Control, never silently accepted by Model.

## 8. Mini-step ledger for implementation (falsifiable, cold-resumable)

S1, S2 and S3 shipped on `trunk` with results below; S3's bridge branch was pushed to `origin` and ff-only merged, and its wiki ledger branch was pushed and ff-only merged to `master`. S4 and the View-delegation half of S5 are recorded below; the `main.gd` terrain-load routing half of S5 is not started. This section is the **only** execution ledger; do not copy it into a second plan document. When the ticket is green-lit for code, the code repo's `docs/SESSION-CHECKPOINT.md` CURRENT STATE block gains the checklist and points to this section, and is updated after **each** mini-step. Every step is written for a stranger: `Read first`, `Do`, `Done when`, `Expected numbers`, `STOP if`.

| Step | Read first | Do | Done when (command) | Expected numbers | STOP if |
|---|---|---|---|---|---|
| S1 Config keys | `crates/sstd-core/src/config.rs:26-54,75-102`, `docs/SESSION-CHECKPOINT.md` | Add `populate_006` physics keys + loader test | `cargo test -p sstd-core config` exits 0 | 1 new loader test; `grid.tile_width_in_pixels` still 32 | Config schema version would need a bump (editor save feature exists) |
| S2 Model API | `crates/sstd-core/src/physics.rs:144-245`, this TDD section 4 | Expose `GroundProfileSnapshot`, public `build_ground_profile` / `ground_y_at`; keep `ground_y_for_column` and the per-call snapshot build - removing each needs its own ticket, and holding a snapshot across frames needs its own ownership design | `cargo test -p sstd-core physics` exits 0; 7 mutants, 0 VOID | 224 columns / 0.00 px worst error, inherited from #126's MEASURED gate on 2026-11-23 under Godot 4.7.2, not re-run here | Any profile value differs from the GDScript oracle |
| S3 Bridge seam | `crates/sstd-editor-bridge/src/lib.rs:2335-2398` | Add `build_ground_profile` / `ground_y_at` `#[func]` calls and wire types | `cargo build -p sstd-editor-bridge` exits 0; `scripts/build-bridge.sh` exits 0 | Round-trip 224-column snapshot through JSON with 0 losses | serde rejects an integral float where the tolerant reader is required |
| S4 DAO layer | `editor/scripts/parallax_loader.gd`, this TDD section 5 | Write `model_gateway.gd`; test coerce + `null`/`NAN` mapping | `$HOME/bin/godot4 --headless --path editor --script res://tests/test_model_gateway.gd` exits 0 | Integer fields emitted without `.0`; NAN mapping exact | `JSON.stringify` emits any integer field as `15.0` |
| S5 Flip authority | `editor/scripts/world_view.gd:544-716`, `editor/scripts/main.gd:155-183,261-272` | Turn the three static functions into DAO proxies; route terrain load through DAO | Full GDScript gate exits 0, including `test_walker_step.gd` and `test_override_merge.gd` | 16 relevant suites exit 0; feet-vs-art worst error still 1.00 px over 62 frames | Any suite exits 1; do not edit its assertion to force green |
| S6 Terrain characteristics | `crates/sstd-core/src/terrain.rs:164-290`, `editor/default_package/terrain_types.json` | Tolerant readers for integer fields; re-save polluted artifacts | `cargo test -p sstd-core terrain` exits 0; `jq` sweep reports 0 fractional integers | 14 entries, 7 `solid_mask`, all numeric values integral | `deny_unknown_fields` starts rejecting a legitimate field |
| S7 gRPC design-to-build | `crates/sstd-grpc/proto/README.md`, this TDD section 4 | Only with a named consumer: `model.proto` + `include_proto!` + registry row + wiki index row | `cargo build -p sstd-grpc` exits 0; unindexed-page check lists the index row | 1 service, 4 RPCs, 4 registry pieces in one commit | No consumer named - leave designed, do not build |
| S8 Verification + docs | `docs/SESSION-CHECKPOINT.md`, this TDD | Full gate, mutation check, wiki/code index rows, issue close | `cargo test -p sstd-core` + `cargo test -p import-tiles` + 16 GDScript suites + headless boot all exit 0 | 154 + 8 Rust tests; each new guard reddens under its named mutation | Any mutation is VOID or REFUTED - the guard proves nothing |

Each new guard is mutation-verified before it is cited: rename the converted field, force `null`, or change the interpolation sign, and require the named test to go red. Before interpreting a mutant, record a green baseline on the unmodified tree and confirm the test file is unchanged - a `sed` that also edits the assertion is a false survivor. A green suite without a mutation is a claim, not evidence.

## 8a. Required test coverage (gate)

Every item below traces to the ticket's "one surface owns the model" clause and to its "mini-steps and a persisted checklist" deliverable. No timing- or randomness-dependent behaviour exists in profile construction or stepping; the one fallback (`dt <= 0` -> `1/60`) is pinned explicitly.

| Class | Test item and layer | Mutation that must redden it | Ticket clause served |
|---|---|---|---|
| Race | **Unit**, Rust bridge layer: hold one `build_ground_profile` call on a gated `ConfigStore` read, issue a second call, force both orders, assert both return the same snapshot and neither leaves a partial profile. The Model functions are pure and the Config read is immutable during a call, so there is no write-write conflict to guard; the test pins the read/read interleaving, not a lucky settle order | Make the builder cache a profile from the first call and serve it to the second -> one order returns a stale snapshot -> red | "all read and write the same data through one validated path" |
| Back-to-back repeat | **Unit**, Rust + GDScript DAO: send `walk_step` twice on the same state/input and assert identical output; send the same terrain import twice and assert one validated entry per key, no duplicates. Then refuse a request whose grid disagrees with Config, clear the blocking condition, repeat the same request and assert acceptance | Skip the duplicate key check in the import reader -> second import duplicates an entry -> red | "one validated path" |
| Non-determinism | **Unit**, Rust: pin the `dt <= 0` fallback and the interpolation at a column centre; no seed or timer is involved, so these are pure functions. The contract is "same input -> same walker", already an acceptance line of issue #122 | Remove the `dt` fallback -> a non-positive `dt` changes the result -> red | "one surface owns the model" |
| Layer | Unit for all Model and DAO transforms; headless Godot **E2E** only for the View delegation in S5 (real bridge instance, real `world_view.gd` proxies). gRPC wire tests are deferred with S7 and are E2E against the tonic server | Replace a DAO proxy with its old GDScript implementation -> the E2E still passes but the unit equivalence test fails because the bridge is no longer called -> red | "GDScript keeps the View", "mini-steps" |

A guard is not cited as covering anything until its mutation has been run and gone red, with a green baseline recorded on the unmodified tree and the test file confirmed unchanged before the result is trusted. A green suite without that run is a claim.

### Results recorded (updated after each mini-step)

- **S1 Config keys - DONE 2026-11-24.** `cargo check -p sstd-core --tests` exit 0; `cargo test -p sstd-core` 155 passed / 0 failed; `cargo test -p sstd-core config` 22 passed / 0 failed; 0 format diffs in `config.rs`. Four assistant-written tests, with a RED baseline of exactly four failures before the fills. Mutation battery `/tmp/user/1000/opencode/sstd-s1-mutations.sh`: 3 mutants, 0 VOID, all parse and redden their named tests; the tree was restored byte-identical. `populate_006` seeds four `physics.*` keys and `PHYSICS_POPULATION_ID` keeps the persisted token in one authored spot. No arbitrary config-save UI exists, so no schema-version bump was needed at seed time; the derived version nonetheless advances 0.0.5 -> 0.0.6.
- **S2 Model API - DONE 2026-11-24.** `GroundProfileSnapshot` is public with `world_left_px`, `world_right_px` and `surface_y_by_column`; `build_ground_profile` and `ground_y_at` are public. `step_walker` builds one snapshot per call and clamps with its bounds; `ground_y_for_column` stays because deleting that rescan needs its own ticket. `cargo test -p sstd-core` 160 passed / 0 failed; `cargo test -p sstd-core physics` 17 passed / 0 failed; 0 format diffs in `physics.rs`. Mutation battery `/tmp/user/1000/opencode/sstd-s2-mutations.sh`: 7 mutants, 0 VOID, all parse and redden their named guards. Two mutants drift only the snapshot's left bound or only its right bound, so both bound assertions are falsifiable and not merely the profile-length one; the tree was restored byte-identical and re-greened. The 224-column / 0.00 px number in the S2 row is INHERITED from issue #126's gate, MEASURED there on 2026-11-23 under Godot 4.7.2; it was not re-run here. This step changes only the return shape and the sampler signature - profile construction and interpolation arithmetic are unchanged from that measured baseline - so the figure is carried as a regression target with its source named, not claimed as a new measurement.
- **S3 Bridge seam - SHIPPED 2026-11-25 to `trunk` (pushed and ff-only merged from `feat/bridge-ground-snapshot`).** Two `#[func]` methods, `build_ground_profile` and `ground_y_at`, delegate to private impls that parse at the wire boundary with the same JSON error shape as `walk_step`; the impls reuse `WalkGrid`/`WalkTile` and deserialize the snapshot straight into the core type. Five assistant-written guards in the bridge test module: full 224-column round-trip, identical output on two calls, interpolation at a column centre, air column stays null, malformed request reported. `cargo test -p sstd-editor-bridge` 35 passed / 0 failed; `cargo build -p sstd-editor-bridge` and `scripts/build-bridge.sh` both exit 0; `rustfmt --check` clean. RED baseline was six `E0425` at the new call sites. Race coverage is not applicable: both functions are pure, so the pinned case is the deterministic back-to-back repeat. Mutation probe `/tmp/user/1000/opencode/sstd-s3-block-review-mutations.sh`: green baseline 35/0; dropping `solid_mask` in the wire-to-core mapping, zeroing `world_tile_y`, and the grid-width positive control each redden exactly the round-trip guard. The fixture now gives each tile a distinct tile Y and a mask whose top four pixel rows are air, so the expected surface per column `(column / 32) * 32 + 4` comes from the builder's first-set-bit math; a flat all-zero assertion had let both mutations survive. Review findings #169 (guards missed a dropped mask or tile Y) and #170 (ticket ID and opaque label in new comments) were filed and fixed here, then closed against the bridge commit; a second independent review filed #171 through #175 for stale checkpoint and issue states, a misleading mutation-harness exit line, redundant gist comments and inherited short bindings, all recorded on the code branch. Config validation against `ConfigStore` remains out of this step's scope and needs its own ticket.
- **S4 DAO layer - DONE 2026-11-25 (shipped on the code repo's default branch).** `editor/scripts/model_gateway.gd` is a `RefCounted` DAO with `build_profile`, `ground_y`, `step_walker` and `import_terrain_types`; it coerces integer fields at the JSON boundary so serde's `u8`/`i32` readers accept them, and decodes a `null` surface sample to `NAN`. Six assistant-written guards in `editor/tests/test_model_gateway.gd` cover integer emission on the wire, `null` columns, `null` sample to `NAN`, walker delegation and unwrap, terrain-file coercion and a back-to-back repeat. RED baseline was exit 1 with ten parse errors; sample proof caught a lambda calling a sibling lambda and a `Callable` used without `.call()`. Every bridge failure now logs the method, reason and exact request so an incident can be replayed from the engine log. The falsifiability evidence is TRACKED in code-repo `docs/VERIFY-model-gateway-2026-11-25.md` (13 mutants across S4 and S5, all FIRED, 0 VOID, 0 REFUTED, green baseline and postflight, byte-identical restore); it replaced an earlier citation to scratch-only artifacts that a reviewer could not verify. `test_model_gateway.gd` exits 0.
- **S5 View delegation - PARTIAL 2026-11-25 (shipped on the code repo's default branch; the remaining half is `main.gd` routing).** The three static functions in `editor/scripts/world_view.gd` now delegate to the DAO without changing their signatures or call sites; `main.gd` terrain-load routing is deliberately deferred to the next mini-step. `build_ground_profile` caches tiles and grid by `profile.hash()` for the walker, whose signature has neither; `ground_y_at` keeps the View's one-column plateau hold because the Rust sampler ends a solid run at air, and that guard is tracked separately from this step. `ModelGateway._resolve_bridge()` gained a headless `SstdBridge` fallback so a `--script` run cannot silently receive an empty snapshot. Tests first: `editor/tests/test_view_model_delegation.gd` has five guards, including a real-extension round trip so a recording stand-in cannot hide a serde mismatch and a malformed-response guard that keeps the caller's state unchanged; `editor/tests/test_walker_step.gd` fixtures now emit real tile masks. Profile decoding, the plateau fallback and walker-context resolution were rewritten as expressions after review. The 13-mutant battery in code-repo `docs/VERIFY-model-gateway-2026-11-25.md` has a green preflight and postflight and `RESTORED_BYTE_IDENTICAL=yes`; removing the plateau fallback reddened the masked column-6 assertion, removing the malformed fallback reddened the new guard. Ticket IDs were removed from new source comments. Gate on 2026-11-25 under Godot 4.7.2: all 19 `editor/tests/test_*.gd` suites run, 18 exit 0. `test_parallax_pixels` exited 1 on TWO consecutive runs, both with `SCRIPT ERROR: Cannot call method 'get_width' on a null value.` (and `get_height`), the pre-existing null-texture condition in section 10; an earlier claim of one red with `probe row 620 has variation 0 (>= 8)` followed by a green rerun was retracted after those two fresh runs. `test_screen_store` exited 0 on TWO consecutive runs, so the issue #85 known-red was NOT reproduced on this host and the suite is counted in the 18 green, not excluded. Posting any finding needs @me's approval. The row's feet-versus-art 1.00 px over 62 frames is INHERITED from issue #126's MEASURED gate and was not re-run here. Manual check 2026-11-25: @me accepted the ground behaviour as done enough; the walker jitters at some tile edges when landing, recorded as a known limitation with no separate bug filed. Issue #161 is closed.

## 8b. Traceability, premises and provenance

| Ticket sentence | Served by |
|---|---|
| "move the Model side of Config-Control-Model-View to Rust" | Sections 2-4, steps S2-S3 |
| "Physics and Terrain characteristics become Rust-owned models" | Sections 2 and 4, steps S2 and S6 |
| "GDScript keeps the View" | Section 3 ownership table, step S5 |
| "GDScript DAO-style classes transform data to and from Rust" | Section 5, step S4 |
| "Control goes through the editor bridge now and gRPC later" | Section 4.4, steps S3 and S7 |
| "The purpose is abstractions. One surface owns the model" | Sections 3-5 and the test table in section 8a |
| "A separate GDScript tool may be needed... The design will decide that" | Section 6: decided no, reuse `tools/import-tiles` |
| "a wiki TDD... written before any code, with the migration split into mini-steps and a persisted checklist" | This page, section 8 ledger and section 9 checkpoint protocol |
| "Godot JSON.stringify writes integer fields as 15.0... coerce integers... keep a tolerant reader" | Sections 5 and 7, steps S4-S6 |
| "No code in this ticket", "Difficulty: L" | Header status, section 1 non-goals |

Reverse view, so every plan item has an explicit ticket anchor:

| Plan item | Ticket sentence it serves |
|---|---|
| S1 Config keys | "one surface owns the model ... through one validated path" - Control validates grid and physics constants before dispatch |
| S2 Model API | "the physics proxy in crates/sstd-core/src/physics.rs" and "Physics and Terrain characteristics become Rust-owned models" |
| S3 Bridge seam | "Control goes through the editor bridge now and gRPC later" and "the bridge walk payload" |
| S4 DAO layer | "GDScript DAO-style classes transform data to and from Rust" |
| S5 Flip authority | "GDScript keeps the View" and "the GDScript step_walker in editor/scripts/world_view.gd" |
| S6 Terrain characteristics | "TerrainTypeDef.solid_mask in crates/sstd-core/src/terrain.rs" and "Physics and Terrain characteristics become Rust-owned models" |
| S7 gRPC design-to-build | "Control goes through the editor bridge now and gRPC later" - designed here, built only with a named consumer |
| S8 Verification + docs | "a wiki TDD ... with the migration split into mini-steps and a persisted checklist that a fresh session can resume from" |
| Section 6 `--emit-terrain-model` mode | "A separate GDScript tool may be needed to preprocess art into data for the Rust model. The design will decide that" |

Premises are labelled, never asserted. Every factual claim in section 2 is **MEASURED** at the `file:line` printed beside it on 2026-11-24. The numbers in steps S2 and S5 (224 columns, 0.00 px worst error, 1.00 px feet error, 62 frames) are **MEASURED** on 2026-11-23 under Godot 4.7.2 and are regression targets, not predictions. Every other number in a `Done when` row is **UNVERIFIED** until that step actually runs; a step that finds a different value records the measurement in its result block rather than editing the target silently.

Provenance is anchored on issue #149, not in this page: the wiki's reference architecture forbids git hashes in wiki documents. The planner's provenance packet for the gate records the blame of the delegated proxy comments (`world_view.gd:544-548`, 2026-11-23), the Rust authority header (`physics.rs:1-8`, 2026-11-11), the terrain mask field (`terrain.rs:180-184`, 2026-11-20), the bridge mask payload (`lib.rs:2352-2360`, 2026-10-25 and 2026-11-22), and the config grid keys (`config.rs:75-82`, 2026-07-23), plus issues #122, #125, #126, #147 and #148. **PRs: NONE EXIST** - `gh pr view 122`, `gh pr view 125` and `gh pr view 126` were run and each resolved no PullRequest (those numbers are issues, not PRs); this workflow uses issues and direct merges, so there are no PR bodies or review threads to read. **Jira/Confluence: not searched (not configured for this repo).** Related design pages are linked in the header.

## 9. Checkpoint protocol

The code repo's `docs/SESSION-CHECKPOINT.md` **CURRENT STATE / NEXT MOVE** block is the single resume point. It carries the mini-step checklist and one pointer line, `Current step: S<N> - <objective>` once code starts. It is updated after every completed mini-step with the raw evidence (exit codes, counts, paths), not only at milestones. This TDD holds the execution ledger; the checkpoint does not duplicate it. A cold-start session three weeks later resumes at the first unchecked item using only these two files plus issue #149.

## 10. Follow-ups recorded, not in scope

- `ground_y_for_column` rescans every tile per call; S2 removes it from the live path but the standalone function stays until its own ticket.
- Collision bounds (`bounds_bottom_y`), graduated fall damage, Rec.601 cleanup, Marching Squares / RDP: separate tickets.
- `test_parallax_pixels` exits 1 on null-texture guards (`Cannot call method 'get_width' on a null value.` and the matching `get_height`) on both current trunk and upstream trunk; MEASURED again on 2026-11-25 under Godot 4.7.2 with two consecutive runs that both exit 1. Unrelated to this migration and outside the canonical gate. The earlier checkpoint claim of one red then one green was retracted; see code-repo `docs/VERIFY-model-gateway-2026-11-25.md`.

## 11. Plan gate

Date: 2026-11-24. Evaluator: independent agent in its own context, same current model for every iteration. Bar: 90. Result: **PASS, 98/100 after 2 iterations** (iteration 1: 88/100, no CRITICAL, no UNCOVERED; iteration 2: 98/100). No CRITICAL or UNCOVERED item in either iteration; all four required test classes were present with named mutations. Every finding was filed as its own GitHub issue even where the plan revision fixed it, so the issue list is the durable per-finding record.

| Finding | Issue | Resolution in this plan |
|---|---|---|
| Undefined `TerrainModelDao` in the ownership diagram | #151 | Removed from the UML; section 5 defines one DAO, `ModelGateway` |
| Duplicate ledger: a second PLAN document plus the checkpoint | #152 | This section 8 is the only ledger; the checkpoint points to it |
| Eight import-tiles tests claimed with no command or date | #153 | Re-ran `cargo test -p import-tiles` -> `8 passed; 0 failed`, labelled MEASURED |
| Physics constants named without Rust file:lines | #154 | Added `physics.rs:23,26,32,35,39` |
| Provenance said PR threads were not searched while admitting `gh pr view` was run, and named no unsearched Jira/Confluence class | #155 | Reworded to "no PRs exist, the three lookups were run"; "Jira/Confluence: not searched (not configured)" |
| Plan items S1, S8 and the tool mode had no ticket anchor | #156 | Reverse-view table maps every plan item to its exact ticket sentence |
| Mutation protocol lacked a scope guard | #157 | Requires a green baseline on the unmodified tree and an unchanged test file |
| "Editor cannot save config overrides" asserted without a label | #158 | Measured the only two `set_config_value` call sites; future UI marked UNVERIFIED |
| "No editor-only art workflow" asserted without a label | #159 | Measured with `grep -rnE 'derive_solid_mask|solid_mask'` over `editor/scripts` |
| "No implementation is in flight" asserted without a label | #160 | Measured with `git status --short` in the code repo |

No item was removed from scope by the gate; each finding was a wording or labelling defect, fixed in place. Generalized lessons from this gate are in `TechnicalDesign/.rsi_memory/plan-ticket-gate.md`.
