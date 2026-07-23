## Gemama — The Enchantress (Walk-By Enchantment)

**Role**: Weapon buffer / aura support.

### Mechanic — Walk-By Enchantment

While Gemama moves (or idles near weapons), she emits a short-range aura. Any weapon inside the aura gains a stacking damage buff per tick. The effect decays when she leaves range.

- AoE radius: *TBD*
- Tick interval: every N frames (configurable via GM Config)
- Stack ceiling: *TBD* (hard cap or diminishing returns)
- Decay rate: *TBD* (full drain after X seconds away)

**Strategic use**: Positioned along the kill corridor to "paint" weapons before a wave hits. Encourages clustering around her path.

### Apprentice Domain

| Domain | Apprentice | Repair Target |
|--------|------------|---------------|
| `gemama` | Weapon Repairer | Weapon current damage |

Weapons enchanted by Gemama take extra wear; Weapon Repairers offset the increased degradation. See [Apprentice Repair](GDD_Apprentice-Repair) for the full repair formula.

### Design Notes

- Enchantment is a passive aura, not a targeted ability — positioning is the skill check.
- Stacking is per-weapon, not per-aura-source. Two Gemamas in range stack on the same weapon?
  *TBD — likely additive with a cap.*
- Decay exists so Gemama can't "park and forget" — she must stay mobile to maintain peak buff.
