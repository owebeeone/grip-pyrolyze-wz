# Magic Tabs delivery remediation round 2 — CODE-AXIS REVIEW

**Review object:** Combined Magic Tabs delivery remediation, including the shared controller, Qt, Tk and AppKit adapters, and the opt-in Gyldan Admin Inspector pilot. The controlling DRAFT is `dev-docs/PyRolyzeExtensionsDockingDesign.md`, “Proposed implementation design and test strategy,” at the design revision below.  
**Date:** 2026-12-13  
**Axis:** Architecture, interface contracts, native call paths, and the Admin command-line surface. Independent, adversarial, read-only. This report relies on no evidence from the parallel review.

| Repository | Reviewed HEAD | Prior reviewed HEAD | Delivery baseline |
| --- | --- | --- | --- |
| Shared PyRolyze | `96e8a56b4f07cf322dbbe5c2b58c5510cfedf18a` | `9b33087593fdb1ea67c124748697b46f1d1a4fdc` | `7ee3148645933e3196b89ff05d7f740f5330f370` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `91510f336f85a62cab51a370435e88517382d478` | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` |
| Tk | `f40fd7a086f39ec710f984f0053a54e7c363a356` | `7e12459eb8eb0cbbf44548ae0661ef8afb8908ed` | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` |
| AppKit | `91e303bd6d4a75325fc4454964eb3f2089b613a1` | `ca7f17ba7fb3784132cd4487f921b12eb6e00916` | `39a6f69989580f511ee7265393dbd1cf93eabf25` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` | `e35e43f18767bd76f932ce07b14b54e6de31e29a` |
| Design | `c8fbafd6e0128a82208411a1b302a118345ec1e8` | `5cd08d55585d2a7b07f8f786bbdb8e74b1f7b3b9` | New design snapshot |

**Verdict: NO-GO** — Five P2 findings block the delivery checkpoint. Admin P3-1 remains open and nonblocking. I pre-commit to GO on a revision that resolves P2-1, P2-3, P2-8, P2-9, and P2-10 as specified and passes the focused gates.

## 0. Evidence base

- Verified the six isolated checkouts under `magic-tabs-delivery-r2.0b1xy860` with `git rev-parse HEAD` and `git status --porcelain=v1` at entry and exit. All matched the table and were clean. Inspected pinned sources, previous-to-current diffs, and delivery ranges. `git diff --check` passed in the five implementation repositories. It flagged Markdown hard line breaks in the imported round-one design records.
- Read the delivery brief, prior Code report, remediation plan, and the DRAFT sections on requirements, workbench attachment, committed state, responsive layouts, native release handoff, crowded selection, packaging, and validation. Traced shared `_workbench.py:181–301,404–437`, `_responsive.py:35–138`, and `drag.py:16–111`, Qt `_tab_chooser.py:12–97`, Tk `_tab_docking.py:62–90,159–258,293–374`, AppKit `_tab_docking.py:26–48,255–389`, and the corresponding fixture cases. Read Admin `README.md:10–46` and live help before implementation or design.
- Ran the four prescribed pytest gates with the pinned source paths, bytecode disabled, and no pytest cache provider. Tk passed 13, AppKit passed 10, and Admin passed 20. Qt initially returned 14 passes and one 25-second `replace_float` subprocess timeout. The full offscreen rerun passed all 15. Ran four relevant shared test functions in memory through the PyRolyze compiler, covering committed selection, fallback restoration, clipped insertion anchors, and per-tab detach.
- Reused the checked-in fixtures in memory for the native counterexamples below. The additional Aqua run used a `300×360` workbench with 180 attached destination tabs and 92 measurable slots. A native-event split produced pane widths of 72 and 72 within the original 148-pixel destination allocation. Separate probes exercised native keyboard events in the Tk and Qt choosers and launched the Admin pilot path with the installed releases. The Admin probe used no catalog or state file.

## Problem, requirement provenance, and scope

The user authorized shared toolkit-independent Magic Tabs, equivalent native workflows, and one opt-in Admin Inspector, then requested combined review and remediation. The DRAFT requires the foremost registered native drop target, the exact painted cue at release, distinct committed and responsive state, and predictable chooser focus. The current failures affect those approved behaviors directly. AppKit loses native coordinate precision before identifying the foreground view. Tk resolves the target by rectangle after discarding the hit widget’s pane ancestry. Responsive restoration can present a selection the controller has already replaced or discard a newly accepted split. Tk leaves keyboard focus in a withdrawn listbox.

The counterexamples ran against the existing Transactional hosts. AppKit already exposes the raw `NSEvent` point and Cocoa hit testing. Tk already identifies the actual native widget with `winfo_containing` and knows the registered pane ancestry and the marker widgets. The shared controller already owns both views of selection and the remembered profile. The chooser already owns its trigger, native notebook, and popup. These are supported implementation paths for bounded corrections. The Admin release defaults and documented development source override also work within the existing packaging arrangement.

Authorized changes are limited to the shared controller, affected backend adapters and fixtures, and accompanying design evidence. Generic native hosts, GRIP, GyldanDB, other Admin tools, and release infrastructure are reference dependencies. The operator’s AppKit root-shutdown deferral remains in force. None of the findings depends on that shutdown path. The proposed fixes target the corresponding PyRolyze, Tk, and AppKit `main` branches for the working-development checkpoint. A release line and level have not been assigned.

## 1. Findings

### [P2-1] AppKit rounds the pointer away from the foreground native control

**Location.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:267–285,326–353,368–380`.

