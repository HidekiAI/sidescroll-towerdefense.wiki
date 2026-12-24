# GDD: AI Content Workflows (OpenRouter)

> How a designer or GM, working through the editor chat, uses **text to instruct
> LLM agents** that generate in-game content via OpenRouter — with the editorial
> guardrails that keep generated art consistent with SSTD's visual identity.
> Tracks issue [#69](https://github.com/HidekiAI/sidescroll-towerdefense/issues/69);
> technical contract lives in [TDD_OpenRouter-Gateway](TDD_OpenRouter-Gateway).
> **Status:** Design Target.

## 1. What This Is

The user types an instruction in the editor chat panel (e.g. "make a lava
tileset", "design screen 0 of the forest corridor"). The AI agent interprets it,
then:

- **Slice A (tilesets):** the agent composes a text-to-image prompt. The image
  is generated through SSTD's own OpenRouter client, validated in Rust, staged,
  and registered into the tile bank **only after human approval**.
- **Slice B (maps):** the agent proposes a structured screen layout (JSONC).
  Rust validates it against the world schema and the map rules (grid size,
  terrain refs, screen-edge stitching), answers with structured errors if it
  fails, and assembles the approved layout into a world `.zip`.

**Design principle (token-thrift):** the agent never does math, never counts
tiles, never re-derives rules. It proposes; **Rust validates**. The agent's
tokens are spent on creative direction and self-correction, not computation.

## 2. Slice A Workflow — "Make a lava tileset"

```
1. Designer:  "Make a lava tileset — 4 tiles: lava, lava_rock, lava_edge_top,
              lava_glow. Volcanic biome palette (High peak / Volcano). 32x32."
2. Agent:     "The palette slots I'm using: lava -> ember red/orange,
              lava_rock -> charred black, edge -> dark basalt with hot rim.
              I'll generate each at 1024x1024 and let the validator downscale
              to 32x32 with palette conformance on."
3. Agent      -> gRPC AuthoringService.GenerateTile x4  (openrouter.image_model,
              aspect 1:1, palette_key resolves against GDD_Art-Direction)
4. Rust:      generate -> decode -> resize -> palette_conformance -> alpha check
              -> budget check -> STAGE (require_approval)
5. Editor UI: approval panel lists the 4 staged tiles with thumbnails + cost.
   Designer approves 3, rejects 1 ("lava_glow is too yellow; regenerate with
   'deep ember, minimal yellow'").
6. Approved   -> Rust writes user://data/tiles/lava_*_32x32.png, refreshes the
   bank; rejected -> deleted + logged with reason; the agent reads the reason
   and re-proposes if asked.
```

The designer never sees raw OpenRouter output unvalidated; the bank only ever
contains strict 32x32 palette-conformant tiles.

## 3. Slice B Workflow — "Design screen 0 of the forest corridor"

```
1. Designer:  "Design screen 0 of the forest corridor: floor of ground through
              x=0..59, a mine-cavern mouth at x=40..52, tree row at y=28..33
              ceiling, keep it flat (no slopes)."
2. Agent:     composer -> ScreenFile-shaped proposal JSONC (tiles + terrain refs)
3. Agent      -> gRPC AuthoringService.GenerateScreenLayout
4. Rust:      schema_conform -> dimension_check (60x33) -> terrain_ref_check
              -> stitch_validation (edges vs neighbors)
              -> on fail: structured error, e.g. the mine mouth needs edge
                 tiles on both sides; agent fixes and re-submits
5. On pass:   AssembleWorld -> world .zip (manifest + screens + shared tile bank)
6. Designer:  opens the .zip in the map editor, tweaks, saves.
```

For seeded random/generation-time screen creation (as opposed to agent-proposed layouts), [TDD_Map-World](TDD_Map-World) records that the wave function collapse algorithm is the intended candidate to consider and spike.

## 4. Editorial Guardrails

- **Human-in-the-loop (approval gate).** Nothing generated enters the bank or a
  world silently. Staging + approve/reject with a visible reason; rejected
  artifacts are deleted and the decision logged.
- **Palette conformance.** Every tile is checked against the biome palette in
  [Art Direction](GDD_Art-Direction). Deviation is rejected with a report, not
  silently merged.
- **Conventions are enforced, not prompted.** Naming (PNG per terrain_key),
  dimensions (tile_size), alpha for holes — all enforced in Rust. The agent
  prompt may suggest style, never violate rules.
- **Cost budget.** Per-call and per-session caps (credits, string-arithmetic in
  Rust). `GetGenerationBudget` surfaces remaining budget so the chat never
  silently exhausts a session.
- **Provenance.** Every generation is journaled (prompt, model, cost, approver,
  outcome) — traceable from bank tile back to the session that authored it.
- **Style consistency.** The same GDD_Art-Direction brief that drove the
  original concept art (task mentioned in [Ideas & Todo](GDD_Ideas-and-Todo))
  is the palette the validator enforces — generated content must match the
  hand-authored world, not merely "look AI".

## 5. Anti-Goals

- No MCP server in the first cut (transport = gRPC by decision — see TDD D1).
- No unvalidated/bulk image drops into the tile bank.
- No LLM-side geometry/arithmetic/token-burning analysis (TDD D2).
- No API-key handling in the editor UI / config store / wiki (TDD D3).
- No runtime (in-match) generation in this ticket — this is an authoring-time
  pipeline only.

## 6. Open Questions (deferred)

- Does the approval panel live in the existing placement/tile tabs or a new
  "Generation" tab? (Recommend: reuse the tile tab's bank listing + a modal.)
- Vision-model gallery review (auto "does this fit the palette") — polish or
  Slice A.5?
- Track per-agent monthly OpenRouter cost elsewhere (the OpenRouter Activity/
  Analytics API is external and out of scope).

## 7. Related Pages

- [OpenRouter Gateway TDD](TDD_OpenRouter-Gateway) — protocol, validation, budget
- [Art Direction](GDD_Art-Direction) — palette buckets / style brief
- [Ideas & Todo](GDD_Ideas-and-Todo) — original text-to-image concept-art intent
- Agent-Action Architecture / editor chat (TDD_Agent-Action-Architecture)