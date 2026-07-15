## Agent-Action Architecture

The game core operates on a uniform **Action** abstraction. Every participant — human player, AI co-op partner, AI opponent — is an **Agent** that produces **Actions**. The game loop never distinguishes between human input and AI inference. Both produce the same type.

```
                    ┌─────────────────────────┐
                    │      Game Engine         │
                    │                         │
                    │  loop {                 │
                    │    state ← tick()       │
                    │    observations ←       │
                    │      observe(state)      │
                    │    for each agent A:     │
                    │      action ← A.act(     │
                    │        observations)     │
                    │      apply(action, state)│
                    │  }                       │
                    │                         │
                    └──────────┬──────────────┘
                               │ Action
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
       ┌────────────┐  ┌────────────┐  ┌────────────┐
       │HumanAgent  │  │  AIAgent   │  │MlAgent     │
       │(kb/mouse)  │  │(scripted)  │  │(RL policy) │
       └────────────┘  └────────────┘  └────────────┘
```

### The Action Enum

Every possible player command is a variant of a unified `Action` type:

```rust
enum Action {
    // ==== TOWERS ====
    PlaceTower { slot_x: i32, slot_y: i32, tower_type: TowerType },
    UpgradeTower { tower_id: EntityId, axis: UpgradeAxis },
    ConvertElement { tower_id: EntityId, new_element: ElementType },
    MountExtension { tower_id: EntityId, extension_type: ExtensionType },
    RepairTower { tower_id: EntityId, repairer_count: u32 },
    CaptureTower { tower_id: EntityId },

    // ==== TRAPS ====
    PlaceTrap { slot_x: i32, slot_y: i32, trap_type: TrapType },
    RefuelTrap { trap_id: EntityId },
    DecommissionTrap { trap_id: EntityId },  // thief action

    // ==== MOBILE UNITS ====
    DeployMobile { unit_type: MobileUnitType, tower_id: EntityId },
    SetGuardMode { unit_id: EntityId, mode: GuardMode },  // Aggressive | Defensive
    SetPatrolRoute { unit_id: EntityId, waypoints: Vec<EntityId> },

    // ==== TRANSPORT ====
    AssignHauler { mine_id: EntityId, destination: EntityId, count: u32 },
    UpgradeRoad { segment_id: EntityId, tier: RoadTier },
    UpgradeTrack { segment_id: EntityId, tier: TrackTier },
    BuildRefuelingStation { slot_x: i32, slot_y: i32, waypoint_id: EntityId },
    RescueStranded { transport_id: EntityId },

    // ==== TELEPORTER ====
    PlaceTeleporterPad { slot_x: i32, slot_y: i32 },
    LinkTeleporters { source_id: EntityId, dest_id: EntityId, link_type: LinkType },
    UpgradeTeleporter { pad_id: EntityId, axis: TeleporterAxis },  // Range|Load|Aperture

    // ==== MINING ====
    SetMiningRate { mine_id: EntityId, rate: MiningRate },
    ConvertMiningBranch { mine_id: EntityId, branch: MiningBranch },  // harvester ↔ conveyor
    AssignWorkers { mine_id: EntityId, count: u32 },

    // ==== UNIT TRAINING ====
    TrainUnits { discipline: TrainingDiscipline, count: u32 },
    GuildHallPull { pool: GachaPool },
    AssignBoukensha { boukensha_id: EntityId, task: BoukenshaTask },

    // ==== PROGRESSION ====
    PurchaseSkillNode { character_id: EntityId, node_key: String },
    RespecBranch { character_id: EntityId, branch: String },
    DistributeClanExp { template: DistributionTemplate, targets: Vec<EntityId> },
    AscendMaou {},

    // ==== ECONOMY ====
    SetExPDistribution { template: ExpTemplate },
    UpgradeProcessingBuilding { building_id: EntityId },

    // ==== META ====
    EndTurn {},
    Pause {},
    SaveGame {},
    LoadGame {},
    OpenMenu {},
}
```

Every human input (key press, mouse click, drag-drop, hotkey) is translated into one of these Action variants. Every AI output (policy network head, scripted decision tree) also produces the same variants.

### The Agent Trait

```rust
trait Agent {
    /// Called each tick. Returns the observations available to this agent
    /// (fog-of-war filtered, partial, or full depending on game mode).
    fn observe(&self, state: &GameState) -> Observations;

    /// Called each action phase. Returns the action the agent wants to take.
    /// The game engine apply()s it atomically.
    fn act(&mut self, observations: &Observations) -> Action;

    /// Optional: called after apply() so the agent can update internal state
    /// (e.g., ML agent stores reward, human agent clears input buffer).
    fn on_action_applied(&mut self, action: &Action, result: ActionResult) {}
}
```

### HumanAgent (Keyboard/Mouse → Action)

