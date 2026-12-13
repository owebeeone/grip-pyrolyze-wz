# Magic Tabs Inspector — STATE-AXIS REVIEW

**Review object:** Round-two Inspector implementation on local `main`. PyRolyze `7ee3148645933e3196b89ff05d7f740f5330f370` and PyRolyze Qt6 `c99c32696508f036e794b4e21ecf913a17c303e9`. Controlling accepted draft `PyRolyzeExtensionsDockingDesign.md` at `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Baseline:** PyRolyze `3305021fb62ce865d9999a158dce8d7a6cbb18f0` and PyRolyze Qt6 `44126a5412d7013a639665d0da4a9824830ca61d`. Sources read with `git show HEAD:<path>` and corrective ranges with `git diff HEAD^ HEAD`.  
**Date:** 2026-12-13  
**Axis:** Logical state, binding lifetime, native reconciliation, callback provenance, and shutdown. Independent, adversarial, read-only. The other axis runs in parallel. This report relies on independent evidence and is filed verbatim by the lane owner.

**Verdict: NO-GO** — all five prior State findings closed. One P2 finding blocks. I pre-commit to GO on a revision that resolves P2-6 as specified.

---

## 0. Evidence base

- Read the review brief, first-round State report, merged remediation plan, interface acceptance, and controlling draft sections on attachment, workbench state, and tab binding at lines 39–53 and 75–99.
- Read core `_workbench.py:117–407`, `_view.py:9–40`, and `tests/test_magic_tabs.py:13–108`. Read Qt `extensions/magic_tabs.py:21–171` and `tests/test_magic_tabs_qt.py:148–323`. Traced Qt `native_host.py:77–102,239–294`, `windows.py:103–131`, and the launcher at `examples/run_grid_app_unified.py:28–33`.
- The permitted pytest runs passed with bytecode and pytest caching disabled. Core passed 4 tests and Qt passed 7. Read-only stdin probes used the Qt fixture in offscreen Transactional Mode. The exact three revisions matched at entry and exit, with empty `git status --short` in each checkout.

### Prior-Finding Closure Table

| State finding | Result | Original counterexample rerun by this replacement reviewer |
| --- | --- | --- |
| P2-1 | Closed | Closed the main native window from a timer during `root.host.exec()`, then called `root.close()` in `finally`. Native unmount, release, and disposal were complete on return. With a docked and a floating tab together, each retired once without a deferred-delete drain. |
| P2-2 | Closed | Moved and re-floated the Inspector in one turn, then closed the still-visible old window. The successor remained floating with its edit count and re-docked on its own close. |
| P2-3 | Closed | Left and Ctrl+Tab selected the attached page in both Qt and the controller. Projection application emitted no additional commit. The distinct unchanged-ID reconciliation failure is P2-6. |
| P2-4 | Closed | `dispose()` inside the first tab’s close callback immediately rejected a nested open. The callback returned before the second tab’s release and disposal notice. |
| P2-5 | Closed | A throwing release produced one diagnostic and one close notice. `close()` returned `Applied`, and retry produced no new callbacks. |

The remediation plan records Code P3-1 as a host-context typing follow-up.

### Changed-Range Analysis

The core patch keys the authored workbench by controller identity, registers outlet availability explicitly, defers disposal during callbacks, and logs retirement failures after consuming their one invocation. The Qt patch moves hold completion into native teardown, maps keyboard gestures to attached page IDs, and checks the live projection before applying delayed selection. The fixture keys floating windows by presentation identity. The corrective ranges stay within Magic Tabs and its focused tests. P2-6 is a bounded Qt adapter defect. The selection effect still omits page topology from its dependencies. No new architectural root was established.

## Problem, requirement provenance, and scope

The user authorized one Inspector with an explicit opening destination and exactly-once binding retirement across move, detach, native re-dock, and close before first render. The accepted draft also requires the Qt adapter to apply the committed selection by attached tab ID after reconciliation without echoing a native activation. Same-region move is an exposed command in this slice. P2-6 reproduces through that command with the existing Qt host.

Authorized changes cover the Magic Tabs modules, Qt extension, and focused tests. The design, compiler, runtime, mount machinery, generic Qt host, and other backends are reference material. An in-memory adapter-only change restored selection in both P2-6 reproductions without a second arrangement commit. The existing path supports the remedy.

**Optional Qt host follow-up.** Synchronous `QtRoot.close()` from a native `on_mount` can interrupt generic reconciliation. A plain `WindowRoot` with a dynamically added button reproduced a native host assertion and missed the button’s unmount. Posting the same close through `QTimer` completed both callbacks. The runtime could defer teardown through native reconciliation as it does during a render flush. This external edge affects reentrant host shutdown. Ordinary post-loop shutdown passed and the edge does not block this checkpoint.

## 1. Findings

### [P2-6] Qt can leave the wrong tab visible after page reconciliation

**Location and invariant.** `_Pane` in Qt `extensions/magic_tabs.py:129–142` schedules selection only when `region.selected` changes. Qt can change its current widget when pages are reordered or removed. The adapter must reapply the committed selection after pages attach, by ID and without an activation echo. The controlling draft specifies this at lines 51 and 81.

**Reproduction and impact.** Open A and B in `left`, select A, and drain Qt events until A is visible. Run `desk.move(a, region="left")` and drain again. Native order is `[B, A]`, but Qt displays **B** while `Region.selected` and `Arrangement.active` both remain **A**. An action using the active ID can target a different Inspector from the one on screen.

The same root appears on removal. Open A, B, and C in `left` with C selected. Move A to `right` and click its still-attached old page before reconciliation. The controller rejects that click and preserves the snapshot. After reconciliation, the left pane displays B while its committed selection remains C.

**Correction and closure.** Reapply the current selected ID after changes to the pane’s ordered pages, retaining the stale-application checks. Adding `region.tabs` to the effect dependencies in a read-only, in-memory probe corrected both sequences without an extra arrangement revision. Add a native fixture case that asserts the visible page ID after the same-region move and after the rejected departing-page click.

## 2. Invariant analysis

- The focused fixture closed a tab before presentation and retired it once. Ordinary move, float, and native re-dock preserved the original binding and edits. A coalesced move and close retired after unmount.
- Mounted close and host shutdown ran the Inspector’s reactive effect cleanup and native unmount before release. Disposal inside a bind rejected nested dispatch, retired the abandoned binding once without a close notice, and disposed the previously committed tab separately.
- Two workbenches under one root opened and floated the same local tab ID. Closing one native window re-docked only its owner. Both bindings retired once on root teardown.
- The checkpoint keeps arrangement state in memory and adds no persisted write or restart transitions.

## 3. Risks and next action

Round-two native evidence covers offscreen Qt in Transactional Mode. The review brief records the earlier macOS and local wheel qualification. Correct P2-6 in the Qt extension on local `main`, rerun the focused suites and the two failing sequences, and re-review the corrected checkpoint. Release and wider feature work remain deferred.
