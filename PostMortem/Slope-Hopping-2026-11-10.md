# Post-Mortem: Avatar Slope Hopping Bug

> **Issue**: Avatar walks up green 30° slope as a series of stair-like hops instead of smooth climb; collision table mismatch with drawn ramp, resulting in 30 vertical discontinuities over 90 walking frames (3 discrete 32px jumps).
>
> **GitHub issue**: [#124](https://github.com/HidekiAI/sidescroll-towerdefense/issues/124) — avatar hops one tile per column on 30° slope instead of climbing smoothly
>
> **Status**: Post-mortem complete; first fix merged (`47716b9`) and issue #124 closed as an accepted improvement. Path A landed later through #126 (see the 2026-11-23 living log): the walk is smooth, while the slope art's own seams remain as authored.

> **Impact**: The UI feels wrong; player expects a continuous ramp but gets a stop-start motion that breaks immersion and may obscure subtle gameplay mechanics (e.g., timing-dependent edges).

> **Why this matters**: Repetitions breed frustration; the slope is a visual cue of terrain elevation. A mismatch between physics and visual suggests underlying design ambiguity, possibly spreading elsewhere.

## 1. The Issues / Mistakes / Ambiguities That Started It

### 1.1 Tile-Bound Collision vs. Pixel-Bound Visual — Data Representation Mismatch

The ground collision table (`build_ground_column_table`) stores a **discrete surface per world column** (smallest walkable tile row × 32 px). This is a **tile-bound** representation: one surface Y per column index.

The ground layer drawing (`world_view_ground.gd`) computes **surface Y as a continuous function of X** along a 4:7 diagonal. This is a **pixel-bound** representation: surface Y at any exact pixel position.

The two are mutually exclusive: the tile-bound table says "step up one tile at a time per column," the pixel-bound draw says "follow a smooth line."

**Root cause**: The design chose a tile-bound collision representation (constant-time `world_col -> ground_y` lookup) without accounting that slopes require pixel-bound continuity. **This is NOT caused by the Rust/Godot hybrid** — the tile-bound model exists identically on both sides (Godot `step_walker` in `world_view.gd` and Rust `step_walker` in `crates/sstd-core/src/physics.rs`), so removing the hybrid would not fix it. The data representation flaw is duplicated, not introduced by integration.

**Why the avatar hops**: `step_walker` queries the tile-bound table by `world_col = floor(pos_x / tile_w)`, gets a discrete row (e.g., row 30 = 960px), and snaps feet to it in one frame. The visual at that same `pos_x` is already at the interpolated height (e.g., 946.29px). The mismatch is exactly the tile-bound vs. pixel-bound representation gap.

**Where the ambiguity was**: The `step_walker` code in `editor/scripts/world_view.gd` and the Rust kinematic bridge both implemented the same plateau-snap logic:

```rust
// Pseudocode from step_walker
if move_x != 0 and next_state["grounded"] and not ground_y_by_col.has(world_col):
    // Refuse the step instead by staying on the previous pixel
    next_pos_x = previous pos_x
```

Later, the ground-up stepping branch:

```rust
if landed:               // ground_y < feet_was_y && move_x != 0
    feet_now_y = ground_y
    next_vel_y = 0.0
```

Thus, every column boundary that changes the walkable row becomes a hop.

#### Two Fix Paths (the design fork)

The fix is a **representation change**, not a physics tweak. Two paths were considered:

**Path A — Make the collision fine-grained to pixels.**
Replace the per-column hash table with a function `ground_y(pos_x: f64) -> f64` that evaluates the surface at the exact pixel position. On a slope, interpolate between the run's left and right surface heights; on flat ground, return the constant row height. `step_walker` calls it with the walker's actual `pos_x`, so the feet land on the exact pixel-bound surface and never snap to a column plateau.

- **Pros**: collision matches the visual at every pixel; no visual drift anywhere.
- **Cons**: lookup is no longer O(1) hash — it becomes O(1) arithmetic per frame (a few f64 ops, still cheap), but the slope run must be located first (binary search over runs, or a precomputed run table).
- **Where it fits**: any surface that is not flat — slopes, ramps, curved terrain.

**Path B — Keep tile-bound collision, but tie each collision tile to a function that tells the object how to react on top of it.**
Leave the per-column table as-is for flat ground (constant-time lookup), but attach a **surface function** to each slope tile: `surface_y_at(pos_x: f64) -> f64`. The walker queries the function when standing on a slope tile, and falls back to the plateau table on flat tiles.

- **Pros**: flat ground stays O(1); slopes get pixel-bound continuity only where needed.
- **Cons**: two code paths in `step_walker` (function vs. table); the walker must know which path to take based on the tile under it; a tile that is partly slope and partly flat needs a boundary rule.
- **Where it fits**: worlds where most terrain is flat and slopes are rare.

**Recommendation**: Path A. The cost is a few extra f64 ops per frame against a 60 Hz physics loop, and the benefit is that collision and visual agree everywhere — which is the whole point of having a collision surface. Path B's dual-path complexity is a maintenance hazard that buys back a micro-optimization the plateau model never needed (the plateau model's real cost was the hopping, not the lookup speed).

