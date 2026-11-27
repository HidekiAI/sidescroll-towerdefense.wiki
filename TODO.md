# TODO

Open items tracked as [GitHub Issues](https://github.com/HidekiAI/sidescroll-towerdefense/issues).

This file tracks completed work only — active items live in Issues.

---

## This Session (2026-07-23)

| # | Item | Status | Doc |
|---|---|---|---|
| TS1 | Field naming audit: tile_x→world_x/local_tile_x, range→radius_tiles, etc. across 8 TDD files | `done` | [Terminology](Terminology) |
| TS2 | Fixed column ruler alignment in 3-way fork ASCII diagrams | `done` | TDD_Map-World |
| TS3 | Removed orphaned code fence trapping Screen Stitching heading | `done` | TDD_Map-World |
| TS4 | Added tile_class discriminator (standard/destructible) with CHECK constraint | `done` | TDD_Map-World |
| TS5 | Added Coordinate Service section (5 RPCs) | `done` | TDD_Map-World |
| TS6 | Edgeway tiles clarification (regular tiles, not portals) | `done` | TDD_Map-World |
| TS7 | Written full Scenario Builder (was placeholder): scenario_defs, wave_defs, completion requirements, stage progression, reward tables, unlock chaining | `done` | TDD_Scenario-Builder |
| TS8 | Created Terminology glossary at wiki root (global, spans GDD+TDD) | `done` | [Terminology](Terminology) |
| TS9 | GDD audit pass: fixed ambiguous "stage" → "scenario"/"gameplay", "path" → "corridor" across 5 GDD files | `done` | GDD_Executive-Summary, GDD_Defense-Mechanics, GDD_Game-Loop, GDD_World-Layout, GDD_Gameplay.Multiplayer |
| TS10 | ExP System reconciliation: reward table reference, stage multiplier, cleaned GM Config keys | `done` | TDD_ExP-System |
| TS11 | Moved Terminology from TechnicalDesign/ to wiki root | `done` | Home, Terminology |
| TS12 | Home page restructuring: Terminology as top-level global link, Scenario Builder no longer placeholder | `done` | Home |
| TS13 | Added Section column to Terminology tables pointing to dedicated doc headings | `done` | Terminology |
| TS14 | Created standalone TDD_Tiles page: grid, schema, terrain/surface/hazard/zone types, coordinates, constraints, spatial queries | `done` | TDD_Tiles |
| TS15 | Created GDD_Gemama-Enchant: Walk-By Enchantment aura mechanic, apprentice domain | `done` | GDD_Gemama-Enchant |
| TS16 | Created GDD_Apprentice-Repair: repair formula (linear/log), config keys, TypeScript script deferral (Phase 5+) | `done` | GDD_Apprentice-Repair |
| TS17 | Created TDD_Repair-System: Rust API, edge cases, populate_002 template | `done` | TDD_Repair-System |
| TS18 | Created TDD_gRPC-Architecture: three-context gRPC (Editor/Simulator/Game), CCMV constraint | `done` | TDD_gRPC-Architecture |
| TS19 | Created TDD_Tile-Art: PNG storage, PixelCanvas, 3×3 tiled preview, hybrid workflow, 64×64→32×32 migration | `done` | TDD_Tile-Art |
| TS20 | Updated tile grid defaults: 30×16→60×33, tile 64×64→32×32 across TDD_Tiles, TDD_Map-World, TDD_GM-Config | `done` | TDD_Tiles, TDD_Map-World, TDD_GM-Config |
| TS21 | Added Config Population Versioning rules to TDD_Schema-Versioning | `done` | TDD_Schema-Versioning |
| TS22 | Documented mouse_filter=IGNORE fix in entity/scene editors | `done` | editor/scenes/*.tscn |
| TS23 | Home page restructuring: added Gemama Enchant, Apprentice Repair, Repair System, gRPC Architecture, Tile Art Pipeline | `done` | Home |

## This Session (2026-08-08)

| # | Item | Status | Doc |
|---|---|---|---|
| TS24 | Canon lock (#39): village NPCs never walk the field (no organic in corridor); 冒険者 = sole organic field exception with bot retinue; Gemama enchant-drone proxy (she stays in forge); "Apprentice" rephrased → support bots/drones across GDD+TDD prose & identifiers (`repairBotCount`, `repair_bot_count`); renamed Apprentice Repair -> Repair-Bots | `done` | GDD_Gemama-Enchant, GDD_Repair-Bots, GDD_Gameplay.Bots-Drones, GDD_Gameplay.Towers, TDD_Training-Center, TDD_Repair-System, Home |

## This Session (2026-08-09)

| # | Item | Status | Doc |
|---|---|---|---|
| TS25 | Service Contract & EditorState planning (#40): EditorService + ConfigService contract (from bridge API), shared `Arc<RwLock<EditorState>>` model, truth-ownership question, CCMV, 4-phase rollout, strawman proto envelope | `done` | TDD_Service-Contract-And-EditorState |
| TS26 | World Archive (#43): saved world is a self-contained `.zip` (manifest.json + screens/{id}.json + tiles/*.png world-shared bank + optional entity_overrides); world.json becomes a pointer; embedded_tiles removed; terrain override semantics (canonical + stamp_* allowlist); WorldArchive codec, whole-world save/load in both editors; regression suite (round-trip, shared-tile-once, reopen-not-blank) green | `done` | TDD_Saved-World, `schemas/world.schema.json`, repo `docs/TDD_World-Archive.md` |

## This Session (2026-08-17)

| # | Item | Status | Doc |
|---|---|---|---|
| TS27 | Simulator-tab-is-pure-gRPC design decision (from #51 bridge boundary): sim state/stepping stays Rust-only behind Simulator gRPC (50052), shared by editor tab + batch/AI/CI; Godot tab is a thin client via a hop (tonic client in sstd-editor-bridge, or JSON/unix-socket face on sstd-headless) since Godot HTTPClient cannot do gRPC/HTTP2; placeholder TDD page authored | `done` | TDD_Simulator-Service-Contract, Home |
| TS28 | Prune optimization #51 batch: native A3 + finalize in bridge, int-truncation fix, real-catalog full plan 6792 ms; follow-ups filed as #52/#53; checkpoint + wiki TDD v6 | `done` | TDD_Tile-Deduplication, docs/SESSION-CHECKPOINT.md |

## This Session (2026-08-18)

| # | Item | Status | Doc |
|---|---|---|---|
| TS29 | #55 config-backed defaults shipped: main.gd seeds `defaults.*` keys via bridge, map/placement dialog defaults read config; fake_bridge + `_test_config_defaults_seed` | `done` (commit ref on issue #55) | TDD_World-Editor, issue #55 |
| TS30 | #52 native `flip_of_variants` int-truncation parity (i32 best_diff, `d as i32`) — [tol,tol+1) window unreachable, defense-in-depth port; bridge 16/16, cargo 103/103 | `done` (commit ref on issue #52) | TDD_Tile-Deduplication v7, issue #52 |
| TS31 | #53 v8 native scan front-end: `scan_signatures`/`scan_projections` (f64), `_prune_bytes`, `_exact_matches_bridge_stream`, a3/finalize reuse; real catalog full plan 6507→4551 ms, dup_keys=982; cargo 105/105 | `done` (commit ref on issue #53) | TDD_Tile-Deduplication v8, issue #53 |
| TS32 | #54 M1 user:// relocation implemented + suite green (config DB `user://data/config`, tiles `user://data/tiles`, world pointer `user://data/world.json`); persistence matrix documented; M2 packaging/CI deferred | `in-flight` (pending commit) | TDD_World-Editor, issue #54 |
| TS33 | E2E harness issue #56 created (Playwright, browserless-by-construction, blocked on #40) | `tracked` | issue #56 |
| TS34 | CLI data-dir override feature request #57 created (deferred) | `tracked` | issue #57 |
| TS35 | EditorRemote future consideration (embedded EditorService gRPC in editor process for GUI-feature E2E) documented + deferred issue #58 | `tracked` (wiki commit ref on issue #58) | TDD_gRPC-Architecture, issue #58 |
| TS36 | #54 M1 user:// relocation shipped: config DB `user://data/config`, tiles `user://data/tiles`, world pointer `user://data/world.json`; `_test_user_data_relocation` + `_wipe_tile_artifact`; persistence matrix | `done` (commit ref on issue #54; M2 deferred) | TDD_World-Editor, issue #54 |
| TS37 | #59 native bulk canonical-coarse: `scan_canonical_coarse` + canonical_coarse_impl; a3_discover 1671→873 ms, dup_keys consistent; cargo 107 pass; GDScript parity 0 mismatches | `done` (commit ref on issue #59) | TDD_Tile-Deduplication (next entry), issue #59 |
| TS38 | #60 dirty-save prompt: `_confirm_save_dirty` Save/Discard/Cancel modal; quit + import + new/open gated; map paint / placement entity ops mark dirty, `_save_world` clears | `done` (commit ref on issue #60) | TDD_World-Editor, issue #60 |
| TS39 | #61 bug filed: prune crash on second run in a session — `Invalid access of index '2017'` in `_finalize_prune_plan` (index space mismatch vs shrunken catalog). No fix attempted yet | `tracked` | issue #61 |
| TS40 | #60 quit-bug fixed (commit ref on issue #60): `_notification` cannot `await` (engine discards the coroutine — Discard never quit); switched to callback-driven prompt + closes open FileDialogs first (exclusive-child error); #62 dialog filter now preselects current world format (`.zip` package vs legacy `.json` screen) | `done` (commit refs on issues #60, #62) | issues #60, #62 |

## This Session (2026-08-26)

| # | Item | Status | Doc |
|---|---|---|---|
| TS41 | #63 Collision Map button: bulk re-detect + per-tile quadrant paint (direct) + smart brush paint (auto-detect under brush) for sub_tile_mask | `done` (closed, commit ref on issue #63) | TDD_Collision-Map-Tooling, issue #63 |
| TS42 | #64 gRPC screenshot + tab-switch: headless all-tab capture + tonic channel bridge + EditorService proto (SwitchTab, CaptureScreenshot) | `tracked` | TDD_GRPC-Editor-Control, issue #64 |
| TS43 | #66 terrain paint palette: pick terrain type when painting collision; palette UI, paint both collision + type in one pass; default=grass; auto-paint remains solid/air only | `done` (commit ref on issue #66) | TDD_Terrain-Paint-Palette, issue #66 |
| TS44 | #64 gRPC screenshot + tab-switch Phase 1: `capture_all_tabs.gd` headless all-tab capture (SceneTree entrypoint; pixel capture needs a real display — `--headless` Dummy renderer returns null viewport texture; Xvfb not viable on broken NVIDIA/libdrm host) | `done` (commit ref on issue #64) | TDD_GRPC-Editor-Control, issue #64 |

## This Session (2026-09-06) — Wiki Link-Rot Fix

Root cause: GitHub wiki **flattens** subdirectory pages — `TechnicalDesign/Foo.md` renders at
`/wiki/Foo`; the subdirectory URL 404s and any `.md`-suffixed or directory-prefixed link
redirects to Home. Verified empirically on the live wiki before rewriting.

| # | Item | Status | Doc |
|---|---|---|---|
| TS50 | #8 wiki link rot: rewrote 222 broken cross-references across 35 wiki pages — stripped `TechnicalDesign/`/`GameDesign/`/`../`/`./` prefixes and `.md` extensions from all page links (flat slug is the only working form on GitHub wiki); converted nested image/puml refs to absolute `raw.githubusercontent.com/wiki/...` URLs; fixed cross-repo links (`../../editor/*.gd` -> `https://github.com/.../blob/trunk/...`), the `../docs/TDD_Tile-Art-Pipeline.md` cross-repo link (`-> TDD_Tile-Art-Pipeline`), and the dead `Tower Defense Side-Scroller - Design Doc` page (`-> GDD_Executive-Summary`); applied the same fix to main-repo wiki links (`docs/PLAN-2026-08-27-grpc-editor-control.md`, `editor/README.md`, `editor/tests/README.md`); post-fix audit confirms zero remaining broken forms and every flat link target resolves to an existing page | `done` (commit ref on issue #8) | issue #8 |
| TS51 | #7 element rarity FK integrity: seeded `gacha_rarities` (R/SR/SSR/UR) + `guild_revive_cooldowns` (rarity_id FK, R=5/SR=3/SSR=1/UR=0) as config-store population `005` in `crates/sstd-core/src/config.rs` with `GachaRarity`/`GuildReviveCooldown` accessors + FK-integrity/idempotency tests (cargo 110 core pass); Training Center rarity refs migrated from 4 loose config keys to `rarity_id` FK lookup; `gacha_rarities` added to TDD_Enum-Tables inventory + cross-reference matrix; canonical definition confirmed single-source at TDD_GM-Config | `done` (commit ref on issue #7) | issue #7 |
| TS52 | #68 parallax background: design authored BEFORE code (documentation-first) — `TDD_Parallax-Background` (depth-layered model, per-axis factors L0=0.05-0.2/L1=0.25-0.5/L2=0.55-0.9, `Parallax2D` compositing, `biome_backdrop_layers` schema, holes = alpha cutouts, scanline + fake-hole sprites prohibited, budget <= 7 layers, validation checklist) + `GDD_Art-Direction` "Parallax Background" section (per-palette L0/L1/L2 stacks, readability rule); issue #68 OPEN awaiting implementation | `designed` (issue #68 open) | TDD_Parallax-Background, GDD_Art-Direction, issue #68 |
| TS53 | #69 OpenRouter gateway: design authored BEFORE code (documentation-first) — `TDD_OpenRouter-Gateway` (gRPC `AuthoringService` on the 8-service agent-action model; MCP resolved as not-directly-possible in GDScript so transport is strictly gRPC, MCP adapter deferred flag-gated; token-thrift: all validation/geometry/budget in pure Rust CPU-side, LLM never computes; mixed key model — SSTD-side HTTP client for Image API `POST /v1/images`, agent keeps its own text channel, key secret in env/file never config store; Slice A tilesets: generate -> decode -> nearest-resize 32x32 -> palette conformance + alpha check -> stage -> human approval gate -> bank; Slice B maps: structured layout JSONC -> schema/dimension/terrain-ref/stitch validation -> WorldArchive .zip; `openrouter.*` config domain population 006 with `generation_log` journal + budgets) + `GDD_AI-Content-Workflows`; issue #69 OPEN awaiting implementation | `designed` (issue #69 open) | TDD_OpenRouter-Gateway, GDD_AI-Content-Workflows, issue #69 |
| TS54 | gRPC + protobuf inventory: `TDD_gRPC-Service-Index` authored — implemented surface audited (1 proto, 1 service `EditorService`, 2 RPCs, 4 messages) vs designed surface across all TDDs (12 services, ~113 RPC pairs / ~109 net unique: Agent-Action 62 + Service-Contract 13 + Map-World spatial 26 + Sim ~4 + GameAgent 1 + Authoring 7); consolidated proto-file plan (`sstd.common/editor/actions/spatial/sim/authoring/multiplayer`), phased rollout gated on consumers, per-service test parity (round-trip + e2e), CCMV validation | `done` (issue #70) | TDD_gRPC-Service-Index, issue #70 |
| TS55 | Living protobuf/gRPC registry: `crates/sstd-grpc/proto/README.md` added next to the IDL (one row per proto: package, service, RPCs, status, **what it does**) + proto authoring conventions (additive-only, reserved, codegen, CCMV); index gains the 3-layer model (Service Contract > gRPC surface > Protobuf messages, gRPC != protobuf, GDExtension `#[func]`/mpsc is a non-protobuf transport of the same contract) + per-service **purpose** column; lifecycle rule: any proto/gRPC change ships IDL + proto README row + index purpose in SAME commit | `done` (issue #71) | TDD_gRPC-Service-Index, proto/README.md, issue #71 |
| TS56 | Enforcement of the single source of truth: `build.rs` now compiles every `*.proto` in `proto/` via a glob (read_dir, sorted, empty => hard error; `cargo:rerun-if-changed` per file + dir) instead of the one hardcoded file; one-lib rule recorded — consumers MUST depend on `sstd-grpc`, never hand-roll wire structs or re-generate `.rs` elsewhere (the JSON `#[func]` bridge is a separate non-protobuf contract); every new proto ships `.proto` + `include_proto!` + README row + index purpose in ONE commit. Verified: `cargo check` + `cargo test -p sstd-grpc` (6 tests) green | `done` (issue #72) | sstd-grpc/build.rs, proto/README.md, TDD_gRPC-Service-Index, issue #72 |

## This Session (2026-09-07) — Def Overrides + Terrain Hierarchy

| # | Item | Status | Doc |
|---|---|---|---|
| TS57 | #67 def overrides wiki page authored + committed (code shipped `9d78881`, cargo 110 pass): `TDD_Def-Overrides` — prototype-based partial patches in the world archive, merge semantics, composition order | `done` (closed, commit ref on issue #67) | TDD_Def-Overrides, issue #67 |
| TS58 | #65 terrain type hierarchy DESIGN ONLY (no code — issue stays OPEN): `TDD_Terrain-Type-Hierarchy` — air/ground roots, `parent_type` field, parent-chain merge, root protection, cyclic/invalid-parent validation, inheritance-aware editor UI, schema self-FK | `designed` (issue #65 open) | TDD_Terrain-Type-Hierarchy, issue #65 |
| TS59 | Over-engineering audit persisted as a ledger: `Engineering-Audit` page (ranked findings + pruning gate) + 4 delta-check greps; AGENTS.md audit rule. Cuts applied under gate 2026-09-10: **pruned** grpc_smoke example + gen-icons tool (-656 lines, 0 deps, recovery at pre-prune `96b2f45`); **kept** LuckBot/Revive/items engine + schemars (TDD-documented per gate) | `done` (issue #73; 2 pruned, 2 kept) | Engineering-Audit, issue #73 |

## This Session (2026-09-05) — Bug-Squash

| # | Item | Status | Doc |
|---|---|---|---|
| TS45 | #45 dialog lifecycle: `queue_free()` wired on ALL exit paths (confirmed/canceled/close_requested/file_selected) for 17 code-created dialogs across map_editor.gd, placement_editor.gd, terrain_editor.gd, entity_editor.gd (ConfirmationDialog x5, AcceptDialog x3, FileDialog x9); regression test `_test_dialog_lifecycle` added | `done` (closed, commit ref on issue #45) | TDD_World-Editor, issue #45 |
| TS46 | #33 HUD anchor restore: main.tscn MapEditor + PlacementEditor HUD Labels restored `anchors_preset=3` + anchors 1.0 + offsets (-430,-120,-12,-12) + mouse_filter=2 (were stripped to bare top_level in 904467f; standalone scenes kept them) | `done` (closed, commit ref on issue #33) | TDD_World-Editor, issue #33 |
| TS47 | #46 stamp-brush dedupe: verified already shipped in 33338ba (dedupe by key via `_find_tile_set` + `_test_stamp_brush_dedupe`); issue was open despite code-complete — closed with commit ref | `done` (closed, commit ref on issue #46) | TDD_Tile-Art, issue #46 |
| TS48 | #66 terrain paint palette: verified already shipped + committed 98d8d8c; issue was open despite code-complete — closed with commit ref | `done` (closed, commit ref on issue #66) | TDD_Terrain-Paint-Palette, issue #66 |
| TS49 | #43 World Archive: verified already shipped + committed d03023e/f3e93b8 (self-contained .zip, boot follows world.json pointer); issue was open despite code-complete — closed with commit ref | `done` (closed, commit ref on issue #43) | TDD_Saved-World, issue #43 |

---

## This Session (2026-10-18) — Godot 4 Learnings ledger

| # | Item | Status | Doc |
|---|---|---|---|
| TS75 | New engineering ledger `Godot4-Learnings.md` — 20 findings measured in this repo, grouped as scene/layout (nested-Control anchors, `layout_mode` sizing nothing, `TabContainer` hiding an unselected child, `main.tscn` embedding the editors inline), lifecycle & signals (`await` in `_notification()`, `auto_accept_quit`), rendering/verification (headless has no renderer, a probe that assigns what it asserts, the green-probes-a-hidden-strip lesson), files & editor churn (`project.godot` drift, `class_name` needing `--import`, ZIPPacker 4.7 directory entries #85, the vacuous `grep -q $'\x00'` count), GDScript discipline, and the Godot MCP bridge (websocket *client* scanning 6505-6514; "editor is not connected" = editor process not running; `execute_editor_script` escape hatch; PNG screenshots unusable by image-less models for pixel probes); indexed on Home.md in the same commit | `done` | Godot4-Learnings |

---

## This Session (2026-11-12) — Ground contact and friction gliding design

| # | Item | Status | Doc |
|---|---|---|---|
| TS78 | (#126) **The ground-contact model is now written down, and it is the reason #124's criterion 3 failed.** `TDD_Physics` gained a "Ground Contact & Friction Gliding" section: contact is the collision bounds' bottom face (`bounds_bottom_y`) and its horizontal span, never the art node; the surface is a per-screen segment list (`Flat` / `Ramp` / `Air` / `Riser`) built once from the per-column surface rows and sampled at the avatar's X by binary search plus one interpolation, so the collision line and the drawn line are the same data; per-tick resolution is one fixed order of arithmetic with a case table (landed, step up, riser too tall, in contact, airborne) and `vy = slope × vx` while grounded, which is what makes ascent pixel-by-pixel instead of per-column; descent stickiness, riser resolution and unpowered friction gliding (tangential `glide_decay` plus `static_friction_pps2`, two terms because a decay alone cannot say "grips when stopped but slides on ice") are specified with their config keys. `surface_types` in `TDD_Enum-Tables` carries the two friction columns. `TDD_Simulator-Ground-Walk` §7 now separates what the code does today (whole-tile collision data, per-column snapping) from this target, and records that the whole-tile step survives only at a genuine riser. Design only: no code changed, #126 is the implementation ticket. **Revised 2026-11-14: the build rule is now the tile alpha and the segment list collapsed into a per-pixel profile; see TS79.** | `done` (issue #126, 2026-11-23) | issue #126, TDD_Physics "Ground Contact & Friction Gliding", TDD_Enum-Tables §Surface Types, TDD_Simulator-Ground-Walk §7, PostMortem/Slope-Hopping-2026-11-10 |
| TS79 | (#126) **Collision source revised: the tile alpha seeds the collider, and collision stops being derived from tile rows.** Alpha `0x00` is air and any other alpha value is collision, so the pixel art seeds a per-pixel mask that is authored data (seeded from the alpha at import, painted by the Collision Map view from issue #63). The profile becomes one `surface_y` per world pixel column, sampled at the avatar's X with one interpolation between adjacent pixel columns, so `Flat` / `Ramp` / `Riser` need no representation (a riser is a large step between adjacent values). `embed_lift_px` (1) joins the config table. The 4-bit `sub_tile_mask` quadrant field stays in the schema and is superseded as the paint target, not deleted, because 4 bits cannot express a 32-row slope edge. Measured for the first time, because the tiles were never rendered: `slope_up_0` is a fully opaque block, `slope_up_1..6` are filled below their surface (the invariant the model needs), and placed at rows 31,31,30,30,29,29,28 the column surfaces are 992, 1005, 987, 969, 950, 932, 914, a 13 px drop then 5/0/10/1/14 px steps, with the known 96 px cliff at the right edge. Art kept as-is by @me. `TDD_Simulator-Ground-Walk` §7's adjacency guarantee corrected. Design only: the plan is rewritten and re-gated before code | `done` (issue #126, 2026-11-23) | issue #126, TDD_Physics "Ground Contact & Friction Gliding", TDD_Simulator-Ground-Walk §7, TDD_Collision-Map-Tooling, PostMortem/Slope-Hopping-2026-11-10 |
| TS80 | (#126) **Implementation shipped and accepted by @me.** Import-time `solid_mask` on the seven `slope_up_*` terrain types feeds a per-world-pixel-column profile in both steppers; the live GDScript walker samples it and the ground layer draws the same PNG art instead of a 4:7 polygon. Measured on Godot 4.7.2: PNG sweep 0.00 px worst error over 224 columns, hand pins 0.00 px, 13 px notch preserved, feet within 1 px over 62 frames, largest frame rise 14.7 px. Interactive control test passed 2026-11-23: visibly stepped art, smoothly sliding movement. Findings filed as issues #147 and #148; the decode trap is in the #124 post-mortem. | `done` (issue #126, 2026-11-23) | issue #126, TDD_Simulator-Ground-Walk §7, TDD_Collision-Map-Tooling, PostMortem/Slope-Hopping-2026-11-10 |

---

## This Session (2026-10-19) — Simulator camera controls

| # | Item | Status | Doc |
|---|---|---|---|
| TS76 | (#119) **The Simulator had no camera control at all.** Measured against `trunk` after the #107 landing: no `_input` / `_gui_input` / `_unhandled_input` in `main.gd`, `world_view.gd` or `game_view.gd`; nothing wrote `_camera.zoom` (`world_view.gd:113` only read it); `WorldView.move_camera_to()` (`:84`) had **test-only** callers (8 in `test_parallax_pixels.gd`, 1 in `test_world_view.gd`). The two scrollbars that used to scrub the view were deleted with the six `Parallax2D` bands they drove (#107), whose scene comment deferred the replacement to "its own ticket" — this is that ticket. The design of record already specified all three rows (`TDD_Parallax-Scrolling` section 4, Editor column), and the plumbing on the other side already worked: `_poll_view_state()` (`world_view.gd:107-122`) re-queries the bridge whenever `cam_center`, `zoom` or the view size changes, so one write through `move_camera_to()` is the whole wiring. Decisions recorded in section 4.1: input lives in `WorldView` and uses `_input()` (a `SubViewportContainer` with `stretch = true` swallows GUI mouse events, so unhandled input never sees a middle press); pan is `-motion.relative / zoom`, arrows step `view_px / (8 * zoom)`, zoom is the ladder anchored on the cursor (Math section 6.1) or the view centre for `+` / `-`; the editor bound is the map plus one screen, derived on demand from `ScreenStore.bounds()` x grid config, never cached, clamped by `CameraController.clamp_center()` promoted to `static` so the game keeps the same single copy; **Start and Jump collapse into one rule** — entering the Simulator tab centres on the active screen — because a spinner or minimap pick cannot be made while that tab shows and their picks end in `set_value_no_signal`, so a `value_changed` signal would miss them. Gates G18 (pan and clamp) and G20 (start and jump) added; G8 and G14 become buildable as written. Implemented in `editor/scripts/world_view.gd` with `CameraController.clamp_center()` shared, and gated by `editor/tests/test_world_view_controls.gd` (G8 / G14 / G18 / G20, 37 checks, mutation-verified); `TDD_Parallax-Scrolling` section 4.1 is the contract of record | `done` (issue #119) | issue #119, TDD_Parallax-Scrolling section 4.1, TDD_Parallax-Scrolling.Math sections 6.1/6.2, TDD_Parallax-Scrolling.Verification G18/G20, TDD_World-Editor "Editor 5: Simulator" status |
| TS77 | (#122) **Hill terrain: documentation corrected to the measured code, plus a regression guard.** The 7x4 slope set (rise 4 rows over 7 columns, ≈29.7°) had shipped with nothing guarding it, and `TDD_Simulator-Ground-Walk` still described hills as `hill_up` with no slopes. Measured 2026-11-09: the Simulator ground layer never loads a tile PNG (`world_view_ground.gd` draws one polygon per contiguous slope run plus rectangles for flat tiles; the `{key}_{w}x{h}.png` lookup belongs only to the map and placement editor grids), walkability is a heuristic (`world_view.gd`: walkable unless `air`, `wall` or `lava`, so slope keys are walkable by omission), and `hill_up`/`hill_down` are legacy keys still in `CANONICAL_TERRAIN` with no art and no emitter. Added `editor/tests/test_slope_set.gd` with three groups: injected keys and rows on screens `(1,0)` and `(2,0)`, back-to-back re-injection is a no-op, and the ground table over the set's columns; mutation-verified against three mutants (divisor, column index, key prefix), each turning the suite red. Section 7 of the page is now the contract of record: key/offset table, formula `y = ground_row - int(4 * col / 7)`, injection sites, draw path, climbing, adjacency and legacy keys | `done` (issue #122, docs + guard) | issue #122, TDD_Simulator-Ground-Walk section 7, `editor/tests/test_slope_set.gd` |

---

## Design Decisions (Pending)

| # | Item | Status | Doc | Notes |
|---|---|---|---|---|
| D1 | `trap_detectionLevelFormula` — keep as formula string or validate at load? | `pending` | [Planning](Planning_Remaining-Items#1-trap_detectionlevelformula) | Options A/D |
| D2 | `tp_apertureSyncCount` — split into two keys? | `pending` | [Planning](Planning_Remaining-Items#2-tp_aperturesynccount) | Option B recommended |
| D3 | TDD_Skill Python → shell scripts? | `done` | [Planning](Planning_Remaining-Items#3-tdd_skill-python-references) | Option C chosen, scripts in ~/tmp/sstd-tools/validators/ |
| D4 | Entity Instance Override System — modifier immutability vs scenario overrides | `open` | [Discussion](Discussion_Entity-Instance-Overrides) | 3 options: A (allow overrides), B (immutable modifiers), C (hybrid presets) |
| D5 | Schema versioning + checksums | `done` | [TDD_Schema-Versioning](TDD_Schema-Versioning) | SemVer + SHA256 of table structure |
| D6 | All TEXT columns → INTEGER FK to enum tables | `done` | [TDD_Enum-Tables](TDD_Enum-Tables) | 11 new enum tables, eliminates typos |
| D7 | Ownership types: player.1/player.2/enemy/neutral | `done` | [TDD_Enum-Tables](TDD_Enum-Tables#ownership-types) | FK to ownership_types table |
| D8 | Scenario stage numbering — explicit (designer sets) not auto-count | `done` | [TDD_Scenario-Builder](TDD_Scenario-Builder) | S5: manual |
| D9 | Scenario rewards — base + scaling formula, not fixed table only | `done` | [TDD_Scenario-Builder](TDD_Scenario-Builder#rewards) | S6: base_exp × stage/wave multipliers |
| D10 | Wave definition inheritance — cascade down to lower stage if not overridden | `done` | [TDD_Scenario-Builder](TDD_Scenario-Builder#open-questions) | S7: cascade |
| D11 | Scene is not a gameplay term — use "screen transition" instead | `done` | [Terminology](Terminology#what-scene-is-not) | Eliminated from gameplay context |
| D14 | Three storage tiers: SQLite3 static, JSONC auto-save, memory transient | `done` | [Entity-Instance](TDD_Entity-Instance-System#design-decisions) | Revised — entities persist |
| D15 | Auto-save on transitions, no manual saves | `done` | [Entity-Instance](TDD_Entity-Instance-System#design-decisions) | Revised — no save-scumming, but world persists |
| D16 | needsRefresh visual dirty flag — on-screen only | `done` | [Entity-Instance](TDD_Entity-Instance-System#runtime-update-model) | Decouples logic from rendering |
| D17 | nextTurn scheduling — entities skip when not their turn | `done` | [Entity-Instance](TDD_Entity-Instance-System#runtime-update-model) | Off-screen delay ×4, far ×10 |
| D18 | needsAttention event-driven wakeup — resets nextTurn to NOW | `done` | [Entity-Instance](TDD_Entity-Instance-System#runtime-update-model) | Events: damage, aggro, env, switch, gRPC |
| D19 | Entity caps: 500 world, 100 scenario, 30 screen, 50 player | `done` | [Entity-Instance](TDD_Entity-Instance-System#runtime-update-model) | Hard caps for CPU budget |
| D20 | 30 entities/frame max, off-screen capped at 10 | `done` | [Entity-Instance](TDD_Entity-Instance-System#runtime-update-model) | Remaining deferred to next frame |
| D21 | Entity FSMs use direct PerceptionHandle, not gRPC | `done` | [Entity-Instance](TDD_Entity-Instance-System#entity-perception-dual-interface) | One engine impl, two callers — zero-cost for entities |
| D22 | Entity behaviors are TypeScript scripts (QuickJS), Rust calls per nextTurn | `done` | [Entity-Instance](TDD_Entity-Instance-System#typescript-entity-scripts) | Scripts <1ms with profiler. Shared per entity_type. Deterministic, no I/O. |

---

## Schema & Data (Completed)

| # | Item | Status | Commit |
|---|---|---|---|
| S1 | Override table schema + presets (Easy/Hell/PvP) | `done` | `dceff37` |
| S2 | Gacha.Rarity enum table (`gacha_rarities`) | `done` | `dceff37` |
| S3 | Lineage tiers enum table (`lineage_tiers`) | `done` | `e4dcee5` |
| S4 | Languages enum table (`languages`) | `done` | `2b185a6` |
| S5 | Death penalties enum table (`death_penalties`) | `done` | `e483a39` |
| S6 | Tower 1-slot occupation rule documented | `done` | `dceff37` |
| S7 | Tower modifier system (multiply/add/replace) documented | `done` | `dceff37` |
| S8 | Zero CSV strings in config tables | `done` | `e483a39` |
| S9 | 11 new enum tables (ownership_types, entity_state_types, config_domains, etc.) | `done` | TDD_Enum-Tables |
| S10 | Schema versioning system (schema_version + schema_checksums) | `done` | TDD_Schema-Versioning |

---

## GM Config (Completed)

| # | Item | Status | Commit |
|---|---|---|---|
| G1 | Per-System Config Index with bidirectional GDD links | `done` | `dceff37` |
| G2 | AI Director beast-config parameters (10 keys) | `done` | `dceff37` |
| G3 | Multiplayer hardcore-config parameters (11 keys) | `done` | `dceff37` |
| G4 | Localization GM Config section (5 keys) | `done` | `dceff37` |
| G5 | Waypoint System GM Config section (8 keys) | `done` | `e483a39` |
| G6 | grid.tile_width_in_pixels / grid.tile_height_in_pixels config | `done` | `dceff37` |

---

## Tooling

| # | Item | Status | Notes |
|---|---|---|---|
| T1 | Shell validators drafted | `done` | In `~/tmp/sstd-tools/validators/` |
| T2 | Shell validators moved to wiki repo | `pending` | Move from ~/tmp to TechnicalDesign/tools/ |
| T3 | [`validate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/validate.sh) / [`generate.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate.sh) updates | `pending` | Update existing scripts to use new shell validators |

---

## Discussion Order (Maps → Screens → Tiles)

Design discussions must cascade top-down through the spatial hierarchy. Do not go deeper until the level above is concrete and agreed upon.

| Step | Level | What to settle | Status |
|---|---|---|---|---|
| 1 | **Screens within Maps** | How screens compose a map — screen stitching, edge profiles, overworld-to-scenario mapping, teleporter bypass | `done` |
| 2 | **Screen (structure)** | Screen template schema, tile grid, edge profiles, biome, elevation, dimension constants in GM Config | `done` |
| 3 | **Tile / Slot** | Atomic unit — decide terminology (`tile` vs `slot`), terrain types, walkable/buildable flags, elevation data, surface modifiers | `done` |
| 4 | **Maps (global re-evaluation)** | After steps 1–3 are solid, re-evaluate the overall Map definition with complete bottom-up understanding | `done` |
| 5 | **Scenario / Stage / Scene** | Tie maps to combat zone — settle terminology (`scenario` vs `stage` vs `scene`), wave definitions, completion requirements, stage progression, corridor-to-encounter binding | `done` |
| 6 | **Cross-doc audit & glossary** | Field naming audit (tile_x→world_x, range→radius_tiles, etc.), terminology glossary, GDD audit pass, corridor rewrite, reward tables, ExP reconciliation | `done` |

Existing hierarchy reference: [TDD_Map-World → Corridor & Screen](TDD_Map-World#hierarchy), [TDD_Map-Village](TDD_Map-Village) — isometric village hub

---

## Future Work (Not Yet Started)

| # | Item | Status | Notes |
|---|---|---|---|
| F1 | Gacha rarity references in other tables (use `rarity_id` FK) | `pending` | Training Center uses rarity enum — verify FK |
| F2 | Skill dependency WHERE clause vs Rust fn — already resolved (SQL pseudocode) | `done` | Resolver is SQL-based, documented in TDD_Skill-Dependency-Graph |
| F3 | Teleporter variable values — already has defaults | `done` | All keys have defaults in GM Config table |
| F4 | **Wiki link rot** — pages in `TechnicalDesign/` and `GameDesign/` subdirectories redirect to Home. GitHub wiki may not render subdirectory pages. Fix: move all `.md` to wiki root or restructure wiki repo layout. Affects all cross-references. | `pending` | Investigate: does GitHub wiki flatten page names or support subdirectories? Current links using `(TechnicalDesign/Page)` format. |

---

## Documentation-Code Alignment Audit (2026-08-01)

Findings from systematic cross-reference of all wiki docs against the actual codebase (Rust crates `sstd-core`/`sstd-editor-bridge`, GDScript editor, JSON data files, SQLite config schema).

| # | Finding | Status | Direction | Doc |
|---|---|---|---|---|
| A1 | Config key naming: cheatsheet/preset keys use bare `camelCase` (e.g. `baseDamage`, `mineSpawnRate`) instead of `domain.snake_case` (e.g. `tower.base_damage`, `economy.mine_spawn_rate`) per code convention. Grid keys already match. | `done` | **FIX WIKI** | [TDD_GM-Config](TDD_GM-Config) |
| A2 | Element enum: wiki describes 14 elements (6 implemented, 8 planned + 2 combo-only extras); code has 6 (Physical, Fire, Ice, Lightning, Holy, Dark). No naming mismatch — wiki correctly marks implemented vs planned. Header "12-element" claim is stale (should be 16 design elements). | `done` | **FIX WIKI** header | [TDD_Combat-Elements](TDD_Combat-Elements) |
| A3 | `descriptionID` field naming: wiki uses camelCase, code uses snake_case `description_id` | `done` | **STALE WIKI** | TDD_GM-Config, `config.rs` |
| A4 | All SQL entity/attribute/modifier/instance tables (`entity_defs`, `attribute_defs`, `modifier_defs`, `entity_instances`, `instance_modifiers`, `instance_status`, `entity_def_modifier_slots`, `entity_def_attributes`) not created in code | `pending` | **STALE CODE** | [TDD_Entity-Instance-System](TDD_Entity-Instance-System) |
| A5 | Config override tables (`config_overrides`, `config_override_values`) and gacha rarity tables not created; only 12 config keys seeded vs ~50+ in TDD | `pending` | **STALE CODE** | [TDD_GM-Config](TDD_GM-Config) |
| A6 | Localization tables (`localization`, `languages`) not created | `pending` | **STALE CODE** | [TDD_Localization-System](TDD_Localization-System) |
| A7 | Skill system tables (`entities`, `skill_categories`, `skill_nodes`, `skill_node_prerequisites`, `support_ranks`, etc.) not created. SQL prototype exists in `assets/samples/test_character/` but unwired | `pending` | **STALE CODE** | [TDD_Skill-Dependency-Graph](TDD_Skill-Dependency-Graph) |
| A8 | Waypoint, teleporter, transport infrastructure tables not created | `pending` | **STALE CODE** | TDD_Waypoint-System, TDD_Teleporter-Network, TDD_Transport-Infrastructure |
| A9 | ExP/leveling system not implemented | `pending` | **STALE CODE** | [TDD_ExP-System](TDD_ExP-System) |
| A10 | AI Director (wave composition, budget allocation, counter-pick) not implemented | `pending` | **STALE CODE** | [TDD_AI-Director](TDD_AI-Director) |
| A11 | Tower upgrade system (11 upgradable stats) not implemented; only raw stat fields in `EntityDefEditor` | `pending` | **STALE CODE** | [TDD_Tower-Stats](TDD_Tower-Stats) |
| A12 | gRPC services (all 8) not implemented; no protobuf definitions in code | `pending` | **STALE CODE** | TDD_gRPC-Architecture, TDD_Agent-Action-Architecture |
| A13 | Multi-element combo system not implemented | `pending` | **STALE CODE** | [TDD_Combat-Elements](TDD_Combat-Elements) |
| A14 | Trap system (5 types with formulas) not implemented | `pending` | **STALE CODE** | [TDD_Trap-System](TDD_Trap-System) |
| A15 | Entity processing (turn_delay, tick scheduling, FSM, PerceptionHandle) not implemented; `EntityTickState` defined but unused | `pending` | **STALE CODE** | TDD_Entity-Instance-System |
| A16 | Schema SHA256 checksums not implemented; `check_schema_version` does string comparison only | `pending` | **STALE CODE** | [TDD_Schema-Versioning](TDD_Schema-Versioning) |
| A17 | Agent-Action architecture (8 services) not implemented | `pending` | **STALE CODE** | [TDD_Agent-Action-Architecture](TDD_Agent-Action-Architecture) |
| A18 | GDD mechanical systems not implemented: gacha, training center, transport tiers, mining models, support-bot system, permadeath save system, village hub view, all hero skill trees, Maou ascension | `pending` | **STALE CODE** | GDD section (all files) |
| A19 | Biome type enum values: code has Grassland/Cave/Dungeon/Volcano/Crystal/Factory; GDD describes Village/Forest/Mine/Peak/Enemy-territory palettes | `done` (issue #24) | Reconciliation: gameplay `BiomeType` == TDD_Enum-Tables `biome_types` (already matches code); GDD palette is a separate visual taxonomy with explicit palette->biome mapping. GDD_Art-Direction, TDD_Enum-Tables, `terrain.rs` |
| A20 | Surface type: code has Normal/Ice/Mud with speed_modifier; Transport TDD describes 5 road tiers (Dirt/Gravel/Stone/Concrete/Asphalt) with speed+fuel bonuses | `done` (issue #25) | Reconciliation: road tiers are transport-infrastructure bonuses, NOT `SurfaceType` variants; `SurfaceType` stays terrain-movement (conveyor variants pending conveyor system). TDD_Transport-Infrastructure, TDD_Enum-Tables, `terrain.rs` |
| A21 | Simulator tab: confirmed placeholder stub (4-line `simulator.gd`) | `done` | **MATCH** | TDD_World-Editor |
| A22 | Grid dimensions, entity limits, schema version, entity class hierarchy: all match between wiki and code | `done` | **MATCH** | TDD_GM-Config, TDD_Entity-Instance-System |
| A23 | Screen/Entity/Terrain/TileSets file formats: wiki schemas match code structs and JSON data files | `done` | **MATCH** | TDD_Saved-World, `storage.rs`, schema .json files |
| A24 | Editor 5-tab architecture and ScreenStore: wiki matches code | `done` | **MATCH** | TDD_World-Editor, `main.gd`, `screen_store.gd` |

**Summary**: ~27 STALE CODE items (wiki describes planned systems not yet implemented), ~3 STALE WIKI items (naming conventions drifted), ~4 MATCH items. Code implements roughly 15-20% of wiki design specifications. Code is in early editor-tooling phase. Recommended action: add "Implemented" / "Planned" / "Design Target" status badges to each TDD/GDD page header.

---

## Open Design Discussions

| # | Topic | Status | Doc |
|---|-------|--------|-----|
| DD1 | Entity Instance Override System — modifier immutability vs scenario overrides | `open` | [Discussion](Discussion_Entity-Instance-Overrides) |
| DD2 | SQLite3 integrity & AI Agent gRPC API | `open` | [Discussion](Discussion_Entity-Instance-Overrides#topic-sqlite3-integrity--ai-agent-integration) |
| DD3 | Agent-Action Architecture — 8 gRPC services, perception, LoS, camera views, scoped skills | `open` | [TDD](TDD_Agent-Action-Architecture) |
| DD4 | Map-World — Teleporter network, screen stitching, data lifecycle (revised) | `open` | [TDD](TDD_Map-World) |
| DD5 | Entity Runtime Update Model — needsRefresh, nextTurn, needsAttention, limits | `open` | [TDD](TDD_Entity-Instance-System) |
| DD6 | Scenario/Stage/Wave hierarchy, reward tables, stage progression | `done` | [TDD_Scenario-Builder](TDD_Scenario-Builder) |
| DD7 | Parallax restack: tutorial as node contract, self-generated art, 3->5 layers | `decided` (implemented later) | [Decision record](TDD_Parallax-Restack-2026-09-30) |

| TS60 | (#74) `tools/slice-layers` — recover L0/L1/L2 parallax layer PNGs from a rendered pan video (flow-not-ML: measured 1s horizontal displacement is the depth proxy; depth models rejected as extra dep). Pipeline: 8x8 SAD block match at scale 2, reliability median-fill + border smear, k-means best-of-3-inits + robust p5..p95 single-plane reject, feathered RGBA band compose. 4/4 unit tests. Sample run -> bands 39/141/240 px/s, factor_seed [0.15 0.53 0.90] (TDD ranges), layers + displacement committed `assets/backdrop_layers/` (alpha holes 32/27/41%). TDD_Parallax-Background gained §4.1. Issue closed | `done` (issue #74; commit ref on issue) | TDD_Parallax-Background, tools/slice-layers, issue #74 |
| TS62 | (#38) Image-stamp importer — verified already shipped: any-size PNG -> drag on grid picks the origin cell -> sliced to 32x32 (`STAMP_CELL`) -> deduped incl. flips (`_ensure_tile`/`_find_match`, coarse 8x8 average over 4 flip variants at `diff <= STAMP_TOLERANCE`) -> each unique cell registered in `_terrain_types` by `_ensure_tile` -> placement history persisted as engine-validated `ScreenFile.stamp_maps` (`StampMap`/`StampMap::validate`), reference-only `tile_id`s. Guard: `test_screen_file_json_roundtrip`. Issue was open despite code-complete — closed with commit+wiki ref | `done` (closed, commit ref on issue #38) | TDD_Tile-Reuse-and-Stamp-Groups §2, issue #38 |
| TS63 | (#49) Visual tile palette — verified already shipped: the two text-only lists (`PaletteList`, `TileSetPalette`) replaced by one thumbnail grid `editor/scripts/tile_palette.gd` (`ItemList` in `ICON_MODE_TOP`) carrying terrain swatches, world-shared `_tile_images` thumbnails and `TileSetGrouping` composite previews from `_group_preview_image` (reference-only, no pixel bloat). Pick emits `tile_picked(kind, key)` -> `_on_tile_picked` sets `_selected_tile_set_key`; single tiles paint via the existing `_place_tile_set`/`_paint_tile` path. Prerequisite for #44 shipped; #44 itself remains open. Guard: `_test_tile_palette`. Issue was open despite code-complete — closed with commit+wiki ref | `done` (closed, commit ref on issue #49) | TDD_Tile-Reuse-and-Stamp-Groups §10, issue #49 |
| TS64 | (#51) 'Prune Duplicates' button — verified already shipped: `_similarity_sig` 2-bit quantized coarse bytes flip-canonicalized group candidates, lowest numeric stamp id wins (`_catalog_rank`), exact XOR-style `_diff <= STAMP_TOLERANCE` over 4 flips confirms before any merge, `_rewrite_references` retargets `_tiles`/`_tile_data` flip flags (XOR)/`_store.cache`/`_tile_set_groupings`, `_drop_tiles` clears the bank and deletes `assets/tiles/<key>_32x32.png`; cost-warning dialog, plan read-only until confirmed, journal line `[editor/prune] merged N duplicates…`. Explicitly user-triggered, never at boot. Shipped beyond the ask: deep exhaustive tier + native A3 in the bridge (follow-ups #52/#53). Guards: `_test_prune_duplicates`, `_test_prune_boundary_straddler`, `_test_deep_prune`, `_test_a3_neighbor_scan`, `_test_parallel_exact_scan`, `_test_bridge_exact_scan`. Issue was open despite code-complete — closed with commit+wiki ref | `done` (closed, commit ref on issue #51) | TDD_Tile-Deduplication + TDD_Tile-Reuse-and-Stamp-Groups §11, issue #51 |
| TS65 | Stale-issue sweep bookkeeping: #38/#49/#51/#63 verified shipped and closed with evidence comments; #76 closing comment re-cited from `docs/SESSION-CHECKPOINT.md` to the wiki page that now documents the import step (TDD_Parallax-Background §4.2). #62 deliberately left open — code-fixed via filter-ordering, display re-verify outstanding. Gating also surfaced a red `test_override_merge`, filed as issue #79 — **but the cause this row originally recorded was wrong and is withdrawn**: there was no data loss. Boot loads `user://data/world.json`, an empty legacy manifest, so the world sits at framework defaults and the override delta is legitimately empty; a 1.26 MB/~90-tile world had been replaced by a different 3.8 KB/2-tile world, and the overrides belonged to the one swapped out. The real defect was the guard itself — it read a gitignored artifact. #79 closed | `done` (closed, commit ref on issue #79) | issue #79, issue #62, TDD_Parallax-Background, TDD_Tile-Reuse-and-Stamp-Groups |
| TS66 | (#80) `test_image_to_map` and `test_terrain_brush` exited non-zero **when they passed** — inverted ternary `quit(1 if failures == 0 else 2)`, so both outcomes were non-zero and the exit code carried no information. It survived CI because a genuinely failing run also exits non-zero, satisfying an exit-code check for the wrong reason. Root cause was convention drift: `editor/tests/README.md` documented runners as never calling `quit()`. Both corrected to `quit(0 if failures == 0 else 1)`, README now states the exit code is authoritative, and `test_override_merge` normalized to the same shape. Verified in both directions (unmutated exit 0; assertion forced false exit 1) | `done` (closed, commit ref on issue #80) | editor/tests/README.md, docs/PLAN-2026-09-25-test-exit-codes.md, issue #80 |
| TS67 | (#79 follow-up) `test_screen_store` has 86 `await` sites and no completion tracking, so it shares the shape that gave `test_override_merge` a **proven** false pass — a runtime error aborts a coroutine section while the runner reports success. Exposure here is **inferred from the await count, not observed**; filed unproven rather than fixed blind, carrying the two-command experiment that would settle it. `test_override_merge` was hardened with a `_completed` list plus a "ran to completion" assertion | `tracked` | issue #81, TDD_World-Archive §8a |
| TS68 | (#79 follow-up) `entity_overrides` is a **dead channel end to end** — the only producer is a stub returning `{}` (`placement_editor.gd:598`), so `world_archive.gd:113`'s write loop is unreachable, and the key returned at `world_archive.gd:210` has **zero consumers** (`grep` for `get("entity_overrides"` / `["entity_overrides"]` returns nothing). Contrast the live `world_entity_defs` channel, which has a full collect -> save -> load -> apply round trip. Removal deletes the 5th positional parameter of `save_world`, shifting every later argument, so it is a breaking contract change on both call sites (`map_editor.gd:1124`, `placement_editor.gd:574`) and needs a minor version bump. §3c/§7 still describe the directory as supported, so those need updating whichever way it goes | `tracked` | issue #82, TDD_World-Archive §3c, §7 |

---

*Last updated: 2026-11-14 (session: collision source revised — the tile alpha seeds the collider, the profile is one `surface_y` per world pixel column instead of a `Flat`/`Ramp`/`Air`/`Riser` segment list, and the slope art was measured for the first time; the art's seams and the 96 px right-edge cliff are recorded rather than assumed away. See TS79. Prior session: #126 ground contact and friction gliding design. `TDD_Physics` now specifies how collision bounds meet the ground and how an entity moves along it: contact is the bounds' bottom face, not the art; the surface is a per-screen `Flat`/`Ramp`/`Air`/`Riser` segment list sampled at the entity's X, so the collision line and the drawn line are one datum; `vy = slope × vx` while grounded, which is what makes a climb pixel-by-pixel rather than per-column; plus descent stickiness, riser resolution and unpowered friction gliding with its two friction terms. `TDD_Enum-Tables` §Surface Types gained `glide_decay` and `static_friction_pps2`, and `TDD_Simulator-Ground-Walk` §7 now separates today's per-column snap from the target. Design only, no code changed; #126 is the implementation ticket. Previous session: #122 hill terrain, documentation and regression guard. Two things were missing after the slope set shipped: nothing guarded the injection, and `TDD_Simulator-Ground-Walk` still described hills as `hill_up` with "no slopes". Corrected to the measured code: the Simulator ground layer draws polygons and rectangles and never loads a tile PNG, walkability is a heuristic (walkable unless `air`/`wall`/`lava`), and `hill_up`/`hill_down` are legacy keys with no art and no emitter. `editor/tests/test_slope_set.gd` pins the injected keys and rows, the re-injection no-op and the ground table, mutation-verified three ways. Section 7 is now the contract of record. Two measurements also correct stale claims elsewhere: `test_screen_store` is GREEN on this host, so the "#85 known red on 4.7.2" expectation does not hold here, and `cargo test -p sstd-core` runs 141 tests, not the 110 that the workspace AGENTS.md and the old resume prompt still state. See TS77 and issue #122. Previous session: #68 parallax restack against the official 2D Parallax tutorial — research and design only, no code written yet. The tutorial ships no downloadable assets (verified 4 ways), so the layer art becomes self-generated by a planned `tools/gen-backdrop` crate and no external asset pack is used. The 3-layer model became 5 backdrop layers + a foreground plane. Two defects recorded that the old green probe could not see: the verification strip is `visible = false` in `main.tscn`, and the existing scene centers its `Sprite2D` children on the `(0,0)` crossing with no `repeat_size`, which is the tutorial's own documented positioning mistake. See TS71, issue #68, and the plan at `docs/PLAN-2026-09-30-parallax-tutorial-stack.md` in the code repo. Previous session: agent-config consolidation + wiki link-rot sweep — consolidated 378 lines of workspace memos into the canonical `.opencode/AGENTS.md` (644 lines), added the `opencode.json` `instructions` wiring that was never present (so the file was not being loaded by any repo-local session at all), and indexed 19 unlinked wiki pages in `Home.md`. Two corrections of record: the unlinked-page count is **19**, not the 11 first reported; and `godot4` *does* resolve on `PATH` via `~/bin`, contrary to the earlier claim in `SSTD/AGENTS.md`. See TS69/TS70 and issues #83/#84. Previous session: test-harness hardening — #79 investigated, the "data loss" cause recorded by the previous session's sweep was disproved and withdrawn, and the actual defect fixed: `test_override_merge` read a gitignored `editor/world.zip`, so it asserted machine state and could not pass on a fresh clone. Two of its assertions were also vacuous (they compared against the framework prototype's own values, so they passed whether or not the merge ran), and a guard that aborted partway still reported `failures=0`. Guard rebuilt hermetic with vacuity tripwires, a completion check, and an archive-codec round-trip; verified by mutation, not by reading. #80 fixed in the same session: two test runners exited non-zero when they passed. Two follow-ups filed from the same investigation: #81 for the same truncation exposure in `test_screen_store`, unproven, and #82 for the `entity_overrides` dead channel, proven but deferred as a breaking signature change. TDD_World-Archive §3b now states the override-delta write rule and §8a the guard requirements. Earlier sweep bookkeeping (#38/#49/#51/#63 closed, #76 re-cited, #62 held open) stands as recorded in TS65.)
| TS69 | (#83) Home.md link-rot sweep — 11 TechnicalDesign pages existed on disk but were never linked; **19** total once the 8 `GDD_Gameplay.*` sub-pages are counted (they were only covered by prose in the parent row). All 19 linked, insertions only. The count of 11 was wrong on the first pass and is corrected here; the 8 were verified unindexed directly against `HEAD` via `git show HEAD:Home.md`. The self-check shipped in the code repo's `.opencode/AGENTS.md` now uses `grep -qF` (the page names contain `.`, which grep reads as a regex wildcard) and was mutation-proven to report a planted unlinked page | `done` (closed; both branches ff-merged and pushed, no PR by owner decision) | Home.md, issue #83 |
| TS70 | (#84) The `LUCK Stat` section of the code repo's `.opencode/AGENTS.md` contradicts the implemented code on every point, contradicts `TDD_LuckBot.md`/`TDD_Luck-Gear.md`, and contradicts the file's own adjacent "Replay & seeded rolls" subsection. It names `luck.bonus_cap`, `crit_interval`, and `rarity_floor` — **none exist in the code**, which has `crit_chance`, `WeightedTable::pick`, `luck_weighted_rarity`, `luck.bonus_per_point` (0.15) and `luck.max_luck` (5). Deliberately left undecided: either the AGENTS section records an unimplemented 2026-08-07 design decision, or the code and both wiki pages drifted. Two of the project's three luck artifacts agree with the code, so the AGENTS section is the outlier, but LUCK is player-facing balance and the stated decision was explicit | `tracked` (decision needed from owner) | issue #84, TDD_LuckBot §, TDD_Luck-Gear §, code crates/sstd-core/src/luckbot.rs, crates/sstd-core/src/config.rs |
| TS71 | (#68 restack) **Parallax rebuilt against the official 2D Parallax tutorial.** Findings: the tutorial page ships **no downloadable assets** (verified 4 ways — page text, raw `2d_parallax.rst`, the `tutorials/2d/img/` listing, and the original pull request #9587; `godot-demo-projects/2d/` has no parallax demo), so it is the *mechanism* contract only. Model 3 -> **5 layers** (Sky/HighClouds/LowClouds/Hills/Forest at the tutorial's own x factors 0.1/0.2/0.3/0.5/0.7, y ≈ 0.85x for both-axis motion) + a foreground plane at factor 1.30, 6 of the 7-layer cap. Art is **self-generated** by a new `tools/gen-backdrop` crate (wrapping value-noise lattice for seamlessness, first pass palette-agnostic) — no external asset pack, per @me's decision that SSTD is an LLM-co-developer exercise with no external art dependency. Two defects found while reading: the verification strip is `visible = false` in `main.tscn` while its probe is GREEN (static contract, never instantiates the scene), and the existing scene centers every `Sprite2D` on the `(0,0)` crossing with no `repeat_size` — the exact positioning/sizing mistakes the tutorial documents. `tools/slice-layers` is kept as a documented one-off; its gitignored local-only MP4 inputs mean a clean clone can never re-run it. TDD gained §3.1 (node contract), §3.2 (screen geometry: 60x33 @ 32px = 1920x1056, so layers author 1:1 at 1920 wide), §3.3 (vertical coverage), §4.1 (generation), §4.1.1 (retired MP4 path), D8/D9/D10 | `in progress` (issue #68 open; steps 5-7 remain). Steps 1-3 and step 4 (#107) **landed 2026-10-19** — both repos pushed, and at the landed commit the gate is green: 138 Rust tests and seven GDScript suites, all exit 0. Three of the plan's derived claims (G5's pan form, G7's fill derivation, G12's fills-first mutation) were falsified by measurement and corrected in code `docs/PLAN-2026-10-16-parallax-step4.md` section 4.3.2 and [TDD_Parallax-Scrolling.Verification](TDD_Parallax-Scrolling.Verification); follow-ups #116, #117, #118 filed. #107, #88, #99 and #101 are closed. | TDD_Parallax-Background §2/§3.1/§4.1, GDD_Art-Direction Parallax Background, issue #68, code docs/PLAN-2026-09-30-parallax-tutorial-stack.md. Decision record: TDD_Parallax-Restack-2026-09-30 (TODO.md DD7) |

## This Session (2026-10-15) — Parallax Scrolling steps 1-2

| # | Item | Status | Doc |
|---|---|---|---|
| TS72 | (#104) **Parallax step 1, the placement function.** `sstd-core::parallax`: `place_layer`, `validate` (10 Data-section-4 rules), `Depth` as the tagged wire object, `Fill`, `LayerArt`, manifest migration to `schema_version` 2, the bad-stack fallback to `neutral_default` with one `FALLBACK` journal line, and tests U1-U11, U13-U17, U19-U23. `cargo test -p sstd-core` 134 green. One documentation line remains open: the `Depth` example in the Data page spelled finite depths as bare numbers, which the parser rejects; retagged in TS74 | `code-complete` (2026-10-13; awaiting review and the merge back) | TDD_Parallax-Scrolling section 6 step 1, TDD_Parallax-Scrolling.Data, TDD_Parallax-Scrolling.Math, issue #104 |
| TS73 | (#105) **Parallax step 2, the v2 stack emitter.** `tools/gen-backdrop` now writes `stack.json` + 7 PNGs (sky 1920x1080 with the baked disc removed, `sun.png` 130x130, five backdrop bands, one foreground plane): bottom-anchored `ref_screen_top_px` per layer, `fill_above`/`fill_below` from that layer's own edge-row mean (or `transparent` when the row is not fully opaque), sun tagged `{ "kind": "infinite" }`, fills and depths validated by `Stack::validate` in-test. New tests U18 (sun alpha vs the retired blend within 1 level) and U22 (fills are the real edge-row means). `cargo test -p gen-backdrop` 28 green; all six planned mutations caught. Two deviations recorded: U18's oracle now evaluates at the sampled pixel's own distance (the scaffold's nominal-distance oracle read 2 levels off at the 0.85r mid-falloff, measured), and `gen-backdrop`'s own clippy targets are now warning-free | `code-complete` (2026-10-15; awaiting review and the merge back) | TDD_Parallax-Scrolling section 6 step 2, TDD_Parallax-Scrolling.Data section 1, code docs/PLAN-2026-10-13-parallax-step2.md, issue #105 |
| TS74 | (#104) **Data section 1's example could not load.** Six of seven layers spelled `parallax_depth` as a bare number (`9`, `4`, `2.3333`, `1`, `0.4286`, `-0.2308`) while the Sun alone used `{ "kind": "infinite" }`. A bare number is rejected - the page's own section 2 says so and `depth_parses_the_tagged_wire_form_only` asserts `serde_json::from_str::<Depth>("9").is_err()` - so the example contradicted the rule printed two sections below it and a reader copying it got a stack that fails to parse. Retagged to the finite object (`grep -rn '"parallax_depth": *[-0-9]'` over the wiki now returns nothing); the extracted example is valid JSON whose top-level and per-layer key sets are identical to the emitted `stack.json` | `code-complete` (2026-10-15; same branch as the step-1 doc switch) | TDD_Parallax-Scrolling.Data section 1, section 2, issue #104 |

## This Session (2026-11-24) — Rust Model migration design and implementation ticket

| # | Item | Status | Doc |
|---|---|---|---|
| TS82 | (#161) **Implementation ticket for the Rust Model migration.** Opens the code phase designed in #149: eight mini-steps in order, tests first, checklist in the code repo's `docs/SESSION-CHECKPOINT.md` CURRENT STATE block pointing to section 8 of the TDD. Done when both Rust suites, all 16 relevant Godot suites and headless boot exit 0, and each new guard is shown red by its named mutation. `Difficulty: L` | `done` (issue #161 closed 2026-11-25 after @me accepted the manual check; config population, Model API, bridge seam, DAO and View delegation shipped on the code repo's default branch after a clean 100/100 independent review, gate measured as 19 headless Godot suites with 18 exit 0 and the documented windowed-only parallax red, falsifiability in code `docs/VERIFY-model-gateway-2026-11-25.md`; known limitation: the walker jitters at some tile edges when landing, accepted as done enough; `main.gd` terrain-load routing is outside this ticket and needs its own) | TDD_Model-Migration-Rust section 8, issue #161, issue #149, code docs/SESSION-CHECKPOINT.md |
| TS81 | (#149) **Design-only ticket and TDD for moving Physics and Terrain characteristics into the Rust CCMV Model.** Survey established the duplication: `world_view.gd::build_ground_profile` / `ground_y_at` / `step_walker` mirror `physics.rs::build_ground_profile` / `ground_y_at` / `step_walker`, and all three GDScript functions already carry proxy comments asking for delegation. `TerrainTypeDef::solid_mask` and `TerrainTypesFile::from_json` own terrain characteristics in Rust; `main.gd` currently parses the terrain JSON directly. TDD fixes the ownership table, a `GroundProfileSnapshot` wire shape with `null` for missing surface, a `ModelGateway` DAO seam that coerces integer fields before `JSON.stringify`, config validation via a physics `populate_006`, reuse of `tools/import-tiles` for ART -> DATA (no new GDScript art tool), bridge now / gRPC `ModelService` later, and an 8-step falsifiable ledger. No code changed; `Difficulty: L` on the ticket | `done` (design delivered and gated 98/100; implementation steps tracked in TDD section 8) | TDD_Model-Migration-Rust, issue #149, code docs/SESSION-CHECKPOINT.md |

## This Session (2026-11-25) — Slope conversion feature request

| # | Item | Status | Doc |
|---|---|---|---|
| TS83 | (#178) **Feature request to convert the right and left 30-degree grass slope `TileSetGrouping` resources into world tile sets.** Expand each group into grid tiles at the configured pixel size, derive greyscale silhouette collision alpha, overlay it on the regenerated resources, and save both as default terrain in a world bundle. `Difficulty: L`. Refined 2026-11-26 into a two-phase preprocessing tool: clean and crop the source sheet, clear grid lines to air, rescale to configured tile multiples, guess the air mask for human repair, then emit JSONC tile metadata for Rust after sign-off. Implementation was tracked by issue #239 and is now built and verified: 16 generated PNGs, both `.tres` groupings and a 30-entry catalog in `editor/default_package/`; 18 Rust tests and five headless slope suites exit green. Published to `trunk` and `master`; issues #178 and #239 closed 2026-11-27 with closing comments citing this design page. | `implemented` (verified 2026-11-26; closed 2026-11-27) | issues #178 and #239, TDD_Collision-Map-Tooling §10 and §10.5, code `AGENTS.md` side note recorded 2026-11-24 |
