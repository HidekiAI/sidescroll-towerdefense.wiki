# TDD: Schema Versioning & Checksums

> This document defines how SSTD tracks schema versions, detects structural changes, and validates database integrity.

---

## Problem Statement

Multiple SQLite database files may exist across versions (`file.v1.sqlite3`, `file.v1.modified.sqlite3`). We need:
1. **Version tracking** — which schema version is this DB?
2. **Structural diffing** — detect when columns/indexes are added/removed
3. **Integrity validation** — verify schema matches expected structure

---

## Core Principle: Schema ≠ Data

**We hash the schema (structure), not the data (values).**

The shape of the table — columns, types, constraints, indexes — is what breaks compatibility. Adding a row doesn't break existing code; adding a column does.

| What Changes | Detection Method | Example |
|-------------|------------------|---------|
| **Schema** (structure) | SHA256 checksum mismatch | `ALTER TABLE entity_instances ADD COLUMN captured_from_id INTEGER` |
| **Data** (rows) | Version bump only | `INSERT INTO ownership_types (key) VALUES ('player.2')` |

### Version Semantics

| Version Bump | Indicates | Example |
|-------------|-----------|---------|
| `0.1.0` → `1.0.0` | Table added/deleted | `CREATE TABLE ownership_types (...)` or `DROP TABLE old_table` |
| `0.1.0` → `0.2.0` | Schema changed (columns, constraints) | `ALTER TABLE entity_instances ADD COLUMN captured_from_id INTEGER` |
| `0.2.0` → `0.2.1` | Data changed (rows added/altered/removed) | `INSERT INTO ownership_types (key) VALUES ('player.2')` |

**Think of it this way:**
- **Schema hash** = "Is this the same table shape?" (structural compatibility)
- **Version number** = "What changed?" (table structure vs data)

A database with `version=0.2.1` and `schema_checksum=a1b2c3` is structurally identical to any other `0.2.x` database with the same checksum — regardless of how many rows differ.

---

## Schema Version Table

```sql
CREATE TABLE schema_version (
    id          INTEGER PRIMARY KEY,
    version     TEXT NOT NULL UNIQUE,           -- '0.1.0', '0.2.0', '1.0.0'
    description TEXT,                           -- optional: what changed
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Versioning scheme:** SemVer (MAJOR.MINOR.PATCH)
- MAJOR: Table adds/deletes (new tables, table drops)
- MINOR: Schema changes within existing tables (column adds/removes, type changes, constraint updates)
- PATCH: Data-only changes (new rows, updated values) — schema unchanged, checksum stays same

---

## Schema Checksums Table

```sql
CREATE TABLE schema_checksums (
    id          INTEGER PRIMARY KEY,
    version_id  INTEGER NOT NULL REFERENCES schema_version(id),
    table_name  TEXT NOT NULL,
    checksum    TEXT NOT NULL,                  -- SHA256 of schema structure
    UNIQUE(version_id, table_name)
);
```

### What the Checksum Covers

For each table, the checksum is computed from:

1. **Column definitions** — name, type, NOT NULL, DEFAULT, PRIMARY KEY
2. **Unique constraints** — including compound unique indexes
3. **Foreign key constraints** — REFERENCES clauses
4. **Check constraints** — CHECK clauses

**Excluded from checksum:**
- Table data (rows)
- Table name itself (we hash structure, not identity)
- Auto-generated indexes (rowid, internal)

---

## Checksum Generation Algorithm

### Step 1: Collect Schema Structure

For each table, concatenate:

```
table_name
  column_name|column_type|not_null|default_value|pk
  column_name|column_type|not_null|default_value|pk
  ...
UNIQUE: col1,col2,col3
UNIQUE: col4,col5
FK: column REFERENCES other_table(column)
FK: column REFERENCES other_table(column)
CHECK: expression
CHECK: expression
```

### Step 2: Hash with SHA256

```bash
echo "$schema_string" | sha256sum | cut -d' ' -f1
```

### Example

```sql
-- Table: entity_instances
-- Columns:
--   id INTEGER NOT NULL DEFAULT 0 PRIMARY KEY
--   instance_key TEXT NOT NULL
--   entity_def_id INTEGER NOT NULL
--   world_tile_x INTEGER
--   world_tile_y INTEGER
--   owner INTEGER NOT NULL  -- FK to ownership_types(id)
--   is_active BOOLEAN NOT NULL DEFAULT 1
-- Unique: (instance_key)
-- FK: entity_def_id REFERENCES entity_defs(id)
-- FK: owner REFERENCES ownership_types(id)

-- Schema string:
-- entity_instances
-- id|INTEGER|1||1
-- instance_key|TEXT|1||0
-- entity_def_id|INTEGER|1||0
-- world_tile_x|INTEGER|0||0
-- world_tile_y|INTEGER|0||0
-- owner|INTEGER|1||0
-- is_active|BOOLEAN|1|1|0
-- UNIQUE: instance_key
-- FK: entity_def_id REFERENCES entity_defs(id)
-- FK: owner REFERENCES ownership_types(id)

-- SHA256: a1b2c3d4e5f6...
```

---

## Validation Tool

### Bash Script: `validate_schema.sh`

**Purpose:** Compare two SQLite databases and report structural differences.

**Usage:**
```bash
scripts/validate_schema.sh file.v1.sqlite3 file.v2.sqlite3
```

**Source:** [`dev-tools/build_characters/scripts/validate_schema.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/validate_schema.sh)

