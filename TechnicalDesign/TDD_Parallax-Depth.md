# TDD: Parallax Signed Depth (`parallax_depth`, formerly `z_depth`)

> **Renamed 2026-10-09.** The field this page derives is now `parallax_depth`
> ([TDD_Parallax-Scrolling.Data](TDD_Parallax-Scrolling.Data) section 2), because `z_depth`
> already names the tile overlay depth (`-1/0/+1`). The page body keeps the old name as written
> history: read every `z_depth` below, except the tile `z_depth` in section 7, as
> `parallax_depth`. The formula and the migration table are unchanged; section 4 was revised on
> 2026-10-11, when the bare token `"inf"` was superseded by a tagged object.

> Technical spec for issue #91: replace the six hand-authored `scroll_scale` rate pairs with a
> **signed** `z_depth` per layer plus a `vertical_damping`, from which the rate is derived.
> Authored before any code (documentation-first).
>
> **TL;DR:** `z_depth = 0` means the layer scrolls exactly with the viewport. Positive
> `z_depth` is further away and therefore slower; negative is closer and therefore faster. The
> rate is `scroll_scale.x = 1 / (1 + z_depth)`, so a body at infinity is the reachable value
> `+infinity` rather than a bare `0` with no explanation. Migration is lossless — every one of
> today's twelve rates is reproduced exactly. Detail and the derivation below.

---

## 1. Intent

[TDD_Parallax-Background](TDD_Parallax-Background) §2 authors each layer's `scroll_scale`
directly, and its sign convention is already correct: "Per-axis speed multiplier; `<1` further,
`>1` nearer, `0` locked" (its §3.1 table). What that page does not have is the *invertible*
parameterization — a number an author writes whose **meaning** is distance, from which the
rate is derived rather than restated.

