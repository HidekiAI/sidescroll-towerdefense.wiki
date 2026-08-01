# TDD: Saved World (Screen JSON)

> Canonical JSON format for what the SSTD editors persist to disk — the screen files shared between the Map Editor and the Placement Editor, plus the terrain/entity definition files they depend on.

---

## Overview

The [World Editor](TDD_World-Editor) persists three kinds of JSON files:

| File | Writer | Contents |
|------|--------|----------|
| `terrain_types.json` | Terrain Editor (Tab 1) | Terrain type definitions |
| `entity_defs.json` | Entity Editor (Tab 2) | Entity definitions |
| `screen_{id}.json` | **Map Editor (Tab 3) and Placement Editor (Tab 4)** | One screen: tiles + placed entities |
| `world.json` | Screen registry (both editors) | Index of screens by grid position (see [World Registry](#world-registry-worldjson)) |

Both Tab 3 and Tab 4 read/write the **same** screen file schema. There is no per-editor screen format — a file saved from either editor can be opened in the other. The two editors differ only in *which fields they fill in* and *how they nest tile metadata*, not in the file's top-level shape.

---

## File Format: Plain JSON (not JSONC)

> JSONC = *JSON with Comments* (JSON + `//` and `/* */` comments, often trailing commas) — yes, it allows comments. SSTD deliberately does **not** use it for any persisted file.

**Decision: plain JSON ([RFC 8259](https://www.rfc-editor.org/rfc/rfc8259)).** Rationale:

1. **Single strict parser.** Files are parsed by `serde_json` (Rust) and `JSON.parse_string` (Godot). Both are strict, comment-free. JSONC would need `json5` or a comment-stripping pre-pass — a second parser to maintain that silently accepts sloppy authoring.
2. **Comments invite drift.** A comment describing a field is a second source of truth that can disagree with the data. The schema (below) is the single source of truth.
3. **Authoring ergonomics come from JSON Schema, not comments.** Emit `.schema.json` from the Rust structs (`schemars`) and attach it in the author's editor — you get live validation, autocomplete, and inline typo flags without weakening the format.
4. The config family that *would* have justified comments (tunable constants) already lives in `sstd_config.sqlite3` (see [Persistence Model](../GameDesign/GDD_Gameplay.Multiplayer#persistence-model-3-file-types)), not JSON.

---

## Schema Strictness Policy ("throw and puke")

The entire point of a schema is that a **typo, a renamed constant, or a mis-cased value fails loudly** — never silently defaults or silently drops data.

| Rule | Behavior | Enforcement |
|------|----------|-------------|
| Unknown key (typo) | **Hard error** (`unknown field "terraim"`) | `#[serde(deny_unknown_fields)]` |
| Missing required field | **Hard error** | no `#[serde(default)]` / no `Option` on required data |
| Vocab value wrong or mis-cased (`"Normal"` vs `"normal"`) | **Hard error** | Rust `enum` fields — serde matches variant names **exactly, case-sensitive**; no fallback variant, no `#[serde(other)]` |
| `version` mismatch | MAJOR → hard error; MINOR/PATCH → warning | `validate()` + [Schema Versioning](TDD_Schema-Versioning) |
| Semantic error (duplicate, out-of-bounds, empty key) | **Hard error** | `validate()` |

**No silent default fallback. No silent ignore.** `from_json` returns `Err` on any violation and the load aborts. This is the deliberate contrast to lazy parsers that fill missing/unknown fields with defaults and let a typoed key silently vanish.

**Naming convention** — canonical keys are `snake_case` (`#[serde(rename_all = "snake_case")]`); vocab values are lowercase. Renaming a constant (`Foo` → `foo`) is therefore an **explicit breaking change** that fails at parse time everywhere, instead of being silently ignored.

### Rust / serde equivalents of Zod / Effect-TS

| TypeScript | Rust (serde) |
|------------|--------------|
| Zod `.strict()` / Effect `Schema` (no extra keys) | `#[serde(deny_unknown_fields)]` |
| `z.enum([...])` | Rust `enum` field (serde deserializes variant names exactly) |
| `.optional()` / required fields | `Option<T>` (allowed) vs plain `T` (required, no default) |
| `z.coerce.number()` | no coercion — `i32` rejects `"5"` strings |
| generated type/schema | `schemars::JsonSchema` derive → `.schema.json` |

**Tooling:**

- `schemars` derives JSON Schema from the same serde structs → committed `*.schema.json`, the single source of truth for authoring.
- `jsonschema` crate (or CI) validates a file against the committed schema, independent of Rust types.
- `serde_ignored` can enumerate fields that `deny_unknown_fields` *would* reject — handy while migrating legacy files.
- Godot-side parsers (`ScreenStore`, editor import paths) must mirror the policy: unknown keys are treated as load errors, never ignored.

### Current status

| File family | `deny_unknown_fields` | Vocab as enum | `.schema.json` |
|---|---|---|---|
| `terrain_types.json` | ❌ (keys ignored today) | ⚠️ `surface`/`hazard` are `String` + `from_str` (validated, not parse-time) | ❌ planned |
| `entity_defs.json` | ❌ | ⚠️ `class`/`element` are `String` + `from_str` | ❌ planned |
| `screen_{id}.json` | ⚠️ blocked until editor extension keys are modeled explicitly (see below) | `terrain` is content-defined (not an enum) | ❌ planned |
| `world.json` | ❌ (GDScript `ScreenStore`, not serde) | ❌ | ❌ planned |
| `saved_game.json` | ❌ planned | ❌ planned | ❌ planned |

> **Screen-file caveat:** `ScreenTileEntry` is `{x, y, terrain}` and **deliberately ignores** the editor's extra keys today (nested `tile_data`, flattened `sub_tile_mask`/`elevation_tiles`/`z_depth`). Enabling `deny_unknown_fields` on it would reject the editors' own output — the extension keys must first be modeled as explicit `Option` fields (a tracked follow-up) before strictness can be switched on.

---

## Editor Output Summary

### Map Editor (Tab 3)

- Save opens a `FileDialog` defaulting to `screen_%d.json` (`map_editor.gd:342`).
- Serializes tiles with metadata **nested** under a `tile_data` object (`map_editor.gd:318-340`).
- Always writes `"placed_entities": []` (`map_editor.gd:339`) — the Map Editor does not load or manage placed entities.
- Validates through the bridge (`import_screen`) before writing (`map_editor.gd:352-357`).
- Tracks the last map path via `main.gd:_save_last_map_path()`.

### Placement Editor (Tab 4)

- Save opens a `FileDialog` defaulting to `screen_%d.json` (`placement_editor.gd:223`).
- Serializes tiles with metadata **flattened** onto each tile entry (`placement_editor.gd:190-202`).
- Writes the `placed_entities` array (`placement_editor.gd:203-209`).
- Validates through the bridge (`validate_screen`) before writing (`placement_editor.gd:233-238`).

---

## World Registry (`world.json`)

Since the multi-screen feature, a small index file records which screen occupies each grid position. It is written by `ScreenStore` (`editor/scripts/screen_store.gd`) on every register/move/remove, and is the on-disk counterpart of the screen management UI (add / delete / move / clone + mini-map). It is **not** the runtime world storage — the runtime flattens into SQLite (see [Tile Data Structures](TDD_Tile-Data-Structures)).

```json
{
  "version": "0.1.0",
  "next_id": 4,
  "screens": [
    { "id": 1, "x": 0, "y": 0, "file": "screen_1.json" },
    { "id": 2, "x": 1, "y": 1, "file": "screen_2.json" }
  ]
}
```

| Field | Type | Notes |
|-------|------|-------|
| `version` | string | Reserved for the [Schema Versioning](TDD_Schema-Versioning) rules |
| `next_id` | int | Next `screen_id` to hand out (`ScreenStore.next_id`) |
| `screens[].id` | int | Screen number; matches `screen_id` in the screen file |
| `screens[].x` / `screens[].y` | int | Grid position in the 2D screen map |
| `screens[].file` | string | File name of the `screen_{id}.json` in the same directory |

Notes:

- **Save-time placement:** if a screen is saved while it has no grid position (e.g. it was loaded from a file with a `screen_id` not in the registry), the editor assigns the next free position automatically.
- **Unregistered screen = empty:** switching to a screen id with no registry entry shows an empty canvas; switching back restores the cached copy. An unplaced screen is represented in-editor by position `(-1, -1)` (a sentinel, never a real grid cell).
- **Entity preservation:** the Map Editor normally writes `placed_entities: []`, but `_merge_placed_entities()` (map_editor.gd) re-attaches the entity array from the registry cache on save/clone, so entity work is not wiped when a Placement-Editor screen is re-saved from Tab 3.
- `editor/*.json` is gitignored — `world.json` and screen files are generated artifacts, not committed.

---

## Saved Game File (`saved_game_{slot}.json`)

The third persisted family (see [GDD Persistence Model](../GameDesign/GDD_Gameplay.Multiplayer#persistence-model-3-file-types)): **per-player progression**, and the only JSON family writable at runtime. Auto-saved on scenario/screen/road transition — there are no manual saves ([TDD_Entity-Instance-System § Persistence](TDD_Entity-Instance-System#persistence-revised-auto-save-on-transitions)).

Contents — serialized entity instances (position, type, HP, owner, state), runtime modifiers, scenario completion flags:

```json
{
  "version": "0.1.0",
  "slot": 0,
  "scenario": "World-scenario.json",
  "screen_id": 3,
  "last_checkpoint": "west_edgeway",
  "instances": [
    {
      "instance_key": "tower_arrow_001",
      "type": "tower.arrow",
      "world_tile_x": 105,
      "world_tile_y": 7,
      "owner": "player.1",
      "state": "active",
      "current_hp": 500,
      "modifiers": [
        { "key": "atk_buff", "operation": "add", "base_value": 30, "expires_at_tick": 8400 }
      ]
    }
  ],
  "flags": { "stage_5_cleared": true }
}
```

- Schema status: **planned** — same strictness policy applies (no default fallback, `deny_unknown_fields`, `snake_case`, exact-case vocab).
- `type`, `owner`, `state`, modifier keys are **enum-valued** in Rust and match the DB enums (`ownership_types`, `entity_state_types` in [TDD_Schema-Versioning](TDD_Schema-Versioning#integration-with-existing-systems)); a mis-cased value fails the load.
- File naming `saved_game_{slot}.json` mirrors the `screen_{id}.json` convention; the slot table (name ↔ file) is a future `save_slots.json` registry alongside `world.json`.

---

## Screen File Schema (`screen_{id}.json`)

Top-level keys, as emitted by both editors:

```json
{
  "version": "0.1.0",
  "screen_id": 1,
  "width_tiles": 60,
  "height_tiles": 33,
  "tile_width_px": 32,
  "tile_height_px": 32,
  "elevation_floor_tiles": 0,
  "elevation_ceiling_tiles": 4,
  "tiles": [],
  "placed_entities": []
}
```

### Top-level fields

| Field | Type | Source / Notes |
|-------|------|----------------|
| `version` | string | SemVer. Must match `CURRENT_SCHEMA_VERSION` (see [Schema Versioning](TDD_Schema-Versioning)); mismatch is a **warning**, not an error |
| `screen_id` | int | Screen number; `FileDialog` default filename derives from it |
| `width_tiles` / `height_tiles` | int | Grid dimensions, sourced from `GridConfig` (`max_tiles_per_screen_x/y`) at screen creation |
| `tile_width_px` / `tile_height_px` | int | Tile dimensions **recorded at save time**; validated against the current `GridConfig` default (32×32) — mismatch is a warning ("Porting recommended") |
| `elevation_floor_tiles` / `elevation_ceiling_tiles` | int | Screen elevation bounds |
| `tiles` | array | Tile entries (see below) |
| `placed_entities` | array | Entity instance entries (see below) |

### Tile entries — Map Editor shape

Nested `tile_data` object (`map_editor.gd:318-328`, populated in `_place_tile_set`, `map_editor.gd:272-283`):

```json
{
  "x": 21,
  "y": 30,
  "terrain": "slope_30deg_0_0",
  "tile_data": {
    "sub_tile_mask": 15,
    "elevation_tiles": 0,
    "z_depth": 0,
    "flip_h": false,
    "flip_v": false,
    "source_image": "res://assets/tilesets/terrain.png",
    "source_rect": { "x": 0, "y": 0, "w": 32, "h": 32 }
  }
}
```

- `tile_data` is omitted when the tile has no metadata (`map_editor.gd:326-327`).
- `source_image` / `source_rect` are present only for spritesheet-based TileSets (`map_editor.gd:279-282`); they are render-time hints (see [Tile Data Structures](TDD_Tile-Data-Structures)).

### Tile entries — Placement Editor shape

Metadata **flattened** onto the tile entry (`placement_editor.gd:195-201`):

```json
{
  "x": 21,
  "y": 30,
  "terrain": "slope_30deg_0_0",
  "sub_tile_mask": 15,
  "elevation_tiles": 0,
  "z_depth": 0
}
```

Each of `sub_tile_mask` / `elevation_tiles` / `z_depth` is only emitted if present in the editor's `_tile_data` for that cell. The Placement Editor does not emit `flip_h` / `flip_v` / `source_image` / `source_rect` — those keys are dropped on round-trip through Tab 4.

### Placed entity entries

```json
{
  "entity_key": "arrow_tower",
  "world_tile_x": 5,
  "world_tile_y": 3
}
```

Emitted by the Placement Editor (`placement_editor.gd:203-209`); always `[]` from the Map Editor.

---

## Rust Validation Contract

The Rust `ScreenFile` struct is the canonical validated schema (`crates/sstd-core/src/storage.rs:139-165`):

- `ScreenTileEntry` is `{ x, y, terrain }` (`storage.rs:153-158`) — all extra editor keys (nested `tile_data`, flattened `sub_tile_mask`, etc.) are **ignored by serde, not rejected**. Under the [Strictness Policy](#schema-strictness-policy-throw-and-puke) this is a known exception: strict rejection awaits explicit modeling of the extension keys.
- `ScreenPlacedEntity` is `{ entity_key, world_tile_x, world_tile_y }` (`storage.rs:160-165`).
- **Parse-time strictness (target):** `#[serde(deny_unknown_fields)]` on every file struct, real Rust enums for vocab fields (`surface`, `hazard`, `class`, `element`, `owner`, `state`), no `#[serde(default)]` on required fields — see [Schema Strictness Policy](#schema-strictness-policy-throw-and-puke). Today these are `String` fields + `from_str` checks and unknown keys are ignored; closing that gap is tracked.
- `ScreenFile::validate()` (`storage.rs:167-245`):
  - Version mismatch → warning `VERSION_MISMATCH`.
  - Tile dimension mismatch vs `GridConfig::default()` → warning `TILE_DIMENSION_MISMATCH`.
  - Out-of-bounds tile → error `TILE_OUT_OF_BOUNDS`.
  - Empty terrain key → error `TILE_EMPTY_TERRAIN`.
  - Duplicate `(x, y)` tile positions → error `SCREEN_DUPLICATE_TILE`.
- Parsing happens through `ScreenFile::from_json()` (`storage.rs:247`).

> **Schema vs runtime:** the JSON files are the **authoring/export** representation. The runtime flattens into per-tile data in SQLite (see [Tile Data Structures](TDD_Tile-Data-Structures) and [Schema Versioning](TDD_Schema-Versioning)).

---

## Cross-Editor Compatibility

Because both editors share one schema, you can point either at the same file — but there are two asymmetries to be aware of:

| Direction | Terrain keys | Tile metadata | Entities |
|-----------|-------------|---------------|----------|
| Map Editor → save → Placement import | ✅ | ✅ nested `tile_data` **not** read by Tab 4 (`placement_editor.gd:278-286` reads only flattened keys) | ✅ (`placed_entities` imported) |
| Placement → save → Map import | ✅ | ⚠️ flattened keys **not** read by Tab 3 (`map_editor.gd:400-403` reads only nested `tile_data`) | ❌ ignored; Map re-save writes `[]` |

**⚠️ Data-loss gotcha:** the Map Editor neither imports nor serializes `placed_entities`. Editing a placement-saved screen in Tab 3 and pressing Save **replaces `placed_entities` with `[]`**. Since the multi-screen feature this is mitigated when the screen has a registry entry: `_merge_placed_entities()` re-attaches the cached entity array on save and clone (`map_editor.gd`). It still applies to a freshly imported screen with no registry cache — do your entity work last, or keep the entity data in the Placement Editor.

**⚠️ Metadata drop:** tile metadata (`sub_tile_mask`, `elevation_tiles`, `z_depth`, flips) is dropped when a file crosses editors in either direction, because each editor's import only understands its own nesting. The terrain key itself always survives.

---

## Coordinate Interpretation

`x`, `y`, `world_tile_x`, `world_tile_y` are **tile coordinates**; the same `(5, 3)` tile represents different physical pixels if `tile_width_px` / `tile_height_px` change between versions. The `tile_width_px` / `tile_height_px` fields exist precisely to detect this on load (see [World Editor — Tile Dimension Versioning](TDD_World-Editor#tile-dimension-versioning--porting) and [Tiles — Grid Dimensions](TDD_Tiles#grid-dimensions)).

---

## Related Pages

- [TDD_World-Editor](TDD_World-Editor) — the editors that write these files
- [TDD_Tiles](TDD_Tiles) — grid dimensions, terrain types, tile-affecting entities
- [TDD_Tile-Data-Structures](TDD_Tile-Data-Structures) — authoring/export/runtime three-layer model
- [TDD_Schema-Versioning](TDD_Schema-Versioning) — SemVer version bumps and immutability rules
- [Terminology — Screen instance / Placed entity](Terminology)
