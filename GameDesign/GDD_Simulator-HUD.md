# GDD: Simulator HUD — WASD Hint & Health Indicator

> Status: Draft  
> Ref: [Issue #122](https://github.com/HidekiAI/sidescroll-towerdefense/issues/122)  
> TDD: [TDD_Simulator-Ground-Walk](TDD_Simulator-Ground-Walk) §Additional UI indicator  
> Code: `editor/scenes/world_view.tscn` (`WalkHint`, `HealthLabel`), commit `54f0670` on `local/fix/walker-framing`.

## 1. Purpose

The Simulator tab walks a deterministic avatar on a ground table. New players need to know **which keys drive the avatar** (WASD) and **what the avatar's current status is** (health). Both are pinned as small readouts on the Simulator viewport so they stay visible during camera pan/zoom.

## 2. Readouts

| Readout | Value | Position | Style |
|---|---|---|---|
| `WalkHint` | "Use WASD to move avatar" | Bottom-left | Translucent black panel (`StyleBoxFlat`, 45% alpha, radius 4), 14pt font, ignores mouse |
| `HealthLabel` | "HP 100" | Top-right | Same translucent panel, 14pt font, right-aligned, ignores mouse |

Both labels use `mouse_filter = 2` (IGNORE) so they never swallow pointer input intended for camera pan/zoom. Both are declared after `SubViewportContainer` in the scene tree so they draw over the game canvas. No explicit width/height is set; each sizes to its text via `grow_vertical`/`grow_horizontal` anchored on the far edge.

## 3. Health System — Placeholder

`HealthLabel` currently shows the static string "HP 100". No health system is wired to the avatar yet; there is no damage, healing, or HP storage in code. The readout exists to pin its **position and style** now so that wiring real HP later is a text assignment (`_health_label.text = "HP <n>"`), not a layout change.

## 4. Input Mapping — WASD

WASD (and arrow keys) move the avatar horizontally in the Simulator. The mapping itself is defined in `world_view.gd` (`_walk_input.move_x` from A/D or left/right arrows) and is **not** part of this GDD beyond the hint text. The hint labels the mapping for players; a full remapping UI is deferred.

## 5. Out of Scope

- Health bar (graphical, not text)
- Damage/repair mechanics
- Key remapping UI
- Health readout tied to a live value (placeholder text only)
- Status effects, buffs, debuffs

## 6. Related

- [TDD_Simulator-Ground-Walk](TDD_Simulator-Ground-Walk) — avatar walker, ground table, HUD tech details
- [GDD_Character-Roster](GDD_Character-Roster.md) — hero avatar definition (health may move here when wired)