```rust
struct HumanAgent {
    input_buffer: VecDeque<RawInput>,
    action_queue: VecDeque<Action>,
    ui_state: UIState,
}

impl Agent for HumanAgent {
    fn observe(&self, state: &GameState) -> Observations {
        // 1. Read game state
        // 2. Apply fog-of-war filtering
        // 3. Return partial observations visible to this player
    }

    fn act(&mut self, _observations: &Observations) -> Action {
        // 1. Collect RawInput since last tick:
        //    - mouse clicks → screen coordinates
        //    - keyboard presses → hotkeys
        //    - drag-drop → (source, target) pairs
        //    - menu selections → UI element IDs
        //
        // 2. Translate RawInput into Action via UI context:
        //    - click on empty slot + select tower from panel
        //      → Action::PlaceTower { slot_x, slot_y, tower_type }
        //    - click on disabled tower + click "Repair"
        //      → Action::RepairTower { tower_id }
        //    - hotkey 'B' + click on slot
        //      → Action::PlaceTrap { slot_x, slot_y, trap_type::Caltrops }
        //
        // 3. Push to action_queue, return front
        self.action_queue.pop_front()
              .unwrap_or(Action::Pause {})
    }
}
```

### AIAgent (Scripted / ML → Action)

```rust
struct AIAgent {
    policy: Box<dyn Policy>,          // ML model or scripted decision tree
    memory: AgentMemory,
    difficulty_mult: f32,
}

impl Agent for AIAgent {
    fn observe(&self, state: &GameState) -> Observations {
        // Full state for AI opponent (cheat), or fog-of-war filtered
        // for co-op AI teammate playing fairly
    }

    fn act(&mut self, observations: &Observations) -> Action {
        // 1. Encode observations into feature vector / state representation
        // 2. Query policy:
        //    - ML: policy.network.forward(state) → action_logits
        //    - Scripted: decision tree → action
        // 3. Return action
        self.policy.sample(observations, &self.memory)
    }
}
```

### ML Training Sandbox

Because the game only sees Actions, any agent can be swapped out at runtime:

```
GameLoop {
    // Training mode: wrap an ML agent
    let agent = MlAgent::new(policy_network, &[
        ActionSpace::all_variants(),     // full action space
        ActionSpace::subset(...),        // or restricted for curriculum learning
    ]);

    // Human play: same loop
    let agent = HumanAgent::new(input_device);

    // Co-op: one human + one ML
    let agents: [Box<dyn Agent>; 2] = [
        Box::new(HumanAgent::new(keyboard_mouse)),
        Box::new(MlAgent::new(coop_policy)),
    ];

    // PvP: two human agents
    let agents: [Box<dyn Agent>; 2] = [
        Box::new(HumanAgent::new(p1_device)),
        Box::new(HumanAgent::new(p2_device)),
    ];
}
```

For reinforcement learning:

- **Observation space**: serialized `GameState` (grid of slots, entity positions, resource counts, wave state, tech tree state). Fog-of-war applied per-agent.
- **Action space**: the `Action` enum, with invalid actions masked out at the game-rule level (can't place tower on occupied slot).
- **Reward signal**: computed from `ActionResult` after `apply()` — maseki gained, towers destroyed, waves cleared, etc.
- **Curriculum**: restrict action space early (e.g., only `PlaceTower` + `TrainUnits`), expand as agent proficiency improves.

### Action Validation

```rust
fn validate_action(action: &Action, state: &GameState) -> Result<(), InvalidAction> {
    match action {
        Action::PlaceTower { slot_x, slot_y, .. } => {
            if !is_within_bounds(*slot_x, *slot_y) { return Err(OutOfBounds); }
            if is_slot_occupied(*slot_x, *slot_y, state) { return Err(SlotOccupied); }
            if !player_has_resources(action, state) { return Err(InsufficientMaseki); }
            Ok(())
        }
        // ... every action variant validated
    }
}
```

Invalid actions are silently dropped (human) or negatively rewarded (ML). The game state is never mutated by an invalid action.

---

## Multiplayer Configurations

All multiplayer modes are expressed as **Agent assignments** to a `GameInstance`:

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
  - destroy_hub: Destroy opponent's village hub / Maou
  - mine_control: Control 2+ mines for X consecutive waves (pvp.mineControlWaves, default 5)
  - score_threshold: First to accumulate Y maseki score (pvp.scoreThreshold, default 10000)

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
  - Full game state (no fog-of-war in training mode)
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

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `mine.recoveryTurns` | int | 5 | Turns before depleted mine replenishes |
| `mine.replenishFraction` | float | 0.10 | Fraction of original capacity restored |
| `mine.miningLoad` | int | 10 | Maseki per miner per extract cycle |
| `pvp.mineControlWaves` | int | 5 | Consecutive waves needed for mine-control win |
| `pvp.scoreThreshold` | int | 10000 | Maseki score needed for score-threshold win |
| `pvp.takeoverToggleEnabled` | boolean | true | Allow takeover rule toggle in lobby |
| `coop.aiDifficultyMult` | float | 1.0 | AI difficulty multiplier in co-op |
| `coop.aiMineCount` | int | 3 | Number of mines AI controls |
| `agent.actionQueueSize` | int | 10 | Max queued actions per agent per tick |
| `agent.invalidActionPenalty` | float | -0.1 | Reward penalty for invalid action (ML) |
| `ml.observationEncoding` | string | "feature_vector" | Observation encoding format |
| `ml.maxEpisodeSteps` | int | 10000 | Max steps per training episode |
