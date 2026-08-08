# TDD: SpriteSet — Entity Visual Definition

> A SpriteSet wraps Godot's native `SpriteFrames` Resource and adds entity stat/behavior metadata. Like `GodotTileSetGrouping` wraps Godot's `TileSet`, `SpriteSet` wraps `SpriteFrames` — authored in Godot's animation editor, exported as JSON for the Rust runtime.

---

## 1. Concept

A **SpriteSet** is the entity equivalent of a `TileSetGrouping`/`GodotTileSetGrouping`. It defines:

- **Visual** — animation frames authored via Godot's `SpriteFrames` editor (`AnimatedSprite2D` workflow)
- **Stats** — HP, damage, range, element, speed, cooldown, etc.
- **Tags** — categorization for palette filtering

**Native-first principle (same as terrain):** Just as terrain should prefer Godot's native `TileSet` over custom `TileSetGrouping` Resources, entities should prefer Godot's native `SpriteFrames` over hand-authored frame data. The `SpriteSet` Resource wraps `SpriteFrames` — the entity author works in Godot's `AnimatedSprite2D` dock, not in a custom frame editor.

**Key difference from TileSetGrouping:** A SpriteSet does NOT use sub-tile stitching. Each animation frame is a single pre-rendered texture for the entity's full footprint (e.g., a 2×1.5 ballista is one image per frame, not 6 stitched tiles). This is simpler, matches standard 2D game workflows, and avoids per-frame sub-tile layout complexity.

**Relationship to existing entity defs:** SpriteSet subsumes `entity_defs.json`. Instead of maintaining a separate JSON file for entity stats and no visual, the stat fields are `@export` properties on the SpriteSet Resource. The visual comes from the wrapped `SpriteFrames`.

---

## 2. Resource Schema

```gdscript
# res://scripts/resources/sprite_set.gd
class_name SpriteSet extends Resource

# --- Identity ---
@export var key: String                      # "arrow_tower"
@export var display_name: String             # "Arrow Tower"
@export var class_name: String               # "tower", "trap", "structure", "vehicle", etc.
@export var tags: Array[String] = []         # ["tower", "projectile", "stationary"]

# --- Stats (replaces entity_defs.json fields) ---
@export var width_tiles: float = 1.0         # entity footprint width in tiles
@export var height_tiles: float = 1.5        # entity footprint height in tiles (drawn height; default 1.5 — see Scale & Height Reference in GDD_Gameplay.Bots-Drones)
@export var max_hp: int = 500
@export var speed_pps: int = 0
@export var attack_range_tiles: int = 5
@export var attack_power: int = 100
@export var element: String = "physical"
@export var action_cooldown_ticks: int = 60
@export var projectile_type: String = ""
@export var requires_ground: bool = true
@export var requires_ceiling: bool = false

# --- Visual (native Godot SpriteFrames wrapper) ---
@export var sprite_frames: SpriteFrames       # Godot-native animation frames resource
```

### 2.1 SpriteFrames Animation Structure

Godot's `SpriteFrames` organizes animations as named sequences:

```
SpriteFrames
├── animations: Array[SpriteFrameAnimation]
│   ├── [0]: { name: "idle",    speed: 4.0, loop: true,  frames: [...] }
│   ├── [1]: { name: "attack",  speed: 8.0, loop: false, frames: [...] }
│   ├── [2]: { name: "walk",    speed: 6.0, loop: true,  frames: [...] }
│   └── [3]: { name: "die",     speed: 4.0, loop: false, frames: [...] }
```

Each animation frame contains:
- **Texture** — `Texture2D` (atlas sub-region or full image) for the entity's entire footprint at that frame
- **Duration** — seconds (converted to ticks at resolve time: `ticks = ceil(seconds × tick_rate)`)

### 2.2 SpriteSet ↔ SpriteFrames Mapping

| SpriteSet Field | SpriteFrames Equivalent |
|---|---|
| State `"idle"` | `animations[0].name == "idle"` |
| State `"attack"` | `animations[1].name == "attack"` |
| Frame duration | `1 / speed` seconds (derived from animation FPS) |
| Frame texture | Per-frame `SpriteFrame.texture` |
| Loop flag | `animation.loop` |
| Auto-advance | Not in SpriteFrames — defined in SpriteSet's `resolve()` |

---