**Invariant and reproduction.** The AppKit adapter owns the DRAFT’s foremost-native-hit check at hover and release. `_from_window` rounds before `_hit` converts the point back for Cocoa. In the mounted fixture I sent a drag at `round(target.x) + 0.25` and placed an `NSButton` with a left edge between the raw and rounded positions. Cocoa’s `hitTest_` at the raw event point returned the button. At the rounded point it returned the pane subtree. The adapter painted the marker and committed the move behind the button. The deferred path derives its saved screen position from the same rounded point.

**Correction and closure.** Preserve the raw Cocoa coordinates for native hit testing and the queued screen-coordinate check. Normalize a separate point where the shared placement calculation needs integer coordinates. Add fractional-boundary cover cases before hover, between paint and release, and between release and queued delivery. Require cancellation in each case and one matching commit when the control is removed. This is an incomplete correction of the original finding, localized to the AppKit adapter.

### [P2-3] Responsive restoration displays a tab whose selection has already been replaced

**Location.** Shared `src/pyrolyze/magic_tabs/_workbench.py:217–235` and `_responsive.py:72–88,113–124`.

**Invariant and reproduction.** The shared controller owns committed and displayed selections. Open `C` then `A` in `left` and `B` in `right`. Shrink to `single`, select `C`, then select `B`. The committed wide arrangement records `left=C`, `right=B`, and `active=B`. Grow back to wide. The presentation instead shows `left=A`, `right=B`, and `active=B`. `select` updates the committed arrangement and visible projection, but the saved wide profile retains `A`. The active-tab override hides that stale selection until the final active tab belongs to a different pane.

**Correction and closure.** Keep the saved pane selection consistent with an accepted selection for that arrangement. Replay the three-tab sequence and verify that the left pane presents `C`, the right pane presents `B`, the placements remain the same, and the resize emits no commit. The original two-pane counterexample now passes. This is a bounded correction to selection restoration in the shared controller.

### [P2-8] Tk accepts a split through a sibling foreground widget

**Location.** Tk `src/pyrolyze_tk/extensions/_tab_docking.py:159–212`.

**Invariant and reproduction.** The Tk adapter owns the DRAFT’s foremost-native-host check and exact landing feedback. `winfo_containing` returns the foreground widget, but `_resolve` walks its ancestry only as far as the workbench root, then picks a pane by rectangle. In the mounted Aqua fixture I placed an ordinary `tk.Button` as a sibling of the destination pane, above the target edge. The pointer’s real native hit was the button both before and after the marker appeared. The source notebook received the drag and release, and the controller committed a split under the cover.

**Correction and closure.** Resolve the actual widget to its registered pane and give the preview marker no authority over target choice. This requires either a hit path that skips the known presentation widgets or another supported Tk mechanism that preserves the original foreground hit. Add native tests with the cover present during hover and inserted after paint. Require no commit in either case, then remove it and verify the same gesture commits the painted pane and divider. This is a new finding with a bounded Tk adapter remedy.

