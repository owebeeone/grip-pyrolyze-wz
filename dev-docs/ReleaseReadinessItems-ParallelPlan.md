# Release Readiness: Parallel Execution Plan

Recorded: 2026-12-06. Status: executed 2026-12-06 (slots disposed; see the readiness list). Plan for working through
[ReleaseReadinessItems.md](ReleaseReadinessItems.md) with as many agents in
parallel as the file footprint allows. Paths are relative to the workspace root.

The work is split into **lanes**: a lane is the group of items one agent works
through in order, owning a fixed set of files. Lanes run inside **slots**. A
slot is one `gwz local clone` of the workspace, with everything on `main`, that
hosts several agents at once: at most one agent per member repository. Member
repositories are separate Git repositories, so agents in different repositories
of the same slot do not interfere. A slot is needed only to run two agents in
the *same* repository at the same time, so the number of slots is the highest
number of concurrent agents in any one repository, not the number of lanes.

Lanes are grouped into three waves, but a lane may start as soon as the
specific lanes it depends on have merged ("rolling waves"); the wave number is
only the earliest point it can run.

| Wave | Lanes | Slots | Purpose |
| --- | --- | --- | --- |
| 0 | integrator only | 1 (pilot) | owner decisions, verify already-fixed items, pilot one slot |
| 1 | 19 (L01–L19), 17 agents at once | 10 | bug fixes, each with a red regression test first |
| 2 | 10 (L20–L29) | 7 | refactors and cruft removal on files wave 1 fixed; catalog regeneration; API follow-ups |
| 3 | 10 (L30a–L38) + integrator | 5, then 1 for the docs lane | packaging, docs, release hygiene, per repository |

Disk: the workspace is about 3.9 GB, of which about 3.6 GB is virtual
environments and build output, so a slot costs about 4 GB. Ten slots need
about 40 GB; the volume had 324 GB free when this plan was written.

## Principles

- **Slot isolation.** Agents work in slots (`../grip-pyrolyze-wz-<slot>`,
  created with `gwz local clone`), all on `main`, with no lane branches. A slot
  hosts at most one agent per repository. Nothing is edited in the main
  workspace except by the integrator.
- **Dependent repositories never share a slot with their dependency's agent.**
  `pyrolyze-qt6`, `pyrolyze-tk`, `grip-pyrolyze` and `grip-py-demo` run their
  tests against the slot's copy of `pyrolyze` (and `grip-pyrolyze` and
  `grip-py-demo` against its `grip-py`). An agent in one of those repositories
  is placed in a slot where nobody is editing the repositories it depends on, so
  it never tests against half-finished work. `pyrolyze` and `grip-py` do not
  depend on each other and can share a slot.
- **Strict file ownership.** A lane edits only the files listed as its own. If
  it finds it needs another file, it stops and reports to the integrator rather
  than editing it. New regression tests go in files the lane owns, or in new
  test files named for the lane (for example
  `pyrolyze/tests/test_rr_l01_scheduler.py`).
- **TDD.** For every bug item: write the red test first, confirm it fails,
  fix, run the repo's full suite (`pyrolyze/AGENTS.md`). Do not change public or
  runtime semantics to pass a test unless the owner decision for that item
  allows it.
- **Commits.** One commit per item per repository, made with
  `gwz --target <member> commit`, with a message that describes only that
  repository's change and cites the item ID. No attribution trailers. Lanes do
  not commit the workspace root; the integrator records member commits in the
  lock.
- **No releases.** No version bumps, tags, `gearu release` or publishing inside
  this plan. Release candidates are cut afterwards with the owner's go-ahead.
- **Pushes happen only at integration points**, by the integrator.
- **Owner decisions never block a lane from starting.** If a decision has not
  been answered when its lane reaches that step, the lane applies the
  recommended default below and says so in the commit message.

## Wave 0 — integrator

### 0.1 Owner decisions

Answer any of these to override the default. Lanes not listed here have no
decision to wait for.

| # | Item(s) | Question | Recommended default | Lane / step |
| --- | --- | --- | --- | --- |
| D1 | RT-4 | Keep the "quarantine" that disables a root after any effect/subscription error? | Latch only when publication is uncertain; otherwise raise once, stay usable, chain the original exception | L02 (whole lane) |
| D2 | RT-6, CRUFT-5 | Public name for the hook runtime context | Match by resolved class so both names work; keep `PlainCallRuntimeContext` as a supported name and drop the "compatibility alias" comment | L03 step RT-6 |
| D3 | RT-8 | Default deps for `use_memo` / `use_effect` | `use_memo` requires `deps`; `use_effect` with `deps=None` runs every render | L03 step RT-8 |
| D4 | RT-18 | Keep `PYROLYZE_ENV=prod` behaviour switch? | Remove it; one behaviour | L20 step RT-18 |
| D5 | CMP-3 | Keep `PYROLYZE_ENABLE_RAW_FALLBACK`? | Remove it | L09 step CMP-3 |
| D6 | CMP-13 | Should the pytest plugin keep auto-loading everywhere? | Keep auto-load, make the finder cheap (read two lines as bytes), guard the `.pth` line, document `-p no:pyrolyze` | L10 step CMP-13 |
| D7 | CRUFT-1 | Is `pyrolyze.lifecycle` / `pyrolyze.freezable` promised to anyone? | No; delete | L06 |
| D8 | CRUFT-12 | Delete all 38 forwarding modules? | Yes | L23 |
| D9 | CRUFT-13 | Is `pyrolyze.testing` public? | Keep it in the wheel, marked provisional; move `pyrolyze_testsupport` under `tests/` | L30b |
| D10 | CRUFT-16 | Drop the unread spec-model fields? | Keep the fields for 0.1.0 (no catalog regeneration); delete dead methods and enum members only | L25 |
| D11 | CRUFT-20 | Move `learnings.py` out of the backend wheels? | Keep them in the wheels for 0.1.0; delete `pyrolyze_tk/tkinter.py` | L33, L34 |
| D12 | CRUFT-21, QT-6 | Remove the legacy semantic hosts? | Yes, from both distributions | L32 |
| D13 | CRUFT-22 | Single home for the generator tools | Core repo `pyrolyze/pyrolyze_tools/`; backends keep only the build-time modules their build backend imports | L35 |
| D14 | CRUFT-25 | Archive `grip-pyrolyze-examples`? | Archive on GitHub and `gwz repo detach` it | integrator, wave 3 |
| D15 | TK-1 | Kind names after dropping Tix | Drop Tix and `_dummy*`; pin the three public names (`tkinter_LabelFrame`, `tkinter_PanedWindow`, `scrolledtext_ScrolledText`) | L27 |
| D16 | QT-5, TK-2 | Implement or drop the broken unified controls? | Implement value ranges, combo order, tabs, toolbar/splitter; drop `scroll_panel` and `menu_bar` from `TkUx` for 0.1.0 | L26, L14 |
| D17 | GP-2 | Fix or drop `push_grip_context`? | Fix it | L18 step GP-2 |
| D18 | GP-4 | Public way to install the GRIP session | Add `install_grip_session(store, grok)`; make `GRIP_DEFAULT_GROK` lazy; keep one key name | L29 |
| D19 | GP-5 | Renames before the API freezes | Keep `grip_pyrolyze.use_grip`; type it as `use_grip(grip: Grip[T], ...)`; remove the `lookup_grip` protocol; keep `use_grip_child_context` | L29 |
| D20 | REL-7 | grip-core-py `requires-python` | Raise to `>=3.12` | L36 |
| D21 | REL-3 | Cap `yidl-lifecycle` below 0.2? | Yes | L30a |
| D22 | REL-10 | Rewrite history to drop attribution trailers? | No; leave published history | none |

### 0.2 Already resolved — verify and tick

Commits that landed after the readiness list was written cover these. The
integrator re-runs the check and ticks the box; no lane needed.

