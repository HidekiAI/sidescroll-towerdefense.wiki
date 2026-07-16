#!/usr/bin/env python3
"""
Generate a complete GM Config document with sensible defaults.
This replaces the current TDD_GM-Config.md with properly defined parameters.
"""

import sys

config_sections = {
    "Inventory (Dimensional Inventory)": [
        ("startingSlots", "8", "Base slot count at Level 1"),
        ("slotLevelThresholds", "5,10,15,20", "Levels at which slot count increases"),
        ("slotIncrements", "1,2,3,4", "Slots granted at each threshold (index matches above)"),
        ("baseWeightPerSlot", "10", "KG each slot can hold at Level 1"),
        ("weightMultiplierPerLevel", "2", "Multiplier applied to weight-per-slot per level (e.g. Level 2 = 20kg, Level 3 = 40kg, etc.)"),
        ("bagWeightFull", "5", "KG a fully occupied bag weighs (nested as a slot in the parent bag)"),
        ("bagWeightEmpty", "1", "KG an empty bag weighs"),
        ("maxBagDepth", "3", "Maximum recursive bag depth (0 or an integer)"),
        ("globalItemSearch", "true", "Whether a global item search UI is available"),
    ],
    
    "Experience & Leveling": [
        ("baseXP", "100", "XP required to reach Level 1 from Level 0"),
        ("level1XP", "200", "XP required to reach Level 2 from Level 1"),
        ("xpMultiplierPerLevel", "1.5", "Each level's XP ceiling is multiplied by this factor over the previous"),
        ("xpPerKill", "10", "XP awarded per tower/unit kill into the global pool"),
        ("xpPerScenario", "100", "XP awarded per scenario clear into the global pool"),
        ("maxXPMultiplier", "10", "Maximum XP buff multiplier (e.g. x10)"),
        ("hardLevelCap", "100", "Hard level cap for all entities"),
    ],
    
    "Support Staff Ranks (Title Milestones)": [
        ("rankThresholds", "10,25,50,75,100", "XP thresholds for rank promotions"),
        ("rankTitles", "Acolyte,Apprentice,Adept,Master,Grandmaster", "Titles granted at each threshold"),
        ("rankBenefits", "+1 slot,+1 weight,+2 slots,+2 weight,+3 slots", "Benefits granted at each rank"),
        ("maxRanks", "5", "Maximum number of support staff ranks"),
    ],
    
    "Waypoints": [
        ("waypointActivationCost", "50", "SP cost to activate a new waypoint"),
        ("waypointRecallCost", "10", "SP cost to recall to a waypoint"),
        ("maxWaypoints", "20", "Maximum number of waypoints that can be active"),
        ("waypointCooldown", "60", "Cooldown in seconds between waypoint uses"),
    ],
    
    "Towers": [
        ("baseRange", "100", "Base attack range in pixels"),
        ("rangePerLevel", "10", "Range increase per tower level"),
        ("baseDamage", "20", "Base damage per shot"),
        ("damagePerLevel", "5", "Damage increase per tower level"),
        ("baseAttackSpeed", "1.0", "Base attacks per second"),
        ("attackSpeedPerLevel", "0.1", "Attack speed increase per level"),
        ("baseCost", "100", "Base gold cost to build"),
        ("costMultiplierPerLevel", "1.2", "Cost multiplier per tower level"),
    ],
    
    "Mines & Resources": [
        ("mineSpawnRate", "0.5", "Chance per tick for a mine to spawn (0-1)"),
        ("resourceRegenRate", "10", "Resources regenerated per minute"),
        ("maxResourcesPerMine", "1000", "Maximum resources a mine can hold"),
        ("mineLifetime", "600", "Mine lifetime in seconds before depletion"),
    ],
    
    "Beasts & Crystals": [
        ("beastSpawnRate", "0.2", "Chance per tick for a beast to spawn (0-1)"),
        ("crystalDropRate", "0.3", "Chance a beast drops a crystal when defeated"),
        ("crystalPowerBase", "50", "Base power value for crystals"),
        ("crystalPowerRandom", "100", "Random power variance for crystals"),
        ("beastRespawnTime", "300", "Time in seconds for beasts to respawn"),
    ],
    
    "Difficulty & Loot": [
        ("difficultyMultiplier", "1.0", "Global difficulty multiplier"),
        ("lootQualityMultiplier", "1.0", "Multiplier for loot quality"),
        ("lootQuantityMultiplier", "1.0", "Multiplier for loot quantity"),
        ("enemyHealthMultiplier", "1.0", "Multiplier for enemy health"),
        ("enemyDamageMultiplier", "1.0", "Multiplier for enemy damage"),
    ],
    
    "Hardcore Rules": [
        ("permadeath", "false", "Whether permadeath is enabled"),
        ("singleSave", "true", "Whether only one save slot is allowed"),
        ("ironman", "false", "Whether ironman mode (no reloads) is enabled"),
        ("noPause", "false", "Whether pausing is disabled"),
    ],
    
    "Gacha": [
        ("gachaPullCost", "100", "Cost in gold for one gacha pull"),
        ("gachaMultiPullCost", "900", "Cost for 10-pull (usually discounted)"),
        ("ssrRate", "0.01", "Chance for SSR (1%)"),
        ("srRate", "0.09", "Chance for SR (9%)"),
        ("rRate", "0.90", "Chance for R (90%)"),
        ("pityCounter", "90", "Pity counter for guaranteed SSR"),
    ],
    
    "Class Ascension (Lineage)": [
        ("ascensionThreshold", "50", "Level threshold for class ascension"),
        ("ascensionCost", "10000", "Gold cost for ascension"),
        ("maxAscensions", "3", "Maximum number of ascensions per class"),
        ("ascensionPowerMultiplier", "2.0", "Power multiplier after each ascension"),
    ],
    
    "Localization": [
        ("defaultLanguage", "en", "Default game language"),
        ("availableLanguages", "en,ja,zh,ko", "Available language options"),
        ("autoDetectLanguage", "true", "Whether to auto-detect system language"),
    ],
    
    "Config Storage & Access": [
        ("configSaveInterval", "300", "Seconds between auto-saves of config changes"),
        ("configVersion", "1.0", "Current config schema version"),
        ("allowRuntimeChanges", "true", "Whether config can be changed during gameplay"),
        ("configEncryption", "false", "Whether config files are encrypted"),
    ],
}

