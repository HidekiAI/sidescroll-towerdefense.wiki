# Post-mortem: Parallax and Scrolling Redesign (2026-10-09)

> **TL;DR:** Four attempts to get parallax on screen (#68, #89, #88/#98, #101) each fixed the
> previous symptom inside Godot's `Parallax2D` and found a new one. This run evaluated all four,
> then wrote [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling): one owned parallax function, the
> same in the editor and the game. Design only, no code was changed. Updated as the work
> progresses (living log), detail below.

Status: **DONE** (review loop ended 2026-10-09). Two passing versions are kept; @me picks one later (section 7).

---

## 1. Scope and rules of this run

| Item | Value |
|---|---|
| Asked by | @me, 2026-10-09 |
| Deliverable | a TDD for 2D parallax + scrolling, editor and game, based on the GDD |
| Allowed | edit GDD and TDD wiki pages |
| Not allowed | any change to the code repo (read-only) |
| Quality loop | `rsi-feedback-agent`: independent critic scores 1-100, pass at 90, 6 iterations (5 planned, 1 added by @me). Iterations 1-3: writer A, reviewer A. Iterations 4-6: writer B, reviewer B (@me switched both after iteration 3), so scores before and after the switch are not comparable |
| @me decisions | editor zooms, game stays 1:1; editor scrolls freely across the whole world with live parallax; editor bound = map + one screen; both-axis follow, teleport cut, static sun; brush edits the cell under the cursor; sun scales with editor zoom; Bevy or Fyrox game client open until step 4; game renders 1920 x 1080 logical and letterboxes; final iteration compares Godot, Bevy and Fyrox side by side with a compile-time checking row |

## 2. What was found (evaluation input)

- No game runtime renderer exists yet. The Simulator tab is the only place with real `Parallax2D`
  nodes; the Map Editor draws a static, stretched copy of the old (retired) art.
- Godot physics is not used anywhere. Collision is tile-grid data (`sub_tile_mask`) and the
  planned Rust kinematic engine ([TDD_Physics](TDD_Physics)) is not built yet.
- The code repo's plan and checkpoint docs for #101 describe an unpushed branch that no longer
  exists; the #101 steps they list are on `trunk`. Those docs were not edited (code repo is
  read-only this run), recorded here instead.
- The 240 px vertical clamp of [TDD_Parallax-Background](TDD_Parallax-Background) cannot cover the
  GDD's two-screen-tall maps (1056 px of travel per row).
- A GDD/TDD audit numbered 25 contradictions `C1`-`C25`. The ones that bear on parallax and
  scrolling are resolved or kept open, with an owner, in
  [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling) section 7. The rest (persistence format,
  transition style, screen addressing, simulator boundary) are outside this design.

## 3. Work log