| Item | Landed in | Check |
| --- | --- | --- |
| RT-3 | `pyrolyze` `ffd47ce` | `pyrolyze/tests/test_context_graph_phase8_scheduler.py` passes; worker-thread burst reproduction no longer wedges. Setters called from worker threads still race (that is RT-5, lane L03). |
| GRIP-11 | `grip-py` `8bf9632` | `grip-py/tests/core/test_base_tap_behavior.py` passes |
| DEMO-4 | `grip-py` `8bf9632` | `grip-py-demo` suite passes 10 runs in a row |
| DEMO-3 (lock half) | `grip-py-demo` `5cb427c` | `uv lock --check` passes in `grip-py-demo`; README half stays with L19 |

### 0.3 Pilot

Run L07 (docs only, lowest risk) first, alone, in its slot `rr-w1-s10`, through
the full integration protocol below: create the slot, rebuild its environments,
commit, merge back with `gwz merge --remote`, gate, record the lock, dispose.
Confirm two things before starting the other slots: how `gwz merge --remote`
treats the slot's lock file, and whether it merges a slot while another agent in
that slot still has uncommitted work. If it refuses, slots are merged only when
all their agents are at a commit boundary. Then take a snapshot:
`gwz snapshot rr-wave1-start`.

## Lanes

Effort: XS < 1 h, S ≈ half a day, M ≈ a day, L ≈ 2–3 days, XL ≈ a week (one agent).
"After" lists the lanes that must be merged before this lane starts.

### Wave 1

| Lane | Repo | Items in order | After | Effort |
| --- | --- | --- | --- | --- |
| L01 `rt-scheduler` | pyrolyze | RT-1, RT-2, RT-10, RT-13 | — | M |
| L02 `rt-completion-failure` | pyrolyze | RT-4 | — | M |
| L03 `rt-hooks` | pyrolyze | RT-5, RT-6, RT-7, RT-8, RT-14, RT-15 | — | L |
| L04 `rt-trace-appctx` | pyrolyze | RT-16 | — | XS |
| L05 `rt-container-ids` | pyrolyze | RT-11 | — | S |
| L06 `legacy-lifecycle` | pyrolyze | CRUFT-1 | — | S |
| L07 `pyrolyze-devdocs` (pilot) | pyrolyze | REL-8, CRUFT-19 | — | S |
| L08 `compiler-rewrite` | pyrolyze | CMP-1, CMP-2, CMP-9, CMP-8, CMP-6 | — | L |
| L09 `compiler-diagnostics` | pyrolyze | CMP-3, CMP-10 | — | M |
| L10 `import-hook` | pyrolyze | CMP-11, CMP-4, CMP-12, CMP-7, CMP-5, CMP-13, CMP-14 | — | L |
| L11 `mount-engine` | pyrolyze | ENG-2, ENG-1, ENG-3, ENG-4, ENG-7, ENG-8 | — | L |
| L12 `generator-tools` | pyrolyze, pyrolyze-qt6, pyrolyze-tk | ENG-5, ENG-6, generator halves of QT-1 and QT-5 | — | M |
| L13 `qt6-engine` | pyrolyze-qt6 | QT-3, QT-4, Qt half of ENG-7 | — | M |
| L14 `tk-engine` | pyrolyze-tk | TK-3, TK-2, Tk half of ENG-7 | — | M |
| L15 `grip-graph` | grip-py | GRIP-1, GRIP-4, GRIP-8, GRIP-14, GRIP-9 | — | M |
| L16 `grip-taps` | grip-py | GRIP-6, GRIP-3, GRIP-5, GRIP-10, GRIP-13 | — | L |
| L17 `grip-loop-matcher` | grip-py | GRIP-12, GRIP-2, GRIP-15 | — | M |
| L18 `grip-bridge-fixes` | grip-pyrolyze | GP-3, GP-1, GP-2 | — | S |
| L19 `demo` | grip-py-demo | CRUFT-24, DEMO-1, DEMO-2, DEMO-3 (README) | — | S |

### Wave 2

| Lane | Repo | Items in order | After | Effort |
| --- | --- | --- | --- | --- |
| L20 `lcm-cruft` | pyrolyze | CRUFT-2 (fixes RT-9), CRUFT-3, CRUFT-4, CRUFT-6, RT-12, RT-18 | L01, L02, L03, L05, L06 | XL |
| L21 `runtime-surface` | pyrolyze | CRUFT-7, CRUFT-9, CRUFT-5, CRUFT-10 | L03, L04, L06 | M |
| L22 `reconciler-dedupe` | pyrolyze | CRUFT-8, RT-17 | L03 | S |
| L23 `forwarders` | pyrolyze | CRUFT-14, CRUFT-12, ENG-9, ENG-10, CRUFT-18 | L11, L12 | L |
| L24 `compiler-cruft` | pyrolyze | CRUFT-11 | L08, L09, L10 | M |
| L25 `mount-engine-cruft` | pyrolyze | CRUFT-16 | L11 | S |
| L26 `qt6-catalog` | pyrolyze-qt6 | QT-2, QT-1, QT-5 | L12, L13 | L |
| L27 `tk-catalog` | pyrolyze-tk | TK-1 | L12, L14 | M |
| L28 `grip-followups` | grip-py | GRIP-7, CRUFT-23 | L15, L16, L17 | M |
| L29 `grip-bridge-api` | grip-pyrolyze, grip-py-demo | GP-4, GP-5, GP-6 | L18, L19 | M |

### Wave 3

| Lane | Repo | Items in order | After | Effort |
| --- | --- | --- | --- | --- |
| L30a `pyrolyze-packaging` | pyrolyze | CRUFT-17, REL-3, REL-6 (lead), REL-7 (lead), REL-1 | L06, L10, L24 | M |
| L30b `pyrolyze-test-scaffolding` | pyrolyze | CRUFT-15, CRUFT-13 | L20, L21, L23 | M |
| L31 `pyrolyze-docs` | pyrolyze | REL-2 | all pyrolyze code lanes (L01–L11, L20–L25, L30b) | M |
| L32 `legacy-hosts` | pyrolyze, pyrolyze-qt6, pyrolyze-tk | CRUFT-21, QT-6 | L13, L14, L22, L23 | M |
| L33 `qt6-release` | pyrolyze-qt6 | REL-4 (lead), Qt half of CRUFT-20 | L26, L32 | S |
| L34 `tk-release` | pyrolyze-tk | CRUFT-20 (lead), Tk half of REL-4 | L27, L32 | S |
| L35 `generator-dedupe` | pyrolyze, pyrolyze-qt6, pyrolyze-tk | CRUFT-22 | L26, L27, L30a | M |
| L36 `grip-release` | grip-py | REL-5, REL-9 (lead) | L28 | S |
| L37 `grip-pyrolyze-release` | grip-pyrolyze | GP-7 | L29 | S |
| L38 `demo-release` | grip-py-demo | DEMO-5 | L16, L17, L29 | XS |
| integrator | workspace root, grip-pyrolyze-examples | CRUFT-25 | D14 answered | XS |

Shared items with a lead lane: REL-6 and REL-7 (lead L30a; L33, L34, L36, L37
do the same change in their own repos), REL-4 (lead L33; Tk half in L34),
REL-9 (lead L36; prose parts in L37, L38), ENG-7 (lead L11; L13, L14 do the
backend halves), CRUFT-20 (lead L34; Qt half in L33), QT-1/QT-5 (lead L26;
generator halves in L12). The integrator ticks a shared item only when every
part has merged.

### Critical path

L11 or L08 (wave 1, L) → L20 `lcm-cruft` (XL) → L31 docs (M). L20 starts as
soon as L01, L02, L03, L05 and L06 merge; it does not wait for the compiler or
engine lanes. If L20 runs long, split it after CRUFT-2 merges: CRUFT-3/CRUFT-4
then proceed as one lane and CRUFT-6/RT-12/RT-18 wait for them, since all three
touch `_support.py` and `context_lifecycle.py`.

