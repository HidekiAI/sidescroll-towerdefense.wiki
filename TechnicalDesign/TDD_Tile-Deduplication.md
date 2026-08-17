# TDD: Tile Duplication Detection & Pruning

> **Status**: Implemented and tested (2026-08-16, updated 2026-08-17). Two-tier
> prune pipeline: a fast grayscale projection pass hardened by an A3 neighbour
> scan, plus a separate exhaustive "Prune (deep)" pass. Synthetic suite green;
> real-catalog behaviour is documented below. As of v6 the fast tier meets the
> 10s target on the ~3k real catalog: full `_build_prune_plan` = 6792 ms with
> A3 and finalize running natively in the godot-rust bridge.
> **Related**: `editor/scripts/map_editor.gd`
> (`_build_prune_plan`, `_a3_discover`, `_build_deep_prune_plan`,
> `_execute_prune`, `_rewrite_references`, `_drop_tiles`),
> `editor/scenes/map_editor.tscn`, `editor/scenes/main.tscn`,
> `editor/tests/test_screen_store.gd`
> **Issue**: [#51](https://github.com/HidekiAI/sidescroll-towerdefense/issues/51)
> ("Prune Duplicates button")

## 1. Problem

The Map Editor can accumulate many visually-identical tiles: stamp_1..86,
stamp_845..859, and a set of near-black tiles (265/2174 zip-bank tiles have
mean.r < 32). The worst offenders are "boundary-straddlers" such as
stamp_1539..1555 and stamp_1492..1495 — tiles whose raw per-byte mean diff is
~0.8 (SSIM ~0.978-0.981) yet which the old bucket-and-verify dedup merged
**nothing**.

Root cause: the old dedup bucketed every tile by an exact-equality fingerprint
(`_similarity_sig`, a 2-bit quantized 8x8 coarse signature, flip-canonicalized),
then ran the exact diff check *only within a bucket*. A ~1-unit change to a
block mean can push a channel across a `>> 6` boundary, flipping the signature
and sending visually-identical tiles into different buckets where the exact
check never runs. A probe over 3025 tiles produced 3025 unique fingerprints.

## 2. Design principles

- The **exact diff** is the only merge authority. All coarse tiers (grayscale
  projection, canonical-coarse fingerprint, A3 neighbour buckets) exist solely
  to prune the candidate space; none of them can merge anything by themselves.
- The exact gate is `_diff <= STAMP_TOLERANCE (4.0)`, a mean absolute
  difference over all 4096 RGBA bytes, evaluated for all 4 flip variants of a
  tile (`_flip_of` / `_flip_of_variants`).
- Merging always targets the **lowest stamp id** (union-find with
  rank-by-catalog-rank), and the final plan re-verifies every member against
  that root so chained near-matches cannot widen the tolerance.
- Pruning is **opt-in** (a button, never at boot) and **destructive only after
  a confirm dialog**.

## 3. Fast tier: grayscale scalar-projection scan + A3

`_build_prune_plan()`:

1. Build a BT.601 luminance grayscale signature per tile: 8x8 block means,
   4 bits per cell (64 nibbles -> 32 bytes) over the canonical flip orientation.
   Sort every tile by its *unquantized* luminance projection.
2. Scan candidates whose projection is within `max_delta = 256` of the tile
   under test; confirm each with the exact diff. This replaces the exact-hash
   bucket with a scalar-range scan, so a block-mean straddle cannot hide a
   match as long as the total luminance stays near.
3. Union-find the confirmed `{base, candidate}` edges.
4. **A3 hardening** (`_a3_discover`): for tiles that are still singleton roots
   after the primary pass, probe the `_stamp_fp_index` for one-unit neighbour
   signatures of the 8-bit `_canonical_coarse` vector and exact-verify a
   bounded number of distinct reps. Constants: `A3_K = 8` reps examined,
   `A3_LRU_CAP = 64` cached neighbour enumerations, at most
   `256 bytes x +/- 1 = 512` distinct neighbour hashes per tile.
5. `_finalize_prune_plan` collapses the union-find forest, builds
   `merge_map = { dup_key -> { key: root_key, flip_h, flip_v } }`, and
   estimates `removed_pngs_est` / `bank_after` for the confirm dialog.

Worst case `O(N * (512 hash lookups + A3_K exact diffs))` — a bounded constant
per tile, so A3 cannot reintroduce the dense-region explosion.

## 4. Cost warning dialog

Because the fast scan was originally serial at ~197 ms/tile (a 3000-tile
catalog ~= 10 min), pressing "Prune Duplicates" with more than
`PRUNE_WARN_THRESHOLD = 500` tiles first opens a `ConfirmationDialog` that
states the estimated wall time and that the UI pauses with a busy cursor
while scanning; the scan runs only on confirm. Below the threshold it runs
immediately. This mirrors the deep tier's budget gate and keeps the scan
explicitly opt-in for large catalogs. As of v6 the bridge path completes a
~3k-tile plan in ~6.8 s, so the dialog is a serial worst-case guard rather
than the common path, but it stays in place as a hard opt-in gate.

## 5. Deep tier: "Prune (deep)" — exhaustive Approach B

A separate button runs `_build_deep_prune_plan()`: a formally complete
pairwise scan with no bucket to escape.

1. Sort catalog indices by `_catalog_rank` (lowest stamp id first).
2. Maintain `kept = []`. For each tile `m` in rank order, exact-check `m`
   against every entry in `kept` with `_flip_of_variants` (prebuilt 4-flip
   byte variants, cached per tile) until a match is found.
3. On a match, union-find `m` onto that kept rep; otherwise append `m` to
   `kept`.
4. Same `_finalize_prune_plan` -> shared `_present_prune_plan` ->
   `_execute_prune` flow as the fast tier, so reference rewriting, drop, and
   journaling are identical.

Complexity `O(N * M)` exact diffs (worst case `O(N^2)`); for ~3k tiles this is
the 12.5M-pair order — seconds to tens of seconds.

Budget gate: if `_stamp_catalog.size() > DEEP_CONFIRM_THRESHOLD (2500)` the
scan requires an extra confirm dialog before running; below the threshold it
runs immediately. The scan yields to the engine every
`DEEP_YIELD_EVERY = 500` comparisons so the busy cursor stays responsive.

## 6. Destructive merge

`_execute_prune(dup_keys, merge_map)`:

- `_rewrite_references(merge_map)` rewrites `_tiles`, `_tile_data` flip flags
  (XOR of the old and merged flips), cached screen tiles in `_store.cache`, and
  `_tile_set_groupings` brush entries onto the surviving id.
- `_drop_tiles(dup_keys)` erases the duplicates from `_tile_images` /
  `_tile_texture_cache`, deletes the on-disk `assets/tiles/<key>_32x32.png`,
  and rebuilds the catalog.
- Journal line: `[editor/prune] merged N duplicates onto lowest-id tiles
  (first <k> -> <rep>), removed M disk PNGs, bank=B`. No binary/hash output.

## 7. Optimization history (measured)

- v1: exact-hash bucketing missed all boundary-straddlers (the reported bug).
- v2: per-tile image/signature caching + numeric counters; synthetic suite
  green. An invalid benchmark that ran the real scan twice was removed.
- v3: per-tile cached RGBA bytes + 4 prebuilt flip variants, early-exit
  `_diff_capped`, instrumented single-pass scan. A scan-only real-catalog
  probe completed in ~8.9 min (535 s): 475k candidates in the scalar range,
  ~403k surviving the 4-bit grayscale gate, ~403k exact comparisons. This
  confirmed the bottleneck is the dense near-black candidate region and the
  cost of full RGBA flip comparisons over it — not image extraction.
- v4: the projection window is now found with a binary search over the
  projection-sorted array (`_projection_lower_bound`) instead of a backward
  tile walk; sparse regions jump to the window start in O(log N). On dense
  data the window still covers most tiles, so the wall-time win there is
  small — the exact-comparison loop is the dominant cost either way.
- Parallelism attempt (measured 2026-08-16): GDScript `Thread` workers over
  `OS.get_processor_count()` (32 cores) gave 0.72x on the real
  `PackedByteArray`-diff loop with shared arrays, and only 1.77x with private
  per-thread copies — versus 5.9x for a pure-integer loop. GDScript serializes
  packed-array element access across threads, so the threaded path was
  reverted. The honest 32-core path is the existing godot-rust
  `sstd-editor-bridge` extension (native `std::thread`/rayon), tracked as a
  future optimization; the cost warning dialog (below) is the current
  mitigation.
- v5: the exact-comparison hot loop now runs natively in the godot-rust bridge
  (`SstdBridge.scan_exact_matches`, `std::thread::scope` workers, no new
  crate dep). GDScript marshals flat `variants_flat`/`bytes_flat`/`pair_stream`
  buffers in `_exact_matches_bridge` and the bridge returns a flat match
  stream; the `_diff_capped`/`_flip_of_variants` logic is ported byte-for-byte.
  Measured ~131x on a 19900-pair dense set (89.3 s serial -> 683 ms on 32
  cores), match stream identical to the serial loop. `_exact_matches_parallel`
  uses the bridge when available and falls back to serial otherwise.
- The 10-second target was reached in v6 (below) with the A3 and finalize
  phases moved into the bridge; the cost warning dialog stays as a serial-only
  worst-case guard (estimate = `tiles * 197 ms`), but the bridge path makes
  confirmation a formality on typical catalogs.
- v6 (2026-08-17): A3 discovery and prune finalize moved natively into the
  bridge.
  - `SstdBridge.a3_neighbor_hashes` (FNV-1a `fp_hash` over the 8-bit canonical
    coarse vector, `COARSE_BYTES = 8*8*4` = 256; a zero/all-ff canon yields
    exactly `COARSE_BYTES+1` = 257 distinct neighbour hashes) replaced the
    GDScript A3 loop: 12 s -> 1.6 s on the real catalog.
  - `SstdBridge.flip_of_bytes` plus a per-index `_cell_bytes` cache replaced
    the finalize loop: 5.9 s -> 445 ms.
  - **Critical porting detail**: GDScript `_flip_of_bytes` accumulates
    `best_diff` in an **int** (init `0x7fffffff`), so a float diff is truncated
    and a variant with `diff in [tol, tol+1)` (e.g. 4.17 with tol 4.0) still
    matches. The native port must replicate exactly with `best_diff: i32` +
    `d as i32` + final `best_diff as f64 <= tol`. The initial f64 port was
    stricter and dropped matches (dup_keys 982 -> 490); after the fix,
    pair-for-pair parity on the real catalog (native 982 = GDScript 982,
    0 mismatches).
  - Final real-catalog numbers (release .so): projection scan 3912 ms, A3
    1672 ms (0 matches), finalize 445 ms, full `_build_prune_plan` 6792 ms with
    dup_keys=982 — the fast tier now meets the 10s target.
  - **Release build is mandatory**: the debug .so was 3-10x slower across the
    board (scan 8.6 s -> 4.2 s, A3 neighbour hashes 4.3 s -> 0.38 s).
- v7 (2026-08-17, issue #52): native `flip_of_variants` aligned with the
  GDScript int-truncation semantics (`best_diff: i32` + `d as i32`).
  - **Discovery**: the [tol, tol+1) acceptance window is **unreachable** for
    `_flip_of_variants`: it scores candidates via `_diff_capped`, which
    early-exits to `limit + 1.0` the moment any running mean exceeds tol, so
    the returned diff is always `<= tol` or exactly `tol + 1.0`. Int and f64
    accumulation are therefore observationally identical; re-running the real
    catalog gave the same `dup_keys=982` and identical match streams. The i32
    port is kept as defense-in-depth (mirrors GDScript verbatim) and pinned by
    the parity regression `flip_of_variants_truncates_best_diff_like_gdscript`
    (capped path must REJECT an uncapped diff in (tol, tol+1), exactly as
    GDScript does) plus `flip_of_variants_still_matches_below_tolerance`.
- v8 (2026-08-17, issue #53): native scan front-end.
  - `SstdBridge.scan_signatures` + `scan_projections`: 32-byte grayscale sig and
    luminance projection computed natively over the flat RGBA buffer
    (f64 arithmetic — GDScript floats are 64-bit doubles; an f32 port swung
    boundary sums over integer thresholds and over-counted luminance).
  - `_grayscale_projection_candidates` consumes them with the GDScript fallback
    intact; canonical bytes materialized once into `_prune_bytes`, reused by
    A3 verify + finalize via native `flip_of_bytes`
    (`_canonical_coarse_bytes` bytes-based path).
  - `_exact_matches_bridge_stream`: survivor `pair_stream` flows straight into
    `scan_exact_matches` (no pair Array round trip).
  - Real-catalog full `_build_prune_plan`: **6507 -> 4551 ms** (~30%), `dup_keys=982`
    identical, match streams identical; scan phase 3912 -> 2490 ms.
  - Parity pin: `_test_scan_inputs_native_parity` (0 mismatches, gold all-black /
    all-white), bridge golden sigs/projection tests. Suites: GDScript failures=0,
    workspace cargo 105/105.

## 8. Verification

- `_test_prune_duplicates` — two identical + one distinct tile; duplicate
  dropped, lowest-id rep and distinct tile survive, grid reference rewritten.
- `_test_prune_boundary_straddler` — near-identical pair whose block mean
  straddles a coarse boundary is merged.
- `_test_grayscale_projection`, `_test_grayscale_candidates` — the scalar
  projection pass finds candidates and merges via the exact gate.
- `_test_a3_neighbor_scan` — one-block-deviation duplicate merged, distinct
  tile left alone, neighbour enumeration bounded.
- `_test_deep_prune` — exhaustive pass finds the exact duplicate, merges onto
  lowest-id rep, stays read-only until executed, then drops the dup and
  rewrites the grid reference.
- `_test_parallel_exact_scan` — 48 identical tiles -> 1128 gate-surviving
  pairs all merge onto the lowest id (guards the serial exact-scan path used
  when the bridge is absent).
- `_test_bridge_exact_scan` — instantiates the real `SstdBridge` when the
  extension loads, runs the same 48-tile synthetic input through both the
  serial `_exact_matches_slice` and the bridge `_exact_matches_bridge`, and
  asserts identical match streams (skips, not fails, if the extension is
  missing).
- cargo workspace unit tests: 14 tests in `sstd-editor-bridge` cover the
  `diff_capped` port, flip-variant parity, a parallel scan finding a flipped
  pair, `a3_neighbor_hashes` distinctness/clamping (257 distinct = COARSE_BYTES+1),
  `flip_of_bytes` variant identification, and the GDScript int-truncation
  regression (`flip_of_bytes_truncates_best_diff_like_gdscript`).
- `_test_prune_chain`, `_test_diff_capped` — chain re-verify and early-exit
  diff guards.
- Headless suite: `=== done, failures=0`; cargo workspace: 101 tests pass
  (87 core + 14 bridge).
- Manual (destructive, user-confirmed): previously-missed ids are removed from
  `assets/tiles/` after `_execute_prune`.

## 9. Anti-goals

- Do NOT merge merely-sub-threshold-but-distinct art; the exact
  `<= STAMP_TOLERANCE` gate stays the definition of "duplicate".
- Do NOT auto-run prune at boot — stays opt-in with busy cursor and confirm.
- No new binary/hash output in the journal.
