## Gauge-Bar & Reload Mechanic

- **Gauge-bar system**: every tower and defense has a visible ammo/fuel gauge (like a fuel tank in a car). Tower fires until gauge empties, then must be reloaded before it can fire again.
- **Reload cycle**: hauler/cart/train visits tower and refills its maseki container. Reload time depends on container size vs transport throughput.

### Tech Progression

| Phase | Container | Behavior |
|---|---|---|
| Early | Small | Frequent reloads, hauler keeps busy |
| Mid | Larger container upgrade | More shots per fill, longer intervals between reloads |
| Late | Super-capacity reservoir + high-speed teleporter refill | Near-continuous fire |

### Strategic Layer

Player must manage reload schedules — a tower running dry mid-wave is a breach risk. Overlapping reload windows between towers is a failure cascade.

### Synergies

- Larger containers = less hauler micro but bigger upfront maseki investment.
- [Elara's Logistics](GDD_Skill_Trees.Characters.Elara) branch can auto-schedule reloads.
- [Bunnira's Capacitor Bank](GDD_Skill_Trees.Characters.Bunnira) can buffer emergency refills.
- Refueling station buffers (see [Transport & Logistics](GDD_Gameplay.Transport)) double as emergency tower ammo reserve.