## Slots

Each slot is a fresh `gwz local clone` of the main workspace taken when its
first lane starts, so it already contains everything merged so far. Lanes in
the same slot and the same repository run one after another (shown with →);
lanes in different repositories of a slot run at the same time. A slot is
merged back when its lanes finish, then disposed; the next wave uses new slots.

### Wave 1 — 10 slots, 17 agents at once

| Slot | `pyrolyze` | `grip-py` | `pyrolyze-qt6` | `pyrolyze-tk` | `grip-pyrolyze` | `grip-py-demo` |
| --- | --- | --- | --- | --- | --- | --- |
| `rr-w1-s1` | L01 | L15 | | | | |
| `rr-w1-s2` | L02 | L16 | | | | |
| `rr-w1-s3` | L03 | | | | | |
| `rr-w1-s4` | L08 | L17 | | | | |
| `rr-w1-s5` | L09 | | | | | |
| `rr-w1-s6` | L10 | | | | | |
| `rr-w1-s7` | L11 | | | | | |
| `rr-w1-s8` | L12 (also its `pyrolyze_tools/` copies in qt6 and tk) | | (L12) | (L12) | | |
| `rr-w1-s9` | L04 → L05 → L06 | | | | | |
| `rr-w1-s10` | L07 (pilot) | | L13 | L14 | L18 | L19 |

L03 has `rr-w1-s3` to itself because its RT-6 check runs `grip-pyrolyze`,
which imports the slot's `grip-py`. `rr-w1-s10` hosts the dependent
repositories. After the pilot, nobody edits
`pyrolyze` or `grip-py` in it, so L13, L14, L18 and L19 test against the merged
`main` versions. L12 is the only agent in its slot because it edits files in
three repositories. To use fewer slots, fold `rr-w1-s5` into `rr-w1-s9`'s queue
(L09 after L06); the cost is a longer queue in that slot.

### Wave 2 — 7 slots, 10 agents at once

| Slot | `pyrolyze` | `grip-py` | `pyrolyze-qt6` | `pyrolyze-tk` | `grip-pyrolyze` + `grip-py-demo` |
| --- | --- | --- | --- | --- | --- |
| `rr-w2-s1` | L20 | L28 | | | |
| `rr-w2-s2` | L21 | | | | |
| `rr-w2-s3` | L22 | | | | |
| `rr-w2-s4` | L23 | | | | |
| `rr-w2-s5` | L24 | | | | |
| `rr-w2-s6` | L25 | | | | |
| `rr-w2-s7` | | | L26 | L27 | L29 |

### Wave 3 — 5 slots, then the docs slot

| Slot | `pyrolyze` | `grip-py` | `pyrolyze-qt6` | `pyrolyze-tk` | `grip-pyrolyze` | `grip-py-demo` |
| --- | --- | --- | --- | --- | --- | --- |
| `rr-w3-s1` | L30a | L36 | | | | |
| `rr-w3-s2` | L30b | | | | | |
| `rr-w3-s3` | L32 (also qt6 and tk) | | (L32) | (L32) | | |
| `rr-w3-s4` | | | L33 | L34 | L37 | L38 |
| `rr-w3-s5` | L35 (also qt6 and tk), after L30a, L33 and L34 merge | | (L35) | (L35) | | |
| `rr-w3-s6` | L31, after every other `pyrolyze` lane merges | | | | | |

Create `rr-w3-s4` only after `rr-w3-s3` (L32) merges, so L33 and L34 start from
a `main` that already has the legacy hosts removed; L37 and L38 are small and
lose little by waiting.

## Hot-file ownership map

Files touched by more than one item. A file is owned by exactly one lane at a
time; the order shows how ownership passes.

