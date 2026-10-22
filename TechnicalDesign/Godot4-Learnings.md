# Godot 4 Learnings

> **TL;DR:** Godot 4 behaviours that cost this project real debugging time, each recorded with
> the symptom, the verified cause, and the rule that prevents a repeat. This is a **ledger, not
> a design**: append new entries, do not rewrite old ones. Issue numbers are cited; commit
> hashes never are (see the Documentation Reference Architecture). Part of the engineering
> records, alongside [Engineering-Audit](Engineering-Audit) and
> [TDD_Parallax-Restack-2026-09-30](TDD_Parallax-Restack-2026-09-30).

Every entry below was measured in this repository, not recalled from general Godot knowledge.
Where a claim was proven by a mutation experiment, that is stated, because a claim proven by
mutation is worth more than one inferred from reading the documentation.

---

## 1. Scene tree and layout

### A `Control` under a `Control` needs anchors (#101 B1)

**Symptom.** Adding `BackdropView` to `main.tscn` made the Simulator tab come up blank.

**Cause.** With no anchors a nested `Control` has a `0x0` rect, and a `SubViewportContainer`
then drives its `SubViewport` to `2x2`. Nothing draws, and nothing errors.

**Rule.** Full-rect fill is `anchor_right = 1.0`, `anchor_bottom = 1.0`, with
`grow_horizontal = 2` and `grow_vertical = 2`.

### `layout_mode` is an editor hint and sizes nothing at runtime

Proven by mutation: flipping `layout_mode` back to `2` with the anchors kept still laid out
correctly. `layout_mode = 2` is still the *right* value for a child of a `Container` such as a
`TabContainer`, but it is an editor-semantics question, not a sizing one — do not read a fix
into it.

### A `TabContainer` does not lay out an unselected child

Reading sizes while the tab is hidden always returns `0x0`. This is a **false measurement, not
a defect**: select the tab, then await two process frames before measuring.

Re-confirmed live on 2026-10-18 through the MCP bridge: `get_scene_tree` reported the hidden
`Simulator` tab as size `0x0` while its sibling tabs carried real sizes.

### `main.tscn` embeds the editors inline

The standalone `map_editor.tscn` and `placement_editor.tscn` are **not** what runs at runtime.
`main.tscn` embeds them inline, so editing a standalone scene changes nothing on screen.

---

## 2. Node lifecycle and signals

### You cannot `await` inside a `_notification()` handler

Godot calls the handler and discards the returned coroutine, so code after the `await` never
runs. A quit prompt built that way "returns" but the quit never fires. Use callback-driven
dialogs there: connect the button signals instead of awaiting.

### `SceneTree.auto_accept_quit` defaults to `true`

An awaited handler in `NOTIFICATION_WM_CLOSE_REQUEST` does not block the engine — the app quits
right after the notification fires, while the dialog is still awaiting. Set
`get_tree().auto_accept_quit = false` in `_ready()`, and call `get_tree().quit()` explicitly
from the handler.

### A gdext object made by `ClassDB.instantiate` can leak one instance at exit

Measured 2026-10-18 on `SstdBridge`, issue #107: `ClassDB.instantiate("SstdBridge")` leaves
exactly one leaked ObjectDB instance at process exit. Three ways of holding it were tried —
a bare instantiate-and-drop, a local inside `_init()`, and a member on a `Node` that was
`queue_freed` and given a frame to die — and all three leak. The class is a gdext
`RefCounted` (no `base=` attribute in `#[derive(GodotClass)]`), so the refcount should reach
zero and free it; it does not.

It has no runtime consequence and it is not new: `main.gd` has instantiated the bridge the
same way since the bridge existed. It matters only as a **headless-probe signal you should
not chase** — a `WARNING: 1 ObjectDB instance was leaked at exit` line after a probe that
touched the bridge is this, not a node you forgot to free. To tell the two apart, bisect by
stripping scripts (`node.set_script(null)` before `add_child`) and re-running; the class name
next to `Leaked instance:` is empty for this one, which is itself the tell.

---

## 3. Rendering, and what "verified" can mean

### Headless has no renderer

`--headless` runs `RendererDummy`, so it cannot answer "does it actually draw". Any pixel claim
must be measured on a real window.

### A probe that assigns the value it then asserts proves nothing

The first B1 probe set `backdrop_view.size` by hand before checking `Viewport.size`, so it
passed while the real app was blank. Assert on what **layout** produced, never on what you
wrote.

### A GREEN test can watch a hidden strip

Recorded in [TDD_Parallax-Restack-2026-09-30](TDD_Parallax-Restack-2026-09-30) and
[TDD_Parallax-Scrolling.Verification](TDD_Parallax-Scrolling.Verification): a test passed while
the layer it claimed to verify was not being drawn at all. The standing rule that came out of
it — every test is trusted only after it has been seen to fail under its mutation.

---

## 4. Files, packaging, and the editor's own churn

### `project.godot` drifts on every `--import`

Opening the project in the editor rewrites it. The 4.7 upgrade added an `[animation]` section,
a `[dotnet]` section and the `4.7` feature level, and it drifts again on every subsequent
`--import`. Run `git checkout -- editor/project.godot` after any editor run that opens the
project.

### `class_name` globals need one `--import` pass

After adding a new `class_name` global, run `godot4 --headless --path editor --import` once so
other scripts can resolve the type.

### `ZIPPacker` emits directory entries in 4.7, not in 4.4 (#85)

