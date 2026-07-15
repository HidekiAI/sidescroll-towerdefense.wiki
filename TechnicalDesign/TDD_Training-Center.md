## Training Center

### Architecture (University Model)

One building, multiple parallel disciplines. Training in one discipline does not block another.

### Apprentice Level Formulas

```sql
repairer_level = f(Gemama.level, Lila.level)
  = floor((Gemama.level + Lila.level) / 2)  -- average, rounded down

thief_level = f(Serafina.level, Elara.level)
  = floor((Serafina.level + Elara.level) / 2)

guard_merc_level = f(Maou.level, Fheem.level)
  = floor((Maou.level + Fheem.level) / 2)

scout_level = f(Elara.level, Serafina.level)
  = floor((Elara.level + Serafina.level) / 2)
```

### Cost & Time

```sql
training_cost = base_cost + (level × level_cost_multiplier)
  -- maseki cost
  -- base_cost: configurable (trainingCenter.baseCost, default 10 maseki)
  -- level_cost_multiplier: configurable (trainingCenter.levelCostMult, default 5)

training_time = base_time + (level × level_time_multiplier)
  -- in seconds
  -- base_time: configurable (trainingCenter.baseTime, default 30s)
  -- level_time_multiplier: configurable (trainingCenter.levelTimeMult, default 10s)

-- Parallel: multiple disciplines train simultaneously
-- No queue: each discipline runs independently
```

### Apprentice Level Cap

```sql
apprentice_max_level = floor(support_character_level / 2)
-- A Lv40 Gemama can train up to Lv20 repairers
```

### Unit Properties

```sql
ALL training center units:
  - Gain zero ExP (no persistence)
  - Do not revive on death
  - "If they die, train more" — disposable
  - Higher support character levels unlock higher-tier apprentices automatically
```

## Guild Hall (Boukensha / Gacha)

### Boukensha Properties vs Training Center

| Property | Training Center | Guild Hall (Boukensha) |
|---|---|---|
| Persistence | None (die = gone) | Cross-scenario persistent |
| ExP gain | None | Normal ExP gain, level up |
| Death | Permanent | Revive (cooldown or fee) |
| Skills | None (stat-based only) | Unique skills (rarity + type) |
| Rarity | N/A | R, SR, SSR, UR |
| Cost | Maseki + time | Gacha pulls (tickets/maseki) |
| Interaction | Support staff levels determine tier | Boukensha levels + unique abilities |

### Guild Hall Integration Formulas

```sql
-- Paired boukensha + training center synergy:
-- IF player has a boukensha thief AND a training center thief on the same team:
detection_radius_bonus = boukensha_thief.level × 0.1  (+10% per level)
  -- applied to training center thief's detection radius

-- IF player has a boukensha guard escorting a training center repairer:
repairer_damage_reduction = boukensha_guard.level × 0.05  (-5% damage taken per level)
```

### Revive Mechanics

```sql
revive_cooldown = max(1, base_cooldown - rarity_bonus)  -- in scenarios
  -- R: 5 scenarios, SR: 3, SSR: 1, UR: 0 (revives immediately)

-- Alternative: revive fee
revive_fee = base_fee × (1 + level × 0.1)
  -- base_fee: configurable (guildHall.reviveBaseFee, default 100 maseki)
```

## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| `trainingCenter.baseCost` | int | 10 | Base maseki cost to train a unit |
| `trainingCenter.levelCostMult` | int | 5 | Extra maseki per level of trainee |
| `trainingCenter.baseTime` | int | 30 | Base training time in seconds |
| `trainingCenter.levelTimeMult` | int | 10 | Extra seconds per level of trainee |
| `trainingCenter.apprenticeLevelDivisor` | int | 2 | Apprentice level = floor(support.level / divisor) |
| `guildHall.reviveBaseFee` | int | 100 | Base maseki fee for boukensha revive |
| `guildHall.reviveCooldown.R` | int | 5 | Scenarios to wait before revive (R) |
| `guildHall.reviveCooldown.SR` | int | 3 | Scenarios to wait before revive (SR) |
| `guildHall.reviveCooldown.SSR` | int | 1 | Scenarios to wait before revive (SSR) |
| `guildHall.reviveCooldown.UR` | int | 0 | Scenarios to wait before revive (UR) |
| `guildHall.detectionBonusPerLevel` | float | 0.10 | Detection radius bonus per boukensha level |
| `guildHall.damageReductionPerLevel` | float | 0.05 | Damage reduction per boukensha escort level |
