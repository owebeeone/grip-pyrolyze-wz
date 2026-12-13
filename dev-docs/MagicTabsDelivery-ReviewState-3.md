# Combined Magic Tabs delivery remediation round 3 — State-axis review

**Review object:** The shared Magic Tabs controller, Qt, Tk, and AppKit adapters and fixtures, and the opt-in Admin Inspector pilot at the pinned revisions below. The controlling document is `dev-docs/PyRolyzeExtensionsDockingDesign.md` at `325e06796333378375564391432fddb694f7315b`, marked “Proposed implementation design and test strategy.”

**Baseline:** The table records the delivery baselines and prior reviewed revisions. I compared both implementation ranges and inspected source in the clean, isolated checkouts.

**Date:** 2026-12-13

**Axis:** State and lifecycle correctness under responsive projection, native input, release, and reentrancy. Independent, adversarial, read-only. The other axis runs in parallel. This report relies solely on evidence gathered independently and is filed verbatim by the lane owner.

**Verdict: NO-GO** — Four P2 findings block. The five round-2 counterexamples passed on replay. The remaining failures affect adjacent transitions and native marker visibility. Two retain previously identified controller roots, and two are bounded adapter defects. None is a third new architectural root cause.

## 0. Evidence base

| Component | Delivery baseline | Prior reviewed | Round 3 reviewed |
| --- | --- | --- | --- |
| Core | `7ee3148645933e3196b89ff05d7f740f5330f370` | `96e8a56b4f07cf322dbbe5c2b58c5510cfedf18a` | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` | `f40fd7a086f39ec710f984f0053a54e7c363a356` | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `39a6f69989580f511ee7265393dbd1cf93eabf25` | `91e303bd6d4a75325fc4454964eb3f2089b613a1` | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Admin | `e35e43f18767bd76f932ce07b14b54e6de31e29a` | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` |
| Design | — | `325e06796333378375564391432fddb694f7315b` | `325e06796333378375564391432fddb694f7315b` |