**Decision recorded**: Path A adopted. The collision surface becomes a pixel-bound function evaluated at the walker's exact `pos_x`, matching the drawn ramp at every pixel.

### 1.2 Visualization vs. Validation Mismatch

The acceptance tests (`test_walker_step.gd`) covered:

- `hill_climb`: stepping up onto a higher surface with no fall damage
- `blocked_by_wall`: refusing a column with no walkable surface
- `deterministic`: same inputs → same output

They **did not** test that the visual slope drawing matched the collision surface; they only verified that the walker could land on higher ground and stay there.

**Where the ambiguity was**: No test measured "feet y == drawn surface y at each column on slope"; the visual draw was only visual, not validated.

### 1.3 4:7 Slope as an Undivided Set

The slope is authored as an **indivisible set** across seven columns, using integer steps:

```gdscript
// from inject_simulator_hills
var y: int = ground_row - int(4 * i / 7)
```

`ground_row` is a constant (row 31). The formula yields row deltas of [0,0,1,1,2,2,3] over columns 0–6, a 4:7 ratio.

**Why this was wrong**: It assumes the collision surface can be a single piecewise linear function while the per-column table is discrete. You cannot have both a 4:7 visual ramp and a per-column surface that advances in steps.

**Where the ambiguity was**: The design never specified whether "slope" means a visual ramp, a collision surface, or both. The code chose the former for drawing, the latter for physics.

### 1.4 Missing Contract Between Drawing and Collision

There is no documented contract that "for every column in the slope, the drawn surface must equal the collision surface." The unit tests only test walker behavior, not visual correctness.

**Where the ambiguity was**: No test ensures that `world_view_ground.gd`'s draw matches `world_view.gd`'s collision table at each column. The slope test (`test_slope_set.gd`) only validates injection, rows, and a no-op re-injection.

### 1.5 Design Decision Without Explicit Trade-off

The decision to keep the per-column table for fast physics (constant time per frame) came with a cost: visual fidelity of slopes. There was **no explicit statement** that "collision table may not match visual ramp on slopes." The trade-off was implicit.

**Where the ambiguity was**: The documentation never listed "slopes cannot be smooth because ground table is per-column" as a requirement; it just happened.

### 1.6 Debugging Focus on Logic Rather Than Visual

When the avatar hopped, debugging focused on "Why is the walker snapping up?" (the logic) rather than "Why does the ground look like a stair?" (the visual). This led to fixing the logic (wall-block) but not reconciling it with the draw.

**Where the ambiguity was**: No design doc defined which layer (visual or physics) has priority when they differ, or if both must agree.

## 2. How It Was Resolved (and Lessons Learned)

### 2.1 Resolution Strategy: Match Collision to Visual (Smooth Ramp)

**Decision**: The collision surface must be a smooth 4:7 ramp. The target is to replace the per-column plateau table with a **continuous function**: `ground_y(pos_x) = surface_left + fraction × (surface_right - surface_left)`, where `surface_left` and `surface_right` are the ends of the slope run. The first shipped change only approximates this, as the measured result below shows.

**Changes actually shipped in `47716b9`**:
- `step_walker` in `editor/scripts/world_view.gd` interpolates between the current column's table Y and the next column's table Y over the column width.
- `build_ground_column_table` is unchanged; it still returns one step Y per column.
- No validation that collision equals the drawn surface at every column was added. The guard asserts only that the largest single-frame rise stays under 16 px and that the walker reaches the top.

