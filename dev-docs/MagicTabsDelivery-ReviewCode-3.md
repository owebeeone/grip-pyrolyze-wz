# Magic Tabs delivery remediation round 3 — CODE-AXIS REVIEW

**Review object:** Combined Magic Tabs delivery after the second remediation patch. The controlling DRAFT is `dev-docs/PyRolyzeExtensionsDockingDesign.md`, “Proposed implementation design and test strategy,” at the design revision below.  
**Date:** 2026-12-13  
**Axis:** Architecture, interface contracts, and native call paths. Independent, adversarial, read-only. This report relies on no current-round evidence from the parallel reviewer.

| Repository | Reviewed HEAD | Prior reviewed HEAD | Delivery baseline |
| --- | --- | --- | --- |
| Shared PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` | `96e8a56b4f07cf322dbbe5c2b58c5510cfedf18a` | `7ee3148645933e3196b89ff05d7f740f5330f370` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` | `f40fd7a086f39ec710f984f0053a54e7c363a356` | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` | `91e303bd6d4a75325fc4454964eb3f2089b613a1` | `39a6f69989580f511ee7265393dbd1cf93eabf25` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` | `e35e43f18767bd76f932ce07b14b54e6de31e29a` |
| Design | `325e06796333378375564391432fddb694f7315b` | `325e06796333378375564391432fddb694f7315b` | New design snapshot |

**Verdict: NO-GO** — Four P2 findings block the checkpoint. Admin P3-1 remains open and nonblocking.

## 0. Evidence base

- Verified `git rev-parse HEAD` and empty `git status --porcelain=v1 --untracked-files=all` in all six isolated checkouts at entry and exit. All six previous-to-current ranges passed `git diff --check`. Read pinned worktree sources, reviewed diffs, and used `git show` for relevant prior code. The review made no source or Git mutations.
- Read the review-loop skill, workspace instructions, delivery brief, originating Code reports, remediation plans, and the DRAFT sections on Workbench attachment and state, Responsive layouts, Native release handoff, Edge split design, and Crowded tab selection.
- Traced shared `_workbench.py:118–132,219–281,311–342,423–435`, `_responsive.py:35–150`, and `drag.py:44–111`. Traced AppKit `_tab_docking.py:96–156,255–405` and `magic_tabs.py:90–114,180–197`, Tk `_tab_docking.py:136–277,279–399` and `magic_tabs.py:49–56,118–137`, and Qt `_tab_chooser.py:12–97`. Read Admin `README.md:10–46`, `main.py:14–28,42–63`, and `shell/desktop.py:268–290,393–429`.
- Ran the prescribed test commands with bytecode generation disabled, no pytest cache provider, and the isolated source paths. Shared `tests/test_magic_tabs.py` passed 17. Qt `tests/test_magic_tabs_qt.py` passed 15 offscreen. Tk `tests/test_magic_tabs_tk.py` and `tests/test_rr_l27_notebook_tab_text.py` passed 14. AppKit `tests/test_magic_tabs.py` and `tests/test_managed_windows.py` passed 10. Admin `tests/test_workbench.py` passed 20.
- Extended the pinned native fixtures in memory for the AppKit fractional strip boundary, the AppKit queued source-strip teardown, and the Aqua crowded split and keyboard opening. Ran separate stdin probes for the original responsive selection and emergency split, the adjacent responsive counterexamples below, and Admin with its installed release dependencies. The Admin release-path probe used no catalog or state file.

## Problem, requirement provenance, and scope

The operator authorized toolkit-independent Magic Tabs, Qt edge splits and chooser behavior, responsive placement restoration, equivalent AppKit and Tk behavior, and one opt-in Admin Inspector. The operator then requested a combined review and remediation. The DRAFT requires native drop identity and the painted cue to correspond to the original widgets, stale attachments to invalidate a native drop, and deliberate placement changes to survive responsive projection in their intended layout.

The four counterexamples affect those behaviors directly. AppKit already exposes the exact event point, the owning pane and segmented control, and the native strip mount and unmount callbacks. The shared controller already owns committed selection, responsive profiles, and ordering. Localized corrections can use those existing paths. The successful native fixtures and Admin development and release-path probes establish that the existing hosts and dependency route are viable. The four findings add no dependency or infrastructure prerequisite and require no independent enforcement by a second component.

