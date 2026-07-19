# TDD: Scenario Builder

> **Placeholder** — structure and open questions defined; details to be filled in.

## What is a Scenario?

A scenario is a **playable encounter** — a sequence of waves on a set of screens, with completion requirements that unlock the next stage. Each scenario has an associated `stage_unlock` value used by `Screen.stage_unlock` to gate access.

## Key Concepts (To Define)

### Wave System
- How many waves per scenario?
- Wave composition: enemy types, count, spawn timing
- Difficulty scaling: how swarms adjust per wave (budget-based? fixed roster? hybrid?)
- Wave variants: normal, boss, surprise, timed

### Completion Requirements
- Clear all waves?
- Protect a target?
- Survive N seconds?
- Kill boss?

### Stage Progression
- Stage = count of completed scenarios? Or explicit numbering?
- `stage_unlock` on Screen = minimum stage required to access that screen
- Can a scenario have multiple stages? (e.g., revisit on higher difficulty)

### Relationship to Existing Systems

| System | Link |
|--------|------|
| [TDD_AI-Director](TDD_AI-Director) | Wave composition, budget-based spawning, roster gating |
| [TDD_Map-World](TDD_Map-World) | Screen layout, roads, `stage_unlock` on screens |
| [TDD_ExP-System](TDD_ExP-System) | Rewards on completion |
| [TDD_GM-Config](TDD_GM-Config) | Tuning parameters (wave count, spawn rates, etc.) |

## Open Questions

| # | Question | Options |
|---|----------|---------|
| **S1** | Is stage = completed scenario count, or explicit numbering? | A: Count-based (auto) / B: Explicit (designer sets) |
| **S2** | Can a scenario be replayed at higher difficulty? | A: No / B: Yes (hard mode waves) |
| **S3** | Are waves defined per-scenario or per-screen? | A: Per-scenario (wave progresses across screens) / B: Per-screen (each screen has own wave) |
| **S4** | Completion requirements — single type or composable? | A: Single (clear all waves) / B: Composable (clear + survive + protect) |