| File | Owner sequence (items) |
| --- | --- |
| `pyrolyze/src/pyrolyze/runtime/context_state_lcm/render_context.py` | L01 (RT-1, RT-2, RT-10, RT-13) → L20 (CRUFT-2, CRUFT-3, CRUFT-4, CRUFT-6, RT-12) |
| `pyrolyze/src/pyrolyze/runtime/context_state_lcm/field_only_render.py` and the other `*_render.py` files, `subscription_binding.py` | L02 (RT-4) → L20 (CRUFT-2, RT-9, RT-18 messages) |
| `pyrolyze/src/pyrolyze/runtime/context_state_lcm/context_base.py`, `event_handler_slot_context.py` | L05 (RT-11) → L20 (CRUFT-3, CRUFT-4, CRUFT-6, RT-18) |
| `pyrolyze/src/pyrolyze/runtime/context_state_lcm/component_call_slot_context.py`, `effect_binding.py` | L03 (RT-7 equality sites) → L20 (CRUFT-3, CRUFT-6) |
| `pyrolyze/src/pyrolyze/runtime/context_state_lcm/_support.py`, `_base.py`, `resource_ownership.py` | L01 (RT-13, `resource_ownership.py` only) → L20 |
| `pyrolyze/src/pyrolyze/runtime/context_lifecycle.py` | L01 (RT-13 public `unmount`) → L20 (CRUFT-2, CRUFT-4, `TESTING_ONLY` part of CRUFT-5) |
| `pyrolyze/src/pyrolyze/runtime/call_site_context.py` | L06 (CRUFT-1) |
| `pyrolyze/src/pyrolyze/runtime/slot_expr.py`, `slot_call_core.py`, `hooks.py`, `api.py` | L03 (RT-5, RT-6, RT-7, RT-8, RT-14, RT-15) → L21 (CRUFT-7, CRUFT-10) |
| `pyrolyze/src/pyrolyze/runtime/context.py` | L03 (RT-6 alias) → L21 (CRUFT-5) |
| `pyrolyze/src/pyrolyze/runtime/ui_nodes.py`, `mount_reconciler.py` | L03 (RT-7) → L22 (CRUFT-8, RT-17) |
| `pyrolyze/src/pyrolyze/runtime/__init__.py` | L21 only (all export trimming: CRUFT-7, CRUFT-9, CRUFT-10). L22 keeps exported names working and leaves this file alone. |
| `pyrolyze/src/pyrolyze/runtime/app_context.py`, `trace.py` | L04 (RT-16) → L21 (`OverlayAppContextLookup` in CRUFT-10) |
| `pyrolyze/src/pyrolyze/compiler/kernels/v3_14/rewrite.py`, `tests/data/v3_14/**` | L08 (CMP-1, CMP-2, CMP-9, CMP-8, CMP-6) → L24 (CRUFT-11) |
| `pyrolyze/src/pyrolyze/compiler/facade.py`, `diagnostics.py`, `kernels/v3_14/detect.py` | L09 (CMP-3, CMP-10) → L24 |
| `pyrolyze/src/pyrolyze/import_hook.py`, `importer.py`, `compiler/kernels/v3_14/emit.py`, `compiler/kernel_loader.py`, `compiler/pytest_plugin.py`, `pyrolyze_tools/import_hook_pth.py`, `src/pyrolyze/__init__.py` | L10 (CMP-11, CMP-4, CMP-12, CMP-7, CMP-5, CMP-13, CMP-14; also the hook half of CMP-3) → L24 (CRUFT-11) |
| `pyrolyze/src/pyrolyze/backends/mountable_engine.py`, `mounts.py`, `model.py` | L11 (ENG-2, ENG-1, ENG-3, ENG-4, ENG-7, ENG-8) → L25 (CRUFT-16) |
| `pyrolyze/pyrolyze_tools/**`, `pyrolyze-qt6/pyrolyze_tools/**`, `pyrolyze-tk/pyrolyze_tools/**`, `pyrolyze_build_backend.py` in all three | L12 (ENG-5, ENG-6, generator halves of QT-1/QT-5) → L30a (core `pyrolyze_build_backend.py` only, CRUFT-17) → L35 (CRUFT-22) |
| `pyrolyze-qt6/src/pyrolyze_qt6/engine.py` | L13 (QT-3, QT-4, ENG-7) |
| `pyrolyze-qt6/src/pyrolyze_qt6/unified.py`, `learnings.py`, `_generated/**` | L26 (QT-2, QT-1, QT-5) → L33 (CRUFT-20 Qt half) |
| `pyrolyze-tk/src/pyrolyze_tk/unified.py`, `native_host.py`, `value_widgets.py` | L14 (TK-3, TK-2, ENG-7) → L32 (`native_host.py`: move `_create_tk_root`) |
| `pyrolyze-tk/src/pyrolyze_tk/_generated/**`, `learnings.py` | L27 (TK-1) |
| `pyrolyze/src/pyrolyze/unified/__init__.py`, `backends/{dearpygui,pyside6,tkinter,common}/**`, `backends/_compat.py`, `pyrolyze_native_*.py`, `pyrolyze_dearpygui.py`, `examples/**` | L23 (CRUFT-14, CRUFT-12, ENG-9, CRUFT-18) |
| `pyrolyze/src/pyrolyze/pyrolyze_pyside6.py`, `pyrolyze_tkinter.py`, `examples/run_grid_app.py` | L32 (CRUFT-21). L23 must leave these two shims and `run_grid_app.py` in place. |
| `pyrolyze/docs/user/Mount_And_Mount_Points.md`, `docs/design/UI_Interface_Schema.md` | L23 (CRUFT-12, ENG-10, CRUFT-14) → L31 (REL-2) |
| `pyrolyze/docs/reference/Lifecycle_And_Freezable.md`, `docs/reference/README.md`, `docs/README.md` | L06 (CRUFT-1) → L31 |
| rest of `pyrolyze/docs/**` | L31 (REL-2) |
| `pyrolyze/tests/test_sentinels.py` | L06 (CRUFT-1 row) → L20 (CRUFT-4 rows) → L32 (line 46 `pyrolyze_pyside6` import) |
| `pyrolyze/tests/test_context_graph_phase8_scheduler.py`, `test_runtime_context_state_lcm_completion_render.py` | L01 → L20 |
| `pyrolyze/pyproject.toml`, `MANIFEST.in`, `README.md`, `scripts/check_release.py`, `.github/workflows/**` | L30a only. Lanes that need a `pyproject.toml` change leave a note for L30a: L06 (CRUFT-1 ruff ignore), L10 (CMP-13 entry points, if D6 changes them), L24 (CRUFT-11 `pyrolyze-install-import-hook` script), L30b (CRUFT-13 package discovery). |
| `pyrolyze/dev-docs/**`, `pyrolyze/TODOS.md`, `pyrolyze/tests/unified/test_mount_keys_and_coverage.py` | L07 |
| `grip-py/src/grip_core/core/graph.py`, `tap_resolver.py`, `context.py`, `grok_impl.py` | L15 (GRIP-1, GRIP-4, GRIP-8, GRIP-14, GRIP-9) → L28 (GRIP-7, CRUFT-23) |
| `grip-py/src/grip_core/core/base_tap.py`, `async_tap.py`, `async_stream_tap.py`, `task_queue.py` | L16 (GRIP-6, GRIP-3, GRIP-5, GRIP-10, GRIP-13) → L28 |
| `grip-py/src/grip_core/core/matcher.py`, `drip.py`, `async_loop.py` | L17 (GRIP-12, GRIP-2, GRIP-15) → L36 (thread name, REL-9) |
| `grip-py/pyproject.toml`, `README.md`, `scripts/check_release.py`, `AGENTS.md`, `.github/**` | L36 |
| `grip-pyrolyze/src/grip_pyrolyze/core.py`, `__init__.py` | L18 (GP-3, GP-1, GP-2) → L29 (GP-4, GP-5) |
| `grip-pyrolyze/README.md`, `docs/UserGuide.md`, `dev-docs/**` | L29 (GP-6) → L37 (REL-9 prose) |
| `grip-pyrolyze/pyproject.toml`, `scripts/check_release.py`, `AGENTS.md` | L37 |
| `grip-py-demo/src/**`, `tests/**`, `README.md`, `pyproject.toml` | L19 → L29 (adopt GP-4/GP-5 in `src/grip_pyrolyze_demo/main.py`, `ui.py`) → L38 |
| `dev-docs/ReleaseReadinessItems.md`, `gwz.conf/**` | integrator only |

## Integration protocol

### Creating a slot (integrator)

```sh
gwz local clone rr-w1-s1 ../grip-pyrolyze-wz-rr-w1-s1 --owner rr-plan --wait 120
```

Everything in the slot stays on `main`; no branches are created. The clone is
verbatim, so it copies every `.venv` and build directory (about 4 GB per slot).
Editable installs in a copied `.venv` still import the main workspace's
sources, so tests in the slot would test the wrong code. Before any agent
starts, rebuild the environment of every repository the slot's lanes touch or
test against, inside the slot:

```sh
cd ../grip-pyrolyze-wz-rr-w1-s1/pyrolyze
rm -rf .venv && uv sync --frozen --all-groups
.venv/Scripts/python.exe -c "import pyrolyze; print(pyrolyze.__file__)"   # must print a path inside the slot
```

### Working in a slot (lane agent)

1. Work only in your lane's repository inside the slot; other agents may be
   working in the slot's other repositories at the same time.
2. Read the lane brief, `dev-docs/ReleaseReadinessItems.md` for its items, and
   the repository's `AGENTS.md`.
3. For each item in order: red test, confirm it fails, fix, focused tests,
   full suite of every repository the lane touches.
4. Commit per item per repository, on `main`:
   `gwz --target mem_<repo> commit -m "<subject citing the item ID>"`.
   Never commit the slot's root (`gwz.conf/`) unless the pilot shows
   `gwz merge --remote` needs it.
5. Report to the integrator: commits, tests run with results, files touched
   outside the owned list (should be none), any pyproject request, any default
   applied for an unanswered decision. A lane queued after yours in the same
   repository of the slot then starts.

### Merging a slot (integrator, in the main workspace)

When every lane in a slot is done (or, if the pilot allows, whenever its agents
are at a commit boundary):

```sh
gwz merge --remote rr-w1-s1 --dry-run
gwz merge --remote rr-w1-s1
```

Then run the gate for every repository the slot changed (below). On a
conflict, stop: a conflict means the ownership map was wrong; run
`gwz merge --abort` and resolve it by sequencing the two lanes, not by
hand-merging.

After the gate passes:

```sh
gwz capture
gwz commit --target @root -m "Record <slot> lane commits in the workspace lock"
```

Tick the slot's items in `dev-docs/ReleaseReadinessItems.md` (only the
integrator edits that file, so the checkboxes never conflict), commit that in
the root with the lock, and dispose of the slot:

```sh
gwz local dispose rr-w1-s1
```

Merge slots one at a time. Within a wave, merge slots carrying `grip-py` and
`pyrolyze` work first, then the slot with the dependent repositories, whose
lanes re-run their suites if `pyrolyze` or `grip-py` changed on `main` since
their slot was created. Push at the end of each wave (or after a batch of
merges) and snapshot:

```sh
gwz push --identity <your SSH key>
gwz snapshot rr-wave<N>-done
```

### Gates

| Repo | Gate |
| --- | --- |
| pyrolyze | `QT_QPA_PLATFORM=offscreen .venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider` (3.14, all backends); at the end of each wave also the core suite from a built wheel on 3.12 and 3.15 |
| pyrolyze-qt6, pyrolyze-tk | `../pyrolyze/.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider` |
| grip-py, grip-pyrolyze | `uv run --frozen --with pytest pytest -q -p no:cacheprovider` |
| grip-py-demo | same, with `QT_QPA_PLATFORM=offscreen`; three runs in a row; in wave 3 also under `python -X dev` |