Changes discussed here belong in the AppKit adapter and shared controller, with their focused fixtures. Qt and Admin serve as retained delivery evidence for this patch. Generic native hosts, GRIP, GyldanDB, other Admin tools, and release infrastructure remain reference dependencies. The AppKit root-shutdown deferral remains in effect. The AppKit failures below occur during an ordinary open workbench. The fixes target PyRolyze and AppKit `main` at the development checkpoint, with release line and level unassigned.

## 1. Findings

### [P2-1] AppKit paints and commits a pane-edge split from a native tab-strip hit

**Location and invariant.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:307–319,349–360,374–386`. Under the DRAFT’s Native release handoff and Edge split design, the adapter owns the mapping from the actual native strip or pane hit to the matching insertion or split proposal.

**Reproduction and impact.** In the mounted Transactional fixture, the right pane had workbench bounds `(95, 0, 85, 400)` and its native segmented strip measured `(103, -1, 69, 24)`. At workbench point `(105, 22.75)`, Cocoa returned the registered segmented control. That point is inside the measured strip and before the midpoint of its first segment. `_resolve` rounded it to `(105, 23)`, outside the strip, and let the shared resolver classify it as an above-edge split. I sent the drag and release through `NSApplication.sendEvent_`, observed an above-split cue acknowledge paint, and observed the split commit after queued delivery. The original fractional foreground-button probe now cancels at all three stages. This adjacent boundary still lets normalization change the native target’s role.

**Correction and closure.** Carry the exact strip versus pane-body identity through proposal resolution, including when integer allocation is needed for the marker. Replay a native drag on both sides of the fractional strip boundary. A verified strip hit should resolve an insertion only where its actual geometry allows one. A pane-body hit can resolve the eligible edge. Moving across the boundary before release or queued delivery must invalidate the previously painted placement.

### [P2-3] A responsive close updates committed selection and leaves the remembered pane stale

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/_workbench.py:223–242,315–341` and `_responsive.py:65–82,125–135`. The controller owns per-pane selection in the committed arrangement and its restoration from a remembered profile, including the adjacent selection after closing the active tab.

**Reproduction and impact.** Open `A,E` in the left pane and `B,C` in the right pane, with `C` selected on the right and `E` active. Shrink to `single` and close `E`. The presented adjacent tab is `B`. The committed wide arrangement also records `right.selected=B`. Explicitly selecting `B` from `single` returns `Unchanged` and leaves the remembered right pane at `C`. Select `A`, then expand. The committed right selection remains `B` while the restored right pane displays `C`. A tab the controller replaced as the selected right-hand tab is shown again.

**Correction and closure.** Align the remembered per-pane selection with the active fallback the close publishes. Cover the sequence above, including the explicit reselect and later activation of `A`. Assert that the right pane restores `B`, surviving tab placements and bindings are unchanged, and the reselect and resize add no committed revision. The earlier explicit-selection-only sequences pass and should remain covered.

### [P2-11] AppKit commits a queued drop after the drag’s source strip detaches

**Location and invariant.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:141–156,354–360,374–400`, with the production strip teardown forwarding to it from `extensions/magic_tabs.py:108–114`. The DRAFT’s Native release handoff makes the adapter responsible for invalidating an outstanding release when its native attachment is removed.

**Reproduction and impact.** In the mounted fixture, drag from the left strip to the right strip, paint the insertion cue, and deliver mouse-up. Before the posted release runs, invoke the source strip’s adapter unmount callback and remove that actual control from its superview. The source control has no native window and the workbench arrangement remains unchanged. The destination still resolves to the original right strip. Draining the real boundary queue commits the move. `strip_unmounted` calls `cancel()`, which clears the active press and preview. The posted closure retains the drag and checks the root, window, destination pane, and current destination geometry. The expired source attachment does not participate in that check.

**Correction and closure.** Tie the posted release to a live adapter drag or attachment identity that becomes invalid when its source or relevant target attachment is removed. Repeat the mounted teardown between mouse-up and queue drain with the arrangement and target unchanged and assert zero commits. A fresh uncovered gesture across two still-attached strips should commit exactly once. The existing AppKit adapter owns both the lifecycle callbacks and the queued operation.

### [P2-12] A deliberate reorder in the emergency pane disappears on return to that layout

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/_workbench.py:244–257,263–281` and `_responsive.py:71–101,117–136`. The DRAFT’s Responsive layouts section assigns deliberate moves and splits to the active layout’s remembered arrangement. The controller owns consistent restoration of those placements.

