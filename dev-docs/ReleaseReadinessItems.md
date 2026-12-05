# Release Readiness Items

Recorded: 2026-12-05. Status: resolved 2026-12-06 (all 113 items closed; release candidates not yet cut). This is the item list from a release code
review of `pyrolyze`, `pyrolyze-qt6`, `pyrolyze-tk`, `grip-py`
(`grip-core-py`), `grip-pyrolyze` and the demo (`grip-py-demo`, with a look at
`grip-pyrolyze-examples`). Paths are relative to the workspace root.

**Verdict: not ready for 0.1.0 final.** Every test suite is green, but the
review lists 78 defects the suites do not cover: 72 reproduced by script (40 of
those run a second time) and 6 confirmed by reading. There are also 25 cruft
items and 10 release-hygiene items. The Python 3.15 import-hook fix
(`pyrolyze` `bb62cf1`) was handled separately and is not reviewed here.

## How to read this

Each item has an ID to cite in commits and plans. Tick its box in the
[item index](#item-index) when it lands.

| Field | Meaning |
| --- | --- |
| **Blocker** | Wrong behaviour a first user will plausibly hit, or a published API that does not work. |
| **Should fix** | A real defect with a narrower trigger, or one that is cheap to fix before the API freezes. |
| **Minor** | Low impact; fix opportunistically. |
| **Decision** | Deliberate behaviour that needs an owner decision before 0.1.0. |
| **Re-run** | Reproduced by a script, and the reproduction was run a second time by the lead reviewer. |
| **Scripted** | Reproduced by a script once; not run a second time. |
| **Read** | Confirmed by reading the code only. |
| **Plausible** | Reasoned from the code; not reproduced. |

Line numbers refer to these commits:

| Repository | Commit |
| --- | --- |
| `pyrolyze` | `bb62cf1` |
| `pyrolyze-qt6` | `acc5e9f` |
| `pyrolyze-tk` | `e66d770` |
| `grip-py` | `23fdf3d` |
| `grip-pyrolyze` | `665af71` |
| `grip-py-demo` | `c09a126` |
| `grip-pyrolyze-examples` | `55b74f0` |
| `yidl-lifecycle` | `e247dc9` |

The reproduction scripts were kept outside the workspace and are not durable.
The snippets below are enough to rebuild them. Where a snippet says "harness",
it means the harness at the top of that section.

## Summary

| Area | Blocker | Should fix | Minor | Decision |
| --- | --- | --- | --- | --- |
| [pyrolyze runtime](#pyrolyze-runtime) (`RT`) | 5 | 9 | 3 | 1 |
| [pyrolyze compiler and import hook](#pyrolyze-compiler-and-import-hook) (`CMP`) | 3 | 10 | 1 | 0 |
| [pyrolyze mount engine](#pyrolyze-mount-engine) (`ENG`) | 3 | 4 | 3 | 0 |
| [pyrolyze-qt6](#pyrolyze-qt6) (`QT`) | 4 | 1 | 1 | 0 |
| [pyrolyze-tk](#pyrolyze-tk) (`TK`) | 1 | 2 | 0 | 0 |
| [grip-core-py](#grip-core-py) (`GRIP`) | 4 | 8 | 3 | 0 |
| [grip-pyrolyze](#grip-pyrolyze) (`GP`) | 3 | 4 | 0 | 0 |
| [Demo](#demo) (`DEMO`) | 0 | 5 | 0 | 0 |
| [Cruft to remove](#cruft-to-remove) (`CRUFT`) | 25 items | | | |
| [Release hygiene](#release-hygiene) (`REL`) | 10 items | | | |
| **Total (113 items)** | **23** | **43** | **11** | **1** |

Suggested order: the `RT`, `CMP` and `ENG` blockers first, because the backend
and bridge packages inherit them; then `GRIP-1`..`GRIP-4`; then
`RT-6` with `GP-1`..`GP-3`; then the backend catalogs (`QT-1`, `QT-2`, `TK-1`);
then cruft and hygiene. `CRUFT-12` (forwarding modules) must not be done before
`ENG-5`. `CRUFT-1` is self-contained and already tested, so it can go first if
a quick win is wanted.

## Item index

**pyrolyze runtime**

- [x] `RT-1` (Blocker) — One exception during a flush permanently stops flush posting
- [x] `RT-2` (Blocker) — A setter called after its component unmounted makes the next flush raise
- [x] `RT-3` (Blocker) — An off-thread store notification can leave a boundary queued with no flush posted
- [x] `RT-4` (Decision) — One raising effect disables the root for good
- [x] `RT-5` (Blocker) — A state write during an open render pass is stored but never rendered
- [x] `RT-6` (Blocker) — Runtime-context injection ignores the exported alias `PlainCallRuntimeContext`
- [x] `RT-7` (Should fix) — User values whose `==` is not a bool crash every dirty check
- [x] `RT-8` (Should fix) — "No deps" means different things for `use_effect` and `use_memo`
- [x] `RT-9` (Should fix) — One leaf `set_state` costs O(whole app)
- [x] `RT-10` (Should fix) — `_queued_invalidations` grows by one entry per state update and is never read
- [x] `RT-11` (Should fix) — A `@pyrolyze` container helper that owns a slot cannot be used twice in one component
- [x] `RT-12` (Should fix) — Public `RenderContext.walk_context_graph()` always raises
- [x] `RT-13` (Should fix) — There is no root teardown; cleanups of a mounted tree run only on garbage collection
- [x] `RT-14` (Should fix) — Hooks cannot be composed in a custom hook; `use_unmount` runs the first render's closure
- [x] `RT-15` (Should fix) — The `pyrolyze` stub gives one misleading error for three different mistakes
- [x] `RT-16` (Minor) — Two small error-handling faults
- [x] `RT-17` (Minor) — The V1 reconciler leaks bindings when a reconcile fails midway
- [x] `RT-18` (Minor) — Undocumented behaviour switch and rollout vocabulary in user-facing errors

**pyrolyze compiler and import hook**

- [x] `CMP-1` (Blocker) — Dirty tracking follows only single-name assignments in the same block, so the UI goes stale
- [x] `CMP-2` (Blocker) — A bare `return` in a component is silently deleted
- [x] `CMP-3` (Blocker) — Half the compiler's diagnostics are swallowed and become `Exception: pyrolyze compiler failed`
- [x] `CMP-4` (Should fix) — The import hook compiles `ast.unparse` text, so line numbers are wrong in every marked module
- [x] `CMP-5` (Should fix) — Lowering depends on the runtime state of imported modules, but the cache key does not
- [x] `CMP-6` (Should fix) — Component calls are recognised only for bare names from the same module or an absolute `from` import
- [x] `CMP-7` (Should fix) — Hash-based, sourceless or zipped bytecode bypasses the transform
- [x] `CMP-8` (Should fix) — Positional-only parameters produce a wrong private signature
- [x] `CMP-9` (Should fix) — Generated names collide with class scope and with user variables
- [x] `CMP-10` (Should fix) — The detector rejects valid code by attribute name and inside nested plain functions
- [x] `CMP-11` (Should fix) — Marked modules silently get `from __future__ import annotations`
- [x] `CMP-12` (Should fix) — Cache writes are not robust
- [x] `CMP-13` (Should fix) — Installing pyrolyze changes every pytest run and every import in the environment
- [x] `CMP-14` (Minor) — Kernel selection falls back to the newest kernel

**pyrolyze mount engine**

- [x] `ENG-1` (Blocker) — Per-child mount options collapse onto the first sibling, and option changes are never applied
- [x] `ENG-2` (Blocker) — Children that swap or shift between keyed single-child mounts (grid cells) vanish
- [x] `ENG-3` (Blocker) — In-place replacement disposes too early, orphans the old subtree, and leaves stale state
- [x] `ENG-4` (Should fix) — An omitted keyed mount parameter is filled with its signature placeholder and passed to the toolkit
- [x] `ENG-5` (Should fix) — The generator's `load_learnings` imports through the legacy path and swallows every failure
- [x] `ENG-6` (Should fix) — A successful catalog promotion leaves a backup that breaks the next build and the next promotion
- [x] `ENG-7` (Should fix) — Value props drift from app state; Qt programmatic sets re-enter handlers
- [x] `ENG-8` (Minor) — Mount ops are resolved by trial and error, and by silently dropping ops
- [x] `ENG-9` (Minor) — `from pyrolyze.unified import *` needs all three backends
- [x] `ENG-10` (Minor) — A user-doc example and a helper script no longer match the catalog

**pyrolyze-qt6**

- [x] `QT-1` (Blocker) — Most keyword params advertised by the generated `CQ*` functions are rejected at mount
- [x] `QT-2` (Blocker) — Only 4 of 105 kinds can deliver an event
- [x] `QT-3` (Blocker) — Non-`QWidget` mountables are never disposed
- [x] `QT-4` (Blocker) — Any remount inside a grid or form layout crashes the render
- [x] `QT-5` (Should fix) — Several `QtUx` controls do not work
- [x] `QT-6` (Minor) — Small faults in `legacy_host.py`

**pyrolyze-tk**

- [x] `TK-1` (Blocker) — 65 of 105 catalog kinds are `tkinter.tix`, removed in Python 3.13
- [x] `TK-2` (Should fix) — Several `TkUx` controls do not work
- [x] `TK-3` (Should fix) — `NativeTkinterHost` renders into whichever Tk root was created first

**grip-core-py**

- [x] `GRIP-1` (Blocker) — Taps are never told a destination left
- [x] `GRIP-2` (Blocker) — `TapMatcher` deadlocks the calling thread
- [x] `GRIP-3` (Blocker) — `AsyncTap` only works if the caller is inside a running asyncio loop
- [x] `GRIP-4` (Blocker) — A retained drip is permanently dead after its subscriber count hits zero
- [x] `GRIP-5` (Should fix) — `AsyncStreamMultiTap` calls `loop.create_task` from a foreign thread
- [x] `GRIP-6` (Should fix) — `AsyncTap` treats a cancelled fetch as a success; `retry()` during a fetch does nothing
- [x] `GRIP-7` (Should fix) — Reading a second grip from the same context re-runs `produce()`
- [x] `GRIP-8` (Should fix) — A consumer that loses its provider keeps the old value
- [x] `GRIP-9` (Should fix) — Graph nodes of collected contexts are never reaped
- [x] `GRIP-10` (Should fix) — Taps hold destination contexts strongly, so read-only consumers are never released
- [x] `GRIP-11` (Should fix) — `BaseTap` loses a parameter value delivered while it binds its subscriptions
- [x] `GRIP-12` (Should fix) — The shared loop thread reports ready before the loop runs
- [x] `GRIP-13` (Minor) — Errors vanish
- [x] `GRIP-14` (Minor) — A second context with the same id silently detaches the first
- [x] `GRIP-15` (Minor) — Test runs end with pending-task warnings

**grip-pyrolyze**

- [x] `GP-1` (Blocker) — The ambient-context hooks always raise inside a component
- [x] `GP-2` (Blocker) — `push_grip_context` cannot work even with `GP-1` fixed
- [x] `GP-3` (Blocker) — `import grip_pyrolyze` fails in a fresh interpreter
- [x] `GP-4` (Should fix) — The session cannot be installed through public API, and importing has side effects
- [x] `GP-5` (Should fix) — Names and signatures that will be hard to change after 0.1.0
- [x] `GP-6` (Should fix) — README and guide describe behaviour the code does not have
- [x] `GP-7` (Should fix) — Packaging details to settle before final

**Demo**

- [x] `DEMO-1` (Should fix) — One failed fetch blanks the weather for 30 minutes
- [x] `DEMO-2` (Should fix) — The network stub fixture misses the pyrolyze demo
- [x] `DEMO-3` (Should fix) — The lock and the README do not match the project
- [x] `DEMO-4` (Should fix) — The test suite is flaky
- [x] `DEMO-5` (Should fix) — Both demos fail under asyncio debug mode

**Cruft to remove**

- [x] `CRUFT-1` — The legacy in-tree lifecycle modules
- [x] `CRUFT-2` — The rollout ladder is still the production class hierarchy
- [x] `CRUFT-3` — Old code paths that only tests can reach
- [x] `CRUFT-4` — Facade and state-manager split residue
- [x] `CRUFT-5` — The switchable-surface shim and its markers
- [x] `CRUFT-6` — Individually dead symbols in the transactional layer
- [x] `CRUFT-7` — A second, test-only slot-call engine ships in the runtime and is exported
- [x] `CRUFT-8` — Two copies of the V1 reconciler
- [x] `CRUFT-9` — `runtime/drip.py` is an unannounced copy of grip-core's `Drip`
- [x] `CRUFT-10` — Far more is exported than is supported, including aliases that are dead on arrival
- [x] `CRUFT-11` — Overlapping entry points and unreachable compiler code
- [x] `CRUFT-12` — 38 forwarding modules plus `_compat.py`
- [x] `CRUFT-13` — Test scaffolding ships in the wheel, including a second top-level package
- [x] `CRUFT-14` — `pyrolyze.backends.common` (`CoreUiLibrary`) is dead and was scheduled for deletion
- [x] `CRUFT-15` — A second, older engine and a never-imported source mirror
- [x] `CRUFT-16` — Unreferenced engine methods and spec fields that nothing reads
- [x] `CRUFT-17` — Core's custom build backend and packaging rules are vestigial after the split
- [x] `CRUFT-18` — Duplicated examples and tracked files in an ignored directory
- [x] `CRUFT-19` — Developer docs still describe the staged rollout as current
- [x] `CRUFT-20` — The wheels ship generator data and a stale generated catalog
- [x] `CRUFT-21` — `legacy_host.py` is the frozen v1 semantic host and should not ship as public API
- [x] `CRUFT-22` — `pyrolyze_tools/` is triplicated
- [x] `CRUFT-23` — Unused code and over-wide exports
- [x] `CRUFT-24` — Copied modules and dead code in `grip-py-demo`
- [x] `CRUFT-25` — `grip-pyrolyze-examples` is superseded, and harmful if published

**Release hygiene**

- [x] `REL-1` — The pyrolyze README is the PyPI page and is stale
- [x] `REL-2` — pyrolyze user docs lag the code
- [x] `REL-3` — pyrolyze metadata and dependency pins
- [x] `REL-4` — pyrolyze-qt6 and pyrolyze-tk README and metadata
- [x] `REL-5` — grip-core-py packaging and README
- [x] `REL-6` — No wheel ships `py.typed`
- [x] `REL-7` — The release gates do not test what the metadata promises
- [x] `REL-8` — Tests read files outside `tests/`, and the sdist ships tests it cannot run
- [x] `REL-9` — Leftover names from renames
- [x] `REL-10` — Attribution trailers in published history (decided D22: published history left unchanged)

## pyrolyze runtime

Harness used by the `RT` snippets (Python 3.14, authored source compiled with
`load_transformed_namespace`, a list standing in for the event loop):

```python
from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.runtime import RenderContext, dirtyof

def start(src, **g):
    g.update(SETTERS={}, SEEN=[]); posted = []
    ns = load_transformed_namespace(src, module_name=f"scratch.m{len(src)}", globals_dict=g)
    ctx = RenderContext(); ctx.set_flush_poster(posted.append)
    ctx.mount(lambda: ns["panel"]._pyrolyze_meta._func(ctx, dirtyof()))
    def pump():
        while posted:
            try: posted.pop(0)()
            except Exception as e: print("[event loop] flush raised:", type(e).__name__, e)
    return g, ctx, pump
```

### RT-1 — One exception during a flush permanently stops flush posting

- **Severity:** Blocker. **Evidence:** Re-run (found independently by two reviewers).
- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py:194-223`, `:324-333`, `:342`, `:373`.
- **Problem:** `run_pending_invalidations` re-posts pending work only on the
  success path (`:215-216`). If `_run_boundary()` raises, the popped boundary
  is dropped and anything still queued keeps `was_pending` true for every later
  `queue_invalidation_from`, so `_post_flush_if_needed` returns early for good.
  One component raising once while a sibling is also dirty freezes the UI.
- **Reproduction:**
  ```python
  SRC = '''
  from pyrolyze.api import pyrolyze, use_state
  @pyrolyze
  def flaky():
      mode, set_mode = use_state("ok"); SETTERS["flaky"] = set_mode
      if mode == "boom": raise ValueError("bug in one component body")
  @pyrolyze
  def sibling():
      n, set_n = use_state(0); SETTERS["sibling"] = set_n; SEEN.append(("sibling", n))
  @pyrolyze
  def panel():
      flaky(); sibling()
  '''
  g, ctx, pump = start(SRC); g["SEEN"].clear()
  g["SETTERS"]["flaky"]("boom"); g["SETTERS"]["sibling"](100); pump()
  # then three more sibling updates, counting the flushes each one posts
  ```
  ```
  [event loop] flush raised: ValueError bug in one component body
  flushes posted for the next three sibling updates: [0, 0, 0] | sibling renders: []
  ```
  Without the same-tick sibling update the result is `[1, 1, 1]`.
- **Second trigger:** a mount-time effect that calls a setter and then pumps the
  event loop (modal dialog, `processEvents`). The nested flush is rejected with
  `RuntimeError: field-only render completion is in progress` and the boundary
  is dropped.
- **Note:** `pyrolyze/dev-docs/PytoLifecyleIntegAdoptionAudit.md:584-586` records
  the failure-path repost policy as "unchanged", so this is known but unfixed.
- **Fix direction:** make the flush loop exception-safe: keep or re-queue the
  failed boundary and re-post in `finally` whenever work remains and nothing is
  posted or running.

### RT-2 — A setter called after its component unmounted makes the next flush raise

- **Severity:** Blocker. **Evidence:** Re-run (found independently by two reviewers).
- **Where:** `pyrolyze/src/pyrolyze/runtime/slot_expr.py:264-271` (entered from
  `pyrolyze/src/pyrolyze/hooks.py:28-34`);
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py:89-97`, `:152-153`, `:336-373`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/component_render.py:87-99`.
- **Problem:** retirement removes the child root from the scheduler, but
  `queue_invalidation_from` has no liveness check and re-queues the retired
  boundary. Store notifications and async-effect completions check `is_closed`;
  `use_state` setters do not. A timer or worker result arriving after unmount
  raises `RuntimeError: owned render is not the component's installed child`
  into the event loop, and with any sibling update in the same tick it triggers
  `RT-1`.
- **Reproduction:** `panel` renders `child("a")` under `if show:` plus
  `child("b")`. Hide `a`, then call `a`'s setter and `b`'s setter and pump.
  ```
  [event loop] flush raised: RuntimeError owned render is not the component's installed child
  sibling(1) -> flushes posted: 0
  sibling(2) -> flushes posted: 0
  ```
- **Fix direction:** make the setter and `_mark_binding_dirty` a no-op for a
  retired call site, and drop invalidations whose boundary is no longer its
  owner slot's installed child.

### RT-3 — An off-thread store notification can leave a boundary queued with no flush posted

- **Severity:** Blocker. **Evidence:** Re-run (wedged 5 of 5 runs after 12 to 38 bursts).
- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py:328`, `:342`, `:370`, `:373`;
  `grip-pyrolyze/src/grip_pyrolyze/core.py:222-233`;
  `grip-pyrolyze/docs/UserGuide.md:137-141`.
- **Problem:** `queue_invalidation_from` is unsynchronised. It reads
  `was_pending`, queues the boundary, then skips posting when `was_pending` was
  true. The grip bridge subscribes with `drip.subscribe_priority`, so the
  listener runs on whichever thread publishes. If the UI thread finishes a
  flush between the read and the queueing, a boundary stays queued with nothing
  posted, and every later invalidation sees `was_pending=True`. The guide's
  advice to marshal only the flush is not enough.
- **Reproduction:** a worker thread calls `atom.set()` 200 times back to back
  while the main thread pumps posted flushes.
  ```
  burst 15: UI shows 2994, drip holds 3000, flushes pending: 0
  after another atom.set on the UI thread: UI shows 2994, flushes pending: 0
  ```
  State at the wedge: `_flush_posted=False _flush_running=False queue=1`. It
  needs a publisher that holds the GIL across the window, so it is rare in the
  demo.
- **Fix direction:** make the enqueue-and-post decision atomic under a lock, or
  have the bridge hand listener calls to the UI thread through a poster
  supplied with the session. State the threading contract in the user docs.

### RT-4 — One raising effect disables the root for good

- **Severity:** Decision (blocker if kept undocumented). **Evidence:** Re-run.
- **Where:** `_cleanup_failure` is set at
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/field_only_render.py:81`, `:167-170`, `:324`;
  `effect_render.py:112`; `effect_expr_render.py:74`; `subscription_render.py:61-63`;
  `subscription_binding.py:73-78`, `:91-97`; `completion_render.py:74`;
  `component_render.py:99`; `override_render.py:96`, `:105`; `slot_expr_render.py:193`
  (all in the same directory). It is read once in `_start` and never cleared.
- **Problem:** after any exception from an effect setup or cleanup, a store
  `subscribe`/unsubscribe, or a post-commit callback, every later render raises
  a bare `RuntimeError("render completion is not ready for reuse")` with no
  `__cause__`. Fields are published and consistent, yet the app is dead until a
  new `RenderContext` is built. The latch also trips on an attempt that rolled
  back cleanly, for example a store whose `subscribe()` forgets to return the
  unsubscribe callable.
- **Reproduction:**
  ```python
  @pyrolyze
  def panel(log, box):
      count, set_count = use_state(0); box["set"] = set_count
      def effect():
          if count == 1: raise ValueError("transient failure in effect setup")
          return lambda: None
      use_effect(effect, deps=[count])
      call_native(UIElement)(kind="text", props={"value": count})
  # driver: for step in (1, 2, 3): box["set"](step); ctx.run_pending_invalidations()
  ```
  ```
  flush 1: raised ValueError: transient failure in effect setup [{'value': 1}]
  flush 2: raised RuntimeError: render completion is not ready for reuse [{'value': 1}]
  flush 3: raised RuntimeError: render completion is not ready for reuse [{'value': 1}]
  ```
- **Note:** this is deliberate "quarantine" policy
  (`pyrolyze/dev-docs/PytoLifecyleIntegEffects.md` section 5), pinned by
  `pyrolyze/tests/test_runtime_context_state_lcm_effects.py:50-52`. Nothing in
  `pyrolyze/docs/user/Hooks_And_State.md` mentions it.
- **Fix direction:** latch only when publication is uncertain
  (`published is None`). For known-published or known-rolled-back outcomes,
  report the error and stay reusable. Chain the original exception. If the
  policy stays, document it and scope it to the failing component.

### RT-5 — A state write during an open render pass is stored but never rendered

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/runtime/slot_expr.py:252-271`
  (`_current_context`, `_set_persisted_invoke_dirty`, `_mark_binding_dirty`).
- **Problem:** once the expression's own `evaluate()` has returned,
  `_pass_is_active()` is false, so the dirty mark goes to
  `get_current(slot_id)`. That is `None` on mount, or the committed context
  about to be replaced, and the staged context commits as `NOT_SET`. The value
  lands in slot locals but the `use_state` call site is not re-invoked. A later
  `set_x(same_value)` is a no-op because `resolved != current` is false. This
  covers a worker thread calling a setter while the UI thread is mid-pass, a
  child calling a parent callback during render, and state set during render.
- **Reproduction:**
  ```python
  @pyrolyze
  def panel():
      count, set_count = use_state(0); other, set_other = use_state("x")
      SETTERS["count"] = set_count; SETTERS["other"] = set_other; SEEN.append(count)
      if count == 0 and not FLAGS: FLAGS.append(1); set_count(5)
  ```
  ```
  rendered values after mount+flush: [0, 0]
  value actually stored in slot: [5]
  after set_count(5):             [0, 0]
  after unrelated rerender:       [0, 0, 0]
  after set_count(c+1):           [0, 0, 0, 6]
  ```
  Patching `_current_context` in memory to use `get_visible` gives `[0, 5]`.
- **Fix direction:** mark the visible (staged) call-site context when the
  enclosing transaction is open.

### RT-6 — Runtime-context injection ignores the exported alias `PlainCallRuntimeContext`

- **Severity:** Blocker (it breaks `grip-pyrolyze`, see `GP-1`). **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/runtime/slot_call_core.py:62-68`; alias at
  `pyrolyze/src/pyrolyze/runtime/context.py:14-15`.
- **Problem:** `runtime_context_param_name` matches a parameter annotation by
  identity or by the literal name `"SlotRuntimeContext"`. Under
  `from __future__ import annotations` the alias is the string
  `"PlainCallRuntimeContext"`, so nothing is injected. The alias is the only
  hook-context name in `pyrolyze/docs/reference/Public_API_Surface.md:100`, it
  is in `runtime.__all__`, and it is what `grip-pyrolyze` uses.
- **Reproduction:** two helpers identical except for the annotation:
  ```
  my_hook_real OK [2]
  my_hook_alias FAILED: RuntimeError my_hook_alias: no runtime context injected
  ```
- **Fix direction:** resolve annotations the way the compiler does
  (`get_type_hints`, compare the class), or drop the alias before 0.1.0 and
  rename in `grip-pyrolyze`.

### RT-7 — User values whose `==` is not a bool crash every dirty check

- **Severity:** Should fix. **Evidence:** Scripted (stand-in class with elementwise `__eq__` and raising `__bool__`).
- **Where:** `pyrolyze/src/pyrolyze/hooks.py:31`, `:71-74`;
  `pyrolyze/src/pyrolyze/runtime/slot_call_core.py:146-147`, `:181`;
  `pyrolyze/src/pyrolyze/runtime/slot_expr.py:144`, `:678`;
  `pyrolyze/src/pyrolyze/runtime/ui_nodes.py:444`, `:804`;
  `pyrolyze/src/pyrolyze/runtime/mount_reconciler.py:395`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/component_call_slot_context.py:233`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/effect_binding.py:76`.
- **Problem:** every dirty check takes the truth value of `a != b`.
  `set_data(np.array(...))` raises `ValueError` in the setter, and arrays as
  initial state, memo or effect deps, or component props crash on the first
  update. `slot_expr.py:678` computes a `result_dirty` that nothing reads, yet
  it can raise.
- **Fix direction:** one shared equality helper (identity first, then a guarded
  `bool(a == b)`, treating failure as "changed") at every site.

### RT-8 — "No deps" means different things for `use_effect` and `use_memo`

- **Severity:** Should fix before the signatures freeze. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/hooks.py:45-49`, `:77-88`;
  `pyrolyze/src/pyrolyze/runtime/slot_call_core.py:135-148`.
- **Problem:** the hook call is itself memoised on argument equality. A
  deps-less `use_effect(named_function)` runs once; `use_effect(lambda: ...)`
  runs every render. `use_memo(factory)` defaults to `deps=()` and is never
  recomputed.
- **Reproduction:** three renders of `use_effect(log_render)`,
  `use_effect(lambda: ...)` and `doubled = use_memo(lambda: tick * 2)`:
  ```
  renders (tick, use_memo(lambda: tick*2)): [(0, 0), (1, 0), (2, 0)]
  effect runs: {'named-function effect': 1, 'lambda effect': 3}
  ```
- **Fix direction:** always re-invoke call sites whose request has
  `deps=None`, and pick one default for both hooks (or make `deps` required on
  `use_memo`).

### RT-9 — One leaf `set_state` costs O(whole app)

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** each stacked `_complete` layer re-walks the whole graph from the
  scheduler root: `callback_render.py:108-115`; `subscription_render.py:124-139`;
  `effect_render.py:73-96`; `mount_render.py:106-107`; `slot_expr_render.py:152-162`;
  `effect_expr_render.py:41`, `:56`, `:66`; `component_render.py:35-56`, `:84-86`;
  `override_render.py:34-43`, `:56`; `completion_render.py:62-64`, `:89`
  (all under `pyrolyze/src/pyrolyze/runtime/context_state_lcm/`).
- **Problem:** about 16 full graph traversals per completion, whichever
  boundary rendered.
- **Reproduction:** N keyed `row` components, each with `use_state`; update one
  row and flush.
  ```
  components=  250: one leaf set_state+flush =    9.00 ms; graph states visited per flush = 16534
  components= 1000: one leaf set_state+flush =   37.52 ms; graph states visited per flush = 66034
  components= 4000: one leaf set_state+flush =  169.00 ms; graph states visited per flush = 264034
  ```
- **Secondary terms:** list-membership bookkeeping at `field_only_render.py:241`
  and a dict copy per registration at `render_context.py:110` and
  `context_base.py:206`, `:338`.
- **Fix direction:** collapse the layers into one completion that computes
  known and candidate sets once, ideally scoped to the touched render roots.
  `CRUFT-2` does this.

### RT-10 — `_queued_invalidations` grows by one entry per state update and is never read

- **Severity:** Should fix (leak). **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py:68`, `:371-372`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/_support.py:170-200`.
- **Problem:** the list is write-only. Its dedupe never matches on the compiled
  path because each invalidation builds a fresh `_SlotExprHostSlotProxy`, and
  each proxy pins its `_parent_state_mgr`, so retired loop-item slots stay
  alive.
- **Reproduction:**
  ```
  after  2000 set_state+flush on ONE state slot: len(root._queued_invalidations) = 2000
  entry types: Counter({'_SlotExprHostSlotProxy': 2000})
  ```
- **Fix direction:** delete the field and both lines. The only other reference
  is one assertion at
  `pyrolyze/tests/test_runtime_context_state_lcm_completion_render.py:83`.

### RT-11 — A `@pyrolyze` container helper that owns a slot cannot be used twice in one component

- **Severity:** Should fix (pre-dates the refactor). **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/context_base.py:280-296`, `:325-329`.
- **Problem:** helpers run on the container slot, whose `runtime_key_path()` is
  the slot's own key path (`()` outside loops). Inner slot ids from two call
  sites collide in the enclosing render context's registry.
- **Reproduction:**
  ```python
  @pyrolyze
  def card(title):
      opened, set_opened = use_state(True)
      call_native(UIElement)(kind="card", props={"title": title, "open": opened})
  @pyrolyze
  def panel():
      with card("a"): text(0)
      with card("b"): text(1)
  ```
  ```
  1 call site(s): ok -> [('a', [0])]
  2 call site(s): SlotOwnershipError: slot SlotId(... slot_index=1, key_path=(), line_no=11 ...) is owned by ContainerSlotContext, not ContainerSlotContext
  ```
- **Fix direction:** prefix slot ids resolved inside a container helper with
  the container slot's identity, or give the helper its own registry scope.

### RT-12 — Public `RenderContext.walk_context_graph()` always raises

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py:290-296`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/_support.py:55-60`;
  `pyrolyze/src/pyrolyze/runtime/context_lifecycle.py:420-421`.
- **Problem:** `REFRACTOR_RUNTIME.walk_context_graph` is read but never
  assigned. The call raises `RuntimeError: context graph walker is not
  configured`. The working API is the module function
  `pyrolyze.visitor.walk_context_graph`.
- **Fix direction:** delete the method and `_RefactorRuntimeRegistry`, or
  delegate to the visitor function.

### RT-13 — There is no root teardown; cleanups of a mounted tree run only on garbage collection

- **Severity:** Should fix (API gap). **Evidence:** Scripted (found independently by two reviewers).
- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/resource_ownership.py:23-40`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py:298-299`.
- **Problem:** explicit-refcount resources hang off a `__del__`-based
  `_ResourceOwner` inside a cyclic context graph. `RenderContext` has no
  `unmount`/`close`, and `close_app_contexts()` runs no cleanups. Conditional
  and keyed removal clean up promptly; only the root case is affected.
  ```
  after close_app_contexts(): ['effect setup'] ['sub']
  after del ctx + gc.collect(): ['effect setup', 'effect cleanup', 'use_unmount ran'] ['sub', 'unsub']
  ```
- **Fix direction:** add an explicit `RenderContext.unmount()` that stages
  retirement of the whole graph through the normal completion path.

### RT-14 — Hooks cannot be composed in a custom hook; `use_unmount` runs the first render's closure

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/hooks.py:23-24`, `:61` (fixed slot-local
  keys `"use_state.value"`, `"use_state.setter"`, `"use_memo.entry"`); `:104-114`.
- **Problem:** a helper that calls `use_state` twice with a forwarded
  `__pyrolyze_ctx` (the pattern `grip-pyrolyze` uses) gets one shared state.
  `use_unmount(lambda: LOG.append("saving " + text))` after two edits logs
  `saving draft-0`, and there is no `use_ref` to work around it.
  ```
  custom hook with two forwarded use_state calls: [(0, 0)] same setter: True
  after set_hi(50): [(0, 0), (50, 50)]
  ```
- **Fix direction:** key locals per hook invocation within the slot (a
  counter), and have `use_unmount` call the latest callback.

### RT-15 — The `pyrolyze` stub gives one misleading error for three different mistakes

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/api.py:290-291`;
  `pyrolyze/src/pyrolyze/hooks.py:77-114`.
- **Problem:** the stub raises a bare `Exception("pyrolyze compiler failed")`
  although the compiler never ran. It fires for `python app.py`, for
  `python -c "import app"` when nothing imported `pyrolyze` first, and for a
  module that uses `@pyrolyze` without the `#@pyrolyze` marker. The README
  minimal example hits it. Separately, `use_effect`, `use_mount` and
  `use_unmount` outside a slot silently return a `UseEffectRequest`, while
  `use_state` and `use_memo` raise.
- **Fix direction:** raise a named error stating the cause, and make the effect
  hooks raise without a context. See also `CMP-3`.

### RT-16 — Two small error-handling faults

- **Severity:** Minor. **Evidence:** Scripted.
- **Where and problem:**
  - `pyrolyze/src/pyrolyze/runtime/trace.py:85-97`, `:116`:
    `PYROLYZE_TRACE=1 python -c "import pyrolyze.runtime"` exits with
    `ValueError: '1' is not a valid TraceChannel`. `configure_trace_from_env({})`
    reads `os.environ` because of `env or os.environ` (`:90`). The default sink
    logs at INFO, so env-enabled tracing prints nothing without logging
    configuration.
  - `pyrolyze/src/pyrolyze/runtime/app_context.py:57-65`: `close_all` sets
    `_closed` first and stops at the first raising closer, so the remaining
    closers never run and a second call is a no-op.
- **Fix direction:** ignore or warn on unknown channels and use `env is None`;
  run every closer, collect errors, raise at the end.

### RT-17 — The V1 reconciler leaks bindings when a reconcile fails midway

- **Severity:** Minor. **Evidence:** Scripted (fake backend whose `create_binding` fails for one spec).
- **Where:** `pyrolyze/src/pyrolyze/runtime/ui_nodes.py:643-687` and
  `pyrolyze/src/pyrolyze/runtime/mount_reconciler.py:187-237`, both outside the `try`.
  ```
  after two successful retries -> parent children: [1, 3, 4] | live bindings: [1, 3, 3, 4] (4 live for 3 specs)
  ```
- **Fix direction:** dispose nodes created in the pre-commit loop when it
  raises. Do it once, after `CRUFT-8` removes the duplicate.

### RT-18 — Undocumented behaviour switch and rollout vocabulary in user-facing errors

- **Severity:** Minor. **Evidence:** Read.
- **Where and problem:**
  - `PYROLYZE_ENV == "prod"` at
    `pyrolyze/src/pyrolyze/runtime/context_state_lcm/context_base.py:677` and
    `event_handler_slot_context.py:88` silently changes behaviour: elsewhere an
    inactive event handler raises `RuntimeError("event handler is inactive")`
    and a non-`UIElement` native result raises `TypeError`. The match is exact,
    unlike `pyrolyze/src/pyrolyze/compiler/facade.py:155`. It is not in `docs/`.
  - Rollout names in messages users can hit: "not admitted by SC2"
    (`field_only_render.py:97-156`, `context_base.py:332`), "field-only render
    completion is in progress" (`field_only_render.py:166`, `:193`, `:251`),
    "field-only activation requires an exact scheduler root" (`:56`, raised for
    any subclass of the public `RenderContext`), "container proof"
    (`container_render.py:134`), "mount proof" (`mount_render.py:33`).
  - Stale stage docstrings: `subscription_expr_render.py:1` and
    `slot_expr_render.py:1-6` say effects and mounts "stay excluded".
- **Fix direction:** document or remove the env switch, and reword messages and
  docstrings to describe current behaviour.

## pyrolyze compiler and import hook

Harness used by the `CMP` runtime snippets (Python 3.14):

```python
from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.runtime.context import RenderContext, dirtyof
PRE = '''from pyrolyze.api import UIElement, call_native, pyrolyze, keyed, pyrolyze_slotted
@pyrolyze
def label(text):
    call_native(UIElement)(kind="label", props={"text": text})
'''
ns = load_transformed_namespace(PRE + BODY, module_name="m")
render = ns["comp"]._pyrolyze_meta._func      # render(ctx, dirtyof(...), *args)
# "ui" below = label texts found in ctx.committed_ui()
```

### CMP-1 — Dirty tracking follows only single-name assignments in the same block, so the UI goes stale

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py:676-684`
  (`_lower_if`), `:1142-1176` (`_lower_assign`), `:673`, `:707-709`,
  `:1951-1964`, `:2084-2094`.
- **Problem:** `_lower_if` lowers each branch against a copy of `dirty_by_name`
  and discards the copy, so a name assigned in a branch is unknown afterwards.
  Unknown names are treated as never dirty, and several binding forms are never
  recorded. `pyrolyze/dev-docs/ASTFixesForCallingSlots.md:1593` states the
  intent: "dirt follows value-binding semantics".
- **Reproduction:**
  ```python
  @pyrolyze
  def child(first, last, formal):
      if formal:
          text = "Dr. " + last
      else:
          text = first
      label(text)
  @pyrolyze
  def comp(first, last, formal):
      child(first, last, formal)
  # render 1: ("Ada","Lovelace",False)  render 2: first="Grace" dirty  render 3: formal=True dirty
  ```
  ```
  pass1 ui: ['Ada']   pass2 ui: ['Ada']   pass3 ui: ['Ada']
  # control, text = "Dr. " + last if formal else first:
  pass1 ui: ['Ada']   pass2 ui: ['Grace'] pass3 ui: ['Dr. Lovelace']
  ```
  The emitted code records the dirt inside the branches and then throws it away:
  ```python
  if formal:
      text = 'Dr. ' + last
      __pyr_dm.bind.text = __pyr_dm.bind.last
  else:
      text = first
      __pyr_dm.bind.text = __pyr_dm.bind.first
  if __pyr_ctx.slot_needs_execution(__pyr_slot_1):
      __pyr_ctx.component_call(__pyr_slot_1, label, text, dirty_state=__pyr_dirtyof(text=False))
  ```
- **Also stale on rerender:**

  | Form | Example |
  | --- | --- |
  | Augmented assignment | `total = 0; total += a` |
  | Tuple unpacking | `x, y = pair` |
  | Multi-target assignment | `x = y = a` |
  | Walrus | `if (w := a + 1):` |
  | `with ... as` | `with nullcontext(a) as v:` |
  | Nested def closure | `def fmt(): return f"v={a}"` then `label(fmt())` |
  | Varargs child | `child(*parts)` and `child(**kw)` |

  Event handlers defined as nested `def`s are passed with `dirty=False` for the
  same reason.
- **Fix direction:** merge branch dirty maps after `if`, record every binding
  form, and treat unknown locals as dirty (`__pyr_dm.bind.<name>` already
  defaults to `True` at runtime).

### CMP-2 — A bare `return` in a component is silently deleted

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py:637-638`.
- **Problem:** a value-less `return` is dropped anywhere in the body, so code
  after an early-return guard always runs. `return None` is kept and does exit
  early, so the two spellings behave differently.
- **Reproduction:**
  ```python
  @pyrolyze
  def comp(user):
      if user is None:
          label("anonymous")
          return
      label(user.upper())
  # render 1: "bob" -> ui ['BOB'];  render 2: None ->
  ```
  ```
  File "scratch.early_return", line 14, in __pyr_comp
  AttributeError: 'NoneType' object has no attribute 'upper'
  ```
- **Fix direction:** drop only a trailing bare `return`; lower or reject the others.

### CMP-3 — Half the compiler's diagnostics are swallowed and become `Exception: pyrolyze compiler failed`

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/compiler/facade.py:134-138`, `:323-324`;
  `pyrolyze/src/pyrolyze/import_hook.py:101-102`;
  `pyrolyze/src/pyrolyze/compiler/diagnostics.py:20`.
- **Problem:** `compile_source` drops every error whose code starts with
  `PYR-E-PHASE` or equals `PYR-E-ASYNC-UNSUPPORTED` (18 of about 37 raise
  sites). The hook then compiles the untransformed source and the `@pyrolyze`
  stub raises at the first decorator in the file, far from the offending line.
  Errors that are not swallowed carry no file or line in their message.
- **Reproduction:** a marked module where a valid component is on line 5 and an
  `async def` component is on line 11; `import pyrolyze, mod_async`:
  ```
  File ".../mod_async.py", line 5, in <module>
    @pyrolyze
  File ".../src/pyrolyze/api.py", line 291, in pyrolyze
    raise Exception("pyrolyze compiler failed")
  ```
- **Same result for:** `try`, `while`, `match`, `for…else`, `with lock:`,
  `with suppress(X):`, a nested `@pyrolyze`, a component under a module-level
  `if` (never detected, `detect.py:360-376`), and a marker on line 3 after a
  shebang and a coding line. `PYROLYZE_ENABLE_RAW_FALLBACK=1`
  (`facade.py:115-131`) turns a precise error into this same exception and can
  never produce a working module. `pyrolyze/TODOS.md` tracks the missing
  lowerings but not the lost diagnostics.
- **Fix direction:** remove the swallow and the raw fallback, and put
  `path:line: code` into `PyRolyzeCompileError.__str__`.

### CMP-4 — The import hook compiles `ast.unparse` text, so line numbers are wrong in every marked module

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/import_hook.py:101-103`;
  `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/emit.py:15-16`.
- **Problem:** line 103 compiles the artifact's unparsed text under the
  authored filename. Comments, blank lines and the injected scaffold shift
  every line, including plain functions. `load_transformed_namespace` compiles
  the AST and gets lines right. `debug.register_linecache_source`
  (`pyrolyze/src/pyrolyze/compiler/debug.py:93-97`) is never called.
  ```
  File ".../mod_lines.py", line 23, in plain
    def plain():
  ValueError: boom at authored line 24
  File ".../mod_lines.py", line 16, in __pyr_comp
  RuntimeError: boom at authored line 20
  ```
  Debugger breakpoints, coverage and `inspect.getsource` are off the same way.
- **Fix direction:** compile the lowered AST, which already carries copied
  locations, instead of its unparsed text.

### CMP-5 — Lowering depends on the runtime state of imported modules, but the cache key does not

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py:2477-2485`;
  `pyrolyze/src/pyrolyze/import_hook.py:63-74`, `:176-185`;
  `pyrolyze/src/pyrolyze/importer.py:13-21`;
  `pyrolyze/src/pyrolyze/compiler/kernel_loader.py:127-138`.
- **Problem:** the compiler imports every module named in a top-level
  `from X import …` and classifies names by `_pyrolyze_meta`, signatures and
  annotations. The pyc and artifact keys cover only the module's own source and
  mtime plus a hash of `compiler/**.py`. A module stays lowered against its
  dependencies as they were when first compiled.
  ```
  --- run 1 (badge is a plain function)        render OK; LOG = [('plain badge', 'hi')]
  --- run 2 (badge is now a @pyrolyze component; screen.py untouched)
                                               render FAILED: CallFromNonPyrolyzeContext badge
  --- run 3 (same sources, screen pyc deleted) render OK; LOG = [('component badge', 'hi')]
  ```
  The same applies after upgrading a backend package whose component
  signatures changed. The fingerprint also excludes `pyrolyze/import_hook.py`,
  so fixing `CMP-4` or `CMP-11` there will not invalidate users' existing pycs.
  A failed compile-time import is swallowed (`:2484`) and surfaces as an
  unrelated error.
- **Fix direction:** fold a digest of the facts read from each imported symbol,
  or the dependency files' mtimes, into the key; add `import_hook.py` and the
  package version to the fingerprint.

### CMP-6 — Component calls are recognised only for bare names from the same module or an absolute `from` import

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py:2478-2481`
  (skips `level != 0`), `:309-314` (dotted names excluded), `:2718-2723`.
- **Problem:** any other spelling is copied as a plain call and raises at
  render time, including method components, which the compiler supports
  defining and has goldens for.
  ```
  from app.widgets import badge              render OK
  from .widgets import badge                 render FAILED: CallFromNonPyrolyzeContext: badge
  import app.widgets as widgets; widgets.badge(text)   render FAILED
  from app import widgets                    render FAILED
  self.row(text)  inside class V             CallFromNonPyrolyzeContext V.row
  V.row(text)     (staticmethod)             CallFromNonPyrolyzeContext V.row
  ```
- **Fix direction:** resolve relative imports with
  `importlib.util.resolve_name`, and handle `Import` plus attribute and
  `self.`/`Class.` call targets, or emit a compile error.

### CMP-7 — Hash-based, sourceless or zipped bytecode bypasses the transform

- **Severity:** Should fix. **Evidence:** Scripted (hash-based pyc); Read (zip, sourceless).
- **Where:** `pyrolyze/src/pyrolyze/import_hook.py:63-74`, `:119`, `:60-61`, `:246`.
- **Problem:** invalidation is done with a fake mtime in `path_stats`, but
  `SourceLoader.get_code` validates hash-based pycs by source hash and never
  consults it. A pyc from `compileall` under `SOURCE_DATE_EPOCH`, or with
  `--invalidation-mode *-hash`, is accepted and the untransformed bytecode
  runs. This hits reproducible builds and distro, Nix or Docker packaging of
  the backend wheels, which ship `#@pyrolyze` sources.
  ```
  $ SOURCE_DATE_EPOCH=1700000000 python -S -m compileall -q comp_mod.py
  $ python -c "import pyrolyze, comp_mod"
  Exception: pyrolyze compiler failed
  ```
  A marked module inside a zip gets `Path(path).read_bytes()` on a zip-internal
  path and fails; sourceless `.pyc` deployments are skipped by the `.py` origin
  check.
- **Fix direction:** store transformed bytecode under a distinct cache tag, or
  override `get_code` and reject pycs the hook did not write; delegate data
  access to the wrapped loader.

### CMP-8 — Positional-only parameters produce a wrong private signature

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py:1880-1885`.
- **Problem:** `__pyr_ctx` and `__pyr_dirty_state` are prepended to
  `args.args`, which comes after `posonlyargs`, and `defaults` is not
  realigned. `def comp(a=1, /, b=2, *args, c, d=4, **kw)` emits
  `def __pyr_comp(a, /, __pyr_ctx, __pyr_dirty_state=1, b=2, *args, c, d=4, **kw)`.
  A parent calling `child(a)` fails with `TypeError: 'bool' object is not callable`.
- **Fix direction:** insert the two parameters at the front of `posonlyargs`
  when it is non-empty, or reject `/`.

### CMP-9 — Generated names collide with class scope and with user variables

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py:1128`;
  `:1439-1440` with `:1284-1291`, `:1453-1468`.
- **Problem (a):** `__pyr_keyed_loop_scope` is emitted as a bare name, unlike
  every other support reference. In a class body it is name-mangled, so a keyed
  loop in a method raises
  `NameError: name '_View__pyr_keyed_loop_scope' is not defined`. The golden
  `pyrolyze/tests/data/v3_14/goldens/phase5_method_structures.py:39`, `:62`,
  `:86` bakes this in; it is compared as text and never executed.
- **Problem (b):** slot-expression lambda parameters are named `v<N>` from a
  module-wide counter and capture user variables of the same name. With
  `v2 = 100; total = use_thing(a) + v2` the emitted lambda is
  `lambda v2: v2.eval() + v2`, which raises
  `TypeError: unsupported operand type(s) for +: 'int' and 'SlotCallEvaluator'`.
- **Fix direction:** use `_support_reference` at `:1128`, and name the
  evaluators `__pyr_v<N>`.

### CMP-10 — The detector rejects valid code by attribute name and inside nested plain functions

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/detect.py:39-50`, `:495-502`, `:69-78`.
- **Problem:** `_call_name` returns the attribute name, so any `.exec()` or
  `.eval()` method call is treated as the builtin. Both visitors descend into
  nested non-reactive `def`s.
  ```
  def on_click(): dialog.exec()             -> PYR-E-UNSUPPORTED-SYNTAX Unsupported call 'exec' in reactive source
  score = model.eval()                      -> PYR-E-UNSUPPORTED-SYNTAX Unsupported call 'eval' in reactive source
  def on_click():  for i in items: print(i) -> PYR-E-MISSING-KEY Mutable loop must use keyed(items, key=...)
  def gen(): yield 1                        -> PYR-E-UNSUPPORTED-SYNTAX Unsupported 'yield' in reactive source
  ```
  `dialog.exec()` is the standard PySide6 idiom.
- **Fix direction:** match only bare `Name` calls for `exec`/`eval`, and stop
  at nested function, lambda and class boundaries.

### CMP-11 — Marked modules silently get `from __future__ import annotations`

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/import_hook.py:103`;
  `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/emit.py:20`.
- **Problem:** both `compile()` calls omit `dont_inherit=True`, and both files
  start with `from __future__ import annotations`, so the flag is inherited by
  the user's module.
  ```
  marked   : helper.__annotations__ = {'x': 'int', 'return': 'str'} | dataclass field type = 'int'
  unmarked : helper.__annotations__ = {'x': <class 'int'>, 'return': <class 'str'>}
  ```
- **Fix direction:** pass `dont_inherit=True` to both calls.

### CMP-12 — Cache writes are not robust

- **Severity:** Should fix. **Evidence:** Scripted (truncation consequence and unwritable cache directory); Plausible (the race itself).
- **Where:** `pyrolyze/src/pyrolyze/import_hook.py:76-82`, `:279-281`;
  `pyrolyze/src/pyrolyze/importer.py:66-68`, `:70-77`.
- **Problem (a):** `set_data` uses `Path.write_bytes` where the stdlib writes
  atomically. A reader racing a writer (pytest-xdist, two app launches) or a
  killed process can leave a pyc with a valid header and a short body; the
  import then fails with `EOFError: EOF read where not expected` until the file
  is deleted. The existing test truncates only to 4 bytes, where the header is
  rejected.
- **Problem (b):** with `PYROLYZE_ENABLE_CACHE=1` the cache directory is
  created at `import pyrolyze`, defaulting to a CWD-relative
  `.pyrolyze_cache`. An unwritable location makes `import pyrolyze` raise.
  `put()` is also non-atomic. The `pickle.load` risk is already tracked in
  `pyrolyze/TODOS.md:44`.
- **Fix direction:** write via temp file plus `os.replace`, catch marshal
  errors and recompile, and degrade to the in-memory cache on `OSError`.

### CMP-13 — Installing pyrolyze changes every pytest run and every import in the environment

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/pyproject.toml:30-31`;
  `pyrolyze/src/pyrolyze/compiler/pytest_plugin.py:11-14`;
  `pyrolyze/src/pyrolyze/__init__.py:3-5`;
  `pyrolyze/src/pyrolyze/bootstrap_compiler_import_hook.py:26-37`;
  `pyrolyze/src/pyrolyze/import_hook.py:242-258`, `:295-315`;
  `pyrolyze/src/pyrolyze/pyrolyze_tools/import_hook_pth.py:11`.
- **Pytest plugin:** on a one-test project that never mentions pyrolyze, the
  finder is at `sys.meta_path[0]`, ahead of pytest's assertion rewriter, and 15
  pyrolyze modules are loaded. Nothing documents `-p no:pyrolyze`.
- **Finder cost:** it reads and decodes the whole source of every `.py` import
  to check two lines (216 reads for 258 stdlib modules).
- **Unconditional install:**
  - A non-UTF-8 file in an unrelated project changes exception type from
    `SyntaxError: Non-UTF-8 code…` to `UnicodeDecodeError`, raised from the finder.
  - The `PYROLYZE_ENABLE_IMPORT_HOOK` gate is dead, because `import pyrolyze`
    installs the finder regardless.
  - `install_import_hook(cache=…, compiler_fn=…)` ignores both arguments.
- **`.pth` installer:** the line is a bare `import pyrolyze.import_hook; …`.
  The file is not in the wheel's RECORD, so uninstalling pyrolyze leaves it
  behind and removes the only command that deletes it. Every interpreter
  start-up then prints `Error processing line 1 of …pyrolyze_import_hook.pth`
  with a `ModuleNotFoundError` traceback. `install_pth` and `remove_pth` have
  no tests.
- **Fix direction:** read only the first two lines, as bytes, before decoding.
  Guard the `.pth` line with `try: import …`. Make the pytest plugin opt-in or
  document `-p no:pyrolyze`. Decide whether the env gate exists.

### CMP-14 — Kernel selection falls back to the newest kernel

- **Severity:** Minor (latent). **Evidence:** Read.
- **Where:** `pyrolyze/src/pyrolyze/compiler/kernel_loader.py:42-44`.
- **Problem:** the fallback is `max(versions)`, so an older interpreter will
  get the newest kernel once a second kernel exists.
- **Fix direction:** fall back to the newest kernel not newer than the
  interpreter.

## pyrolyze mount engine

These are in the core package but surface through both backends. None of
`ENG-1`..`ENG-4` is in `pyrolyze/dev-docs/RenderingBackendBugList.md`.

Preludes used by the `ENG` snippets (Python 3.14, PySide6 6.12, Tk 9.0,
withdrawn Tk root, Qt offscreen):

```python
# Tk
import tkinter
from pyrolyze.api import UIElement as U, MountDirective as D, MountSelector as S
from pyrolyze_tk.engine import TkinterWidgetEngine
from pyrolyze_tk.generated_library import TkinterUiLibrary as Tk
root = tkinter.Tk(); root.withdraw(); eng = TkinterWidgetEngine(Tk.WIDGET_SPECS)
E = lambda kind, slot, *kids, **props: U(kind, props, children=kids, slot_id=slot)
M = lambda name, child, **v: D(selectors=(S.named(name)(**v),), children=(child,))
L = lambda t: E("tkinter_Label", t, text=t)

# Qt: same E and M, with
#   eng = PySide6WidgetEngine(Qt.WIDGET_SPECS)   (pyrolyze_qt6.engine, pyrolyze_qt6.generated_library)
#   B = lambda t: E("QPushButton", t, text=t)
```

### ENG-1 — Per-child mount options collapse onto the first sibling, and option changes are never applied

- **Severity:** Blocker. **Evidence:** Re-run (real Tk, and the shipped example).
- **Where:** `pyrolyze/src/pyrolyze/backends/mountable_engine.py:935-968`
  (bucket created at `:945-952`);
  `pyrolyze/src/pyrolyze/backends/mounts.py:224-225`, `:306-315`, `:331`, `:689`.
- **Problem:** `_build_mount_states` groups children by keyed params only and
  keeps the first child's non-keyed values for the whole group. Tk `pack` has
  no keyed params, so every packed sibling gets the first sibling's
  `side/fill/expand/padx/pady`. `apply_mount_state` then compares old and new
  state by objects only, so a re-render that changes only the options is
  skipped. Forcing `side` keyed is not a way out: `sync` is called with one
  state at a time and `_sync_child_pack_mount` forgets every packed child not
  in that state.
- **Reproduction:**
  ```python
  n = eng.mount(E("tkinter_Frame", "f1", M("pack", L("header"), side="top", fill="x"),
                  M("pack", L("body"), side="left", fill="both", expand=True), master=root))
  print([(c.cget("text"), str(c.pack_info()["side"]), str(c.pack_info()["fill"]), c.pack_info()["expand"]) for c in n.widget.pack_slaves()])
  # [('header', 'top', 'x', 0), ('body', 'top', 'x', 0)]
  t = lambda side: E("tkinter_Frame", "f2", M("pack", L("a"), side=side), master=root)
  n = eng.mount(t("left")); eng.update(n, t("right")); print(str(n.widget.pack_slaves()[0].pack_info()["side"]))
  # left
  ```
  `pyrolyze/examples/grid_app_tkinter.py:134-136` asks for
  `fill="both", expand=True` on its second frame and gets `fill=x expand=0`.
- **Fix direction:** carry mount values per attached object, include them in
  the change comparison, and sync all instances of a geometry manager in one
  call.

### ENG-2 — Children that swap or shift between keyed single-child mounts (grid cells) vanish

- **Severity:** Blocker. **Evidence:** Re-run (real PySide6 and real Tk; found independently by two reviewers).
- **Where:** `pyrolyze/src/pyrolyze/backends/mounts.py:287-300`, driven per
  instance by `pyrolyze/src/pyrolyze/backends/mountable_engine.py:618-644`.
- **Problem:** each instance is processed in isolation as "detach old occupant,
  apply new occupant". When A and B swap cells, or a keyed row shifts left
  after a deletion, the second instance detaches a widget the first instance
  just placed. The engine still believes it is mounted. Line 299 also
  re-applies every unchanged single mount on every update.
- **Reproduction:**
  ```python
  # Qt
  cell = lambda child, c: M("widget", child, row=0, column=c, rowSpan=1, columnSpan=1)
  t = lambda a, b: E("QWidget", "root", E("QGridLayout", "grid", cell(B(a), 0), cell(B(b), 1)))
  n = eng.mount(t("A", "B")); eng.update(n, t("B", "A")); g = n.widget.layout()
  print({g.getItemPosition(i)[:2]: g.itemAt(i).widget().text() for i in range(g.count())})
  # {(0, 1): 'A'}            expected {(0, 0): 'B', (0, 1): 'A'}
  # Tk
  t = lambda a, b: E("tkinter_Frame", "f3", M("grid", L(a), row=0, column=0), M("grid", L(b), row=0, column=1), master=root)
  n = eng.mount(t("A", "B")); eng.update(n, t("B", "A"))
  print({(int(c.grid_info()["row"]), int(c.grid_info()["column"])): c.cget("text") for c in n.widget.grid_slaves()})
  # {(0, 1): 'A'}
  ```
- **Fix direction:** two passes per parent: detach only objects no longer
  mounted anywhere on that parent, then apply; skip instances whose state is
  unchanged.

### ENG-3 — In-place replacement disposes too early, orphans the old subtree, and leaves stale state

- **Severity:** Blocker. **Evidence:** Re-run (found independently by two reviewers).
- **Where:** `pyrolyze/src/pyrolyze/backends/mountable_engine.py:237-260`
  (`_replace_node_mountable`), reached from `:145-148` and `:183-191`;
  `id()`-keyed bookkeeping at `:106-108` and `:461-463`;
  `_ensure_event_connected` at `:454-469`.
- **Problem:** three defects in `_replace_node_mountable`. It disposes the old
  mountable (`:255-256`) before the parent's `apply_mount_state` detaches it.
  It overwrites `child_nodes` without disposing the old children, so their
  entries in `_event_callbacks`, `_event_widget_specs` and `_connected_events`
  are never removed. It does not copy `replacement.mount_states`, so the node
  keeps states that point at the old children. Once a dead child's `id()` is
  reused, `_ensure_event_connected` thinks the new widget is already connected.
- **Reproduction:**
  ```python
  # (a) Tk: OptionMenu `value` is CREATE_ONLY_REMOUNT; changing it inside a grid cell crashes
  v = tkinter.StringVar(root, "a")
  t = lambda value: E("tkinter_Frame", "f4", M("grid", E("tkinter_OptionMenu", "om", variable=v, value=value), row=0, column=0), master=root)
  n = eng.mount(t("a")); eng.update(n, t("b"))
  # TclError bad window path name ".!frame4.!optionmenu"
  # (b) Tk: container replaced in place, then an identical re-render
  t = lambda kind: E("tkinter_Frame", "f5", E(kind, "panel", M("grid", L("x"), row=0, column=0)), master=root)
  n = eng.mount(t("tkinter_Frame")); eng.update(n, t("tkinter_LabelFrame")); eng.update(n, t("tkinter_LabelFrame"))
  # TclError bad window path name ".!frame5.!frame.!label"
  ```
  On Qt, a group of four buttons whose container flips
  `QGroupBox`/`QFrame` 300 times loses about 300 of 1,200 clicks and leaves
  about 800 callback entries for 4 live buttons.
- **Fix direction:** on replacement, run `_dispose_node_subtree` on the old
  children, copy `mount_states`, and defer disposing the old mountable until
  the parent has re-applied its mount state. Key the bookkeeping on the node
  rather than on `id()`.

### ENG-4 — An omitted keyed mount parameter is filled with its signature placeholder and passed to the toolkit

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/backends/mountable_engine.py:1037-1057`,
  consumed by `pyrolyze/src/pyrolyze/backends/mounts.py:388-403`.
- **Problem:** `_mount_param_default_value` evaluates `default_repr` and, on
  failure, falls back to the repr string itself. The Qt catalog records unknown
  defaults as `'...'`, which evaluates to `Ellipsis`. `QTabWidget.corner_widget`
  cannot be used without `corner=`, and because it is in QTabWidget's
  default-attach list, a plain child of a `CQTabWidget` hits the same path.
  ```python
  eng.mount(E("QTabWidget", "tabs", M("corner_widget", B("+"))))
  # TypeError PySide6.QtWidgets.QTabWidget.setCornerWidget(QPushButton, ellipsis)
  ```
- **Fix direction:** treat an unevaluable or placeholder default as "omit the
  argument" (a separate key sentinel); never pass a repr string or `Ellipsis`.

### ENG-5 — The generator's `load_learnings` imports through the legacy path and swallows every failure

- **Severity:** Should fix. Prerequisite for `CRUFT-12`. **Evidence:** Scripted.
- **Where:** `pyrolyze/pyrolyze_tools/generate_semantic_library.py:180-204`
  (`except Exception` at `:185`); byte-identical copies in
  `pyrolyze-qt6/pyrolyze_tools/` and `pyrolyze-tk/pyrolyze_tools/`.
- **Problem:** it imports `pyrolyze.backends.{pyside6|tkinter}.learnings`,
  which are forwarding stubs. On any exception it falls back to a file path
  that no longer exists and returns an empty mapping. Remove the forwarders and
  all three copies silently generate catalogs with no learnings.
  ```
  forwarders present   load_learnings('PySide6') -> 98   load_learnings('tkinter') -> 14
  forwarders REMOVED   load_learnings('PySide6') -> 0    load_learnings('tkinter') -> 0
  ```
  In the backend repos `--gen-docs` also imports
  `pyrolyze_tools.ui_library_reference_docs`, which exists only in core.
- **Fix direction:** import `pyrolyze_qt6.learnings` / `pyrolyze_tk.learnings`
  directly and let import errors propagate.

### ENG-6 — A successful catalog promotion leaves a backup that breaks the next build and the next promotion

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `pyrolyze/pyrolyze_tools/generated_library_publication.py:126-149`, `:188-194`;
  `pyrolyze/pyrolyze_tools/generate_grouped_native_command.py:36`;
  `pyrolyze/pyrolyze_build_backend.py:21`, `:51-52`; identical copies in the
  backend repos.
- **Problem:** `promote()` renames the old catalog to `.<name>.backup` and
  returns. `cleanup_backup`, `cleanup_rejected` and `recover` are reachable
  only from tests. The build backend's `rglob("inventory.json")` then treats
  the backup as a generated package that must be in the wheel.
  ```
  left beside the catalog: ['._generated.backup']
  wheel validation: ValueError artifact inventory mismatch: missing inventory
  second promote: FileExistsError unexpected publication state: ._generated.backup
  ```
- **Fix direction:** add `--cleanup-backup` / `--recover` to the command (or
  clean up after a verified promote), and make the build backend skip
  dot-directories.

### ENG-7 — Value props drift from app state; Qt programmatic sets re-enter handlers

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze/src/pyrolyze/backends/mountable_engine.py:176-177`
  (skips when the prop equals the last prop value, not the widget's value);
  `pyrolyze-qt6/src/pyrolyze_qt6/engine.py:178-189` (signals connected with no
  blocking); `pyrolyze-tk/src/pyrolyze_tk/value_widgets.py:21-26`, `:77-78`.
- **Problem (a):** the user edits a widget and the app re-renders the same
  prop value (rejecting or clamping the input). The widget keeps the user's
  value. On Tk, a checkbutton invoked by the user and re-rendered with
  `checked=False` stays checked.
- **Problem (b):** on Qt, a programmatic `text` update fires the author's
  `on_textChanged`. The legacy host guarded this with `QSignalBlocker`; the new
  engine does not.
- **Fix direction:** for value props, compare against the live getter before
  skipping, and block signals (or use `textEdited`-style user signals) around
  engine-initiated sets.

### ENG-8 — Mount ops are resolved by trial and error, and by silently dropping ops

- **Severity:** Minor. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/backends/mounts.py:347-373`; `:119`, `:138`,
  `:160`, `:165`, `:202`, with the error at `:691-696`.
- **Problem (a):** `_apply_single_mount` tries `(keyed..., child)` then
  `(child, keyed...)`, catching `TypeError` and `AttributeError` raised from
  inside the method. A duck-typed method is silently misbound, and a real error
  triggers a second call and is replaced by the wrong-order error.
- **Problem (b):** `resolve_mount_ops` drops any op whose method the parent
  type lacks, then fails later with an error naming neither the mount point nor
  the missing method (see `QT-5`).
- **Fix direction:** record the call shape in the spec, and raise at resolve
  time naming parent type, mount point and missing method.

### ENG-9 — `from pyrolyze.unified import *` needs all three backends

- **Severity:** Minor. **Evidence:** Scripted.
- **Where:** `pyrolyze/src/pyrolyze/unified/__init__.py:20-32`.
- **Problem:** `__all__` lists `DpgUnifiedNativeLibrary`, `QtUx`,
  `QtUnifiedNativeLibrary` and `TkUnifiedNativeLibrary`, which resolve through
  the forwarders. With one backend installed a star-import fails, and
  `hasattr(pyrolyze.unified, "QtUx")` raises instead of returning False.
- **Fix direction:** drop the backend-specific names from `__all__` (and from
  the package once `CRUFT-12` is done).

### ENG-10 — A user-doc example and a helper script no longer match the catalog

- **Severity:** Minor. **Evidence:** Scripted (doc example); Read (script).
- **Where and problem:**
  - `pyrolyze/docs/user/Mount_And_Mount_Points.md:167` shows
    `Qt.mounts.widget(row=0, column=1)`, which raises because the catalog marks
    `rowSpan` and `columnSpan` as required.
  - `pyrolyze/scripts/analyze_unified_surfaces.py:24-25` regex-scans
    `src/pyrolyze/backends/dearpygui/{generated_library,items}.py`, which are
    now 5-line stubs.
- **Fix direction:** fix the example (or give the spans defaults) and repoint
  or delete the script.

## pyrolyze-qt6

Preludes used by the `QT` and `TK` snippets. Here `E` is `UIElement` itself and
`L` is the generated library class (not the `ENG` helpers of the same names):

```python
# Qt
import gc, weakref
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QLabel, QPushButton
app = QApplication([])
from pyrolyze.api import UIElement as E, MountDirective
from pyrolyze_qt6.engine import PySide6WidgetEngine
from pyrolyze_qt6.generated_library import PySide6UiLibrary as L
from pyrolyze_qt6.unified import create_provider
eng = PySide6WidgetEngine(L.WIDGET_SPECS); ux = create_provider()
def flush(): QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete); gc.collect()

# Tk
import tkinter
from pyrolyze.api import UIElement as E, MountDirective
from pyrolyze_tk.engine import TkinterWidgetEngine
from pyrolyze_tk.generated_library import TkinterUiLibrary as L
from pyrolyze_tk.unified import create_provider
root = tkinter.Tk(); root.withdraw()
eng = TkinterWidgetEngine(L.WIDGET_SPECS); ux = create_provider()
```

### QT-1 — Most keyword params advertised by the generated `CQ*` functions are rejected at mount

- **Severity:** Blocker. **Evidence:** Re-run (also through a compiled `@pyrolyze` component).
- **Where:** `pyrolyze-qt6/pyrolyze_tools/generate_semantic_library.py:1120-1165`
  (`_render_widget_methods` emits `source_props` with no matching
  `UiPropSpec`); visible in
  `pyrolyze-qt6/src/pyrolyze_qt6/_generated/family_6c61796f757473_0000.py:603-608`
  and throughout `facade.pyi`; rejected at
  `pyrolyze/src/pyrolyze/backends/mountable_engine.py:283-287`.
- **Problem:** 1,428 of 1,654 generated method specs, on 104 of 105 kinds,
  name source props that are in neither `props` nor `constructor_params`. That
  covers `contents_margins_*`, `fixed_size_*`, `geometry_*`, `size_policy_*`,
  `stretch_*` and `column_stretch_*`. No test or example uses any of them.
  ```python
  eng.mount(E(kind="QVBoxLayout", props=dict(contents_margins_left=0, contents_margins_top=0, contents_margins_right=0, contents_margins_bottom=0)))
  # ValueError: unsupported prop 'contents_margins_left' for mountable kind 'QVBoxLayout'
  eng.mount(E(kind="QPushButton", props=dict(fixed_size_width=80, fixed_size_height=30)))
  # ValueError: unsupported prop 'fixed_size_width' for mountable kind 'QPushButton'
  ```
  The Tk catalog has the same defect on a small scale (8 of 9 methods, for
  example `ttk_Spinbox.set(value)`); those were not mounted.
- **Fix direction:** have the generator emit a setter-less `UiPropSpec` for
  every method source prop (as `pyrolyze/src/pyrolyze/testing/hydo.py:533`
  does), and add a fixture test that mounts one method-backed prop per family.

### QT-2 — Only 4 of 105 kinds can deliver an event

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze-qt6/src/pyrolyze_qt6/learnings.py:453`, `:871`, `:3326`,
  `:4701` are the only event learnings; affects
  `pyrolyze-qt6/src/pyrolyze_qt6/unified.py:52-54`, `:60-90`, `:102-119`, `:129-135`.
- **Problem:** `QCheckBox`, `QRadioButton`, `QSpinBox`, `QDoubleSpinBox`,
  `QSlider`, `QPlainTextEdit`, `QTabWidget` and the rest have no events, and
  the engine rejects unknown props, so there is no workaround. `QtUx.toggle`,
  `int_field`, `float_field`, `slider`, `radio_button` and `text_area` cannot
  report user input.
  ```python
  eng.mount(E(kind="QCheckBox", props={"on_toggled": print}))
  # ValueError: unsupported prop 'on_toggled' for mountable kind 'QCheckBox'
  print(sorted(k for k, s in L.WIDGET_SPECS.items() if s.events))
  # ['QAction', 'QComboBox', 'QLineEdit', 'QPushButton']
  ```
  Tk has events only for buttons and entries
  (`pyrolyze-tk/src/pyrolyze_tk/learnings.py:50-95`), but raw `command=`
  options still pass through there.
- **Fix direction:** add event learnings for at least the value widgets behind
  the unified API, or derive events from Qt signals in the generator.

### QT-3 — Non-`QWidget` mountables are never disposed

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze-qt6/src/pyrolyze_qt6/engine.py:222-227`
  (`_dispose_widget` returns early); placement capture ignores them at `:192-205`.
- **Problem:** `QLayout` and `QAction` nodes are never deleted, and there is no
  detach for the `setLayout` mount. Replacing a widget's layout node
  (`QVBoxLayout` to `QHBoxLayout`) leaves the old layout installed, Qt refuses
  the new one, and the engine keeps updating orphan widgets. Dynamic menus leak
  every `QAction` ever created.
  ```python
  def page(kind, cs, text): return E(kind="QWidget", props={}, children=(E(kind=kind, props={}, call_site_id=cs, children=(E(kind="QLabel", props={"text": text}, call_site_id=9),)),))
  n = eng.mount(page("QVBoxLayout", 2, "one"), slot_id="C", call_site_id=1)
  eng.update(n, page("QHBoxLayout", 3, "two")); flush()
  print(type(n.widget.layout()).__name__, n.widget.layout().count(), [x.text() for x in n.widget.findChildren(QLabel)])
  # QVBoxLayout 0 []        the UI goes blank
  ```
  A menu toggled between 0 and 3 actions 50 times: `created 150 still alive 150`
  (the same loop with `QPushButton` children leaves 0 alive).
- **Fix direction:** dispose `QObject`s generally (`deleteLater` for actions),
  and delete the previous layout before applying a new `setLayout` child.

### QT-4 — Any remount inside a grid or form layout crashes the render

- **Severity:** Blocker. **Evidence:** Re-run (`QGridLayout` and `QFormLayout`; the same update inside a `QVBoxLayout` works).
- **Where:** `pyrolyze-qt6/src/pyrolyze_qt6/engine.py:208-219`
  (`_restore_widget_placement` calls `placement.layout.insertWidget(...)` on
  any `QLayout`).
- **Problem:** only box and stacked layouts have `insertWidget`. A remount is
  triggered by a kind change or any `CREATE_ONLY_REMOUNT` prop, including
  `QComboBox.items`. A combo box in a grid or form cell that gets a new item
  list raises
  `AttributeError: 'PySide6.QtWidgets.QGridLayout' object has no attribute 'insertWidget'`.
- **Fix direction:** restore only when the captured layout is a `QBoxLayout`;
  otherwise leave placement to the parent's mount-state pass.

### QT-5 — Several `QtUx` controls do not work

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze-qt6/src/pyrolyze_qt6/unified.py:69`, `:85`, `:99`,
  `:126-127`, `:144-147`;
  `pyrolyze-qt6/pyrolyze_tools/generate_semantic_library.py:403`; generated
  `family_507953696465362e517457696467657473_0014.py:704`, `:1030`,
  `_0013.py:616`, `_0016.py:327`.
- **Containers:** `QTabWidget` has no tab mount point, so a default child
  falls through to `corner_widget` (see `ENG-4`). `QToolBar` and `QSplitter`
  declare `detach_method_name='removeWidget'`, which neither class has, so no
  widget child can be mounted (`ValueError: ordered mount has no sync or replay ops`).
- **Values:** `int_field` and `float_field` put `value` before `maximum` and
  rely on Qt's default 0..99 range; `combo_box` passes `currentIndex` before
  the items exist.
  ```python
  eng.mount(ux.int_field(value=500, max_value=1000)).widget.value()        # 99
  eng.mount(ux.float_field(value=150.0, max_value=200.0)).widget.value()   # 99.99
  eng.mount(ux.combo_box(items=("a","b","c"), current_index=2)).widget.currentIndex()   # 0
  ```
- **Fix direction:** add mount learnings for `addTab`/`insertTab` and for
  toolbar and splitter children, and emit range before value (with explicit
  wide bounds) in `unified.py`.

### QT-6 — Small faults in `legacy_host.py`

- **Severity:** Minor (moot if `CRUFT-21` removes the file). **Evidence:** Read.
- **Where:** `pyrolyze-qt6/src/pyrolyze_qt6/legacy_host.py:9`, `:55`, `:1245-1251`.
- **Problem:** `_QT_LAYOUT_STATES` is pruned only by `clear_layout`, so it
  retains wrappers of deleted widgets. The module imports `compat_sentinel`,
  which is not a declared dependency of `pyrolyze-qt6`.

## pyrolyze-tk

### TK-1 — 65 of 105 catalog kinds are `tkinter.tix`, removed in Python 3.13

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `pyrolyze-tk/src/pyrolyze_tk/_generated/index.py:36-100`; declared
  and tested range at `pyrolyze-tk/pyproject.toml:13` and
  `pyrolyze-tk/scripts/check_release.py:18`; regeneration guard at
  `pyrolyze-tk/pyrolyze_tools/generate_grouped_native_command.py:50-51`.
- **Problem:** the catalog was generated on an interpreter that still had Tix,
  and includes private `_dummy*` classes. On 3.13 and later those kinds fail
  at mount.
  ```python
  from pyrolyze_tk._generated.index import ENTRIES
  print(sum(e.family == "tkinter.tix" for e in ENTRIES.values()), "of", len(ENTRIES))   # 65 of 105
  eng.mount(E(kind="Balloon", props={}))   # ModuleNotFoundError: No module named 'tkinter.tix'
  ```
  Discovery on 3.14 finds 40 kinds. `--accepted-catalog` would raise
  "discovery cannot represent the accepted catalog", and an unconstrained run
  would rename three public kinds (`tkinter_LabelFrame`, `tkinter_PanedWindow`,
  `scrolledtext_ScrolledText`).
- **Fix direction:** drop the Tix family from the accepted catalog before
  final, pin the surviving kind names, and record the generating Python and Tk
  versions in `inventory.json`.

### TK-2 — Several `TkUx` controls do not work

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze-tk/src/pyrolyze_tk/unified.py:110-114` (radio),
  `:139-141` (scroll panel), `:125-127` (menu bar), `:107-108` (tab stack).
- **Problem:** `radio_button(checked=True)` sets `state="selected"`, which ttk
  silently ignores. `scroll_panel()` returns a `Canvas` and `menu_bar()` a
  `Menu`; neither kind has a mount point, so they can never hold content. The
  `Notebook` `tab` mount has no parameters, so tabs cannot be titled.
  ```
  radio_button(checked=True) selected: False
  scroll_panel + button -> ValueError: Cannot attach child kind 'ttk_Button' to parent 'Canvas' without an explicit mount…
  tab titles: [''] | tab mount params: []
  ```
- **Fix direction:** add a `ValueRadiobutton` with a `checked` prop, a `text`
  param on the tab mount, and real containers for scroll panel and menu; or
  drop those methods from the 0.1.0 surface.

### TK-3 — `NativeTkinterHost` renders into whichever Tk root was created first

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `pyrolyze-tk/src/pyrolyze_tk/native_host.py:70-75` (root element
  mounted without `master=host.root`); root creation at `:51-56`.
- **Problem:** the root widget is created against `tkinter._default_root`. A
  second host, or an application that already has a `Tk()`, gets an empty
  window and its content appears in the other one.
  ```python
  from pyrolyze_tk.native_host import create_host, reconcile_window_content
  a, b = create_host("window A"), create_host("window B")
  reconcile_window_content(a, [E(kind="ttk_Label", props={"text": "content A"}, slot_id="a", call_site_id=1)])
  reconcile_window_content(b, [E(kind="ttk_Label", props={"text": "content B"}, slot_id="b", call_site_id=1)])
  print(b.root_widget.winfo_toplevel().title(), b.root.winfo_children())   # window A []
  ```
- **Fix direction:** inject `master=host.root` into the root element's props
  before mounting.

## grip-core-py

Repository `grip-py`, distribution `grip-core-py`, import package `grip_core`.
Snippets ran on Python 3.12. The TypeScript reference is in `grip-core`.

### GRIP-1 — Taps are never told a destination left

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `grip-py/src/grip_core/core/graph.py:136-140`;
  `grip-py/src/grip_core/core/base_tap.py:80-88`;
  `grip-py/src/grip_core/core/async_tap.py:203-211`.
- **Problem:** `remove_destination_grip_for_context` calls
  `tap.on_disconnect()` before removing the grip or destination.
  `BaseTap.on_disconnect` and `AsyncTap.on_disconnect` then ask whether the
  destination is still in `producer.get_destinations()`, which is always true
  at that point, so they never clean up. An `AsyncTap` with
  `refresh_before_expiry_ms` keeps polling the backend forever, a
  `FunctionTap` keeps computing for the departed context, and the context is
  never collected. Only `AsyncStreamMultiTap` compensates
  (`async_stream_tap.py:119-128`).
- **Reproduction:**
  ```python
  atap = create_async_tap(provides=[out], fetcher=fetcher, cache_ttl_ms=100, refresh_before_expiry_ms=50, cleanup_delay_ms=0)
  ftap = create_function_tap(provides=[fout], destination_param_grips=[rid], compute=compute)
  child = grok.main_presentation_context.create_child()
  u1 = grok.query(out, child).subscribe(lambda v: None); u2 = grok.query(fout, child).subscribe(lambda v: None)
  await asyncio.sleep(0.3); u1(); u2(); del u1, u2, child; await asyncio.sleep(0.3); gc.collect()
  src.set(2); await asyncio.sleep(0.05); src.set(3); await asyncio.sleep(1.0)
  ```
  ```
  after unsubscribe: producer destinations async=0 function=0
                     AsyncTap._dest_context_by_id=1 _key_dest_ids={'__shared__': {'ctx_…'}}
                     FunctionTap._destination_param_unsubscribers=1
                     child context still alive: True
  1s later, nobody subscribed: extra fetches=14 extra computes=2
  ```
- **Stream variant (Scripted):** after the consumer leaves, a later parameter
  change reopens a stream for the dead destination and it never closes.
- **Test gap:** `grip-py/tests/core/test_async_tap_advanced.py:130` passes
  vacuously because the destination never detaches.
- **Fix direction:** call `on_disconnect` after `destination.remove_grip()` (or
  pass "last grip" explicitly), and assert tap-side state is empty after the
  last unsubscribe.

### GRIP-2 — `TapMatcher` deadlocks the calling thread

- **Severity:** Blocker. **Evidence:** Re-run (8 of 8 runs hang).
- **Where:** `grip-py/src/grip_core/core/matcher.py:43-52`, `:54-64`, `:76-82`;
  `grip-py/src/grip_core/core/drip.py:397-422`.
- **Problem:** `add_binding` and `remove_binding` hold `TapMatcher._lock` while
  calling `drip.subscribe_async()` or unsubscribe, which block until the shared
  loop thread runs a callback. The loop thread is meanwhile delivering the
  previous subscription's initial value to `on_change`, which waits for the
  same lock. Any synchronous caller (script, Qt main thread) hangs.
- **Reproduction:**
  ```python
  matching = grok.main_presentation_context.get_or_create_matching_context("m")
  query = with_one_of(mode, "a").one_of(region, "eu").build()
  matching.add_binding(QueryBinding(id="b1", query=query, tap=create_atom_value_tap(out, initial=42)))
  ```
  ```
  Thread (loop): matcher.py line 77 in on_change  <- drip.py 281 _run_async_subscription
  Thread (main): drip.py line 422 in _run_on_loop <- drip.py 170 subscribe_async <- matcher.py 82 <- matcher.py 47 add_binding
  ```
  Two other shapes also hang: one condition grip with a bound tap that has a
  `home_param_grips` entry (6 of 6), and two single-grip bindings on different
  grips added back to back (2 of 6).
- **Test gap:** `grip-py/tests/core/test_matcher.py` uses one condition grip
  and parameterless taps only.
- **Fix direction:** never block on the loop while holding the matcher lock;
  collect subscribe and unsubscribe work under the lock and run it after
  release, or marshal all matcher mutation onto the loop thread.

### GRIP-3 — `AsyncTap` only works if the caller is inside a running asyncio loop

- **Severity:** Blocker. **Evidence:** Re-run (scenario A); Scripted (scenario B).
- **Where:** `grip-py/src/grip_core/core/async_tap.py:260-264`, `:301-303`
  (same pattern at `:477-482`, `:719-722`, `:778-782`);
  `grip-py/src/grip_core/core/base_tap.py:146-151`.
- **Problem:** `_produce_for_destination` uses `asyncio.get_running_loop()` and
  silently returns if there is none.
- **Scenario A:** a synchronous app registers `create_async_tap(...)` and
  queries it. Nothing is fetched, with no error, state or log:
  ```
  fetcher calls: [] | drip.get(): 0 | seen: [0] | state: None
  ```
- **Scenario B:** queried inside `asyncio.run(main())`, then a parameter
  changes. Parameter-change callbacks run on the internal loop thread, so the
  refetch runs on a different loop and thread from the first fetch. Loop-bound
  clients break, the tap's dicts are mutated from two threads without a lock,
  and tasks are cancelled across threads with plain `task.cancel()`.
- **Supporting evidence:** the README recommends `create_async_tap`, yet no
  consumer uses it; `grip-py-demo/src/grip_py_demo/openmeteo_taps.py:189-213`
  hand-rolls a worker loop instead.
- **Fix direction:** always schedule on `engine.get_async_loop()` via
  `call_soon_threadsafe` / `run_coroutine_threadsafe`, or take an explicit
  loop; fail loudly otherwise.

### GRIP-4 — A retained drip is permanently dead after its subscriber count hits zero

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `grip-py/src/grip_core/core/graph.py:367-392`, `:414-417`;
  `grip-py/src/grip_core/core/tap_resolver.py:164-169`.
- **Problem:** the zero-subscriber hook removes the drip from `consumers`. The
  first-subscriber hook only re-links the producer and never re-registers the
  drip, so publishes go nowhere. The reference implementation revives the old
  drip through `deletedConsumers` (`grip-core/src/core/graph.ts:916-946`).
  `grip-pyrolyze/src/grip_pyrolyze/core.py:232` wraps a retained drip in a
  store ref that subscribes and unsubscribes it.
- **Reproduction:**
  ```python
  drip = grok.query(count); unsub = drip.subscribe(seen.append); tap.set(2); unsub(); time.sleep(0.2)
  drip.subscribe(seen2.append); tap.set(3); time.sleep(0.2)
  ```
  ```
  second subscription saw: [2] | drip.get() = 2 | tap.get() = 3
  same drip from a fresh query? False | fresh query value: 0
  ```
  The second line shows a knock-on effect: a fresh `query()` returns the grip
  default instead of 3.
- **Fix direction:** port the `deletedConsumers` revival, or have `on_first`
  re-record the drip before re-linking.

### GRIP-5 — `AsyncStreamMultiTap` calls `loop.create_task` from a foreign thread

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `grip-py/src/grip_core/core/async_stream_tap.py:192-195`, `:308`, `:396-404`.
- **Problem:** `_get_runtime_loop()` falls back to the shared loop, but
  `_start_stream` and `_schedule_stream_cleanup` then call `loop.create_task`
  from the caller's thread. That is not thread-safe and does not wake the
  loop, so a stream queried from a sync or Qt main thread does not open until
  something unrelated wakes the loop. With `PYTHONASYNCIODEBUG=1` it raises
  `RuntimeError: Non-thread-safe operation invoked on an event loop other than
  the current one` (see `DEMO-5`).
- **Fix direction:** `loop.call_soon_threadsafe(lambda: loop.create_task(...))`
  when the running loop is not `loop`, as `_cancel_task` already does.

### GRIP-6 — `AsyncTap` treats a cancelled fetch as a success; `retry()` during a fetch does nothing

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `grip-py/src/grip_core/core/async_tap.py:324-325`, `:339-353`,
  `:293-298`, `:528-534`.
- **Problem:** `CancelledError` is swallowed into `values = {}, error = None`
  and falls into the success branch. `retry()` cancels the in-flight task, then
  joins that same cancelled task because `latest_only` is true. The reference
  returns early on abort.
  ```
  [abort] after : state=success retrieved_at=set value=0 fetches_started=1
  [retry] after : state=success retrieved_at=set value=0 fetches_started=1
  ```
- **Fix direction:** on `CancelledError`, skip the completion block and
  re-raise; in `_controller_retry`, drop the cancelled task from
  `_inflight_by_key` before producing.

### GRIP-7 — Reading a second grip from the same context re-runs `produce()`

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `grip-py/src/grip_core/core/graph.py:120-123`;
  `grip-py/src/grip_core/core/async_tap.py:285-303`;
  `grip-py/src/grip_core/core/async_stream_tap.py:171-173`.
- **Problem:** `add_destination_grip` calls `tap.produce()` for every
  additional grip. `AsyncTap` treats that as a new request, resets data to
  defaults and refetches. The stream tap returns early without replaying the
  cached event.
  ```
  data loaded: value=101 fetches=1
  right after querying the state grip: value=0 state=loading
  later: value=102 fetches=2 values seen by subscriber=[0, 101, 0, 102]
  ```
- **Fix direction:** for an added grip, publish current or cached values for
  that grip only; do not start a request when the destination already has a
  settled state.

### GRIP-8 — A consumer that loses its provider keeps the old value

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `grip-py/src/grip_core/core/tap_resolver.py:179-186`.
- **Problem:** with no provider, the resolver just pops the mapping. The
  reference pushes `grip.defaultValue`, and `grip-py/src/grip_core/core/grip.py:23`
  documents the default as the value "propagated when no producer is
  available". A matcher whose selector moves to an unmatched value keeps
  showing the previous tap's data:
  `mode=z (no binding matches) -> 42 (grip default is 0)`.
- **Fix direction:** call `consumer_node.notify_consumers(grip, grip.default)`
  in both no-provider branches.

### GRIP-9 — Graph nodes of collected contexts are never reaped

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `grip-py/src/grip_core/core/graph.py:523-541`;
  `grip-py/src/grip_core/core/grok_impl.py:159-161`;
  `grip-py/src/grip_core/core/tap_resolver.py:83-87`, `:145-158`.
- **Problem:** the reference runs `gcSweep` on a timer. In Python nothing calls
  `gc_sweep()`, in `src` or in any consumer repo. `create_child` triggers
  `_recompute_all` over every node, so cost grows with the number of dead nodes.
  ```
  after  2000 short-lived children: graph nodes= 2003 parent.children= 2000 batch time=0.53s
  after  8000 short-lived children: graph nodes= 8003 parent.children= 8000 batch time=3.66s
  after explicit gc_sweep(): 3
  ```
  In `grip-pyrolyze` each distinct child name leaves a node behind
  (`grip-pyrolyze/src/grip_pyrolyze/core.py:92-94`), and the demo gains 4 dead
  nodes per Coins-tab visit (`grip-py-demo/src/grip_pyrolyze_demo/coin_scopes.py:31`).
- **Fix direction:** reap from a `weakref.finalize` on the context or a
  periodic task on the shared loop, and stop recomputing every grip on every
  `add_parent`.

### GRIP-10 — Taps hold destination contexts strongly, so read-only consumers are never released

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `grip-py/src/grip_core/core/base_tap.py:175-187` (closure default
  `ctx=dest_context`); `grip-py/src/grip_core/core/async_tap.py:270`;
  `grip-py/src/grip_core/core/async_stream_tap.py:164`.
- **Problem:** a consumer that only calls `.get()` never produces a
  zero-subscriber event, and the tap's strong reference keeps the context
  alive. This is independent of `GRIP-1`. The exported `use_grip()`
  (`grip-py/src/grip_core/core/use_grip.py:15-17`) does exactly
  `query().get()`. For the stream tap the stream also stays open.
  ```
  atom                   get-only: live child contexts  0/50
  async                  get-only: live child contexts 50/50, tap destinations 50
  stream                 get-only: live child contexts 50/50, tap destinations 50
  ```
- **Fix direction:** key tap-side state by context id with a weakref to the
  context, and disconnect from a finalizer.

### GRIP-11 — `BaseTap` loses a parameter value delivered while it binds its subscriptions

- **Severity:** Should fix. **Evidence:** Scripted (stuck in 18 of 30 trials; the demo test fails 4 of 10 runs).
- **Where:** `grip-py/src/grip_core/core/base_tap.py:172-190`.
- **Problem:** `_bind_destination_param_subscriptions` snapshots each
  parameter, subscribes, and only at the end installs the snapshot dict. That
  overwrites any value an already-registered subscription delivered in between.
  With two chained parameters (GEO_LAT, then GEO_LNG) the tap ends up with
  `lat=None` and never fetches: `GEO_LAT drip=-33.8688 but tap's destination
  param=None`. With real network latency the window is narrow.
- **Fix direction:** install the dict before subscribing, and re-read each
  drip after its subscription is registered.

### GRIP-12 — The shared loop thread reports ready before the loop runs

- **Severity:** Should fix. **Evidence:** Scripted (22 of 25 launches fail under `python -X dev`; 0 of 25 in normal mode).
- **Where:** `grip-py/src/grip_core/core/async_loop.py:35-36`.
- **Problem:** `_ready` is set before `run_forever()`. A caller that creates
  its first `Grok` and immediately calls `subscribe_async`
  (`grip-py-demo/src/grip_py_demo/demo_runtime.py:101`) can find the loop not
  yet running: `RuntimeError: subscribe_async requires a running event loop`.
- **Fix direction:** set `_ready` from a `loop.call_soon` callback.

### GRIP-13 — Errors vanish

- **Severity:** Minor. **Evidence:** Scripted.
- **Where:** `grip-py/src/grip_core/core/async_tap.py:326-328`;
  `grip-py/src/grip_core/core/task_queue.py:198-211`.
- **Problem:** a fetcher exception on a tap without `state_grip` is stored and
  never logged. `TaskQueue.flush` reports a failing task as the bare message
  "TaskQueue task raised exception" with no exception attached, and reports
  nothing when no loop is running.
- **Fix direction:** `_LOGGER.exception(...)` in both places and pass
  `"exception": exc` to `call_exception_handler`.

### GRIP-14 — A second context with the same id silently detaches the first

- **Severity:** Minor. **Evidence:** Scripted (explicit ids); a random collision was not reproduced.
- **Where:** `grip-py/src/grip_core/core/graph.py:436-453`;
  `grip-py/src/grip_core/core/context.py:47`.
- **Problem:** `ensure_node` unlinks the live prior node's parents and replaces
  it. Auto ids are `random.randint(1, 2_000_000_000)`, so the same can happen
  by collision.
- **Fix direction:** raise on a live duplicate id; use a counter or uuid for
  auto ids.

### GRIP-15 — Test runs end with pending-task warnings

- **Severity:** Minor. **Evidence:** Scripted (first message); the others were not root-caused.
- **Where:** `grip-py/src/grip_core/core/drip.py:166`, `:274`.
- **Problem:** the full run ends with `Task was destroyed but it is pending!
  … Drip._run_async_subscription()`. Collecting an abandoned matching context
  destroys its still-pending subscription task, because asyncio holds tasks
  only weakly. Running some test files alone also prints `Task exception was
  never retrieved … ValueError: coroutine already executing`. The tests never
  call `grok.close()`.
- **Also plausible, not reproduced:** `Grok.query()` can return a drip whose
  zero-subscriber cleanup runs on the loop thread before the caller subscribes.
- **Fix direction:** hold strong references to subscription tasks and cancel
  them on drip teardown; close the `Grok` in test fixtures.

## grip-pyrolyze

### GP-1 — The ambient-context hooks always raise inside a component

- **Severity:** Blocker. **Evidence:** Re-run (found independently by two reviewers).
- **Where:** `grip-pyrolyze/src/grip_pyrolyze/core.py:61`, `:75`, `:113`; cause
  is `RT-6`.
- **Problem:** `core.py` annotates `__pyrolyze_ctx: PlainCallRuntimeContext`
  under `from __future__ import annotations`, so pyrolyze never injects the
  runtime context. `use_grip(G)`, `use_grip_app_context()` and
  `use_grip_child_context("x")` without `ctx` raise
  `RuntimeError: … requires a pyrolyze plain-call runtime context` in every
  real render. Only the explicit form `use_grip(grip, ctx)`, which the demo and
  the user guide use, works. Tests miss it because they pass a
  `FakeRuntimeContext` by keyword
  (`grip-pyrolyze/tests/test_use_grip.py:109`, `:143`, `:162`).
- **Reproduction** (session installed the way the demo does):
  ```python
  @pyrolyze
  def leaf():
      value = use_grip(G)            # no ctx
      seen.append(value)
  @pyrolyze
  def helpers():
      ambient_ctx = use_grip_app_context()
      child = use_grip_child_context("pane")
  @pyrolyze
  def pushed():
      push_grip_context("pane", leaf)
  ```
  ```
  ambient FAILED: use_grip() requires a pyrolyze plain-call runtime context
  helpers FAILED: use_grip_app_context() requires a pyrolyze plain-call runtime context
  pushed FAILED: use_grip_child_context() requires a pyrolyze plain-call runtime context
  ```
- **Fix direction:** fix `RT-6` (or annotate with `SlotRuntimeContext`) and add
  one real-render test per hook.

### GP-2 — `push_grip_context` cannot work even with `GP-1` fixed

- **Severity:** Blocker. **Evidence:** Scripted.
- **Where:** `grip-pyrolyze/src/grip_pyrolyze/core.py:103-104`.
- **Problem:** the component pops `__pyrolyze_ctx` out of its own `**kwargs`,
  which the runtime never supplies to components, then passes that `None`
  explicitly to `use_grip_child_context`. The compiler leaves that call as a
  plain call, so nothing is injected. With the annotation renamed in memory,
  `ambient` and `helpers` pass and `pushed` still fails. The only test is a
  `hasattr` check (`grip-pyrolyze/tests/test_package_import.py:6`).
- **Fix direction:** write `next_ctx = use_grip_child_context(context_name)` as
  an ordinary slotted call, or drop `push_grip_context`, `GRIP_LOCAL_CONTEXT`
  and `use_grip_app_context` from 0.1.0.

### GP-3 — `import grip_pyrolyze` fails in a fresh interpreter

- **Severity:** Blocker. **Evidence:** Re-run.
- **Where:** `grip-pyrolyze/src/grip_pyrolyze/__init__.py:3`.
- **Problem:** `core.py` is `#@pyrolyze`-marked, but nothing installs the
  import hook before it loads. The guide documents "import pyrolyze first"
  (`grip-pyrolyze/docs/UserGuide.md:187-190`); the README, which is the PyPI
  page, does not. The package's own tests pass only because pyrolyze's pytest
  plugin installs the hook.
  ```
  > python -c "from grip_pyrolyze import use_grip"
  Exception: pyrolyze compiler failed
  ```
- **Fix direction:** add `import pyrolyze` as the first line of
  `grip_pyrolyze/__init__.py`.

### GP-4 — The session cannot be installed through public API, and importing has side effects

- **Severity:** Should fix. **Evidence:** Read, with the import side effect confirmed by running.
- **Where:** `grip-pyrolyze/src/grip_pyrolyze/core.py:17-18`, `:22-31`,
  `:34-46`, `:55`; `grip-py-demo/src/grip_pyrolyze_demo/main.py:35-41`;
  `grip-pyrolyze/docs/UserGuide.md:226-227`.
- **Problem:** `GRIP_PYROLYZE_SESSION_KEY`'s factory always raises, and
  `AppContextStore` has no setter, so the reference demo writes
  `store._values[...]` and `store._creation_order` directly.
  `GRIP_DEFAULT_GROK` is built at import, which starts the
  `grip-py-async-loop` thread and creates three contexts; no demo uses that
  Grok. `GRIP_LOCAL_CONTEXT` and `GRIP_CONTEXT_KEY` are two exported names for
  one key.
- **Fix direction:** ship an installer such as
  `install_grip_session(store, grok)` (or a default factory), make the default
  Grok lazy or remove it, and keep one key name.

### GP-5 — Names and signatures that will be hard to change after 0.1.0

- **Severity:** Should fix. **Evidence:** Read.
- **Where:** `grip-pyrolyze/src/grip_pyrolyze/core.py:70`, `:109-114`,
  `:141-157`, `:171-214`; `grip-py-demo/src/grip_pyrolyze_demo/ui.py:11`.
- **Problem:**
  - The stack has three unrelated public `use_grip` functions:
    `grip_core.use_grip(grok, grip, ctx)`, `pyrolyze.api.use_grip(source)` and
    `grip_pyrolyze.use_grip(grip, ctx)`.
  - `use_grip_child_context` is named like a hook, but the guide tells authors
    to call it from model code (`grip-pyrolyze/docs/UserGuide.md:68-70`).
  - `use_grip` is typed
    `(grip_key: object, ctx: GripContextLike | object | None) -> ExternalStoreRef[T | None]`
    with an unbound `T`, so checkers see neither the value type nor the grip type.
  - About 80 lines implement an undocumented duck-typed
    `lookup_grip` / `ctx.unsubscribe` protocol with no implementer in grip-core;
    it is tested only with a fake.
  - The demo imports the hook from `grip_pyrolyze.core`, making that module
    path part of the surface.
- **Fix direction:** rename or namespace before final, type
  `use_grip(grip: Grip[T], ...)`, and remove or document the `lookup_grip`
  protocol.

### GP-6 — README and guide describe behaviour the code does not have

- **Severity:** Should fix. **Evidence:** Read.
- **Where:** `grip-pyrolyze/README.md:12`, `:16`;
  `grip-pyrolyze/docs/UserGuide.md:191-193`, `:217-220`, `:262`;
  `grip-pyrolyze/dev-docs/GripPyrolyzeBootstrapApi.md:109`, `:160`.
- **Problem:**
  - The README says `use_grip` "stores each value in a … atom tap registered
    on a per-RenderContext GRIP session". The code only reads an existing grip.
    This text is the PyPI long description.
  - The README link to `docs/UserGuide.md` is relative and breaks on PyPI.
  - The guide's ambient-context section and its troubleshooting row are wrong
    given `GP-1`.
  - The guide never says `use_grip` must be the right-hand side of an
    assignment. In expression position the compiler leaves it unslotted and the
    author gets a raw `ExternalStoreRef` with no subscription.
  - The dev-doc still specifies `make_or_find_child`.
- **Fix direction:** rewrite the README paragraph and fix the guide once
  `GP-1` and `GP-2` are settled.

### GP-7 — Packaging details to settle before final

- **Severity:** Should fix. **Evidence:** Scripted (`pythonpath` import); Read (the rest).
- **Where:** `grip-pyrolyze/pyproject.toml:20-21`, `:29-31`, `:53`;
  `grip-pyrolyze/scripts/check_release.py:63`.
- **Problem:**
  - `grip-core-py>=0.1.0rc1,<0.2` and `pyrolyze>=0.1.0rc3,<0.2` accept 0.1.0
    final. Because the floors are pre-releases, the specifiers opt into
    pre-releases: pip would prefer a later `0.1.1rc1` over `0.1.0`.
  - `pythonpath = ["src"]` makes the release check's "tests against the built
    wheel" import the checkout instead of the wheel.
  - The sdist ships `uv.lock` (with `../grip-py` editable sources),
    `AGENTS.md`, the workflow, `gearu.toml` and dev-docs.
  - The `exclude-newer` exemptions cover only the three direct first-party
    packages, not their first-party transitive dependencies. A fresh release of
    one within a week of a bridge release could fail the check (Plausible).
- **Fix direction:** raise the floors to `>=0.1.0` at final, drop `pythonpath`
  or run the release tests from outside the checkout, and add an sdist include
  list.

## Demo

`grip-py-demo` holds two apps: `src/grip_py_demo` (plain PySide6 plus GRIP) and
`src/grip_pyrolyze_demo` (pyrolyze plus GRIP plus the Qt engine). In normal
mode with the network stubbed, both start, switch every tab, open the inspector
and close offscreen with no tracebacks or pending tasks.

### DEMO-1 — One failed fetch blanks the weather for 30 minutes

- **Severity:** Should fix. **Evidence:** Re-run.
- **Where:** `grip-py-demo/src/grip_pyrolyze_demo/openmeteo_taps.py:299-304`,
  `:312-323` (geocode, 30 minutes) and `:399-404`, `:412-420` (weather, 10
  minutes); identical in the `grip_py_demo` and `grip-pyrolyze-examples` copies.
- **Problem:** `on_done` turns any exception into a "no data" result, and
  `_drain_completed_fetches` caches it for the full TTL. There is no retry and
  no error state. A cancelled in-flight future on tap detach takes the same path.
  ```
  offline:  geocode calls=1 header temp=None
  back online, 12 more ticks: geocode calls=1 weather calls=0 header temp=None
  cached entry for 'sydney': {'lat': None, 'lng': None, 'label': 'Sydney'} | expires in 30 min
  ```
- **Fix direction:** do not cache failures (or cache them for seconds), and
  skip cancelled futures.

### DEMO-2 — The network stub fixture misses the pyrolyze demo

- **Severity:** Should fix. **Evidence:** Scripted.
- **Where:** `grip-py-demo/tests/conftest.py:12`, `:49-50`.
- **Problem:** the autouse fixture patches `grip_py_demo.openmeteo_taps`.
  `grip_pyrolyze_demo` imports its own byte-identical copy, so every test that
  calls `build_app_host()` issues real requests to Open-Meteo.
- **Fix direction:** delete the duplicate module (`CRUFT-24`) or patch both.

### DEMO-3 — The lock and the README do not match the project

- **Severity:** Should fix. **Evidence:** Re-run (`uv lock --check` fails in `grip-py-demo`; it passes in `grip-pyrolyze`).
- **Where:** `grip-py-demo/uv.lock:72-73`, `:118-119`;
  `grip-py-demo/README.md:25-27`, `:31-35`, `:67`, `:77`, `:82-88`;
  `grip-py-demo/pyproject.toml:8`, `:11-19`.
- **Problem:**
  - The lock records `grip-core-py 0.1.0` and `grip-pyrolyze 0.1.0`; both
    siblings are now `0.1.0rc1`. The documented
    `uv run --python 3.12 --locked grip-pyrolyze-demo` (also in
    `grip-pyrolyze/docs/UserGuide.md:8`) should therefore refuse to run.
  - The README says Python `>=3.10` with only grip-py and PySide6; pyproject
    requires `>=3.12` plus httpx, websockets, grip-pyrolyze, pyrolyze and
    pyrolyze-qt6. It also says "From the `grip-dev` workspace root", gives a
    test `PYTHONPATH` that cannot import the pyrolyze stack, and omits
    `grip_pyrolyze_demo` and the Coins tab from the layout section.
  - pyproject describes "PySide6 demo app for grip-py", leaves all first-party
    dependencies unbounded, and has no license or authors metadata.
- **Fix direction:** relock, rewrite the README around `uv sync` / `uv run`,
  and add bounds matching the bridge.

### DEMO-4 — The test suite is flaky

- **Severity:** Should fix. **Evidence:** Scripted (4 of 10 full runs fail the same test).
- **Where:** `grip-py-demo/tests/test_demo_runtime.py:144-154`; cause is `GRIP-11`.
- **Problem:** `test_default_meteo_provider_uses_real_taps_with_http_stubs`
  fails with `assert None == 24.7`. The same race leaves a weather column blank
  for good.
- **Fix direction:** fix `GRIP-11`.

### DEMO-5 — Both demos fail under asyncio debug mode

- **Severity:** Should fix. **Evidence:** Scripted (8 of 26 demo tests fail under `python -X dev`).
- **Where:** causes are `GRIP-5` and `GRIP-12`.
- **Problem:** `DemoRuntime()` raises `RuntimeError: subscribe_async requires a
  running event loop` in the plain demo, and the pyrolyze demo's Coins tab
  raises `RuntimeError: Non-thread-safe operation invoked on an event loop
  other than the current one`, followed by `coroutine '_run_stream' was never
  awaited`. In normal mode these are latent; the pyrolyze demo avoids the first
  race only because importing `grip_pyrolyze` starts the loop early.
- **Fix direction:** fix `GRIP-5` and `GRIP-12`, then run the demo tests once
  under `-X dev` in CI.

## Cruft to remove

"Unused" below means a `git grep` across `src`, `tests`, `examples`, `scripts`
and `pyrolyze_tools` of the owning repo, plus the sibling repos
(`pyrolyze-qt6`, `pyrolyze-tk`, `pyrolyze-dearpygui`, `grip-pyrolyze`,
`grip-py-demo`, `grip-pyrolyze-examples`), found only the definition unless
other users are named.

### pyrolyze: left over from the yidl-lifecycle refactor

#### CRUFT-1 — The legacy in-tree lifecycle modules

- **Where:** `pyrolyze/src/pyrolyze/lifecycle.py` (4,114 lines),
  `pyrolyze/src/pyrolyze/freezable.py` (524),
  `pyrolyze/src/pyrolyze/type_annotations.py` (83); tests
  `pyrolyze/tests/test_api_lifecycle.py` (2,198),
  `pyrolyze/tests/test_api_freezable.py` (290),
  `pyrolyze/tests/test_type_annotations.py` (58).
- **Evidence:** the one production import is
  `pyrolyze/src/pyrolyze/runtime/call_site_context.py:8`
  (`from pyrolyze.lifecycle import BindingBase`). `freezable` has no production
  importer, and `type_annotations` is imported only by `lifecycle.py`. One
  ownership chain currently mixes three `BindingBase` flavours: the legacy one
  for `CallSiteContext`, `yidl_lifecycle.bindings` for `_CallSiteCollection`
  and `_ResourceOwner`, and `yidl_lifecycle.bindings_refcount` for the
  resources. The legacy class and `bindings_refcount.BindingBase` have the same
  semantics.
- **Tested removal:** in a scratch copy, switching that import to
  `yidl_lifecycle.bindings_refcount.BindingBase`, deleting the three modules
  and their three test files, and dropping the `pyrolyze.lifecycle` row from
  `pyrolyze/tests/test_sentinels.py:15` leaves the core suite at 865 passed, 11
  skipped (Python 3.12, built wheel dependencies).
- **Also remove:** the `"src/pyrolyze/lifecycle.py" = ["E402"]` ruff ignore in
  `pyrolyze/pyproject.toml`, and
  `pyrolyze/docs/reference/Lifecycle_And_Freezable.md`, which still presents
  both modules as "the current public surface" (linked from
  `pyrolyze/docs/reference/README.md:3` and `pyrolyze/docs/README.md:31`).
  Point to the yidl-lifecycle documentation instead.
- **Decision needed:** whether any external user is promised
  `pyrolyze.lifecycle` / `pyrolyze.freezable`. Nothing in the workspace uses them.

#### CRUFT-2 — The rollout ladder is still the production class hierarchy

- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/field_only_render.py:70-157`;
  `pyrolyze/src/pyrolyze/runtime/context_lifecycle.py:61-63`; every `*_render.py`
  in `context_state_lcm/`.
- **Evidence:** a 19-deep single-inheritance chain runs from
  `_FieldOnlyRenderCompletion` to `_AdoptionRenderCompletion`, and only the
  leaf is instantiated (`context_lifecycle.py:450`). The base still contains
  "not admitted by SC2" rejections that subclasses undo one slot type at a
  time, with a lazy import in each `require_slot_type` hop.
  `component_selection_enabled` and `keyed_loop_selection_enabled` are never
  read. The other `*_enabled` flags are tested only through
  `getattr(completion, "..._enabled", False)` (`_support.py:568`,
  `app_context_override_slot_context.py:170`, `directive_slot_context.py:24`,
  `slot_expr_slot_context.py:52`, `callback_render.py:144`,
  `completion_render.py:29`) and are constant-true for the only instantiated
  class.
- **Action:** flatten into one completion class and drop the flags and stage
  names. This also fixes `RT-9`.

#### CRUFT-3 — Old code paths that only tests can reach

- **`completion is None` fallbacks:** about 60 guard sites, including
  `context_base.py:163` (`_PassScopeHandle`), `:184-196` (manual
  `txm.begin/commit/rollback`), `:83-95`; `_support.py:428-444`, `:830-837`;
  `slot_call_slot_context.py:185-186`; `leaf_slot_context.py:85-89`. Every root
  installs a completion (`context_lifecycle.py:448-450`), so these run only for
  the bare state managers built in
  `pyrolyze/tests/test_runtime_context_state_lcm_context_base.py` and the
  slot-expr test.
- **The `deactivate()` family:** `slot_context.py:35-59`,
  `slot_call_slot_context.py:369-383`, `slot_expr_slot_context.py:99-106`,
  `component_call_slot_context.py:257-267`, `:350-357`,
  `app_context_override_slot_context.py:219-229`,
  `event_handler_slot_context.py:67-80`, `render_context.py:119-123`. The sole
  non-test caller is `context_base.py:333`, which sits behind an unconditional
  reject at `:331-332`.
- **Pre-completion slot-expr staging:** `slot_expr_slot_context.py:22-26`,
  `:32-85`. Production always takes the `execution is not None` branch.
- **Action:** delete the fallbacks and move the bare-manager tests onto real
  roots. (All paths are under `pyrolyze/src/pyrolyze/runtime/context_state_lcm/`.)

#### CRUFT-4 — Facade and state-manager split residue

- **Where:** `pyrolyze/src/pyrolyze/runtime/context_state_lcm/_base.py:19-20`, `:180-184`;
  `pyrolyze/src/pyrolyze/runtime/context_lifecycle.py:70-79`, `:417-421`, `:484-495`;
  `pyrolyze/src/pyrolyze/runtime/context_state_lcm/_support.py:36-52`; about 90
  references in that layer.
- **Evidence:** contexts are now their own state managers (`owner is self`),
  but the indirection remains: the `USE_OWNER` / `USE_FACTORY` sentinels and
  `_resolve_owner_arg`; the `parent_facade`, `slot_context_facade`,
  `boundary_facade`, `owner_slot_facade`, `scheduler_root_facade`,
  `render_context_factory` and `host` parameters; wrappers such as
  `RenderContextStateMgr.mount(self, self, callback)`;
  `mark_slot_call_refresh_only` / `_mark_binding_dirty` raising "requires
  explicit facade host" (`slot_call_slot_context.py:332-335`, `:349-350`); and
  the misspelled `REFRACTOR_CLASSES` service locator with 32 "… is not
  configured" checks. Outside that layer the names appear only in
  `pyrolyze/tests/test_sentinels.py:17-18` and one `render_context_factory=` in
  `pyrolyze/tests/test_runtime_context_state_lcm_component_selection.py:106`.
- **Action:** remove the parameters and sentinels, and import classes directly
  or late-bind once.

#### CRUFT-5 — The switchable-surface shim and its markers

- **Where:** `pyrolyze/src/pyrolyze/runtime/context.py:7-15`;
  `pyrolyze/src/pyrolyze/runtime/context_lifecycle.py:5`, `:67`, `:453-461`.
- **Evidence:**
  - `context.py` copies every non-underscore global of `context_lifecycle`
    into itself, so `pyrolyze.runtime.context` exports 34 unintended names,
    including `Any`, `Callable`, `T`, `TypeVar`, `annotations`, `TESTING_ONLY`
    and all `*StateMgr` classes.
  - `__PYROLYZE_CONTEXT_IMPLEMENTATION__ = "lcm"` is read only by
    `pyrolyze/tests/test_runtime_context_switch.py`, which still exercises the
    retired `PYROLYZE_CONTEXT_IMPL` / `PYROLYZE_USE_CONTEXT_LCM` selectors.
  - `PlainCallRuntimeContext` carries a "Compatibility alias until … lands"
    comment, yet it is exported and `grip-pyrolyze` imports it (see `RT-6`).
  - `TESTING_ONLY = property` decorates `_scheduler_root` and `_owner_slot`,
    which production code depends on (`_support.py:148`, `:151`, `:367`).
- **Action:** replace the loop with an explicit `__all__` re-export, drop the
  marker and the selector tests, settle the alias name, and remove the
  `TESTING_ONLY` label.

#### CRUFT-6 — Individually dead symbols in the transactional layer

All under `pyrolyze/src/pyrolyze/runtime/` unless a full path is given.

- `context_state_lcm/_base.py:23-24` `unavailable()` ("context_bare_refactor
  state manager scaffold").
- `context_state_lcm/context_base.py:39-42` `UiSnapshotEntry`; `:198-201`
  `register_child`; `:651` the `__pyr_context_facade` kwarg.
- `context_state_lcm/render_context.py:102-103` `register_slot`; `:65`,
  `:417-422` `_mount_advertisements_by_slot` (never populated, so
  `withdraw_mount_advertisement` is a no-op); `:99-100`, `:188-189`,
  `:225-226`, `:278-279` overrides that only call `super()`.
- `context_state_lcm/app_context_override_slot_context.py:22-23`, `:30-45`
  `_empty_authored_app_context_lookup`, `_ParentAuthoredAppContextLookup`.
- `context_state_lcm/slot_call_slot_context.py:352-362` `commit_binding` /
  `rollback_binding`.
- `context_lifecycle.py:81-82` `get_kind`; `:414-415`, `:423-425`
  `_context_kind_cls`, `_mount_advertisement_cls`, `_scheduler_factory`.
- `context_state_lcm/lifecycle_adapter.py:3`, `:4`, `:12`, `:14`: the
  re-exports `binding`, `classvar`, `static` and `DEFAULT_TRANSACTION` have no
  importers.
- Unused imports: `context_state_lcm/_support.py:4` (`os`),
  `context_state_lcm/render_context.py:40`, `context_lifecycle.py:9-15`
  (`MountDirective`, `UIElement`).
- Test-only entry points in production classes:
  `context_state_lcm/context_base.py:491` `visit_slot_and_dirty`, `:620`
  `event_handler`; `context_state_lcm/render_context.py:131`
  `clear_registered_slots`; and `LeafSlotContext.invoke` / `invoke_native`
  (the compiler emits none of them).
- **Action:** delete; move test-only helpers into the tests.

### pyrolyze: runtime and API

#### CRUFT-7 — A second, test-only slot-call engine ships in the runtime and is exported

- **Where:** `pyrolyze/src/pyrolyze/runtime/slot_call_semantics.py:89-150`
  (`ExternalStoreBinding`), `:156-223` (`UseEffectBinding`), `:226-306`
  (`UseEffectAsyncBinding`), `:309-352` (`PyrolyzeMountAdvertisementBinding`);
  `pyrolyze/src/pyrolyze/runtime/slot_call_core.py:170-194`;
  `pyrolyze/src/pyrolyze/runtime/slot_expr.py:448-469`, `:572-583`, `:663-669`,
  `:726-727`, `:748-749` (the `execution is None` branches) and `:470-479`
  (executed by no test).
- **Evidence:** the only `SlotExpr(` construction in `src` is
  `context_state_lcm/context_base.py:429`, which always sets `execution`. A
  coverage run of the suite minus `tests/test_runtime_slot_expr.py` and the GUI
  files leaves 160 of 297 statements in `slot_call_semantics.py` unexecuted.
  The binding names appear only in definitions, re-exports and
  `pyrolyze/docs/reference/Public_API_Surface.md:102`, `:105`. Related dead
  items: `UseEffectRequest.phase` (`slot_call_semantics.py:51`, never read) and
  `SlotCallEvaluator.func_provider` (`slot_expr.py:546-548`).
- **Action:** delete the standalone path and the legacy bindings, or move them
  under `tests/`, and drop them from `runtime/__init__.py`.

#### CRUFT-8 — Two copies of the V1 reconciler

- **Where:** `pyrolyze/src/pyrolyze/runtime/ui_nodes.py:484-503`, `:526-574`,
  `:577-819` duplicates `pyrolyze/src/pyrolyze/runtime/mount_reconciler.py:39-293`,
  `:371-410`.
- **Evidence:** all three backend `legacy_host.py` files import
  `mount_subtree, reconcile_owner` from `pyrolyze.runtime.mount_reconciler`.
  The copy exported as `pyrolyze.runtime.reconcile_owner` is referenced only by
  `pyrolyze/tests/test_ui_reconciliation.py` and
  `pyrolyze/tests/test_runtime_trace.py`. `BackendId` (`ui_nodes.py:16`) has no
  users and omits dearpygui.
- **Action:** keep one implementation (or none, if `CRUFT-21` removes the
  legacy hosts), then apply `RT-17`.

#### CRUFT-9 — `runtime/drip.py` is an unannounced copy of grip-core's `Drip`

- **Where:** `pyrolyze/src/pyrolyze/runtime/drip.py:1-517`, exported at
  `pyrolyze/src/pyrolyze/runtime/__init__.py:59`, `:139`.
- **Evidence:** a diff against `grip-py/src/grip_core/core/drip.py` shows one
  difference (grip-core's adds a `_WeakReferenceable` base), so the copies have
  already drifted. No comment, doc or commit message says the copy is
  intentional. pyrolyze `src` calls only `get`, `next` and
  `subscribe_priority`; 210 of 372 statements (the asyncio and cross-thread
  half) are unexecuted, and pyrolyze has no `Drip` tests.
  `pyrolyze.runtime.Drip` is a different class from `grip_core.Drip`.
- **Action:** cut it to the three methods used and make it private with a
  provenance note, or depend on `grip-core-py`.

#### CRUFT-10 — Far more is exported than is supported, including aliases that are dead on arrival

- **`pyrolyze/src/pyrolyze/runtime/__init__.py:117-218`:** 100 names.
  Generated code imports 7 of them (`SlotId`, `module_registry`, `dirtyof`,
  `dm_from_dirty_state`, `slot_params`, `slot_params_dirt`,
  `LiteralFunctionProvider`), plus `keyed_loop_scope` from a submodule path
  that is not re-exported. The rest includes call-site internals, every lcm
  slot-context class, the bindings of `CRUFT-7` and the V1 reconciler helpers.
  `OverlayAppContextLookup` (`app_context.py:81-105`) has no `src` user.
  `UseEffectAsyncRequest` is exported, but there is no async-effect hook and
  `AsyncEffectHandle` is not exported.
- **`pyrolyze/src/pyrolyze/api.py`:**
  - `reactive_component` (`:294-295`, `:419`): no users in any repo.
  - `PyrolyteHandler` (`:378-379`, "Temporary compatibility alias for the
    pre-release typo"): no users, not in `__all__`, yet
    `pyrolyze/docs/user/Decorators_And_Annotations.md:21` presents it.
  - `Label` (`:373-374`): emits kind `"Label"`, which the shipped registry
    rejects (`ValueError: unsupported UIElement kind 'Label'`); used only by goldens.
  - `advertise_mount(name=...)` (`:324`): no uses, against 40 of `target=`.
  - `resolve_intrinsic_component_cast_call` and
    `resolve_intrinsic_slotted_cast_call` (`:211-224`): identical bodies,
    runtime plumbing in the author API.
  - `_pyrolyze_call_native_factory` (`:369`): set, never read.
  - Wording: "future `mount(...)`" docstrings (`:89`, `:166`); "prototype"
    (`api.py:1`, `pyrolyze/src/pyrolyze/__init__.py:1`).
- **Action:** shrink `__all__` to the supported surface, underscore the rest,
  and remove the aliases before 0.1.0.

### pyrolyze: compiler and import tooling

#### CRUFT-11 — Overlapping entry points and unreachable compiler code

- **Entry points:**
  - `pyrolyze/src/pyrolyze/compiler/import_hook.py` (shim): imported only by
    `pyrolyze/tests/unified/test_import_hook_marker.py:5`, `:18`. The pytest
    plugin imports `pyrolyze.import_hook` directly, contrary to the shim's
    docstring and `pyrolyze/AGENTS.md:91`.
  - `pyrolyze/src/pyrolyze/compiler/import_hook_cli.py` and the script
    `pyrolyze-install-import-hook` (`pyrolyze/pyproject.toml:27`): a "legacy
    alias" before the first final release; no other reference.
  - `pyrolyze/src/pyrolyze/import_hook.py:363-368` `_get_code_from_loader`
    (definition only); `:400` `PyrolyzeLoader` (alias plus the shim);
    `:394-397` `uninstall_startup_import_hook` (shim only); `:295-315`
    `install_import_hook` (tests only).
  - The marker check exists three times: `import_hook.py:26-30` (tests only),
    `pyrolyze/src/pyrolyze/importer.py:25-35` (the live one) and
    `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/eligibility.py:8-21` (dead).
  - `pyrolyze/src/pyrolyze/pyrolyze_tools/` holds one module and shares its
    name with the repo-root `pyrolyze_tools/` developer package.
  - Not cruft: `bootstrap_compiler_import_hook.py` (used by `__init__.py:3-5`)
    and `visitor.py` (a runtime graph-capture helper used by
    `testing/comprehensive_backend/visualize.py:13` and three test modules).
- **Kernel stubs exported but never called** (under
  `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/`): `plan.py:34-47`
  `allocate_slot_ids`, `build_dirty_state_schema`, `infer_result_shape`;
  `rewrite.py:343-383` `lower_component`, `lower_statement_group`;
  `validate.py:25-26` `validate_generated_signatures`; `emit.py:11-12`
  `emit_module_ast`; `eligibility.py:14-21` `should_transform_module`. Also
  unused: `builders.py:6-16` (only `copy_reason_location` is imported),
  `compiler/kernel_api.py` `AstKernel`, and `compiler/debug.py:93-97`
  `register_linecache_source` (which `CMP-4` may want to start using).
- **Unreachable lowering in `rewrite.py`:** `_lower_mount_with` `:860-921` and
  `_is_mount_call` `:2743-2745`; `mount_helper_names` is threaded through 14
  sites and read only by `_is_mount_call` (the scaffold alias at `:1794-1797`
  goes with it); `_lower_slotted_assign` `:1196-1261` is unreachable because
  `:1147` already returns whenever `:1157` could be true, and it still emits
  `ctx.call_plain(...)`, which no context class defines;
  `_is_simple_slotted_helper_call` `:1503-1512`; `legacy_container_names` has
  13 hits and is never read.
- **Prototype leftovers on the public surface:**
  `pyrolyze/src/pyrolyze/compiler/facade.py:168-221` builds `init_ir`,
  `update_ir`, `mount_ops` and `ComponentFactory` with a hooks list that is
  always empty (`detect.py:347` sets `hooks=()`);
  `DetectionResult.slotted_helpers` and `.event_boundaries`
  (`detect.py:120-134`) are never read; the raw-fallback machinery at
  `facade.py:103-131`, `:224-285`, `:319-320` is dead (see `CMP-3`).
  `compile_source` analyses every module twice (`facade.py:116`, `:135`).
  `import_hook.py` and `importer.py` are the only two files in `src` starting
  with a UTF-8 BOM.
- **Action:** delete the shim, the legacy script and the stubs; collapse the
  marker check to one function.

### pyrolyze: backends, packaging, examples, docs

#### CRUFT-12 — 38 forwarding modules plus `_compat.py`

- **Do `ENG-5` first.** The generator tools load learnings through these.
- **Where:** `pyrolyze/src/pyrolyze/backends/_compat.py:1-23` and:
  - `pyrolyze/src/pyrolyze/backends/dearpygui/` (12): `__init__`,
    `author_shape`, `author_ui`, `discovery`, `engine`, `generated_library`,
    `host`, `items`, `learnings`, `live_host`, `pyrolyze_library`, `specs`.
  - `pyrolyze/src/pyrolyze/backends/pyside6/` (8): `__init__`,
    `_generated/__init__`, `_generated/facade`, `_generated/index`,
    `box_layout`, `engine`, `generated_library`, `learnings`.
  - `pyrolyze/src/pyrolyze/backends/tkinter/` (8): `__init__`,
    `_generated/__init__`, `_generated/facade`, `_generated/index`, `engine`,
    `generated_library`, `learnings`, `tkinter`.
  - `pyrolyze/src/pyrolyze/` top level (6): `pyrolyze_dearpygui`,
    `pyrolyze_native_dearpygui`, `pyrolyze_native_pyside6`,
    `pyrolyze_native_tkinter`, `pyrolyze_pyside6`, `pyrolyze_tkinter`.
  - `pyrolyze/src/pyrolyze/unified/` (4): `dpg`, `qt`, `qt_mounts`, `tk`.
- **Evidence:** no sibling repo imports any of them, apart from the generator
  f-string in `ENG-5`. In core, 18 test files and 17 of 20 examples use the
  legacy names, as do `pyrolyze/scripts/analyze_unified_surfaces.py`,
  `pyrolyze/scripts/profile_qt_startup.py`,
  `pyrolyze/docs/user/Mount_And_Mount_Points.md` and the lazy `__getattr__` in
  `pyrolyze/src/pyrolyze/unified/__init__.py:35-51`. Fifteen are referenced by
  nothing at all. Their behaviour when a backend is absent is good (a clear
  `ModuleNotFoundError: backend 'pyrolyze-qt6' is unavailable; install pyrolyze-qt6`).
- **Action:** with no prior stable API, none is needed. Repoint core tests,
  examples and docs at the backend packages, then delete all 38 and
  `_compat.py`. If any stay for 0.1.0, keep only what the docs name
  (`backends.pyside6.generated_library`, `backends.tkinter.generated_library`,
  `unified.qt`).

#### CRUFT-13 — Test scaffolding ships in the wheel, including a second top-level package

- **Where:** `pyrolyze/pyproject.toml:75-76` (`packages.find where=["src"]`);
  `pyrolyze/src/pyrolyze_testsupport/`; `pyrolyze/src/pyrolyze/testing/`.
- **Evidence:** `pyrolyze_testsupport` (135 lines) is installed as a second
  top-level import package. Its only users are core's own tests. It exports
  misspelled names (`pyrolize_test_wrap`, `pyrolize_test_native`) and a
  module-global `LOG` list. `pyrolyze.testing` (about 4.2k lines) is absent
  from `pyrolyze/docs/reference/Public_API_Surface.md`; `pyrolyze/TODOS.md:91`
  says to document it "once the framework survives broader stress coverage". It
  contains `eval(param.default_repr, ...)`
  (`testing/generic_backend/api.py:143`) and a `dot` subprocess
  (`testing/comprehensive_backend/visualize.py:230`). Its one external consumer
  is `pyrolyze-qt6/tests/test_pyside6_host_surface_fuzz.py:24`.
- **Action:** move `pyrolyze_testsupport` under `tests/`; either exclude
  `pyrolyze.testing` from the wheel or declare it explicitly provisional.

#### CRUFT-14 — `pyrolyze.backends.common` (`CoreUiLibrary`) is dead and was scheduled for deletion

- **Where:** `pyrolyze/src/pyrolyze/backends/common/__init__.py:1-5`;
  `pyrolyze/src/pyrolyze/backends/common/generated_library.py:12-41`.
- **Evidence:** referenced only by itself, dev-docs,
  `pyrolyze/docs/design/UI_Interface_Schema.md` and
  `pyrolyze/scripts/check_unified_drift.py`, whose docstring says "Fail if
  removed `pyrolyze.backends.common` paths reappear (Phase 6.3)" and which
  currently exits 0. `pyrolyze/dev-docs/WidgetReconcilePlan.md` lists the deletion.
- **Action:** delete the package.

#### CRUFT-15 — A second, older engine and a never-imported source mirror

- **`HydoMountableEngine`:** `pyrolyze/src/pyrolyze/testing/hydo.py:744-963`
  re-implements `MountableEngine` and remounts all children on every update.
  Its only user is `pyrolyze/tests/test_hydo_mountable_engine.py` (2 tests);
  every other Hydo test uses `MountableEngine(HYDO_MOUNTABLE_SPECS)`.
- **`ui/elements.py`:** `pyrolyze/src/pyrolyze/ui/elements.py:1-174` is a
  hand-kept duplicate of `ui/elements_pyr.py`. Nothing imports it;
  `pyrolyze/tests/test_ui_element_helpers.py` only checks that the file text
  contains `@pyrolyze` and `def section(`. Its stated reason (lines 9-11, the
  hook may be disabled) no longer holds.
- **Action:** delete `HydoMountableEngine` and its test; keep one of the two
  `ui` files.

#### CRUFT-16 — Unreferenced engine methods and spec fields that nothing reads

- **Dead methods:** `pyrolyze/src/pyrolyze/backends/mountable_engine.py:268`
  `_prop_for`; `:646` `_flatten_child_attachments`; `:1168`
  `_format_standard_mount_error`; `:689` unused parameter `_parent_spec`;
  `pyrolyze/src/pyrolyze/backends/mounts.py:96-97` `capture_snapshot` /
  `restore_snapshot`.
- **Fields written by every generated catalog but read by no runtime code** in
  core or any backend: `pyrolyze/src/pyrolyze/backends/model.py:91`
  `affects_identity`; `:124` `min_children`; `:131-132` `replay_kind`,
  `prefer_sync`; `:158` `child_policy`; `:161`
  `default_child_mount_point_name`.
- **Enum members never referenced:** `model.py:46`
  `FillPolicy.TOOLKIT_DEFAULT`; `:59` `MountMutationPolicy.ANCHOR_PRESERVING`.
- **Action:** delete the dead methods; either consume or drop the unread
  fields before the spec model becomes a 0.1.0 contract shared with the backend
  wheels.

#### CRUFT-17 — Core's custom build backend and packaging rules are vestigial after the split

- **Where:** `pyrolyze/pyproject.toml:3`, `:78-79`; `pyrolyze/MANIFEST.in:1-4`;
  `pyrolyze/pyrolyze_build_backend.py`.
- **Evidence:** `validate_generated_sources` on core returns `{}`, so the
  backend is a pass-through that still forces `pyrolyze_build_backend.py` and
  `pyrolyze_tools/generated_library_publication.py` into the sdist.
  `package-data "*" = ["*.pyi", "inventory.json"]` and
  `recursive-include src *.pyi inventory.json` match no file in `src`.
- **Action:** switch core to plain `setuptools.build_meta` and drop the dead
  include rules.

#### CRUFT-18 — Duplicated examples and tracked files in an ignored directory

- **`pyrolyze/examples/`:** all 20 files byte-compile and their imports
  resolve when all three backends are installed. But 11 are copies of files in
  the backend repos' `examples/`, differing only in the legacy import line; 17
  of 20 need a backend that core does not depend on; and
  `pyrolyze/examples/studio_app.py` is a 3,334-line plain PySide6 program with
  no pyrolyze import.
- **`pyrolyze/scratch/`:** ignored at `pyrolyze/.gitignore:14`, yet
  `scratch/ast_files.txt` and `scratch/generated_hydo_library.py` are tracked.
  `pyrolyze/tests/test_generated_hydo_mountable_engine.py:13` and
  `pyrolyze/docs/design/UI_Interface_Schema.md:55`, `:206` depend on the
  latter, contrary to the `pyrolyze/AGENTS.md` rule on `scratch/`.
- **Action:** move backend examples to the backend repos; untrack `scratch/`
  and generate the Hydo library in the test.

#### CRUFT-19 — Developer docs still describe the staged rollout as current

- **Where:** `pyrolyze/dev-docs/` root holds 27 `PytoLifecyleInteg*.md`
  checkpoint documents beside the current plans;
  `pyrolyze/dev-docs/YidlLifecycleIntegrationHandoff.md` still says "Do not
  activate the normal route yet", which
  `pyrolyze/dev-docs/LifecycleCompatibilityRetirement.md` supersedes.
  `pyrolyze/TODOS.md` keeps its own "Initial Release (PyPI)" list that overlaps
  this one (for example the cache `pickle` item at `:44`, and
  `use_effect_async` at `:49-52`, which is still unexposed while
  `UseEffectAsyncRequest` is exported).
- **Action:** move the completed checkpoints under `dev-docs/history/`, and
  reconcile `TODOS.md` with this list.

### pyrolyze-qt6 and pyrolyze-tk

#### CRUFT-20 — The wheels ship generator data and a stale generated catalog

- **`pyrolyze-tk/src/pyrolyze_tk/tkinter.py`** (7,566 lines): generated, not
  hand-written. It is the old monolithic `TkinterUiLibrary`, a second class of
  that name that diverges from `_generated` (its `ttk_Entry` maps to
  `tkinter.ttk.Entry` with no `text` prop, where the grouped catalog uses
  `ValueEntry`). It is 41% of the unpacked wheel and takes 1.4 s to import. Its
  only importer is the core shim `pyrolyze/src/pyrolyze/backends/tkinter/tkinter.py:5`,
  which nothing imports.
- **`pyrolyze-qt6/src/pyrolyze_qt6/learnings.py`** (7,253 lines) and
  **`pyrolyze-tk/src/pyrolyze_tk/learnings.py`:** generator input data. Nothing
  at runtime uses them; `pyrolyze/tests/test_pyside6_lazy_catalog.py:20`
  asserts the Qt one is not loaded.
- **Action:** delete `tkinter.py` and its core shim; move both `learnings.py`
  files next to the generator, out of the wheel.

#### CRUFT-21 — `legacy_host.py` is the frozen v1 semantic host and should not ship as public API

- **Where:** `pyrolyze-qt6/src/pyrolyze_qt6/legacy_host.py` (1,349 lines);
  `pyrolyze-tk/src/pyrolyze_tk/legacy_host.py` (1,176 lines);
  `pyrolyze-tk/src/pyrolyze_tk/native_host.py:11`.
- **Evidence:** each implements seven hard-coded kinds (section, row, badge,
  button, text_field, toggle, select_field) through
  `runtime.mount_reconciler`, parallel to the spec engine. The only live
  production dependency is the Tk native host importing the private
  `_create_tk_root`. Other users: `pyrolyze-qt6/tests/test_pyside6_wrapper.py:12`,
  `pyrolyze-tk/tests/test_tkinter_wrapper.py:8-9`, and in core the shims
  `pyrolyze_pyside6.py` / `pyrolyze_tkinter.py` used by
  `pyrolyze/examples/run_grid_app.py:12-15`,
  `pyrolyze/tests/test_examples_grid_app.py:14-16`,
  `pyrolyze/tests/test_sentinels.py:46` and
  `pyrolyze/tests/backends/tkinter/test_tkinter_widget_engine.py:23`. Inside
  the Qt file, `_coerce_ui_element` (`:1320`), `run_window` (`:129`) and the
  `_render_ui_spec` / `_build_*` group (`:999-1151`) are unreferenced.
- **Action:** move `_create_tk_root` into `native_host.py`, and move both
  legacy hosts (with their tests and the core example) out of the distributions.

#### CRUFT-22 — `pyrolyze_tools/` is triplicated

- **Evidence:** `generate_semantic_library.py` (2,563 lines),
  `generate_grouped_native_command.py`, `generate_grouped_native_library.py`,
  `generated_library_publication.py`, `native_library_grouping.py` and
  `preserve_native_catalog.py` are byte-identical in `pyrolyze/pyrolyze_tools/`,
  `pyrolyze-qt6/pyrolyze_tools/` and `pyrolyze-tk/pyrolyze_tools/`;
  `pyrolyze_build_backend.py` is identical in all three repos. No drift yet.
  Each backend repo therefore carries the other toolkit's discovery code.
- **Other leftovers:** `pyrolyze-qt6/src/pyrolyze_qt6/unified_mounts.py` has no
  users in any repo and cites `dev-docs/` files that live in core;
  `pyrolyze-qt6/src/pyrolyze_qt6/native_host.py:59` and
  `pyrolyze-tk/src/pyrolyze_tk/native_host.py:65` name the old modules
  `pyrolyze_native_pyside6` / `pyrolyze_native_tkinter`;
  `pyrolyze-qt6/examples/unified_hello_pyside6.py:3-10` says "From the
  `pyrolyze` repo root" and "until a unified shell API lands".
- **Action:** keep one home for the generator (with `ENG-5` fixed), and fix
  the stale strings.

### grip-core-py

#### CRUFT-23 — Unused code and over-wide exports

- **Unused:** the whole TaskQueue plumbing has no internal or consumer caller:
  `submit_task`, `submit_weak_task` (`grip-py/src/grip_core/core/grok_impl.py:68-88`,
  `graph.py:227-232`, `context.py:74-80`), `TaskQueue.submit_weak_owner`
  (`task_queue.py:159`), `cancel_scheduled_flush` (`:219`), `get_task_queue`;
  yet `TaskQueue`, `TaskHandle` and `TaskHandleHolder` are top-level exports.
  `IGripResolver` (`tap_resolver.py:14-23`) and `QueryEvaluator._all_inputs`
  (`query_evaluator.py:259`) have no references; `QueryEvaluator.evaluate`
  (`:182`) is never called, tests included; `QueryBuilder.oneOf/anyOf`
  (`query.py:81-93`), `GripContext.kind` (`context.py:36`) and `get_last_seen`
  (`graph.py:224`) have no callers; `purge_dangling_drips` (`graph.py:419-420`)
  is a stub that purges nothing.
- **API surface:** `FunctionTapComputeArgs.__getattr__`
  (`function_tap.py:40-45`) is a "legacy compute(ctx)" shim in a first release.
  `GraphDumpNodeDrip.value` duplicates `value_preview`
  (`graph_dump.py:352-353`). The top level exports internals nobody imports
  (`GrokImpl`, `GrokProtocol`, `SimpleResolver`, `Resolver`, `MatchedTap`,
  `EvaluationDelta`, `TapAttribution`, `GraphDumpKeyRegistry`), while
  `GraphSanity`, returned by a public method, is not exported. Writing a custom
  tap requires the private `self._producer`; the demo does this.
- **Stale strings:** `errors.py:1` ("for grip-py"); `grip.py:38` ("The first
  version of grip-py only registers grip keys (not taps)", now false).
- **Not cruft:** `core/grok.py` and `core/tap.py` are re-export shims that
  `core/__init__.py` and the tests use; `core/errors.py` holds `DuplicateGrip`,
  which is used.
- **Action:** delete the unused items, trim `__all__` to what is documented,
  and fix the docstrings.

### Demo repositories

#### CRUFT-24 — Copied modules and dead code in `grip-py-demo`

- **Evidence:** `constants.py`, `openmeteo_taps.py` and `taps.py` are
  byte-identical between `grip-py-demo/src/grip_py_demo` and
  `grip-py-demo/src/grip_pyrolyze_demo`.
  `grip-py-demo/src/grip_pyrolyze_demo/controller.py` is dead (`RuntimeBridge`
  is used only by `grip_py_demo/ui.py` and `tests/test_runtime_bridge.py`).
  `grip-py-demo/src/grip_pyrolyze_demo/coin_scopes.py:5-11` imports from
  `grip_py_demo`, which loads the whole plain demo (two worker threads and a
  second grip registry). The wall-clock fix exists only in
  `grip_pyrolyze_demo/demo_runtime.py:307`; `grip_py_demo/demo_runtime.py:360`
  still adds one simulated second per timer tick.
- **Action:** move taps, constants and coin taps into one shared module and
  delete `grip_pyrolyze_demo/controller.py`.

#### CRUFT-25 — `grip-pyrolyze-examples` is superseded, and harmful if published

- **Where:** `grip-pyrolyze-examples/pyproject.toml:11`, `:20`, `:26`, `:45`;
  `grip-pyrolyze-examples/README.md:6`;
  `grip-pyrolyze-examples/.github/workflows/publish.yml:15-19`, `:49`.
- **Evidence:** it is a frozen pre-Coins snapshot of the plain-PySide6
  `grip_py_demo`. It contains no pyrolyze code and has no pyrolyze dependency;
  the real pyrolyze demo is `grip-py-demo/src/grip_pyrolyze_demo`. It installs
  into the `grip_pyrolyze` import namespace, so its only test fails wherever
  `grip-pyrolyze` is also installed editable
  (`ModuleNotFoundError: No module named 'grip_pyrolyze.examples'`). It
  declares the console script `grip-pyrolyze-demo`, the same name
  `grip-py-demo` uses for a different app. Its publish workflow uses unpinned
  actions and runs no checks. Closing the app leaves the Grok open with 10
  pending subscription tasks.
- **Action:** archive it and detach it from the workspace, or rebuild it as a
  thin package that depends on the real demo.

## Release hygiene

### REL-1 — The pyrolyze README is the PyPI page and is stale

- **Where:** `pyrolyze/README.md:9-13`, `:41-49`, `:120`, `:124-126`.
- **Problem:** it says the package version "is currently a local split
  candidate (`0.0.0+backends.split`)". Install instructions use sibling
  checkouts only (`uv pip install -e . -e ../pyrolyze-qt6`) and a POSIX venv
  path; there is no `pip install pyrolyze pyrolyze-qt6`. It mentions an
  "optional `dpg` extra" that does not exist (only `test` does), lists
  `pyrolyze-appkit` as a backend distribution, and calls
  `examples/grid_app.py` a "packaged example" although examples are not in the
  wheel. It never says the import hook must be active, and the minimal example
  has no runnable entry (see `RT-15`). Relative doc links do not resolve on PyPI.
- **Action:** rewrite for an installed-from-PyPI reader: install line, how the
  hook gets enabled, one runnable example per backend.

### REL-2 — pyrolyze user docs lag the code

- **Problem:**
  - `pyrolyze/docs/user/Mount_And_Mount_Points.md:45-46`, `:83`, `:100`, `:185`
    import from `pyrolyze.backends.pyside6.generated_library` /
    `pyrolyze.backends.tkinter.generated_library`;
    `pyrolyze/docs/user/Building_A_UI_Library.md:16-17` and
    `pyrolyze/docs/overview/System_Map.md:34-35` point at
    `src/pyrolyze/pyrolyze_pyside6.py` / `pyrolyze_tkinter.py`, now 5-line shims.
  - `pyrolyze/docs/reference/Public_API_Surface.md:100-105` lists
    `PlainCallResult`, `CompValue` and `PlainCallSlotContext`; none exists in
    `pyrolyze.runtime`. The hook lists at `:69-76` and
    `pyrolyze/docs/user/Hooks_And_State.md:6-13` omit `use_app_context`.
  - `pyrolyze/docs/user/Decorators_And_Annotations.md:8`,
    `pyrolyze/docs/user/Components_Containers_And_Function_Semantics.md:12` and
    `pyrolyze/docs/reference/Glossary.md:28` say slotted helpers lower through
    `call_plain(...)`; all goldens emit `slot_expr(...)`.
  - `pyrolyze/docs/user/Examples.md:24-27` cites three test files that are not
    in the repo; `:28` and `pyrolyze/docs/overview/What_Is_PyRolyze.md:15-16`
    mention backend extras that do not exist.
  - `pyrolyze/docs/user/Building_A_UI_Library.md:8` names `runtime/ui_nodes.py`
    as the reconciler; the backends use `runtime/mount_reconciler.py`.
  - `pyrolyze/docs/design/Loader_And_Import_Hook.md:15`, `:29`, `:52-53` says
    the hook is opt-in, does not run transformed code and is "not wired into
    Python's `__pycache__`". All three are now false.
  - No user doc states a threading contract or the effect-failure policy
    (`RT-3`, `RT-4`).
- **Action:** one docs pass against `__all__` and `pyproject.toml`.

### REL-3 — pyrolyze metadata and dependency pins

- **Where:** `pyrolyze/pyproject.toml:9`, `:14-18`.
- **Problem:** the summary is "PyRolyze compiler/runtime reboot". There are no
  `urls`, `classifiers` or `authors`. `compat-sentinel==0.1.2` is an exact pin
  in a library. `yidl-lifecycle>=0.1.0` has no upper bound, while every other
  first-party pin is capped below 0.2. The built wheel's suite does pass
  against `yidl-lifecycle==0.1.0` (which resolves astichi 1.1.3 and yidl
  0.1.0), so the floor is honest.
- **Action:** fix the summary, add URLs and classifiers (3.12 to 3.15), and
  cap `yidl-lifecycle` below 0.2.

### REL-4 — pyrolyze-qt6 and pyrolyze-tk README and metadata

- **Where:** `pyrolyze-qt6/README.md:7`; `pyrolyze-tk/README.md:9`;
  `pyproject.toml:6-14` in both.
- **Problem:** both READMEs say "The unpublished candidate is pinned to core
  `0.0.0+backends.split`"; the real pin is `pyrolyze>=0.1.0rc3,<0.2`. There is
  no `pip install` line, no import for `get_unified_native_library` and no
  usage example. Neither pyproject has classifiers, project URLs, authors or
  keywords. `frozendict` (`_generated/facade.py:5` and `learnings.py:5` in
  both) and `compat_sentinel` (Qt `legacy_host.py:9`) are imported directly but
  arrive only transitively through pyrolyze. The `PySide6>=6.7,<7` lower bound
  is never exercised, and the generating PySide6 version is not recorded.
- **Action:** rewrite both READMEs, add classifiers and URLs, declare
  `frozendict`, and add one release-check leg at the minimum PySide6.

### REL-5 — grip-core-py packaging and README

- **Where:** `grip-py/pyproject.toml:13`, `:16-21`, `:42-45`; `grip-py/README.md:1-3`, `:77`, `:97`.
- **Problem:** the PyPI summary is "Python runtime package scaffold for GRIP."
  and the README opens "`grip-py` is the Python package repository for GRIP
  runtime work". The README has no core quick-start, does not say that
  `drip.subscribe` callbacks run on the `grip-py-async-loop` thread after the
  first call, nor that `grok.close()` exists, and points at files in other
  repos. There is no SPDX `license` field (classifier only) and no
  Python-version classifiers. The sdist ships `AGENTS.md`, `RELEASE.md`,
  `gearu.toml`, `uv.lock`, the workflow, `scripts/check_release.py` and
  `.gitignore`.
- **Action:** rewrite the description and README intro, add
  `license = "LGPL-2.1-or-later"` and classifiers, and restrict the sdist to
  `src`, `tests`, `README.md`, `LICENSE` and `pyproject.toml`.

### REL-6 — No wheel ships `py.typed`

- **Problem:** `pyrolyze`, `pyrolyze-qt6`, `pyrolyze-tk`, `grip-core-py` and
  `grip-pyrolyze` are fully annotated, and the backend wheels ship a
  `facade.pyi` (474 KB for Qt), but none has a `py.typed` marker, so type
  checkers ignore all of it.
- **Action:** add `py.typed` to each package and include it in package data.

### REL-7 — The release gates do not test what the metadata promises

- **Where:** `scripts/check_release.py:18` in all five release repos;
  `pyrolyze/pyproject.toml` `[tool.pyrolyze.test-matrix]`;
  `pyrolyze/scripts/check_release.py:20-34`, `:43`;
  `grip-py/scripts/check_release.py:19-20`.
- **Problem:**
  - `PYTHONS = ('3.12', '3.13', '3.14')` everywhere, while the pyrolyze test
    matrix lists 3.15, the version that just needed a hook fix.
  - The pyrolyze check forces `PYTHONDONTWRITEBYTECODE=1`, so the pyc path
    behind `CMP-5`, `CMP-7` and `CMP-12` never runs, and its installed-wheel
    smoke test uses `load_transformed_namespace`, not the import hook.
  - `grip-core-py` declares `requires-python = ">=3.10"` but is tested on 3.12
    and later; its only Qt-viewer test is skipped in every release run because
    PySide6 is not in `TEST_REQUIREMENTS`, although the workflow installs xvfb.
  - `pyrolyze/scripts/invalidate_import_hook_cache.py:29`, `:73-79`,
    `:102-108`, `:209-211`: the default `transformer` mode touches a compiler
    file's mtime, but the fingerprint is a content hash, so it invalidates nothing.
  - `pyrolyze/tests/test_compiler_import_hook_bootstrap.py:11` has a
    module-level `pytest.mark.skip`, leaving the bootstrap path with no active test.
  - `grip-pyrolyze`'s gate imports the checkout, not the wheel (`GP-7`).
- **Action:** add 3.15 to every gate, add one hook-path smoke import with
  bytecode writing on, and either test 3.10/3.11 for grip-core or raise
  `requires-python`.

### REL-8 — Tests read files outside `tests/`, and the sdist ships tests it cannot run

- **Where:** `pyrolyze/tests/unified/test_mount_keys_and_coverage.py:24-25`, `:36-37`.
- **Problem:** two tests read `pyrolyze/dev-docs/widget-reconcile/*.json`, so
  the suite fails from any tree without `dev-docs/`. The pyrolyze sdist
  includes 128 files under `tests/` (the `test_*.py` modules) but not
  `tests/data`, `conftest.py` or the helper modules.
- **Action:** move the JSON fixtures under `tests/data/`, and either ship the
  whole test tree in the sdist or none of it.

### REL-9 — Leftover names from renames

- **Problem:** `grip-py` used as the product name where the distribution is
  now `grip-core-py`: `grip-py-demo/README.md:3`, `:26`, `:34`;
  `grip-py-demo/pyproject.toml:8`;
  `grip-pyrolyze/dev-docs/GripPyrolyzeBootstrapApi.md:6`; several docstrings;
  the thread name `grip-py-async-loop`
  (`grip-py/src/grip_core/core/async_loop.py:26`). `grip-dev` at
  `grip-py-demo/README.md:31`. "submodule root" at `grip-py/AGENTS.md:12`,
  `grip-pyrolyze/AGENTS.md:12` and `grip-pyrolyze-examples/AGENTS.md:12`. The
  publish-workflow comments about Tk in `grip-py/.github/workflows/publish.yml`
  are copied from a sibling repo.
- **Clean:** no `grip_py`, `grippy`, bare `import grip` / `from grip import`,
  `pyrolyze.backends.pyside6` or `pyrolyze_pyside6` remains in the grip repos
  or the demos.
- **Action:** one sweep over prose.

### REL-10 — Attribution trailers in published history

- **Problem:** some commits already pushed and under release tags carry
  `Co-Authored-By` trailers naming an AI assistant. This conflicts with the
  no-attribution rule. Trailer lines per repository at review time, against
  total commits: `pyrolyze` 8 of 328, `pyrolyze-qt6` 7 of 9, `pyrolyze-tk` 7 of
  10, `grip-py` 5 of 28, `grip-pyrolyze` 11 of 19, `grip-py-demo` 4 of 17,
  `grip-pyrolyze-examples` 2 of 6, `yidl-lifecycle` 2 of 35.
- **Action:** decision only. Removing them means rewriting published history
  and moving release tags, which the release rules forbid.

## Checked and found sound

- **pyrolyze transactions:** rollback of managed state and candidate resources
  (a failing render that adds or removes keyed children leaves committed UI,
  effects and subscriptions untouched; retry is clean; nothing leaks or
  double-closes across six passes); explicit-refcount versus GC ownership
  bridging; `_RenderAttempt` / `_LocalRenderScope` identity fencing; nested
  flush from an effect while a flush is running; invalidations arriving
  mid-render or mid-commit; event-handler selection and retirement; override
  publication ordering; keyed-loop scope and `break` handling.
- **pyrolyze runtime:** external-store subscriptions (one subscribe across
  parent rerenders, unsubscribe on unmount); effect ordering (cleanups before
  setups, each cleanup once, no churn on keyed reorder); duplicate keyed-loop
  keys raise `DuplicateKeyError` and the next render recovers; reconciler child
  ordering over 3,000 random insert/move/remove sequences.
- **pyrolyze compiler:** the `v3_14` kernel emits byte-identical lowered source
  on 3.12, 3.13, 3.14 and 3.15 for the golden inputs; `ast.unparse` round trips
  are stable across those versions for f-strings, `match`, PEP 695/696,
  `except*`, t-strings and walrus; invalidation on source change, compiler
  change and Python version works; BOM, CRLF and latin-1 sources import; the
  `.pth` installer refuses to run outside a venv.
- **pyrolyze backends core:** forwarder behaviour when a backend is absent;
  `unified/factory.py` errors; `lazy_library.py` (locking, all-or-nothing group
  validation, failure caching); advert routing and keyed child reuse.
- **pyrolyze-qt6 / pyrolyze-tk:** lazy catalog loading; all 105 Qt mounted
  types resolve on PySide6 6.12.0; box-layout reorder and removal; handler
  lifecycle on normal paths; Tk pack reorder, Notebook and Panedwindow
  ordering; the release workflow (SHA-pinned actions, verify before publish,
  trusted publishing).
- **grip-core-py:** the rename is complete in code; Qt import guard and the
  `debug` extra; exports cover everything consumers import; README examples
  run; evaluator tie-breaks and task-queue order match the reference;
  nearest-first provider resolution and cycle rejection.
- **grip-pyrolyze with explicit `ctx`:** two uses of one grip give two
  subscriptions; changing the ctx or grip argument moves the subscription; a
  failed render leaves no subscription behind; unmount drops everything; no
  value is missed between first read and subscribe.
- **Demos:** entry points match; httpx timeouts are set; nothing blocks the UI
  thread on the network; no secrets, API keys or absolute paths.

## Test results at review time

| Suite | Environment | Result |
| --- | --- | --- |
| pyrolyze core, built wheel | Python 3.12, `yidl-lifecycle==0.1.0`, no backends, legacy lifecycle test file excluded | 884 passed, 11 skipped |
| pyrolyze core, built wheel | Python 3.13 and 3.15, latest published dependencies | 991 passed, 13 skipped; 2 failed only because the test tree was exported without `dev-docs/` (`REL-8`) |
| pyrolyze full | Python 3.14, Qt, Tk and DearPyGui backends installed | 1,115 passed, 2 skipped |
| pyrolyze-qt6 | Python 3.14, PySide6 6.12 | 30 passed |
| pyrolyze-tk | Python 3.14, Tk 9.0 | 23 passed |
| grip-core-py | Python 3.12 | 148 passed, 1 skipped (PySide6 absent) |
| grip-pyrolyze | Python 3.12 | 12 passed |
| grip-py-demo | Python 3.12 | 26 tests; 6 of 10 full runs pass (`DEMO-4`) |
| grip-pyrolyze-examples | Python 3.12 | 1 test; fails where `grip-pyrolyze` is also installed (`CRUFT-25`) |

Not exercised: live network, PyInstaller and zipapp packaging, PySide6 6.7,
Tk 8.6, non-Windows platforms, and Python 3.10/3.11 for `grip-core-py`.
