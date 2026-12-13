# Magic Tabs delivery — Code-AXIS REVIEW

**Review object:** Combined Magic Tabs development delivery, including the shared module, three native adapters and their fixtures, and the opt-in Gyldan Admin Inspector pilot. Controlling DRAFT is `dev-docs/PyRolyzeExtensionsDockingDesign.md`, status “Proposed implementation design and test strategy,” at the design revision below.  
**Date:** 2026-12-13  
**Axis:** Architecture, interface contracts, and native call paths, including the Admin command-line surface. Independent, adversarial, read-only. The other axis runs in parallel. Filed verbatim by the lane owner.

| Repository | Reviewed revision | Baseline |
| --- | --- | --- |
| PyRolyze | `9b33087593fdb1ea67c124748697b46f1d1a4fdc` | `7ee3148645933e3196b89ff05d7f740f5330f370` |
| Qt6 | `91510f336f85a62cab51a370435e88517382d478` | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` |
| Tk | `7e12459eb8eb0cbbf44548ae0661ef8afb8908ed` | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` |
| AppKit | `ca7f17ba7fb3784132cd4487f921b12eb6e00916` | `39a6f69989580f511ee7265393dbd1cf93eabf25` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `e35e43f18767bd76f932ce07b14b54e6de31e29a` |
| Design | `5cd08d55585d2a7b07f8f786bbdb8e74b1f7b3b9` | New document snapshot |

**Verdict: NO-GO** — Seven P2 findings block. One P3 finding is nonblocking. I pre-commit to GO on a revision that resolves P2-1 through P2-7 as specified and passes their closure tests and the focused gates.

## 0. Evidence base

- Verified `git rev-parse HEAD` and clean `git status --porcelain` in all six isolated checkouts at entry and exit. Each implementation baseline matched `HEAD^`. `git diff --check HEAD^ HEAD` was clean across the five implementation commits. Inspection used the pinned worktree files, `git show`, and implementation diffs. No source, staging, or dependency changes were made.
- Read the controlling design’s Requirements, Workbench attachment, Workbench state interface, Responsive layouts, Native release handoff, Edge split design, Crowded tab selection, Packaging and delivery, Test strategy, and Implementation validation sections. Also read the workspace and member instructions, delivery brief, initial Inspector and AppKit/Tk review briefs, interface remediation plan, and narrow AppKit shutdown deferral. The design snapshot contains the prior outcome summaries and interface remediation plan. The individual historical reports linked by those documents are absent from the snapshot.
- Inspected PyRolyze `src/pyrolyze/magic_tabs/_layout.py:9–88`, `_responsive.py:14–120`, `drag.py:16–100`, `_workbench.py:20–491`, `_view.py:9–40`, `_choice.py:8–12`, and `__init__.py:1–50`. Inspected Qt `src/pyrolyze_qt6/extensions/_tab_drag.py:31–282`, `_tab_chooser.py:12–83`, and `magic_tabs.py:26–192`. Inspected AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:26–376` and `magic_tabs.py:26–247`, and Tk `src/pyrolyze_tk/extensions/_tab_docking.py:23–338` and `magic_tabs.py:17–207`.
- Read Gyldan Admin `README.md:10–46` and ran Admin’s top-level `--help` before reading implementation or design. Read the sample command’s help for comparison. Then traced `main.py:10–69`, `shell/desktop.py:268–305,393–454,515–559`, `shell/magic_tabs_inspector.py:12–34`, and `pyproject.toml:10–21`. The focused pilot regression drives a window-level Qt pointer gesture and checks the existing tap and pinned inspection.
- Ran the specified `pytest -p no:cacheprovider -q --tb=short` gates with bytecode disabled and the pinned source paths. Core `tests/test_magic_tabs.py` passed 7 tests. Qt `tests/test_magic_tabs_qt.py` passed 15 offscreen. Admin’s `instances_follow or inspector_stays or magic_tabs_pilot` selection passed 3 tests with the development packages and passed 2 with 1 skipped using the released pins. Both Admin configurations deselected 17 tests.
- Executed the checked-in AppKit `native-docking` and Aqua Tk `docking` fixture cases directly from their in-memory harnesses, sequentially, in Transactional Mode. Both passed. Additional stdin probes reused those fixtures and the Qt fixture for the findings below. A development-path Admin stdin probe passed `--magic-tabs-inspector --no-state` through `main()` and observed a pilot with `inspection` and `comparison` widgets. No sample catalog was written for the CLI walkthrough.

## Problem, requirement provenance, and scope

The user approved a shared, toolkit-independent Magic Tabs implementation, native interaction parity, and one opt-in Admin Inspector. The requested workflow moves real tab content among app-defined regions while preserving its ID and tool context. A release may commit only the cue actually shown for the eligible native target. The chooser must reach crowded tabs and clear temporary previews. Responsive layouts must restore wider placement and keep resize separate from committed arrangement changes. The controlling DRAFT adds specific invariants for the foremost native hit host, per-tab detach eligibility, and a usable single-pane fallback.

The failures below occur in the shared controller, adapter hit or preview handling, and Admin opt-in diagnostics. The native counterexamples used the existing Transactional hosts. The Admin development and released-pin probes established that the existing source override and default dependency paths are viable. Each correction fits within the shared module, the affected adapter or fixture, or the Admin pilot entry point and documentation. No finding requires a generic host or GRIP change, a dependency installation, a change to GyldanDB, or a migration of other Admin tools.

The AppKit nested Cocoa root shutdown outcome remains deferred. The AppKit finding below concerns an ordinary open window and an overlapping view. Native drag-to-tear-out, public release, and durable persistence are outside this checkpoint. The fixes target the corresponding local `main` branches for the working-development checkpoint. Release line and level are unassigned.

## 1. Findings

### [P2-1] AppKit accepts a drop through a foreground control

**Location.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:292–318,324–335`.

