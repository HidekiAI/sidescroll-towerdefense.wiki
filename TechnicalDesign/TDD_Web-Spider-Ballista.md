# TDD: Web-Spider Ballista — a tower that launches web

> **Status**: Design spec only — not implemented. No code or schema changes yet.
> **Related**: `crates/sstd-core/src/entity.rs`, `editor/scripts/entity_editor.gd`, `editor/schemas/entity_defs.schema.json`
> **Root design source**: user concept — "a ballista that is really a giant-spider, that launches web that will freeze enemy or clogs enemy tower."
> **Main design doc**: [Tower Defense Side-Scroller - Design Doc](Tower%20Defense%20Side-Scroller%20-%20Design%20Doc.md)

## 1. Concept

A **web-spider ballista** is a `tower`-class defensive entity whose body is a giant
spider. It does not fire bolts like the vanilla `ballista`. Instead it **spits web**,
and the web has **two distinct effects depending on what it hits**:

| Hit target | Effect | Gameplay consequence |
|---|---|---|
| **Enemy** (organic/mobile unit) | **Freeze** | Enemy is snared/stunned — cannot move or act for the web's duration. |
| **Enemy tower / structure** | **Clog** | Enemy tower is jammed — its own attack is disabled (fire rate = 0) for the web's duration. |

Design intent: web is a **crowd-control net**. It does little or no direct damage; its
value is tempo — it buys time against rushers and neutralizes dangerous enemy
artillery. Counterplay tension: web is useless against non-stationary projectiles and
does not stop already-fired bolts.

## 2. Terms

| Term | Definition |
|---|---|
| **Web projectile** | A `projectile`-class instance the spider launches; on impact it applies an effect. |
| **Web debuff** | The applied effect: `freeze` on mobile/`enemy` targets, `clog` on `tower`/`structure` targets. |
| **Freeze** | Movement + action suppression on a mobile/organic enemy for a fixed duration. |
| **Clog** | Attack suppression on a stationary tower/structure for a fixed duration. |

## 3. Trigger → effect dynamics

`trigger_target → effect`

* `organic enemy (mobile)` → `freeze`
* `enemy tower / structure (stationary, hostile)` → `clog`
* `projectile / vehicle / friendly` → **no effect** (web passes through / splats harmlessly)

## 4. Where this lives in the engine today (gaps)

The engine already models hostile-unit mechanics in `crates/sstd-core/src/entity.rs`:
modifier slots include a **`status`** slot for towers and enemies
(`allowed_modifier_slots`, `entity.rs:110-138`), and there is a `ModifierDef` with
`duration_sec` and `max_stacks`, plus `InstanceStatus` for per-instance state.

Gaps that make this spec impossible to express with the current editor schema:

1. `entity_defs.schema.json` has `additionalProperties: false` and **no
   projectile-on-hit / status-effect field** — `projectile_type` is a free string
   (`"arrow"`, `"bolt"`, `"boulder"`, `""`) with no on-hit effects.
2. `EntityDefEditor` (Rust) has `#[serde(deny_unknown_fields)]` and mirrors exactly
   the editor schema — no debuff/status fields.
3. There is no per-hit *conditional* effect (target-class decides effect).

## 5. Proposed def (design only, not added)

When implemented, a def shaped like this would express the concept:

```json
{
  "key": "web_spider_ballista",
  "class": "tower",
  "width_tiles": 1.0,
  "height_tiles": 2.0,
  "max_hp": 700,
  "speed_pps": 0,
  "attack_range_tiles": 7,
  "attack_power": 0,
  "element": "ice",
  "action_cooldown_ticks": 150,
  "projectile_type": "web",
  "requires_ground": true,
  "requires_ceiling": false,
  "on_hit": {
    "effects": [
      {"target": "enemy",        "effect": "freeze", "duration_ticks": 240, "max_stacks": 1},
      {"target": "hostile_tower", "effect": "clog",   "duration_ticks": 180, "max_stacks": 1}
    ]
  }
}
```

### Field-by-field rationale

| Field | Value | Why |
|---|---|---|
| `attack_power` | `0` | Web is CC, not damage. |
| `element` | `ice` | Matches the freeze identity (mild DPS/visual tint possible later). |
| `projectile_type` | `"web"` | New projectile visual; on-hit behavior driven by `on_hit`. |
| `on_hit.effects[].target` | `enemy` / `hostile_tower` | **Tag-based targeting** — the effect is chosen by the *target's* class, not the shooter's, which is the novel part vs. the vanilla ballista. |
| `effect` | `freeze` / `clog` | Two effects, one projectile. |
| `duration_ticks` | 240 (4 s @ 60 tps) / 180 (3 s) | Freeze lasts a touch longer since it only snared one enemy; clog suppresses an attacker for a meaningful window. |
| `max_stacks` | `1` | Web does not stack on the same target — reapplication just refreshes duration (prevents perma-lock). |

## 6. What "freeze" and "clog" must mean (rules)

**Freeze** on an enemy:
- Immediate: target cannot move (`speed_pps` → 0) and cannot execute its action.
- Expiry: on duration end, movement/action resume from the current position (no wage of refunded ticks).
- Refresh, not stack: a second hit while frozen extends the timer, never doubles.

**Clog** on a hostile tower/structure:
- Immediate: attacker's `action_cooldown_ticks` is ignored (treat as infinite while active); no new projectile/harvest/attack.
- Does NOT disable traps already armed or cancel an in-flight projectile at hit time.
- Expiry: cooldown resumes normally after the duration; no permanent debuff.

Two freezes/three clogs of the same rule: **never stack**, only refresh — mirrors
`ModifierDef.max_stacks`.

## 7. Validation rules (when implemented)

1. `on_hit.effects[]` must contain at least one entry; each entry must have a known
   `target` tag (`enemy`, `hostile_tower`) and a known `effect` (`freeze`, `clog`).
2. `duration_ticks > 0`, `max_stacks >= 1`.
3. Unknown target/effect tags must fail deserialization (mirror the existing
   "exact, case-sensitive values; unknown values fail" contract in `entity.rs` for
   `Element` and `EntityClass`).
4. Schema (`entity_defs.schema.json`) and the Rust `EntityDefEditor` struct must stay
   in lockstep — `additionalProperties: false` / `deny_unknown_fields` are kept.

## 8. Open questions (to resolve before implementation)

1. Should a friendly tower be cloggable by player's own web (friendly-fire off)? Default assumption: **no** — web only affects hostile targets.
2. Does web have a **travel parabola / physics** like the catapult boulder, or a straight sticky line like a bolas? Visual only — either fits the mechanics.
3. Does `freeze` also stop a target that is **mid-jump/mid-throw**? Default: yes for enemy actors classified as mobile; projectiles are immune.
4. Should the spider be a **beast** (mobile, `class: beast`) that perches as a tower, instead of a `tower` class? Pro-beast: reuse `Beast` modifier slots which already include `status`. Con: conflicts with "tower" placement semantics. Open.
5. Balance numbers (range 7, cd 150, freeze 4 s, clog 3 s) are **strawman** — tune in the simulator before specializing.

## 9. No-action guard

This doc is **design only**. Nothing in `entity_editor.gd`,
`entity_defs.schema.json`, or `crates/sstd-core/src/entity.rs` is modified by this
spec. Implementation begins via a new issue when the concept is green-lit.