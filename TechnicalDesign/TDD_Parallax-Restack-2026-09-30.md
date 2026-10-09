# Discussion: Parallax Restack Decision Record (2026-09-30)

> Decision record for the [#68](https://github.com/HidekiAI/sidescroll-towerdefense/issues/68)
> restack. The resulting specification is
> [TDD_Parallax-Background](TDD_Parallax-Background); this page records *why* each call
> was made, including the calls that went against the obvious default.

Status: decisions taken; the `Parallax2D` node contract (section 1) was dropped on 2026-10-09
by [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling); the self-generated art (2.1) and the
5+1 stack (2.2) still stand. Related: issue #68, the
`TODO.md` row TS71, and the code repo's `docs/PLAN-2026-09-30-parallax-tutorial-stack.md`.

---

## 1. The decision that forced everything else

**The official 2D Parallax tutorial was adopted as the node/mechanism contract, and it
cannot supply art.** Verified four ways on 2026-09-30:

1. The rendered page and the raw `tutorials/2d/2d_parallax.rst` reference only
   `img/2d_parallax_*.webp` screenshots plus one `.webm`. No zip, no sample project, no
   asset section.
2. The `tutorials/2d/img/` listing in `godot-docs` contains exactly those 15 images.
3. The page's original pull request (#9587) names no asset source.
4. `godotengine/godot-demo-projects` `2d/` has no parallax demo.

The page was added 2024-07-08 and no revision has ever carried an asset bundle.

This split is the useful part: the tutorial's *pitfall* sections (sizing, positioning,
repeat) are documented failure modes with fixes, so following them removes a class of
guesswork that the previous hand-built scene had already walked into twice.

## 2. Decisions

### 2.1 Art is generated in-repo, not sourced

Alternatives considered:

| Option | Why not |
|---|---|
| CC0 pack from the asset library (e.g. a Sunny-Land-style set) | @me's standing decision: SSTD is a deliberate exercise in working with an LLM as the only co-developer. External art means dependencies and licence review, and the goal is to prove the mechanism, not to ship a look |
| Crop the tutorial's screenshots | Lossy, and the licence position on the docs' own artwork is not ours to grant |
| Keep the video-sliced layers | They came from a gitignored local-only MP4 (issue #74), so a fresh clone can neither reproduce nor verify them. An artifact whose provenance a contributor cannot check is worse than a plain one |

**Chosen:** a new `tools/gen-backdrop` crate emitting the layers from a wrapping
value-noise lattice. Revisit only if @me asks for external art.

**Consequence recorded honestly:** the first generated pass is deliberately
neutral and palette-agnostic. It is a mechanism demonstration and will not match the
palette table in [GDD_Art-Direction](GDD_Art-Direction#parallax-background). Palettes
are applied later by re-tinting the same layers, so the layer count and factors never
diverge from the TDD.

### 2.2 The layer count went 3 -> 5, plus a foreground

The tutorial's five-layer ladder is a better depth progression than the previous three,
and it costs nothing: 5 backdrop + 1 foreground is 6 of the 7-layer cap. The
horizontal factors are the tutorial's published values verbatim (0.1 / 0.2 / 0.3 /
0.5 / 0.7); the y factors are scaled to ~0.85x because the issue requires both axes and
the tutorial's own values are horizontal-only (`(x, 1)`).

The foreground plane uses a factor **above 1** (1.30). That is the tutorial's "appear
closer to the camera" case, and it is why the plane is drawn in front of the tile layer
rather than behind it. It is deliberately excluded from `biome_backdrop_layers`, whose
schema CHECK bounds factors to `[0,1]`; a biome backdrop row can never express a
foreground.

### 2.3 The old art is deleted, not kept as a fallback

Ten tracked PNGs, 12 MB on disk (plus 3 `.import` files). The root `assets/backdrop_layers/` copy is read by **no
code** — only an old wiki replay command referenced it — so removing it is pure
duplicate cleanup. The `*_strip_x5.png` collision strips are the one real loss: they
made the near band tile-backed and collidable. A collidable near band is a future
image-to-tiles import, not a restoration, and worlds that already imported those cells
keep their collision because the cells live in the world package, not the PNG.

### 2.4 `tools/slice-layers` is kept, documented as one-off

@me's decision. The tool was good work and the flow-not-ML reasoning still holds, but
its input is unreproducible from a clean clone, so it cannot be the normal path. Its
`README.md` now states that plainly instead of leaving it looking live in
`AGENTS.md`.

## 3. What reading the tutorial against the existing code exposed

Both of these were found by *reading* the scene file against the tutorial's rules, not
by running anything. The parallax probe had been GREEN for weeks.

1. **`main.tscn` sets `BackdropStrip` to `visible = false`.** The parallax has never
   rendered in the app. `probe_parallax_scroll.gd` exits 0 because it reads static node
   properties (`camera.position.x`, `near.scroll_scale.x`) and never instantiates the
   scene. This is the concrete cause behind the long-standing "runtime rendering
   unverified" note.
2. **`backdrop_preview.tscn` centers every `Sprite2D` on the `(0,0)` crossing and sets
   no `repeat_size`.** The tutorial's *Poor positioning* section calls exactly this the
   mistake that leaves the infinite-repeat canvas only partly covered.

Generalisable lesson, and the reason it is written down: **a test that asserts only
static properties can be GREEN while the feature is entirely absent from the screen.**
The replacement test asserts visibility on the instantiated scene tree, and every claim
in the new test suite carries a mutation that must redden it.

## 4. Screen geometry is derived, not chosen

60 x 33 tiles at 32 px = a 1920 x 1056 gameplay screen; `project.godot` sets the window
viewport to 1920 x 1080. Authoring layers 1:1 at 1920 wide means nothing is scaled and
nothing blurs, so the tutorial's two escape hatches (scale the node, scale the children)
are unnecessary. Vertical coverage is overscan plus a 240 px camera-y clamp rather than
a vertical `repeat_size`, because a vertical repeat leaves empty blocks above and below
a horizontal-only stack (the tutorial's own *Repeat times* caveat).

## 5. Explicitly not done

- **Split-screen visibility** (`visibility_layer` + `Viewport.canvas_cull_mask`,
  tutorial *Split screen*). SSTD has no split screen. Recorded in the TDD so the escape
  hatch is known when one arrives.
- **Runtime DB binding** for `biome_backdrop_layers`. Still v2; the editor's static
  compositor is the current path, as before.
- **Biome palettes.** The re-tint pass is separate and later.
- **The legacy single-screen `.json` layer round-trip gap** (TDD §4.2 known gap). It is
  pre-existing, unrelated to this restack, and deliberately filed as its own follow-up
  rather than bundled into a change that already touches the layer art.
