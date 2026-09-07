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
- **Depth per palette:** each palette below is a stack of up to 3 layers —
  far (sky/silhouette, factor ~0.1), mid (structures/terrain, ~0.35), near
  (details/foliage, ~0.7).

| Palette | Far (L0) | Mid (L1) | Near (L2) |
|---|---|---|---|
| Village hub | Warm dusk sky, brass silhouettes | Hub rooftops, moss-green gullies | Market stalls, lampposts, watch-post framing |
| Forest path | Amber sky, distant canopy | Root tunnels, vine-canopied walkways | Foreground shrubs, hanging vines (see-through leaves) |
| Mine / cavern | Faint crystal-blue glow haze | Dark stone stalactites, crystal veins | Industrial lamps, scaffolding near camera |
| High peak | Pale sky, thin clouds | Bare rock ridges, distant peaks | Wind-blown snow wisps, near crags |
| Enemy territory | Rusted haze, red glow bleed | Dark iron silhouettes, broken machinery | Foreground conduits, cable frames |

Vertical parallax (camera bob / sloped seams) uses the same factors scaled per axis —
both axes move, horizontal dominates.

---

## Core Principle

> **Every mechanical element must have a visible natural counterpart, and every natural structure must show some sign of intelligent modification.**

A pipe is never just a pipe — it's a copper tube threaded through a carved wooden conduit. A wall is never just a wall — it's grown roots woven around a crystalline 魔石 core. This visual language communicates the game's central theme: technology and nature are not opposed, they are interdependent.
