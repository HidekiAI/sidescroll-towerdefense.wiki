# TDD: Agent-Action Architecture

> This document defines the unified action system through which all agents (human players, AI agents, and the GM) perceive, decide, and affect the game world — with a transport-agnostic action model that can be dispatched locally (direct function call) or remotely (gRPC).

---

## Problem Statement

SSTD has multiple types of agents that need to interact with the game engine:

1. **Human players** — click towers, issue commands, see rendered camera view
2. **AI agents (LLM)** — control players via gRPC, act indistinguishably from humans
3. **AI Director** — composes enemy waves autonomously
4. **GM** — observes all players, switches camera views

Each agent sends **actions** — messages that change state or behavior, or query state. Actions are organized by **logical service boundary** (EntityService, BehaviorService, etc.), where each service shares auth scope, rate limits, and LoS policy. The transport — whether a direct function call (human UI, in-process GM) or gRPC (remote AI agent, remote GM) — is an implementation detail.

> **gRPC is an AI accommodation cost.** Without AI integration, every action would be a direct function call — zero serialization, zero network overhead. The gRPC layer exists only because AI agents run as separate processes that need a network-accessible boundary. The action model stays identical regardless of transport.

The goal: **a unified action model where any agent can issue any authorized action via any transport, and the engine resolves it consistently regardless of source.**

---

## Architecture Overview

<details><summary>PlantUML Source</summary>

```plantuml
@startuml
skinparam packageStyle rectangle

package "Agents" {
  [Human Player] as HP
  [AI Agent (LLM)] as AIA
  [AI Director] as AID
  [Game Master] as GM
}

package "Transport Layer" {
  [Direct Dispatch] as DD
  [gRPC Server] as GRPC
}

package "Logical Services (Action Model)" {
  [EntityService] as ES
  [BehaviorService] as BS
  [PerceptionService] as PS
  [MetaService] as MS
  [ConfigService] as CS
  [CameraService] as CAS
  [AdminService] as ADS
}

package "Engine" {
  [Entity Resolver] as ER
  [Directive Manager] as DM
  [Behavior System] as BEH
  [AI Director Engine] as ADE
}

HP --> DD : same process
AIA --> GRPC : network/socket
GM --> DD : same process
GM --> GRPC : remote

DD --> ES : direct fn call
DD --> BS : direct fn call
DD --> PS : direct fn call

GRPC --> ES : deserialize → call
GRPC --> BS : deserialize → call
GRPC --> PS : deserialize → call
GRPC --> CS : deserialize → call
GRPC --> CAS : deserialize → call
GRPC --> ADS : deserialize → call

AID --> ADE : ComposeWave (internal)

ES --> ER : resolve
BS --> DM : attach directive
DM --> BEH : per-frame eval

@enduml
```

</details>

![Architecture Overview](images/tdd-agent-action/arch-overview.png)

---

## Logical Service Reference

| # | Service | Auth | Rate Limit | LoS | Description |
|---|---------|------|------------|-----|-------------|
| 1 | **EntityService** | Player-level | 10/s | Yes | Create/modify/destroy entities |
| 2 | **BehaviorService** | Player-level | 10/s | Yes | Set behavior rules on entities |
| 3 | **PerceptionService** | Player-level | 50/s | Yes | Query game state through agent's camera |
| 4 | **MetaService** | Player-level | 50/s | No | Global state, stats, available actions |
| 5 | **ConfigService** | Agent-level | 10/s | No | Tune AI Director and config parameters |
| 6 | **CameraService** | Agent-level | 10/s | N/A | Switch and query camera views, scroll in editor mode |
| 7 | **EditorService** | Editor-only | 100/s | No | Terrain editing, undo/redo, save/load, test-play |
| 8 | **AdminService** | GM-only | 100/s | No | Admin commands, debugging |

### What Is an Action?

An **Action** is a logical message from an agent to the engine. How it arrives (direct function call, gRPC, etc.) is a transport detail. All actions are logged regardless of transport.

| Conceptual Category | Service | Duration | Effect |
|---------------------|---------|----------|--------|
| **Operational** | EntityService | Instant | Create/modify/destroy state |
| **Directive** | BehaviorService | Persistent (until replaced) | Set behavior rules |
| **Informational** | PerceptionService, MetaService | Instant | Query state |

### Actions as MCP Tools (Analogy)

Our gRPC Actions are structurally analogous to **MCP (Model Context Protocol) Tools**:

```
MCP Tool                   Our gRPC Action
─────────────              ────────────────
name = "place_tower"       EntityService.PlaceTower
description (string)       Proto comment + doc string
inputSchema (JSON Schema)  protobuf PlaceTowerRequest
output (JSON Schema)       protobuf EntityResult
```

> **⚠️ Analogy, not practice.** MCP has a practical limit of ~100 tools per prompt because every tool definition is sent to the LLM. Our gRPC surface may exceed that. If we mapped every RPC to an MCP tool, the prompt would overflow before the agent could do anything useful.

> **Why not make all actions MCP?** MCP Tools are designed for LLM consumption — every tool definition becomes part of the prompt. With dozens or hundreds of RPCs, the prompt context would fill with tool schemas instead of game logic. Our gRPC actions serve **all** agents (humans via UI, Lua scripts, AI agents). MCP would be an **additional** integration layer on top, not a replacement — expose a subset of contextual tools to the LLM, not the full gRPC surface.

> The solution is **scoped tool discovery** (skills), not a flat global list.

#### Scoped Tool Discovery (Skills)

Instead of one global `ListAvailableTools`, tools are grouped into **skills** — the agent only loads tools relevant to its current context:

| Context | Skills Loaded | Example Tools |
|---------|---------------|---------------|
| **Controlling a player** | `player` | `InspectEntity`, `PlaceTower`, `SetWaypoint` |
| **Editing terrain** | `editor_terrain` | `SetTerrain`, `PaintRegion`, `GetScreenInfo` |
| **Assembling scenarios** | `editor_scenario` | `ValidateStitch`, `GetScreenPalette`, `AssembleScenario` |
| **Tuning difficulty** | `config` | `GetConfig`, `SetConfigParam`, `GetWaveStats` |
| **Admin / GM** | `admin` | `ForceWave`, `OverrideEntity`, `GetEngineState` |

```protobuf
service MetaService {
  // Returns only the tools relevant to the agent's current context
  rpc GetContextualTools(ContextRequest) returns (ToolList);
}

message ContextRequest {
  string agent_id = 1;
  string current_context = 2;    // "player_control", "editor_terrain", "editor_scenario", "config", "admin", "chat"
  map<string, string> hints = 3; // optional scope narrowing (e.g. {"screen_number": "3"})
}

message ToolList {
  repeated ToolDefinition tools = 1;
  string context = 2;            // echoes back the context for verification
  int32 remaining = 3;           // hints at other available skills ("4 more skills available")
}

message ToolDefinition {
  string name = 1;                // "EntityService.PlaceTower"
  string description = 2;         // "Place a tower on the grid at world coordinates..."
  string input_schema = 3;        // JSON Schema of the request message
  string output_schema = 4;       // JSON Schema of the response message
  repeated string requires = 5;   // auth scopes needed: "player", "editor", "gm"
  bool los_filtered = 6;          // does this tool respect Line-of-Sight?
}
```

The AI agent discovers tools gradually — it starts with `player` skills, then requests `editor_terrain` when the conversation shifts to terrain editing. This keeps each prompt well under the 100-tool limit while still exposing the full API breadth across a session.