**Result**: The single-frame rise dropped from 32 px to 3.33 px, but the climb still bursts: about 10 frames of rise, then about 9 frames flat, repeating. Feet Y still deviates from the drawn 4:7 ramp by +9.14 to +36.57 px at the slope column centres. The full Path A (a continuous `ground_y(pos_x)` across the whole run) landed later as #126; see the 2026-11-23 living log.

**Two Fix Paths (the design fork)**

The fix is a **representation change**, not a physics tweak. Two paths were considered:

**Path A — Make the collision fine-grained to pixels.**
Replace the per-column hash table with a function `ground_y(pos_x: f64) -> f64` that evaluates the surface at the exact pixel position. On a slope, interpolate between the run's left and right surface heights; on flat ground, return the constant row height. `step_walker` calls it with the walker's actual `pos_x`, so the feet land on the exact pixel-bound surface and never snap to a column plateau.

- **Pros**: collision matches the visual at every pixel; no visual drift anywhere.
- **Cons**: lookup is no longer O(1) hash — it becomes O(1) arithmetic per frame (a few f64 ops, still cheap), but the slope run must be located first (binary search over runs, or a precomputed run table).
- **Where it fits**: any surface that is not flat — slopes, ramps, curved terrain.

**Path B — Keep tile-bound collision, but tie each collision tile to a function that tells the object how to react on top of it.**
Leave the per-column table as-is for flat ground (constant-time lookup), but attach a **surface function** to each slope tile: `surface_y_at(pos_x: f64) -> f64`. The walker queries the function when standing on a slope tile, and falls back to the plateau table on flat tiles.

- **Pros**: flat ground stays O(1); slopes get pixel-bound continuity only where needed.
- **Cons**: two code paths in `step_walker` (function vs. table); the walker must know which path to take based on the tile under it; a tile that is partly slope and partly flat needs a boundary rule.
- **Where it fits**: worlds where most terrain is flat and slopes are rare.

**Recommendation**: Path A. The cost is a few extra f64 ops per frame against a 60 Hz physics loop, and the benefit is that collision and visual agree everywhere — which is the whole point of having a collision surface. Path B's dual-path complexity is a maintenance hazard that buys back a micro-optimization the plateau model never needed (the plateau model's real cost was the hopping, not the lookup speed).

**Decision recorded**: Path A adopted. The collision surface becomes a pixel-bound function evaluated at the walker's exact `pos_x`, matching the drawn ramp at every pixel.

### 2.2 Design Lessons Learned

#### Lesson 1: Visual-Fidelity Must Be Explicitly Validated
Visual correctness is not self-evident. Tests must assert that the drawn geometry matches the collision geometry at every pixel, not just that the object can land on it.

#### Lesson 2: Discrete Abstractions Have Hidden Costs
Optimizing for constant-time lookups (`world_col -> ground_y`) by using a hash table results in visual artifacts that cannot be reconciled with a continuous reality. Either the design accepts that slopes are stair-stepped, or it abandons the per-column table.

#### Lesson 3: Trade-offs Must Be Documented
When choosing one aspect (fast physics) over another (smooth visuals), document the trade-off in the design doc: "The ground table uses a per-column discrete surface; slopes will appear as stairs unless a smooth interpolation is applied." That makes the decision explicit and forces anyone revisiting the code to decide whether to keep it or change it.

#### Lesson 4: Contract Enforcement Prevents Drift
If design changes (e.g., moving from per-column plateau to smooth ramp), have a test that enforces the contract (collision == drawn). Without such a test, teams can drift unintentionally.

#### Lesson 5: Design Verification Requires Multi-Layer Testing
A working slope requires:
- **Physics test**: avatar can step up without falling
- **Visual test**: drawn ramp matches collision surface
- **Integration test**: walking right across the slope produces smooth motion

Skipping any layer hides defects.

### 2.3 Future Guardrails

- **Code**: Test that `foot_y == drawn_surface_y` for every column on every slope
- **Design**: State "collision surface must match drawn surface" in the slope contract
- **Documentation**: Add "slope rendering vs. physics" to the TDD_GM-Config or TDD_Simulator-Ground-Walk
- **Testing**: Every future slope design includes visual fidelity assertions

## 3. Artifacts Produced

### 3.1 Measured Evidence
- Collision vs drawn table (see bug-slope-report.md section 5)
- 30 vertical discontinuities over 90 frames, three discrete 32px jumps
- Per-column plateau mismatch with 4:7 diagonal ramp

