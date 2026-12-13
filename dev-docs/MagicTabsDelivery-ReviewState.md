# Magic Tabs delivery — State-AXIS REVIEW

**Review object:** Combined Magic Tabs working-development delivery at the six pinned revisions below. The controlling draft is `dev-docs/PyRolyzeExtensionsDockingDesign.md`, marked “Proposed implementation design and test strategy.”  
**Baseline:** The five implementation ranges run from the listed baseline commits through the isolated snapshots. I read the draft with `git show HEAD:dev-docs/PyRolyzeExtensionsDockingDesign.md` and inspected implementation diffs and line-numbered source in the verified clean checkouts.  
**Date:** 2026-12-13  
**Axis:** State and lifecycle safety under reentrancy, resize, native input, presentation replacement, and failure. Independent, adversarial, read-only. The other axis runs in parallel. This report relies solely on its own evidence. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Eight P2 findings block. I pre-commit to GO on a revision that resolves P2-1 through P2-8 as specified.

---

## 0. Evidence base

| Component | Baseline | Reviewed snapshot |
| --- | --- | --- |
| PyRolyze core | `7ee3148645933e3196b89ff05d7f740f5330f370` | `9b33087593fdb1ea67c124748697b46f1d1a4fdc` |
| Qt6 | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` | `91510f336f85a62cab51a370435e88517382d478` |
| Tk | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` | `7e12459eb8eb0cbbf44548ae0661ef8afb8908ed` |
| AppKit | `39a6f69989580f511ee7265393dbd1cf93eabf25` | `ca7f17ba7fb3784132cd4487f921b12eb6e00916` |
| Gyldan Admin | `e35e43f18767bd76f932ce07b14b54e6de31e29a` | `a3b5706f014287e9dabe3705934ca08eb394a326` |
| Design | New document snapshot | `5cd08d55585d2a7b07f8f786bbdb8e74b1f7b3b9` |

