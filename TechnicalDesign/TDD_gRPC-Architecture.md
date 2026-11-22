# TDD: gRPC Architecture — Three-Context Design & CCMV

## Overview

SSTD runs **three independent gRPC service contexts**, each on a separate localhost port. They share the same Rust backend but serve different consumers and have independent state and lifecycle.

```
┌──────────────────────────────────────────────────────┐
│                   sstd-headless / sstd-editor          │
│                                                        │
│  ┌──────────────────┐  ┌──────────────────┐           │
│  │  Editor gRPC      │  │  Simulator gRPC   │           │
│  │  (port 50051)     │  │  (port 50052)     │           │
│  │  Arc<RwLock<      │  │  own SimState     │           │
│  │   EditorState>>   │  │  no display       │           │
│  └────────┬─────────┘  └────────┬─────────┘           │
│           │                     │                      │
│  ┌────────▼─────────────────────▼─────────┐            │
│  │         Rust Data Model                 │            │
│  │  (CCMV: Config → Control → Model → View)│            │
│  └────────▲────────────────────────────────┘            │
│           │                                             │
│  ┌────────┴─────────┐                                   │
│  │  Game gRPC        │                                   │
│  │  (port 50053)     │                                   │
│  │  own WorldState   │                                   │
│  └──────────────────┘                                   │
└──────────────────────────────────────────────────────┘
```

---

## 1. Editor gRPC (port *TBD*, e.g. 50051)

Bridges external editors (custom tile editors, Aseprite→SSTD pipelines, CI scripts) to the editor backend. All operations go through the shared `Arc<RwLock<EditorState>>` — same validation, same CCMV constraints as the Godot editor UI.

- Import/validate terrain types, entity defs, screen files
- Query grid config, dimension compatibility
- List/export current editor state
- Follows the same bridge API shape as `SstdBridge`

### EditorRemote — future consideration (NOT implemented)

*Deferred possibility, captured only in case future paths cross (#40/#56 E2E). Not
a current-implementation commitment; no `sstd-grpc` server ships today.*

If remote E2E of the Godot **GUI editor** features (map / tile / terrain / editor)
were ever wanted, the viable shape is an **EditorService gRPC server embedded in
the editor process** (via the godot-rust `SstdBridge` hosting `tonic` on the
editor port), exposing *editor/data operations* — the same ops the GUI calls —
**not** UI-widget automation:

- GUI = thin renderer over the same operations the service exposes; tests drive
  the service and see identical behavior.
- Thread contract (the hard part): tonic workers run off the Godot main thread;
  RPC handlers must enqueue a **deferred calls onto the Godot main thread**,
  apply against the live state (same `screen_store`/`_tile_images`/catalog), then
  reply through a channel. 1 op/frame natural serialization; Result/union replies.
- Rationale for refusing the alternatives: OS GUI automation (brittle, needs X),
  and browser/WASM drives a divergent bridge-less build (native `.so` can't load
  in WASM — see #56).
- The simulator stays a **separate headless process** (port 50052), not embedded.
- Tracked as deferred feature issue #58; unblocks #56's EditorService coverage.

---

## 2. Simulator gRPC (port *TBD*, e.g. 50052)

Controls the deterministic simulator for batch evaluation, AI training, headless testing.

- Step simulation N ticks
- Inject entity at tile position
- Query entity state, world state, combat log
- No display/rendering — pure data in/out

---

## 3. Game gRPC (port *TBD*, e.g. 50053)

Runtime game interaction — multiplayer coordination, external AI opponents, spectator clients.

- Query game state
- Submit action (place entity, trigger ability)
- Stream game events

---

## 4. Shared Architecture

- All three run on background tokio threads in the same process (or in `sstd-headless`)
- Each has its own proto service definition, combined in a shared `sstd-grpc` crate
- Editor gRPC shares `Arc<RwLock<EditorState>>` with the Godot bridge
- Simulator/game gRPC have their own state (world state, sim state)
- No auth/API keys — localhost-only by default; expose to network only via explicit config
- `sstd-headless` binary starts all three servers without Godot UI

### 4.1 GDScript interop boundary (GDExtension now, gRPC/remote later)

gRPC contexts are external service boundaries. In-process GDScript <-> Rust calls use the
GDExtension bridge (`SstdBridge` `#[func]`/mpsc) and are not gRPC; they may still map to
the same service contract.

* **Mandatory wrapper/proxy layer in GDScript:** any call site that is intended to invoke
  Rust (direct bridge call today, or a future gRPC/remote hop) MUST be wrapped in a stable
  GDScript function. Call sites must not embed transport details (`has_method`, `call`,
  JSON encode/decode, gRPC client setup) directly in gameplay/editor flow.
* **Rust not implemented yet:** implement the wrapper body in GDScript with the intended
  contract as a stub/proxy. Keep behavior deterministic and testable.
* **Rust implemented/exposed:** replace only the wrapper body to delegate to Rust through
  the selected transport (GDExtension bridge, gRPC hop, or another face). Keep wrapper
  name/signature/call sites stable unless the contract changes.
* **Why:** transport can change (in-process bridge vs gRPC service), but editor/gameplay
  call sites should remain stable and reviewable. This is the required abstraction seam
  for GDScript/Rust interop.

---

## 5. CCMV Constraint

All gRPC services must honor the **Config-Control-Model-View** (CCMV) architecture:

1. **Config** — every operation is validated against `sstd_config.sqlite3` config constants first
2. **Control** — validated request is dispatched through the Rust control layer
3. **Model** — processed through the Rust data model (game state, editor state)
4. **View** — returned as structured data (never as raw display state)

External tools bypassing CCMV (e.g., writing config values directly without going through the population system) **must be rejected at the gRPC layer**.

### Why CCMV?

- **Consistency** — all state mutations go through the same validation path regardless of source (UI, gRPC, script)
- **Auditability** — every mutation passes through the control layer where it can be logged/validated
- **Security** — no backdoor paths for external tools to corrupt game state

### Relationship to Agent-Action Architecture

The [Agent-Action Architecture](TDD_Agent-Action-Architecture) defines the 8 logical services (EntityService, BehaviorService, etc.) that agents use to interact with the game. The three-context gRPC architecture here is about **deployment boundaries** — which services are available on which port to which consumers.

| Context | Logical Services Exposed | Consumers |
|---------|------------------------|-----------|
| Editor gRPC | EditorService, ConfigService | External editors, CI scripts, Aseprite pipeline |
| Simulator gRPC | EntityService, BehaviorService, MetaService | Batch eval, ML training, headless tests |
| Game gRPC | All 8 services | AI agents, multiplayer clients, spectator tools |