4.7 writes a `tiles/` directory entry beside the files it packs, so a test that counts entries
matching `begins_with("tiles/")` sees 3 where 4.4 saw 2. The behaviour under test was correct on
both runtimes — this was a test bug surfaced by a toolchain change, not a product regression.

**Rule.** Count *file* entries (skip names ending in `/`), never raw matching entries, and
mutation-verify any such count: a count that cannot distinguish "2 files" from "2 files plus a
directory entry" is not a guard.

### A counting method that lies is worse than no count

The addon's binary/text split was first measured with `grep -q $'\x00'`. Bash strips the NUL
out of the pattern, leaving an **empty pattern that matches every line**, so the test was vacuous
and reported `LICENSE.md` as binary. Count NUL bytes per file instead, and choose a control
large enough that a correct answer is not likely by luck — a 64-byte control came out right about
78% of the time by chance alone.

---

## 5. GDScript discipline

### GDScript has no ahead-of-time compiler

Parse and type errors surface at runtime, when Godot loads the script. Explicit types on every
variable, parameter, return type and `@onready` var move detection from "runtime crash" to
"parser error at load time" — the closest thing this language offers to compile-time checking.

### Indentation is a hard parse error, and it silently invalidates experiments

`entity_editor.gd` uses spaces; `terrain_editor.gd` uses tabs. Injecting a line with the wrong
style is a **parse error, not a behavioural mutation** — which invalidated a whole experiment
during #79 before anyone noticed. Grep a file's real indentation before injecting anything
into it.

### Gate on the exit code, never the printed line (#80)

A passing suite once exited 1 because of an inverted ternary, and it survived review because
failing runs also exit non-zero. The printed `failures=0` line is decoration; the exit code is
the contract.

### Every number crosses JSON as a float, so `u32`/`u64`/`i32` fields reject a whole-number round trip

`JSON.parse_string` stores every number as a float and `JSON.stringify` re-emits it with a
decimal point: `2` comes back as `2.0`, `1592598566` as `1592598566.0`. JSON has no integer
type — `2` and `2.0` are the *same number* — so refusing one of them is a rule the format
cannot express, and a `u32`/`u64`/`i32` serde field will reject a perfectly valid value that
made the trip through GDScript. Measured 2026-10-18 on `stack.json`'s `generator_seed`
(issue #107): `invalid type: floating point 1592598566.0, expected u64`.

The trap is that **a Dictionary-based test cannot see it.** `test_parallax_bridge.gd` passed
for a day because `{"generator_seed": 1}` built in GDScript keeps an INT Variant and never
crosses JSON. Only the on-disk path — parse a file, re-emit, forward — reproduces it. Test
the wire with a real round trip, or a hand-built Dictionary will keep lying to you.

The fix belongs on the Rust side: read an integral JSON number whichever way it was spelled
(widen to `i128`, then narrow and report a fractional or out-of-range value as an error), so
the representation widens while the accepted *value set* does not.

### `String.hex_to_int()` parses until it hits an invalid character

`"#8A98ACGG"` does **not** fail — it returns `0x8A98AC`, silently, and whatever you draw next
uses the wrong colour. A length check does not catch it either: the length is still 9. Guard
the characters explicitly against a hex-digit set before converting. Found 2026-10-18 in
`parallax_draw.gd`'s fill parsing (issue #107), where the bad value drew a band instead of
erroring.

---

## 6. Tooling: the Godot MCP bridge

Status: removed on 2026-10-21. The bridge (`@keeveeg/godot-mcp`) is no longer installed or registered,
and `editor/project.godot` no longer autoloads or enables its plugin (issue #112). The findings below are
kept as the record of how it behaved while it was installed.

Recorded 2026-10-18, when the bridge was first made to work end to end.

### The editor plugin is a websocket *client*

It scans ports 6505-6514 and connects **out**, so the Node MCP server is what hosts the port.
That is the opposite of the usual expectation (that the tool would connect into Godot), and it
is what makes the editor's `[MCP] Connected to ws://localhost:6505` line look surprising.

### `Godot editor is not connected` means the editor process is not running

Verified: the MCP server was alive and answering — it returned that exact error over a working
transport — while `pgrep` showed no editor process at all. It is not a configuration fault and
not a documentation problem; there was simply nothing on the far end of the socket. Check for
the editor process **before** suspecting the tool.

### `execute_editor_script` is the escape hatch

Alongside `add_node`, `create_scene`, `open_scene`, `save_scene` and `get_scene_tree`,
`execute_editor_script({ code })` runs arbitrary GDScript inside the editor. That is why an LLM
can build a scene through this bridge rather than needing one dedicated tool per feature — the
same design that makes the Blender MCP able to model anything.

### Screenshots are not a substitute for pixel probes if the reader cannot view images

`get_editor_screenshot` succeeds and writes a PNG, but a model without image input cannot
inspect it. For pixel gates, read `SubViewport.get_texture().get_image()` instead: it returns
numbers that can be compared. The MCP screenshot remains the right check for a **human** to
eyeball.

### The bridge confirms hidden-node false readings

`get_scene_tree` reports `0x0` for a `TabContainer`'s unselected child (section 1). The bridge
reports what the engine currently believes; it does not lay anything out on demand.

---

## Adding an entry

Append under the matching section, or add a section if none fits. Keep the shape:
**Symptom** / **Cause** / **Rule**. Cite the GitHub issue that tracked it — never a commit hash.
If the finding was proven by a mutation experiment, say so; if it was only observed, say that
instead.