```sql
CREATE TABLE action_log (
    id            INTEGER PRIMARY KEY,
    agent_id      TEXT NOT NULL,
    agent_type    TEXT NOT NULL,
    service_name  TEXT NOT NULL,       -- "EntityService", "BehaviorService", etc.
    action_name   TEXT NOT NULL,       -- "PlaceTower", "SetTargetPriority", etc.
    transport     TEXT NOT NULL,       -- "direct", "grpc"
    params        TEXT NOT NULL,       -- JSONC
    timestamp     INTEGER NOT NULL,
    session_id    TEXT NOT NULL,
    success       BOOLEAN NOT NULL,
    error_msg     TEXT
);
```

### Logging Levels

| Level | Services Logged | Use Case |
|-------|----------------|----------|
| **Minimal** | EntityService, BehaviorService | Production |
| **Normal** | + ConfigService, AdminService | Debug balance |
| **Verbose** | + PerceptionService, MetaService, CameraService | AI agent debugging |

---

## Transport Layer

The action model is transport-agnostic. Which transport to use depends on where the agent lives:

| Agent | Location | Transport | Why |
|-------|----------|-----------|-----|
| **Human player** | Same process | **Direct dispatch** — UI handler calls service fn directly | Zero overhead, no serialization |
| **AI agent (LLM)** | Separate process | **gRPC** — protobuf over HTTP/2 | Network boundary, process isolation |
| **GM (in-process)** | Same process | **Direct dispatch** | Same as human |
| **GM (remote)** | Remote machine | **gRPC** | Network boundary |

### Direct Dispatch

The engine exposes each service as a plain Rust trait:

```rust
trait EntityService {
    fn place_tower(&mut self, req: PlaceTowerRequest) -> EntityResult;
    fn sell_entity(&mut self, req: SellRequest) -> ActionResult;
    // ...
}
```

The UI event handler calls these directly — no serialization, no network stack, no alloc overhead:

```rust
// UI button click → direct dispatch
fn on_place_tower_click(tower_type: &str, x: i32, y: i32) {
    let result = engine.entity_service().place_tower(PlaceTowerRequest {
        tower_type: tower_type.into(),
        slot_x: x,
        slot_y: y,
        options: HashMap::new(),
    });
    // handle result...
}
```

### gRPC Transport

For remote agents, the same traits are wrapped in a gRPC server that deserializes incoming protobuf messages and dispatches to the same trait implementation:

```protobuf
// gRPC wraps the same logical services
service GrpcEntityService {
  rpc PlaceTower(PlaceTowerRequest) returns (EntityResult);
  rpc SellEntity(SellRequest) returns (ActionResult);
  // ...
}
```

The gRPC handler is a thin adapter:

```rust
// gRPC handler → same trait
impl GrpcEntityService for GrpcServer {
    fn place_tower(&self, req: PlaceTowerRequest) -> EntityResult {
        engine.entity_service().place_tower(req)  // same call
    }
}
```

### Why Not Always gRPC?

| Concern | Direct Dispatch | gRPC |
|---------|----------------|------|
| Latency | Sub-microsecond | ~100µs–1ms (serialization + network) |
| CPU overhead | Zero | Protobuf encode/decode per call |
| Memory allocs | Zero | Arena alloc for serialized messages |
| Debuggability | Native backtraces | Opaque wire errors |

For the human player (same process), gRPC adds cost for zero benefit. For the AI agent (separate process), gRPC is necessary and its cost is dwarfed by LLM inference time.

---

## 1. EntityService

Create, modify, and destroy entities on the game grid. All actions are **instant** and **stateful**.

### Auth

- **Player-level** — agent must own the player slot
- **GM override** — AdminService can bypass

### Rate Limit

- **10/s per agent** — matches human click speed

### LoS

- **Yes** — entity must be visible to agent's camera
- LoS check for `PlaceTower` is implicit: the target slot must be on-screen

### Proto

```protobuf
service EntityService {
  // Create
  rpc PlaceTower(PlaceTowerRequest) returns (EntityResult);
  rpc SpawnUnit(UnitRequest) returns (EntityResult);        // AI Director only
  
  // Modify
  rpc UpgradeEntity(UpgradeRequest) returns (EntityResult);
  rpc RepairEntity(RepairRequest) returns (EntityResult);
  
  // Destroy
  rpc SellEntity(SellRequest) returns (ActionResult);
  rpc DismantleEntity(DismantleRequest) returns (ActionResult);
}

message PlaceTowerRequest {
  string tower_type = 1;        // "arrow", "cannon", "ice", etc.
  int32 slot_x = 2;
  int32 slot_y = 3;
  map<string, string> options = 4;  // e.g., {"flip_y": "true"}
}

message EntityResult {
  bool success = 1;
  int64 instance_id = 2;        // assigned entity_instances.id
  string error_msg = 3;
  int64 action_id = 4;          // for audit correlation
}
```

### Lifecycle

```
1. Agent sends PlaceTower(arrow, 5, 3)
2. Engine validates: budget check, slot occupancy, cooldown
3. Engine creates entity_instance with:
   - entity_def_id = ballista
   - slot_x = 5, slot_y = 3
   - owner_id = player.1
   - state_id = active
4. Engine deducts resources
5. Returns EntityResult { success: true, instance_id: 42 }
```

---

## 2. BehaviorService

Set **persistent behavior rules** on entities. The engine evaluates them per-frame — the agent sets the rule once and the behavior system applies it continuously.

### Auth

- **Player-level** — agent must own the entity's player slot

### Rate Limit

- **10/s per agent**

### LoS

- **Yes** — target entity must be visible to agent's camera

### Proto

```protobuf
service BehaviorService {
  // Target selection
  rpc SetTargetPriority(TargetPriorityRequest) returns (ActionResult);
  rpc SetTargetFilter(TargetFilterRequest) returns (ActionResult);
  
  // Movement
  rpc SetWaypoint(WaypointRequest) returns (ActionResult);
  rpc SetPatrolRoute(PatrolRouteRequest) returns (ActionResult);
  rpc ClearWaypoints(EntityRequest) returns (ActionResult);
  
  // Stance / strategy
  rpc SetStance(StanceRequest) returns (ActionResult);
  rpc SetStrategy(StrategyRequest) returns (ActionResult);
  
  // Read current behavior config
  rpc GetBehaviorConfig(EntityRequest) returns (BehaviorConfig);
}

message TargetPriorityRequest {
  int64 instance_id = 1;
  enum Mode {
    NEAREST = 0;
    WEAKEST = 1;
    STRONGEST = 2;
    CLOSEST_TO_BASE = 3;
    PLAYER_MARKED = 4;   // human manually selects target
  }
  Mode mode = 2;
}

message WaypointRequest {
  int64 instance_id = 1;
  int32 target_x = 2;
  int32 target_y = 3;
  bool queue = 4;           // if true, add to patrol route
}

message StanceRequest {
  int64 instance_id = 1;
  enum Stance {
    AGGRESSIVE = 0;    // pursue enemies within LoS
    DEFENSIVE = 1;     // hold position, fire at range
    HOLD = 2;          // don't fire, don't move
    RETREAT = 3;       // move toward base
  }
  Stance stance = 2;
}
```

### How Directives Work

Directives store **behavior_config** on the entity (in memory, not persisted to DB — D15: no mid-scenario saves):