The six rates (`0.10 / 0.20 / 0.30 / 0.50 / 0.70 / 1.30`) are therefore justified only by
observation. Nothing in the schema records *why* the sky is `0.1`, so nothing prevents the next
edit from breaking the ordering, and nothing lets a layer state "I am at infinity" — which is
exactly what a sun or moon needs and currently has no way to express (see #90).

Two requirements from #91, both accepted 2026-10-03:

1. **Zero must be meaningful.** A layer at the play plane must scroll 1:1 with no special
   case, so `z_depth = 0` is the neutral value.
2. **Depth must be signed.** Layers nearer than the play plane are a real part of the stack —
   `Foreground` at rate `1.30` is one — so negative depth is a first-class case, not a
   workaround.

---

## 2. The relation

Apparent lateral shift of a point at depth `Z` when the camera translates by `X` is the
pinhole projection `x_screen = f * X / Z`. So a layer's screen motion, relative to a reference
plane at depth `Z_ref`, is `Z_ref / Z_layer`.

Writing depth as a signed offset *from* that reference plane, in units of the reference plane's
own distance:

```
Z_layer = Z_ref * (1 + z_depth)
```

the rate follows by substitution:

```
scroll_scale.x = Z_ref / Z_layer = 1 / (1 + z_depth)        domain: z_depth in (-1, +infinity)
```

`Z_ref` cancels, so it is a free choice of unit and never needs to be stored. That is the point
of anchoring the zero at the play plane: the schema stores a ratio, not a distance, so nothing
depends on what a "metre" is here.

### 2.1 Sign convention

| `z_depth` | `scroll_scale.x` | meaning |
|---|---|---|
| `-0.2308` | `1.3` | nearer than the play plane; moves faster than the scrub |
| `0` | `1.0` | **at the play plane; moves 1:1** |
| `0.4286` | `0.7` | nearer than the backdrop, slower than the scrub |
| `9` | `0.1` | ten reference-distances further back |
| `+infinity` | `0` | at infinity; does not move |

Two properties of this form are load-bearing:

- **Zero is the neutral value.** `z_depth: 0` yields exactly `1.0` with no branch, no sentinel
  and no default. A layer belonging to the play plane needs no special treatment.
- **Infinity is reachable in one direction only.** Rate `0` occurs at `z_depth = +infinity` and
  nowhere else, so "this layer does not move" has exactly one spelling (§4).

### 2.2 The excluded point is physics, not a schema wart

The domain is open at `-1`, and `z_depth = -1` divides by zero. That is not a limitation to
work around: `z_depth = -1` means `Z_layer = 0`, a layer sitting **at the camera**, where
parallax rate is genuinely undefined. The validation rule therefore reads as physics — *a layer
must not be at or in front of the viewport plane* — rather than as an arbitrary numeric bound.
This is the reason to prefer this form over a log-distance one (§6).

---

## 3. The vertical axis

Vertical parallax in a sidescroller is a **camera-height** choice, not a distance. So `z_depth`
drives the horizontal rate alone, and a separate artistic factor carries the vertical one:

```
scroll_scale.x = 1 / (1 + z_depth)
scroll_scale.y = scroll_scale.x * vertical_damping
```

One physical quantity drives both axes; the artistic choice stays where it belongs. Two
alternatives were considered and rejected:

| Alternative | Why rejected |
|---|---|
| Separate `z_depth_x` and `z_depth_y` | Two fields sharing one name would mean two different physical things, and `z_depth_y` is not a depth at all — two more magic numbers with a physical-sounding name. |
| One `z_depth`, no damping | Locks every layer's vertical parallax to its horizontal rate, forfeiting the both-axes requirement [TDD_Parallax-Background](TDD_Parallax-Background) §1 states. |

`vertical_damping` is per layer and is **not** constant — it drifts from `0.80` to `0.885`
across the six layers (§5). A single shared default would be an approximation, so these are
authored values.

---

## 4. Infinity, and why the representation matters

JSON has no `Infinity` literal, so `z_depth` needs an explicit in-band spelling for "at
infinity". **Revisited 2026-10-11** (user directive): the token was superseded by a tagged
object, so the reader never infers the variant from the JSON value's own type. Adopted:
`{ "kind": "finite", "value": n }` and `{ "kind": "infinite" }`; a unit variant writes no
`value` key (verified against serde 1.0.229).

| Candidate | Assessment |
|---|---|
| `"z_depth": "inf"` | Adopted 2026-10-09, superseded 2026-10-11. Obviously deliberate, survives any JSON parser, and lets a validator reject every other non-numeric value. Retired because a bare string is parsed and compared to a constant, the text token must be respelled at every site that reads or reports it, and a stale one states a falsehood silently. |
| `null` | Rejected — indistinguishable from "field omitted", which is the mistake this design exists to prevent. |
| A large finite number | Rejected — silently approximate. `1e9` still moves the sun. |
| `{ "kind": "finite", "value": n }` / `{ "kind": "infinite" }` | **Adopted 2026-10-11.** The tag states the variant, so a number can never be mistaken for a body at infinity; the token follows the Rust variant names, so respelling is one edit; a wrong tag fails with an unknown-variant error that names what it saw. Cost: one extra map and key per layer, load-time only. |

Derived rate is `scroll_scale.x = 0`, which
[TDD_Parallax-Background](TDD_Parallax-Background) §3.1 already specifies as `locked`. So no new
runtime semantics are introduced: a body at infinity becomes the `infinite` tag and stops moving.

This was the concrete blocker behind #90. That issue carries the measured evidence that the sun
scrolls a third of a screen width and can tile; this page carried the schema that makes the fix
expressible. The tagged `parallax_depth` field is now emitted in `stack.json`, so **#90 stays
open for the sun-art and runtime fix, not for the schema field.**

---

## 5. Manifest schema and migration

### 5.1 Per-layer fields

`editor/assets/backdrop_layers/manifest.json` replaces two fields with two:

```json
{
  "name": "Sky",
  "file": "sky.png",
  "z_depth": 9,
  "vertical_damping": 0.8,
  "repeat_size_x": 1920,
  "repeat_size_y": 0,
  "z_index": 0,
  "height_px": 1320
}
```

`scroll_scale_x` and `scroll_scale_y` are **derived**, not stored. `tools/gen-backdrop` owns the
derivation; `cargo test -p gen-backdrop` is its gate.

### 5.2 Migration is lossless

`z_depth` is the inverse of the rate (`1 / rate - 1`) and `vertical_damping` is the current
`y / x` ratio, so every one of today's twelve rates is reproduced exactly and the change is a
schema migration with no visual difference:

| Layer | current `x` | `z_depth` | current `y` | `vertical_damping` | derived `x` | derived `y` |
|---|---|---|---|---|---|---|
| Sky | 0.1 | `9` | 0.08 | `0.8` | 0.1 | 0.08 |
| HighClouds | 0.2 | `4` | 0.17 | `0.85` | 0.2 | 0.17 |
| LowClouds | 0.3 | `7/3` = `2.3333` | 0.25 | `0.8333` | 0.3 | 0.25 |
| Hills | 0.5 | `1` | 0.42 | `0.84` | 0.5 | 0.42 |
| Forest | 0.7 | `3/7` = `0.4286` | 0.6 | `0.8571` | 0.7 | 0.6 |
| Foreground | 1.3 | `-3/13` = `-0.2308` | 1.15 | `0.8846` | 1.3 | 1.15 |

Note `Foreground`'s negative depth: it is the first layer that uses the sign, and it is why the
sign is required rather than theoretical.

### 5.3 Round depths would change the art — and that is a separate decision

The derived depths are fractions, not round numbers, because round depths do not map to today's
rates. Clean depths `9, 4, 2, 1, 0.5, 0` would give rates `0.1, 0.2, 0.333, 0.5, 0.667, 1.0`,
which moves `LowClouds` by 11%, `Forest` by 5% and `Foreground` by 23%.

Lossless migration is the correct default for a schema change. Re-authoring the ladder is an art
decision: it wants its own ticket and its own before/after frames, not a silent side effect of a
rename.

---

## 6. Why this form and not a log-distance one

The alternative considered was `scroll_scale.x = exp(-z_depth)`, i.e. depth as log-distance
`ln(Z_ref / Z_layer)`. It satisfies the same two properties — rate `1.0` at zero, rate `0` only
at `+infinity`.

| | Reciprocal `1 / (1 + z_depth)` | Log-distance `exp(-z_depth)` |
|---|---|---|
| Sky's depth at rate 0.1 | `9` | `2.303` |
| Conditioning for `z_depth < 0` | compressed into `(-1, 0)`: rate 2.0 needs `-0.5` | even: rate 2.0 needs `-0.693` |
| What the number means | a distance in play-plane units | a logarithm of a ratio |

The reciprocal was chosen because `z_depth = 9` reads as "ten reference-distances back", which is
a thing an author can reason about and check against the rest of the stack, and because its open
lower bound is a physical statement (§2.2). The log-distance form is better conditioned on the
negative branch, which is a real cost — but the negative branch holds one layer today, and that
layer is at `-0.23`, nowhere near the compression.

---

## 7. Naming: `z_depth`, not `depth`

[TDD_Parallax-Background](TDD_Parallax-Background) already uses `depth` for a **different**
quantity: its storage schema declares `depth INTEGER NOT NULL, -- 0..4 (L0..L4; may sub-split)`
and makes it the monotonic **compositing order**.

`z_depth` is used here to avoid the collision. The collision still deserves a deliberate
resolution rather than two fields that happen to differ: either rename the compositing ordinal,
or state in [TDD_Parallax-Background](TDD_Parallax-Background) that the two are unrelated and
must not be conflated. **Resolved 2026-10-09** by
[TDD_Parallax-Scrolling.Data](TDD_Parallax-Scrolling.Data) section 2: this page's quantity is
renamed `parallax_depth`, the compositing ordinal is `draw_order`, and `z_depth` keeps its tile
meaning (`-1/0/+1`, a third quantity that also collided). The formula on this page is unchanged.

---

## 8. Validation

The domain `(-1, +infinity)` is a real constraint that a hand-edit can violate silently — a
`z_depth` of `-1` divides by zero, and a value below it yields a negative rate, which is not a
parallax speed at all. The manifest validator is the only place that can catch either, so it
must:

- reject `z_depth <= -1`;
- reject a `z_depth` that is not the tagged object, or a finite `value` outside `(-1, +infinity)`, or an unknown `kind`;
- reject `vertical_damping` outside `[0, 1]` (it is a damping factor, not a rate);
- assert depth ordering is monotonic **among layers that declare one**, so a nearer layer cannot
  sit behind a farther one — the existing rule in
  [TDD_Parallax-Background](TDD_Parallax-Background) §2, restated in rate terms.

**Open:** whether `vertical_damping` is a required per-layer field or a manifest-level default
with per-layer override. All six values sit between `0.80` and `0.885`, so a default is
plausible; per-layer is simpler to read.

---

## 9. Scope

This schema is **independent of #89**. #89 replaces camera-driven scrolling with per-layer
`scroll_offset` writes and re-derives the framing constants; it does not change what a rate *is*.
The two interact only in that #89 makes per-layer control possible, which is the mechanism #88
will need.

Out of scope here: choosing new depths for the art (§5.3), the celestial body's placement
(#90), and the per-band stagger (#88).

Refs #90, #91