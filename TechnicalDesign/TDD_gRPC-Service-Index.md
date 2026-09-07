# TDD: gRPC + Protobuf Service Index

> Single authoritative inventory of every gRPC service and protobuf in SSTD —
> implemented **and** designed. Any new proto/gRPC work MUST update this page
> (maintainability rule, AGENTS.md). Tracks issue [#70](https://github.com/HidekiAI/sidescroll-towerdefense/issues/70).

---

## 1. Summary

| Metric | Count |
|--------|-------|
| Proto files implemented | **1** (`crates/sstd-grpc/proto/editor.proto`) |
| Services implemented | **1** (`EditorService`) |
| RPCs implemented | **2** (`SwitchTab`, `CaptureScreenshot`) |
| Messages implemented | **4** |
| Services designed (wire contract defined in wiki TDDs) | **12** |
| RPCs designed (service-RPC pairs across defining TDDs) | **~113** (net unique ~109 after cross-TDD overlap) |
| Implemented share of designed surface | **~1.8%** (2/113) |
| RPCs remaining if the full designed surface is built | **~107-111** |

Designed surface ≠ "must all be built". gRPC is an **AI accommodation cost**
([TDD_Agent-Action](TDD_Agent-Action-Architecture)); services are built node by
node, only when a consumer (agent, editor chat, simulator, ML) actually needs
them. §4 gives the recommended order.

## 2. Implemented Surface (code truth, 2026-09-07)

| Artifact | Location | Content |
|----------|----------|---------|
| Proto | `crates/sstd-grpc/proto/editor.proto` | package `sstd.editor`; `EditorService { SwitchTab; CaptureScreenshot; }` |
| Codegen | `crates/sstd-grpc/build.rs` + `Cargo.toml` (`tonic-build` 0.12, `prost-build` 0.13, `protobuf-src`) | `tonic::include_proto!("sstd.editor")` in `src/lib.rs` |
| Server | `crates/sstd-grpc/src/lib.rs` | `EditorServer` (thin tonic impl), `EditorCommand` (mpsc), `spawn_server` (background tokio thread), `COMMAND_CHANNEL_CAPACITY` |
| Host | `crates/sstd-editor-bridge/src/lib.rs` | `SstdBridge` holds `grpc_tx`/`grpc_rx`; Godot main thread drains the channel; address logged at startup |
| Tests | `crates/sstd-grpc/src/lib.rs` (unit) + `crates/sstd-grpc/tests/grpc_e2e.rs` (e2e via `Channel`) | round-trip + conversion tests |

Invariant: the tonic server never touches Godot APIs; every editor-touching op
hops to the Godot main thread via the command channel (`EditorCommand`). Any new
service with a Godot touchpoint follows the same pattern.

## 3. Designed Services (inventory)

Service order follows the agent-action numbering; RPC counts are unique names
across the defining TDD(s).

| # | Service | RPCs (u: unique) | Defining TDD(s) | Status | Notes |
|---|---------|------------------|-----------------|--------|-------|
| - | **EditorService** | 2u | [TDD_GRPC-Editor-Control](TDD_GRPC-Editor-Control) | **IMPLEMENTED** | SwitchTab, CaptureScreenshot |
| 1 | **EditorService** (full) | +15u | [TDD_Agent-Action](TDD_Agent-Action-Architecture) | design | SetTerrain, SetElevation, PaintRegion, Undo/Redo/GetUndoHistory, New/Load/SaveScenario, TestPlay trio, EditableBounds, GridSnapConfig |
| 1b | EditorService + ConfigService (service-contract) | +13u | [TDD_Service-Contract-And-EditorState](TDD_Service-Contract-And-EditorState) | design | ImportTerrainTypes/ImportEntityDefs/ImportScreen, ValidateScreen, CheckDimension, Set/GetConfigValue, GetGridConfig, InitConfigDb, TileSetCategory quartet. Import*3 + ValidateScreen already exist as **GDExtension `#[func]`s** (`sstd-editor-bridge`), not gRPC |
| 2 | **EntityService** | 6u | TDD_Agent-Action | design | PlaceTower, SpawnUnit, UpgradeEntity, RepairEntity, SellEntity, DismantleEntity |
| 3 | **BehaviorService** | 8u | TDD_Agent-Action | design | SetTargetPriority/Filter, SetWaypoint/PatrolRoute, ClearWaypoints, SetStance/Strategy, GetBehaviorConfig |
| 4 | **PerceptionService** | 9u | TDD_Agent-Action | design | InspectEntity, ListVisibleEntities, GetEntitiesInRange, GetVisibleAllies/Enemies, GetNearestVisibleEnemy, GetTerrainInfo, GetTileOccupancy, GetAvailableActions |
| 5 | **MetaService** | 5u | TDD_Agent-Action | design | GetGameState, GetWaveStats/History, GetLeaderboard, GetContextualTools (scoped skills) |
| 6 | **ConfigService** | 6u | TDD_Agent-Action | design | GetConfig, Get/SetConfigParam, ExportOverrides, Get/SetAIDirectorParam |
| 7 | **CameraService** | 6u | TDD_Agent-Action | design | GetCameraView, SwitchCamera, ListAvailableCameras + editor ext SetCameraMode, ScrollTo, GetVisibleBounds |
| 8 | **AdminService** | 7u | TDD_Agent-Action | design | ForceWave, Pause/ResumeGame, OverrideEntity, SetPlayerResource, InjectWaveUnit, GetEngineState |
| 9 | **AuthoringService** | 7u | [TDD_OpenRouter-Gateway](TDD_OpenRouter-Gateway) (#69) | design | GenerateTile, RegisterTileArtifact, ValidateIndividualTile, GenerateScreenLayout, ValidateScreenLayout, AssembleWorld, GetGenerationBudget |
| - | **CoordinateService / spatial** | ~26u | [TDD_Map-World](TDD_Map-World) | design | GetScreenInfo, GetScreenPalette/Range/Bounds, FindContiguousRun, CheckClearance, ValidateStitch, WorldToScreen/ScreenToWorld, WorldRectToScreens, GetAdjacentScreens, GetEntityDefDimensions, GetTileAtWorldPos, GetTilesInWorldRect, GetEntitiesByType/AtPosition/WithBehavior, FindMatchingScreen, CreateEntity/MoveEntity/DestroyEntity (overlap EntityService), FindNearestEntity, FindTeleporterRoute, GetWorldTeleporters, GetCorridorInfo |
| - | **SimService** | ~4u | [TDD_Simulator-Service-Contract](TDD_Simulator-Service-Contract) | design (proto TBD) | Step, InjectEntity, QueryWorld, QueryCombatLog; placeholder page |
| - | **GameAgent** | 1u (streaming) | [TDD_Multiplayer-Modes](TDD_Multiplayer-Modes) | design | `rpc Play(stream Action) returns (stream Observation)` — single bidirectional stream, transport-agnostic over logical services |

**Totals:** 12 services, ~111 designed-unbuilt RPCs + 2 implemented = ~113 unique.
Two overlap caveats: Chat spatial `CreateEntity/MoveEntity/DestroyEntity/GetEntitiesInRange` are already budgeted in Agent-Action (counted once in the total); the Service-Contract card is a **transport re-exposure** of logic that already exists as GDExtension funcs.

## 4. Consolidated Proto-File Plan

Proposed layout (all packages `sstd.<domain>`, matching the existing `sstd.editor`):

```
crates/sstd-grpc/proto/
├── common.proto          # sstd.common — Empty, Action, ActionResult, ActionLog, StatusCode,
│                         #               EntityId/TileRef shared messages
├── editor.proto          # sstd.editor  — EditorService [EXISTS]
├── agent_actions.proto   # sstd.actions — Entity+Behavior+Perception+Meta+Config+Camera+Admin
├── spatial.proto         # sstd.spatial — CoordinateService + spatial query RPCs
├── simulator.proto       # sstd.sim     — SimService (Step/InjectEntity/QueryWorld/QueryCombatLog)
├── authoring.proto       # sstd.authoring — AuthoringService (#69)
└── multiplayer.proto     # sstd.multiplayer — GameAgent.Play(stream)
```

Each proto is code-generated into `sstd-grpc` (one `include_proto!` per package);
each service ships its own mpsc `*Command` bridge + round-trip unit test + e2e
test, mirroring `EditorCommand`/`spawn_server`.

## 5. Gap Analysis — How Many More Do We Need?

Full designed surface = ~111 additional RPCs. Building all of it unilaterally
violates the "gRPC is an accommodation cost" principle. **Recommended order,
each gated on an actual consumer:**

| Phase | Build | Consumer trigger | RPCs |
|-------|-------|------------------|------|
| 0 | EditorService (SwitchTab/CaptureScreenshot) | #64 | **done** (2) |
| 1 | Spatial read RPCs (GetScreenInfo, GetScreenPalette, CheckClearance, ValidateStitch, GetEntityDefDimensions) | Editor-chat "make a tall tunnel" (TDD_Agent-Action workflow) | ~7 |
| 2 | SimService (Step/InjectEntity/QueryWorld/QueryCombatLog) | sstd-headless, batch eval, ML training | ~4 |
| 3 | Game-facing actions (Entity/Behavior/Meta/Config/Camera/Admin) | Remote gameplay agent (human/AI) | ~37 |
| 4 | AuthoringService (+ generation) | Agent-driven content generation (#69) | 7 |
| 5 | GameAgent streaming transport | Multiplayer agent connection | 1 |

Anything not on a consumer's critical path stays in the wiki TDD (design target)
— that is the intended steady state, not debt.

## 6. Contract & Test Parity (per service)

- **Validation:** every op validates against `sstd_config.sqlite3` constants
  first, then the Rust data model — CCMV (see [TDD_gRPC-Architecture](TDD_gRPC-Architecture)).
- **Tests:** decode/serialize conversion + mpsc round-trip (like `command_channel_round_trip`)
  + an e2e via `tonic::transport::Channel` (like `tests/grpc_e2e.rs`).
- **Logging:** journal-grade `action_log` rows for every transport action
  (agent_id, service, action, params, timestamp, success, error).

## 7. Related Pages

- [gRPC Architecture](TDD_gRPC-Architecture) — 3-context architecture (Editor 50051 / Simulator 50052 / Game 50053), CCMV
- [GRPC Editor Control](TDD_GRPC-Editor-Control) — implemented EditorService
- [Agent-Action Architecture](TDD_Agent-Action-Architecture) — 8 logical services, MCP-tools analogy, scoped skills
- [Service Contract & EditorState](TDD_Service-Contract-And-EditorState) — EditorService+ConfigService contract
- [Simulator Service Contract](TDD_Simulator-Service-Contract) — SimService (placeholder)
- [Map-World](TDD_Map-World) — spatial/coordinate RPCs
- [Multiplayer Modes](TDD_Multiplayer-Modes) — GameAgent streaming transport
- [OpenRouter Gateway](TDD_OpenRouter-Gateway) — AuthoringService (service #9)