### 3.2 Design Documents
- Updated: `TDD_Simulator-Ground-Walk` (slope contract, visual fidelity requirement)
- Updated: `TDD_Parallax-Scrolling` (if slope changes affect parallax)
- Added: `PostMortem/Slope-Hopping-2026-11-10.md` (this page)

### 3.3 Code Changes
- Modified: `editor/scripts/world_view.gd` `step_walker` to interpolate between adjacent column table Y values.
- Not modified: `build_ground_column_table`; it still returns one step Y per column.
- Not added: a full feet-y == drawn-surface validation. The guard checks the largest single-frame rise, not per-column equality.

### 3.4 Tests
- Updated: `test_walker_step.gd` guard `hill_climb` (still passes).
- Added: `slope_feet_y_matches_drawn_surface`; it asserts the largest single-frame rise stays under 16 px and the walker reaches the top.
- Probe result: largest single-frame rise 3.33 px; the climb still bursts and feet Y still deviates from the drawn ramp.

## 4. Epilogue

**What we learned**: A design can be internally consistent (walker snaps up, drawn ramp exists) while being globally inconsistent (visual vs. physics). The mismatch existed because the design never required agreement between the two.

**How to avoid this**: Explicitly state visual-fidelity requirements, document trade-offs, and test the contract between drawing and collision.

**Next steps**: The first fix is merged but the slope still hops; the full Path A remains. Future slope designs must meet the same visual-fidelity contract.

---

## 5. Living Log (post-mortem as a living document)

Each dated entry below records new discoveries made during or after the original post-mortem;
they are appended even when no separate GitHub issue exists, so learning history is never lost.

### 2026-11-10 — Living log entry: the data-representation framing is added

- **Discovery**: The failure is not merely "collision vs visual mismatch"; it is a **tile-bound
  collision representation** (one surface per column) versus a **pixel-bound visual**
  (continuous function of X). The two were never reconciled.
- **Implication**: The fix is a representation change, not a physics tweak. Two fix paths were
  considered: Path A (make collision pixel-bound, recommended) and Path B (tile-bound + per-tile
  surface function, rejected for dual-path complexity). Path A adopted.
- **Reference**: GitHub issue #124 links back here.

### 2026-11-10 — Living log entry: the GitHub issue is now linked

