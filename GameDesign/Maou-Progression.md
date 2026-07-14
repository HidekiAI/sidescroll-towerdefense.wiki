As the overarching player character, the Maou's individual level progression fundamentally dictates logistics and battlefield information awareness. While the Maou scales automatically via the ExP gauge, their growth directly upgrades two unique systemic functions: the **Dimensional Item Box** and **Kantei (Appraisal) Skills**.

The Maou's progression fundamentally dictates the efficiency of these systems.

### The Dimensional Item Box

To facilitate the "slow life" village-building loop, the Maou possesses a pocket-dimension inventory system used to transport materials harvested from active side-scrolling defense lines back to the hub village.

The Item Box behaves like a recursive nested bag — a deliberate compromise between limitless carry capacity and nightmarish retrieval logistics.

- **Slot Grid Scales with Level:** The base Item Box starts at **8 slots** (default, configurable via `inventory.startingSlots`). As the Maou's level rises, the grid expands — **16, 24, 32, 64 slots** and beyond (thresholds and counts configurable via `inventory.slotLevelThresholds` / `inventory.slotCountPerThreshold`). This applies to every bag in the recursion: when your root box grows, all nested bags you acquire also benefit from the larger grid, compounding the effective storage ceiling while keeping the retrieval tax proportional.
- **Weight-per-Slot Scales with Level:** Each slot's weight limit also grows with the Maou's level. Default starts at **10kg** at Level 1 (configurable via `inventory.startingWeightPerSlot`) with a geometric scale of **x2 per level** (configurable via `inventory.weightPerSlotLevelScale`). By Level 5, a 16-slot box where each slot handles ~100kg. Higher levels push this further, letting the Maou haul massive quantities of stone, cement, and alchemical components in a single trip.
- **The Boxes-Within-Boxes Cheat:** A fully occupied Item Bag (all slots filled, whether with items or sub-bags) weighs a mere **1kg** (default, configurable via `inventory.bagWeightWhenFull`) — essentially the weight of a cloth sack. An empty bag weighs almost nothing (configurable via `inventory.bagWeightWhenEmpty`). This means you can slot a full Item Bag into a single slot of your main Item Box, consuming just 1 slot. You can repeat this indefinitely: a bag inside a bag inside a bag inside a bag... achieving effectively infinite total storage.
- **The Retrieval Tax:** The cost is discoverability. The inventory behaves like a file system with **entries per directory** equal to your current slot count — each entry is either an item or another bag. With many unique items stashed away, you may find yourself spelunking deep to extract a single potion. There is no global search (configurable via `inventory.globalSearchEnabled`). There is no tag system. You must remember which bag you buried where, or spend time manually opening nested bags one by one.
- **Tactical Trade-Off:** During a live wave, rooting through a deeply nested chain of bags to find emergency healing leaves you vulnerable. Smart players develop mental filing systems — combat essentials in the root bag, bulk resources nested away, rare finds in labeled sub-bags. Disorganization is punished by time.
- **All values above — starting slots, slot increment per level, weight-per-slot, weight-per-slot increment, bag weight when full, bag weight when empty, max nesting depth — are configurable by the GM (see [GM Config](../TechnicalDesign/GM-Config)).

### Kantei (Appraisal) Status Analysis

Because the survival of the village artisans is an absolute win/loss condition, the Maou must use their specialized _Kantei-skill_ to monitor the status sheets of the support roster (Lila, Gemama, Bunnira, and Nia). The level of the Maou limits the fidelity of the diagnostic data visible:

Detailed status analysis becomes available as the Maou's influence grows.

- **Low-Level Kantei Fog:** At low levels, the Maou's appraisal capabilities are primitive. The player can only view bare-minimum vital bars, specifically baseline Health Points (HP), Mana Points (MP), and Stamina (STA). Deep diagnostic numbers, active skill paths, and hidden modifiers are entirely obscured.
- **High-Level Kantei Unlocks:** As the Maou's level increases and their _Kantei-skill_ deepens, the data fog dissipates. The status readout expands incrementally to reveal:
    - Exact ExP ceiling requirements and leveling thresholds.
    - Active node purchases and remaining Skill Points (SP) inside a specialist's tech tree.
    - Workshop cooldown reductions and tool durability tolerances.

### Tactical Importance

Unlocking higher _Kantei_ insight is a defensive priority for the player. Because mid-game saving is prohibited and a single specialist death triggers a permanent Game Over, players must use advanced _Kantei_ readouts to actively audit their staff's stamina and mana pools before ordering them to step onto a dangerous side-scrolling path for active maintenance or structural building windows.
