## Support-Bot Repair System

Repair bots are cheap, spammable support drones that auto-repair their hero's domain. Multiple repair bots on the same target divide the workload.

> Everything on this page is a [bot](GDD_Gameplay.Bots-Drones): a manufactured, 魔石-run, HP-based drone — **not** an organic staff member. There is no "organic apprentice" line anywhere in SSTD.

### Shared Formula

All repair-bot calculations use a **constant formula** driven entirely by `sstd_config.sqlite3` constants. A per-item script override is possible in a future phase (Phase 5+ / post-1.0) but is not in scope now. If added, the script language will be **TypeScript**.

Every repair domain exposes exactly three GM Config keys:

| Key Pattern | Purpose |
|-------------|---------|
| `repair.<domain>.cost_m` | Slope multiplier |
| `repair.<domain>.cost_c` | Difficulty-anchored intercept base (default 1) |
| `repair.<domain>.rate` | Base repair per-repair-bot per-turn |

Examples: `repair.gemama.cost_m`, `repair.gemama.cost_c`, `repair.gemama.rate`.

#### Formula (Standard — Linear)

```
damageCost = (currentDamage × cost_m) + (difficulty × cost_c)
repairTurns = ceil(damageCost / (repairBotCount × rate))
```

- **difficulty** — global multiplier (easy = 0.5, normal = 1.0, hard = 2.0)
- `cost_c` defaults to 1, meaning the baseline intercept is exactly the difficulty modifier.
- Minimum 1-turn floor regardless of count.

#### Formula (Optional — Logarithmic)

If diminishing returns on damage cost is desired later, swap the Rust function without a schema migration:

```
damageCost = (cost_m × log₂(currentDamage + 1)) + (difficulty × cost_c)
repairTurns = ceil(damageCost / (repairBotCount × rate))
```

The keys (`cost_m`, `cost_c`, `rate`) stay the same — only the Rust evaluation changes.

- **currentDamage** — amount of damage the target has taken (domain-specific unit: HP, charge, structural integrity)
- **repairBotCount** — number of repair bots currently repairing the same target
- **rate** — base per-repair-bot efficiency (configurable per repair-bot type)

### Support-Bot Types

| Hero | Support Bot | Repair Domain | Notes |
|------|-------------|---------------|-------|
| Gemama | Weapon Repair Bot | Weapon damage | Enchanted weapons take extra wear; repair bots offset the increased degradation |
| Bunnira | *TBD* | *TBD* | Design deferred |
| Lira | *TBD* | *TBD* | Design deferred |
| Nia | *TBD* | *TBD* | Design deferred |

### AI Behavior

- Auto-pick the most-damaged eligible target in range.
- Optional manual targeting (by dragging onto a specific weapon/asset).
- Idle if all targets are at full health.

### Implementation

See [TDD_Repair-System](TechnicalDesign/TDD_Repair-System) for the Rust API, edge case handling, and `populate_002` population script template.