| Step | What | Pages touched |
|---|---|---|
| 1 | Evidence gathered: code + ticket audit, GDD requirement extraction | none (local notes) |
| 2 | Evaluated approaches A-D and four engine options; decision: Godot 4.7 + owned parallax | new: TDD_Parallax-Scrolling.Evaluation |
| 3 | Wrote the parallax function: anchor registration, repeat copies, edge fills, zoom; worked examples for #88 and a two-row map | new: TDD_Parallax-Scrolling.Math |
| 4 | Wrote the data model: stack.json, backdrop.json binding, three-name split, validation, migration table | new: TDD_Parallax-Scrolling.Data |
| 5 | Wrote GDD traceability table and test plan (Rust U1-U9, Godot G1-G4, screenshot S1), each with its mutation | new: TDD_Parallax-Scrolling.Verification |
| 6 | Wrote the main page (decisions D1-D9, `WorldView`, camera rules, implementation order) | new: TDD_Parallax-Scrolling |
| 7 | Aligned the GDD and older TDD pages (section 4 below) | 8 existing pages |
| 8 | Iteration 1 critic: 72. @me answered its two questions: editor bound = map + one screen; both-axis follow, teleport cut and static sun confirmed. The answers matched the draft, so the same draft was not re-scored | post-mortem |
| 9 | Iteration 2: fixed broken bytes; derived placements, sun and fills from existing data; map rectangle and editor bound; zoomed tiling, input, resize, headless; traceability rows for minimap, editor and physics; tests split into wiring (headless) and pixels (renderer), plus U10-U12, G5-G7 | all five TDD pages |
| 10 | Iteration 2 critic: 78. @me answered two more questions: a brush stroke edits the cell under the cursor (both screens across a seam); the sun scales with editor zoom (optical zoom), and never moves when panning. Self-checked: the generator's sun disc has no glow ring; one flagged em dash predates this run | post-mortem |
| 11 | Iteration 3: edit-target rule; moon; sun size corrected to 130 px from the generator code; front-plane rate ceiling; per-corridor anchor; L-shaped maps; copy count at zoom 0.25 corrected; rename banner on TDD_Parallax-Depth and Home; C-number labels; new tests for snap, anchor default, cursor zoom, resize, paint mapping | all TDD pages, Home |
| 12 | @me opened the Bevy route. Added Evaluation section 4: a Bevy game client beside the Godot editor (no game renderer exists, so nothing is rewritten), compared with Godot-only and Bevy-only; decision deferred to implementation step 4. D1 and the main TL;DR updated | Evaluation, main page |
| 13 | Iteration 4 (writer B): fills defined as the edge row extended, occluding like art, with an edge-row opacity rule and a worked draw-order case; `sun.png` RGBA encoding derived from the generator's blend (alpha 217 inside 0.65 r); sky fills recomputed from the gradient ends (#8A98AC / #C4CCD2); `generator_seed` and `schema_version` migration rows; rejected stack falls back to `neutral_default`; anchor overrides clamped; editor `Overlay` layer above the front plane; D5 scoped to the Godot client; D7 of the Background page split; O2 cost and inline doc links; new tests U17-U21, G12-G15 | all five TDD pages, GDD_Art-Direction, TDD_Parallax-Background |
| 14 | Iteration 5 (final, writer B): @me decided the game renders 1920 x 1080 logical and letterboxes; written into the camera rules, Math (stretch `canvas_items` + `keep`, HiDPI) and GDD_World-Layout. Editor world rendering specified: one `ScreenGridDisplay` per screen, view-rect culling (worst case 4 / 6 / 12 / 30 screens on the zoom ladder), nearest vs mipmapped filtering, one undo entry per stroke, active screen for screen management. Cut-frame texture preload with a LATE fallback; `rem_euclid` edge noted. Engine table scored 1-5 with a legend (23 / 34 / 21 / 21) and the two revisit statements reconciled. Fills now come from the real edge-row mean (U22). U19 expectation corrected to `(960, 540)`; U4 bypasses `validate`; G11 deferred to a new step 7; G16, G17 added. Traceability table gained an ID column covering every R/P/E/X item once | all five TDD pages, GDD_World-Layout |
| 15 | Iteration 6 (@me's extra iteration, writer B): Godot 4.7, Bevy and Fyrox compared side by side. Fyrox added as O5 with official book and repo cited, version-specific claims flagged; a scored "Compile-time checking" row added for every option (GDScript 1, Godot + gdext 3, Rust engines 5); totals re-done to 24 / 37 / 26 / 26 / 26 and a per-role table (game client 17 / 13 / 13, editor 13 / 7 / 7); decision unchanged, the weighting raised as an open item for @me instead of flipped; macroquad kept as a minor row. Iteration 5 Lows and Mediums fixed: game stretch set at runtime in the shared project (G19); camera rounded to the pixel grid (U23); letterbox filter options with 1440p bar sizes, left to @me; "seven steps"; depths are 4-decimal roundings to 1e-4; U4 sweeps the editor range at every zoom; edge bleed avoided by NEAREST at zoom >= 1 with a G5 probe; migration row for the editor's in-memory `_layers` | Evaluation, Math, Data, Verification, main page, this page |
| 16 | Table fix after iteration 6 (no new critic run, @me): engine rows now score only what differs per engine (shared Rust function scored equally, editor rewrite counted once, unverified draw path `3` everywhere, compile-time `4` for Rust engines because assets and scene wiring stay runtime). Totals 30 / 25; by role 15 / 12 game client, 8 / 5 editor. Decision unchanged | Evaluation, main page |

No test was run in this run: it was design only, and the code repo was not touched.

## 4. Page changes (before vs after)

| Page | Before | After |
|---|---|---|
| TDD_Parallax-Scrolling (+ .Evaluation, .Math, .Data, .Verification) | did not exist | new main spec and four sub-pages; the Evaluation scores Godot 4.7, Bevy and Fyrox side by side (eight criteria, two roles) |
| TDD_Parallax-Background | sole spec; `Parallax2D`, 240 px clamp, `biome_backdrop_layers` | banner: which sections still apply, which are replaced; D7 split (2D-not-3D stands, the `Parallax2D` half is replaced) |
| TDD_Parallax-Depth | section 7 name clash **Open** | **Resolved**: `parallax_depth` / `draw_order` / tile `z_depth` |
| TDD_Parallax-Restack-2026-09-30 | "implementation pending" | status: `Parallax2D` contract dropped; art and 5+1 stack stand |
| GDD_World-Layout | no main-camera rule (follow was only implied by the minimap) | **Camera** bullet: 1:1, follows on both axes, stops at map edges, teleport cuts, sun still; any window renders 1920 x 1080 and letterboxes (one screen wide everywhere) |
| GDD_Art-Direction | sun only as palette text | sun and moon stay put; no hard layer edge on tall maps (a flat band of the edge colour, the haze texture may stop); link to the new TDD |
| TDD_Map-World, TDD_GM-Config | "24px for UI border" | 24 px is the overhang into the next row (matches GDD_World-Layout) |
| Home | no entry | rows for the new TDD and this post-mortem |

## 5. Critic scores per iteration

| Iteration | Critic | Score | Main deficiencies |
|---|---|---|---|
| 1 | reviewer A | 72 | section sign stored as broken bytes; post-mortem unfinished; G1 checks recorded values, not pixels; traceability gaps (minimap, editor, physics rows); editor bounds stated two ways; invented layer placements called a migration; zoom not applied to the tile period; no input/resize/HiDPI design; GDD camera rules added without an @me decision |
| 2 | reviewer A | 78 | editor editing target (which screen a stroke hits) undefined; moon named but missing; zoom 0.25 copy count misstated; TDD_Parallax-Depth body and Home still say `z_depth` / `Parallax2D`; tests missing for cursor zoom, snap, anchor default, resize; sun glow radius not in the generator; front-plane rate unbounded; per-corridor anchor and L-shaped maps; post-mortem table broken by a blank line |
| 3 | reviewer A | 82 | Hills fill can paint over the low clouds under a custom anchor; `sun.png` alpha undefined; "no visible edge" overclaims flat fills; editor extension path undefined; no fallback for a rejected stack; tests missing for follow, clamp, vertical registration, sun under zoom; HUD over the 24 px not addressed. Iterations 4-6 switch to reviewer B and writer B (@me rule), so their scores are not comparable with 1-3 |
| 4 | reviewer B | 88 | U19 expected value wrong; game window sizing unspecified (decided by @me: letterbox); editor multi-screen rendering thin (culling, filtering, undo, spinner); G11 scheduled before corridors exist; sky fill "haze averages to zero" unverified; engine table not numerically scored, two revisit statements; no mipmap or cut-frame preload failure modes; traceability without R/P/E/X IDs; U4 mutation rejected by validate |
| 5 | reviewer B | **91 (pass)** | remaining Lows and Mediums: stretch settings for game vs editor in one Godot project; pixel snap for the fractional game camera; letterbox upscale blur; step count wording; "lossless" means 4 decimals; U4 misses the editor margin range; texture edge bleed under linear filtering; no row for replacing the editor's in-memory `_layers`. @me then asked for one more iteration to add Fyrox |
| 6 | reviewer B | **90 (pass)** | engine table not fully even-handed: rows that score the shared Rust function or the unverified Godot draw path as a Godot advantage, editor rewrite counted three times; "compile-time 5" overclaims for Bevy/Fyrox (asset and scene wiring stay runtime); U23 and G19 not assigned to a step; unsupported "at most 9 screens"; small fixture and ordering gaps. @me had already accepted iteration 5 (91) |

## 6. Still open

| Item | Owner | Where |
|---|---|---|
| Does `draw_texture_rect(tile = true)` repeat in the item's local space under `draw_set_transform`? Decides whether one call per layer suffices at zoom < 1 | spike G5 | Math section 7 |
| Do the Blueprint 2A Top UI / Command UI bars overlay the 1080 view or shrink it (C1, HUD half) | @me | GDD_Combat-Mechanics; main page section 7 |
| Bevy sprite tiling API in the pinned version (role of `draw_texture_rect(tile = true)`) | spike, before implementation step 4 | Evaluation section 4 |
| Village hub palette row, though the village is isometric | @me | GDD_Art-Direction |
| Do N/S corridors scroll horizontally or vertically | @me | GDD_World-Layout |
| Split screen for local co-op | @me | GDD_Gameplay.Multiplayer |
| Minimap window size and vertical follow target | minimap TDD | GDD_World-Layout |
| Zoom RPC for gRPC `CameraService` | follow-up | TDD_Agent-Action-Architecture |
| Corridors in the world archive (needed before per-corridor stacks, teleport preload and G11; implementation step 7) | TDD_World-Archive work | TDD_Parallax-Scrolling section 6, Data section 3 |
| Code-repo docs described a branch that no longer exists: `docs/SESSION-CHECKPOINT.md` retargeted to #104-#110 on 2026-10-10; `docs/PLAN-2026-10-06-subviewport-backdrop.md` kept deliberately as the superseded record | checkpoint done; plan kept on purpose | code repo |
| Stale grid sizes (30 x 16, 20 x 15, 64 px) on other wiki pages | cleanup | TDD_Map-Hierarchy, TDD_Map-World, Terminology, Sub-Tile |
| Commit hashes in older wiki pages, against the no-hash rule (found by the critic) | cleanup | Engineering-Audit, TDD_Def-Overrides, TODO |
| Follow-up tickets for the seven implementation steps (TDD_Parallax-Scrolling section 6) | **filed 2026-10-10 as #104-#110** (epic #68; step 4 supersedes #101) | issue tracker |
| Weight of compile-time checking in the engine choice: Godot 3 vs Bevy / Fyrox 4; totals 30 vs 25 after the table fix. If weighed as a gate the step-4 game client goes Rust | @me | Evaluation section 3; main page section 7 |
| Letterbox scale filter at non-integer scales (`LINEAR` assumed) | @me | Math section 7 |
| Fyrox texture wrap, FyroxEd tile-painting plugin, 2D camera API in the pinned release | spike, before step 4 | Evaluation section 4 |

## 7. Which version to keep (@me decides later)

Both passed. `master` carries version B; version A stays retrievable from its git tag.

| Version | Score | Tag | Differs by |
|---|---|---|---|
| A: iteration 5 | 91 (reviewer B) | `rsi/iter5-score91` | Godot and Bevy compared; no Fyrox; no compile-time row |
| B: iteration 6 + table fix | 90 before the fix (reviewer B); the fix was not re-scored | `rsi/iter6-score90`, then this branch head | adds Fyrox side by side with Godot and Bevy, a scored "compile-time checking and unit tests" row (@me: native Rust catches bugs at compile time and is unit-testable), runtime game stretch, camera pixel snap, editor `_layers` migration, more tests |

To restore A: `git checkout rsi/iter5-score91 -- TechnicalDesign GameDesign Home.md`, then
commit on a new branch and merge it.
