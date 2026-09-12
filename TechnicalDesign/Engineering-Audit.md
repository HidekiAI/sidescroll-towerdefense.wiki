# Engineering Audit — over-engineering ledger (ponytail-audit)

> Baseline: 2026-09-10, whole main-repo tree (Rust crates + GDScript editor + tools;
> docs/wiki excluded). Scope: **over-engineering only** — correctness, security,
> performance are out of scope. Lists findings, applies nothing (unlike
> ponytail-review, whose profile says "lists findings, applies nothing"). Tracks
> issue [#73](https://github.com/HidekiAI/sidescroll-towerdefense/issues/73).
>
> **This page is the audit ledger, not a one-shot report.** Any future session
> MUST append a delta line instead of re-auditing the whole tree (see Delta check).

## Findings (baseline, ranked biggest cut first)

| # | Tag | Cut | Replacement | Path | Status |
|---|-----|-----|-------------|------|--------|
| 1 | delete | Unwired LuckBot/Revive/LuckGear engine — ~1,345 lines, unit-tested but **zero runtime callers** (bridge imports only config/storage/terrain; nothing in GDScript touches them; only `gen-icons` uses "gear" for placeholder art). Config types `GachaRarity`/`GuildReviveCooldown`/`LuckConfig` seeds (pop 005) STAY — live data | Restub from git when the sim engine lands (`gacha`/`revive` in-game systems) | `crates/sstd-core/src/{luckbot,resurrection,items}.rs` | proposed |
| 2 | yagni | `schemars` + `#[derive(JsonSchema)]` + `schemars(with=...)` serde bridges (e.g. `opt_entity_class_serde` `with="Option<String>"`) — only consumer is dev example `emit_schema.rs` (22 lines, referenced solely by its own doc comment; no CI/build/editor use) | Drop the dep + all `JsonSchema` derives + the with-shims; keep plain serde | `crates/sstd-core/Cargo.toml`, `examples/emit_schema.rs`, derives/from-bridges across `entity.rs`, `terrain.rs`, `storage.rs`, `luckbot.rs`, `resurrection.rs`, `items.rs` | proposed |
| 3 | delete | `grpc_smoke.rs` dev example — same two RPCs (`switch_tab`, `capture_screenshot`) over `tonic::Channel` as `tests/grpc_e2e.rs` | Drop the example; the e2e test is the smoke test | `crates/sstd-grpc/examples/grpc_smoke.rs` | proposed |
| 4 | shrink | `gen-icons` 605-line hand-drawn pixel-brush placeholder art (`px()`, line/gear loops) for one-shot asset stubs | Flat-fill `RgbaImage` primitives, or commit the PNGs and delete the tool | `tools/gen-icons/src/main.rs` | proposed |

Net possible: **-~1,800 lines, -1 dep (`schemars`)** (plus `sync` feature of `tokio` in bridge if the engine goes, `Examples` not counted).

Accepted / rejected decisions are recorded inline here as they are made (`cargo-cut`, `rejected`).

## Delta check (how to keep this honest without re-auditing)

On ANY future change, run these four greps and append/update a delta row; do NOT
re-run the whole audit:

1. `grep -n 'use sstd_core\|sstd_core::' crates/sstd-editor-bridge/src/lib.rs` — the
   one-line list of runtime-reachable core modules. Anything not listed there
   (and not called from GDScript/tools) is unwired weight: either wire it or flag it.
2. `grep -c 'JsonSchema' crates/sstd-core/src/*.rs` — finding 2 re-appears whenever
   this count is non-zero.
3. `ls crates/sstd-grpc/examples/` — finding 3 re-appears whenever a smoke example
   exists alongside `tests/grpc_e2e.rs`.
4. `gerp -rln 'luckbot\|revive\|LuckGearConfig' crates tools editor --include='*.rs' --include='*.gd' | grep -v test` — finding 1 re-appears whenever a consumer appears.

After a sizeable change (feature/refactor), the session records a `delta` row here and
in the TODO/checkpoint; the wiki ledger stays the single audit source of truth.

## Related

- [gRPC Service Index](TDD_gRPC-Service-Index) — proto/build surface audit (2/113 RPCs).
- AGENTS.md — delta-check rule.