def generate_markdown():
    """Generate the complete markdown document."""
    
    header = """All numeric, mechanical, and progression parameters in SSTD are tweakable by the Game Master (GM) through an in-game config screen or a configuration file. This page documents every tunable constant and its default value.

> The config system is designed so the GM can adjust pacing, difficulty, and capacity curves without touching game code. Want a quick Level-10 cap campaign with tight inventory? Change `startingSlots` and `slotLevelThresholds`. Prefer a degenerate infinite-hoarding sandbox? Crank the `weightMultiplierPerLevel` curve. Everything below is a default — none of it is hard-coded.

### Factory Defaults and Reset Mechanism

Every config table includes a `default_value` column that stores the original factory default. This enables:

1. **Reset to Factory Defaults**: Players can restore all config values to original settings
2. **Safe Experimentation**: GMs can tweak values knowing they can always revert
3. **Preset Management**: Store multiple configuration presets

**Reset SQL**:
```sql
-- Reset all config values to factory defaults
UPDATE inventory SET value = default_value;
UPDATE exp SET value = default_value;
UPDATE sp SET value = default_value;
-- ... repeat for all config tables

-- Reset specific table
UPDATE towers SET value = default_value WHERE key LIKE 'range%';
```

**Initialization Pattern**: When inserting config values, set `default_value` equal to the initial `value`:
```sql
INSERT INTO inventory (key, value, default_value, descriptionID) VALUES
    ('startingSlots', '8', '8', 'inventory.startingSlots.desc');
```

---
"""
    
    sections = []
    for section_name, params in config_sections.items():
        section = f"\n## {section_name}\n\n"
        section += "| Parameter | Default | Description |\n"
        section += "|---|---|---|\n"
        for param, default, desc in params:
            section += f"| {param} | {default} | {desc} |\n"
        sections.append(section)
    
    footer = """
---

## Domain-Specific TDDs

Each subsystem (inventory, experience, towers, etc.) has its own dedicated TDD document that provides:

1. **Full table schema** with column definitions
2. **Sample queries** for common operations  
3. **Relationship diagrams** showing how tables connect
4. **Migration scripts** for schema evolution

These are located in the `TDD_*` documents adjacent to this file.

---

## Implementation Notes

1. **SQLite Storage**: All config values are stored in SQLite tables with `(key, value, default_value, descriptionID)` schema
2. **Natural Keys**: Use human-readable keys like `startingSlots` not numeric IDs
3. **Subquery Pattern**: Reference other entities using natural key subqueries:
   ```sql
   INSERT INTO skill_prerequisites (skillID, prerequisiteID) VALUES
       ((SELECT id FROM skills WHERE key = 'fireball'),
        (SELECT id FROM skills WHERE key = 'basic_magic'));
   ```
4. **Type Safety**: Values are stored as TEXT but interpreted based on context (integers, booleans, floats, lists)

---

## Quick Reference Cheatsheet

| System | Key Parameters |
|---|---|
| **Inventory** | `startingSlots`, `baseWeightPerSlot`, `maxBagDepth` |
| **Leveling** | `baseXP`, `xpMultiplierPerLevel`, `hardLevelCap` |
| **Towers** | `baseRange`, `baseDamage`, `baseCost` |
| **Economy** | `mineSpawnRate`, `resourceRegenRate`, `gachaPullCost` |
| **Difficulty** | `difficultyMultiplier`, `lootQualityMultiplier`, `permadeath` |

---
"""
    
    return header + "".join(sections) + footer

if __name__ == "__main__":
    output = generate_markdown()
    print(output)