# TDD: World Archive — self-contained `.zip` package

> **Status**: Implemented — regression suite green (110 Rust tests, 0 failures); framework prototype + override merge system wired end-to-end
> **Related**: `world_archive.gd`, `map_editor.gd`, `placement_editor.gd`, `screen_store.gd`, `world.json`, `default_package/terrain_types.json`, `default_package/entity_defs.json`
> **Root issue**: [Issue #43](https://github.com/anomalyco/SSTD/issues/43) — saved screens are not self-contained

## 1. Glossary (world / map / screen / tile)

The editor reasons about four nesting levels. This vocabulary is normative for this repo.

| Term | Definition |
|---|---|
| **Tile** | A 32×32 RGBA8 cell of pixel art. Tiles carry *canonical gameplay type* (e.g. `lava`) or are *decorative stamp art* (`stamp_*`). Tile pixel data is **world-shared**: it is stored once per world and reused by every screen that references it. |
| **Screen** | One fixed-size (60×33 tiles) slice of the world. A screen stores a tile grid (references to world-shared tiles by tile key) plus placed entities. Screens are **shareable** — multiple screens reference the same world-shared tiles. |
| **Map** | A **collection of shareable screens**. There is exactly one map per world. |
| **World** | The top-level playable unit — exactly one self-contained **`.zip` package** that embeds the map (all screens) and the full world-shared tile bank. Also called a *package* or *scenario*. |

Hierarchy: `world (1 .zip) → map (1) → screens (N, shareable) → tiles (world-shared, referenced by key)`.

The editor loads the **whole world**, never a single screen in isolation: "we don't load per-screen, we load the entire map (which consists of multiple screens); hence tiles are world-shared."

```
┌──────────────────────────── world.zip (one self-contained package) ────────────────────────────┐
│                                                                                                  │
│  manifest.json   screens table: {"0,0": {x, y, id}, "1,0": {x, y, id}, …}  (map = screen set)   │
│                                                                                                  │
│  screens/        1.json, 2.json …           each: grid of tile-key refs + placed entities        │
│                                                                                                  │
│  tiles/          grass.png, lava.png, stamp_001.png …   world-shared RGBA8 pixels (raw PNG)       │
│                  embedded for EVERY tile referenced by any screen in the world                    │
│                                                                                                  │
│  entity_overrides/   catapult.json … optional visual/animation overrides of DEFAULT entity defs   │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## 2. Design decisions (confirmed)

1. **Container**: the whole world is **one `.zip`** (Godot `ZIPPacker`/`ZIPReader`, standard deflate — verified readable by system `unzip`).
2. **No invented formats/extensions**: files inside are plain `.json` (per-screen data, manifest) and raw `.png` tile bytes. Original filename convention: `<world-name>.zip`.
3. **Tiles are world-shared, not per-screen**: identical tile keys reused across screens are stored *once* in `tiles/`. All binary tile data lives in memory (`_tile_images`) because it is reused.
4. **Tile identity**: a tile's ID/key is **constant per world** once defined (e.g. `stamp_001`). `_ensure_tile` reuses an existing tile when the fingerprint matches instead of minting a new ID.
5. **Embed all in-use tiles**: `tiles/` holds a PNG for **every** tile referenced by any screen — including plain defaults (grass/dirt/…) snapshotted into the world — so the world is self-contained even if the editor's `assets/tiles/` cache is deleted. Reopening is never blank.
6. **Terrain override semantics (no new gameplay types)**:
   - A world may override the **visuals** of a canonical terrain type (`CanonicalTerrain` = `air, grass, dirt, stone, wall, water, lava`) via `tiles/{key}.png`.
   - Gameplay identity always comes from the **canonical type**: hot-spring-looking lava **is** lava (an entity falling in dies).
   - `stamp_*` keys are the only non-canonical terrain keys allowed (user-authored decorative art).
   - Loader **rejects** any other terrain key.
7. **Entity override semantics**: a world may include `entity_defs.json` containing full entity definitions — both overrides of existing default entities (by key) and net-new entity types. The `entity_overrides/` directory (legacy) provides per-entity visual/animation overrides. Worlds may use any `EntityClass` (tower, trap, structure, vehicle, beast, projectile, hero, adventurer, soldier, enemy, convoy, wave) and `Element` (physical, fire, ice, lightning, holy, dark) values defined in the framework.
8. **`world.json` becomes a pointer**: it records which active `.zip` (world package) is loaded, instead of being the screens table itself. Multi-screen world data lives in the `.zip`.

## 3. World archive layout

```
{name}.zip                WorldArchive.WORLD_EXT = ".zip"
├── manifest.json              {"version": "0.3.0", "screens": {"x,y": {x, y, id}}}
├── screens/
│   └── {id}.json               per-screen serialized dict (ScreenFile shape, see §5)
├── tiles/
│   └── {tile_key}.png          raw RGBA8 PNG, one per distinct tile key used in the world
├── terrain_overrides.json      (optional) partial patches to framework terrain prototypes
├── entity_defs.json            (optional) full entity definitions (override + new)
└── entity_overrides/           (optional, legacy) per-entity visual overrides
    └── {entity_key}.json       override def keyed by a DEFAULT entity key
```

### 3a. Framework prototypes (`editor/default_package/`)

The editor ships with **framework prototypes** — the canonical defaults for terrain types and entity definitions. These live in `editor/default_package/` and are loaded on boot by `main.gd`:

| File | Contents |
|------|----------|
| `terrain_types.json` | 7 canonical terrain types (air, grass, dirt, stone, wall, water, lava) with all gameplay properties |
| `entity_defs.json` | 8 default entities (arrow_tower, ballista, catapult, stone_golem, wall, bridge, tarpit, mine) |
| `tiles/*.png` | Canonical tile PNGs for each terrain type |

**Terrain is override-only**: worlds **replace** attributes/visuals of existing canonical terrain keys (e.g., `grass` becomes metal plates in a steampunk world). No new terrain keys are introduced by worlds.

**Entity is override + add**: worlds can override existing entities (e.g., catapult → steam tank with different stats/dimensions) AND introduce new entity types using existing `EntityClass` values (12 known) and `Element` values (6 known).

### 3b. Terrain overrides (`terrain_overrides.json`)

Partial patches to framework terrain prototypes. Only fields that differ from the framework default are included:

```json
{
  "version": "0.3.0",
  "overrides": {
    "grass": {
      "color_hex": "#8a8a8a",
      "display_name": "Metal Plates"
    },
    "lava": {
      "hazard_damage_per_tick": 20
    }
  }
}
```

On load, the editor merges framework defaults + overrides. Unspecified fields inherit from the framework prototype. The Rust side validates with `TerrainTypeOverride` (all `Option<T>` fields, `#[serde(deny_unknown_fields)]`).

**Write rule (delta, not snapshot).** `save_world` writes `terrain_overrides.json`
**only when the delta is non-empty** (`world_archive.gd:117`). An empty dict writes
no file at all. This is correct and intentional, not a data-loss bug: a world that
matches the framework exactly has nothing to record, and writing an empty file
would make every world look hand-tinted. Read at `world_archive.gd:181-184` is
symmetric — absent file means "no overrides", not "failed to load".

> Consequence worth stating plainly, because it was misread as corruption once: a
> world with **no** `terrain_overrides.json` is not evidence that an override was
> lost. It is the normal representation of a world at framework defaults. To tell
> the two apart, check whether the world actually diverged from
> `default_package/terrain_types.json` in the first place.

**The filename is a compatibility contract.** `terrain_overrides.json` is the name
already on disk in saved worlds, so the literal string — not just the
`TERRAIN_OVERRIDES_PATH` constant — is part of the format. A round-trip test
cannot catch a rename of that constant, because writer and reader share it and a
rename is self-consistent; only asserting the literal on-disk name can. This is
pinned by `editor/tests/test_override_merge.gd`, Guard C.

### 3c. World entity defs (`entity_defs.json`)

Full entity definitions — both overrides of existing entities and new entity types:

```json
{
  "version": "0.3.0",
  "entities": [
    {
      "key": "steam_tank",
      "class": "vehicle",
      "width_tiles": 3.0,
      "height_tiles": 2.0,
      "max_hp": 2000,
      "speed_pps": 40,
      "attack_range_tiles": 6,
      "attack_power": 300,
      "element": "fire",
      "action_cooldown_ticks": 90,
      "projectile_type": "cannonball",
      "requires_ground": true,
      "requires_ceiling": false,
      "weight": 0.0,
      "max_weight": 0.0
    }
  ]
}
```

On load, the editor merges: if an entity key matches a framework default, specified fields override; if the key is new, the entity is appended. The Rust side validates with `EntityDefOverride` and `EntityOverridesFile.merge_all()`.

## 4. Codec API (`world_archive.gd`, `class_name WorldArchive`)

| Member | Purpose |
|---|---|
| `WORLD_VERSION` | `"0.3.0"` |
| `WORLD_EXT` | `".zip"` |
| `MANIFEST_PATH` | `"manifest.json"` |
| `SCREEN_DIR` | `"screens"` |
| `TILE_DIR` | `"tiles"` |
| `ENTITY_OVERRIDE_DIR` | `"entity_overrides"` |
| `TERRAIN_OVERRIDES_PATH` | `"terrain_overrides.json"` |
| `WORLD_ENTITY_DEFS_PATH` | `"entity_defs.json"` |
| `is_world_path(path)` | true when `path.ends_with(".zip")` |
| `is_allowed_terrain_key(key)` | canonical terrain OR `stamp_*`; else reject |
| `save_world(path, manifest, screens, tiles, entity_overrides={}, terrain_overrides={}, world_entity_defs=[])` | write the whole world zip |
| `load_world(path)` | → `{"ok", "manifest", "screens", "tile_images", "entity_overrides", "terrain_overrides", "world_entity_defs"}` |
| `png_bytes(img)` / `png_to_image(bytes)` | PNG byte serialization (normalizes to RGBA8 on load) |

Validation: `load_world` rejects a world whose screens reference a terrain key failing
`is_allowed_terrain_key`.

### 4a. Merge semantics

The editor performs merge in GDScript (not Rust) during load/save:

**On load** (`main.on_world_loaded(data)`):
1. Reset terrain_editor to framework defaults via `set_framework_terrains()`
2. Apply `terrain_overrides` patches via `apply_terrain_overrides()` (field-level merge)
3. Reset entity_editor to framework defaults via `set_framework_entities()`
4. Apply `world_entity_defs` via `apply_world_entity_defs()` (override by key, add new)

**On save** (via `main.get_terrain_overrides_for_save()` / `main.get_world_entity_defs_for_save()`):
- `collect_terrain_overrides()`: diffs current terrain types against framework defaults, returns only changed fields per key
- `collect_world_entity_defs()`: returns the full entity list (self-contained zip)

### 4b. Rust validation (`sstd-core`)

| Struct | Location | Purpose |
|--------|----------|---------|
| `TerrainTypeOverride` | `terrain.rs` | All `Option<T>` fields + `merge()` method; `#[serde(deny_unknown_fields)]` |
| `EntityDefOverride` | `entity.rs` | All `Option<T>` fields + `merge()` + `into_entity_def()` |
| `TerrainOverridesFile` | `storage.rs` | `version` + `overrides: HashMap<String, TerrainTypeOverride>` + `merge_all()` |
| `EntityOverridesFile` | `storage.rs` | `version` + `entities: Vec<EntityDefOverride>` + `merge_all()` |

### 4c. Data flow

```
Boot:
  main.gd loads default_package/terrain_types.json → _framework_terrains
  main.gd loads default_package/entity_defs.json → _framework_entities
  main.gd passes to terrain_editor/entity_editor via setters

World Load:
  WorldArchive.load_world() → {"terrain_overrides": {...}, "world_entity_defs": [...]}
  main.on_world_loaded(data) → editors merge overrides on top of framework defaults

World Save:
  terrain_editor.collect_terrain_overrides() → diffs against framework
  entity_editor.collect_world_entity_defs() → full list
  WorldArchive.save_world(path, manifest, screens, tiles, entity_overrides, terrain_overrides, world_entity_defs)
```

## 5. Screen inside a world

Each `screens/{id}.json` keeps the existing ScreenFile shape (matches
`schemas/screen.schema.json`): `version, screen_id, width_tiles, height_tiles,
tile_width_px, tile_height_px, elevation_floor_tiles, elevation_ceiling_tiles,
tiles[] (x, y, terrain, tile_data?), placed_entities[]`.

**Change**: the bloated `embedded_tiles` (base64 PNGs) dict is **removed** — tile pixels
are no longer per-screen; they live once in the world's `tiles/` dir and are restored into
`_tile_images` from the shared bank.

## 6. Editor flows

- **Boot** (`main._ready`): loads framework prototypes from `editor/default_package/` via `_load_framework_defaults()`, passes to terrain/entity editors via `set_framework_terrains()` / `set_framework_entities()`.
- **Save** (`map_editor._on_save`, `placement_editor._on_save`): collect the map (every
  screen's serialized data from `ScreenStore`), collect the **world-shared tile bank**
  (every distinct tile key referenced, via `get_tile_image`), collect terrain overrides
  (diffs against framework) and world entity defs (full list), then
  `WorldArchive.save_world(path, manifest, screens, tiles, entity_overrides, terrain_overrides, world_entity_defs)`.
- **Load** (`_load_world_package`): `WorldArchive.load_world(path)` →
  `main.on_world_loaded(data)` (applies terrain overrides + entity defs to editors) →
  seed `_tile_images` from the bank → restore **all screens** into `ScreenStore` (cache) →
  restore the current screen into the editor grid.
- **Renderers** (`tile_grid_display.gd`, `placement_grid_display.gd`): query
  `get_tile_texture(map_editor…)` (in-memory) first; disk `assets/tiles/` is only a
  regenerable cache/mirror, **never** required for correctness.

## 7. Back-compat

- Loading a legacy `.json` (per-screen, 0.1.0/0.2.0, possibly with `embedded_tiles`)
  remains supported via `_load_screen_file` → `_load_plain_json`.
- Legacy worlds without `terrain_overrides.json` or `entity_defs.json` load cleanly —
  the editors use framework defaults unchanged.
- The `entity_overrides/` directory (per-entity visual overrides) remains supported alongside the new `entity_defs.json` (full entity definitions).

## 8. Acceptance criteria

1. Save a world (≥2 screens sharing ≥1 tile) to `{name}.zip`; delete/rename
   `assets/tiles/`; reopen the zip → **every screen renders tile pixels, nothing blank**.
2. The shared tile is stored **exactly once** in the zip (world-shared), and
   `_tile_images` is the source of truth in memory.
3. Round-trip preserves screen grid, tile placement, `placed_entities`, and tile identity
   (a stamp keeps its `stamp_001` key across save/load — no re-mint).
4. A world referencing an illegal terrain key (e.g. `hotspring`) is **rejected**; a
   `lava` override with hot-spring *pixels* is accepted and behaves as lava.
5. `.zip` is readable by system `unzip` (standard deflate).
6. Regression suite runs with **0 script errors** (not a vacuous `failures=0`).
7. A world with `terrain_overrides.json` reskins terrain visuals/attributes on load;
   unspecified fields inherit from framework defaults.
8. A world with `entity_defs.json` overrides existing entity stats and adds new entity types;
   the merged list is available in the placement editor palette.

### 8a. Requirements on the guards themselves

Criterion 6 above ("not a vacuous `failures=0`") is not achievable by assertion
alone — it has to be *designed* for. `editor/tests/test_override_merge.gd` violated
it in three ways before #79 was closed, and each is now a stated requirement:

1. **Hermetic.** A guard's inputs come from tracked files only
   (`res://default_package/`). A guard must not read a saved world archive, because
   `editor/world.zip` is gitignored and untracked — a guard reading it asserts
   machine state and cannot pass on a fresh clone.
2. **Falsifiable.** Every expected value must differ from the framework prototype
   it is compared against. Asserting a value the framework already holds proves
   nothing, whether or not the merge ran. A guard must additionally tripwire on
   this, so that a future framework change that makes a patch a no-op fails loudly
   instead of silently passing.
3. **Cannot report a pass it did not earn.** A guard that aborts partway (runtime
   script error) must not let the suite finish green. Each guard records
   completion and the runner asserts it, because a truncated guard otherwise
   reports success while testing nothing.
4. **Codec pinned, not just the merge.** The override delta must be round-tripped
   through a real archive with a **non-empty** payload, the literal on-disk
   filename must be asserted, and the empty-delta-writes-no-file rule must be
   asserted.

Verify these by mutation, not by reading: neuter the merge function, rename the
path constant, and inject a script error. Each must turn the guard red. A guard
that survives all four is not a guard.
9. Save → load round-trip preserves terrain overrides and world entity defs in the zip.