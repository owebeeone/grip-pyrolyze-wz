# Magic Tabs AppKit and Tk — Code-axis review

**Review object:** Combined Transactional Mode Inspector implementation for AppKit and Tk, under `PyRolyzeExtensionsDockingDesign.md` at accepted draft revision `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Baseline:** AppKit `b965f154cefc1f74a656b374ebc800fbe3205b9f` over `6cee7fe30ac874e3e474889923f201ec89a93112`. Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b` over `32c87d436536e325ffbf9c5a7fefdead659c05af`. Reference core `7ee3148645933e3196b89ff05d7f740f5330f370` and Qt6 `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`.  
**Date:** 2026-12-13  
**Axis:** Architecture, native call paths, attachment and selection contracts, and compatibility. Independent, adversarial, read-only. The other axis runs in parallel. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P2 findings in AppKit block acceptance. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

## 0. Evidence base

- Verified both backend HEADs, parents, and clean working trees, plus the three reference HEADs, before and after review. Read the backend diffs from the clean clones and the design, shared controller, and Qt implementation using `git show`.
- Read `MagicTabsBackendsReviewBrief.md`, the accepted outcome in `MagicTabsInterface-RemPlan.md`, the Qt checkpoint in `MagicTabsInspectorReviewBrief.md`, and the design’s Workbench attachment, Workbench state interface, and Test strategy sections.
- Traced AppKit `extensions/magic_tabs.py:19–121`, `native_host.py:322–354,947–1026`, and `native_kinds.py:338–360`. Traced Tk `extensions/magic_tabs.py:15–213`, `engine.py:84–138`, and `native_host.py:267–317`. Compared core `_workbench.py:175–190,324–343` and Qt `extensions/magic_tabs.py:61–157`.
- Ran the prescribed focused suites with the clone sources and exact core reference on `PYTHONPATH`. AppKit passed 3 tests across `tests/test_magic_tabs.py` and `tests/test_managed_windows.py`. Tk passed 9 tests across `tests/test_magic_tabs_tk.py` and `tests/test_rr_l27_notebook_tab_text.py`. Read-only probes reused the native fixtures through stdin and confirmed clone imports.

## Problem, requirement provenance, and scope

The user authorized the accepted Qt Inspector workflow on AppKit and Tk, commits for both, and one combined review. The required slice covers explicit placement, native selection, logical moves, owned floating windows, re-docking on native close, and one-shot retirement. The accepted design §Work­bench attachment specifies how to handle live native input across reconciliation. Its Workbench state interface makes the shared controller authoritative for selection.

Each backend seam addresses a demonstrated failure in its ordinary entry point. Suppressing AppKit’s new registration in memory caused its existing fixture to fail with `_TabContents requires a host with authored mount planning`. The registration follows the existing Qt host pattern and reuses the host engine. Substituting Tk’s parent-revision inference in memory caused its fixture to fail when adding a root-parented frame to the nested Notebook. The patch follows the existing Direct Mode parent rule in Transactional Mode and preserves explicit `master`, as the focused fixture verifies. Both corrections stay within the authorized backend code and tests. The two findings can be closed in the AppKit extension and fixture. Core, Qt, GRIP, and Admin are reference-only.

**Separate release follow-up.** Both backend manifests accept the tagged PyRolyze `v0.1.4`, which lacks `pyrolyze.magic_tabs`, although both optional extensions import it. A distribution assembled from those allowed versions would fail to import the extension. Establish the dependency floor and run an isolated install check when qualifying a release. This does not block the exact source tuple under review.

## 1. Findings

### [P2-1] AppKit discards a queued activation for a tab that stays attached

**Location:** AppKit `extensions/magic_tabs.py:60–62,79–89` and `native_host.py:322–354`.

**Invariant:** The AppKit adapter must capture the ID represented by an attached segment and deliver the action after reconciliation if that tab remains in the sending region. The accepted design §Workbench attachment states this explicitly.

**Reproduction:** Use the mounted AppKit fixture. Open A, B, C in the left pane and drain. Call `workbench.move(b, region="left", before=a)` and leave native publication pending. The attached segmented control still displays A, B, C. Set its selected segment to `0` and use `strip.sendAction_to_(strip.action(), strip.target())`, as the existing fixture does. Drain. The action is accepted by the native target, but B remains active and its content stays visible. The same failure occurs when sending the action from the engine’s existing `placement_probe` while the old strip is still attached. Reordering changes the strip key, and invalidating the old native event token discards the captured action before `_select` can translate it to A.

**Correction and closure:** Preserve the attached ID through an eligible strip replacement and apply the selection after reconciliation when the tab still belongs to that live region and workbench. Verify that the sequence above selects and displays A exactly once. Repeat with A moved to another region or its workbench disposed and verify that the old action has no effect.

### [P2-2] AppKit leaves the native strip on a rejected selection

**Location:** AppKit `extensions/magic_tabs.py:60–62,85–89`. Core `_workbench.py:324–332` rejects nested commands without publishing a projection.

**Invariant:** The AppKit adapter must keep its strip and visible content consistent with the committed selection when the controller rejects a native action.

**Reproduction:** Open A and B in the fixture, with B selected. Wrap the fixture’s binding callback so a third open sets the native strip to segment `0`, sends its action, pumps the normal Cocoa run loop with `drain()`, then raises an exception to abort the binding. The nested `select(A)` is rejected while the open command is in progress. The outer open also rejects and publishes no change. After another drain, the native strip remains on A while the same committed snapshot and visible page still show B. No replacement strip or retired event token is involved.

**Correction and closure:** When selection is rejected, reapply the committed selection to the live strip without emitting another action. Run the rejected-bind scenario and assert that the snapshot is unchanged, the strip returns to B, the visible content still shows B, and no selection echo occurs.

## 2. Invariant analysis

- Tk resolved pointer and keyboard input against attached page IDs. On Tk 9.0.3, a wheel gesture selecting a retained page during a pending move activated that page exactly once. A wheel gesture targeting a departed page left the committed selection unchanged. Programmatic selection and reorder in the focused fixture produced no selection echo.
- Both adapters ignored a late close from a replaced native floating host in their fixtures. Owned windows re-docked through the native close route, content retained its edit state through moves, and binding release was observed once after unmount. The close-before-first-render cases passed.
- AppKit’s existing managed-window fixture passed in Transactional and Direct modes. Registration uses the existing engine, runs only in Transactional Mode, and bypasses an absent authored-mount module on older core versions. Ordinary package imports retain their existing shape.

## 3. Risks and next action

The native Tk probes exercised macOS Tk 9.0.3. Other Tk versions may supply different stock wheel bindings. The AppKit counterexamples exercised Cocoa target/action dispatch on mounted controls.

Correct both AppKit selection paths in one revision and rerun the counterexamples and focused suites against the resulting tuple.
