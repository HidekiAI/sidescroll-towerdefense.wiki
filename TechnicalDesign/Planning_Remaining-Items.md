# Remaining Items Planning

Date: 2026-07-17

## 1. trap_detectionLevelFormula

**Current:** `string | "f(セラフィナ.lv, エララ.lv)"`

**Problem:** Formula stored as opaque string. If formula syntax changes, no compile-time check.

**Options:**

| Approach | Pros | Cons |
|---|---|---|
| A. Keep as formula string | Simple, GM-editable, no schema change | No validation, typo = silent bug |
| B. Enum table of formula tokens | Type-safe references | Over-engineered for one formula |
| C. Structured columns | Explicit `entity1_key`, `entity2_key`, `operator` | Rigid, can't express complex formulas |

**Recommendation:** Option A (keep as-is). This is a single formula, not a list of options. The formula engine parses it at runtime — equivalent to a spreadsheet formula. Changing it to a table adds complexity with no real benefit.

**Decision needed:** Yes/No

---

## 2. tp_apertureSyncCount

**Current:** `string | "multi_pad_sync:3"`

**Problem:** Encoding a config intent as a string. The `3` is the actual value; the prefix is namespace noise.

**Options:**

| Approach | Pros | Cons |
|---|---|---|
| A. Keep as encoding string | Single config row | Two semantics in one value |
| B. Split into two keys | Clean separation | Two config rows |
| C. Replace with int + enum | Type-safe, clear intent | Adds enum table for one value |

**Recommendation:** Option B — split into two keys:

| Key | Type | Default | Description |
|---|---|---|---|
| tp_apertureSyncType | string | "multi_pad_sync" | Sync type identifier |
| tp_apertureSyncCount | int | 3 | Number of synchronized receivers required |

Simple, no enum needed, clear intent.

**Decision needed:** Yes/No

---

## 3. TDD_Skill Python References

**Current:** Tooling scripts reference `.py` files:

```
├── validators/
│   ├── check_references.py
│   ├── validate_prerequisites.py
│   └── detect_cycles.py
```

**Problem:** AGENTS.md rules prefer Rust. But these are CLI tooling scripts, not game engine code.

**Options:**

| Approach | Pros | Cons |
|---|---|---|
| A. Keep as Python | Python is fine for CLI tooling, fast to prototype | Inconsistent with Rust preference |
| B. Rewrite as Rust binaries | Consistent with language priority | Over-engineered for validation scripts |
| C. Rewrite as shell scripts | Zero dependencies, simple | Limited parsing capabilities |
| D. Rename to `.sh` with inline logic | Shell for simple checks, Rust for complex | Hybrid approach |

**Recommendation:** Option C — rewrite as shell scripts using `sqlite3` CLI. The validators are:
1. `check_references` — SQL query checking FK integrity
2. `validate_prerequisites` — SQL query checking for cycles
3. `detect_cycles` — same as above, different name

All three can be done with `sqlite3 game.db "SELECT ..."` in shell. No Python needed.

**Decision needed:** Yes/No
