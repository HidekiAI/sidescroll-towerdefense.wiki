# TDD: Terrain Type Hierarchy — air/ground roots with inheritable custom types

> **Status:** Design only. NO implementation exists — no `parent_type` field, no merge
> logic, no inheritance-aware UI anywhere in the codebase. Tracks issue
> [#65](https://github.com/HidekiAI/sidescroll-towerdefense/issues/65) — issue stays
> **OPEN** until a code commit lands (Issue-State Hygiene: a design alone cannot close
> the ticket). Committed wiki page = the authoritative design reference for that task.

## Problem

Terrain types today are flat records: `TerrainTypeDef` (every field explicit, no notion
of "this is a grass that is a kind of ground"). Every variant repeats the same base
properties, and there is no way to express "a dirt is a ground that also happens to be
destructible". Adding a new terrain type means duplicating a full def.

The design introduces a **parent/child inheritance model**: `air` and `ground` are the
two root base types; every custom type declares a `parent_type` and inherits unresolved
fields from that parent, overriding only what differs.

## Data model

### All fields are inheritable

The full `TerrainTypeDef` field set inherits through the chain:

| Field | Type | Notes |
|---|---|---|
| `key` | `String` | **Identity — never inherits.** `parent_type` is inheritance; a child keeps its own key. |
| `parent_type` | `String` | **NEW.** Empty string `""` = root type. Non-empty = self-referencing inheritance parent key. |
| `display_name` | `String` | |
| `is_walkable` | `bool` | |
| `is_buildable` | `bool` | |
| `surface` | `SurfaceType` | enum: normal/ice/mud |
| `hazard` | `HazardType` | enum: none/lava |
| `elevation_tiles` | `i32` | |
| `color_hex` | `String` | `#RRGGBB` |
| `sub_tile_mask` | `u8` | `0x0..0xF` |
| `hazard_damage_per_tick` | `i32` | |
| `is_destructible` | `bool` | |
| `destructible_hp` | `i32` | |
| `on_destroy_terrain_key` | `String` | |

`parent_type` lands on the **definition records that carry these fields**, i.e. the
authoring structure shown by [Def Overrides](TDD_Def-Overrides) — framework prototypes in
`terrain_types.json` and world-archive overrides in `terrain_overrides.json`. The
[`TerrainTypeDef`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/crates/sstd-core/src/terrain.rs)
struct and its prototype in `editor/default_package/terrain_types.json` are where the
field appears; the world-archive override container inherits it from the resolved
prototype.

### Roots

- **`air`** — root. Immutable: cannot be deleted, cannot be overridden by a world, PNG
  exists and cannot be replaced.
- **`ground`** — root. Immutable: cannot be deleted, cannot be overridden by a world.

Roots declare `parent_type: ""`. Every non-root type MUST declare a non-empty
`parent_type` that resolves (directly or transitively) to a root.

## Proposed framework hierarchy

The framework default package (`editor/default_package/terrain_types.json`) currently
carries: `air`, `grass`, `dirt`, `stone`, `wall`, `water`, `lava`. Under this design the
default hierarchy is:

```text
air          (root, immutable)              ground            (root, immutable)
                                                |
             +----------+-------------+--------+------+---------+
             |          |             |        |      |         |
           wall       water         lava    grass     dirt     stone
```

| Key | parent_type | Notes |
|---|---|---|
| `air` | `` (root) | Empty space; `sub_tile_mask` 0; immutable art |
| `ground` | `` (root) | Base solid surface; walkable + buildable; `sub_tile_mask` 0xF |
| `wall` | `ground` | Overrides: `is_walkable=false`, `is_buildable=false`, `sub_tile_mask` 0 |
| `water` | `ground` | Overrides: `is_buildable=false` (walkable per [TDD_Tiles](TDD_Tiles)); liquid surface |
| `lava` | `ground` | Overrides: `is_walkable=false`, `is_buildable=false`, `hazard=lava`, `hazard_damage_per_tick` |
| `grass` | `ground` | Base ground with grass art |
| `dirt` | `ground` | Overrides: `is_destructible=true`, `destructible_hp`, `on_destroy_terrain_key=air` |
| `stone` | `ground` | Overrides: destructible, higher HP, `on_destroy_terrain_key=dirt` |

> The exact parent assignment is a **data decision confirmed at implementation time** —
> the model and merge rules on this page are the spec; the mapping table above is the
> proposed default and must be reproduced/validated in the implementation ticket.
> `ice`/`mud` custom types (cited in issue #65) are planned future variants parenting to
> `ground`, overriding `surface` — they do not exist in the framework package yet.

## Resolution (merge) semantics

Merging happens on every load of a terrain def set — framework prototype, then hierarchy,
then world override ([Def Overrides](TDD_Def-Overrides) composition order):

1. **Identity** — resolve by `key`; `key` never changes through inheritance.
2. **Parent-chain merge** — resolve the parent chain root-first, top-down. Each child
   starts from its parent's resolved values (`Some` child field wins; unspecified
   inherits), until the target def is fully resolved.
3. **World override** — after the hierarchy merge, a world-archive override (if any)
   applies on top via the existing `TerrainTypeOverride::merge` prototype semantics —
   specified fields win, unspecified inherit the already-resolved prototype.

Full resolution order for a world with overrides:

```text
framework prototype (parent_type chain merged root->child)
        -> world override (partial patch) -> resolved TerrainTypeDef
```

## Validation

Validation runs on the resolved def set, in addition to the existing
`TerrainTypeDef::validate` checks:

1. **Known parent** — every non-empty `parent_type` must reference an existing key in the
   same def set. Unknown parent is a hard error (report the key and the valid keys).
2. **No self-parent** — `parent_type != key`.
3. **Acyclic** — walking `parent_type` upward must terminate at a root. Detect cycles
   (e.g. a->b->a) and reject with the chain.
4. **Roots are required** — `air` and `ground` must exist in every def set; a def set
   that deletes/replaces/overrides a root is rejected.
5. **Parent must exist before child resolves** — merging is topological (a child cannot
   resolve its parent's fields until the parent resolves).

## Editor UI (terrain editor)

- Show a **Parent Type** field per terrain type; roots show "(root)" and the field is
  locked (read-only).
- **Grey out inherited fields** — a field whose display value equals the resolved parent
  value renders as inherited/disabled; touching any greyed field converts the child into
  an explicit override (un-greys that field).
- Roots: no greyed fields (they are the origin); `air` additionally locks the PNG.
- Deleting a type that other types reference as `parent_type` is rejected with the list
  of dependents.

## Schema

- **JSON surface (world archive)** — `terrain_types.json` / `terrain_overrides.json`
  gain the optional `parent_type` string on each dynamic def. World overrides that change
  `parent_type` are invalid (hierarchy is a framework-level concern, not a per-world one)
  — the field is framework-authored, present on framework prototypes; overrides may only
  patch the leaf fields, never re-parent.
- **Enum-table surface ([TDD_Enum-Tables](TDD_Enum-Tables))** — the design-target
  `terrain_types` DDL gains a self-referencing parent FK:
  `parent_id INTEGER REFERENCES terrain_types(id)` (nullable; NULL = root). Seeded with
  the framework tree above. FIFO with the existing INTEGER-FK convention (D6/D7).

## Reconciliation note (resolved before coding)

The runtime `TerrainType` enum (`Ground/Wall/Air/Water/Lava`, `terrain.rs`) and the
authoring def set are **decoupled** today: the framework JSON already carries keys
(`grass`, `dirt`, `stone`) missing from the enum, and `ground` exists in the enum but not
the JSON. The hierarchy does NOT change the enum; it operates entirely on def records.
At implementation, `ground` must be added to the framework package as a root, and any
key used in a physics/feature path must either be an enum-recognized key or be validated
explicitly. This is a data/validation detail of the implementation task, not a change to
the enum vocabulary.

## Files to touch at implementation

| File | Action |
|---|---|
| `crates/sstd-core/src/terrain.rs` | Add `parent_type` to `TerrainTypeDef`, parent-chain merge + cycle detection helpers |
| `crates/sstd-core/src/storage.rs` | Parse/validate `parent_type` in `TerrainOverridesFile` (no re-parent in overrides) |
| `editor/default_package/terrain_types.json` | Add `ground` root + `parent_type` on all 7 types |
| `editor/scripts/terrain_editor.gd` | Inheritance-aware UI: parent field, grey inherited, root lock, dependent-delete guard |
| `editor/scripts/world_archive.gd` | Read `parent_type`; reject overrides that re-parent |
| wiki [TDD_Enum-Tables](TDD_Enum-Tables) | `terrain_types` self-FK `parent_id` + seeded tree |

## Tests (implementation task)

- Parent-chain merge: child inherits unspecified fields; explicit child fields win.
- Cycle rejection: a->b->a and self-parent both rejected with the chain reported.
- Unknown parent rejected with the valid-key list.
- Root protection: def set missing/overriding `air` or `ground` rejected; world override
  that re-parents a type rejected.
- `on_destroy_terrain_key`/`hazard` composition correct when parent supplies them.
- Idempotence: resolving the same def set twice yields identical defs (no ordering drift).

## Related

- [Def Overrides](TDD_Def-Overrides) — composition order (framework -> hierarchy -> world override)
- [TDD_Tiles](TDD_Tiles) — terrain type table, immutable geometry semantics
- [TDD_Enum-Tables](TDD_Enum-Tables) — `terrain_types` DDL (self-FK target)
- [Saved World](TDD_Saved-World) — WorldArchive `.zip` where `terrain_types.json` /
  `terrain_overrides.json` ride