# TDD: Service Contract & EditorState — Transport-Agnostic Headless Editor API

> Tracker: [#40 — feat(a29): service-contract + EditorState model — gRPC-ready headless editor API](https://github.com/HidekiAI/sidescroll-towerdefense/issues/40)
> Status: **planning** for the broader contract and EditorState model; the EditorService subset (SwitchTab, CaptureScreenshot) is implemented and verified under #64 in [TDD_GRPC-Editor-Control](TDD_GRPC-Editor-Control)

## Overview

Goal: enable **LLM/agent control of the editor without visuals**. The editor exposes a
**service contract** (logic semantics + message shapes) and a **shared EditorState** (live
session state), independent of transport. gRPC (tonic over Unix socket / named pipe /
loopback TCP) is later just another **transport face** on that contract — the contract and
state model are the real work, so they are locked first.

```
┌────────────────────────────────────────────────────────────────┐
│                        Callers (any transport)                  │
│   Godot UI          LLM / agent tool          CI / Aseprite     │
│   (in-process)      (gRPC / UDS / pipe)       (gRPC / TCP)      │
└───────┬──────────────────┬─────────────────────────┬───────────┘
        │                  │                         │
        ▼                  ▼                         ▼
┌───────────────────────────────────────────────────────────────┐
│                 Service Contract (logic + messages)             │
│   EditorService   ConfigService   (+ future agent services)     │
│   — every RPC = validated request → control → model → View      │
│   — all payloads are JSON strings (today) or typed msgs (later) │
└──────────────────────────┬────────────────────────────────────┘
                           │
                           ▼
┌───────────────────────────────────────────────────────────────┐
│                        EditorState (shared)                    │
│    Arc<RwLock<EditorState>>                                     │
│    canonical session: current screen, tiles, placements,        │
│    terrain/entity defs, stamps, clipboard, config store         │
│    substrate: ScreenFile JSON + world JSON (the persisted form) │
└──────────────────────────┬────────────────────────────────────┘
                           │
                           ▼
┌───────────────────────────────────────────────────────────────┐
│                        sstd-core (model)                       │
│    parse / validate / serialize / ruleset, no live UI state    │
└───────────────────────────────────────────────────────────────┘
```

## Motivation

* **LLM control without visuals.** A model (or CI, or Aseprite pipeline) must drive the same
  operations the UI does — import/validate screens, place entities, set config — by sending
  messages, not by clicking.
* **Transport is cheap; contract is not.** Every one of the 14 bridge functions
  (`crates/sstd-editor-bridge/src/lib.rs`) already is `JSON-in → JSON-out` over pure
  `sstd-core`. Adding tonic servers is mechanical and can be delayed. What is *not* delayed:
  the message shapes (locking them now avoids retrofitting) and EditorState (see below).
* **Gap found.** Editor session state (`_tiles`, `_tile_data`, `_placements`, `_clipboard`,
  `_store` in `map_editor.gd` / `placement_editor.gd`) lives **in GDScript**. `sstd-core`
  holds **no** live session state. The gRPC TDD already references a shared
  `Arc<RwLock<EditorState>>` ([TDD_gRPC-Architecture](TDD_gRPC-Architecture) §1, §4) — that
  type **does not exist in code**. Building it is the multi-day cost, independent of transport.

## 1. Current Bridge API (the seed of the contract)

The existing `SstdBridge` functions define the *logic* surface. They are all
`JSON-in → JSON-out`, synchronous, and stateless (except `init_config_db`, which opens a
`ConfigStore`). They map 1:1 onto future RPCs:

| Bridge fn | JSON-in | JSON-out | Proposed service |
|---|---|---|---|
| `import_terrain_types` | terrain JSON | normalized JSON | EditorService |
| `import_entity_defs` | entity JSON | normalized JSON | EditorService |
| `import_screen` | screen JSON | normalized JSON | EditorService |
| `validate_screen` | screen JSON | `{valid, errors}` | EditorService |
| `check_dimension_compatibility` | screen JSON | `{compatible, ...}` | EditorService |
| `get_grid_config` | — | grid config JSON | EditorService |
| `init_config_db` | path | `{ok}` | ConfigService |
| `set_config_value` | key, value | `{ok}` | ConfigService |
| `get_config_value` | key | value JSON | ConfigService |
| `set_tile_set_category` | tile-set, terrain | `{ok}` | ConfigService |
| `remove_tile_set_category` | tile-set, terrain | `{ok}` | ConfigService |
| `get_tile_sets_for_terrain` | terrain | JSON list | ConfigService |
| `get_all_tile_set_categories` | — | JSON list | ConfigService |

These become the **EditorService** and **ConfigService** from the
[Agent-Action Architecture](TDD_Agent-Action-Architecture) / [gRPC Architecture](TDD_gRPC-Architecture)
service matrix. The remaining six agent services (BehaviorService, PerceptionService,
MetaService, CameraService, SimulationService/AdminService) target the **game/simulator**
contexts, not the editor.

## 2. Service Contract Shape

### 2.1 Message framing

For the planning phase the contract is typed at the **service boundary** with a simple
request/response envelope; internal payloads stay JSON strings so no `sstd-core` change is
required. A later `.proto` only needs to re-type the envelope (the logical RPCs are
unchanged):

```protobuf
// Planning-phase envelope (strawman proto skeleton — NOT committed as the final API)
syntax = "proto3";
package sstd.editor.v1alpha1;

message JsonRequest { string payload = 1; }   // JSON string (today)
message JsonReply   { string payload = 1; }   // JSON string (today)

service EditorService {
  rpc ImportTerrainTypes (JsonRequest) returns (JsonReply);
  rpc ImportEntityDefs   (JsonRequest) returns (JsonReply);
  rpc ImportScreen       (JsonRequest) returns (JsonReply);
  rpc ValidateScreen     (JsonRequest) returns (JsonReply);
  rpc CheckDimension     (JsonRequest) returns (JsonReply);
  rpc GetGridConfig      (JsonRequest) returns (JsonReply);
}

service ConfigService {
  rpc InitConfigDb       (JsonRequest) returns (JsonReply);
  rpc SetConfigValue     (JsonRequest) returns (JsonReply);
  rpc GetConfigValue     (JsonRequest) returns (JsonReply);
  rpc SetTileSetCategory (JsonRequest) returns (JsonReply);
  rpc RemoveTileSetCat   (JsonRequest) returns (JsonReply);
  rpc GetTileSetsForTerrain (JsonRequest) returns (JsonReply);
  rpc GetAllTileSetCats  (JsonRequest) returns (JsonReply);
}
```

### 2.2 Additions needed for "control without visuals"

The bridge is pure validation today. Headless control needs **mutating session RPCs** that
operate on `EditorState` (not just validate a passed-in string):

| New RPC (proposed) | Effect on EditorState |
|---|---|
| `LoadScreen(path)` | replaces current screen/tiles/placements from a ScreenFile |
| `SaveScreen(path)` | persists current `EditorState` as ScreenFile JSON |
| `SetTile(x, y, terrain, tile_data)` | mutates tiles/tile_data, validates CCMV |
| `PlaceEntity(key, tile_x, tile_y)` | mutates placements, validates placement |
| `RemoveEntityAt(tile_x, tile_y)` | mutates placements |
| `ApplyStamp(image_b64, origin)` | stamp importer as a headless call |
| `LoadWorld(path)` / `SaveWorld` | screen-registry (world JSON) read/write |
| `SnapshotState()` | full structured dump of EditorState (LLM observation) |

## 3. EditorState Model

### 3.1 Canonical session type

```rust
// planning sketch — crate: sstd-core (new module `editor_state`)
pub struct EditorState {
    pub config: ConfigStore,          // sstd_config.sqlite3 handle
    pub world: WorldManifest,         // screen registry (world JSON)
    pub screen: ScreenFile,           // current screen (tiles, placed_entities, stamps)
    pub terrain_types: TerrainTypesFile,
    pub entity_defs: EntityDefsFile,
    pub clipboard: Option<ScreenFile>,
    // view-facing fields (optional — for UI reuse, still derived from Model)
}
```

File ownership:

| State today | Lives in | Target |
|---|---|---|
| `_tiles` / `_tile_data` | GDScript dict | `ScreenFile.tiles` |
| `_placements` | GDScript array | `ScreenFile.placed_entities` |
| `_terrain_types` / `_entity_defs` | GDScript arrays | `TerrainTypesFile` / `EntityDefsFile` |
| `_stamp_maps` / `_stamp_catalog` | GDScript | `ScreenFile.stamp_maps` + `assets/tiles/` |
| `_store` (world registry) | GDScript `ScreenStore` | `WorldManifest` |
| config | `ConfigStore` (Rust, via bridge) | `ConfigStore` (Rust) — already correct |

### 3.2 Sharing

* Editor gRPC and the Godot bridge share the **same** `Arc<RwLock<EditorState>>`
  ([TDD_gRPC-Architecture](TDD_gRPC-Architecture) §4). The Godot GDScript side keeps its
  per-frame *view* widgets but mutates through the Rust model (view reads schema stay
  derived from Model — CCMV).
* Friction to budget: GDScript ↔ Rust state sync on every mutation. Mitigation options to
  evaluate during design spike: (a) GDScript keeps the source of truth and RPCs call
  `SstdBridge` methods that mirror into EditorState (cheapest), vs (b) move truth to Rust
  and GDScript observes (most correct, larger refactor). Record the decision in this doc.

### 3.3 GDScript <-> Rust interop wrapper/proxy layer (mandatory)

Any GDScript call that is intended to call Rust (direct GDExtension `SstdBridge` method,
future gRPC-backed service hop, or any other Rust transport) MUST go through a stable
GDScript wrapper/proxy function. Call sites never call Rust transport directly and never
duplicate Rust-facing logic.

* **Wrapper shape:** keep a named GDScript function/method as the abstraction layer
  (e.g. `build_ground_profile(...)`, `step_walker(...)`, `_bridge_walk_step(...)`).
  The wrapper owns argument shaping, transport invocation, JSON/DTO parsing, error
  fallback, and logging.
* **Rust not implemented yet:** implement the wrapper body in pure GDScript as a
  stub/proxy with the intended behavior and contract. The wrapper remains callable and
  testable before Rust exposure.
* **Rust implemented/exposed:** replace only the wrapper function body to delegate to
  Rust (direct bridge call, gRPC hop, or other transport). Do not change call sites,
  tests, or callers' contracts unless the contract itself changes.
* **Rationale:** this keeps the GDScript/Rust boundary narrow, makes transport swaps
  local, and avoids scattering bridge/gRPC details across editor scripts. It applies to
  new #126 profile/stepper helpers, bridge command calls, and future EditorService
  transport faces.

## 4. CCMV Constraint (mandatory)

Every operation — from UI, from the bridge, from gRPC — must pass

1. **Config** — validated against `sstd_config.sqlite3` constants first;
2. **Control** — dispatched through the Rust control layer;
3. **Model** — processed through the Rust data model;
4. **View** — returned as structured data, never raw display state.

External tools bypassing CCMV must be rejected at the service layer
([TDD_gRPC-Architecture](TDD_gRPC-Architecture) §5). This is what makes "same validation
for LLM and UI" true by construction.

## 5. Rollout Plan

Phase 0 (this issue) — **contract + model design**. Lock the RPC list, the envelope, the
`EditorState` type, and the truth-ownership decision (3.2). Documents only.

Phase 1 — **headless editor service over JSON session files** (transport-agnostic): a
thin server/CLI exposing the EditorService + ConfigService RPCs straight over session-file
substrate (the persisted form already exists — `ScreenFile` + world JSON). An LLM can
drive real edits through it immediately over any transport.

Phase 2 — **transport face**: a `sstd-grpc` crate (tonic) serving the same contract on a
[Unix socket (Linux) / named pipe (Windows) / loopback TCP](TDD_Multiplayer-Modes). No
further service logic work — only listener wiring.

Phase 3 — (future) the six agent/game services for simulator and game contexts, per the
[Agent-Action Architecture](TDD_Agent-Action-Architecture) and [gRPC Architecture](TDD_gRPC-Architecture) matrix.

## 6. References

* [#40 (this issue)](https://github.com/HidekiAI/sidescroll-towerdefense/issues/40)
* [TDD_gRPC-Architecture](TDD_gRPC-Architecture) — three-context gRPC, CCMV, shared EditorState
* [TDD_Multiplayer-Modes](TDD_Multiplayer-Modes) — transport layer abstraction (Unix socket / named pipe / loopback / TCP)
* [TDD_Agent-Action-Architecture](TDD_Agent-Action-Architecture) — 8 logical services
* [TDD_World-Editor](TDD_World-Editor) — editor bridge architecture, in-process call path
* [TDD_Saved-World](TDD_Saved-World) — world JSON registry format

## 7. Open Questions

1. Truth ownership (3.2): GDScript-mirrors-into-Rust vs Rust-as-truth + GDScript observes?
2. Should `ApplyStamp` reuse the current image-based catalog matching, or export a PNG-free
   stamp map format?
3. Do we need per-screen snapshots (undo) in EditorState before immutable mutation locks in?