# Magic Tabs AppKit and Tk — STATE-AXIS REVIEW

**Review object:** Combined first Inspector workflow in the settled AppKit and Tk commits. Acceptance review, 2026-12-13.  
**Baseline:** AppKit `b965f154cefc1f74a656b374ebc800fbe3205b9f` over `6cee7fe30ac874e3e474889923f201ec89a93112`. Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b` over `32c87d436536e325ffbf9c5a7fefdead659c05af`. Core reference `7ee3148645933e3196b89ff05d7f740f5330f370`. Qt reference `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`. Design snapshot `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Date:** 2026-12-13  
**Axis:** State and native presentation lifetime, with emphasis on queued input, teardown, and failure recovery. Independent, adversarial, read-only, and peer-blind. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two AppKit P2 findings block the combined checkpoint. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

---

## 0. Evidence base

- Verified the five `HEAD` revisions and both implementation parents at the start and end. `git status --short` was empty for all five checkouts at both checks.
- Read both implementation diffs, the native fixtures, the backend host and lifecycle paths, and `MagicTabsBackendsReviewBrief.md`, `MagicTabsInterface-RemPlan.md`, and `MagicTabsInspectorReviewBrief.md`. Read the controlling design from `git show`, especially “Workbench attachment” and “Tab binding interface” at lines 47–99. Traced the pinned core controller in `src/pyrolyze/magic_tabs/_workbench.py:175–231,291–304,324–402`, its view attachment in `_view.py:9–40`, and the accepted Qt adapter as references.
- Ran the prescribed cache-disabled focused tests from the clean clones. AppKit `tests/test_magic_tabs.py tests/test_managed_windows.py` passed 3 tests. Tk `tests/test_magic_tabs_tk.py tests/test_rr_l27_notebook_tab_text.py` passed 9 tests on Aqua Tk 9.0.3.
- Ran read-only native stdin probes with bytecode writes disabled and imports verified against the clones. Reproduced each AppKit finding through the ordinary Transactional `mount_root` fixture. Separately confirmed AppKit native view retention and target teardown, Tk frame and Tcl callback teardown, and the necessity of both backend setup changes through in-process reversions.

## Problem, requirement provenance, and scope

The user authorized implementing the first reviewed Qt Inspector workflow for AppKit and Tk, committing the two implementations, and reviewing them together. The required workflow includes native selection, logical moves, owned floating windows, re-docking on native close, and one-shot binding retirement, including close before first render. The accepted design and Qt checkpoint define the behavior. Selection must resolve against the native page acted on, survive reconciliation if that page remains attached, and keep the displayed selection consistent with the committed arrangement.

The two approved backend setup changes address failures through the ordinary host routes. Suppressing AppKit's new engine registration in memory caused `ValueError('_TabContents requires a host with authored mount planning')`. Restoring Tk's parent engine implementation in memory caused Tcl to reject `.!frame` as a page of the nested notebook. The working implementations reuse the existing engine and `Notebook` parent paths. Neither finding requires an additional dependency or infrastructure prerequisite. Local event capture, validation, and reconciliation in the AppKit extension are sufficient. The editable scope is the two extensions, the authorized AppKit registration and Tk parenting seams, and their fixtures. Core, Qt, GRIP, and Admin remain reference-only.

## 1. Findings

### [P2-1] AppKit drops valid queued selection when a reorder replaces the strip

`src/pyrolyze_appkit/extensions/magic_tabs.py:60–62,79–89` keys the segmented control by its entire ordered ID tuple. The existing native dispatch bridge checks that the originating control's token is still current when delivering the queued action, at `src/pyrolyze_appkit/native_host.py:322–354`. When a reorder replaces that control, the bridge drops the action before the adapter can validate whether the tab remains attached. The adapter owns this invariant under the design's “Workbench attachment” contract at line 51.

Reproduce in the native fixture by opening A, B, C in one region and draining. Call `workbench.move(a, region="left")` to queue the new order B, C, A. Before draining, use the still-displayed control to select segment 1 and send its native action, which identifies B on that control. Then drain. The replacement strip displays B, C, A with segment 2 highlighted, the snapshot remains active on A, and only `A 0` is visible. B never left the pane and its input was lost. The existing fixture covers a different case where the old action refers to a tab that moved to another pane.

Capture the acted-on attached ID at native delivery, carry it across strip reconciliation, and accept it only while the current attachment still presents that ID in the sending region. Add a native regression for the sequence above, asserting that B becomes active and visible. Keep the departed-page case to verify that a superseded control cannot select a tab that has left its region.

### [P2-2] AppKit leaves the native highlight on a rejected tab

`src/pyrolyze_appkit/extensions/magic_tabs.py:60–62,84–89` discards the result of `Workbench.select` after the segmented control has already changed its selection. When the selection is rejected and nothing publishes another projection, the highlight can stay on a different tab from the visible page and model. The workbench correctly rejects nested commands under the design's state interface at lines 77–83. The adapter owns reconciliation of the native control after the rejection.

Reproduce with A and B open in the left pane and B selected. In the binding factory for a third open, use AppKit's native action path to select A, let the native run loop deliver the action while the factory is still running, then raise `ValueError` to reject that open. After draining again, the snapshot is the exact pre-open snapshot, `Second 0` is the only visible page, and `selectedSegment()` is `0`, highlighting A. The inconsistent highlight persists without a later render.

On rejection, reapply the current committed selection to the still-live strip without emitting an activation. Add the nested-loop native regression and assert that snapshot identity and revision, the highlighted segment, and visible content all still identify B. Assert that the corrective write produces no extra activation.

## 2. Invariant analysis

- Both native fixtures passed close before first render, logical moves, owned window replacement with an old close request, re-dock on current-window close, and release after the content's native unmount callback. The Tk lifetime case also passed teardown after its main loop exited.
- The AppKit retention probe verified that an inactive tab's native button stays mounted and is the same object when shown again. Closing it while inactive produced one unmount followed by one release. The retired strip lost its target and action. A separate editable-field probe confirmed that hiding the old page ended its native field editor.
- The Tk probe opened tabs before host startup and verified that the native frames belonged to the notebook and stayed alive across selection. Replacing the workbench with one reusing the same local IDs destroyed the old frames and notebook, retired the old bindings, and removed the per-notebook wheel bindings and their Tcl commands. The focused fixture also passed stale input for a departed page and programmatic projection without a synthetic activation.

## 3. Risks and next action

Native runtime evidence covers macOS AppKit and Aqua Tk 9.0.3. The Tk verdict also uses source tracing for toolkit-dependent bindings. Correct the two AppKit selection paths on AppKit `main`, with release line and level unassigned, then rerun the original counterexamples and both focused gates against the revised combined tuple.
