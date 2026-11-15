## gRPC Transport Layer

> **Note:** The action model (what actions exist, their protos, auth, rate limits, LoS) is defined in [TDD_Agent-Action-Architecture.md](TDD_Agent-Action-Architecture). This section covers **transport** — how agents connect and stream messages.

Every participant — human player, AI co-op partner, AI opponent, ML training agent — communicates with the game engine via **gRPC**. Actions and observations are serialized Protocol Buffer messages over a bidirectional streaming RPC. The game engine is the gRPC server; agents are gRPC clients.

```
  ┌─────────────────────────────────────────────────┐
  │                 Game Engine (gRPC Server)        │
  │  ┌───────────────────────────────────────────┐  │
  │  │  GameLoop {                               │  │
  │  │    for each connected agent:              │  │
  │  │      observations = observe(agent_id)     │  │
  │  │      action = recv from agent stream      │  │
  │  │      if validate(action): apply(action)   │  │
  │  │    tick()                                 │  │
  │  │  }                                        │  │
  │  └───────────────────────────────────────────┘  │
  └──────────────────┬──────────────────────────────┘
                     │ gRPC (protobuf over HTTP/2)
     ┌───────────────┼───────────────────┐
     ▼               ▼                   ▼
┌────────────┐ ┌────────────┐  ┌──────────────────┐
│ HumanAgent │ │  AIAgent   │  │    MlAgent       │
│ (client)   │ │  (client)  │  │  (Rust client  ) │
│ kb/mouse→  │ │ script→    │  │  candle→                │
│ gRPC action│ │ gRPC action│  │  gRPC action     │
└────────────┘ └────────────┘  └──────────────────┘
```

### gRPC Service Definition

> **Relationship to TDD_Agent-Action-Architecture:** The 7 logical services (EntityService, BehaviorService, etc.) are what client-side agent code calls. On the wire, all actions are serialized through this single bidirectional `Play` stream — the transport layer is agnostic to which logical service issued the action.

```protobuf
service GameAgent {
    // Bidirectional streaming: the agent sends Actions, the game sends Observations.
    // The stream stays open for the entire match.
    rpc Play(stream Action) returns (stream Observation);
}

message Action {
    oneof action {
        // ==== TOWERS ====
        PlaceTower        place_tower          = 1;
        UpgradeTower      upgrade_tower        = 2;
        ConvertElement    convert_element      = 3;
        MountExtension    mount_extension      = 4;
        RepairTower       repair_tower         = 5;
        CaptureTower      capture_tower        = 6;

        // ==== TRAPS ====
        PlaceTrap         place_trap           = 10;
        RefuelTrap        refuel_trap          = 11;
        DecommissionTrap  decommission_trap    = 12;

        // ==== MOBILE UNITS ====
        DeployMobile      deploy_mobile        = 20;
        SetGuardMode      set_guard_mode       = 21;
        SetPatrolRoute    set_patrol_route     = 22;

        // ==== TRANSPORT ====
        AssignHauler      assign_hauler        = 30;
        UpgradeRoad       upgrade_road         = 31;
        UpgradeTrack      upgrade_track        = 32;
        BuildRefueling    build_refueling      = 33;
        RescueStranded    rescue_stranded      = 34;

        // ==== TELEPORTER ====
        PlaceTeleporter   place_teleporter     = 40;
        LinkTeleporters   link_teleporters     = 41;
        UpgradeTeleporter upgrade_teleporter   = 42;

        // ==== MINING ====
        SetMiningRate     set_mining_rate      = 50;
        ConvertMining     convert_mining       = 51;
        AssignWorkers     assign_workers       = 52;

        // ==== UNIT TRAINING ====
        TrainUnits        train_units          = 60;
        GuildPull         guild_pull           = 61;
        AssignBoukensha   assign_boukensha     = 62;

        // ==== PROGRESSION ====
        PurchaseSkill     purchase_skill       = 70;
        RespecBranch      respec_branch        = 71;
        DistributeExp     distribute_exp       = 72;
        Ascend            ascend               = 73;

        // ==== ECONOMY ====
        SetExpDistrib     set_exp_distrib      = 80;
        UpgradeProcessing upgrade_processing   = 81;

        // ==== META ====
        EndTurn           end_turn             = 90;
        Pause             pause                = 91;
        Save              save                 = 92;
        Load              load                 = 93;
    }
}

message Observation {
    // Serialized game state visible to this agent (per-agent visibility applied).
    // Only the fields this agent is allowed to see are populated.
    //
    // NOTE: the game has NO fog-of-war concept. It is not an RTS played against
    // another player, and PvP is not in the design and most likely never will be.
    // Any per-agent visibility below is a plain server-side filter over the
    // observation, not a fog-of-war system.
    GameStateSnapshot state = 1;

    // Result of the last action this agent took (if any).
    ActionResult last_result = 2;

    // Current tick / turn number.
    uint64 tick = 3;

    // Agent's player ID for disambiguation.
    uint32 agent_id = 4;
}

message ActionResult {
    bool success = 1;
    string error_message = 2;        // human-readable, e.g. "Insufficient 魔石"
    int32 reward_delta = 3;          // for ML training — the reward signal for this action
    repeated Event events = 4;       // what happened as a result (tower destroyed, enemy killed, etc.)
}

message GameStateSnapshot {
    // All fields are optional — populated based on per-agent visibility and game mode.
    repeated TowerSnapshot towers = 1;
    repeated TrapSnapshot traps = 2;
    repeated UnitSnapshot mobile_units = 3;
    repeated TransportSnapshot transports = 4;
    repeated MineSnapshot mines = 5;
    repeated TeleporterSnapshot teleporters = 6;
    ResourceSnapshot resources = 7;
    WaveSnapshot current_wave = 8;
    TimelineSnapshot timeline = 9;   // upcoming waves, forecast, etc.
}
```

