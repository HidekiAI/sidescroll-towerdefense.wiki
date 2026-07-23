## Apprentice Repair System

Apprentices are cheap, spammable support units that auto-repair their hero's domain. Multiple apprentices on the same target divide the workload.

### Shared Formula

All apprentice repair calculations use a **constant formula** driven entirely by `sstd_config.sqlite3` constants. A per-item script override is possible in a future phase (Phase 5+ / post-1.0) but is not in scope now. If added, the script language will be **TypeScript**.

Every apprentice domain exposes exactly three GM Config keys:

| Key Pattern | Purpose |
|-------------|---------|
| `repair.<domain>.cost_m` | Slope multiplier |
| `repair.<domain>.cost_c` | Difficulty-anchored intercept base (default 1) |
| `repair.<domain>.rate` | Base repair per-apprentice per-turn |

Examples: `repair.gemama.cost_m`, `repair.gemama.cost_c`, `repair.gemama.rate`.

#### Formula (Standard — Linear)

```
damageCost = (currentDamage × cost_m) + (difficulty × cost_c)
repairTurns = ceil(damageCost / (apprenticeCount × rate))
```

- **difficulty** — global multiplier (easy = 0.5, normal = 1.0, hard = 2.0)
- `cost_c` defaults to 1, meaning the baseline intercept is exactly the difficulty modifier.
- Minimum 1-turn floor regardless of count.

#### Formula (Optional — Logarithmic)

If diminishing returns on damage cost is desired later, swap the Rust function without a schema migration:

```
damageCost = (cost_m × log₂(currentDamage + 1)) + (difficulty × cost_c)
repairTurns = ceil(damageCost / (apprenticeCount × rate))
```

The keys (`cost_m`, `cost_c`, `rate`) stay the same — only the Rust evaluation changes.

- **currentDamage** — amount of damage the target has taken (domain-specific unit: HP, charge, structural integrity)
- **apprenticeCount** — number of apprentices currently repairing the same target
- **rate** — base per-apprentice efficiency (configurable per apprentice type)

### Apprentice Types

| Hero | Apprentice | Repair Domain | Notes |
|------|-----------|---------------|-------|
| Gemama | Weapon Repairer | Weapon damage | Enchanted weapons take extra wear; repairers offset the increased degradation |
| Bunnira | *TBD* | *TBD* | Design deferred |
| Lira | *TBD* | *TBD* | Design deferred |
| Nia | *TBD* | *TBD* | Design deferred |

### AI Behavior

- Auto-pick the most-damaged eligible target in range.
- Optional manual targeting (by dragging onto a specific weapon/asset).
- Idle if all targets are at full health.

### Implementation

See [TDD_Repair-System](TechnicalDesign/TDD_Repair-System) for the Rust API, edge case handling, and `populate_002` population script template.
