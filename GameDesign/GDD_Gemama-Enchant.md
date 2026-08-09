## Gemama — The Enchantress (Enchant Drone Proxy)

**Role**: Weapon buffer / aura support, delivered by an **enchant drone** so she never leaves the village forge.

### Mechanic — Enchant Drone Proxy

Gemama is a village NPC and **never walks the kill corridor** (see [Character Roster](GDD_Character-Roster) — support specialists do not participate in the vanguard). Her buff reaches the field through an **enchant drone**: a manufactured [bot](GDD_Gameplay.Bots-Drones) she programs at her forge. The drone patrols a defined length of the corridor, hovering near weapons to emit the aura. Any weapon inside the aura gains a stacking damage buff per tick. The effect decays when the drone leaves range.

- AoE radius: *TBD*
- Tick interval: every N frames (configurable via GM Config)
- Stack ceiling: *TBD* (hard cap or diminishing returns)
- Decay rate: *TBD* (full drain after X seconds away)
- Drone is HP-based (structural integrity), 魔石-fueled, repairable — standard [bot rules](GDD_Gameplay.Bots-Drones#unified-bot-rules-applies-to-all-bots)

**Strategic use**: Positioned along the kill corridor to "paint" weapons before a wave hits. Encourages clustering around the drone's patrol path.

### Repair-Bot Domain

| Domain | Support Bot | Repair Target |
|--------|-------------|---------------|
| `gemama` | Weapon Repair Bot | Weapon current damage |

Weapons enchanted by Gemama's drone take extra wear; Weapon Repair Bots offset the increased degradation. See [Support-Bot Repair System](GDD_Repair-Bots) for the full repair formula.

### Design Notes

- Enchantment is a passive aura, not a targeted ability — the drone's pathing is the skill check.
- Gemama stays in the village; the drone is her proxy. Destroying the drone removes the aura until it is rebuilt/repaired (or a second drone is programmed).
- Stacking is per-weapon, not per-aura-source. Two drones in range stack on the same weapon? *TBD — likely additive with a cap.*
- Decay exists so the player can't "park and forget" — the drone must keep moving (or be repositioned) to maintain peak buff.