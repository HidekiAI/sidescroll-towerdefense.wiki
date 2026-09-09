# TDD: Def Overrides — entity/terrain partial patches in the world archive

> World archives ship their own entity + terrain definitions as **partial patches**
> that inherit unspecified fields from the framework prototype. Tracks issue
> [#67](https://github.com/HidekiAI/sidescroll-towerdefense/issues/67) — implemented
> (commit `9d78881`), spec on this page.

## Problem

Framework entity/terrain defs were hardcoded in GDScript (`_add_defaults()` in
`entity_editor.gd`) — a world zip could not carry partial overrides or new defs
without forking the framework. This change moves defs into the world archive and
adds Rust-side prototype-based override types.

## Design decisions

- **Patches, not copies.** Overrides declare only the fields they change; everything
  unspecified inherits from the framework prototype (single-source-of-truth).
  New keys must be fully specified.
- **Rust owns validation.** Parse-time schema checks replace runtime guessing:
  `#[serde(deny_unknown_fields)]` rejects typos (`colour_hex`), `Option<T>` enforces
  exact types, enums (`EntityClass`, `Element`, `SurfaceType`, `HazardType`) reject
  unknown values.
- **World-archive native.** Files live inside `world.zip`
  (`terrain_overrides.json`, `entity_defs.json`) — matches the self-contained world
  direction (TDD_Saved-World WorldArchive).

## Implemented surface

### Rust — `crates/sstd-core`

| Artifact | Location | Shape |
|----------|----------|-------|
| `EntityDefOverride` | `src/entity.rs:214` | All-optional fields (class, width/height tiles, max_hp, speed_pps, attack_range_tiles, attack_power, element, cooldown, projectile_type, requires_ground/ceiling, weight, max_weight) + `key` |
| `EntityDefOverride::merge` | `src/entity.rs:252` | `&EntityDefEditor -> EntityDefEditor`; `Some(x)` wins, `None` inherits prototype value |
| `EntityDefOverride::into_entity_def` | `src/entity.rs:281` | Promote to full `EntityDefEditor`; returns `None` if any field missing |
| `TerrainTypeOverride` | `src/terrain.rs:661` | All-optional fields incl. `sub_tile_mask`, `hazard_damage_per_tick`, `on_destroy_terrain_key`; key optional (defaults to prototype key) |
| `TerrainTypeOverride::merge` | `src/terrain.rs:682` | `&TerrainTypeDef -> TerrainTypeDef`; same `Some`/inherit semantics |
| `TerrainOverridesFile` | `src/storage.rs:111` | `from_json` parse container; `{"overrides": {key: patch}}` |
| `EntityOverridesFile` | `src/storage.rs:196` | `from_json` parse container; `{"entities": [def | override]}` |
| serde bridge `opt_entity_class_serde` | `src/entity.rs:304` | `Option<EntityClass>` as optional flat lowercase string |

### Godot — `editor/scripts`

- `world_archive.gd` — constants `TERRAIN_OVERRIDES_PATH := "terrain_overrides.json"`,
  `WORLD_ENTITY_DEFS_PATH := "entity_defs.json"`; `save_world` writes them when
  non-empty; loader reads them back.
- `entity_editor.gd` — removed hardcoded `_add_defaults()`; added
  `set_framework_entities()`, `apply_world_entity_defs()`, `collect_world_entity_defs()`,
  `_framework_entities`.

## Merge semantics (load order)

1. Framework prototype resolved by `key` (identity — `key` never changes on inherit).
2. World override (if any) merged via `merge()` — specified fields win, unspecified
   inherit.
3. New keys: full entity/terrain def (all fields present) — enforced by validation,
   not serde (`Option` defaults to `None`).

When the [#65](https://github.com/HidekiAI/sidescroll-towerdefense/issues/65) terrain
type hierarchy lands, it composes as: framework prototype -> parent-chain merge
(hierarchy) -> world override (this page). The hierarchy merge happens during def
resolution; overrides apply onto the resolved prototype.

## Validation & tests

- `#[serde(deny_unknown_fields)]` + typed `Option`s at parse time; new-key defs gated
  by full-field validation.
- Unit tests (`crates/sstd-core`): `entity_override_merge_inherits_unspecified_fields`,
  `entity_override_full_into_entity_def`, `entity_override_incomplete_into_entity_def_is_none`,
  `terrain_override_merge_inherits_unspecified_fields`, plus storage round-trip tests
  (`test_entity_defs_json_roundtrip`, `test_terrain_overrides_file_roundtrip`).
- Verification: `cargo test -p sstd-core` (110 passed).

## Related

- [Def Overrides] source: `crates/sstd-core/src/entity.rs`, `src/terrain.rs`,
  `src/storage.rs`; `editor/scripts/world_archive.gd`, `entity_editor.gd`.
- [Saved World](TDD_Saved-World) — WorldArchive `.zip` direction.
- [Terrain Type Hierarchy](TDD_Terrain-Type-Hierarchy) — parent/child terrain types (#65, designed).
- [gRPC Service Index](TDD_gRPC-Service-Index) — future reading of these same defs via RPC.