### Transport Layer Abstraction

The gRPC channel is transport-agnostic. The same service definition works over any gRPC-supported transport:

| Transport | Use Case | Address |
|---|---|---|
| **TCP (network)** | Remote agents, distributed ML training |  |
| **Unix domain socket** | Same-machine agents (Linux/macOS) |  |
| **Loopback TCP** | Localhost agent, separate process |  |
| **Named pipe** (Windows) | Same-machine agents (Windows) |  |
| **In-process** (dev only) | Embedded agent for unit tests | Direct function call |

The game engine opens a listener that accepts multiple transports simultaneously:

```rust
struct GameServer {
    grpc_listeners: Vec<GrpcListener>,
}

impl GameServer {
    fn start() {
        // Listen on all configured transports
        for endpoint in config.agent_endpoints {
            match endpoint.transport {
                Transport::Tcp(addr)      => listen_tcp(addr),
                Transport::Unix(socket)   => listen_unix(socket),
                Transport::Pipe(name)     => listen_named_pipe(name),
                Transport::Loopback(port) => listen_tcp(format!("127.0.0.1:{}", port)),
            }
        }
    }
}
```

### Agent Lifecycle (gRPC Stream)

```
Game Engine (server)                     Agent (client)
       │                                      │
       │ <── Open Play() stream ───────────── │
       │                                      │
       │ ── Observation{tick=1, state=...} ──>│
       │ <── Action{place_tower{...}} ─────── │
       │ ── Observation{tick=2, last_result}─>│
       │ <── Action{...} ──────────────────── │
       │ ...                                  ...
       │                                      │
       │ <── Close stream ─────────────────── │
       │ (or engine closes on game over)       │
```

### HumanAgent (Client-Side Input Translation)

The HumanAgent is a local gRPC client that bridges input devices to the wire:

```rust
struct HumanAgentClient {
    input_device: InputDevice,     // keyboard + mouse
    ui_context: UiContext,         // current screen, selected entity, hotkey bindings
    grpc_stream: ClientStream<Action, Observation>,
    action_queue: VecDeque<Action>,
}

impl HumanAgentClient {
    fn poll_input(&mut self) {
        for event in self.input_device.poll() {
            match event {
                RawInput::MouseClick { x, y, button } => {
                    // UI context translates screen coordinates + UI state → Action
                    match self.ui_context.resolve_click(x, y, button) {
                        Some(action) => self.action_queue.push_back(action),
                        None => {}  // click on empty space, ignore
                    }
                }
                RawInput::KeyPress { key, modifiers } => {
                    match self.ui_context.resolve_hotkey(key, modifiers) {
                        Some(action) => self.action_queue.push_back(action),
                        None => {}
                    }
                }
                RawInput::DragDrop { source, target } => {
                    match self.ui_context.resolve_dragdrop(source, target) {
                        Some(action) => self.action_queue.push_back(action),
                        None => {}
                    }
                }
            }
        }
    }

    fn run(&mut self) {
        // Open gRPC stream to game engine
        let mut stream = self.grpc_stream.open().unwrap();

        loop {
            // 1. Read local input
            self.poll_input();

            // 2. Send next action if queued
            if let Some(action) = self.action_queue.pop_front() {
                stream.send(action);
            } else {
                stream.send(Action::empty());  // heartbeat / no-op
            }

            // 3. Receive observation
            let obs: Observation = stream.recv();

            // 4. Update UI state for next frame
            self.ui_context.update(&obs.state);

            // 5. Render observation
            render(&obs);

            if obs.state.is_terminal() { break; }
        }
    }
}
```