A pyrolyze change also gates pyrolyze-qt6, pyrolyze-tk, grip-pyrolyze and
grip-py-demo, since they run on the workspace's editable pyrolyze.

## Lane briefs

Each brief is what the lane agent is handed, together with this document's
principles and integration protocol. "Owns" is exhaustive; everything else is
read-only for the lane. Regression tests go in the listed test files or in a
new `tests/test_rr_<lane>_*.py`.

### Wave 1

**L01 `rt-scheduler` (pyrolyze).** Make the flush scheduler survive failures
and stale setters, and give roots a teardown.
- Items: RT-1 (keep or re-queue the failed boundary, re-post in `finally`),
  RT-2 (drop invalidations for boundaries that are no longer installed),
  RT-10 (delete `_queued_invalidations`), RT-13 (`RenderContext.unmount()`).
- Owns: `runtime/context_state_lcm/render_context.py`,
  `runtime/context_state_lcm/resource_ownership.py`,
  `runtime/context_lifecycle.py` (only to expose `unmount`),
  `tests/test_context_graph_phase8_scheduler.py`,
  `tests/test_runtime_context_state_lcm_completion_render.py`.
- Red tests: the RT-1 and RT-2 reproductions from the readiness list (one
  raising component plus a same-tick sibling update; a setter after unmount);
  a root unmount that runs effect cleanups and unsubscribes without GC.
- Done: four commits, pyrolyze gate and backend/bridge gates green.

**L02 `rt-completion-failure` (pyrolyze).** Apply decision D1 to the effect
failure latch.
- Item: RT-4.
- Owns: `runtime/context_state_lcm/field_only_render.py`, `effect_render.py`,
  `effect_expr_render.py`, `subscription_render.py`, `subscription_binding.py`,
  `completion_render.py`, `component_render.py`, `override_render.py`,
  `slot_expr_render.py`; `tests/test_runtime_context_state_lcm_effects.py`.
- Red tests: a raising effect setup, a raising cleanup and a store whose
  `subscribe` returns no callable; each must leave the root usable (under the
  default) with the original exception chained.
- Note: the policy change is a semantic change; it is pre-authorised only by D1.
- Done: one commit; pyrolyze gate green.

**L03 `rt-hooks` (pyrolyze).** Fix hook and setter semantics.
- Items: RT-5 (mark the visible staged context during an open pass), RT-6
  (match the runtime-context annotation by resolved class, per D2), RT-7 (one
  shared equality helper in a new `runtime/_equality.py`, used at every listed
  site), RT-8 (per D3), RT-14 (per-invocation slot-local keys; `use_unmount`
  calls the latest callback), RT-15 (named "not compiled" error in `api.py`;
  effect hooks raise outside a component).
- Owns: `runtime/slot_expr.py`, `runtime/slot_call_core.py`, `hooks.py`,
  `api.py`, `runtime/context.py`, `runtime/_equality.py` (new),
  `runtime/ui_nodes.py`, `runtime/mount_reconciler.py`,
  `runtime/context_state_lcm/component_call_slot_context.py`,
  `runtime/context_state_lcm/effect_binding.py`; new test files only.
- Red tests: the RT-5, RT-6, RT-7, RT-8 and RT-14 reproductions; for RT-6 also
  a real render calling `grip_pyrolyze.use_grip(G)` without `ctx` (run from the
  grip-pyrolyze venv in the slot).
- Done: six commits; pyrolyze, backend and bridge gates green.

**L04 `rt-trace-appctx` (pyrolyze).** RT-16: unknown trace channels ignored with
a warning, `env is None` check; `close_all` runs every closer and raises
collected errors. Owns `runtime/trace.py`, `runtime/app_context.py`, new tests.

**L05 `rt-container-ids` (pyrolyze).** RT-11: slot ids inside a `@pyrolyze`
container helper are scoped by the container slot's identity. Owns
`runtime/context_state_lcm/context_base.py`,
`runtime/context_state_lcm/container_slot_context.py`, new tests. Red test:
`with card("a")` and `with card("b")` in one component.

**L06 `legacy-lifecycle` (pyrolyze).** CRUFT-1, per D7.
- Switch `runtime/call_site_context.py` to
  `yidl_lifecycle.bindings_refcount.BindingBase`; delete `lifecycle.py`,
  `freezable.py`, `type_annotations.py` and their three test files; drop the
  `pyrolyze.lifecycle` row from `tests/test_sentinels.py`; delete
  `docs/reference/Lifecycle_And_Freezable.md` and its links in
  `docs/reference/README.md` and `docs/README.md`.
- Leave a note for L30a to remove the ruff per-file ignore for `lifecycle.py`.
- Already tested in a scratch copy (865 passed); expect the same.

**L07 `pyrolyze-devdocs` (pyrolyze, pilot).** REL-8: move the two
`dev-docs/widget-reconcile/*.json` fixtures into `tests/data/` and repoint
`tests/unified/test_mount_keys_and_coverage.py`. CRUFT-19: move completed
`PytoLifecyleInteg*.md` checkpoints under `dev-docs/history/`, mark
`YidlLifecycleIntegrationHandoff.md` superseded, and reconcile `TODOS.md` with
the readiness list. Owns `dev-docs/**`, `TODOS.md`, that test file and the new
fixtures.

**L08 `compiler-rewrite` (pyrolyze).** Fix lowering in `rewrite.py`.
- Items in order: CMP-1 (merge branch dirt after `if`; record every binding
  form; unknown locals dirty), CMP-2 (drop only a trailing bare `return`),
  CMP-9 (`_support_reference` for the keyed-loop scope; `__pyr_v<N>`
  evaluator names), CMP-8 (positional-only parameters), CMP-6 (relative
  imports, module attributes, `self.`/`Class.` method components, or a compile
  error).
- Owns: `compiler/kernels/v3_14/rewrite.py`, `plan.py`, `builders.py`,
  `tests/data/v3_14/**`, `tests/data/gold_src/**`, `tests/test_ast_*.py`.
- Red tests: each reproduction from the readiness list as an executed render,
  not only a golden text comparison; regenerate goldens with
  `tests/versioned_test_harness.py regen-goldens` and review every changed golden.
- Done: five commits; pyrolyze gate plus the versioned harness on 3.12 and 3.15.

**L09 `compiler-diagnostics` (pyrolyze).** CMP-3 (remove the swallow and, per
D5, the raw fallback; put `path:line: code` in `PyRolyzeCompileError.__str__`;
detect components under module-level `if`), CMP-10 (bare-name `exec`/`eval`
only; stop at nested function, lambda and class boundaries). Owns
`compiler/facade.py`, `compiler/diagnostics.py`, `compiler/kernels/v3_14/detect.py`,
`compiler/kernels/v3_14/validate.py`, new tests. The import-hook half of
CMP-3 (stop compiling untransformed source on failure) is in L10.

**L10 `import-hook` (pyrolyze).** Make the hook correct and cheap.
- Items in order: CMP-11 (`dont_inherit=True`), CMP-4 (compile the lowered AST),
  CMP-12 (atomic writes, recompile on bad marshal, in-memory fallback), CMP-7
  (own cache tag or reject foreign pycs; delegate data access), CMP-5 (dependency
  facts and `import_hook.py` in the fingerprint), CMP-13 (per D6), CMP-14
  (kernel fallback), plus the hook half of CMP-3 and the marker-on-line-3 case.