### [P2-9] An eligible split from emergency mode is discarded at the same extent

**Location.** Shared `src/pyrolyze/magic_tabs/_responsive.py:72–88,126–138` and `_workbench.py:253–273`.

**Invariant and reproduction.** The DRAFT’s Responsive layouts section says a deliberate split edits the active variant. The controller owns that edit, including when an existing remembered split has become too small. At `300×200`, create a horizontal split of the narrow `single` pane. Report `100×200`, where the horizontal split falls back to `single`. The same pane has ample height for a vertical split. Call `split` below. It returns `Applied` and publishes `single.split-2` in a vertical tree. Report the identical `100×200` extent again. Presentation reverts to `single`. At `300×200` it restores the old horizontal `single.split-1`. The emergency branch ignores the accepted layout when selecting and saving the active profile. Adapter relayout normally reports the current extent again, so resizing is unnecessary to lose the accepted split.

**Correction and closure.** Record a permitted intentional split against the active responsive profile before the next fit calculation. If a placement cannot be represented in that state, reject it before publishing or authorizing a native cue. Exercise the `100×200` vertical split, repeat the same extent, then grow and shrink. The permitted split should persist where it fits, have one committed transition, preserve both tab bindings, and never restore the superseded horizontal split. This is a new finding with a bounded controller remedy in the emergency profile path.

### [P2-10] Tk leaves focus inside the withdrawn chooser after Escape or Enter

**Location.** Tk `src/pyrolyze_tk/extensions/_tab_docking.py:82–89,313–337,355–374`.

**Invariant and reproduction.** The DRAFT’s Crowded tab selection section requires Escape to return focus to the trigger and Enter to transfer focus to the chosen tab. The Tk adapter owns both targets. In the realized Aqua fixture, opening the chooser focused the listbox and an actual Up key previewed the other tab. Escape hid the popup and restored the original page, but `focus_get()` still returned the hidden listbox. Reopening, pressing Up, and pressing Enter committed the choice and left focus at the same hidden widget. The selection is reachable, but the chooser cannot complete the keyboard workflow with a usable focus target.

**Correction and closure.** Restore focus to the chooser button on Escape and to the tab surface or selected page on commit. Keep dismissal driven by an external focus change from stealing focus back. Extend the mounted keyboard fixture to assert focus ownership and deliver the next key to the expected visible widget after both outcomes. This is a new finding with a bounded Tk adapter remedy.

### [P3-1] Admin delays a missing development capability until Inspector rendering

**Location.** Admin `src/gyldan_admin/main.py:44–61`, `shell/desktop.py:403–421`, and `README.md:32–46`.

**Invariant and reproduction.** The opt-in pilot should tell the operator how to supply its development packages when the installed versions lack its capabilities. The unchanged CLI accepts the flag. With installed PyRolyze `0.1.0` and Qt backend `0.1.1`, building the flagged desktop succeeded. The first Inspector displayed a `PYR-E-PHASE4-WITH-CONTAINER` compiler error in its placeholder. The error did not point to the README’s working setup. The unflagged route and development pilot remain viable.

**Correction and closure.** Validate the development capability on the opt-in route early enough to give an actionable message. State in help that the flag defaults off. Test the actionable error with the release packages, the flagged development mount, and the normal Inspector with the flag omitted. This remains a nonblocking diagnostic.

## 2. Invariant analysis

- AppKit’s added integral-coordinate foreground tests held at hover, after paint, and after mouse-up before queue delivery. The uncovered gesture committed. The marker remained hit-transparent. The fractional probe exposed the remaining divergence at the coordinate conversion boundary.
- Tk now separates attached IDs from measured geometry. The measured slots are checked against attached order and unknown or unseen insertion anchors are rejected. The original crowded native split committed with the expected four-pixel divider. The mounted clipping test rejected an edge cue whose required bounds extended outside the native parent. Those cases held independently of the Tk foreground-control finding.
- The original single-selection shrink/select/grow sequence preserved committed placement. Invalid multi-pane-only fallback configuration rejected at construction. Geometrically unusable variants projected one group. A remembered horizontal split survived temporary collapse. The independent selection-history and new-split probes established the limits described above.
- One enabled workbench rejected detach for its protected binding and floated and re-docked an eligible tab with the same binding. The existing no-outlet tests still rejected detach. Core adds no native or GRIP dependency. The adapter providers remain in their backend packages.
- Qt pointer hover, leave, real re-entry, and Escape changed only native presentation. Down and Enter committed through the shared selection path. In Aqua, leave restored the committed page, re-entry could preview, and keyboard selection committed once. Tk focus after dismissal remains the separate P2-10 issue.
- The Admin development gate passed with the real pilot. The default path still uses released packages. The pilot remains inside one existing Inspector and keeps its outer Admin close and context ownership.