- HEAD and tree IDs matched at entry and exit. All six checkouts were clean at both boundaries. `git diff --check` passed for every prior-to-current range.
- I read the governing workspace and member instructions, review-loop skill, delivery brief, both prior State reports and remediation plans, and the draft’s Requirements, Workbench state interface, Tab binding interface, Responsive layouts, Native release handoff, and Drop preview animation.
- I inspected core `src/pyrolyze/magic_tabs/_workbench.py:139–506`, `_responsive.py:35–150`, `_layout.py:30–88`, `drag.py:44–111`, and the associated tests. Native inspection covered Tk `src/pyrolyze_tk/extensions/_tab_docking.py:110–323,377–399`, AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:26–51,245–409`, and the mounted fixtures. I traced Admin `src/gyldan_admin/shell/desktop.py:393–454` and `magic_tabs_inspector.py:12–34`.
- The prescribed no-cache gates passed using the pinned source paths and supplied interpreters. Core passed **17** tests, Tk on Aqua **14**, AppKit **10**, and Qt offscreen **15**. I inspected the unchanged Admin pilot without rerunning its suite.
- Additional in-memory probes replayed the original collapsed-close and emergency-split sequences at the reported extents, exercised open and detach under collapse, and drove an emergency reorder through `DockDrag`. The native probes used the pinned Transactional fixtures, Tk event delivery and `winfo_containing`, and AppKit `NSEvent` and `NSView.hitTest_`.

## Problem, requirement provenance, and scope

The operator authorized Qt edge splits, chooser and responsive layouts, the opt-in Admin Inspector, AppKit and Tk parity, and combined review and remediation. The draft assigns the core controller responsibility for committed state, responsive profile memory, and tab identity. It assigns the native adapters responsibility for measuring the original target, presenting the exact cue, and revalidating a release.

The observed failures are publication of unrelated placement changes on shared tab-record commands, loss of an accepted emergency reorder, and native commits authorized while required feedback is covered. The existing separate publication path for close supports a localized controller correction. The emergency split fix shows where an explicit edit can enter profile memory. The native probes show that the existing adapters can distinguish the exposed target at the pointer from an opaque sibling at the marker. The corrections belong to the responsible Magic Tabs modules and fixtures and require no additional app-side verification or dependency change.

Qt and the Admin pilot remain part of the reviewed delivery. Generic native hosts, GRIP, GyldanDB, unrelated Admin tools, and release infrastructure are reference-only. No external blocker was established. The operator-approved AppKit nested root-shutdown deferral retains its recorded disposition.

## 1. Findings

### [P2-1] Opening or detaching while collapsed publishes unrelated committed moves

Core `src/pyrolyze/magic_tabs/_workbench.py:198–217,287–300,423–435` constructs the next committed arrangement from the temporary presentation. The controller owns the distinction between the committed arrangement and the responsive view. Requirement 7 says explicit tear-out keeps other tabs in their current placements. The Workbench state interface and Responsive layouts item 2 define opening and floating as changes to shared tab records.

Open A and B in `left` and C in `right`, then report `390 × 300`. The committed feed still shows two panes and the presentation shows `single`. Open D with `region="left"`. One commit reports A, B, C, and D all in `single`. At `680 × 300` the presentation restores A, B, and D to `left` and C to `right`, while the committed feed still reports `single`. On a fresh workbench with the same A/B/C setup, detaching B while collapsed similarly moves A and C into `single` on the committed feed. Expanding restores their presentation placements only.

Apply open and detach to each arrangement using its own placement rules and preserve unrelated committed placements. Reuse the separate-publication route demonstrated by close. Test both commands from a collapsed workbench with distinct surviving panes. Check one commit per command, one live copy and binding per tab, and resize restoration without an additional commit. This retains the committed-versus-presented mutation root from round-2 P2-5. The specific close counterexample is fixed.

### [P2-2] An accepted emergency reorder disappears when the emergency view returns

Core `src/pyrolyze/magic_tabs/_workbench.py:248–281,423–427` enters responsive edit handling only for splits. `src/pyrolyze/magic_tabs/_responsive.py:71–101,117–123` skips saving an emergency presentation and reconstructs its order from the departing profile. Responsive layouts items 2–4 require deliberate docking edits to belong to the active variant and restore its remembered order.

Open A and B in `left` and C in `right`. At `300 × 240`, split C to the right of `single`. At `90 × 300`, that split correctly falls back to one pane displaying A, B, C. Resolve and release a painted insertion of B before A through `DockDrag`. It returns `Applied` and the presentation becomes B, A, C. Visit `680 × 300`, then return to `90 × 300`. The same emergency pane displays A, B, C again, even though the committed snapshot still says B, A, C. Both layouts were restored by resize alone, with no intervening docking command.

Give an accepted emergency reorder an explicit owner in responsive profile state so the same emergency view can recover it while preserving the saved fitting layouts. Test the insertion, a fitting-profile visit, and a return to the emergency geometry. Verify the edited order, stable bindings and active ID, and exactly one docking commit. This retains the emergency-edit ownership root identified in round-2 P2-4. The specific split transition is fixed.

### [P2-3] Tk authorizes a split with an opaque sibling covering its divider

Tk `src/pyrolyze_tk/extensions/_tab_docking.py:161–169,194–248,279–318` checks the native hit at the pointer, ancestor containment, and mapped marker bounds. Those checks can all succeed with an opaque sibling in front of the marker. Requirements 6, 8, and 9 and Drop preview animation require the exact visible split feedback, including the divider. Tk owns the acknowledgment and release checks.

In the mounted Aqua fixture, drag from the left notebook to the right pane’s outer edge. Before idle acknowledgment, place and raise a solid Tk frame exactly over the `4 × 400` divider rectangle at `(601, 104)`. The divider’s interior hits the cover through `winfo_containing`, while the pointer at `(769, 304)` still hits the right notebook. After idle, release commits `right.split-1`. The stationary pointer and pane geometry stayed valid throughout.

Require the necessary marker strokes and divider to remain exposed in the native stack when acknowledging the cue and authorizing release, or decline the proposal. Test a cover introduced before idle acknowledgment and after paint, away from the pointer. Each must cancel. Removing the cover must allow the same drop to commit once. This is a bounded adapter defect in the retained cue-visibility responsibility. The prior clipped-ancestor and covered-pointer cases are fixed.

### [P2-4] AppKit acknowledges and commits an insertion line beneath an opaque view

AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:26–51,307–319,354–395` acknowledges the marker from its dirty rectangle and revalidates the pointer against the target. Neither check establishes that the line is exposed. Requirements 6 and 8 and Drop preview animation require a visible insertion marker. AppKit owns that acknowledgment and release handoff.

In the mounted AppKit fixture, obtain Inspector’s insertion cue before Resident and cancel. Add a solid, opaque `NSView` above the cue’s three-point-wide line at workbench rectangle `(102, -1, 3, 24)`. Leave the pointer over Resident’s real strip. The content view’s native hit test at the line returns the cover, and its hit test at the intended pointer returns the strip. Repeat the drag with the cover already in place. AppKit sets `marker.painted` and moves Inspector before Resident after mouse-up and deferred delivery. A second probe introduced the cover after acknowledgment and also committed.

Base acknowledgment and release eligibility on whether the marker can be shown in the current native stacking and clipping, including at deferred delivery. Test an opaque cover over the marker alone before hover and after paint. Verify cancellation and an unobstructed single-commit control. This is a bounded AppKit adapter defect in the retained cue-visibility responsibility. It is separate from the fixed strip-ownership check at the pointer.

## 2. Invariant analysis

