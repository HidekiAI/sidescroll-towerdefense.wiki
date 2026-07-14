To introduce variety without utilizing real-world monetization, Project SSTD relies on a built-in, difficulty-regulated reward engine.

### The Tactical Reward System

Players acquire randomized chests containing structural buffs, tactical debuffs for enemies, and unique equipment variants:

- **Item Rarities:** Rare (R), Super Rare (SR), Specially Super Rare (SSR), and Ultra Rare (UR).
- **Example Item:** An SSR Fireball Catapult variant that drops blazing artillery shells instead of standard boulders.

### Difficulty Scaling Matrix

Rather than tweaking base damage sliders, selecting a difficulty directly alters the underlying drop economy and dynamic enemy behavior. The table below shows default values — all rates and multipliers are configurable via the [GM Config](../TechnicalDesign/GM-Config) under the `difficulty.*` keys:

| Chosen Difficulty | R / SR Drop Rate | SSR / UR Drop Rate | Enemy HP / MP / SP Multiplier    | Dynamic Escalation Trigger         |
| :---------------- | :--------------- | :----------------- | :------------------------------- | :--------------------------------- |
| **Easy**          | High             | Generous           | $1.0\times$                     | Disabled (Static Wave Levels)      |
| **Normal**        | Balanced         | Standard           | $1.5\times$                     | Low Escalation Modifiers           |
| **Hard**          | Restricted       | Scarce             | $2.5\times$ + High Multipliers | Active (Enemies level up mid-path) |

### Dynamic Enemy Escalation

On high-difficulty settings, enemies are subject to **Path Leveling**. As a unit successfully advances down the side-scrolling path toward the village, it dynamically gains experience points and levels up in real-time. A basic minion that breaches the third screen can transform into an elite, high-HP threat by the time it reaches the first screen outside the village gates, forcing players to focus heavily on early frontline containment.