**Reproduction and impact.** Open `A,B,C` and visit the narrow layout at `300×200`. Split `C` horizontally, then report `100×200` so the split gives way to the one-pane emergency projection. Move `C` before `A` in `single`. The command returns `Applied` and the visible and committed pane order is `C,A,B`. Visit wide at `680×200`, then return to `100×200`. The presentation reverts to `A,B,C` while the committed arrangement still records `C,A,B`. Only `split` invokes `begin_layout_edit`. Leaving emergency presentation skips saving its local order, so a successful `move` has no remembered placement for that projection.

**Correction and closure.** Keep intentional one-pane ordering across re-entry while preserving placements and fit information in other variants. Exercise an emergency reorder, a repeat extent report, a wide visit, and return to the same narrow extent. Assert one placement commit, restored emergency order, and intact other layouts and bindings. Also retain the verified behavior for an intentional emergency split and for a collapse and expansion with no edit.

### [P3-1] Admin reports a missing development capability at Inspector render time

**Location and invariant.** Admin `src/gyldan_admin/main.py:42–61`, `shell/desktop.py:393–429`, and `README.md:32–46`. The development opt-in should identify its dependency setup when the operator requests it.

**Reproduction and impact.** With installed PyRolyze `0.1.0` and Qt backend `0.1.1`, a flagged Workbench built successfully. Opening an Inspector produced a `QLabel` containing `PYR-E-PHASE4-WITH-CONTAINER`. The message gave no setup guidance. Help names the pilot and leaves its default unstated. The documented development-source path passed the pinned pilot test.

**Correction and closure.** On a separately authorized follow-up, give the flagged path an actionable capability diagnostic that points to the README setup and state the off default in help. Verify the diagnostic with release packages, the pilot with development packages, and ordinary Inspector behavior with the flag omitted. This finding keeps its nonblocking disposition.

## 2. Invariant analysis

- AppKit rejected the original integral foreground cover, fractional foreground cover, and pane-local strip cover at hover, after paint, and after mouse-up before delivery. Removing the cover let the original insertion commit. The fractional strip-boundary test and the source-detach test exercised two remaining failures in the same native handoff.
- Aqua Tk rejected foreground siblings at both insertion and split targets, with the siblings present at hover and added after paint. The clipped-insertion fixture verified that a visible tab can have an ineligible clipped marker and that a native hit over an unobscured painted marker still resolves to the original proposal. The original crowded split passed with 180 attached tabs and 92 measurable slots. Its 148-pixel destination became 72 and 72 pixels with a four-pixel divider.
- In Aqua, Space on the focused chooser trigger opened the popup and focused the listbox. Sending Up to the actual focus owner previewed the other tab. The mounted regressions transferred focus to the chooser button on Escape and to the notebook on Enter. Focus-out dismissal preserved external edit-control focus. The Qt offscreen chooser cases also passed.
- Shared tests and independent probes preserved wide placement through the original narrow selections. The permitted vertical emergency split survived a repeated `100×200` report, a one-pixel change, a smaller emergency collapse, a wide visit, and return to the edited split. The release retained the original binding identities. P2-3 and P2-12 expose adjacent command paths beyond those passing sequences.
- The shared fallback, hidden insertion anchor, per-tab detach, retirement, and extent-ordering cases passed. The Admin pilot regression retained the existing live Inspector context on the pinned development route. The installed release path reproduced the separate diagnostic finding.

## Surface

The retained Admin help places `--magic-tabs-inspector` on the Workbench command. From the pinned README, a development operator can set the two source paths, launch with `--no-state`, open an Inspector from a row, and drag its existing inner tab to the comparison pane. Closing the Workbench and omitting the flag reverses the opt-in. The README remains necessary to discover the source override, and P3-1 records the missing default and setup diagnostic. The originating report documents the cold walkthrough. This round rechecked the unchanged help and release-path behavior.