```
Entity "Ballista #42" (in memory)
├── behavior_config: {
│     "target_priority": "weakest_in_range",
│     "stance": "hold_position",
│     "waypoints": [{"x": 10, "y": 5}]
│   }
├── Per-frame evaluation:
│   1. Read stance: hold_position → don't move
│   2. Read target_priority: weakest → scan enemies in range
│   3. Pick enemy with lowest HP → fire
```

### Directive Options

| Option | Storage | Debug | CPU | AI Usability |
|--------|---------|-------|-----|--------------|
| **A: Behavior Script** (Recommended) | behavior_config in memory | Inspectable via `GetBehaviorConfig` | Read config per frame | Set once, persistent |
| **B: Transient Command** | Command queue, drained per frame | No trace | No-op outside commands | Must re-issue every frame |

---

## 3. PerceptionService

Query game state through the agent's **camera view**. All responses are LoS-filtered — the agent cannot see entities outside its camera.

### Auth

- **Player-level** — agent sees only its own camera view

### Rate Limit

- **50/s per agent** — informational actions are fast

### LoS

- **Yes** — all entity queries are filtered by camera bounds + entity visibility

### Proto

```protobuf
service PerceptionService {
  // Entity queries (LoS filtered)
  rpc InspectEntity(InspectRequest) returns (EntityInfo);
  rpc ListVisibleEntities(ListVisibleRequest) returns (EntityList);
  rpc GetEntitiesInRange(RangeRequest) returns (EntityList);
  
  // Environment queries (LoS filtered)
  rpc GetTerrainInfo(TerrainRequest) returns (TerrainInfo);
  rpc GetSlotOccupancy(SlotRequest) returns (SlotInfo);
  
  // Meta queries (no LoS filter — always available)
  rpc GetAvailableActions(AvailableActionsRequest) returns (ActionList);
}

message InspectRequest {
  int64 instance_id = 1;
}

message EntityInfo {
  int64 instance_id = 1;
  string entity_type = 2;         // "tower.arrow", "enemy.ogre"
  int32 slot_x = 3;
  int32 slot_y = 4;
  int32 current_hp = 5;
  int32 max_hp = 6;
  string owner = 7;               // "player.1", "enemy"
  string state = 8;               // "active", "disabled", "destroyed"
  map<string, string> stats = 9;  // resolved attribute values
  BehaviorConfig behavior = 10;   // current directives
  int32 shield_hp = 11;           // if shielded
  repeated string elements = 12;  // element types
}
```

### LoS Filtering Rules

```
Agent's Camera View
├── Entity fully within camera + no occlusion → full EntityInfo
├── Entity partially visible → full EntityInfo (camera is authoritative)
├── Entity occluded by terrain → partial info (position only, HP hidden)
└── Entity outside camera → return empty (not error)
```

---

## 4. MetaService

Global game state queries that are **not** LoS-filtered. These provide meta-information about the current match.

### Auth

- **Player-level**

### Rate Limit

- **50/s per agent**

### LoS

- **No** — global state, always available

### Proto

```protobuf
service MetaService {
  rpc GetGameState(Empty) returns (GameState);
  rpc GetWaveStats(WaveStatsRequest) returns (WaveStats);
  rpc GetWaveHistory(WaveHistoryRequest) returns (WaveHistory);
  rpc GetLeaderboard(Empty) returns (Leaderboard);
}

message GameState {
  int32 current_wave = 1;
  int32 total_waves = 2;
  string phase = 3;               // "building", "wave_active", "wave_complete"
  int32 player_resources = 4;
  int32 player_lives = 5;
  float difficulty_multiplier = 6;
  int32 enemies_alive = 7;
}

message WaveStats {
  int32 wave_number = 1;
  int32 total_enemies = 2;
  int32 enemies_killed = 3;
  int32 enemies_survived = 4;
  int32 towers_lost = 5;
  int32 damage_taken = 6;
  int32 resources_gained = 7;
  float survival_rate = 8;
}
```

---

## 5. ConfigService

Tune the AI Director and other config parameters at runtime. These are **runtime overrides** — not persisted to SQLite3. Exported to JSONC for designer review.

### Auth

- **Agent-level** — any connected agent (human, AI, debug console)
- Rationale: Config tuning is a meta-activity, not a gameplay action

### Rate Limit

- **10/s per agent**

### LoS

- **No** — config parameters are not spatial

### Proto

```protobuf
service ConfigService {
  // Read current configuration (SQLite3 defaults + runtime overrides)
  rpc GetConfig(Empty) returns (ConfigSnapshot);
  rpc GetConfigParam(ConfigParamRequest) returns (ConfigParamValue);
  
  // Set runtime override (not persisted to SQLite3)
  rpc SetConfigParam(SetConfigParamRequest) returns (ConfigParamResult);
  
  // Export all overrides to JSONC for designer review
  rpc ExportOverrides(Empty) returns (ExportResult);
  
  // AI Director specific
  rpc GetAIDirectorConfig(Empty) returns (AIDirectorConfig);
  rpc SetAIDirectorParam(SetAIDirectorParamRequest) returns (ConfigParamResult);
}

message SetConfigParamRequest {
  string domain = 1;    // "ai_director", "difficulty", "tower.ballista"
  string key = 2;       // "baseEnemyPoints", "attackRange"
  string value = 3;     // always string; engine parses by domain schema
}

message ConfigSnapshot {
  map<string, string> defaults = 1;     // from SQLite3
  map<string, string> overrides = 2;    // runtime diffs
}

message ExportResult {
  string jsonc_content = 1;             // complete override file
  int32 override_count = 2;
}
```

### Tunable AI Director Parameters

