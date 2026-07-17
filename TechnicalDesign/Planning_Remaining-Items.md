# Remaining Items Planning

Date: 2026-07-17

---

## 1. trap_detectionLevelFormula

**What it is:** A GM Config parameter that defines how trap detection level is calculated.

**Current value:**
```sql
trap_detectionLevelFormula | string | "f(セラフィナ.lv, エララ.lv)"
```

**The issue:** The value is a formula string. If someone mistypes `セラフィナ` as `セラフィナ`, or changes the function signature, there's no validation until runtime.

**Why it exists:** The detection formula averages two character levels. The formula engine parses it at runtime like a spreadsheet expression.

### Options

| Choice | What changes | Effort |
|---|---|---|
| **A. Keep as formula string** | Nothing. GM can edit the formula directly in config. | Zero |
| **B. Structured columns** | Replace with `entity1_key TEXT`, `entity2_key TEXT`, `operator TEXT`. Clean but rigid — can't express `floor(avg(...))` or weighted formulas. | Low |
| **C. Enum table of formula templates** | Table with predefined formulas like `avg_two_entities`, `sum_three_entities`. GM picks from a list. | Medium |
| **D. Validate at load time** | Keep as string, but add a SQL CHECK constraint or app-layer parser that rejects invalid formulas on config load. | Low |

**My take:** Option A or D. The formula is a single expression — not a list of choices. Option B is too rigid. Option C is over-engineered for one formula. If you want safety, D adds a validation step without changing the data model.

**Your pick:** A / B / C / D

---

## 2. tp_apertureSyncCount

**What it is:** A GM Config parameter that defines how many teleporter pads must be synchronized to open an aperture tier 4 (Colossal) gate.

**Current value:**
```sql
tp_apertureSyncCount | string | "multi_pad_sync:3"
```

**The issue:** Two pieces of information stuffed into one string — the sync type (`multi_pad_sync`) and the count (`3`). The type prefix is namespace noise; the actual configurable value is just the number.

### Options

| Choice | What changes | Effort |
|---|---|---|
| **A. Keep as encoding string** | Nothing. Single config row, but two semantics in one value. | Zero |
| **B. Split into two keys** | `tp_apertureSyncType = "multi_pad_sync"` + `tp_apertureSyncCount = 3`. Clean, no enum needed. | Zero |
| **C. Enum table** | `aperture_sync_types` table with rows like `('multi_pad_sync', 'Requires N synchronized pads')`. FK reference. | Low |

**My take:** Option B. The type is currently hardcoded to `multi_pad_sync` anyway. Splitting gives you a clean `int` for the count and a `string` for the type. No enum needed — there's only one sync type in the game.

**Your pick:** A / B / C

---

## 3. TDD_Skill Python References

**What it is:** The Skill Designer Templating TDD references Python scripts for validation:

```
├── validators/
│   ├── check_references.py
│   ├── validate_prerequisites.py
│   └── detect_cycles.py
```

**The issue:** AGENTS.md rules prefer Rust. But these are CLI tooling scripts — not game engine code. The validators are simple: run SQL queries against the game.db to check FK integrity and detect cycles.

### What each validator actually does

| Script | Purpose | Complexity |
|---|---|---|
| `check_references.py` | Run 6-8 SQL queries checking FK integrity (skill_nodes → entities, prerequisites → skill_nodes, etc.) | Trivial |
| `validate_prerequisites.py` | Check that `branch_progression` has `ref_node`, `cross_entity_skill` has `ref_entity` + `ref_node` + `req_value`, etc. | Trivial |
| `detect_cycles.py` | Recursive CTE query to detect circular dependencies in the prerequisite graph | Trivial |

All three are `sqlite3 game.db "SELECT ..."` wrapped in a shell script.

### Options

| Choice | What changes | Effort |
|---|---|---|
| **A. Keep as Python** | Nothing. Python is available on all target dev machines. | Zero |
| **B. Rewrite as Rust binaries** | Consistent with language priority. But requires `rusqlite` crate, `cargo build`, binary distribution. | Medium |
| **C. Rewrite as shell scripts** | Replace with `.sh` files using `sqlite3` CLI. Zero dependencies, copy-paste portable. | Low |
| **D. Hybrid: shell for simple, Rust for complex** | Shell for FK checks, Rust for cycle detection (recursive CTE). | Medium |

**My take:** Option C. These are 3 simple SQL queries — shell + `sqlite3` is the right tool. Rust would be overkill. Python works but adds an unnecessary dependency.

**Your pick:** A / B / C / D

---

## Summary

| Item | My Pick | Your Pick |
|---|---|---|
| 1. trap_detectionLevelFormula | A or D | _ |
| 2. tp_apertureSyncCount | B | _ |
| 3. TDD_Skill Python | C | _ |