**Invariant and reproduction.** The DRAFT’s Native release handoff requires the AppKit adapter to resolve the foremost eligible native host. The adapter checks the event window and then searches pane rectangles. In the mounted AppKit fixture, I placed an ordinary `NSButton` above the empty right pane, leaving the left source tab uncovered. AppKit’s native `hitTest_` at the destination returned the button. A left-to-right gesture through `NSApplication.sendEvent_` still painted and acknowledged a docking cue at that point. Mouse-up committed the move into the covered pane.

**Correction and closure.** Resolve source and destination using the foremost native view and its registered pane or strip ancestry. Keep the marker hit-transparent. Repeat the native fixture with the foreground button and verify no cue or commit over it. Remove the button and verify the same gesture succeeds.

### [P2-2] Tk rejects valid edge splits when native tab slots are clipped

**Location.** Tk `src/pyrolyze_tk/extensions/_tab_docking.py:193–235` and shared `src/pyrolyze/magic_tabs/drag.py:56–73`.

**Invariant and reproduction.** The shared drag contract must accept an eligible edge using the original pane geometry. Tk’s measurement reports only IDs whose slots can be sampled. The shared `resolve()` uses that list as proof of full attached membership, including for edge targets outside the strip. In the mounted Aqua fixture at `300×360`, the right pane occupied 148 pixels before the drop, enough for two 64-pixel panes and a 4-pixel divider. Its notebook had 180 attached tabs and the adapter reported 92 measured slots. Dragging from the left to the right edge of the right pane produced no move. The same path succeeded in the sparsely populated fixture.

**Correction and closure.** Represent complete attached IDs separately from measurable slots. Validate model membership against the attached order, use measurable slots for insertion, and use the pane bounds for an eligible body-edge split. Add the clipped-strip fixture and verify the cue, the committed split and divider, and rejection of an insertion whose anchor has no usable geometry.

### [P2-3] A selection in the narrow layout publishes the projected layout as committed placement