- `git rev-parse HEAD` matched all six pins at entry and exit. `git status --porcelain` was empty for all six at both boundaries. The five implementation parents matched the listed baselines, and `git diff --check HEAD^ HEAD` passed in each.
- Authority and history read included the review-loop skill, workspace and member instructions, the delivery brief, the pinned design’s Requirements, Workbench attachment, Workbench state interface, Tab binding interface, Responsive layouts, Native release handoff, Edge split design, and Implementation validation. I also read the Inspector and interface review records and the specific AppKit shutdown deferral.
- Core source read included `src/pyrolyze/magic_tabs/_workbench.py:117–491`, `_responsive.py:14–120`, `_layout.py:15–88`, `_view.py:9–40`, and `drag.py:11–100`. I inspected the baseline `_view.py` subscription and `_workbench.py` publisher to distinguish the new notification-order regression.
- Native source read included Qt `src/pyrolyze_qt6/extensions/_tab_drag.py:24–282`, `_tab_chooser.py:12–83`, and `magic_tabs.py:39–192`, Tk `src/pyrolyze_tk/extensions/_tab_docking.py:34–338` and `magic_tabs.py:17–207`, and AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:26–376`, `magic_tabs.py:26–247`, and `_contracts.py:92–229`. I checked the corresponding native fixture cases.
- Pilot source read included `src/gyldan_admin/main.py:14–65`, `shell/desktop.py:270–305,393–454`, `shell/magic_tabs_inspector.py:13–34`, and the added live Inspector test in `tests/test_workbench.py`. I traced partial failure and close back through the existing outer tab, tap teardown, and Qt root retirement.
- The prescribed no-cache gates passed with the supplied interpreters and snapshot `PYTHONPATH` values. Core `tests/test_magic_tabs.py` passed **7** tests. Tk `tests/test_magic_tabs_tk.py tests/test_rr_l27_notebook_tab_text.py` passed **10** tests on Aqua. AppKit `tests/test_magic_tabs.py tests/test_managed_windows.py` passed **10** tests. I ran the Tk and AppKit gates and probes sequentially. Qt and Admin qualification results in the draft are prior evidence. I inspected their source and fixtures without rerunning those suites.
- The finding reproductions below ran as in-memory stdin probes with bytecode writes disabled. The AppKit and mounted Tk probes reused the pinned Transactional fixtures. The two standalone Tk geometry probes used realized Aqua notebooks and the production `TkDocking` implementation.

## Problem, requirement provenance, and scope

The user requested a shared, backend-independent docking model with app-defined regions, exact landing cues measured from real native widgets, stable per-tab context, optional floating windows, edge splits, a crowded-tab chooser, and responsive restoration. The user approved progression through the Qt fixture, one live Admin Inspector, and AppKit and Tk parity, then requested one combined review. The draft defines the controller’s publication and retirement responsibilities, each adapter’s native hit and painted-cue responsibilities, and the app’s content and context ownership.

The observed failures concern missing recovery transitions and incomplete validation inside those responsibilities. Two resize paths strand the presentation in a layout that no longer fits. Publication can deliver a projection after terminal invalidation or strand a logically closed tab in the native UI. Selection fallback can contradict the app’s declared tree. AppKit can release over a covered host, and Tk can authorize a clipped cue or deny a valid edge because tabs elsewhere in the same pane are clipped.

The existing Transactional route is feasible. The focused gates and successful counterexample controls exercised the current mounted lifecycle, and the Tk and AppKit failures were reproduced through the supported native paths. Each correction belongs in the responsible Magic Tabs module or adapter. There is no demonstrated prerequisite to alter generic host internals, GRIP, the database, other Admin workflows, or durable desktop state. The opt-in Admin shell and its existing Inspector context were within review scope. The approved nested Cocoa root-shutdown race remains a separately recorded deferral. No new external blocker was established.

## 1. Findings

### [P2-1] Splitting the narrow profile can eliminate the only fitting fallback

**Location and invariant.** Core `src/pyrolyze/magic_tabs/_responsive.py:64–76,109–120` and `_workbench.py:255–271`. The controller owes a usable single-pane projection when every multi-pane layout is too small, while preserving each remembered arrangement. Design requirement 13 and Responsive layouts items 2–3 establish that invariant.

**Reproduction and impact.** Configure a two-pane profile with `min_width=600` and an unconditional `single` profile. At `300 × 240`, open or project two docked tabs into `single` and apply the right-edge proposal. At `90 × 240`, `_fits` rejects the split, but `project` picks the same unconditional profile and returns the split unchanged. Both panes are 43 pixels wide against the 64-pixel minimum. Growing wide and shrinking to `90 × 240` again restores the same undersized split from memory.

**Correction and closure.** Keep a usable unsplit projection available independently of a remembered split that currently fails the fit check. Exercise a painted split in the narrow profile, shrink below the split minimum, grow enough to recover the narrow split, then visit wide and return to the extra-small extent. Check exact split restoration, one visible copy of every docked tab, stable bindings and active ID, and no resize-only commit.

### [P2-2] A measured resize can be dropped permanently during binding

**Location and invariant.** Core `src/pyrolyze/magic_tabs/_workbench.py:179–192,198–210,398–406` and Tk `src/pyrolyze_tk/extensions/_tab_docking.py:107–121`. The controller must eventually use the available native extent while serializing logical mutations. Design requirement 13 and Responsive layouts items 1 and 4 govern this behavior.

**Reproduction and impact.** In the mounted Tk fixture, select a two-pane profile at width 680. During a second tab’s synchronous factory, resize the window to `390 × 400`, pump the native event loop, and raise a binding rejection. Tk runs its layout job, clears the job ID, and calls `report_extent` while the controller is busy. After the factory returns `Rejected`, subsequent idle drains leave `left` and `right` visible at width 390. The previous committed snapshot is correctly intact, but the expected narrow presentation never arrives.

**Correction and closure.** Retain the latest valid extent arriving during a busy callback and apply it after the active operation unwinds if the workbench is live. Use the rejected-bind scenario to verify the narrow view appears without a second resize or a docking commit. Also dispose during the factory and verify that deferred geometry cannot republish a live presentation.

### [P2-3] Disposal during a projection callback allows the old projection to reach later subscribers

**Location and invariant.** Core `src/pyrolyze/magic_tabs/_workbench.py:179–192,330–345,414–420`. The Workbench state interface makes disposal immediately terminal and requires subsequent delivery to stop after disposal is requested.

**Reproduction and impact.** Open tab 1, subscribe two projection observers, and shrink. The first observer reads active tab 1 and calls `dispose()`. The second still receives the live projection with active tab 1 before both observers receive the terminal empty presentation. The continued nonterminal delivery is observable after controller invalidation. The new projection loop has no check between callbacks.

**Correction and closure.** Stop the interrupted nonterminal delivery at callback return while preserving terminal cleanup and the defined terminal notification. Trigger disposal from the first presentation callback on a resize and from the first committed callback on a command. Assert that later observers receive no interrupted live projection, nested commands reject, and all bindings retire once.

### [P2-4] A failing committed-state observer can strand a closed tab in the native view

**Location and invariant.** Core `src/pyrolyze/magic_tabs/_workbench.py:303–327,398–420,450–473` and `_view.py:30–40`. The controller must deliver the successful close to its presentation path so the binding can retire after its last native consumer. The binding contract at draft lines 97–99 requires one retirement and one logical-close notification.

**Reproduction and impact.** Mount a tab in the Tk fixture. After mounting, register a committed-state observer that raises `RuntimeError`. Close the tab and drain native idle work. The close raises, the committed tab list becomes empty, and the notebook still contains the tab. The only lifetime events are bind and mount. A retry encounters an already-closed logical tab. The old view subscribed to the committed feed, so a subsequently registered observer could fail only after that view had been notified. The new publisher runs every committed observer before it reaches the separate presentation feed.

**Correction and closure.** Isolate observer failures so an applied mutation still reaches continuing observers and the native presentation, and surfaces a consistent dispatch outcome. Report callback errors using the controller’s established error handling. Close a mounted tab with a throwing committed observer and a continuing observer. Verify one complete close notification to the continuing observer, native unmount, one binding release, and one logical-close notification.

### [P2-5] Closing an active float chooses the wrong fallback when input region order differs from layout order

**Location and invariant.** Core `src/pyrolyze/magic_tabs/_workbench.py:145–152,303–318`. The controller owns activation and must choose the first selected visible tab in layout order when no neighbor exists, as specified at draft line 81.

**Reproduction and impact.** Construct the workbench with IDs `("left", "right")` and `PaneGroup(("right", "left"))`. Open A in `left`, B in `right`, and C in `left`. Detach C, then close it. B is the selected tab in the first displayed pane. The controller activates A because `_close` iterates the constructor’s ID order. An immediate shrink will follow the wrong active tab.

**Correction and closure.** Use the active tree’s traversal order when selecting a fallback. Exercise reversed and nested trees, close an active floating tab, and confirm that the expected visible pane wins before and after resize. Retain the adjacent-tab preference for a docked close.

### [P2-6] AppKit accepts a release when a different native view covers the painted target

**Location and invariant.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:292–296,298–362`. The adapter must resolve the foremost eligible registered native host during hover and revalidation. Design requirements 5 and 8 and the Native release handoff establish this responsibility.

