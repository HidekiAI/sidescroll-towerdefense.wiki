# TDD: OpenRouter Gateway (Agent-Driven Content Generation)

> Integration of OpenRouter so that **text can instruct the game's LLM agents to
> generate in-game content** — first **tilesets** (text-to-image -> validated tile
> PNGs), then **maps** (structured screen/world layouts). Transport is **gRPC**
> (strictly), by explicit design decision. Tracks issue [#69](https://github.com/HidekiAI/sidescroll-towerdefense/issues/69).
> **Status:** Design Target — no code yet (documentation-first, per #68 precedent).

---

## 1. Scope & Deliverables

| Slice | Deliverable | Network dependency |
|-------|-------------|--------------------|
| **A (first)** | LLM agent + text-to-image -> validated 32x32 tile PNGs registered into the tile bank / `.tres` grouping | OpenRouter Image API |
| **B (second)** | LLM agent + structured layout -> screens/world validated with the existing WorldArchive codec, assembled as a world `.zip` | None (pure data + Rust validation) |

This ticket is the **design contract** only. Implementation is a follow-up pass;
the closing commit must reference issue #69.

## 2. Design Decisions (user directives 2026-09-07)

### D1: Transport is strictly gRPC — MCP resolved as "not directly possible in GDScript"

- Godot 4 has no first-party MCP support in GDScript (no stdio/streamable-HTTP
  JSON-RPC client included; the engine stack is HTTP/1.1-oriented for its TCP
  client). An MCP *server* would therefore have to live in the same Rust
  GDExtension bridge that already hosts the tonic gRPC server — i.e. it would be
  an **adapter over the same handlers**, not a separate integration.
- User preference (recorded 2026-09-07): keep the work in-process / CPU-side and
  be token-thrifty -> **gRPC is the single authoritative engine-facing surface.**
- An MCP adapter is recorded as a **deferred, config-flag-gated** layer
  (`openrouter.mcp_adapter = false`) that would expose a scoped subset of
  `AuthoringService` RPCs as MCP tools — consistent with the existing
  [TDD_Agent-Action](TDD_Agent-Action-Architecture) "Actions as MCP Tools
  (Analogy)" + **Scoped Tool Discovery (Skills)** framing (~100-tool prompt
  limit; never expose the full gRPC surface).
- Existing service-model invariant: the editor UI is itself a gRPC client
  ("gRPC for everything" parity) — `AuthoringService` keeps that.

### D2: Token-thrift — ALL data analysis in Rust, never in the LLM

The LLM never computes geometry, counts tiles, checks bounds, or validates schemas.
It may only: read an instruction, propose structure, and select generation
parameters. Every verifiable property is enforced by Rust functions in
`sstd-core` (pure, CPU-only, unit-testable). The agent receives **structured
errors** back so it can re-propose — see [§6 Validation Contracts](#6-validation-contracts-pure-rust-token-thrift).

### D3: Mixed key model

| Channel | Who calls OpenRouter | Key |
|---------|---------------------|-----|
| **Image generation** (Slice A) | New SSTD-side HTTP client (`sstd-openrouter`) | SSTD secret (below) |
| **Text instruction / reasoning** (agent's own conversation) | The agent host (e.g. opencode or another desktop agent host) — **out of scope here** | Agent host's own key |

The API key is a **SECRET**: read from `OPENROUTER_API_KEY` env var, or from
`user://data/secrets/openrouter.key` (0600, gitignored). It is NEVER stored in
the SQLite config store, NEVER in the wiki, and NEVER packed into a world `.zip`.
The config store holds only non-secret `openrouter.*` options (§7).

### D4: Approval gate before bank registration

Generated artifacts are staged, never auto-registered. `openrouter.require_approval`
(default `true`) holds candidates in `user://data/staging/generated/` until an
approver (human editor or AdminService action) accepts/rejects them with a
reason. Rejection deletes the bytes + logs the decision. This is the editorial
guardrail that makes the mixed key model safe (agents cannot silently mutate the
tile bank).

## 3. Architecture

### 3.1 Components (new + reused)

| Component | Crate | Role | Reuses |
|-----------|-------|------|--------|
| `AuthoringService` (gRPC) | `sstd-grpc` | Agent-action service #9; thin tonic wrapper forwarding to node-reachable logic | `sstd-grpc` `EditorCommand` mpsc bridge + `spawn_server` pattern |
| `sstd-openrouter` client | `sstd-openrouter` (new) | OpenRouter HTTP client: image gen, capability discovery, vision review | `reqwest`, `tokio` |
| Tile pipeline (decode/resize/palette) | `sstd-openrouter` (bytes) + `sstd-core` (pure validation) | Produce byte-validated `TileCandidate` | `image` crate (decode, nearest resize) |
| Pure validation / assembly | `sstd-core` | geometry, allowlists, schema conformance, budget, `generation_log`, world assembly | existing `config.rs`, `storage.rs`, WorldArchive codec |
| Godot-side registration | bridge (`SstdBridge`) | write PNG to `user://data/tiles`, refresh bank / author `.tres` | existing tile-bank + `.tres` paths in the editor |

### 3.2 gRPC surface

New proto package `sstd.authoring` (`crates/sstd-grpc/proto/authoring.proto`),
served on the same tokio runtime / process as `sstd.editor`:

```protobuf
syntax = "proto3";
package sstd.authoring;

service AuthoringService {
  // --- Slice A: tilesets ---
  rpc GenerateTile(GenerateTileRequest) returns (ArtifactResult);        // image gen (SSTD client)
  rpc RegisterTileArtifact(RegisterTileRequest) returns (ActionResult);  // gated by approval
  rpc ValidateIndividualTile(IndividualTileRequest) returns (TileReport);// pure Rust validation only

  // --- Slice B: maps ---
  rpc GenerateScreenLayout(ScreenLayoutRequest) returns (LayoutResult);  // proposes; Rust validates
  rpc ValidateScreenLayout(ScreenLayoutRequest) returns (LayoutReport);  // structured errors
  rpc AssembleWorld(AssembleWorldRequest) returns (WorldResult);         // WorldArchive -> .zip

  // --- meta / budget ---
  rpc GetGenerationBudget(Empty) returns (BudgetReport);
}

message GenerateTileRequest {
  string terrain_key = 1;                 // must exist in terrain_types
  string palette_key = 2;                 // GDD_Art-Direction palette bucket
  string prompt = 3;                      // agent-authored; allowed/denied by guardrail
  int32 n = 4;                            // <= openrouter.max_n
  string aspect_ratio = 5;                // "1:1" default
  string resolution = 6;                  // "1024x1024" default
  repeated bytes input_references = 7;    // optional style refs (b64 PNG)
}

message RegisterTileRequest {
  string terrain_key = 1;
  bytes png = 2;                          // validated candidate
  string generation_id = 3;               // FK -> generation_log
  bool force = 4;                         // AdminService/approver bypass (logged)
}

message ScreenLayoutRequest {
  string corridor_key = 1;
  int32 screen_index = 2;
  string proposal_jsonc = 3;              // agent-authored layout (schema-conformant JSONC)
}

message AssembleWorldRequest {
  string world_name = 1;
  repeated ScreenLayoutRequest screens = 2;
}
```

### 3.3 Bridge commands (Godot main-thread touchpoints)

Everything that needs Godot (writing `user://data/tiles/{key}_{size}.png`,
refreshing the tile bank, authoring `.tres` groupings) crosses the same mpsc
channel as today's `EditorCommand` — new variant:

```rust
pub enum AuthoringCommand {
    RegisterTile {
        key: String,
        png: Vec<u8>,
        reply: oneshot::Sender<Result<RegisterTileOutcome, String>>,
    },
}
```

Pure-Rust work (HTTP, decode/resize, palette check, schema validation, world
zip assembly, budget, `generation_log` writes) runs entirely on the background
tokio thread — no Godot API calls, no main-thread hop — keeping the token-thrift
/ CPU-side principle.

## 4. OpenRouter Integration Surface (external facts)

- **Base URL:** `https://openrouter.ai/api/v1` (env/overrideable via `openrouter.base_url`).
- **Image generation:** `POST /v1/images` with `model` + `prompt` (optional
  `input_references`, `aspect_ratio`, `resolution`, `n` <= 10). Response
  `data[]`, each entry carries `b64_json` (base64 bytes) and `media_type`
  (typically `image/png`). Iterate `data`, never assume index 0.
- **Capability discovery:** per-model supported params (aspect ratios, reference
  images, editing) are queried at runtime — **the live model catalog is the
  source of truth**, not this page. `openrouter.image_model` is a fallback hint
  only.
- **Vision / understanding:** `POST /v1/chat/completions` with vision model +
  `image_url` (URL or base64) — used by the gallery/palette-review RPC if needed.
- **Routing/failover:** the same provider-routing controls (`order/fallbacks`,
  cost/latency sort) that apply to chat apply to image calls; a failed run is
  not billed.
- **Auth:** `Authorization: Bearer <key>`. Optional `HTTP-Referer` / `X-Title`
  identity headers are config-flag-able (`openrouter.http_referer`, `openrouter.x_title`).
- Reference: [OpenRouter Image Generation docs](https://openrouter.ai/docs/guides/overview/multimodal/image-generation), [Image models collection](https://openrouter.ai/collections/image-models).

Costs are returned in credits (string-form). Budgets are tracked as **strings**
(`credits`) to avoid float drift — never parsed to float for accounting.

## 5. Config Population 006 — `openrouter.*` domain

Following the existing `config.rs` POPULATIONS pattern (ids `001`..`005`,
`Population { id, description, func }`, applied in order; schema_version is
derived per population via `format_version`). New `populate_006` seeds:

| Key | Type | Default | Purpose |
|-----|------|---------|---------|
| `openrouter.base_url` | str | `https://openrouter.ai/api/v1` | Endpoint root |
| `openrouter.image_model` | str | `google/gemini-2.5-flash-image` * | Generation model hint (runtime discovery is truth) |
| `openrouter.aspect_ratio` | str | `1:1` | Default generation aspect ratio |
| `openrouter.resolution` | str | `1024x1024` | Default output resolution |
| `openrouter.max_n` | int | `1` | Cap on images per request |
| `openrouter.per_call_max_cost_credits` | str | `0.01` | Per-call budget (credits string) |
| `openrouter.session_max_cost_credits` | str | `0.50` | Per-agent-session budget |
| `openrouter.require_approval` | bool | `true` | Gate bank registration |
| `openrouter.save_approved_to_bank` | bool | `false` | Auto-register approved? |
| `openrouter.default_tile_size` | int | `32` | Target tile px |
| `openrouter.key_source` | str | `env` | `env` / `file` / `none` |
| `openrouter.timeout_ms` | int | `120000` | HTTP timeout |
| `openrouter.mcp_adapter` | bool | `false` | Deferred MCP adapter flag (D1) |
| `openrouter.http_referer` / `openrouter.x_title` | str | `""` | OpenRouter identity headers |
| `openrouter.staging_dir` | str | `user://data/staging/generated` | Approval staging root |

\* Example slug shown; availability drifts — the client must resolve a capable
image model at runtime and fall back to `openrouter.image_model` only when the
catalog lookup yields nothing usable.

New code mirrors [populate_005 (issue #7)](https://github.com/HidekiAI/sidescroll-towerdefense/issues/7):
`OpenRouterConfig` struct + `ConfigStore::openrouter_config()` accessor + an
idempotence test (`test_population_applied` gains `006`; schema_version
`0.0.5` -> `0.0.6`). Adding a population does NOT bump the version rule — new
scripts keep seeding; only an editor save-configs feature changes versioning
(see AGENTS.md "Config Population Versioning").

## 6. Validation Contracts (pure Rust, token-thrift)

All in `sstd-core` (new `openrouter` module), no network, fully unit-tested.
These are the authoritative gates — the LLM proposal survives only if it passes.

### Slice A — tile pipeline (`GenerateTile` -> `RegisterTileArtifact`)

```
1. validate_terrain_key(key, terrain_types_rows)   // allowlist = current rows
2. sstd-openrouter: POST /v1/images -> data[].b64_json (+ capture credits cost)
3. decode_png(raw)                                  // image crate (png/webp)
4. resize_nearest(rgba, target = openrouter.default_tile_size)  // 32x32 default
5. palette_conformance(rgba, palette_key)           // dominant-color match vs
                                                    // GDD_Art-Direction swatches,
                                                    // sampled grid; tolerance %
6. alpha_ok(rgba)                                   // non-zero alpha kept (holes
                                                    // via alpha cutouts, #68)
7. budget_check(session_id, credits)                // per-call + session caps
8. stage(generation_log row + bytes to staging dir) // require_approval gate
9. on approve: RegisterTileArtifact -> AuthoringCommand::RegisterTile (write
   user://data/tiles/{key}_{size}.png, refresh bank, optionally author .tres)
```

### Slice B — map/screen pipeline (`GenerateScreenLayout` -> `AssembleWorld`)

```
1. schema_conform(proposal_jsonc, ScreenFile schema)  // reuse storage.rs ScreenFile
2. dimension_check(grid rows/cols from GridConfig)    // 60x33 grid
3. terrain_ref_check(all terrain_type values in terrain_types rows)
4. stitch_validation(screen edges)                    // ScreenEdge matching per TDD_Map-World
5. on all pass: WorldArchive assembly -> world .zip    // TDD_Saved-World codec
```

Structured error format returned to the agent (so it can re-propose without
burning tokens on arithmetic):

```jsonc
{
  "ok": false,
  "code": "TERRAIN_REF_UNKNOWN",
  "detail": {"terrain_key": "lavarock", "known": ["ground","road", ...]},
  "tile": {"x": 12, "y": 8}
}
```

## 7. Logging (journal-grade)

`generation_log` (new SQLite table, config DB), one row per generation:

```sql
CREATE TABLE generation_log (
    id               INTEGER PRIMARY KEY,
    agent_id         TEXT NOT NULL,
    agent_type       TEXT NOT NULL,      -- "ai" | "gm" | "human"
    model            TEXT NOT NULL,      -- image model slug
    prompt           TEXT NOT NULL,      -- the exact prompt sent
    params_json      TEXT NOT NULL,      -- resolution/aspect/n/input_refs digest
    cost_credits     TEXT,               -- string; never float
    output_path      TEXT,               -- staging or bank path
    status           TEXT NOT NULL,      -- requested|generated|approved|registered|rejected
    reject_reason    TEXT,
    approver         TEXT,
    created_at       INTEGER NOT NULL,
    budget_left      TEXT
);
```

Every step logs its inputs + outcome (path, counts, decision, error context)
per the project's journal rule, sufficient to replay an incident without source.

## 8. Guardrails & Budgets

- Human (or AdminService) gate on registration (D4). `force` bypass is logged.
- Prompt guardrails: system-prompt templates (32x32 top-down pixel art, palette
  from GDD_Art-Direction, no text/watermarks, alpha background), a deny-list for
  prompts, and a per-call/session cost cap enforced in Rust BEFORE the HTTP call.
- Canvas-floor: no generation allowed while `openrouter.per_call_max_cost_credits`
  or `session_max_cost_credits` is spent beyond budget for the session.
- Provenance: cost string + prompt + model + outcome persisted in `generation_log`
  and surfaced by `GetGenerationBudget`.

## 9. Testing Plan (implementation phase)

- `sstd-core`: unit tests for every [§6](#6-validation-contracts-pure-rust-token-thrift)
  pure function (allowlist reject, resize bounds, palette tolerance, budget
  arithmetic on credit strings, alpha preservation); `test_population_applied`
  includes `006`; `test_openrouter_config_idempotent`.
- `sstd-openrouter`: decode/resize against a tiny fixture PNG; mock HTTP via a
  local `hyper`/tokio test server that yields a canned `data[].b64_json`; cost
  capture; malformed-response rejection.
- `sstd-grpc`: `authoring_proto_conversion` + `authoring_channel_round_trip`
  mirroring the existing `command_channel_round_trip` test; capability-discovery
  fallback logic.
- Slice B: `assemble_world_round_trip` (reuse WorldArchive regression suite);
  screen-edge stitch rejection test.
- Editor regression: existing `test_screen_store.gd` must stay green
  (`godot4 --headless --path editor --script res://tests/test_screen_store.gd`, expect failures=0).

## 10. Related Pages

- [Agent-Action Architecture](TDD_Agent-Action-Architecture) — 8-service model, editor-chat vision, MCP Tools analogy
- [Saved World / WorldArchive](TDD_Saved-World) — `.zip` codec + import contract
- [Tile-Art Pipeline](TDD_Tile-Art-Pipeline) / [Terrain Paint Palette](TDD_Terrain-Paint-Palette) — existing authoring paths
- [Art Direction](GDD_Art-Direction) — palette buckets referenced by validation
- [gRPC Architecture](TDD_gRPC-Architecture) / [gRPC Editor Control](TDD_GRPC-Editor-Control) — tonic + bridge pattern
- [Map-World](TDD_Map-World) — screen edges, stitching, grid
- [GDD: AI Content Workflows](GDD_AI-Content-Workflows) — user-facing workflows + editorial guardrails