## 3. Resolved Export Format (Rust)

`SpriteSet.resolve()` converts the Godot-native `SpriteFrames` into a JSON-serializable Dictionary for the Rust engine:

```gdscript
func resolve() -> Dictionary:
    var states: Array[Dictionary] = []
    for i in sprite_frames.get_animation_names():
        var anim_name := sprite_frames.get_animation_names()[i]
        var frames: Array[Dictionary] = []
        var frame_count := sprite_frames.get_frame_count(anim_name)
        for f in frame_count:
            var tex: Texture2D = sprite_frames.get_frame(anim_name, f)
            frames.append({
                "duration_ticks": max(1, ceili(
                    (1.0 / sprite_frames.get_animation_speed(anim_name))
                    * 60.0)),  # tick_rate from GM Config
                "texture_path": tex.resource_path if tex else "",
                "source_rect": {"x": 0, "y": 0, "w": owner.canvas_item.get_rect().size.x, "h": ...},
            })
        states.append({
            "name": anim_name,
            "loop": sprite_frames.get_animation_loop(anim_name),
            "frames": frames,
        })
    return {
        "key": key,
        "display_name": display_name,
        "class": class_name,
        "width_tiles": width_tiles,
        "height_tiles": height_tiles,
        "max_hp": max_hp,
        "speed_pps": speed_pps,
        "attack_range_tiles": attack_range_tiles,
        "attack_power": attack_power,
        "element": element,
        "action_cooldown_ticks": action_cooldown_ticks,
        "projectile_type": projectile_type,
        "requires_ground": requires_ground,
        "requires_ceiling": requires_ceiling,
        "states": states,
        "tags": tags,
    }
```

### Rust Struct

```rust
pub struct SpriteSetDef {
    pub key: String,
    pub display_name: String,
    pub class: String,
    pub width_tiles: f32,
    pub height_tiles: f32,
    pub max_hp: i32,
    pub speed_pps: i32,
    pub attack_range_tiles: i32,
    pub attack_power: i32,
    pub element: String,
    pub action_cooldown_ticks: i32,
    pub projectile_type: String,
    pub requires_ground: bool,
    pub requires_ceiling: bool,
    pub states: Vec<AnimState>,
    pub tags: Vec<String>,
}

pub struct AnimState {
    pub name: String,
    pub r#loop: bool,
    pub frames: Vec<AnimFrame>,
}

pub struct AnimFrame {
    pub duration_ticks: u32,
    pub texture_path: String,
    pub source_rect: Option<SourceRect>,
}
```

---

## 4. Timeline Optimization

When an animation state has exactly **1 frame**, the engine skips frame-advance logic:

```
if state.frames.len() == 1:
    # No animation overhead. Render frame[0] until state changes.
    # No tick counter, no frame-switch check.
```

This covers:
- **Static entities** (walls, traps, most towers) → define one-frame idle state → zero animation CPU cost
- **Animated entities** (walking enemies, spinning turbines) → multi-frame → proportional cost
- **State transitions** (idle → attack → idle) → frame counter resets on state entry

---

## 5. Editor Workflow

### 5.1 Creating a SpriteSet

1. Right-click in Godot FileSystem → New Resource → SpriteSet
2. In the Inspector:
   - Fill in identity (key, display_name, class_name)
   - Fill in stats (HP, damage, range, element, etc.)
   - Assign an existing `SpriteFrames` resource to `sprite_frames`
3. To author the `SpriteFrames`, double-click the resource or create via:
   - New `SpriteFrames` → open `AnimatedSprite2D` dock
   - Add animations: idle, attack, walk, die
   - For each animation, add frames with textures
4. Save to `res://assets/spritesets/{key}.tres`

### 5.2 Palette & Placement (Editor 4)

The Entity Placement Editor loads SpriteSets from `res://assets/spritesets/*.tres`:

```
PlacementEditor
├── LeftPanel
│   ├── TopBar (screen selector)
│   ├── SpriteSetPalette (ItemList)  ← lists .tres from res://assets/spritesets/
│   │   [arrow_tower] 1.0×1.5
│   │   [ballista]    2.0×1.5
│   │   [wall]        1.0×1.0
│   └── BottomBar (save/import/clear + entity info)
└── RightPanel → PlacementGrid
```