**Reproduction and impact.** In the AppKit native fixture, drag Inspector from left into the right strip and wait for the real marker’s `painted` acknowledgement. Add an `NSButton` above the target within the same native window without moving either pane. Verify that `NSView.hitTest_` returns the button for the release point. Deliver the mouse-up and drain the existing dispatcher. Inspector still moves from left to right. Both `_resolve` passes use rectangle containment and ignore the actual hit, so unchanged pane measurements allow the asynchronous commit through.

**Correction and closure.** Resolve native hits to the live registered pane or strip, with the marker transparent to input. Revalidate the live host during the existing deferred handoff. Repeat the occlusion test and cover the case where the obstruction appears after mouse-up but before the deferred check. Assert cancellation when the target loses eligibility and one commit for the unobstructed control.

### [P2-7] Tk authorizes a split whose essential outline is clipped

**Location and invariant.** Tk `src/pyrolyze_tk/extensions/_tab_docking.py:193–209,237–267`. Requirements 6, 8, and 9 and the Drop preview animation section require the exact split cue, including resulting panes and divider, to be shown before it authorizes a release.

**Reproduction and impact.** Put a 500-pixel-wide Tk docking frame inside a 350-pixel-wide clipping parent. On Aqua the right pane measured `(302, 78, 248, 250)` in screen coordinates. Drag to its visible left edge. The divider resolved to `(424, 78, 4, 250)`, outside the clipping parent. Native `winfo_containing` at the divider returned the outer toplevel. Tk still set `_painted` after its idle callbacks and committed a new `right.split-1` on release. Mapping the first marker frame after idle does not establish that the divider and outlines were visible.

