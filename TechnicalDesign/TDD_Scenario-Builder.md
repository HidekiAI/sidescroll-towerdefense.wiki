# TDD: Scenario Builder

## Terminology Hierarchy

```
Scenario          Named playable mission (e.g. "Magma Caverns")
├── Stage         Difficulty/progression tier (explicit int, e.g. Stage 3)
│   ├── Wave      Enemy spawn group; AI Director composes from budget + roster
│   └── Screen    Single playable viewport area (see TDD_Map-World)
└── Corridor      Linear chain of screens (see TDD_Map-World)
```

| Term | Definition | Example |
|------|------------|---------|
| **Scenario** | A named, authored playable unit. Owns screen/corridor composition, wave definitions per stage, completion conditions, and reward tables. | `"Magma Caverns"`, `"The Frozen Pass"`, `"Abyssal Depths"` |
| **Stage** | An explicit integer representing difficulty/progression tier. Each scenario is authored at a specific stage. Players advance stage by completing scenarios. `stage_unlock` on screens = player needs Stage ≥ N to pass. | `Stage 1` (easy), `Stage 5` (hard). Same scenario "Magma Caverns" can be played at Stage 3 or Stage 5. |
| **Wave** | A single enemy spawn group for a given scenario+stage. AI Director composes the wave dynamically from budget, roster, and counter-pick logic. Multiple waves per scenario. Wave progress persists across screen transitions within the scenario. | Wave 1: vanguard + line, Wave 2: vanguard + rear + flankers |
| **Screen** | A single playable viewport area (see [TDD_Map-World](TDD_Map-World)). The atomic unit of terrain and layout. | `desert_corridor_2edgeway_ew.screen.sqlite3` |

### What "Scene" Is Not

"Scene" is **not** a gameplay term in this codebase. It refers exclusively to the graphics/engine layer (scene graph, render pipeline, scene-load boundaries between isometric village and side-scroll corridors). Auto-save triggers fire on **screen transitions** and **scenario transitions**, not "scene changes."

---

## Scenario Definition

Each scenario is represented by a row in `scenario_defs`:

```sql
CREATE TABLE scenario_defs (
    id                  INTEGER PRIMARY KEY,
    key                 TEXT NOT NULL UNIQUE,     -- 'magma_caverns', 'frozen_pass'
    name_key            TEXT NOT NULL,            -- localization key for display name
    description_key     TEXT NOT NULL,            -- localization key for description
    stage               INTEGER NOT NULL,         -- difficulty/progression tier
    min_stage_unlock    INTEGER NOT NULL DEFAULT 0,  -- player must have stage ≥ this to attempt
    world_map_x         REAL,                     -- position on the village world map (optional)
    world_map_y         REAL,                     -- position on the village world map (optional)
    icon_key            TEXT,                     -- icon displayed on world map
    is_repeatable       BOOLEAN NOT NULL DEFAULT 1   -- can be replayed at higher stages
);
```

Stage progression:
- Player's current stage = the highest `stage` value among all scenarios they have completed.
- A scenario is playable when `player_stage >= scenario.min_stage_unlock`.
- Completing a scenario whose `stage > player_stage` advances the player's stage.
- `stage_unlock` on screen_instances = `player_stage >= stage_unlock` to walk through (corridor gate).

### Scenario Screen Composition

```sql
CREATE TABLE scenario_screens (
    id                  INTEGER PRIMARY KEY,
    scenario_id         INTEGER NOT NULL REFERENCES scenario_defs(id) ON DELETE CASCADE,
    corridor_id         INTEGER NOT NULL REFERENCES corridor_definitions(id),
    screen_instance_id  INTEGER NOT NULL REFERENCES screen_instances(id),
    sort_order          INTEGER NOT NULL,         -- 0-based order in scenario
    UNIQUE(scenario_id, sort_order)
);
```

A scenario references existing corridor_definitions and screen_instances from the map. Multiple scenarios can share the same screens (same template, different placed_entities, different stage_unlock values).

---

## Completion Requirements

Requirements are composable — a scenario can require any combination:

```sql
CREATE TABLE scenario_completion_requirements (
    id                  INTEGER PRIMARY KEY,
    scenario_id         INTEGER NOT NULL REFERENCES scenario_defs(id) ON DELETE CASCADE,
    requirement_type    TEXT NOT NULL,             -- 'clear_all_waves', 'protect_target', 'survive_duration', 'kill_boss'
    target_id           INTEGER,                   -- entity_instance_id for protect/kill targets
    target_count        INTEGER DEFAULT 1,        -- how many to kill/protect
    duration_ms         INTEGER,                   -- survive duration in milliseconds
    fail_condition      TEXT DEFAULT 'any',        -- 'any' = any fail = scenario lost; 'all' = all must fail
    UNIQUE(scenario_id, requirement_type, target_id)
);
```

