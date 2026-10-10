## Core Tension: Industry x Nature

The visual identity of SSTD lives in the tension between two opposing forces:

| Force | Represents | Aesthetic |
|---|---|---|
| **Industry** | Steampunk machinery, teleporters, magnetic rails, trains, golems, clockwork | Brass, copper, steel, steam, gears, rivets, smokestacks, glowing coils |
| **Nature-Magic** | Dark elf (リラ) architecture, 精霊 (spirits), 魔石 magic, woodland, organic growth | Wood, stone, moss, roots, crystalline 魔石, glowing runes, living trees shaped into structures |

Neither dominates — they **blend**. The result is a world where a magnetic levitation train runs on tracks woven through ancient tree roots, and a teleporter array is housed in a living pavilion of intergrown branches and copper wire.

---

## Reference Compass

**Timberborn** is the closest analogue — that game's beaver-built mechanical water pumps, gears, and lumber mills coexist with lush green terraces and organic dam-building. The machinery is clearly mechanical but the setting is natural. SSTD aims for the same coexistence, replacing:
- Beavers → dark elf + human + beast workers
- Timber tech → steampunk + 魔石 magic
- Water mechanics → 魔石 fuel logistics

### Other Visual References

| Game / Media | What to Borrow |
|---|---|
| **Timberborn** | Mechanical wood-and-stone structures in a natural setting; verticality of terraced platforms |
| **Dishonored** | Whale-oil-punk aesthetic — brass fittings, copper pipes, glowing blue magical light sources |
| **Ghibli (Castle in the Sky / Howl's Moving Castle)** | Impossible mechanical-natural hybrids: castles with roots, gardens on airships, machinery wrapped in vines |
| **Arcanum: Of Steamworks and Magick Obscura** | The core conflict — technology vs magic — expressed visually as coexisting styles |
| **What Remains of Edith Finch** | The cannery sequence: organic rusted machinery overtaken by moss and sea air |

---

## リラ's Influence (Dark Elf Architect)

As the village architect and civil engineer, リラ's personal aesthetic defines everything built in the village:

- **No concrete, no exposed steel.** Structures use living wood, shaped stone, and 魔石-infused crystal as primary materials. Metal is present but always dressed — copper pipes run through carved wooden conduits; steel beams are wrapped in woven root reinforcement.
- **Seirei (spirit) integration.** Spirits are not just decorative — they are active components. A spirit bound into a wall joint strengthens it; a spirit in a gear assembly reduces friction. Seirei glow softly (blue-green), providing ambient lighting.
- **魔石 as crystal, not fuel.** 魔石 visually reads as raw crystal formations — glowing, faceted, embedded in structures like jewels. When used as fuel, the crystal slowly dims and must be replaced. Empty sockets are visible, creating a visual language for "this machine needs fuel."
- **Vertical nature.** Buildings grow upward and outward organically — platforms are terraced, connected by root-bridges and vine-ladders. The village reads like a tree-city, not a grid.

---

## Steampunk-Tech Integration

The industrial elements are present but **subordinate to the natural frame**:

- **Teleporter arrays** are circular stone platforms with crystalline receivers at cardinal points. Copper coils are visible but set into carved stone channels. The energy arc between pads is translucent blue-white (魔石 glow).
- **Magnetic rails** float above rooted guideways — the track structure is grown wood, the magnetic coils are visible copper windings set into the wood. No concrete pylons.
- **Trains** have brass boilers and steel wheels but wooden passenger cars and leaf-spring suspension. Steam vents are filtered through mossy condensers.
- **Golems** — the umbrella for all autonomous constructs — are differentiated by the crafting specialist's signature material: brass/steel clockwork mecha (バニラ), alchemical stone (ニア), living wood (リラ), forged 魔銀 (ゲママ). Their joints and 魔石 cores glow with the same 魔石 blue as the teleporters — visual consistency.
- **Catapults and trebuchets** are timber-framed with iron fittings, looking like oversized medieval siege engines upgraded with steam winches and 魔石 counterweights.

---

## Biome Palette

> This palette is a **visual/art taxonomy** (story-world identity per map zone).
> It is distinct from the **gameplay** [`biome_types`](TDD_Enum-Tables#biome-types)
> enum (`BiomeType` in `crates/sstd-core/src/terrain.rs`, used for terrain rules).
> One art palette may cover several gameplay biomes and vice versa — mapping below.
> Reconciliation: issue #24.

| Art palette | Dominant Colors | Architecture Feel | Gameplay biome(s) (`BiomeType`) |
|---|---|---|---|
| Village hub | Warm wood, moss green, brass, soft blue glow | Cozy, lived-in, organic-mechanical hybrid | `Grassland` |
| Forest path | Deep green, brown, amber 魔石, grey stone | Root tunnels, vine-canopied walkways | `Grassland`, `Cave` |
| Mine / cavern | Dark stone, crystalline blue/purple, dim brass | Rough-hewn, glowing crystal veins, industrial lamps | `Cave`, `Crystal` |
| High peak | Pale stone, silver, thin air, white-blue glow | Exposed, wind-swept, minimal foliage, more brass | `Crystal`, `Volcano` |
| Enemy territory | Desaturated, rusted, dark iron, red/orange glow | Corrupted industry — machinery without nature | `Factory` |

> `Dungeon` and `Volcano` are gameplay biomes with no dedicated art palette yet —
> they draw from Mine/cavern and High peak art respectively until art is authored.

---

## Parallax Background

Gameplay intent for the depth-layered backdrop system (technical spec:
[TDD_Parallax-Background](TDD_Parallax-Background)). Depth-layered, both axes,
**no scanline technique** — holes in the backdrop are alpha cutouts, not
scanline-fake sprites.

- **Motion language:** the world is alive but calm behind the action. Backdrop
  layers move slower than the gameplay tile layer (parallax factors < 1), and the
  deepest layers move the slowest — a gentle 2.5D depth cue.
- **Readability rule:** enemies and towers live in the tile layer (factor 1, sharp
  focus and full contrast). Backdrops sit behind it in muted value/contrast so
  silhouettes never compete with combat reads.
- **Depth per palette:** each palette below is filled across the five-layer stack —
  sky, two cloud bands, hills, near detail — plus a foreground plane that frames the
  action. The mechanical layer list, the per-axis scroll factors and the compositing
  rules are owned by [TDD_Parallax-Background](TDD_Parallax-Background#2-layer-model);
  rendering, camera and data by [TDD_Parallax-Scrolling](TDD_Parallax-Scrolling).
  This table is the *content* of each layer, not the stack's structure.
- **The sun and moon stay put.** A celestial body is infinitely far away, so it never
  scrolls and never repeats, whichever way the camera moves. It is its own layer, not
  part of the sky art.
- **No hard edge.** Looking up or down a two-row map never shows a cut-off or the
  clear colour where a layer's art ends: each layer continues as a flat band of its
  edge colour (sky colour above, ground colour below). The band is flat, so the sky's
  haze texture does stop where the art stops; that soft change is accepted, a hard
  edge or a gap is not.

| Palette | Sky (L0) | Clouds (L1, L2) | Hills (L3) | Near detail (L4) |
|---|---|---|---|---|
| Village hub | Warm dusk gradient, low brass sun | High thin cirrus; low copper cloud banks | Terraced hill silhouettes, far hamlets on the ridge | Moss-green gully foliage, near rooftops, lampposts |
| Forest path | Amber sky, low sun through canopy | High wisps; low green-lit cloud band | Distant canopy ridge, root-tunnel mounds | Foreground shrubs, hanging vines (see-through leaves) |
| Mine / cavern | Faint crystal-blue glow haze | Dust motes; faint crystal shimmer | Dark stone ridges, stalactite teeth | Crystal veins, industrial lamps, scaffolding near camera |
| High peak | Pale sky, thin high cirrus | Thin cold cloud band | Bare rock ridges, distant peaks | Wind-blown snow wisps, near crags |
| Enemy territory | Rusted haze, red glow bleed | Smoke banks, ash streaks | Dark iron silhouettes, broken machinery | Foreground conduits, cable frames |

- **Foreground plane** (drawn in *front* of the tile layer, factor > 1, so it
  out-runs the camera): the nearest framing element per palette — village
  lamp-post arms and market awnings, forest trunks and vine curtains, mine scaffold
  uprights and cable runs, high-peak crags and wind-blown spindrift, enemy conduit
  arches. It is the only backdrop element allowed to overlap gameplay geometry, so it
  must stay sparse and low-contrast at its centre.
- **Holes carry the biome.** A gap in a nearer layer is an authored alpha cutout, not
  a scanline split. The tell per palette: sky through the cloud band over a hill
  notch (forest), furnace glow through a broken iron ridge (enemy territory),
  cavern haze through a stalactite gap (mine).

Vertical parallax (camera bob / sloped seams) uses the same factors scaled per axis —
both axes move, horizontal dominates.

### Art production: self-generated, no external asset packs

Backdrop art is **generated in-repo** by `tools/gen-backdrop`, not sourced from an
asset pack or the official tutorial (the tutorial page ships no assets; the layer
mechanics are its contribution, the art is ours). @me's standing decision,
2026-09-30: SSTD is a deliberate exercise in working with an LLM as the only
co-developer, so external art dependencies and their licence review stay out unless
asked for.

The first generated pass is deliberately **palette-agnostic** — neutral blue-greys
and greys, readable as five depths, proving the mechanism. The palettes in the table
above are then applied by re-tinting those same generated layers, not by redrawing
the stack, so the layer count and factors never diverge from the TDD.

---

## Core Principle

> **Every mechanical element must have a visible natural counterpart, and every natural structure must show some sign of intelligent modification.**

A pipe is never just a pipe — it's a copper tube threaded through a carved wooden conduit. A wall is never just a wall — it's grown roots woven around a crystalline 魔石 core. This visual language communicates the game's central theme: technology and nature are not opposed, they are interdependent.