Placement flow:
1. Select a SpriteSet from the palette
2. Hover over grid → footprint preview (width_tiles × height_tiles)
3. Left-click → entity instance created with reference to the SpriteSet key
4. Entity renders using the SpriteSet's `sprite_frames` (current state = "idle")

### 5.3 Migration from entity_defs.json

| Current | Future |
|---|---|
| `entity_defs.json` with `Array[EntityDefEditor]` | Per-entity `.tres` files in `res://assets/spritesets/` |
| Stats defined via EntityEditor UI | Stats are `@export` fields on the `SpriteSet` Resource |
| Visual: colored rectangle | Visual: SpriteFrames with per-frame textures |
| Animation: none | Animation: named states via SpriteFrames editor |

**Backward compatibility:** A transitional `SpriteSetFile` loader reads `entity_defs.json` and auto-generates SpriteSet Resources with a single-frame idle state using the entity's color as fallback texture.

---

## 6. Storage & Lifecycle

| Stage | Format | Location | Managed By |
|---|---|---|---|
| **Authoring** | `.tres` (SpriteSet Resource) | `res://assets/spritesets/{key}.tres` | GDScript (FileSystem → New Resource) |
| **Palette loading** | `.tres` → `SpriteSet` | Runtime memory | `placement_editor.gd` |
| **Placement** | Entity instance refs SpriteSet key | `_placed_entities` Array | `placement_editor.gd` |
| **Export** | JSON (`resolve()` output) | `.screen.json` `placed_entities[]` | Rust `ScreenFile` |
| **Runtime** | SQLite + engine state | `.screen.sqlite3` | Rust physics + renderer |

---

## 7. File Format Example

```gdscript
# res://assets/spritesets/arrow_tower.tres
[gd_resource type="Resource" load_steps=3 format=3]

[ext_resource type="Script" path="res://scripts/resources/sprite_set.gd" id="1"]
[ext_resource type="SpriteFrames" path="res://assets/spritesheets/arrow_tower_frames.res" id="2"]

[resource]
script = ExtResource("1")
key = "arrow_tower"
display_name = "Arrow Tower"
class_name = "tower"
width_tiles = 1.0
height_tiles = 1.5
max_hp = 500
speed_pps = 0
attack_range_tiles = 5
attack_power = 100
element = "physical"
action_cooldown_ticks = 60
projectile_type = "arrow"
requires_ground = true
requires_ceiling = false
sprite_frames = ExtResource("2")
tags = ["tower", "projectile"]
```

---

## 8. GodotSpriteSet — Tile-Based SpriteSet (Future)

For entities that NEED sub-tile stitching (e.g., a modular boss built from multiple sprite tiles), a `GodotSpriteSet` wrapper can mirror `GodotTileSetGrouping`:

```gdscript
class_name GodotSpriteSet extends Resource

@export var godot_tileset: TileSet           # native Godot TileSet as animation source
@export var states: Array[AnimState]         # same structure as standalone SpriteSet
@export var stat_block: Dictionary = {}       # HP, damage, etc.

func resolve() -> Dictionary:
    # Reads per-tile regions from the Godot TileSet and produces
    # per-frame tile layouts in the same format as TileSetGrouping.resolve().
    # Each frame has a tiles[] array with source_rect values from TileSet atlas.
```

This is deferred — most entities should use the single-texture-per-frame approach of the primary SpriteSet wrapper. The GodotTileSet-based variant exists for modular entity construction if needed.

---

## 9. Related Pages

- [TDD_Tile-Sub-Tile-Resolution.md](TDD_Tile-Sub-Tile-Resolution.md) — Shared frame concept, terrain ambient animation
- [Sprite Data Structures (TDD_SpriteSet-Data-Structures)](TDD_SpriteSet-Data-Structures) — Why SpriteSet wraps SpriteFrames, no sub-tile stitching rationale, timeline optimization, class diagram
- [TDD_World-Editor.md](TDD_World-Editor.md) — Editor 4 (Entity Placement) uses SpriteSet palette
- [TDD_Entity-Instance-System.md](TDD_Entity-Instance-System.md) — Entity instance schema, modifiers, resolution
- [TDD_Tower-Stats.md](TDD_Tower-Stats.md) — Stat default values
- [TDD_Tiles.md](TDD_Tiles.md) — Tile-affecting entities, `flip_y` for ceiling mount