### AIAgent (Remote or Embedded)

An AI agent is any process that implements the  RPC as a client:

```rust
// Rust AI agent (Candle / tract / burn for ML inference)
use sstd_grpc::{game_agent_client::GameAgentClient, Action, Observation};
use tonic::Streaming;
use tokio_stream::StreamExt;

struct SstDAgent {
    policy: Box<dyn Policy>,
    client: GameAgentClient<tonic::transport::Channel>,
}

impl SstDAgent {
    async fn new(policy: Box<dyn Policy>) -> Self {
        let channel = tonic::transport::Endpoint::new("unix:///tmp/sstd-agent.sock")
            .unwrap()
            .connect()
            .await
            .unwrap();
        let client = GameAgentClient::new(channel);
        Self { policy, client }
    }

    async fn run(&mut self) {
        let (mut tx, mut rx) = self.client.play().await.unwrap();

        // Send initial handshake
        tx.send(Action::default()).await.unwrap();

        loop {
            // Sample action from policy
            let action = self.policy.sample();

            // Send action to game engine
            tx.send(action).await.unwrap();

            // Receive observation
            match rx.next().await {
                Some(Ok(obs)) => {
                    let reward = obs.last_result.as_ref()
                        .map(|r| r.reward_delta)
                        .unwrap_or(0);
                    self.policy.store_transition(&obs, reward);

                    if self.policy.memory_len() >= self.policy.batch_size() {
                        self.policy.train();
                    }

                    if obs.state.map(|s| s.is_terminal).unwrap_or(false) {
                        break;
                    }
                }
                _ => break,
            }
        }
    }
}
```

### Action Validation (Server Side)

```rust
fn validate_action(action: &Action, state: &GameState) -> Result<ActionResult, InvalidAction> {
    match action {
        Action::PlaceTower { world_tile_x, world_tile_y, .. } => {
            if !is_within_bounds(*world_tile_x, *world_tile_y) { return Err(OutOfBounds); }
            if is_slot_occupied(*world_tile_x, *world_tile_y, state) { return Err(TileOccupied); }
            if !player_has_resources(action, state) { return Err(InsufficientMaseki); }
            Ok(ActionResult { success: true, reward_delta: -cost, .. })
        }
        // ... every action variant validated
    }
}
```

Invalid actions are returned as  in the next Observation. The agent (human or ML) receives the error and can adapt. The game state is never mutated by an invalid action.

### Reward Signals (for ML Training)

```rust
fn compute_reward(action: &Action, pre_state: &GameState, post_state: &GameState) -> i32 {
    match action {
        Action::PlaceTower { .. } => {
            let cost = get_maseki_cost(action, pre_state);
            -cost  // immediate negative reward for spending resources
        }
        Action::RepairTower { .. } => {
            let cost = get_repair_cost(action, pre_state);
            -cost
        }
        _ => {
            // Delta rewards: what changed between pre and post state
            let maseki_gained = post_state.resources.魔石 - pre_state.resources.魔石;
            let enemies_killed = post_state.stats.enemies_killed - pre_state.stats.enemies_killed;
            let towers_lost = post_state.stats.towers_disabled - pre_state.stats.towers_disabled;

            maseki_gained + (enemies_killed * 10) - (towers_lost * 50)
        }
    }
}
```

### ML Training Sandbox (Multi-Process)

Because the transport is gRPC, game engine and training process can be separate processes on separate machines:

```bash
# Terminal 1: Game engine (headless, no render)
$ sstd-server --headless --port 50051

# Terminal 2: ML training process (Rust / C++ / Julia / any gRPC-capable lang)
$ ./train_ppo --server-addr 127.0.0.1:50051

# Terminal 3: Human agent watching the ML agent play (render-only client)
$ sstd-client --connect 127.0.0.1:50051 --render-only
```

Curriculum learning:

```rust
let curriculum = vec![
    ActionSpace::new(&["PLACE_TOWER", "UPGRADE_TOWER"]),        // Stage 1: learn tower placement
    ActionSpace::extend(&["PLACE_TRAP", "DEPLOY_MOBILE"]),      // Stage 2: add traps + units
    ActionSpace::extend(&["ASSIGN_HAULER", "SET_MINING_RATE"]), // Stage 3: add economy
    ActionSpace::all(),                                          // Stage 4: full game
];

for stage in curriculum {
    agent.apply_action_mask(stage);
    for episode in 0..episodes_per_stage {
        run_episode(&mut agent, server_addr);
    }
}
```