- Owns: `import_hook.py`, `importer.py`, `bootstrap_compiler_import_hook.py`,
  `src/pyrolyze/__init__.py`, `compiler/kernels/v3_14/emit.py`,
  `compiler/kernel_loader.py`, `compiler/pytest_plugin.py`,
  `pyrolyze_tools/import_hook_pth.py` (the one under `src/pyrolyze/`),
  `scripts/invalidate_import_hook_cache.py`,
  `tests/test_import_hook*.py`, `tests/test_compiler_import_hook_bootstrap.py`.
- Red tests: run with bytecode writing on (`PYTHONDONTWRITEBYTECODE` unset) and
  a scratch `PYTHONPYCACHEPREFIX`.
- Leave a note for L30a about any `pyproject.toml` entry-point change.

**L11 `mount-engine` (pyrolyze).** Fix child-mount application and replacement.
- Items in order: ENG-2 (two-pass detach then apply per parent; skip unchanged
  single mounts), ENG-1 (per-object mount values; compare them; sync each
  geometry manager once), ENG-3 (dispose old subtree, copy `mount_states`,
  defer disposal, key bookkeeping by node), ENG-4 (omit placeholder defaults),
  ENG-7 core half (compare value props against the live getter), ENG-8 (record
  the call shape; name the missing method at resolve time).
- Owns: `backends/mountable_engine.py`, `backends/mounts.py`,
  `backends/model.py`, `tests/test_mountable_engine_generic.py`,
  `tests/test_mount_point_runtime.py`, new tests.
- Red tests: the Tk and Qt reproductions from the readiness list, run with the
  lane's backends installed; the Tk example `examples/grid_app_tkinter.py`
  layout as an assertion.

**L12 `generator-tools` (pyrolyze, pyrolyze-qt6, pyrolyze-tk).** ENG-5 (import
`pyrolyze_qt6.learnings` / `pyrolyze_tk.learnings` directly; let import errors
raise), ENG-6 (clean up backups after a verified promote; build backend skips
dot-directories), the generator half of QT-1 (emit a setter-less `UiPropSpec`
for every method source prop) and of QT-5 (tab and toolbar/splitter mount
learnings support). Apply byte-identical changes to the three
`pyrolyze_tools/` copies and the three `pyrolyze_build_backend.py` files, and
check with `diff` that they stay identical. Owns those directories and files.
Does not regenerate catalogs (L26, L27).

**L13 `qt6-engine` (pyrolyze-qt6).** QT-3 (dispose non-widget `QObject`s;
delete the old layout before applying a new one), QT-4 (restore placement only
in box layouts), ENG-7 Qt half (block signals around engine-initiated sets).
Owns `src/pyrolyze_qt6/engine.py`, `box_layout.py`, `tests/**`.

**L14 `tk-engine` (pyrolyze-tk).** TK-3 (`master=host.root`), TK-2 per D16
(`checked` on a value radio button, titled tabs; drop `scroll_panel` and
`menu_bar`), ENG-7 Tk half (`value_widgets.py`). Owns `src/pyrolyze_tk/unified.py`,
`native_host.py`, `value_widgets.py`, `tests/**`. Tab-mount parameters that
need catalog changes are handed to L27.

**L15 `grip-graph` (grip-py).** GRIP-1 (`on_disconnect` after the destination
grip is removed), GRIP-4 (revive retained drips), GRIP-8 (publish the grip
default when no provider remains), GRIP-14 (refuse live duplicate context ids;
counter-based auto ids), GRIP-9 (reap nodes of collected contexts; stop
recomputing every grip on `add_parent`). Owns `core/graph.py`,
`core/tap_resolver.py`, `core/context.py`, `core/grok_impl.py`,
`tests/core/test_destination_lifecycle.py`,
`tests/core/test_async_tap_advanced.py`, new tests.