**Correction and closure.** Establish that the complete required cue fits the visible native area before acknowledging it, and revalidate if clipping changes before release. The Tk adapter may decline an incompletely visible cue. Repeat the clipping test, then remove the clipping and confirm one successful split with the same gesture.

### [P2-8] Tk rejects a usable pane edge when crowded tabs have no visible slots

**Location and invariant.** Tk `src/pyrolyze_tk/extensions/_tab_docking.py:211–235` and core `src/pyrolyze/magic_tabs/drag.py:56–74`. The adapter and shared resolver must preserve eligible edge splits when the target pane can fit both resulting panes. Requirements 2 and 9 establish edge-split parity. A pane edge uses the measured outer allocation independently of strip insertion anchors.

**Reproduction and impact.** On Aqua, realize a `148 × 250` right pane with 150 open tabs. `Notebook.index("@x,y")` found 92 slots. Hover four pixels inside the right edge at mid-height. The native hit is the notebook and both resulting panes fit, but the resolver returns `None` because the measured strip IDs do not equal the full model membership. Supplying complete membership to the same resolver at the same point produces a right-edge proposal. A crowded region loses its edge-drop target despite enough pane space.

**Correction and closure.** Validate the native pane identity and live membership needed for an edge split without requiring measured geometry for every logical tab. Keep strip insertion tied to measured, valid anchors and keep empty-pane detection tied to the model. Exercise a native split beside a clipped strip and verify the cue and resulting allocation. Then exercise insertion and verify that the resolver never invents an anchor from an unmeasured slot.

## 2. Invariant analysis

- **Stable identity and retirement in ordinary transitions.** The native Tk and AppKit gates exercised logical close before render, normal move and teardown, edit state through detach and re-dock, stale floating-window requests, and exactly-once binding release. An additional core probe interleaved a wide-to-narrow resize, projected reorder, detach, re-dock, replacement float, close, and expansion. The old floating host could not affect its replacement, the closed tab did not return, and the surviving bindings were created once.
- **Resize and activation separation.** The interleaved probe confirmed that resize alone preserves snapshot identity, the active tab follows the narrow projection, and removed tabs are filtered from wider memory. The exact failure boundaries are losing the last fitting projection, losing an extent while busy, and choosing close fallback in constructor order.
- **Gesture identity and fail-closed release.** The core gate rejected a mismatched current cue, a cue from another drag, and duplicate release. The additional interleaving probe rejected a painted release after the source projection changed. Tk and AppKit fixtures rejected early release and Escape. Qt’s inspected path checks the current native hit with `QApplication.widgetAt`, invalidates on ungrab and window deactivation, and requires full marker paint. The demonstrated native failures occur where equivalent eligibility or visibility checks are missing.
- **Atomic split and unrelated panes.** The core fixture holds an unrelated weighted branch’s bounds steady across a split. The Tk and AppKit fixtures confirm the native split allocation and retention of the edited tab. The Tk clipping case violates release eligibility before this atomic mutation runs.
- **Admin context and cleanup boundary.** The pilot binds the existing `TabEnv` into one shared tab and the outer Admin record still owns the Inspector’s GRIP taps and close path. The reviewed fixture checks the live pinned inspection and tap identity after the native move. The pilot change does not write a new desktop-state format or relocate the owning context. Source inspection did not establish an independent Admin state blocker.

## 3. Risks and next action

The native counterexamples are macOS evidence. The report makes no new qualification claim for other platforms, Direct Mode, or native drag-to-tear-out. The operator-approved AppKit root-shutdown issue retains its existing disposition.

Prepare one bounded correction to the Magic Tabs core, AppKit and Tk extensions, and their regression fixtures, then replay P2-1 through P2-8 on a new pinned tuple. The proposed corrections target the working `main` branches of those components. Release line and level are unassigned.