| Type | Description | Example |
|------|-------------|---------|
| `clear_all_waves` | Defeat all enemy waves in the scenario | Standard scenario |
| `protect_target` | Keep a specific entity alive | Protect the village gate |
| `survive_duration` | Survive for N milliseconds | Timed holdout |
| `kill_boss` | Defeat a specific boss entity | Boss encounter |

A scenario is **completed** when **all** its requirements are met. It is **failed** when any `fail_condition = 'any'` requirement is violated (e.g., boss kills target → fail).

---

## Wave Definitions

Waves are defined per scenario + stage. Each wave provides the AI Director with parameters:

```sql
CREATE TABLE scenario_wave_defs (
    id                  INTEGER PRIMARY KEY,
    scenario_id         INTEGER NOT NULL REFERENCES scenario_defs(id) ON DELETE CASCADE,
    stage               INTEGER NOT NULL,          -- which stage this wave belongs to
    wave_number         INTEGER NOT NULL,          -- 1-based wave index within scenario
    label               TEXT,                      -- optional name for debugging
    budget_multiplier   REAL NOT NULL DEFAULT 1.0, -- multiplies AI Director's base budget
    roster_tier_min     INTEGER NOT NULL DEFAULT 1, -- minimum enemy tier available
    roster_tier_max     INTEGER NOT NULL DEFAULT 1, -- maximum enemy tier available
    min_waves_before_boss INTEGER DEFAULT 0,       -- minimum waves before boss can appear
    force_boss          TEXT,                      -- entity_key of boss to force (optional)
    spawn_interval_ms   INTEGER DEFAULT 5000,      -- ms between unit spawns within wave
    spawn_location      TEXT DEFAULT 'corridor',   -- 'corridor_start', 'edgeways', 'custom_waypoints'
    UNIQUE(scenario_id, stage, wave_number)
);
```

The AI Director (see [TDD_AI-Director](TDD_AI-Director)) takes these parameters and:
1. Computes base budget = `ai_baseEnemyPoints × budget_multiplier`
2. Filters roster to `roster_tier_min..roster_tier_max`
3. Applies distance scaling, wave scaling, and counter-pick logic
4. Composes convoy (vanguard / line / rear / flankers)

Wave progress persists across screen transitions within the same scenario. When the player moves to the next screen, the current wave continues (surviving enemies carry over).

### Example: Magma Caverns, Stage 3

```sql
INSERT INTO scenario_wave_defs (scenario_id, stage, wave_number, budget_multiplier, roster_tier_min, roster_tier_max) VALUES
(1, 3, 1, 0.8, 1, 2),   -- easier intro wave
(1, 3, 2, 1.0, 1, 2),   -- standard
(1, 3, 3, 1.2, 1, 3),   -- harder, wider roster
(1, 3, 4, 1.5, 2, 3),   -- pinnacle
(1, 3, 5, 2.0, 3, 3);   -- boss wave (tier 3 only)
```

When replayed at Stage 5, the same scenario uses `stage=5` entries:

```sql
INSERT INTO scenario_wave_defs (scenario_id, stage, wave_number, budget_multiplier, roster_tier_min, roster_tier_max) VALUES
(1, 5, 1, 1.0, 2, 3),
(1, 5, 2, 1.3, 2, 3),
(1, 5, 3, 1.6, 3, 4),
(1, 5, 4, 2.0, 3, 4),
(1, 5, 5, 2.5, 4, 4);  -- boss wave
```

---

## Stage Progression

### Player Stage Calculation

```
current_player_stage = max(completed_scenario.stage for all completed scenarios)
```

- Start: `current_player_stage = 0`
- Complete a `stage=3` scenario → `current_player_stage = 3`
- Can now access screens with `stage_unlock ≤ 3`

### Stage Gating

| Gate | Condition | Effect |
|------|-----------|--------|
| Scenario access | `player_stage >= scenario.min_stage_unlock` | Scenario appears on world map |
| Screen traversal | `player_stage >= screen_instances.stage_unlock` | Walk through corridor gate |
| Teleporter | Bypasses `stage_unlock` entirely | Teleporter links ignore stage gates |
| Wave roster | `scenario_wave_defs.roster_tier_max` | Which enemies can spawn |

### Replay at Higher Stages