- The corrected emergency split survived same-size and one-pixel reports, a smaller emergency extent, a wide visit, and return to narrow. The split ID, active ID, and bindings survived without resize commits. The reorder in P2-2 exercises the insertion transition instead.
- Close while collapsed removed the requested ID from both arrangements and from remembered layouts. Expanding restored surviving placements without publishing a second close. P2-1 exercises the other shared tab-record transitions.
- Pending geometry drained after a rejected Tk bind without another resize. Disposal discarded pending extent, interrupted live notifications on either feed, and retired bindings once. A throwing committed subscriber still allowed native unmount, release, and logical close to complete.
- AppKit rejected the original content-level and pane-local covers, including fractional coordinates and covers introduced after mouse-up. Tk rejected a foreground sibling at the pointer and a clipped insertion or split marker. Native pointer checks distinguished the marker from the original target in the unobstructed controls.
- Tk retained cropped tab membership for eligible edge splits, and the core refused an unseen trailing anchor. Early-release and Escape controls preserved state. An unoccluded native gesture committed once.
- The unchanged Admin pilot still passes the outer Inspector’s existing `TabEnv` into the shared binding. The outer Admin record owns its taps and teardown.

## 3. Risks and next action

The native evidence covers macOS Transactional Mode. The Qt gate ran offscreen. Other window systems and Direct Mode received no new qualification.

Keep the checkpoint unaccepted and return the remaining blockers to the operator for disposition under the two-remediation cap. The affected implementation targets are core, Tk, and AppKit `main` for the Magic Tabs development checkpoint. Release line and level remain unassigned.

## Prior-finding closure table

Original counterexamples were replayed with the pinned fixtures or equivalent in-memory reproductions.

| Prior State ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| Round 2 P2-1 | Require real AppKit strip ownership and retain fractional native coordinates through release. | Content-level, fractional, and pane-local covers blocked before hover, after paint, and after mouse-up. The clear control committed. | Original closed. Current P2-4 covers the marker away from the pointer. |
| Round 2 P2-2 | Check every Tk cue rectangle against clipping ancestors. | With the pointer still on the destination tab, an ancestor clipped its insertion line. Acknowledgment and release failed. Removing the clip allowed the same proposal. | Original closed. Current P2-3 covers sibling occlusion. |
| Round 2 P2-3 | Resolve the foremost native Tk hit to the registered pane or strip. | A sibling control over the pointer rejected insertion and edge split before hover and after paint. The marker itself did not invalidate the eligible native hit. | Closed. |
| Round 2 P2-4 | Commit a fitting emergency split into the narrow variant. | Replayed the horizontal split, emergency collapse, fitting vertical split, one-pixel resize, wide visit, and exact narrow recovery. | Original closed. Current P2-2 retains the root for reorder. |
| Round 2 P2-5 | Close independently in the committed and presented arrangements. | Replayed a close of B from the `390 × 300` collapse with A in `left` and C in `right`. One commit preserved both positions and expanding to `680 × 300` restored them. | Original closed. Current P2-1 retains the root for open and detach. |
| Round 1 P2-1 | Keep an emergency single pane independently of the saved narrow split. | Replayed the split, collapse to width 90, and restoration at width 300 before and after a wide visit. | Closed. |
| Round 1 P2-2 | Preserve geometry reported by a busy binding callback. | The mounted Tk fixture resized during a rejected bind. The narrow projection arrived after unwind. The disposed control stayed terminal. | Closed. |
| Round 1 P2-3 | Stop interrupted live delivery after disposal. | The first projection or commit callback disposed the workbench. Later projection subscribers received only terminal state, nested commands rejected, and releases ran once. | Closed. |
| Round 1 P2-4 | Continue notification and retirement after a subscriber throws. | Mounted Tk close returned `Applied`, notified the continuing observer, and delivered unmount, release, and logical close once. | Closed. |
| Round 1 P2-5 | Choose floating-close fallback in display tree order. | Closing an active float with reversed region and tree order activated the first selected displayed tab. | Closed. |
| Round 1 P2-6 | Revalidate foremost AppKit native hit through deferred release. | The original same-window foreground control canceled release before and after queuing. The pane-local extension passed as recorded above. | Closed. |
| Round 1 P2-7 | Check the whole Tk split cue against ancestor clipping. | The original divider-clip case failed resolution at hover and after paint. Removing clipping enabled the exact split. | Original closed. Current P2-3 covers sibling occlusion. |
| Round 1 P2-8 | Keep attached IDs separate from visible tab slots. | The Aqua crowded fixture measured fewer slots than attached IDs and still committed the eligible edge split. The core fixture rejected append through an unseen trailing slot. | Closed. |

## Changed-range analysis

Core added dormant selection updates, an emergency-to-narrow transition for splits, and distinct committed and presented close paths. The prior-to-current diff and replay establish that open and detach still use the old publication route and that reorder still has no emergency profile ownership. P2-1 and P2-2 retain the earlier controller roots.

Tk added native pane and notebook ownership checks, marker exclusion from target lookup, per-rectangle ancestor containment, and chooser focus restoration. Its marker acknowledgment still equates mapped, geometrically contained rectangles with visible rectangles. AppKit retained fractional hit coordinates and added strip-level ownership checks while keeping its existing dirty-rectangle acknowledgment. P2-3 and P2-4 are newly reproduced cases of missing native visibility validation within the existing adapters. Neither requires an additional architecture or generic host change.

Qt, Admin, and the design revision had no round-3 delta. The reviewed changes remained within the authorized Magic Tabs controller, adapters, and fixtures.
