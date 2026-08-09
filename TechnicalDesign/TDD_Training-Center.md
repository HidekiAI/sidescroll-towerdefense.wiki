## Training Center

### Architecture (University Model)

One building, multiple parallel disciplines. Training in one discipline does not block another.

### Support-Bot Level Formulas

```sql
repairer_level = f(Gemama.level, Lila.level)
  = floor((Gemama.level + Lila.level) / 2)  -- average, rounded down

thief_level = f(Serafina.level, Elara.level)
  = floor((Serafina.level + Elara.level) / 2)

guard_merc_level = f(魔王.level, Feemu.level)
  = floor((魔王.level + Feemu.level) / 2)

scout_level = f(Elara.level, Serafina.level)
  = floor((Elara.level + Serafina.level) / 2)
```

### Cost & Time

```sql
training_cost = base_cost + (level × level_cost_multiplier)
  -- 魔石 cost
  -- base_cost: configurable (trainingCenter.baseCost, default 10 魔石)
  -- level_cost_multiplier: configurable (trainingCenter.levelCostMult, default 5)

training_time = base_time + (level × level_time_multiplier)
  -- in seconds
  -- base_time: configurable (trainingCenter.baseTime, default 30s)
  -- level_time_multiplier: configurable (trainingCenter.levelTimeMult, default 10s)

-- Parallel: multiple disciplines train simultaneously
-- No queue: each discipline runs independently
```

### Support-Bot Level Cap

```sql
support_bot_max_level = floor(support_character_level / 2)
-- A Lv40 Gemama can program up to Lv20 Weapon Repair Bots
```

### Unit Properties

```sql
ALL training center support bots:
  - Gain zero ExP (no persistence)
  - Do not revive on destruction
  - "If they die, program more" — disposable bots
  - Higher support character levels unlock higher-tier support bots automatically
  - Manufactured (factory/workshop) + role-programmed here; see [Bots & Drones](GameDesign/GDD_Gameplay.Bots-Drones#bot-manufacturing--deployment)
```

## Guild Hall (冒険者 / Gacha)

### 冒険者 Properties vs Training Center

| Property | Training Center | Guild Hall (冒険者) |
|---|---|---|
| Persistence | None (die = gone) | Cross-scenario persistent |
| ExP gain | None | Normal ExP gain, level up |
| Death | Permanent | Revive (cooldown or fee) |
| Skills | None (stat-based only) | Unique skills (rarity + type) |
| Rarity | N/A | R, SR, SSR, UR |
| Cost | 魔石 + time | Gacha pulls (tickets/魔石) |
| Interaction | Support staff levels determine tier | 冒険者 levels + unique abilities |

### Guild Hall Integration Formulas

```sql
-- Paired 冒険者 + training center synergy:
-- IF player has a 冒険者 thief AND a training center thief on the same team:
detection_radius_bonus = boukensha_thief.level × 0.1  (+10% per level)
  -- applied to training center thief's detection radius

-- IF player has a 冒険者 guard escorting a training center repairer:
repairer_damage_reduction = boukensha_guard.level × 0.05  (-5% damage taken per level)
```

### Revive Mechanics

```sql
revive_cooldown = max(1, base_cooldown - rarity_bonus)  -- in scenarios
  -- R: 5 scenarios, SR: 3, SSR: 1, UR: 0 (revives immediately)

-- Alternative: revive fee
revive_fee = base_fee × (1 + level × 0.1)
  -- base_fee: configurable (guildHall.reviveBaseFee, default 100 魔石)
```

<a id="gm-config"></a>
## GM Config Parameters

| Key | Type | Default | Description |
|---|---|---|---|
| training_baseCost | int | 10 | Base 魔石 cost to train a unit |
| training_levelCostMult | int | 5 | Extra 魔石 per level of trainee |
| training_baseTime | int | 30 | Base training time in seconds |
| training_levelTimeMult | int | 10 | Extra seconds per level of trainee |
| training_levelDivisor | int | 2 | Support-bot level = floor(support.level / divisor) |
| training_guildReviveBaseFee | int | 100 | Base 魔石 fee for 冒険者 revive |
| training_guildReviveCooldownR | int | 5 | Scenarios to wait before revive (R) |
| training_guildReviveCooldownSR | int | 3 | Scenarios to wait before revive (SR) |
| training_guildReviveCooldownSSR | int | 1 | Scenarios to wait before revive (SSR) |
| training_guildReviveCooldownUR | int | 0 | Scenarios to wait before revive (UR) |
| training_detectionRadiusBonusPerLevel | float | 0.10 | Detection radius bonus per 冒険者 level |
| training_damageReductionPerEscortLevel | float | 0.05 | Damage reduction per 冒険者 escort level |
