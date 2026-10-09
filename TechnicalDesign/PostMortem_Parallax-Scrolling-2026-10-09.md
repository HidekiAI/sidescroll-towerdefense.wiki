# Post-mortem: Parallax and Scrolling Redesign (2026-10-09)

> **TL;DR:** Four attempts to get parallax on screen (#68, #89, #88/#98, #101) each fixed the
> previous symptom inside Godot's `Parallax2D` and found a new one. This run evaluated all four,
> then wrote [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling): one owned parallax function, the
> same in the editor and the game. Design only, no code was changed. Updated as the work
> progresses (living log), detail below.

Status: **IN PROGRESS** (living document, updated after every step).

---

## 1. Scope and rules of this run

| Item | Value |
|---|---|
| Asked by | @me, 2026-10-09 |
| Deliverable | a TDD for 2D parallax + scrolling, editor and game, based on the GDD |
| Allowed | edit GDD and TDD wiki pages |
| Not allowed | any change to the code repo (read-only) |
| Quality loop | `rsi-feedback-agent`: independent critic scores 1-100, pass at 90, up to 5 iterations |
| @me decisions | editor zooms, game stays 1:1; editor scrolls freely across the whole world with live parallax |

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

## 3. Work log

| Step | What | Pages touched |
|---|---|---|
| 1 | Evidence gathered: code + ticket audit, GDD requirement extraction | none (local notes) |
| 2 | Evaluated approaches A-D and four engine options; decision: Godot 4.7 + owned parallax | new: TDD_Parallax-Scrolling.Evaluation |
| 3 | Wrote the parallax function: anchor registration, repeat copies, edge fills, zoom; worked examples for #88 and a two-row map | new: TDD_Parallax-Scrolling.Math |
| 4 | Wrote the data model: stack.json, backdrop.json binding, three-name split, validation, migration table | new: TDD_Parallax-Scrolling.Data |
| 5 | Wrote GDD traceability table and test plan (Rust U1-U9, Godot G1-G4, screenshot S1), each with its mutation | new: TDD_Parallax-Scrolling.Verification |

## 4. Page changes (before vs after)

| Page | Before | After |
|---|---|---|
| TDD_Parallax-Scrolling (+ .Evaluation, .Math, .Data, .Verification) | did not exist | new main spec and four sub-pages |
| TDD_Parallax-Background | sole spec; `Parallax2D`, 240 px clamp, `biome_backdrop_layers` | banner: which sections still apply, which are replaced |
| TDD_Parallax-Depth | section 7 name clash **Open** | **Resolved**: `parallax_depth` / `draw_order` / tile `z_depth` |
| TDD_Parallax-Restack-2026-09-30 | "implementation pending" | status: `Parallax2D` contract dropped; art and 5+1 stack stand |
| GDD_World-Layout | no main-camera rule (follow was only implied by the minimap) | **Camera** bullet: 1:1, follows on both axes, stops at map edges, teleport cuts, sun still |
| GDD_Art-Direction | sun only as palette text | sun and moon stay put; no visible layer edge on tall maps; link to the new TDD |
| TDD_Map-World, TDD_GM-Config | "24px for UI border" | 24 px is the overhang into the next row (matches GDD_World-Layout) |
| Home | no entry | rows for the new TDD and this post-mortem |

## 5. Critic scores per iteration

| Iteration | Critic model | Score | Main deficiencies |
|---|---|---|---|
| 1 | haiku | 72 | section sign stored as broken bytes; post-mortem unfinished; G1 checks recorded values, not pixels; traceability gaps (minimap, editor, physics rows); editor bounds stated two ways; invented layer placements called a migration; zoom not applied to the tile period; no input/resize/HiDPI design; GDD camera rules added without an @me decision |

## 6. Still open

Filled in at the end of each iteration.