**Output:**
```
Schema comparison: file.v1.sqlite3 vs file.v2.sqlite3

Version: 0.1.0 vs 0.2.0

Table: entity_instances
  [ADDED] column: captured_from INTEGER
  [REMOVED] index: idx_instances_owner

Table: modifier_defs
  [CHANGED] column: base_value type TEXT -> REAL
  [ADDED] unique: (modifier_key, category)

Summary:
  Tables added: 0
  Tables removed: 0
  Columns added: 1
  Columns removed: 0
  Indexes changed: 1
```

### Bash Script: `generate_checksums.sh`

**Purpose:** Generate schema_checksums rows for a given database.

**Usage:**
```bash
scripts/generate_checksums.sh world.sqlite3 0.1.0
```

**Source:** [`dev-tools/build_characters/scripts/generate_checksums.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate_checksums.sh)

**Output:**
```sql
INSERT INTO schema_checksums (version_id, table_name, checksum) VALUES
(1, 'entity_defs', 'a1b2c3d4...'),
(1, 'entity_instances', 'e5f6g7h8...'),
...
```

---

## Migration Strategy

### On Schema Change

1. Developer modifies TDD schema
2. Run [`generate_checksums.sh`](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate_checksums.sh) on new schema
3. Update `schema_version.version` (bump MINOR for new columns, MAJOR for drops)
4. Commit new checksums to git
5. Runtime: if `schema_checksums.checksum` != computed checksum → flag warning

### On Database Load

```sql
-- Check if DB schema matches expected version
SELECT sv.version
FROM schema_version sv
WHERE sv.id = (SELECT MAX(id) FROM schema_version);

-- Compare checksums
SELECT sc.table_name, sc.checksum
FROM schema_checksums sc
WHERE sc.version_id = (SELECT MAX(id) FROM schema_version);
```

---

## Example: Version 0.1.0

```sql
INSERT INTO schema_version (version, description) VALUES
('0.1.0', 'Initial schema with entity instance system');

-- Checksums generated by generate_checksums.sh (see [dev-tools/build_characters/scripts/generate_checksums.sh](https://github.com/HidekiAI/sidescroll-towerdefense/blob/trunk/dev-tools/build_characters/scripts/generate_checksums.sh))
-- One row per table, SHA256 of column/constraint structure
```

---

## Integration with Existing Systems

### Entity Instance System

- `entity_instances.owner` → FK to `ownership_types(id)` (ENUM)
- `entity_instances.state` → FK to `entity_state_types(id)` (ENUM)
- `entity_instances.captured_from` → FK to `ownership_types(id)` (ENUM)

### GM Config

- `config_override_values.domain` → FK to `config_domains(id)` (ENUM)
- `entity_defs.config_domain` → FK to `config_domains(id)` (ENUM)

### Modifier System

- `modifier_defs.category` → FK to `modifier_categories(id)` (ENUM)
- `modifier_defs.operation` → FK to `modifier_operations(id)` (ENUM)
- `instance_modifiers.source` → FK to `modifier_sources(id)` (ENUM)

---

## Config Population Versioning

Config population scripts (`populate_NNN` in `config.rs`) seed default values into `sstd_config.sqlite3`. Unlike schema migrations, population scripts have **relaxed versioning rules**:

### Rules

1. **Schema version bumps happen only** when the editor has a "save configs" feature that can persist changes. Until then, default values can be changed in-place in `populate_001` (or a subsequent script) without bumping the version.
2. **Fresh databases** get the latest defaults from the most recent population script run.
3. **Existing databases** retain whatever was seeded — population scripts use `INSERT OR IGNORE`, so they never overwrite existing rows.
4. **Once the editor can save config overrides**, any new population script must bump the version and old scripts must not be modified retroactively.

### Summary

| Phase | Can change old populate scripts? | Version bump needed? |
|-------|-------------------------------|---------------------|
| Before editor save-config feature | Yes (in-place edits OK) | No |
| After editor save-config feature | No (immutable once persisted) | Yes, for new scripts |

The current population scripts (`populate_001`, prototype `populate_002`) are in the pre-save phase and may be freely updated.

---

## JSON Files (world/map, saved game)

The non-SQLite persisted families (world `.zip` `manifest.json`, `screens/{id}.json`, legacy standalone `screen_{id}.json`, `world.json`, `saved_game_{slot}.json`) carry their own top-level `version` field, checked the same way: MAJOR mismatch → hard error; MINOR/PATCH → warning ([TDD_Saved-World](TDD_Saved-World#schema-strictness-policy-throw-and-puke)).

They are **plain JSON** with a strict parse policy — `deny_unknown_fields`, exact-case enum vocabularies, no default fallback ("throw and puke" on typo). Format decision and Rust/serde enforcement details: [TDD_Saved-World § File Format](TDD_Saved-World#file-format-plain-json-not-jsonc).

---

## Future Considerations

1. **Auto-migration**: Tool that generates ALTER TABLE statements from checksum diffs
2. **Data migration**: When column types change, generate UPDATE statements
3. **Backup validation**: Compare pre/post backup schema checksums