- **Discovery**: The originating bug was filed as
  [#124 — avatar hops one tile per column on 30° slope instead of climbing smoothly](https://github.com/HidekiAI/sidescroll-towerdefense/issues/124).
- **Implication**: The post-mortem must always start with its originating issue; the issue is
  now the canonical ticket, and the post-mortem is the learning record on top of it.

### 2026-11-11 — Living log entry: the first fix is partial, not a full Path A

- **Fact**: commit `47716b9` is merged to `trunk`. It interpolates between the current column's
  table Y and the next column's table Y over one column width.
- **Measured**: the largest single-frame rise dropped from 32 px to 3.33 px. The climb still
  bursts: about 10 frames of 3.33 px rise, then about 9 frames flat, repeating across the
  seven-column slope set. Feet Y vs the drawn 4:7 ramp at column centres is +9.14, +27.43,
  +13.71, +32.00, +18.29, +36.57, +22.86 px for local columns 0-6.
- **Why**: `build_ground_column_table` still stores one step Y per column. The interpolation
  only spans a column where the next column's row differs; where the next column has the same
  row, it is flat. The drawn ramp is one 4:7 line across the whole run, not a sequence of
  per-column lines.
- **Implication**: the literal acceptance line "feet Y equals the drawn surface at every slope
  column" is still unmet. Issue #124 was closed by @me on 2026-11-11 as an accepted improvement,
  not as a full fix. The full Path A (a continuous `ground_y(pos_x)` across the whole run) is the
  remaining work; it needs its own plan.

### 2026-11-11 — Living log entry: @me flags `physics.rs` as illegible

- **Fact**: @me reviewed `crates/sstd-core/src/physics.rs` on 2026-11-11 and called it
  illegible. The file was created 2026-10-25 in `9c4d897` (#122 groundwork), before the naming
  rules were applied.
- **Naming violations**: `t` (lines 45, 66, 103), closure `e` (line 50), `mx` (line 93), `wx`
  (line 104), `first` (line 102), `Some(b)` (line 70), test `out` (line 249).
- **Structural issues**: `ground_profile_px` is a no-op returning `Vec::new()` and is unused;
  `ground_y_for_column` rescans every tile per call; `step_walker` duplicates the GDScript
  walker without the slope interpolation. The Rust model is not the live movement path (the
  bridge `walk_step` response is ignored).
- **Implication**: any full Path A that syncs the Rust model must first clean this file or
  replace it with a profile-based implementation. A separate cleanup issue is the recommended
  scope.

### 2026-11-12 — Living log entry: the legibility pass landed (#125), and the model it exposed

- **Fact**: the cleanup the previous entry recommended was filed as issue #125 and merged to
  `trunk` on 2026-11-12, then closed. `crates/sstd-core/src/physics.rs` now carries named
  constants (`DEFAULT_FRAME_SECONDS`, `FALL_DAMAGE_THRESHOLD_PX`, `FALL_DAMAGE_POINTS`), three
  helpers (`world_bounds_px`, `world_tile_col_at`, `fall_damage_points`) and a private
  `GroundContact` that carries one frame's ground test, so the body holds no mutable
  temporaries. The dead `ground_profile_px` is gone. Public type and field names are unchanged
  because they are the `walk_step` wire contract.
- **Evidence, not assertion**: `cargo test -p sstd-core` went from 142 to 147 tests (five added:
  fall damage past the safe drop, no damage within it, a flat-floor walk, a step up onto higher
  ground, an airborne step up onto a ledge). Seven mutants were run; M1-M5 and M7 each turn
  exactly one test red, M6 (step up disabled) turns both step-up tests red. Behaviour is
  unchanged from before the pass.
- **Two wrong assumptions found by review, both worth keeping**: (1) a `fall_start_y` match arm
  was removed on the reasoning that only a non-landing frame reads it, but the damage test reads
  it BEFORE the landing rewrites it, so an airborne walker drifting into a higher column's face
  was charged for a fall it was still in; (2) an early "six mutants, exactly one test each" claim
  was false because two mutants killed the same test and one killed none. Both were caught by an
  independent review of the diff, not by the suite going green.
- **What the pass exposed for the next ticket**: the module treats `pos_y` as "the feet", but the
  live editor writes it to the avatar's `Node2D` origin, which sits mid-torso (head top 9 px
  above, art centre 2 px above, drawn feet 5 px below). Collision must therefore key off explicit
  bounds, not the pixel art. Separately, fall damage is a flat 1 HP past 32 px, while
  `TDD_Physics` already specifies `fall_damage_per_tile` (10 HP per tile of free fall) and
  `fall_damage_min_tiles` (3 tiles), so the code diverges from the documented design. Both are
  recorded in the code repo's `AGENTS.md` and neither is started.
- **Implication**: the legibility objection is settled, so the remaining #124 decision (accept
  the partial slope fix, or plan the continuous `ground_y(pos_x)`) is no longer blocked on
  anyone being able to read the Rust walker.
- **Decision taken the same day**: @me accepted the partial fix **"for now"**. #124 stays closed,
  and accepting it means the hop is tolerated, not that the slope is correct: the climb still
  stalls and the collision surface still misses the drawn 4:7 ramp by 9 to 37 px at column
  centres.
- **Next step**: make the slope a real slope. That is issue #126, a run-based ground profile
  (a contiguous slope run is one line instead of seven plateaus) read by both steppers, with
  #124's unmet criterion 3 as its acceptance line: feet Y equals the drawn surface at every
  column, to within 1 px. It is a representation change, so it gets a plan before any code.

### 2026-11-14 - the collision surface becomes the tile alpha, and the slope art is measured for the first time

