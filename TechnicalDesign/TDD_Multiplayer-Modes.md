## Single-Player

```sql
map_definition:
  paths: 1
  mines: 1
  opponents: 0
  mine_depletion_mode: single (only one player extracts)
```

## PvP (1v1)

### Map Layout

```sql
map_definition:
  paths: 4 (cardinal: N, E, S, W)
  mines: 3
    - P1 guaranteed mine: path 1 (e.g., North)
    - P2 guaranteed mine: path 2 (e.g., South)
    - Contested mine: path 3 (e.g., West/East — the path connecting both players)
  unused path: 1 (e.g., East — blocked or empty)
```

### Win Condition

```sql
win_conditions (configurable in lobby):
  - destroy_hub: Destroy opponent's village hub / Maou
  - mine_control: Control 2+ mines for X consecutive waves (configurable: pvp.mineControlWaves, default 5)
  - score_threshold: First to accumulate Y maseki score (configurable: pvp.scoreThreshold, default 10000)

checked: after each wave
```

### Economy-Military Trade-Off

```sql
mining_investment = maseki_spent_on_drills + haulers + refueling_infrastructure
military_investment = total_maseki - mining_investment

thrifty_extraction: extract slowly → leaves maseki in ground → less mining infra cost → more military budget
over_mining: strip fast → short-term wealth → high infra cost → less military budget
```

## Co-op PvE (2 Players vs 1 AI)

### Map Layout

```sql
map_definition:
  paths: 4
  mines: 4
    - P1 guaranteed mine: South path
    - P2 guaranteed mine: North path
    - Shared mine: where P1 South and P2 North converge (central)
    - AI mines: 3 (on its own paths — West/East approach)
  opponent: AI (approaches from West)
```

### Shared Mine Depletion Queue

```sql
Algorithm: MineDepletionQueue(shared_mine)
  when shared_mine.maseki_reserves > 0:
    P1 can extract AND P2 can extract (simultaneous, each draws mine.miningLoad)
  when shared_mine.maseki_reserves == 0:
    enter recovery_period (configurable: mine.recoveryTurns, default 5 turns)
    after recovery:
      replenish to replenishFraction (configurable: mine.replenishFraction, default 0.10 = 10%)
    during recovery + post-replenish trickle:
      -- depletion queue (FCFS)
      miner_queue = [P1, P2]  (first requested, first served)
      only ONE miner can extract per turn from the replenished trickle
```

### AI Advantage

```sql
ai_mine_count = 3
ai_difficulty_mult = 1.0 (normal) / 1.2 (hard)
-- AI's 3 mines cycle: one recovers, two produce → continuous income
-- Player must win through efficiency, not raw economy
```

## Mine Replenishment (All Modes)

```sql
Algorithm: MineReplenishment(mine)
  if mine.maseki_reserves <= 0:
    mine.state = 'recovering'
    mine.recovery_timer = mine.recoveryTurns  (default: 5 turns)
  each turn:
    if mine.state == 'recovering':
      mine.recovery_timer -= 1
      if mine.recovery_timer <= 0:
        mine.maseki_reserves = mine.original_capacity × mine.replenishFraction  (default: 10%)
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
