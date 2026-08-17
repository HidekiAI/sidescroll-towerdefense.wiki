# TDD: Simulator Service Contract (placeholder)

> **Status**: PLACEHOLDER / design direction only (recorded 2026-08-17). Not
> implemented — no simulator crate, no `sstd-headless` binary, no protobuf
> contract exist yet. `simulator.tscn` + `editor/scripts/simulator.gd` is a
> 4-line stub.
> **Related**: `.opencode/AGENTS.md` "gRPC Integration" §2 (Simulator gRPC,
> port 50052), `TDD_gRPC-Architecture.md`, issue [#40](https://github.com/HidekiAI/sidescroll-towerdefense/issues/40)
> (service-contract + EditorState), issue [#51](https://github.com/HidekiAI/sidescroll-towerdefense/issues/51)
> (bridge boundary work that motivated the boundary decision).

## TL;DR / direction (2026-08-17)

**The Simulator tab in the editor is a pure gRPC client.** The deterministic
simulator is a Rust process, not a godot-rust class:

- Sim state + stepping live entirely in a Rust process (`sstd-headless` per
  `TDD_gRPC-Architecture`). Deterministic and isolated from the Godot main loop;
  the SAME Simulator gRPC server (port 50052) serves the editor tab, batch eval,
  AI training, and headless CI.
- API shape is chunky round-trips (`step N ticks / inject entity at tile / query
  world state + combat log`) — loopback gRPC latency is negligible, so the
  in-process-FFI argument that justified `SstdBridge` for per-frame byte-diff
  loops does NOT apply to the sim.
- The sim owns its world state in Rust — no shared
  `Arc<RwLock<EditorState>>` on this tier (that gap stays scoped to the Editor
  gRPC tier, #40).
- **Known caveat to resolve at implementation**: Godot `HTTPClient` is HTTP/1.1
  and cannot speak gRPC (HTTP/2). The Godot tab needs a hop, one of:
  (a) a tonic **client** hosted inside `sstd-editor-bridge`
      (`SstdBridge.step_sim(...)`, gRPC inside the FFI layer); or
  (b) a second JSON-over-unix-socket/WebSocket transport face on
      `sstd-headless` (consistent with #40's transport-agnostic framing).
  Decision deferred until implementation.

## Why the boundary is gRPC here (contrast with SstdBridge)

| Boundary | Transport | Why |
|---|---|---|
| Editor hot loops (tile byte-diff, A3, prune) | godot-rust FFI, in-process | millions of per-frame calls; must share memory |
| Simulator (step/query) | gRPC 50052, loopback | chunky coarse calls; determinism + headless reuse dominate |
| Editor headless API | gRPC 50051 (future, #40) | external editors / pipelines / LLM agents |

## Placeholder sections (TBD when implemented)

- [ ] Protobuf contract: `SimService` RPCs (Step, InjectEntity, QueryWorld,
      QueryCombatLog), message schemas, versioning.
- [ ] Determinism guarantees: fixed tick semantics, RNG seeding, no wall-clock
      coupling, replay/hash of a run.
- [ ] `sstd-headless` binary layout; process lifecycle (spawn-on-open vs
      attach-to-running), port discovery, Unix-socket vs TCP choice.
- [ ] Godot tab client: transport face decision (a) vs (b); render loop; step
      cadence; pause/rewind UX.
- [ ] EditorState coupling: what the tab needs from the Editor gRPC tier
      (world.json substrate) vs what the sim owns independently.
- [ ] Testing: batch harness over the same server; deterministic replay tests.