- **What changed the direction**: @me chose the alpha model over the per-run `Flat`/`Ramp`
  profile. Alpha `0x00` is air and any other alpha value is collision, so the pixel art SEEDS the
  collider instead of collision being derived from tile rows. The per-pixel mask is authored data
  seeded from that alpha, so the Collision Map view planned in
  [TDD_Collision-Map-Tooling](TDD_Collision-Map-Tooling) (issue #63) can correct a mask without
  re-cutting the art. What does not survive is the tile-ROW build rule, because a row is 32 px
  coarse while the art's edge is a 32-step diagonal: that mismatch is what let the drawn line and
  the collision line disagree.
- **What survives**: the whole ground-contact model except its build rule. Contact is still the
  bounds' bottom face, per-tick resolution is still one fixed order of arithmetic, and
  `vy = slope x vx` while grounded still makes a climb pixel-by-pixel. The `GroundSegment`
  enumeration (`Flat` / `Ramp` / `Air` / `Riser`) does not survive: at pixel resolution the profile
  is one value per world pixel column, so `Flat` and `Ramp` need no representation and a `Riser` is
  just a large step between adjacent values.
- **First measurement of the slope art, ever**: the tiles had never been rendered, because
  `world_view_ground.gd` skips every `slope_up_*` tile and draws one polygon per run. Reading their
  alpha with ImageMagick:
  - `slope_up_0` is a fully opaque 32x32 block with no alpha channel at all, so it is a solid tile
    rather than a ramp piece.
  - `slope_up_1..6` do use `0x00000000` for air, and all seven tiles are FILLED below their first
    solid pixel, which is the invariant the alpha model needs.
  - Placed as `inject_simulator_hills` places them (rows 31,31,30,30,29,29,28), the seven column
    surfaces are 992, 1005, 987, 969, 950, 932, 914: a 13 px DROP at the first seam, then steps of
    5, 0, 10, 1 and 14 px. The run ends at 896 while the next `dirt` column is 992, the 96 px cliff
    already recorded for the right edge.
  - So the art is a ragged staircase, not the 4:7 line. The polygon was hiding it. @me keeps the
    art as-is (the near-30-degree green set), which means the avatar will now walk those seams.
- **A documentation claim was false, not just stale**: `TDD_Simulator-Ground-Walk` section 7
  asserted an "adjacency guarantee" (a set abuts flat ground at both edges) that only holds at the
  left edge. Corrected in place, with the measurement.
- **Why this is a revision and not a reversal**: `TDD_Physics` already stated the invariant that
  collision and drawing are the same data. The polygon build rule was the one part that broke it,
  because it derived collision from tile ROWS while drawing a line. Reading the alpha is that
  invariant taken literally.
- **A tool decision recorded alongside**: the collision mask is stored as a per-pixel bitmap in the
  tile-set manifest, seeded from the alpha at import and painted by the Collision Map view, which
  supersedes the 4-bit `sub_tile_mask` quadrant grid as the resolution the paint tooling targets.
  Four bits gives two steps across a tile's width, which cannot express a 32-row slope edge. The
  quadrant field stays in the schema; nothing is deleted.
- **Bookkeeping**: the plan `docs/PLAN-2026-11-12-ground-profile.md` (iteration 4, never committed)
  is superseded and is rewritten against the alpha model before any code, then re-gated.

### 2026-11-23 — #126 landed: the walk is smooth, the art is still a staircase

- **Resolution:** `solid_mask` is seeded at import from the slope PNGs and stored on the terrain types; the live GDScript walker samples a per-world-pixel-column profile, and the ground layer draws the same PNGs instead of a polygon. The 4:7 polygon is gone.
- **Measured (Godot 4.7.2):** the PNG sweep matches the profile at all 224 columns with 0.00 px worst error; seams/centres 0.00 px; the 13 px notch at world column 61 is present; feet track the art within 1 px over 62 frames; the largest single-frame rise is 14.7 px. @me tested the controls interactively and accepted the result: the collision tiles are still visibly stepped, but the movement slides smoothly across them.
- **A decode trap worth keeping:** deriving the oracle from the imported texture kept green RGB under fully transparent pixels and moved the apparent top edge six rows up (hand pins off 6 px, notch 7 px, frame rise 20.7 px). The oracle must read the raw PNG file with `Image.new().load(path)`; the texture path is not equivalent. Filed as issue #148 (fixed).
- **A stale count in an unrelated suite:** #126 added seven terrain types, so the framework count in `test_override_merge.gd` moved from 7 to 14; the suite is green again with a named constant. Filed as issue #147 (fixed).
- **Still out of scope:** the art's own seams, including the 96 px right-edge cliff, are preserved rather than smoothed. Collision bounds, graduated fall damage, the Rec.601 cleanup and Marching Squares/RDP remain separate tickets.

### How to add a future living-log entry

1. Record the new discovery, date, and evidence.
2. Append it under this living log — do not rewrite history.
3. If the discovery creates a new actionable bug, file the GitHub issue and link it here too; if
   not, the living log entry alone is enough to preserve the learning.