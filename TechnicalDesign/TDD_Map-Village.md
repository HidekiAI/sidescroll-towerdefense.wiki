# TDD: Village Structure

> The village is the player's hub — an isometric free-scroll world where the player manages progression, places structures, and traverses Edgeways to enter side-scroll mine corridors. There is no visual transition between isometric village and side-scroll corridors; they are separate rendering pipelines with a scene-load boundary.

---

## Overview

- **Isometric free-scroll** — not a fixed tile grid. The camera pans freely within scroll bounds.
- **No screen grid** — structures are placed at free pixel coordinates, not snapped to tiles.
- **6 core structures** — player places them anywhere within the scrollable world.
- **Edgeways** — world-edge markers that link to side-scroll corridors. Player walks their character to an Edgeway → scene load → corridor (side-scroll).
- **No mixed rendering** — when haulers/carts reach the corridor edge toward village, the maseki count increments on the village storage building (flashing animation). The hauler/cart returns from the corridor edge — it is never rendered in isometric view.

---

## Protobuf Definitions

```protobuf
message VillageDefinition {
  string village_id = 1;
  string name_id = 2;                    // localization key

  // Player-placed structures
  repeated VillageStructure structures = 3;

  // Edgeways leading to side-scroll corridors
  repeated VillageEdgeway edgeways = 4;

  // Scrollable world bounds (pixels, not tiles)
  int32 scroll_width = 5;
  int32 scroll_height = 6;

  // Decorative background tileset
  string background_tileset = 7;
}

message VillageStructure {
  string structure_type = 1;             // "architect", "engineer", "blacksmith",
                                         // "alchemist", "guild_hall", "maseki_storage"
  float world_pixel_x = 2;               // free position in isometric world (pixels)
  float world_pixel_y = 3;
}

message VillageEdgeway {
  string edgeway_id = 1;
  string label = 2;                      // "Desert Mine", "Crystal Caverns"
  string target_corridor_id = 3;         // which side-scroll corridor this leads to
  float world_pixel_x = 4;               // position in village isometric world
  float world_pixel_y = 5;
  string direction = 6;                  // "left", "right", "top", "bottom"
                                         // visual indicator on village world edge
}
```

---

## Structures

The village has exactly 6 structure types. The player places each one at any free position within the scrollable world. Placement is not grid-locked.

| Structure | Role |
|-----------|------|
| **Architect** | Tower design, blueprint unlocks, structure upgrades |
| **Engineer** | Trap crafting, infrastructure (rails, conveyors), mechanical upgrades |
| **Blacksmith** | Weapon/armor forging, augment installation, equipment upgrades |
| **Alchemist** | Potion brewing, reagent refinement, ExP/item transmutation |
| **Town Guild Hall** | Mercenary hiring, maid dispatch, quest board, unit management |
| **Maseki Storage** | Resource stockpile — receives maseki from corridor haulers. Flashing animation + count increment when carts reach corridor edge. Capacity can be upgraded. |

---

## Edgeway Transition Flow

```
Player in village (isometric)
  → Walks character to a VillageEdgeway marker
  → Scene load / perspective switch to side-scroll
  → Player enters first screen of the target corridor

Player in corridor (side-scroll)
  → Walks character to the corridor screen edge that links back to village
  → Haulers/carts heading toward village: reach edge → maseki storage flashes → return
  → Player enters the Edgeway: scene load → village (isometric)
```

---

## Data Lifecycle

The village definition is stored in the map SQLite3 database alongside corridor data:

```
map_001.sqlite3
├── village_definition    (VillageDefinition serialized as JSONC or protobuf)
├── corridor_definitions  (repeated CorridorDefinition — see TDD_Map-World)
└── ...
```

Village structure positions and Edgeway configurations are editor-time static data. Player progression (which corridors are unlocked, maseki count, structure upgrade levels) is persisted in the JSONC auto-save layer.

---

## Related Pages

- [TDD_Map-World.md](TDD_Map-World.md) — Corridor, screen, and tile definitions for side-scroll zones
- [GDD_World-Layout.md](../GameDesign/GDD_World-Layout.md) — Game design view of the world layout