**L16 `grip-taps` (grip-py).** GRIP-6 (cancelled fetch is not success; retry
during fetch), GRIP-3 (always schedule on the engine's loop), GRIP-5
(thread-safe `create_task`), GRIP-10 (weak destination contexts), GRIP-13 (log
fetcher and task exceptions). Owns `core/base_tap.py`, `core/async_tap.py`,
`core/async_stream_tap.py`, `core/task_queue.py`, `tests/core/test_async_tap.py`,
`tests/core/test_async_stream_tap.py`, `tests/core/test_base_tap_behavior.py`.

**L17 `grip-loop-matcher` (grip-py).** GRIP-12 (`_ready` from `call_soon`),
GRIP-2 (never block on the loop while holding the matcher lock), GRIP-15
(strong refs to subscription tasks; close the `Grok` in fixtures). Owns
`core/async_loop.py`, `core/matcher.py`, `core/drip.py`,
`tests/core/test_matcher.py`, `tests/core/conftest.py` (new if needed), new tests.

**L18 `grip-bridge-fixes` (grip-pyrolyze).** GP-3 (`import pyrolyze` first in
`__init__.py`), GP-1 (annotate with `SlotRuntimeContext`, or rely on L03's
RT-6 fix if merged first; add one real-render test per hook), GP-2 (per D17).
Owns `src/grip_pyrolyze/core.py`, `src/grip_pyrolyze/__init__.py`, `tests/**`.

**L19 `demo` (grip-py-demo).** CRUFT-24 first (one shared module for taps,
constants and coin taps; delete `grip_pyrolyze_demo/controller.py`), then
DEMO-1 (do not cache failures; skip cancelled futures), DEMO-2 (falls out of
the dedupe; assert no real HTTP), DEMO-3 README rewrite. Owns `src/**`,
`tests/**`, `README.md`.

### Wave 2

**L20 `lcm-cruft` (pyrolyze).** Flatten and clean the transactional layer.
- Items in order: CRUFT-2 (one completion class; drop stage flags; measure RT-9
  with the 4,000-component leaf-update benchmark before and after), CRUFT-3
  (delete `completion is None` fallbacks and the `deactivate()` family; move
  bare-manager tests onto real roots), CRUFT-4 (facade parameters, sentinels,
  `REFRACTOR_CLASSES`), CRUFT-6 (dead symbols), RT-12 (delete
  `walk_context_graph` method), RT-18 (per D4; reword rollout-stage messages and
  stale docstrings).
- Owns: `runtime/context_state_lcm/**`, `runtime/context_lifecycle.py`,
  `tests/test_runtime_context_state_lcm_*.py`, `tests/test_lcm_*.py`,
  `tests/test_context_graph_*.py`, `tests/test_sentinels.py`.
- No behaviour change: the integration goldens under `tests/data/lcm_integration`
  must pass unchanged.

**L21 `runtime-surface` (pyrolyze).** CRUFT-7 (remove the standalone slot-call
engine), CRUFT-9 (make `drip.py` private and minimal), CRUFT-5 (explicit
re-exports in `runtime/context.py`; drop the selector marker and
`tests/test_runtime_context_switch.py`), CRUFT-10 (trim `__all__` of
`pyrolyze`, `pyrolyze.api`, `pyrolyze.runtime`; remove dead aliases). Owns
`runtime/__init__.py`, `runtime/context.py`, `runtime/slot_call_semantics.py`,
`runtime/slot_call_core.py`, `runtime/slot_expr.py`, `runtime/drip.py`,
`runtime/app_context.py`, `api.py`, `src/pyrolyze/__init__.py`, and the tests
importing removed names. Check every sibling repo with `git grep` for removed
names before removing them.

**L22 `reconciler-dedupe` (pyrolyze).** CRUFT-8 (keep `mount_reconciler.py`,
which the backends use; make `ui_nodes.py` re-use it), then RT-17 (dispose
nodes created before a failed commit). Owns `runtime/ui_nodes.py`,
`runtime/mount_reconciler.py`, `tests/test_ui_reconciliation.py`,
`tests/test_runtime_trace.py`. Leaves `runtime/__init__.py` to L21.

**L23 `forwarders` (pyrolyze).** CRUFT-14, CRUFT-12 (per D8: repoint core tests,
examples, scripts and docs at `pyrolyze_qt6` / `pyrolyze_tk` /
`pyrolyze_dearpygui`, then delete the 38 modules and `_compat.py`), ENG-9,
ENG-10, CRUFT-18 (move backend examples to the backend repos' `examples/`;
untrack `scratch/`; generate the Hydo library inside its test). Owns the
forwarding modules, `backends/common/**`, `backends/_compat.py`,
`unified/__init__.py`, `unified/{dpg,qt,qt_mounts,tk}.py`, `examples/**`
(except `run_grid_app.py`), `scratch/**`, `scripts/analyze_unified_surfaces.py`,
`scripts/profile_qt_startup.py`, `scripts/check_unified_drift.py`,
`docs/user/Mount_And_Mount_Points.md`, `docs/design/UI_Interface_Schema.md`,
the core tests that import legacy names, and the new files in
`pyrolyze-qt6/examples/` and `pyrolyze-tk/examples/`. Leaves
`pyrolyze_pyside6.py`, `pyrolyze_tkinter.py` and `run_grid_app.py` to L32.

**L24 `compiler-cruft` (pyrolyze).** CRUFT-11: delete the
`compiler/import_hook.py` shim and its test use, `compiler/import_hook_cli.py`,
kernel stubs, unreachable lowering, prototype IR in `facade.py`; collapse the
marker check to one function; drop the BOMs. Owns `compiler/**`,
`import_hook.py`, `importer.py`, `tests/unified/test_import_hook_marker.py`.
Leaves a note for L30a to remove the `pyrolyze-install-import-hook` script.

**L25 `mount-engine-cruft` (pyrolyze).** CRUFT-16 per D10: delete dead engine
methods and unused enum members; keep spec fields. Owns `backends/mountable_engine.py`,
`backends/mounts.py`, `backends/model.py`.

**L26 `qt6-catalog` (pyrolyze-qt6).** QT-2 (event learnings for the value
widgets behind `QtUx`), QT-1 (regenerate with L12's generator; mount one
method-backed prop per family in a fixture test), QT-5 (tab, toolbar and
splitter mount learnings; range-before-value and item-order fixes in
`unified.py`). Owns `src/pyrolyze_qt6/_generated/**`, `learnings.py`,
`unified.py`, `tests/**`. Record the generating PySide6 version in
`inventory.json`.

**L27 `tk-catalog` (pyrolyze-tk).** TK-1 per D15: regenerate without Tix,
pinning the public kind names; tab-mount `text` parameter for TK-2. Owns
`src/pyrolyze_tk/_generated/**`, `learnings.py`, `tests/**`. Record the
generating Python and Tk versions in `inventory.json`.

**L28 `grip-followups` (grip-py).** GRIP-7 (an added grip publishes current or
cached values; no new request for a settled destination), then CRUFT-23 (unused
TaskQueue plumbing, dead query helpers, legacy `compute(ctx)` shim, export
trimming, docstrings). Owns `src/grip_core/**` except `core/async_loop.py`,
plus `tests/**`. Check the three consumer repos for every removed name.

**L29 `grip-bridge-api` (grip-pyrolyze, grip-py-demo).** GP-4 per D18, GP-5 per
D19, GP-6 (README and guide rewritten to match the code), then adopt the new
session installer and names in the demo. Owns `grip-pyrolyze/src/**`,
`grip-pyrolyze/README.md`, `grip-pyrolyze/docs/**`,
`grip-pyrolyze/dev-docs/**`, `grip-pyrolyze/tests/**`,
`grip-py-demo/src/grip_pyrolyze_demo/main.py`, `grip-py-demo/src/grip_pyrolyze_demo/ui.py`.

### Wave 3

**L30a `pyrolyze-packaging` (pyrolyze).** CRUFT-17 (plain `setuptools.build_meta`;
drop dead package-data rules), REL-3 (per D21), REL-6 (`py.typed`), REL-7
(3.15 in `check_release.py`; a hook-path smoke import with bytecode on), REL-1
(README for a PyPI reader), plus the pyproject notes from L06, L10, L24 and
L30b. Owns `pyproject.toml`, `MANIFEST.in`, `pyrolyze_build_backend.py`,
`README.md`, `scripts/check_release.py`, `.github/**`, `src/pyrolyze/py.typed`.

**L30b `pyrolyze-test-scaffolding` (pyrolyze).** CRUFT-15 (delete
`HydoMountableEngine` and the `ui/elements.py` mirror), CRUFT-13 per D9 (move
`pyrolyze_testsupport` under `tests/`; mark `pyrolyze.testing` provisional).
Owns `src/pyrolyze_testsupport/**`, `src/pyrolyze/testing/**`,
`src/pyrolyze/ui/**`, the tests importing `pyrolyze_testsupport`,
`tests/test_hydo_mountable_engine.py`, `tests/test_ui_element_helpers.py`.
Asks L30a for the package-discovery change.

**L31 `pyrolyze-docs` (pyrolyze).** REL-2: one pass over `docs/**` against the
final `__all__` and `pyproject.toml`; document the threading contract (RT-3,
RT-5) and the effect-failure policy (RT-4, D1). Owns `docs/**`.

**L32 `legacy-hosts` (pyrolyze, pyrolyze-qt6, pyrolyze-tk).** CRUFT-21 per D12
and QT-6: move `_create_tk_root` into `pyrolyze-tk/src/pyrolyze_tk/native_host.py`;
delete both `legacy_host.py` files, their wrapper tests, the core shims
`pyrolyze_pyside6.py` / `pyrolyze_tkinter.py`, and `examples/run_grid_app.py`
with `tests/test_examples_grid_app.py`; fix `tests/test_sentinels.py:46` and
`tests/backends/tkinter/test_tkinter_widget_engine.py`. Owns exactly those
files.

**L33 `qt6-release` (pyrolyze-qt6).** REL-4 (README, classifiers, URLs, declare
`frozendict`, a release-check leg at the minimum PySide6), the Qt half of
CRUFT-20 per D11, REL-6/REL-7 for this repo, stale strings in
`native_host.py`. Owns `pyproject.toml`, `README.md`, `MANIFEST.in`,
`scripts/**`, `.github/**`, `src/pyrolyze_qt6/py.typed`,
`src/pyrolyze_qt6/native_host.py`, `src/pyrolyze_qt6/__init__.py`.

**L34 `tk-release` (pyrolyze-tk).** CRUFT-20 (delete `pyrolyze_tk/tkinter.py`),
the Tk half of REL-4, REL-6/REL-7 for this repo. Owns `pyproject.toml`,
`README.md`, `MANIFEST.in`, `scripts/**`, `.github/**`,
`src/pyrolyze_tk/py.typed`, `src/pyrolyze_tk/tkinter.py`.

**L35 `generator-dedupe` (pyrolyze, pyrolyze-qt6, pyrolyze-tk).** CRUFT-22 per
D13: keep the generator in `pyrolyze/pyrolyze_tools/`; the backends keep only
what their build backend imports; delete `pyrolyze_qt6/unified_mounts.py`; fix
`pyrolyze-qt6/examples/unified_hello_pyside6.py`. Owns the three
`pyrolyze_tools/` directories, that module and that example.

**L36 `grip-release` (grip-py).** REL-5 (description, README with a core
quick-start and threading note, SPDX license, classifiers, sdist include list),
REL-6, REL-7 (per D20; PySide6 in the test requirements), REL-9 (prose sweep:
"grip-py" product name, "submodule root", copied workflow comments, thread
name). Owns `pyproject.toml`, `README.md`, `AGENTS.md`, `scripts/**`,
`.github/**`, `src/grip_core/py.typed`, `core/async_loop.py`.

**L37 `grip-pyrolyze-release` (grip-pyrolyze).** GP-7 (floors stay at the rc
versions until the finals exist; drop `pythonpath`; sdist include list),
REL-6, REL-7, REL-9 prose. Owns `pyproject.toml`, `scripts/**`, `AGENTS.md`,
`.github/**`, `src/grip_pyrolyze/py.typed`.

**L38 `demo-release` (grip-py-demo).** DEMO-5: run the demo suite under
`python -X dev`; fix any remaining demo-side issue; REL-9 prose in the README
and `pyproject.toml` description. Owns `README.md`, `pyproject.toml`,
`tests/**`.

## Release sequencing after the plan

1. All lanes merged, every box ticked except D22/REL-10, full gates green on
   3.12, 3.13, 3.14 and 3.15.
2. With the owner's go-ahead, cut release candidates with Gearu in dependency
   order: `pyrolyze` → `pyrolyze-qt6`, `pyrolyze-tk` (in parallel) →
   `grip-core-py` (independent of pyrolyze; can go first) → `grip-pyrolyze` →
   demo relock. Each repo's `gearu plan --pre rc` first; `gearu release` only
   when approved.
3. After the release candidates install from PyPI in a fresh environment,
   raise the dependents' floors to `>=0.1.0` for the finals (GP-7).

## Risks

| Risk | Mitigation |
| --- | --- |
| Copied `.venv` files make a slot test the main workspace | Rebuild environments in every slot and check `pyrolyze.__file__` before the first test |
| Disk: up to 10 slots of about 4 GB each | 324 GB free when planned; check free space before each wave; fold small slots into queues (as noted under Slots) if space is short |
| A dependent repository tests against half-finished `pyrolyze` or `grip-py` work | Dependent-repository lanes only run in slots where nobody edits their dependencies |
| `gwz merge --remote` behaves differently from the plan (lock handling, root commits, slots with work still in progress) | Pilot L07 alone first and adjust the protocol |
| Ownership map misses a file and two lanes conflict | Lanes report out-of-list edits instead of making them; integrator aborts and sequences the two lanes |
| L20 is long and blocks docs | Split after CRUFT-2 as described under Critical path; L31 can start on non-runtime docs earlier |
| Export trimming (L21, L28) breaks a sibling repo | Lanes grep sibling repos for every removed name; pyrolyze changes gate the backend, bridge and demo suites |
| Semantic changes slip in to make tests pass | Only D1, D3, D4, D6 and D16 pre-authorise semantic changes; anything else stops the lane and goes to the owner |

## Item placement index

| Item | Lane | Wave |
| --- | --- | --- |
| RT-1 | L01 | 1 |
| RT-2 | L01 | 1 |
| RT-3 | verify only | 0 |
| RT-4 | L02 (D1) | 1 |
| RT-5 | L03 | 1 |
| RT-6 | L03 (D2) | 1 |
| RT-7 | L03 | 1 |
| RT-8 | L03 (D3) | 1 |
| RT-9 | L20 (via CRUFT-2) | 2 |
| RT-10 | L01 | 1 |
| RT-11 | L05 | 1 |
| RT-12 | L20 | 2 |
| RT-13 | L01 | 1 |
| RT-14 | L03 | 1 |
| RT-15 | L03 | 1 |
| RT-16 | L04 | 1 |
| RT-17 | L22 | 2 |
| RT-18 | L20 (D4) | 2 |
| CMP-1 | L08 | 1 |
| CMP-2 | L08 | 1 |
| CMP-3 | L09 (D5); hook half in L10 | 1 |
| CMP-4 | L10 | 1 |
| CMP-5 | L10 | 1 |
| CMP-6 | L08 | 1 |
| CMP-7 | L10 | 1 |
| CMP-8 | L08 | 1 |
| CMP-9 | L08 | 1 |
| CMP-10 | L09 | 1 |
| CMP-11 | L10 | 1 |
| CMP-12 | L10 | 1 |
| CMP-13 | L10 (D6) | 1 |
| CMP-14 | L10 | 1 |
| ENG-1 | L11 | 1 |
| ENG-2 | L11 | 1 |
| ENG-3 | L11 | 1 |
| ENG-4 | L11 | 1 |
| ENG-5 | L12 | 1 |
| ENG-6 | L12 | 1 |
| ENG-7 | L11; backend halves in L13, L14 | 1 |
| ENG-8 | L11 | 1 |
| ENG-9 | L23 | 2 |
| ENG-10 | L23 | 2 |
| QT-1 | L26; generator half in L12 | 2 |
| QT-2 | L26 | 2 |
| QT-3 | L13 | 1 |
| QT-4 | L13 | 1 |
| QT-5 | L26 (D16); generator half in L12 | 2 |
| QT-6 | L32 (D12) | 3 |
| TK-1 | L27 (D15) | 2 |
| TK-2 | L14 (D16); tab parameter in L27 | 1 |
| TK-3 | L14 | 1 |
| GRIP-1 | L15 | 1 |
| GRIP-2 | L17 | 1 |
| GRIP-3 | L16 | 1 |
| GRIP-4 | L15 | 1 |
| GRIP-5 | L16 | 1 |
| GRIP-6 | L16 | 1 |
| GRIP-7 | L28 | 2 |
| GRIP-8 | L15 | 1 |
| GRIP-9 | L15 | 1 |
| GRIP-10 | L16 | 1 |
| GRIP-11 | verify only | 0 |
| GRIP-12 | L17 | 1 |
| GRIP-13 | L16 | 1 |
| GRIP-14 | L15 | 1 |
| GRIP-15 | L17 | 1 |
| GP-1 | L18 | 1 |
| GP-2 | L18 (D17) | 1 |
| GP-3 | L18 | 1 |
| GP-4 | L29 (D18) | 2 |
| GP-5 | L29 (D19) | 2 |
| GP-6 | L29 | 2 |
| GP-7 | L37 | 3 |
| DEMO-1 | L19 | 1 |
| DEMO-2 | L19 | 1 |
| DEMO-3 | L19 (README); lock half verify only | 1 |
| DEMO-4 | verify only | 0 |
| DEMO-5 | L38 | 3 |
| CRUFT-1 | L06 (D7) | 1 |
| CRUFT-2 | L20 | 2 |
| CRUFT-3 | L20 | 2 |
| CRUFT-4 | L20 | 2 |
| CRUFT-5 | L21 (D2) | 2 |
| CRUFT-6 | L20 | 2 |
| CRUFT-7 | L21 | 2 |
| CRUFT-8 | L22 | 2 |
| CRUFT-9 | L21 | 2 |
| CRUFT-10 | L21 | 2 |
| CRUFT-11 | L24 | 2 |
| CRUFT-12 | L23 (D8) | 2 |
| CRUFT-13 | L30b (D9) | 3 |
| CRUFT-14 | L23 | 2 |
| CRUFT-15 | L30b | 3 |
| CRUFT-16 | L25 (D10) | 2 |
| CRUFT-17 | L30a | 3 |
| CRUFT-18 | L23 | 2 |
| CRUFT-19 | L07 | 1 |
| CRUFT-20 | L34 (D11); Qt half in L33 | 3 |
| CRUFT-21 | L32 (D12) | 3 |
| CRUFT-22 | L35 (D13) | 3 |
| CRUFT-23 | L28 | 2 |
| CRUFT-24 | L19 | 1 |
| CRUFT-25 | integrator (D14) | 3 |
| REL-1 | L30a | 3 |
| REL-2 | L31 | 3 |
| REL-3 | L30a (D21) | 3 |
| REL-4 | L33; Tk half in L34 | 3 |
| REL-5 | L36 | 3 |
| REL-6 | L30a; parts in L33, L34, L36, L37 | 3 |
| REL-7 | L30a; parts in L33, L34, L36 (D20), L37 | 3 |
| REL-8 | L07 | 1 |
| REL-9 | L36; parts in L37, L38 | 3 |
| REL-10 | Wave 0 decision only (D22) | 0 |
