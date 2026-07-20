## Single-Player

- Village has **1 corridor** leading to the 魔石 mine.
- Linear progression: defend the single corridor as you push deeper toward the mine.
- All resources and attention focus on one front. Simpler logistics, no split-attention pressure.

## Multiplayer

### PvP (1v1)

#### Map Layout

- The village has **4 cardinal corridors** (see [Corridor & Screen Structure](../TechnicalDesign/TDD_Map-World)).
- **3 of the 4 corridors** lead to 魔石 mines — one per player plus a contested central mine.
- Each player starts on their own corridor with access to one guaranteed mine.
- The third (central) mine is accessible by both players — contestable, often the first flashpoint.

#### The Mining-Defense Trade-off

魔石 is finite per mine per wave cycle. Players must decide how aggressively to mine:

- **Thrifty / Frugal mining** — extract slowly, leave more 魔石 in the ground for later, spend less on mining infrastructure. Frees budget for defense and unit production.
- **Over-mining** — strip the mine quickly for short-term wealth, but mining infrastructure costs 魔石 (drills, haulers, refueling). Every 魔石 spent on mining is a 魔石 **not** spent on towers, units, or upgrades. Over-invest in mining and you have no army — your opponent walks through your defenses unopposed.

The tension: mine just enough to fund a strong military, but not so much that your military is hollow.

#### Combat & Win Condition

- Players send swarms of units down the contested corridor(s) toward each other:
  - **Ballistas**, **catapults**, **archers** — standard siege/ranged
  - **Mamono** (monster spawns), **orcs** — melee rush
  - **Golems**, **dragons** — heavy late-game breakthrough units
- Each player also defends their own corridor against the opponent's incursions.

#### Win Condition Options (TBD)

- Destroy opponent's village hub / 魔王
- Control both mines for X consecutive waves
- Accumulate a 魔石 score threshold while denying opponent

#### Strategic Considerations

- **Scouting** — reveal opponent's mine investment to gauge their economy vs military balance
- **Feinting** — pretend to over-mine to lure opponent into over-producing defense, then pivot to rush
- **Central mine control** — dominant position but costly to hold; requires forward base + supply line
- **Tech asymmetry** — players can specialise down different skill trees, creating asymmetric matchups (e.g., heavy golem player vs swarm + poison player)

### Co-op PvE (2 Players vs 1 AI)

Two human players share a village and cooperate against an AI opponent.

#### Map Layout

- The village has **4 cardinal corridors**.
- **P1's south corridor** and **P2's north corridor** converge on the same **shared mine** — both players draw from this central reserve.
- **P1's unshared mine** is on P1's north corridor (or east/west — whichever corridor isn't shared or the AI's approach).
- **P2's unshared mine** is on P2's south corridor (or the remaining unclaimed direction).
- The **AI approaches from the west** (or east — the direction opposite the players' cluster).
- The AI has **3 mines** of its own, giving it a raw economic advantage that the players must overcome through efficiency and cooperation.

#### Mine Replenishment (All Modes)

Mines do **not** permanently deplete. When a mine's 魔石 reserves are exhausted:

1. The mine enters a **recovery period** lasting N turns (configurable via , default 5).
2. After recovery, the mine replenishes to a fraction of its original capacity (configurable via , default 0.10 = 10%) — enough to keep it relevant as a trickle source, but never as rich as the initial strike.
3. This prevents economic deadlock: a mined-out mine is never truly dead, just resting. Players must rotate between mines or fight for new ones.
4. Strategic implication: holding 3 mines (like the AI) means one is always recovering while the other two produce — continuous income. Holding only 1 mine means painful downtime during recovery.

All mine parameters are tunable via [GM Config](../TechnicalDesign/TDD_GM-Config#mines--resources).

#### Co-op Dynamics

- **Shared mine = faster depletion** — both players draw from the same pool, so the shared mine empties roughly twice as fast as an unshared mine. The  config (default 10 魔石 per miner per trip) determines how quickly each extract cycle drains the reserve. GMs can tune this to control shared-mine pressure.
- **Depletion queue (first-come-first-served)** — when the shared mine is exhausted, miners queue. Only one miner extracts per turn while the other waits. This enforces fair sharing: a player who monopolised the mine while it was full will find themselves waiting in line after depletion. Players must coordinate mining schedules or risk idle miners.
- **Strategic takeaway** — the shared mine is a tempo asset. Early game, both players mine freely and deplete it fast. Mid-game, it becomes a trickle source with turn-taking. Late-game, unshared mines and teleporters matter more.
- **Division of labor** — P1 might specialise in defending the shared corridor while P2 pushes the AI's flank. Or both hold their respective unshared mines and pool resources for a joint push.
- **The AI's 3-mine advantage** means the players cannot win a pure economy war — they must be more efficient (better tech, better coordination, better defense-per-魔石) to overcome the raw income gap.