**Location.** PyRolyze `src/pyrolyze/magic_tabs/_workbench.py:179–192,219–234,408–420`.

**Invariant and reproduction.** The DRAFT’s Workbench state interface and Responsive layouts sections separate resize projection from committed arrangement. A semantic selection can commit the active ID without changing the docked layout. In a two-pane workbench with A on the left and B on the right, shrink to `single`. `snapshot` still contains `left,right` while `presentation` contains `single`. Select A from `single`, as a native chooser does. `snapshot` now contains `single`. Grow the workbench and `presentation` restores `left,right`, but `snapshot` still contains `single`. A host reading the committed arrangement receives a pane tree the operator never edited.

**Correction and closure.** Commit the selection against the committed arrangement and update the visible projection separately. Test shrink, choose the other tab through the narrow pane, and grow. Assert one committed selection change with the prior committed placements, the selected active ID, and restored wide order.

### [P2-4] A responsive configuration can designate a layout that never fits as its terminal fallback

**Location.** PyRolyze `src/pyrolyze/magic_tabs/_responsive.py:35–47,64–70,109–120`.

**Invariant and reproduction.** The DRAFT’s Responsive layouts section requires a single group when no multi-pane layout fits. Construction checks that a variant has unconditional thresholds. The variant can still be multi-pane. When every variant fails `_fits()`, `project()` chooses that same nonfitting variant. A `Workbench` with an unconditional two-pane variant is accepted. Reporting `100×200` yields two 48-pixel panes, below the shared 64-pixel minimum, and the controller supplies no narrow group.

**Correction and closure.** Require a valid unconditional single-pane fallback at configuration time or make the controller provide the documented single-group fallback. Cover the accepted two-pane-only configuration and a valid setup whose wide variant fails the geometric fit check.

### [P2-5] Explicit tear-out has no per-tab eligibility

**Location.** PyRolyze `src/pyrolyze/magic_tabs/_workbench.py:20–35,135–156,273–288`.

**Invariant and reproduction.** Requirements 7 and the Workbench attachment contract put per-tab eligibility in the controller that accepts detach. `TabBinding` carries no eligibility and `Workbench` has one Boolean for all tabs. I registered the outlet, opened an ordinary tab and a tab representing a protected tool, and called `detach()` for each. Both returned `Applied`. The app can choose which buttons to render, but every call through the shared command faces the same global gate. An app has no way to exercise both permissions in one workbench.

**Correction and closure.** Give the app a per-tab binding capability or controller-owned eligibility policy while retaining dock-only behavior without an enabled outlet. Open both tab types in one workbench. Verify the denied tab stays docked without a commit, and the allowed tab can detach and re-dock with its original identity and binding.

### [P2-6] Qt keeps showing a peek after the pointer leaves the chooser

**Location.** Qt `src/pyrolyze_qt6/extensions/_tab_chooser.py:26–31,64–83`.

**Invariant and reproduction.** Requirement 10 and Crowded tab selection require restoration when the pointer leaves the preview entry and on dismissal. The Qt adapter handles hover and restores on menu hide. In the mounted offscreen fixture with B committed at index 1, I hovered A at index 0 and observed its native page. Delivering `QEvent.Leave` to the still-open menu left index 0 visible with B still committed.

**Correction and closure.** Restore the committed page when the pointer leaves the preview entries while leaving the menu usable. Exercise hover, leave with the menu open, re-enter, select, and Escape. Check the visible page and committed ID separately.

### [P2-7] Tk keeps showing a peek after the pointer leaves the listbox

**Location.** Tk `src/pyrolyze_tk/extensions/_tab_docking.py:82–87,307–338`.

**Invariant and reproduction.** The Tk adapter owns the same chooser guarantee. It previews on motion and restores on popup dismissal. In the mounted Aqua fixture, I opened the chooser, hovered an inactive entry, and sent the native `<Leave>` event to the listbox. Its previewed notebook page remained visible while the chooser stayed open and the committed active ID was unchanged.

