# TDD: gRPC Editor Control — Screenshot + Tab-Switch

> Tracker: [#64 — feat(editor): gRPC screenshot + tab-switch](https://github.com/HidekiAI/sidescroll-towerdefense/issues/64)
> Status: **implemented and verified end-to-end** (see "Verification performed" below)
> Relates to: [#58 — EditorRemote](https://github.com/HidekiAI/sidescroll-towerdefense/issues/58) (deferred), [#40 — Service Contract](https://github.com/HidekiAI/sidescroll-towerdefense/issues/40), [TDD_gRPC-Architecture](TDD_gRPC-Architecture), [TDD_Service-Contract-And-EditorState](TDD_Service-Contract-And-EditorState)

## Overview

Enable external test runners (gRPC clients, CI scripts, LLM agents) to:
1. **Switch editor tabs** remotely via gRPC
2. **Capture viewport screenshots** as raw PNG bytes via gRPC
3. **Combine both** to auto-screenshot every editor tab in a single test run

This is the first concrete implementation of the EditorRemote concept described in
[TDD_gRPC-Architecture](TDD_gRPC-Architecture) section "EditorRemote" and issue #58.

## Phase 2 — SHIPPED implementation (2026-08-27)

> This section documents the implementation as actually shipped, superseding the
> provisional snippets further down. The plan sections that differ (godot-rust 0.5
> API details such as `Base::to_gd()`, `bind_mut()`, `serve(self, addr)`, a
> `PackedByteArray`-returning `capture_screenshot`, `Arc<RwLock<ConfigStore>>`) are
> retained as historical plan but were NOT how it shipped.

### Crate: `crates/sstd-grpc`

- `Cargo.toml`: deps `tonic 0.12`, `prost 0.13`, `tokio 1` (`rt-multi-thread`,
  `sync`, `macros`). Build-deps `tonic-build 0.12`, `prost-build 0.13`,
  `protobuf-src 2.1.1`.
- **Vendored protoc**: this host has no system `protoc`, so `build.rs` builds
  protoc from vendored source via `protobuf-src::protoc()` and sets the `PROTOC`
  env var for `tonic-build`/`prost-build`. `prost-build` has no `vendored` cargo
  feature in 0.13 — the `protobuf-src` approach is the correct one.
- `build.rs`: `tonic_build::configure().build_server(true).build_client(true)`
  (client is built so integration tests can drive the server over the wire).
- `src/lib.rs`:
  - `pub mod editor { tonic::include_proto!("sstd.editor") }`
  - `pub enum EditorCommand { SwitchTab { tab_name: String, reply: oneshot::Sender<Result<SwitchTabResult, String>> }, CaptureScreenshot { reply: oneshot::Sender<Result<ScreenshotResult, String>> } }`
  - `SwitchTabResult { ok, tab_index, error }`, `ScreenshotResult { png_data, width, height }` (NO `error` field — errors are the `Err(String)` of the `Result`).
  - `pub const TAB_NAMES: [&str; 5]` and `pub fn resolve_tab_index(&str) -> Option<i32>` (mirrors `main.gd.TAB_NAMES`; order = tab index).
  - `EditorServer` (implements the generated `EditorService` trait): each handler
    pushes the command to the mpsc and `await`s the oneshot reply, mapping channel
    close to `Status::unavailable` and `Err(String)` to `Status::internal`.
  - `pub fn spawn_server(addr: SocketAddr) -> Result<mpsc::Receiver<EditorCommand>, Box<dyn Error+Send+Sync>>`:
    builds a fresh multi-thread tokio runtime on a dedicated
    `std::thread` named `sstd-grpc-server`, binds tonic there, and returns the
    command receiver for the Godot main thread to drain.
  - Tests: 4 unit (`resolve_tab_index`, response conversion x2, channel round
    trip) + 2 full-wire e2e in `tests/grpc_e2e.rs` (spawn server, simulate the
    main-thread drain, drive with a real tonic client over the socket, with a
    connect-retry loop to tolerate the async bind). `tonic::transport::Channel`
    client against a reserved free port.

### Bridge: `crates/sstd-editor-bridge/src/lib.rs`

New fields on `SstdBridge`:
```rust
#[derive(GodotClass)]
#[class(init, base=Node)]
struct SstdBridge {
    base: Base<Node>,
    config_store: Option<ConfigStore>,
    grpc_tx: Option<mpsc::Sender<EditorCommand>>,   // set by start_grpc_server (server owns a clone)
    grpc_rx: Option<mpsc::Receiver<EditorCommand>>, // drained by poll_grpc_commands
    tab_container: Option<Gd<TabContainer>>,        // set by set_tab_container
}
```
Note: no `Arc<RwLock<ConfigStore>>` — the existing `Option<ConfigStore>` is kept
as-is. New deps added: `sstd-grpc` (path), `tokio 1` (`sync`), `base64 0.22`.

Five `#[func]` methods (signatures as actually shipped):
| Method | Resignature (shipped) | Notes |
|--------|-----------|-------|
| `set_tab_container` | `(&mut self, tab_container: Gd<TabContainer>)` | Stores node; logs `tab_container registered` |
| `switch_tab` | `(&mut self, tab_name: GString) -> GString` | delegates to `switch_tab_impl` |
| `capture_screenshot` | `(&mut self) -> GString` (JSON+base64) | delegates to `capture_screenshot_impl` |
| `start_grpc_server` | `(&mut self, port: i32) -> GString` | calls `spawn_server`, stores receiver |
| `poll_grpc_commands` | `(&mut self) -> i32` | drains channel, returns count handled |

**godot-rust 0.5 gotchas recorded (do not re-spike):**
- `Base<Node>` does NOT implement `Deref` and has no public `to_gd()`/`get_viewport()`
  method. Reaching Godot base-class API from a class method is done through a held
  `Gd` handle (here `tab_container`). So `capture_screenshot_impl` walks from
  `self.tab_container` -> `get_viewport()` -> `get_texture()`.
- `Viewport::get_texture()` returns `Gd<ViewportTexture>`; to reach
  `Texture2D::get_image()` you must `t.upcast::<Texture2D>()` first.
- `Image::save_png_to_buffer()` returns `PackedByteArray` (NOT `Option`); check
  `.is_empty()` for failure.
- `#[func]` methods that mutate state take `&mut self` (allowed by godot-rust).
- `poll_grpc_commands` must take each `EditorCommand` OUT of the receiver before
  calling `&mut self` impls (`try_recv` returns an owned value; the borrow of
  `self.grpc_rx` must end first), otherwise the borrow checker rejects a second
  mutable borrow of `*self`.

`capture_screenshot_impl` returns `Result<ScreenshotResult, String>` and fails
with an explicit error when headless/Dummy (viewport texture null) or when the
tab_container was never registered.

### `main.gd` wiring (shipped)

```gdscript
const GRPC_ENABLED := true
const GRPC_PORT := 50051

# called at end of _ready()
func _start_grpc_server_if_enabled() -> void:
    if not GRPC_ENABLED: return
    if not _bridge or not _bridge.has_method("set_tab_container"): return
    _bridge.set_tab_container(tabs)
    if _bridge.has_method("start_grpc_server"):
        var res: Variant = _bridge.start_grpc_server(GRPC_PORT)
        print("[grpc] start_grpc_server(", GRPC_PORT, ") -> ", res)

func _process(_delta: float) -> void:
    if _bridge and _bridge.has_method("poll_grpc_commands"):
        var handled: int = _bridge.poll_grpc_commands()
        if handled > 0:
            print("[grpc] handled ", handled, " command(s) this frame")
```

### Verification performed (2026-08-27)

- `cargo test --workspace`: 128 pass (102 core + 20 bridge + 4 sstd-grpc unit +
  2 sstd-grpc e2e).
- Headless smoke: `godot4 --headless --path editor --quit-after 120` -> bridge
  logs `[sstd-bridge] grpc: tab_container registered` and
  `start_grpc_server(50051) -> {"ok": true, "port": 50051}`, exit 0.
- **Live end-to-end (display active, #64 closed):** editor launched on
  `DISPLAY=:0`; server confirmed listening on `127.0.0.1:50051`. Drove all 5 tabs
  over the wire via `cargo run -p sstd-grpc --example grpc_smoke [port] [tab]`
  (tonic client). Every `SwitchTab` returned `ok=true` (indices 0-4) and every
  `CaptureScreenshot` a valid non-empty PNG at 1152x648 (tile 46KB, entity 51KB,
  map 575KB, placement 762KB, simulator 11KB); the tabs visibly switched in the
  live editor (`tab_changed` fired per switch).
- Display prerequisite: live capture needs a real display. From a locked/sleeping
  X session Godot reports `X11 Display is not available`; Xvfb crashes on this
  host (NVIDIA libdrm/EGL path); headless/Dummy renders a null viewport texture.
  Wake the desktop before running the live smoke test.
- Tab switching works in any display mode; `CaptureScreenshot` needs a real
  display.


---

## Phase 1: Headless All-Tab Capture (no gRPC)

Immediate value: a headless Godot script that captures screenshots of all 5 editor
tabs without any gRPC infrastructure.

### Script: `editor/capture_all_tabs.gd`

```gdscript
extends SceneTree

const OUT_DIR := "res://captures"
const FRAMES_PER_TAB := 2

func _initialize() -> void:
    _run.call_deferred()

func _run() -> void:
    var main_tscn: PackedScene = load("res://scenes/main.tscn")
    var main: Node = main_tscn.instantiate()
    root.add_child(main)
    var tabs: TabContainer = main.get_node("TabContainer")
    var tab_names: Array[String] = main.TAB_NAMES

    DirAccess.make_dir_recursive_absolute(OUT_DIR)
    var saved: int = 0
    for i in tabs.get_child_count():
        tabs.current_tab = i
        for _f in FRAMES_PER_TAB:
            await self.process_frame
        var img: Image = root.get_texture().get_image()
        var tab_name: String = tab_names[i] if i < tab_names.size() else tabs.get_child(i).name
        var path: String = "%s/%s.png" % [OUT_DIR, String(tab_name).to_lower()]
        img.save_png(path)
        print("[capture] saved %s (tab %d)" % [path, i])
        saved += 1

    print("[capture] done, %d tabs captured to %s" % [saved, OUT_DIR])
    quit()
```

### Usage

```bash
godot4 --path editor --script res://capture_all_tabs.gd
```

**Important:** pixel capture requires a real display server. `--headless` uses the
Dummy rendering server whose viewport texture is null (`get_viewport().get_texture()`
returns null, `save_png` fails). Run against a live X display (`DISPLAY=:0`) or a
headless GL-capable server. Xvfb is NOT viable on hosts whose Xvfb build crashes on
the NVIDIA libdrm/EGL init path (`munmap_chunk(): invalid pointer` in `drmFreeDevice`).

Output: `captures/{tile,entity,map,placement,simulator}.png`

### Limitations

- No gRPC — runs as a one-shot headless script
- No interactive control — captures all tabs in fixed order
- No world/screen loading — captures the default boot state
- Useful for CI snapshot tests, not for interactive remote control

---

## Phase 2: gRPC EditorService RPCs

### Architecture

```
┌─────────────────────────────────────────────────────────┐
│  External Client (Python/curl/agent)                    │
│    HTTP/2 gRPC (localhost:50051)                        │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│  tonic Server (tokio bg thread)                         │
│    EditorService: SwitchTab / CaptureScreenshot         │
│    Holds: mpsc::Sender<EditorCommand>                   │
└──────────────────────┬──────────────────────────────────┘
                       │ mpsc channel
┌──────────────────────▼──────────────────────────────────┐
│  SstdBridge (GDExtension, Godot main thread)            │
│    _process() drains mpsc, executes commands            │
│    Sends results back via oneshot channels              │
│    Holds: Gd<TabContainer> (set during init)            │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│  Godot Viewport / TabContainer                          │
│    tabs.current_tab = N                                 │
│    get_viewport().get_texture().get_image()             │
└─────────────────────────────────────────────────────────┘
```

### Why gRPC over HTTP/2?

Godot's `HTTPClient` is HTTP/1.1 and cannot speak gRPC (HTTP/2). The gRPC server
must live in Rust (tonic on tokio), communicating with Godot's main thread via
channels. This is the same pattern described in
[TDD_gRPC-Architecture](TDD_gRPC-Architecture) section "EditorRemote".

### Channel Bridge Pattern

```
tonic (bg thread) ──[mpsc]──> SstdBridge._process() ──[oneshot]──> tonic response
```

1. External client sends gRPC request
2. tonic handler pushes `EditorCommand` into mpsc channel
3. tonic handler awaits oneshot receiver
4. Godot `_process()` drains mpsc, executes command on main thread
5. Result sent back via oneshot
6. tonic handler returns gRPC response

This ensures all Godot API calls (tab switching, viewport capture) happen on the
main thread — Godot is not thread-safe.

---

## Proto Contract

File: `crates/sstd-grpc/proto/editor.proto`

```protobuf
syntax = "proto3";
package sstd.editor;

message SwitchTabRequest {
  string tab_name = 1;  // "tile", "entity", "map", "placement", "simulator"
}

message SwitchTabResponse {
  bool ok = 1;
  int32 tab_index = 2;  // resolved tab index (0-4)
  string error = 3;     // error message if ok=false
}

message CaptureScreenshotRequest {}

message CaptureScreenshotResponse {
  bytes png_data = 1;   // raw PNG-encoded viewport screenshot
  int32 width = 2;      // viewport width in pixels
  int32 height = 3;     // viewport height in pixels
}

service EditorService {
  rpc SwitchTab(SwitchTabRequest) returns (SwitchTabResponse);
  rpc CaptureScreenshot(CaptureScreenshotRequest) returns (CaptureScreenshotResponse);
}
```

### Tab Name Mapping

| Name | Index | Scene Child | Script |
|------|-------|-------------|--------|
| `tile` | 0 | `TerrainEditor` | `terrain_editor.gd` |
| `entity` | 1 | `EntityEditor` | `entity_editor.gd` |
| `map` | 2 | `MapEditor` | `map_editor.gd` |
| `placement` | 3 | `PlacementEditor` | `placement_editor.gd` |
| `simulator` | 4 | `Simulator` | `simulator.gd` |

Constants already defined in `main.gd` lines 30-35:
```gdscript
const TAB_NAMES: Array[String] = ["tile", "entity", "map", "placement", "simulator"]
const TAB_LABELS: Array[String] = ["Tile Types", "Entity Types", "Map Editor", "Placement Editor", "Simulator"]
```

---

## New Rust Crate: `sstd-grpc`

### Dependencies

```toml
[package]
name = "sstd-grpc"
version = "0.1.0"
edition = "2021"

[dependencies]
tonic = "0.12"
prost = "0.13"
tokio = { version = "1", features = ["rt-multi-thread", "sync"] }
tokio-stream = "0.1"

[build-dependencies]
tonic-build = "0.12"
```

### Command Enum

```rust
pub enum EditorCommand {
    SwitchTab {
        tab_name: String,
        reply: tokio::sync::oneshot::Sender<Result<SwitchTabResult, String>>,
    },
    CaptureScreenshot {
        reply: tokio::sync::oneshot::Sender<Result<ScreenshotResult, String>>,
    },
}

pub struct SwitchTabResult {
    pub ok: bool,
    pub tab_index: i32,
    pub error: String,
}

pub struct ScreenshotResult {
    pub png_data: Vec<u8>,
    pub width: i32,
    pub height: i32,
}
```

### Server

```rust
pub struct EditorServer {
    cmd_tx: tokio::sync::mpsc::Sender<EditorCommand>,
}

impl EditorServer {
    pub fn new(cmd_tx: tokio::sync::mpsc::Sender<EditorCommand>) -> Self { ... }
    pub async fn serve(self, addr: SocketAddr) -> Result<(), tonic::transport::Error> { ... }
}
```

---

## Extended `SstdBridge` Methods

File: `crates/sstd-editor-bridge/src/lib.rs`

### New `#[func]` Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `set_tab_container` | `(tab_container: Gd<Node>) -> GString` | Stores TabContainer reference for tab switching |
| `switch_tab` | `(tab_name: GString) -> GString` | Looks up index in TAB_NAMES, sets `tabs.current_tab`, returns `{ok, tab_index}` |
| `capture_screenshot` | `() -> PackedByteArray` | Gets viewport texture, encodes PNG, returns raw bytes |
| `start_grpc_server` | `(port: i32) -> GString` | Spawns tonic server on tokio bg thread, stores mpsc sender |
| `poll_grpc_commands` | `() -> GString` | Drains mpsc channel, executes commands, sends results back via oneshot |

### Field Additions to `SstdBridge`

```rust
#[godot_data(class_name = SstdBridge, base = Node)]
pub struct SstdBridge {
    base: Base<Node>,
    // existing fields...
    config_store: Option<Arc<RwLock<ConfigStore>>>,

    // new fields for gRPC
    tab_container: Option<Gd<TabContainer>>,
    grpc_cmd_rx: Option<mpsc::Receiver<EditorCommand>>,
    grpc_cmd_tx: Option<mpsc::Sender<EditorCommand>>,
}
```

### `switch_tab` Implementation

```rust
#[func]
fn switch_tab(&self, tab_name: GString) -> GString {
    let name = tab_name.to_string();
    let tab_names = ["tile", "entity", "map", "placement", "simulator"];

    match tab_names.iter().position(|&n| n == name.as_str()) {
        Some(idx) => {
            // TabContainer access happens on Godot main thread (safe)
            if let Some(ref tabs) = self.tab_container {
                tabs.bind_mut().set("current_tab", idx.to_variant());
            }
            serde_json::json!({"ok": true, "tab_index": idx as i32}).to_string()
        }
        None => serde_json::json!({
            "ok": false,
            "error": format!("Unknown tab: '{}'. Valid: {:?}", name, tab_names)
        }).to_string(),
    }
}
```

### `capture_screenshot` Implementation

```rust
#[func]
fn capture_screenshot(&self) -> PackedByteArray {
    // Access viewport from main thread (safe)
    let viewport = self.base().get_viewport().expect("No viewport");
    let texture = viewport.get_texture();
    let img = texture.get_image();
    let png_bytes = img.save_png_to_buffer();
    PackedByteArray::from(png_bytes.to_vec())
}
```

### `poll_grpc_commands` Implementation

```rust
#[func]
fn poll_grpc_commands(&self) {
    // Drain all pending commands from the mpsc channel
    // Execute each on the Godot main thread
    // Send results back via oneshot channels
}
```

Called from `main.gd` in `_process(delta)`:
```gdscript
func _process(delta: float) -> void:
    if _bridge and _bridge.has_method("poll_grpc_commands"):
        _bridge.poll_grpc_commands()
```

---

## `main.gd` Changes

### In `_ready()` after `_load_bridge()`:

```gdscript
# Store TabContainer reference in bridge for gRPC tab switching
_bridge.set_tab_container(tabs)

# Start gRPC server on background thread
var grpc_result: String = _bridge.start_grpc_server(50051)
var grpc_data: Dictionary = JSON.parse_string(grpc_result)
if grpc_data.get("ok", false):
    print("Editor gRPC server started on port 50051")
else:
    push_warning("Editor gRPC server failed: " + grpc_data.get("error", "unknown"))
```

### New `_process()` method:

```gdscript
func _process(_delta: float) -> void:
    if _bridge and _bridge.has_method("poll_grpc_commands"):
        _bridge.poll_grpc_commands()
```

---

## Thread Safety Model

| Thread | Holds | Access |
|--------|-------|--------|
| Godot main thread | Scene tree, viewport, TabContainer | All Godot API calls |
| tokio runtime thread | tonic server, mpsc sender | gRPC request handling |
| Channel boundary | `mpsc::Sender` (tokio), `mpsc::Receiver` (Godot) | Command passing |

**Invariant**: All Godot API calls (`tabs.current_tab`, `get_viewport()`, etc.)
execute on the Godot main thread inside `poll_grpc_commands()`. The tonic server
never touches Godot objects directly.

## GDScript/Rust call wrapper rule

Where GDScript editor code is expected to call Rust (direct GDExtension bridge method,
or a future gRPC/service hop through a bridge/client), the call MUST be placed behind a
stable GDScript wrapper/proxy function. Do not spread raw `has_method`/`call`/JSON
transport code across feature logic.

* If the Rust side is not implemented yet, keep the wrapper and implement the function
  body in GDScript as a stub/proxy with the intended contract.
* When the Rust side is implemented, replace only the wrapper body to delegate to Rust.
  Call sites and tests should remain unchanged.

---

## Implementation Steps

| Step | What | Est. |
|------|------|------|
| 1 | Create `editor/capture_all_tabs.gd` | 15 min |
| 2 | Test headless capture: `godot4 --headless --path editor --script res://capture_all_tabs.gd` | 5 min |
| 3 | Create `crates/sstd-grpc/` crate (Cargo.toml, proto, build.rs, lib.rs) | 30 min |
| 4 | Add `sstd-grpc` to workspace `Cargo.toml` | 2 min |
| 5 | Add `sstd-grpc` + `tokio` deps to `sstd-editor-bridge/Cargo.toml` | 2 min |
| 6 | Extend `SstdBridge` with `set_tab_container`, `switch_tab`, `capture_screenshot` | 30 min |
| 7 | Extend `SstdBridge` with `start_grpc_server`, `poll_grpc_commands` | 45 min |
| 8 | Wire up `main.gd` (`set_tab_container`, `start_grpc_server`, `poll_grpc_commands`) | 15 min |
| 9 | Build and test: `cargo build -p sstd-editor-bridge` | 10 min |
| 10 | Headless Godot smoke test: `godot4 --headless --path editor --quit-after 120` | 5 min |
| 11 | Manual gRPC test with `grpcurl` or Python client | 15 min |
| 12 | Commit and push | 5 min |

**Total estimate**: ~2.5 hours

---

## Testing Strategy

### Phase 1 Test

```bash
# Headless capture of all tabs
godot4 --headless --path editor --script res://capture_all_tabs.gd
# Verify: captures/ directory contains 5 PNG files
ls captures/
```

### Phase 2 Test

```bash
# 1. Start editor with gRPC server
godot4 --path editor &
sleep 3  # wait for _ready()

# 2. Test tab switching via gRPC
grpcurl -plaintext -d '{"tab_name":"simulator"}' localhost:50051 sstd.editor.EditorService/SwitchTab

# 3. Test screenshot capture via gRPC
grpcurl -plaintext -out /tmp/screenshot.bin localhost:50051 sstd.editor.EditorService/CaptureScreenshot

# 4. Verify screenshot is valid PNG
file /tmp/screenshot.bin  # should say "PNG image data"
```

### CI Integration

```bash
# Full test: screenshot every tab
for tab in tile entity map placement simulator; do
    grpcurl -plaintext -d "{\"tab_name\":\"$tab\"}" localhost:50051 sstd.editor.EditorService/SwitchTab
    grpcurl -plaintext -out "captures/${tab}.bin" localhost:50051 sstd.editor.EditorService/CaptureScreenshot
done
```

---

## Future Extensions

- **`ListTabs` RPC**: returns available tab names and current active tab
- **`SetWorld` RPC**: load a world .zip before taking screenshots (for state-specific captures)
- **`CaptureRegion` RPC**: capture a sub-region of the viewport (for tile-level screenshots)
- **WebSocket transport**: for browser-based editors or streaming screenshot feeds
- **Batch `CaptureAllTabs` RPC**: single call returns all 5 screenshots (avoids round-trip overhead)

---

## Open Questions

1. **Viewport size**: Should the gRPC server force a specific viewport size before capture, or capture whatever the current window size is? For CI, fixed size is more reproducible.
2. **Frame timing**: How many frames to wait after tab switch before capture? Current script uses 2 frames. Should this be configurable via the gRPC request?
3. **Screenshot format**: PNG is default. Should JPEG be an option for smaller payloads?