See [TDD_AI-Director.md](TDD_AI-Director.md#ai-agent-integration) for the full parameter table. Key parameters:

| Key | Type | Default | AI Agent Suggestion |
|-----|------|---------|---------------------|
| `ai_baseEnemyPoints` | int | 100 | "Increase to 120 — player clearing waves too easily" |
| `ai_budgetVanguardFraction` | float | 0.35 | "Reduce to 0.25 — too many tanks" |
| `ai_counterPickThreshold` | int | 3 | "Lower to 2 — player spams ice" |
| `ai_escalationWipeThreshold` | int | 3 | "Increase to 5 — escalation too frequent" |

### AI Agent Tuning Workflow

```
1. Agent observes: "Wave 5 had 90% survival — too easy"
2. Agent calls GetConfig() → reads ai_baseEnemyPoints = 100
3. Agent calls SetConfigParam('ai_director', 'baseEnemyPoints', '130')
4. Player plays wave 6 — agent monitors via MetaService.GetWaveStats()
5. If balanced → agent calls ExportOverrides() → generates JSONC
6. Designer reviews JSONC → updates SQLite3 config
```

---

## 6. CameraService

Control which camera view the agent sees. Affects PerceptionService — responses are filtered by the current camera.

### Auth

- **Agent-level**

### Rate Limit

- **10/s per agent**

### Proto

```protobuf
service CameraService {
  rpc GetCameraView(Empty) returns (CameraView);
  rpc SwitchCamera(SwitchCameraRequest) returns (CameraView);
  rpc ListAvailableCameras(Empty) returns (CameraList);
}

message SwitchCameraRequest {
  string target = 1;      // "player.1", "player.2", "gm", "ai.3"
}

message CameraView {
  string camera_id = 1;
  string perspective = 2;   // "player", "gm", "ai"
  Bounds viewport = 3;       // what's visible on screen
  string owner = 4;          // which player this camera belongs to
}

message Bounds {
  int32 min_x = 1;
  int32 max_x = 2;
  int32 min_y = 3;
  int32 max_y = 4;
}
```

### Camera Types

| Camera | LoS Applied | Used By | View |
|--------|-------------|---------|------|
| **Player Camera** | Yes | Human player, AI agent (when controlling) | Same as game render |
| **GM Camera** | No | GM observer | Overhead view, all entities |

### Camera Switching (GM)

```
GM workflow:
1. SwitchCamera("player.1") → PerceptionService now returns player.1's view
2. SwitchCamera("player.2") → same, for player.2
3. SwitchCamera("gm")       → overhead view, no LoS filter
```

---

## 7. AdminService

GM-only administrative commands. Bypasses normal auth, LoS, and rate limits.

### Auth

- **GM-only** — requires GM credentials

### Rate Limit

- **100/s per agent**

### LoS

- **No**

### Proto

```protobuf
service AdminService {
  rpc ForceWave(ForceWaveRequest) returns (ActionResult);
  rpc PauseGame(Empty) returns (ActionResult);
  rpc ResumeGame(Empty) returns (ActionResult);
  rpc OverrideEntity(OverrideEntityRequest) returns (EntityResult);
  rpc SetPlayerResource(SetResourceRequest) returns (ActionResult);
  rpc InjectWaveUnit(InjectUnitRequest) returns (EntityResult);
  rpc GetEngineState(Empty) returns (EngineState);
}
```

---

## Agent Types

### Human Player

| UI Interaction | Service Action | Transport |
|----------------|----------------|-----------|
| Click on tower | `PerceptionService.InspectEntity` | Direct dispatch |
| Click "Place Tower" button | `EntityService.PlaceTower` | Direct dispatch |
| Right-click enemy | `PerceptionService.InspectEntity` | Direct dispatch |
| Drag waypoint marker | `BehaviorService.SetWaypoint` | Direct dispatch |
| Right-click → "Target Priority" | `BehaviorService.SetTargetPriority` | Direct dispatch |
| Open settings → Difficulty | `ConfigService.SetConfigParam` | Direct dispatch |

Human actions use **direct function dispatch** — no serialization, no network. The service action is the same as the AI agent's gRPC call; only the transport differs.

### AI Agent (LLM)

| Service Action | Purpose | Transport |
|----------------|---------|-----------|
| `PerceptionService.InspectEntity(42)` | Get tower HP/stats (like human clicking) | gRPC |
| `EntityService.PlaceTower("arrow", 5, 3)` | Place tower (like human clicking button) | gRPC |
| `BehaviorService.SetWaypoint(2, 10, 5)` | Command unit movement | gRPC |
| `ConfigService.SetConfigParam(...)` | Tune difficulty | gRPC |
| `MetaService.GetWaveStats(5)` | Observe wave outcome | gRPC |

The AI agent **is identical to a human player** from the engine's perspective — same service calls, same auth, same LoS. Only the transport differs. EvE feels like PvE.

### AI Director (Enemy Wave Composer)

The AI Director does **not** use the gRPC action interface. It has its own dedicated system:

```
AI Director
├── Inputs: wave history, player composition, difficulty
├── Process: ComposeWave() algorithm (see TDD_AI-Director.md)
├── Output: convoy manifest (which units, how many, what buffs)
└── Manifest → Engine: "spawn these units" via internal call
```

### Game Master (GM)

| gRPC Call | Purpose |
|-----------|---------|
| `CameraService.SwitchCamera("player.1")` | See player.1's view |
| `CameraService.SwitchCamera("gm")` | Overhead view |
| `AdminService.ForceWave(6)` | Skip to wave 6 |
| `AdminService.OverrideEntity(42, "hp", "9999")` | Cheat |

---

## Editor as gRPC Client

The level editor is a gRPC client — same as an AI agent. It uses the same game-facing services for editing and test-play, plus an **EditorService** for meta-operations.

> **Design Principle: gRPC for everything.** Any validation, query, or action that the editor UI can do, the AI agent can also do via gRPC. There are no "editor internal" functions — the editor UI is just another gRPC client. This enforces parity: human and AI always use the same API.

```
┌─────────────────────────────────┐
│  GUI Editor                     │
│  ┌───────────────────────────┐  │
│  │  Editor Canvas (View)     │  │
│  │  - Scroll anywhere        │  │
│  │  - Paint terrain          │  │
│  │  - Place/delete entities  │  │
│  └──────────┬────────────────┘  │
│             │ gRPC               │
│  ┌──────────▼────────────────┐  │
│  │  Editor Controller        │  │
│  │  - EntityService→place    │  │
│  │  - BehaviorService→route  │  │
│  │  - EditorService→undo     │  │
│  │  - CameraService→scroll   │  │
│  └───────────────────────────┘  │
└─────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Game Engine (Model)            │
│  - Same services as runtime     │
│  - No awareness of editor       │
│  - EditorService for meta cmds  │
└─────────────────────────────────┘
```

### Editor vs Game: Same Actions, Different Validation

| Action | Editor Behavior | Game Runtime Behavior |
|--------|-----------------|----------------------|
| `CameraService.ScrollTo(x,y)` | Scroll anywhere in editable bounds | Clamped to visible scenario |
| `EntityService.PlaceTower` | Bypass resource cost check | Deduct resources |
| `EntityService.SellEntity` | Instant, no refund check | Refund formula applied |
| `BehaviorService.SetWaypoint` | Same behavior | Same behavior |
| `PerceptionService.InspectEntity` | Full info, no LoS filter | LoS-filtered |

### EditorService

```protobuf
service EditorService {
  // Terrain editing
  rpc SetTerrain(SetTerrainRequest) returns (ActionResult);
  rpc SetElevation(SetElevationRequest) returns (ActionResult);
  rpc PaintRegion(PaintRegionRequest) returns (ActionResult);
  
  // Undo/Redo
  rpc Undo(Empty) returns (ActionResult);
  rpc Redo(Empty) returns (ActionResult);
  rpc GetUndoHistory(Empty) returns (UndoHistory);
  
  // Scenario lifecycle
  rpc NewScenario(ScenarioTemplate) returns (ScenarioResult);
  rpc LoadScenario(ScenarioRef) returns (ScenarioData);
  rpc SaveScenario(ScenarioData) returns (ActionResult);
  
  // Test-play
  rpc ToggleTestPlay(Empty) returns (TestPlayState);
  rpc SetTestPlaySpeed(SetSpeedRequest) returns (ActionResult);
  rpc GetTestPlayState(Empty) returns (TestPlayState);
  
  // Editor state
  rpc GetEditableBounds(Empty) returns (EditableBounds);
  rpc GetGridSnapConfig(Empty) returns (GridSnapConfig);
  rpc SetGridSnapConfig(GridSnapConfig) returns (ActionResult);
}

message SetTerrainRequest {
  int32 slot_x = 1;
  int32 slot_y = 2;
  string terrain_type = 3;       // "grass", "road", "water", "cliff"
  map<string, string> options = 4;
}

message EditableBounds {
  int32 min_x = 1;
  int32 max_x = 2;
  int32 min_y = 3;
  int32 max_y = 4;
}

message TestPlayState {
  bool active = 1;
  enum Speed { NORMAL = 0; FAST = 1; FASTEST = 2; STEP = 3; }
  Speed speed = 2;
  int32 current_tick = 3;
}
```

### Camera Service Editor Extensions

The CameraService is used by both runtime and editor, but the editor needs an **unconstrained** mode:

```protobuf
service CameraService {
  // Existing: constrained to visible scenario
  rpc GetCameraView(Empty) returns (CameraView);
  rpc SwitchCamera(SwitchCameraRequest) returns (CameraView);
  rpc ListAvailableCameras(Empty) returns (CameraList);
  
  // Editor extension: set camera mode
  rpc SetCameraMode(CameraModeRequest) returns (ActionResult);
  
  // Editor extension: scroll anywhere (even beyond game bounds)
  rpc ScrollTo(ScrollToRequest) returns (CameraView);
  rpc GetVisibleBounds(Empty) returns (Bounds);
}

message CameraModeRequest {
  enum Mode {
    GAME = 0;       // constrained to visible scenario (runtime)
    FREE = 1;       // unconstrained (editor only)
  }
  Mode mode = 1;
}

message ScrollToRequest {
  int32 center_x = 1;
  int32 center_y = 2;
}

message Bounds {
  int32 min_x = 1;
  int32 max_x = 2;
  int32 min_y = 3;
  int32 max_y = 4;
}
```

### Scroll Semantics: Editor vs Game

| Scenario | Editor Query | Editor Response | Game Query | Game Response |
|----------|-------------|----------------|------------|---------------|
| Scroll to screen 999 | `ScrollTo(x=9990)` | OK — viewport at (9990, 0) | `ScrollTo(x=9990)` | Error: "out of bounds" |
| "Can I scroll up?" | `GetEditableBounds()` → `min_y=0, max_y=50` — yes you can | — | `GetVisibleBounds()` → current view only | — |
| Scroll beyond scenario height | `ScrollTo(y=-100)` | OK — negative Y for editor | `ScrollTo(y=-100)` | Error: "out of bounds" |

The editor queries **editable bounds** (the full map canvas). The game queries **visible bounds** (what's on screen / playable this scenario).

### What Actions Does This Uncover?

Mapping editor UI interactions to gRPC calls reveals missing actions:

| Editor UI | gRPC Call | Service | Existing? |
|-----------|-----------|---------|-----------|
| Scroll / pan viewport | `CameraService.ScrollTo` | CameraService | **New** — needed |
| Click to place tower | `EntityService.PlaceTower` | EntityService | Existing |
| Right-click entity → inspect | `PerceptionService.InspectEntity` | PerceptionService | Existing |
| Paint terrain slot | `EditorService.SetTerrain` | EditorService | **New** — needed |
| Drag to paint region | `EditorService.PaintRegion` | EditorService | **New** — needed |
| Undo last action | `EditorService.Undo` | EditorService | **New** — needed |
| Save scenario | `EditorService.SaveScenario` | EditorService | **New** — needed |
| Click "Test Play" | `EditorService.ToggleTestPlay` | EditorService | **New** — needed |
| During test: click tower | `PerceptionService.InspectEntity` | PerceptionService | Existing (game services live during test) |
| During test: place tower | `EntityService.PlaceTower` | EntityService | Existing (game services live during test) |
| Query editable area | `EditorService.GetEditableBounds` | EditorService | **New** — needed |
| Snap to grid config | `EditorService.SetGridSnapConfig` | EditorService | **New** — needed |

The key insight: **the game-facing services (EntityService, BehaviorService, PerceptionService) are the same for editor and runtime**. Only camera bounds and validation differ. The EditorService adds meta-operations (undo, terrain, save/load, test-play) that are editor-only.

### Editor Test-Play Flow

```
1. Editor: user clicks "Test Play"
2. EditorService.ToggleTestPlay({active: true})
3. Engine spawns simulation instance:
   - Loads current editor state as initial conditions
   - Runs game loop headlessly (no render)
   - Enables game-facing services
   - Enemies spawn, towers fire, physics runs
4. Editor: user can still scroll (CameraService in FREE mode)
5. Editor: user clicks a tower → PerceptionService.InspectEntity (LoS: OFF in editor)
6. Editor: user clicks "Stop Test"
7. EditorService.ToggleTestPlay({active: false})
8. Engine resets to pre-test state
9. Editor: user can undo any test-play modifications
```

This means the engine has two modes:

| Mode | Validation | Camera Bounds | Services Available |
|------|-----------|---------------|-------------------|
| **Edit** | Relaxed (no resource cost) | Free (full editable bounds) | All + EditorService |
| **Test-play** | Full (costs apply) | Free (editor scroll during sim) | Game services only |
| **Runtime** | Full (costs apply) | Constrained (visible scenario) | Game services only |

### Updated Service Table

| # | Service | Auth | Rate | LoS | Bounds |
|---|---------|------|------|-----|--------|
| 1 | **EntityService** | Player-level | 10/s | Yes | Game: visible; Editor: full |
| 2 | **BehaviorService** | Player-level | 10/s | Yes | Game: visible; Editor: full |
| 3 | **PerceptionService** | Player-level | 50/s | Yes | Game: visible; Editor: No LoS |
| 4 | **MetaService** | Player-level | 50/s | No | Always full |
| 5 | **ConfigService** | Agent-level | 10/s | No | Always full |
| 6 | **CameraService** | Agent-level | 10/s | N/A | Game: constrained; Editor: free |
| 7 | **EditorService** | Editor-only | 100/s | No | Always full |
| 8 | **AdminService** | GM-only | 100/s | No | Always full |

---

## Spatial Hierarchy: Overworld → Scenario → Screen → Tile

> **Terminology note:** This document uses **Scenario** (not "stage" or "scene"). A scenario is a side-scrolling defense zone on the overworld map, 2–3 screens wide. This matches the existing GDD and SQLite3 schema convention.

The game world has a nested spatial hierarchy. The AI agent reasons at all levels by querying through gRPC.

### Hierarchy

```
Overworld Map
└── Extends N/S/E/W from village hub
    └── Grows as player unlocks new roads
    └── Continuous — player & mobile entities traverse freely
    │
    ├── Scenario (side-scrolling defense zone)
    │   ├── 2–3 screens wide (standard encounter)
    │   ├── Active path checkpoint on overworld
    │   └── Can be deep caves, high ridges, etc.
    │   │
    │   ├── Screen
    │   │   ├── One viewport-sized chunk (e.g., 20×15 tiles)
    │   │   ├── Position in scenario: screen_number from village
    │   │   ├── Has terrain grid, entities, biome, elevation
    │   │   └── Scrolling left/right reveals adjacent screens
    │   │   │
    │   │   └── Tile (atomic unit)
    │   │       ├── Terrain type, elevation, occupier
    │   │       ├── Walkable? Buildable?
    │   │       └── Size of one entity slot
    │   │
    │   └── Screen+1 (next chunk)
    │
    ├── Scenario+1 (different direction/biome)
    │
    └── ... (as map grows)
```

### Definitions

```protobuf
message OverworldMap {
  string map_id = 1;                 // unique identifier
  string name = 2;                   // localization key
  int32 village_x = 3;               // village hub position (world coords)
  int32 village_y = 4;
  repeated Road roads = 5;           // roads extending N/S/E/W
  repeated ScenarioDefinition scenarios = 6;
}

message Road {
  enum Direction { NORTH = 0; EAST = 1; SOUTH = 2; WEST = 3; }
  Direction direction = 1;
  string status = 2;                 // "locked", "active", "completed"
  int32 max_screens = 3;             // how far this road extends
  repeated int32 scenario_ids = 4;   // scenarios along this road
}

message ScenarioDefinition {
  int32 scenario_id = 1;
  string name_id = 2;                // localization key
  int32 road_direction = 3;          // which road this scenario is on
  int32 screen_offset = 4;           // distance from village (in screens)
  int32 screen_count = 5;            // how many screens wide (2–3 standard)
  int32 tiles_per_screen_x = 6;      // e.g., 20
  int32 tiles_per_screen_y = 7;      // e.g., 15
  string biome = 8;                  // "grassland", "cave", "dungeon", "volcano"
  bool is_dungeon = 9;               // enclosed = dungeon, open = surface
}

message Screen {
  int32 scenario_id = 1;             // which scenario this screen belongs to
  int32 screen_number = 2;           // 0-based within scenario (0 = closest to village)
  Bounds world_bounds = 3;           // absolute world coordinates
  
  // Terrain grid: 2D array of tile types
  // screen[y][x] = terrain_type
  repeated TerrainRow rows = 4;
  
  // Entities present on this screen
  repeated EntityInfo entities = 5;
  
  // Metadata
  string biome = 6;
  int32 elevation_floor = 7;         // ground level (y) of the floor
  int32 elevation_ceiling = 8;       // ceiling level (y), 0 if open sky
  bool is_dungeon = 9;
}

message TerrainRow {
  repeated TerrainTile tiles = 1;    // one row (y fixed, x varies)
}

message TerrainTile {
  string terrain_type = 1;           // "ground", "wall", "air", "water", "spikes", "bridge", "tarpit"
  int32 elevation = 2;               // height offset from base (0 = flat)
  int64 occupier_id = 3;             // entity_instances.id if occupied, 0 if empty
  bool is_walkable = 4;              // can entities path through this tile?
  bool is_buildable = 5;             // can towers be placed on this tile?
}

message Bounds {
  int32 min_x = 1;
  int32 max_x = 2;
  int32 min_y = 3;
  int32 max_y = 4;
}
```

### World Coordinates

All positions use **absolute world coordinates** — not per-screen local coordinates:

```
World coordinate system:
- X increases to the right (east)
- Y increases downward (south)
- Origin (0, 0) at village hub center

Example: Screen 0 of scenario "Magma Fissures" (east road, 5 screens out):
  world_x_min = 100  (5 screens × 20 tiles/screen)
  world_x_max = 119  (20 tiles wide)
  world_y_min = 0
  world_y_max = 14   (15 tiles tall)

Mobile entity at world (105, 7) → screen 0, local (5, 7)
Player scrolls to next screen → world (120, 0)..(139, 14) → screen 1
```

This means entities can move continuously across screen boundaries — the engine uses world coords; the screen is just a viewport partitioning.

### Screen Stitching (Reusable Screens)

Screens are **modular components** — authored independently in the editor and stitched together to form scenarios. Any two screens with matching edge profiles connect seamlessly.

#### Edge Profile

Each screen has a left-edge and right-edge profile that defines how it connects to neighbors:

```protobuf
message ScreenEdge {
  // One column of tiles at the edge (y varies, x fixed)
  // e.g., left edge = column at screen.min_x
  repeated EdgeTile tiles = 1;     // one tile per y-row
  int32 elevation_floor = 2;       // floor height at edge (must match neighbor)
  int32 elevation_ceiling = 3;     // ceiling height at edge (0 = open sky)
}

message EdgeTile {
  string terrain_type = 1;         // must match neighbor's adjacent tile
  int32 elevation = 2;             // must match neighbor
  bool is_walkable = 3;            // path continuity check
}

// Add to Screen message
message Screen {
  // ... existing fields ...
  ScreenEdge left_edge = 10;       // profile for stitching on left
  ScreenEdge right_edge = 11;      // profile for stitching on right
}
```

#### Stitching Rules

| Rule | Description |
|------|-------------|
| **Elevation** | `left_edge.elevation_floor == right_edge.elevation_floor` |
| **Terrain** | Edge tiles must be mirror-match (wall ↔ wall, ground ↔ ground) |
| **Continuity** | Walkable tiles on edge → walkable tiles on adjacent screen's edge |
| **Width** | Both screens share the same tile height (same `min_y..max_y`) |

#### Example: Authoring and Stitching

```
Screen Palette (authored in Editor):
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│ cave_crossroads      │  │ cave_tunnel_narrow   │  │ cave_tunnel_wide     │
│ left=R1, right=R2    │  │ left=R2, right=R3    │  │ left=R3, right=R1    │
│ floor y=10, ceiling 3│  │ floor y=10, ceiling 3│  │ floor y=10, ceiling 3│
└──────────────────────┘  └──────────────────────┘  └──────────────────────┘

Scenario "Magma Caverns" (3 screens wide):
  Screen[0] = cave_crossroads  (R1→R2)
  Screen[1] = cave_tunnel_narrow (R2→R3)   ← stitches: R2 matches R2 ✓
  Screen[2] = cave_tunnel_wide (R3→R1)     ← stitches: R3 matches R3 ✓
```

#### Stitch Validation

Stitch validation happens at **editor time**, not game runtime. Three phases:

| Phase | When | Validates | Action on Failure |
|-------|------|-----------|-------------------|
| **Editor assembly** | Designer places screen in scenario | Left/right edge profiles match neighbor | Highlight mismatch in editor UI |
| **AI agent query** | LLM asks "can I stitch these?" | Same validation via gRPC | Return error to AI |
| **Scenario load** | Game loads scenario from SQLite3 | SHA256 checksum of scenario data | Crash with "Scenario data corrupted" |

```protobuf
// EditorService — used by both editor UI and AI agent via gRPC
service EditorService {
  // ... existing RPCs ...
  
  // Stitch validation
  rpc ValidateStitch(StitchRequest) returns (StitchResult);
  rpc FindMatchingScreen(FindMatchRequest) returns (repeated ScreenTemplate);
  rpc GetScreenPalette(PaletteFilter) returns (repeated ScreenTemplate);
}

message StitchRequest {
  int32 left_screen_id = 1;
  int32 right_screen_id = 2;
}

message StitchResult {
  bool valid = 1;
  repeated StitchError errors = 2;
}

message StitchError {
  int32 y = 1;
  string expected_terrain = 2;
  string actual_terrain = 3;
}

message FindMatchRequest {
  ScreenEdge target_edge = 1;         // find screens with this edge
  string biome = 2;                   // optional biome filter
  int32 min_width = 3;                // optional width filter
}

message ScreenTemplate {
  int32 screen_id = 1;
  string name_id = 2;
  ScreenEdge left_edge = 3;
  ScreenEdge right_edge = 4;
  string biome = 5;
  int32 tile_width = 6;
  int32 tile_height = 7;
}
```

**Stitch validation is gRPC-accessible** so the AI agent can ask "do these two screens connect?" but only through EditorService (editor/auth scope). The game runtime never calls this — it trusts its SQLite3 data.

#### Open Questions on Screen Stitching

| # | Question | Options |
|---|----------|---------|
| **Q13** | Can a screen be reused in multiple scenarios simultaneously? | A: Yes (shared reference) / B: No (copy-on-use) |
| **Q14** | Who owns screen edge profiles — the screen or the scenario? | A: Screen defines both edges / B: Scenario defines stitching rules |
| **Q15** | Can stitching be dynamic (runtime)? | A: Static only (editor-time) / B: Dynamic (procedural generation) |

### Data Lifecycle: Editor → Static Map → JSONC Save

A saved game consists of two distinct data sets:

```
┌──────────────────────────────────────────────────────────────┐
│  EDITOR TIME (Designer)                                      │
│                                                              │
│  Creates: SQLite3 database containing:                       │
│  ├── Overworld map layout (roads, connections)               │
│  ├── Scenario definitions (which screens, what enemies)      │
│  ├── Screen palette (reusable screen templates)              │
│  ├── All terrain, entity placements, configs                 │
│  └── GM config parameters                                    │
│                                                              │
│  Output: map_001.sqlite3 (committed to git)                  │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼ (loaded once at app start)
┌──────────────────────────────────────────────────────────────┐
│  RUNTIME (Game Engine)                                       │
│                                                              │
│  Reads: SQLite3 (read-only, never written by game)           │
│  ├── Map is static — pre-authored, doesn't grow at runtime   │
│  ├── Roads are "gated" by progression flags                  │
│  │   (e.g., road_west.completed → unlock road_east)          │
│  └── All scenarios exist in DB, locked doors just hidden     │
│                                                              │
│  Writes: JSONC on scenario completion                        │
│  ├── completed_scenarios: [1, 2, 3]                          │
│  ├── unlocked_roads: ["west", "east"]                        │
│  ├── player_inventory, skill_points, ExP                     │
│  └── That's it — no terrain, no entity state                 │
└──────────────────────────────────────────────────────────────┘
```

| Data | Format | Created By | Persistence | Contents |
|------|--------|-----------|-------------|----------|
| **Map** (static world) | `.sqlite3` | **Editor** | Committed to git | Terrain, screens, scenarios, configs |
| **Save** (progression) | `.jsonc` | **Game at runtime** | Per player | Completed scenarios, unlocked roads, inventory |

The save file is tiny — just a map of **which doors are open**. The building itself (terrain, entities, configs) is always the static SQLite3.

### Spatial Query RPCs

```protobuf
// Extend PerceptionService with spatial queries
service PerceptionService {
  // ... existing RPCs ...
  
  // Overworld-level queries
  rpc GetOverworldMap(Empty) returns (OverworldMap);
  rpc GetScenarioInfo(ScenarioRequest) returns (ScenarioDefinition);
  
  // Screen-level queries
  rpc GetScreenInfo(GetScreenRequest) returns (Screen);
  rpc GetScreenRange(GetScreenRangeRequest) returns (repeated Screen);
  
  // Tile-level spatial queries
  rpc FindContiguousRun(FindRunRequest) returns (RunResult);
  rpc GetTileAtWorldPos(WorldPosRequest) returns (TerrainTile);
  rpc GetTilesInWorldRect(WorldRectRequest) returns (repeated TerrainRow);
  rpc CheckClearance(ClearanceRequest) returns (ClearanceResult);
}

message GetScreenRequest {
  int32 scenario_id = 1;
  int32 screen_number = 2;
}

message GetScreenRangeRequest {
  int32 scenario_id = 1;
  int32 start_screen = 2;
  int32 end_screen = 3;
}

message FindRunRequest {
  int32 scenario_id = 1;
  int32 screen_number = 2;
  string terrain_type = 3;
  int32 min_width = 4;
  int32 y_level = 5;             // optional: specific row
}

message RunResult {
  bool found = 1;
  int32 start_x = 2;
  int32 end_x = 3;
  int32 y = 4;
  int32 width = 5;
}

message ClearanceRequest {
  int32 world_x = 1;
  int32 world_y = 2;
  int32 width = 3;
  int32 height = 4;
}

message ClearanceResult {
  bool clear = 1;
  string obstruction = 2;
}
```

### Entity Def Dimensions for AI Reasoning

```protobuf
// Extend MetaService
service MetaService {
  // ... existing RPCs ...
  
  rpc GetEntityDefDimensions(Empty) returns (repeated EntityDefDimension);
}

message EntityDefDimension {
  string entity_type = 1;    // "tower.arrow", "trap.tarpit", "bridge.wooden"
  string category = 2;       // "tower", "trap", "bridge", "decoration"
  int32 width = 3;           // tiles occupied on x axis
  int32 height = 4;          // tiles occupied on y axis
  bool requires_ground = 5;  // must be on ground tile
  bool requires_ceiling = 6; // must be on ceiling tile
  bool requires_floor = 7;   // must be on floor tile
  bool requires_water = 8;   // must be on water tile
}
```

---

## Editor Chat: AI Agent as Design Assistant

The editor has a natural-language chat panel where a designer issues commands to an AI agent (LLM). The AI agent queries the screen data via gRPC and executes actions via gRPC — same services as human UI, but driven by LLM reasoning.

### Architecture

```
┌──────────────────────────────────────────────────────────┐
│  GUI Editor                                                │
│  ┌────────────────────┐  ┌──────────────────────────────┐ │
│  │  Canvas (View)     │  │  Chat Panel                  │ │
│  │                    │  │  Designer: "make a tall      │ │
│  │  [terrain] [tower] │  │  tunnel on this screen,     │ │
│  │                    │  │  tall enough for towers on   │ │
│  │                    │  │  floor and ceiling without   │ │
│  │                    │  │  overlapping"                │ │
│  └────────────────────┘  │                              │ │
│                           │  AI: "Got it. Screen has    │ │
│                           │  14 tiles height. Arrow     │ │
│                           │  tower is 4 tiles tall.     │ │
│                           │  Placing floor at y=10,     │ │
│                           │  ceiling at y=3. Creating   │ │
│                           │  tunnel walls and placing   │ │
│                           │  towers on both sides..."   │ │
│                           └──────────┬───────────────────┘
│                                      │
│                      ┌───────────────▼───────────────┐
│                      │  AI Agent (LLM)               │
│                      │  - Perceives via gRPC queries │
│                      │  - Acts via gRPC actions      │
│                      └───────────────┬───────────────┘
│                                      │ gRPC
└──────────────────────────────────────┼────────────────────┘
                                       ▼
                              ┌────────────────────┐
                              │  Game Engine        │
                              │  (Model)             │
                              │  EntityService       │
                              │  PerceptionService   │
                              │  EditorService       │
                              └────────────────────┘
```

### AI Agent Workflow: "Make a tall tunnel"

```
1. Designer types: "Make a tall tunnel on this screen, tall enough for towers
   to be placed on floor and ceiling without overlapping"

2. AI calls CameraService.GetCameraView()
   → {camera_id: "editor", viewport: {min_x:100, max_x:119, min_y:0, max_y:14}}

3. AI calls PerceptionService.GetScreenInfo({
     scenario_id: 3, screen_number: 0
   })
   → Screen{
       world_bounds: {min_x:100, max_x:119, min_y:0, max_y:14},
       elevation_floor: 10,
       elevation_ceiling: 0,
       entities: []
     }

4. AI calls MetaService.GetEntityDefDimensions({})
   → {
       {entity_type: "tower.arrow", width: 1, height: 4, requires_floor: true},
       {entity_type: "tower.arrow", width: 1, height: 4, requires_ceiling: true},
       {entity_type: "trap.tarpit", width: 1, height: 1, requires_ground: true},
       {entity_type: "bridge.wooden", width: 3, height: 1, requires_ground: true},
       ...
     }

5. AI reasons (in world coords):
   - world_y range: 0..14 → 15 tiles total height
   - Arrow tower height = 4 tiles
   - Floor at world_y=10, ceiling at world_y=3 (10 - 3 = 7 free space;
     4 + 4 + 1 gap = 9 → fits with 1 tile clearance)

6. AI calls EditorService.SetTerrain({slot_x: 105, slot_y: 3, terrain_type:"wall"})
   AI calls EditorService.SetTerrain({slot_x: 105, slot_y: 4, terrain_type:"wall"})
   ... (sets tunnel walls at world_y=3..10 on both sides)

7. AI calls EditorService.PaintRegion({
     x1: 106, x2: 114, y1: 3, y2: 10, terrain_type: "air"
   })
   → clears the tunnel interior

8. AI calls EntityService.PlaceTower({tower_type:"arrow", slot_x: 107, slot_y: 10})
   AI calls EntityService.PlaceTower({tower_type:"arrow", slot_x: 110, slot_y: 10})
   AI calls EntityService.PlaceTower({tower_type:"arrow", slot_x: 107, slot_y: 3})
   AI calls EntityService.PlaceTower({tower_type:"arrow", slot_x: 110, slot_y: 3})
   → floor towers and ceiling-mount towers (world coords)

9. AI responds: "Done. Created tunnel from y=3 to y=10, placed 2 arrow
   towers on floor (world 107,10 and 110,10) and 2 on ceiling. No overlap."
```

### AI Agent Workflow: "Place a tarpit and a bridge"

```
1. Designer: "Place a tarpit and a bridge close to middle of the screen"

2. AI calls PerceptionService.FindContiguousRun({
     scenario_id: 3,
     screen_number: 0,
     terrain_type: "ground",
     min_width: 3
   })
   → {found: true, start_x: 108, end_x: 111, y: 10, width: 3}

3. AI calls PerceptionService.CheckClearance({
     world_x: 108, world_y: 10, width: 3, height: 1
   })
   → {clear: true}

4. AI calls EditorService.SetTerrain({x:8, y:10, terrain_type:"bridge"})

5. AI calls EntityService.PlaceTower({tower_type: "tarpit", slot_x: 9, slot_y: 11})
   → places tarpit directly under the bridge (y+1 = ground level below)

6. AI responds: "Found a 3-tile ground run at x=8..11. Placed bridge there
   and tarpit underneath at x=9."
```

### What This Means for gRPC API Design

The editor chat feature demands **spatial interrogation** RPCs — not just entity-by-entity queries, but grid-level analysis:

| AI Question | gRPC Call |
|-------------|-----------|
| "What does this screen look like?" | `PerceptionService.GetScreenInfo` |
| "Is there a 3-wide ground run?" | `PerceptionService.FindContiguousRun` |
| "Will this entity fit here?" | `PerceptionService.CheckClearance` |
| "How big is a tower?" | `MetaService.GetEntityDefDimensions` |
| "What terrain types exist?" | `MetaService.GetTerrainPalette` |
| "Paint this region" | `EditorService.PaintRegion` |
| "What is the overworld layout?" | `PerceptionService.GetOverworldMap` |
| "What scenario is this screen in?" | `PerceptionService.GetScenarioInfo` |

### Permission Rules

```
Entity owner determines action permissions:
- Owned entity: full control (owner's agents)
- Other's entity: read-only via PerceptionService
- GM: full control + override on any entity
```

---

## Performance Considerations

### PerceptionService Cost

```
Query: InspectEntity(42)
1. Auth check: O(1)
2. Camera bounds check: O(1)
3. LoS occlusion check: O(1) — spatial hash lookup
4. Resolve entity stats: O(modifiers) — typically <10
5. Serialize response: O(stats count)

Total: < 0.1ms per query
50 queries/sec × 0.1ms = 5ms CPU — negligible
```

### BehaviorService Evaluation Cost

```
Per entity per frame:
- Read behavior_config: O(1)
- Evaluate target priority: O(enemies_in_range)
- Pathfinding (if moving): O(path)

100 entities × 10 enemies in range = 1000 checks/frame
Well within budget.
```

### Rate Limits

```
Service         Limit    Why
Perception      50/s     Read-only, stateless
Entity          10/s     Matches human click speed
Behavior        10/s     Same as Entity
Meta            50/s     Read-only, no LoS
Config          10/s     Deliberate changes
Camera          10/s     Deliberate switches
Admin           100/s    GM debugging
```

---

## Open Questions

### Q8: Should AI agents have perfect information or LoS?

| Option | Pros | Cons |
|--------|------|------|
| **A: Perfect info** | Simpler, better AI decisions | Unrealistic, AI has unfair advantage |
| **B: LoS (Recommended)** | Realistic, matches human play | LoS cost, suboptimal AI decisions |
| **C: LoS + extras** | Balanced | Confusing mental model |

### Q9: Should PerceptionService queries be logged?

| Option | Pros | Cons |
|--------|------|------|
| **A: Log all** | Full audit trail | Storage cost |
| **B: Operational only (Recommended)** | Clean, actionable | Misses query patterns |
| **C: Configurable** | Best of both | Schema complexity |

### Q10: AI takeover — seamless or explicit?

| Option | Description |
|--------|-------------|
| **A: Seamless** | AI controls player, human sees nothing unusual |
| **B: Explicit (Recommended)** | UI shows "AI controlling player" badge |
| **C: Hybrid** | AI suggests, human confirms |

### Q11: Directives — behavior script or transient command?

| Option | Description |
|--------|-------------|
| **A: Behavior script (Recommended)** | behavior_config stored in memory, evaluated per frame |
| **B: Transient command** | One-shot, must re-issue each frame |

### Q12: Multi-agent conflict resolution?

| Option | Description |
|--------|-------------|
| **A: Owner lock** | One agent per player slot at a time |
| **B: Last-write-wins** | Conflicting directives replace |
| **C: Priority queue** | GM > AI > Human |

### Q13: Can a screen be reused in multiple scenarios simultaneously?

| Option | Description |
|--------|-------------|
| **A: Shared reference** | Single screen template referenced by many scenarios (change once, updates all) |
| **B: Copy-on-use** | Each scenario gets its own copy of the screen data (isolation) |

### Q14: Who owns screen edge profiles?

| Option | Description |
|--------|-------------|
| **A: Screen defines both edges** | Self-contained, any screen with matching edges can stitch |
| **B: Scenario defines stitching rules** | More flexible but harder to validate |

### Q15: Can stitching be dynamic (runtime)?

| Option | Description |
|--------|-------------|
| **A: Static only** | Stitching happens at editor time; runtime sees continuous scenario |
| **B: Dynamic** | Screens can be swapped/replaced at runtime (procedural generation, dynamic difficulty) |

---

## Next Steps

1. Decide Q8–Q15 (LoS, logging, takeover, directives, conflicts, screen stitching, data lifecycle)
2. Implement Screen Stitching validation in EditorService
3. Define Screen data model (tile grid, terrain types, occupancy, entity def dimensions)
4. Implement EditorService (terrain, undo, save/load, test-play)
5. Implement spatial interrogation RPCs: `GetScreenInfo`, `FindContiguousRun`, `CheckClearance`
6. Implement CameraService scroll modes (GAME vs FREE)
7. Implement Editor Chat agent integration (AI assistant in editor panel)
8. Implement gRPC service stubs for all 8 services
9. Implement LoS filter in PerceptionService
10. Implement behavior_config in entity memory
11. Wire human UI events → gRPC calls
12. Implement action_log with configurable levels
13. Implement editor test-play mode (headless simulation with live services)