## 3. Risks and next action

The native probes cover AppKit and Aqua Tk on macOS and Qt offscreen. They establish no result for cross-platform native focus or foreground ordering across separate AppKit windows.

Keep the checkpoint at NO-GO and bring the retained blockers to the operator for disposition under the remediation cap. The second remediation patch has already been reviewed.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1, rounds 1 and 2 | Resolve the exact foremost AppKit hit at hover, release, and queued delivery | Both original foreground-cover sequences and the new pane-local strip cover passed. The independently replayed native fractional strip boundary still yielded a split. | Original sequences pass. Native hit invariant remains open. |
| P2-2, round 1 | Separate Tk attached membership and visible slot geometry | Re-ran the Aqua crowded case at `300×360` with 180 attached tabs and 92 measured slots. The release created two 72-pixel panes and the four-pixel divider. The shared hidden-anchor test passed. | Closed |
| P2-3, rounds 1 and 2 | Commit narrow selection separately and remember explicit selection in dormant panes | Independently re-ran the original two-tab sequence and the round-2 `C,A` left and `B` right sequence. Both passed. Closing onto a new active tab and explicitly reselecting it exposed the remaining remembered-selection mismatch. | Original sequences pass. Selection invariant remains open. |
| P2-4, round 1 | Require a single-pane fallback and preserve a remembered split through collapse | Focused shared test rejected the unconditional multi-pane-only configuration and passed the remembered split fallback sequence. | Closed for the original counterexample |
| P2-5, round 1 | Enforce per-tab detach eligibility | Focused shared test rejected the protected binding and floated and re-docked the permitted binding. | Closed |
| P2-6, round 1 | Clear Qt preview on pointer exit and dismissal | The unchanged Qt native chooser regression passed the offscreen gate. | Closed |
| P2-7, round 1 | Clear Tk preview when leaving the listbox | The mounted Aqua case left the chooser open, restored the committed page on leave, and previewed again. | Closed |
| P2-8, round 2 | Resolve Aqua’s foreground widget to the registered pane and exclude marker frames | The native foreground insertion and split cases canceled before hover and after paint. Uncovered drops and a native hit through the painted insertion marker passed. | Closed |
| P2-9, round 2 | Commit an emergency split into its designated fallback profile | Re-ran the original `100×200` vertical split and repeated extent, then exercised a one-pixel change, further collapse, a wide visit, and return. The split persisted. P2-12 covers an earlier gap in the separate move path. | Closed for the original counterexample |
| P2-10, round 2 | Move focus to the visible trigger on Escape and notebook on selection | The mounted Aqua fixture exercised both outcomes and external focus-out. The separate keyboard opening probe verified native Space and Up delivery to the actual focus owners. | Closed |
| P3-1, rounds 1 and 2 | Retain the nonblocking Admin diagnostic | Reproduced successful flagged startup and the Inspector compiler placeholder with installed release packages. The pinned development pilot passed. | Open, nonblocking |

## Changed-range analysis

The shared patch propagates explicit selections into remembered profiles, separates committed and presented close placement, and designates the narrow profile before an intentional emergency split. The AppKit patch keeps fractional coordinates for Cocoa hit testing and tests strip ancestry before insertion. The Tk patch checks the native foreground chain, verifies visible marker rectangles, and restores focus on chooser completion. Qt, Admin, and the design revision are unchanged from the prior reviewed tuple. The implementation changes fall within the authorized shared controller and backend scope.

P2-1 is a retained AppKit hit-identity root. The patch preserves the exact Cocoa point and still rounds before choosing the strip or pane-body path. P2-3 is a retained shared selection-restoration root that now appears through the close transition and a subsequent reselect.

P2-11 is a newly reported manifestation of retained AppKit release invalidation. The previous revision’s posted release already checked the destination and live model without carrying source attachment validity through cancellation. P2-12 is a newly reported manifestation of the retained emergency-profile ownership root. The successful split correction uses existing profile ownership while the move path still loses the accepted placement. These findings identify no third new architectural root. The second remediation attempt has nevertheless left blocking behavior in the reviewed tuple.