Self-play (two ML agents vs each other):

```bash
# Both agents connect to the same game server
$ sstd-server --headless --port 50051 &
$ ./train_ppo --agent-id=0 --server-addr 127.0.0.1:50051 &
$ ./train_ppo --agent-id=1 --server-addr 127.0.0.1:50051 &
```

---

## Multiplayer Configurations

All multiplayer modes are expressed as **Agent assignments** to a :

```rust
struct GameInstance {
    agents: Vec<Box<dyn Agent>>,
    map: MapDefinition,
    win_condition: WinCondition,
    rules: GameRules,
}
```

### Single-Player

```
agents:
  - [HumanAgent] at position 0
  - [null] (no opponent / co-op partner)

map:
  paths: 1
  mines: 1
  opponents: 0
```

### PvP (1v1)

```
agents:
  - [HumanAgent | AIAgent] at position 0 (P1)
  - [HumanAgent | AIAgent] at position 1 (P2)

map:
  paths: 4 (cardinal: N, E, S, W)
  mines: 3
    - P1 guaranteed mine: path 1
    - P2 guaranteed mine: path 2
    - Contested mine: path 3
  unused path: 1

win_conditions (checked after each wave):
  - destroy_hub: Destroy opponent's village hub / 魔王
  - mine_control: Control 2+ mines for X consecutive waves (pvp.mineControlWaves, default 5)
  - score_threshold: First to accumulate Y 魔石 score (pvp.scoreThreshold, default 10000)

economy_tradeoff:
  mining_investment = maseki_spent_on_drills + haulers + refueling_infrastructure
  military_investment = total_maseki - mining_investment
```

### Co-op PvE (2 Agents vs 1 AI Agent)

Both P1 and P2 are Agents. Each can be human or AI interchangeably:

```
agents:
  - [HumanAgent | AIAgent] at position 0 (P1 — South)
  - [HumanAgent | AIAgent] at position 1 (P2 — North)
  - [AIAgent] at position 2 (Opponent — West)

map:
  paths: 4
  mines: 4
    - P1 guaranteed mine: South path
    - P2 guaranteed mine: North path
    - Shared mine: where P1 South and P2 North converge (central)
    - AI mines: 3 (on its own paths)
  opponent: agent[2]

shared_mine_depletion:
  when reserves > 0:
    both agents extract simultaneously (each draws mine.miningLoad)
  when reserves == 0:
    enter recovery (mine.recoveryTurns, default 5)
    after recovery:
      replenish to replenishFraction (default 10%)
      depletion queue: FCFS, only one extract per turn

ai_advantage:
  ai_mine_count = 3
  ai_difficulty_mult = coop.aiDifficultyMult (default 1.0)
```

### ML Training Sandbox

```
agents:
  - [MlAgent] at position 0
  - [null] (solo training)
  or
  - [MlAgent] at position 0
  - [MlAgent] at position 1 (self-play / multi-agent training)

observations:
  - Full game state (per-agent visibility disabled in training mode; there is no fog-of-war to disable)
  - Feature-engineered state vector for ML input

action_space:
  - Full Action enum (or curriculum-restricted subset)

reward_signals:
  per_tick_reward: maseki_change + tower_damage_dealt - tower_damage_taken
  per_wave_reward: 100 × waves_cleared - 50 × towers_lost
  per_scenario_reward: 500 × scenario_cleared + bonus_for_difficulty

training_loop:
  for episode in 1..N:
    state = game.reset()
    while not game.done:
      observations = agent.observe(state)
      action = agent.act(observations)
      result = game.apply(action)
      agent.on_action_applied(&action, result)
      agent.store_transition(state, action, result.reward, next_state)
    agent.train(minibatch)
```

---

## Mine Replenishment (All Modes)

```sql
Algorithm: MineReplenishment(mine)
  if mine.maseki_reserves <= 0:
    mine.state = 'recovering'
    mine.recovery_timer = mine.recoveryTurns
  each turn:
    if mine.state == 'recovering':
      mine.recovery_timer -= 1
      if mine.recovery_timer <= 0:
        mine.maseki_reserves = mine.original_capacity × mine.replenishFraction
        mine.state = 'active'
```