**Correction and closure.** Bind pointer exit to restoration of the committed notebook page, preserving the chooser’s keyboard interaction. Exercise a leave and return through the mounted widget and verify that leaving clears the peek, re-entry can preview again, and a choice commits once.

### [P3-1] Admin reports missing development packages as an Inspector rendering failure

**Location.** Admin `src/gyldan_admin/main.py:44–61`, `src/gyldan_admin/shell/desktop.py:403–421`, and `README.md:32–46`.

**Invariant and reproduction.** An operator requesting the development pilot needs an actionable dependency diagnostic. `--help` presents the flag as a development pilot with no stated default or setup pointer. With the installed released pins and the flag enabled, Admin accepted startup. Opening an Inspector then registered its tap and returned a `QLabel` with `PYR-E-PHASE4-WITH-CONTAINER` from the older PyRolyze compiler. Neither the launch nor the placeholder identified the dependency setup. The development-source launch rendered both panes.

**Correction and closure.** Connect the opt-in flag to a capability check on the opt-in startup path and name the documented source setup in the diagnostic. State in help that the flag defaults to off. Verify that the released pins give an actionable error immediately with the flag, the development path mounts the pilot, and the unflagged released path still opens the standard Inspector.

## 2. Invariant analysis

- The dependency direction held. Core has no native toolkit or GRIP imports. The adapters depend on the shared module. Admin’s pilot import is behind the flag and first Inspector mount. The normal released dependencies passed the focused live-row and pinned-Inspector cases. The development-path CLI probe selected the pilot, and the native drag regression retained the same Admin tab, GRIP tap, pinned result, and reference navigation.
- The ordinary split and move cases exercised the existing mounted widget geometry. Qt, AppKit, and Tk passed their authored native fixture journeys, including cancellation or early release, explicit tear-out, native re-dock, content lifetime, and wider layout restoration. Qt also returned an above-edge proposal for a crowded target in an inspection of actual offscreen widget coordinates.
- Release protection held in the authored early-release and cancellation cases. The new counterexamples establish two other boundaries. A painted AppKit cue can still refer to a pane behind the actual hit view. Tk can reject a geometrically eligible edge because its visible-slot list also serves as the attached-ID list.
- The shared responsive path preserves identity, fits and restores a valid wide profile after resize, and leaves the original snapshot intact during resize alone. The separate selection probe exposed the incorrect committed layout after a chooser action.
- The prior Inspector review brief establishes the scope of its accepted lifecycle slice. The AppKit/Tk brief and shutdown finding establish the deferred shutdown sequence. Neither record supplied evidence about the newly reproduced open-window overlap, crowded Tk geometry, or chooser exit cases.

## Surface

The flag belongs on `gyldan-admin` because it changes the Workbench’s presentation for the process. `gyldan-admin-sample` creates or simulates sample data and has no role in enabling the pilot. The flag is reversible by closing the run and omitting it on the next launch. The outer Admin tab supplies the close action. `--no-state` provides a one-off run without writing the desktop layout.

From help alone I could identify the pilot flag and a catalog argument. I had to consult the README to learn which two source directories to put on `PYTHONPATH`, that the pilot appears inside an Inspector opened from a row, and how to exercise it. The README gives a working source-path launch. Its ordinary sample setup uses Windows `.venv/Scripts` examples before the pilot switches to a POSIX `.venv/bin` example, so a macOS operator must translate the sample command when starting from scratch. The new flag’s off-by-default behavior and the missing-development diagnostic are covered by P3-1. The existing `--state` option names its default and describes the `--no-state` override.

## 3. Risks and next action

The AppKit and Tk evidence covers the native macOS platforms used by the fixtures. Qt’s focused run here used the offscreen plugin. Full cross-platform qualification, Direct Mode, and durable arrangement storage remain outside the evidence of this review.

Prepare one bounded remediation patch for P2-1 through P2-7 and repeat each originating counterexample on the corrected tuple before accepting the development checkpoint.