## Surface

`--magic-tabs-inspector` belongs on `gyldan-admin` because it changes the Workbench launched by that process. The sample CLI’s `--simulate`, `--handles`, and `--interval` options operate on sample data. The pilot flag names what it enables. Closing the Workbench and omitting the flag on the next launch reverses the choice. `--no-state` provides a disposable run, and the outer Inspector tab supplies the pilot’s close control.

Help alone reveals the flag and optional catalog path. The README supplies the two development source roots, explains how to open an Inspector from a row, and describes the move between its panes. The first-day path requires consulting the README, particularly for the source override. Its sample-data command uses a Windows venv path while the pilot example uses a POSIX venv path. The flag’s missing default and the release-package diagnostic remain in P3-1.

## 3. Risks and next action

The evidence covers Aqua Tk, AppKit on macOS, and Qt pointer and keyboard selection offscreen. An attempted Qt Cocoa focus probe did not establish initial focus on the chooser, so it supplies no result for native Qt focus transfer. Direct Mode and cross-platform qualification remain outside this report’s evidence.

Apply the five bounded corrections and repeat their native or controller closure sequences on a new pinned tuple.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Use the foremost native hit at hover, release, and queued delivery | Integral foreground covers canceled in all three cases. The raw fractional foreground hit still permitted a cue and commit. | Open |
| P2-2 | Separate Tk attached tab IDs from measurable slots | The original Aqua scenario split successfully with 180 attached IDs, 92 measurable slots, and the correct pane and divider widths. A hidden append anchor was rejected. | Closed |
| P2-3 | Commit selection separately from responsive placement | The original narrow selection preserved wide placement. Two narrow selections exposed stale remembered selection when the wide profile returned. | Open |
| P2-4 | Require a single-pane fallback and preserve a remembered split across emergency projection | Multi-pane-only configuration rejected. Explicit fallback and restoration of the original remembered split passed. A new edit made during emergency mode has its own P2-9 reproduction. | Closed for the original counterexample |
| P2-5 | Enforce per-tab detach policy alongside outlet eligibility | A protected tab rejected without a commit. An allowed tab floated and re-docked with the same binding. | Closed |
| P2-6 | Restore the committed Qt page on leave | Real pointer re-entry previewed again after leave. Escape restored the committed page and native Down and Enter selected once. | Closed |
| P2-7 | Restore the committed Tk page on leave and retain keyboard selection | Aqua leave restored the page with the popup open. Re-entry and keyboard selection worked. Focus after closure is covered by P2-10. | Closed for the original counterexample |
| P3-1 | Defer Admin’s opt-in diagnostic | Reproduced successful startup followed by an Inspector compiler placeholder under the installed releases. | Open, nonblocking |

## Changed-range analysis

The shared remediation introduces complete attached membership for drag measurement, per-binding detach eligibility, distinct publication of a selection and its presentation, emergency fallback, and revised notification and extent ordering. Qt changes chooser leave handling and tests. Tk changes clipped slot measurement, split-cue acknowledgment, and chooser leave handling. AppKit adds foreground hit testing and revalidates the captured target at deferred delivery. Admin did not change. The design checkout adds the prior records and links the combined review outcome from the DRAFT.

P2-1 and P2-3 continue earlier invariants within their existing Ring 2 components. P2-8 is a retained Tk hit-routing defect. P2-9 is a regression introduced by the emergency fallback path. P2-10 is a retained Tk focus defect exposed by completing the keyboard walkthrough. These three new blockers are bounded adapter or controller corrections. None requires a new architecture or a dependency change.