<a id="gm-config"></a>
## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| mp_recoveryTurns | int | 5 | Turns before depleted mine replenishes |
| mp_replenishFraction | float | 0.10 | Fraction of original capacity restored |
| mp_miningLoad | int | 10 | 魔石 per miner per extract cycle |
| mp_mineControlWaves | int | 5 | Consecutive waves needed for mine-control win |
| mp_scoreThreshold | int | 10000 | 魔石 score needed for score-threshold win |
| mp_takeoverToggle | boolean | true | Allow takeover rule toggle in lobby |
| mp_coopAiDifficultyMult | float | 1.0 | AI difficulty multiplier in co-op |
| mp_coopAiMineCount | int | 3 | Number of mines AI controls |
| mp_maxQueuedActions | int | 10 | Max queued actions per agent per tick |
| mp_invalidActionPenalty | float | -0.1 | Reward penalty for invalid action (ML) |
| mp_obsEncodingFormat | string | "feature_vector" | Observation encoding format |
| mp_maxStepsPerEpisode | int | 10000 | Max steps per training episode |

<a id="hardcore-config"></a>
## Hardcore Rules

### Death Penalty Enum Table

```sql
CREATE TABLE death_penalties (
    id          INTEGER PRIMARY KEY,
    key         TEXT NOT NULL UNIQUE,          -- 'exp_loss', 'gold_loss', 'item_loss', 'full_reset'
    display_name TEXT NOT NULL,
    description TEXT NOT NULL,
    sort_order  INTEGER NOT NULL DEFAULT 0
);

INSERT INTO death_penalties (key, display_name, description, sort_order) VALUES
    ('exp_loss',    'Experience Loss',    'Lose a fraction of banked ExP', 0),
    ('gold_loss',   'Gold Loss',          'Lose a fraction of gold', 1),
    ('item_loss',   'Item Loss',          'Lose items from inventory', 2),
    ('full_reset',  'Full Reset',         'Reset to last save (ironman = permadeath)', 3);
```

### GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| hc_permadeath | boolean | false | Character death is permanent (no revive) |
| hc_singleSave | boolean | true | Only one save slot allowed |
| hc_ironman | boolean | false | No reloading from save after death |
| hc_noPause | boolean | false | Pausing disabled during combat |
| hc_saveOnExit | boolean | true | Auto-save when exiting to overworld |
| hc_deathPenalty | int | 1 | FK → death_penalties.id (default: gold_loss) |
| hc_deathExpLossPct | float | 0.25 | Fraction of ExP lost on death (if deathPenalty = exp_loss) |
| hc_deathGoldLossPct | float | 0.50 | Fraction of gold lost on death (if deathPenalty = gold_loss) |
| hc_noRetreat | boolean | false | Cannot abandon a scenario mid-wave |
| hc_limitedHealing | boolean | false | Healing items/towers have reduced effectiveness |
| hc_healingReduction | float | 0.5 | Healing effectiveness multiplier (if limitedHealing = true) |

<a id="ascension-config"></a>
## Class Ascension (魔王 Lineage)

### Lineage Tier Enum Table

```sql
CREATE TABLE lineage_tiers (
    id              INTEGER PRIMARY KEY,
    key             TEXT NOT NULL UNIQUE,          -- 'tier_1', 'tier_2', 'tier_3'
    display_name_id TEXT NOT NULL REFERENCES localization(id),
    tier_number     INTEGER NOT NULL UNIQUE,       -- 1, 2, 3
    level_required  INTEGER NOT NULL,              -- level threshold to unlock this tier
    attack_bonus    FLOAT NOT NULL DEFAULT 0.0,    -- fractional bonus, e.g. 0.1 = +10%
    defense_bonus   FLOAT NOT NULL DEFAULT 0.0,
    all_stats_bonus FLOAT NOT NULL DEFAULT 0.0
);

INSERT INTO lineage_tiers (key, display_name_id, tier_number, level_required, attack_bonus, defense_bonus, all_stats_bonus) VALUES
    ('tier_1', 'lineage.tier_1.name', 1, 50,  0.10, 0.00, 0.00),
    ('tier_2', 'lineage.tier_2.name', 2, 100, 0.00, 0.20, 0.00),
    ('tier_3', 'lineage.tier_3.name', 3, 150, 0.00, 0.00, 0.30);
```

### GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| ascension_threshold | int | 50 | Level threshold for class ascension |
| ascension_cost | int | 10000 | Gold cost for ascension |
| max_ascensions | int | 3 | Maximum number of ascensions per class |
| ascension_power_multiplier | float | 2.0 | Power multiplier after each ascension |
| lineage_respec_cost | int | 5000 | Cost to respec lineage path |
| lineage_lock_after_choice | boolean | true | Whether lineage path becomes locked after selection |
| lineage_specialization_bonus | float | 1.5 | Multiplier for specialized lineage paths |

Ascension allows characters to evolve beyond their base class, unlocking lineage-specific abilities and stat boosts. Tier bonuses are read from the `lineage_tiers` enum table, not CSV strings.