When `scenario_defs.is_repeatable = 1`, the player can replay the scenario at any higher stage. The player selects their desired stage from the world map UI. The game loads `scenario_wave_defs WHERE stage = selected_stage`.

Replaying does not regress the player's stage — only the highest completed stage counts.

---

## Rewards

Rewards use a **base + scaling** model: a fixed table per scenario provides base values; stage and wave-clear ratio apply multipliers.

### Reward Table

```sql
CREATE TABLE scenario_rewards (
    id                  INTEGER PRIMARY KEY,
    scenario_id         INTEGER NOT NULL REFERENCES scenario_defs(id) ON DELETE CASCADE,
    stage               INTEGER NOT NULL,          -- which stage this reward row applies to
    base_exp            INTEGER NOT NULL DEFAULT 0,
    base_maseki         INTEGER NOT NULL DEFAULT 0,
    item_key            TEXT,                      -- optional guaranteed item drop
    item_count          INTEGER DEFAULT 1,         -- quantity of guaranteed item
    unlock_scenario_id  INTEGER REFERENCES scenario_defs(id),  -- scenario to unlock on completion
    UNIQUE(scenario_id, stage)
);
```

### Scaling Formula

```
final_exp    = base_exp    × stage_multiplier × wave_clear_ratio
final_maseki = base_maseki × stage_multiplier × wave_clear_ratio
```

| Variable | Source | Example |
|----------|--------|---------|
| `base_exp`, `base_maseki` | `scenario_rewards` row `WHERE scenario_id = X AND stage = Y` | `base_exp = 500` |
| `stage_multiplier` | GM Config key `reward_stage_multiplier_{stage}` | Stage 3 → 1.5×, Stage 5 → 2.5× |
| `wave_clear_ratio` | `waves_cleared / total_waves` at completion | 4/5 waves → 0.8× |

GM Config defaults:

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `reward_stage_multiplier_base` | float | 1.0 | Stage multiplier = base + (stage - 1) × increment |
| `reward_stage_multiplier_increment` | float | 0.3 | Added per stage above 1 |
| `reward_wave_clear_bonus` | float | 0.2 | Bonus multiplier for clearing all waves (applied on top of ratio) |

Example: Scenario "Magma Caverns" at Stage 3, 5/5 waves cleared:
- `stage_multiplier` = 1.0 + (3-1) × 0.3 = 1.6
- `wave_clear_ratio` = 5/5 = 1.0 (all cleared; `reward_wave_clear_bonus` = 1.2×)
- `final_exp` = 500 × 1.6 × 1.2 = 960

### Unlock Chaining

When `unlock_scenario_id` is set, completing this scenario makes that scenario visible on the world map (its `min_stage_unlock` must also be satisfied). This creates linear unlock chains:

```
Stage 1: "The Frozen Pass" → unlocks "Magma Caverns"
Stage 3: "Magma Caverns"  → unlocks "Abyssal Depths"
Stage 5: "Abyssal Depths"  → unlocks "The Core"
```

---

## Relationship to Existing Systems

| System | Link |
|--------|------|
| [TDD_AI-Director](TDD_AI-Director) | Wave composition algorithm, budget, counter-pick, roster |
| [TDD_Map-World](TDD_Map-World) | Screen layout, `stage_unlock` on screen_instances, corridors |
| [TDD_ExP-System](TDD_ExP-System) | Rewards on scenario completion |
| [TDD_GM-Config](TDD_GM-Config) | Tuning parameters (ai_baseEnemyPoints, etc.) |
| [TDD_Entity-Instance-System](TDD_Entity-Instance-System) | Entity persistence across scenario transitions |
| [TDD_Transport-Infrastructure](TDD_Transport-Infrastructure) | Edgeway transport linking scenarios |
| [TDD_Teleporter-Network](TDD_Teleporter-Network) | Teleporter links bypass stage_unlock |

## Open Questions

| # | Question | Resolution |
|---|----------|------------|
| **S5** | Should `stage` on `scenario_defs` default to `min_stage_unlock` at creation time? | **B: Manual** — designer always sets both explicitly. No auto-copy. |
| **S6** | How are scenario-completion rewards defined? | **C: Base + scaling** — fixed `scenario_rewards` table × stage multiplier × wave-clear ratio. Implemented above. |
| **S7** | Should wave definitions inherit from a lower stage if not overridden? | **B: Yes, cascade down** — Stage 5 uses Stage 4's wave 3 if no Stage-5 wave 3 exists. Reduces duplication for incremental difficulty bumps. |
