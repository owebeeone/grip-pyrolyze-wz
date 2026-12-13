# Magic Tabs Responsive and Drop Implementation — CODE-AXIS REVIEW

**Review object:** Production remediation round 2 for the Magic Tabs responsive and native drop redesign. The controlling design was accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263` and is byte-for-byte identical at the reviewed design HEAD. [Accepted design](MagicTabsResponsiveAndDropRedesign.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

**Baseline:** The six pins below. I read the pinned worktrees and compared each `prior..HEAD` range.

**Date:** 2026-12-13

**Axis:** Architecture, interface contracts, native call paths, and retained compatibility. Independent, adversarial, read-only. This review relies on independently gathered evidence.

**Verdict: NO-GO** — Two P2 findings block acceptance. Both prior Code blockers are closed. I pre-commit to GO on a revision that resolves this report’s P2-1 and P2-2 as specified and passes the relevant focused regressions.

---

## 0. Evidence base

| Component | Reviewed HEAD | Prior |
| --- | --- | --- |
| Design | `5b4149da251c5f04380d116b5808328e418a8144` | `9f6e99752f057a89a17f7b3e32849dc42e52365c` |
| PyRolyze | `55ec96b415d4663fea6a4971e76e07fe78b28b74` | `97cb2ff195997623e6bbdcdcb52ae4cfebb5c267` |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | Same |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | Same |
| AppKit | `cecb8c283a488815b63ca1ff092adc6970f7d7ce` | `ce72ebe8f7860e39b14cf1792daaa1d042438d46` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | Same |

- All six HEADs matched the specified tuple and had empty Git porcelain status at entry and exit. Each implementation range passed `git diff --check`. The design range reported one Markdown hard break in the verbatim round-one Code report.
- Read the accepted redesign and checkpoint, the original docking design’s state and native handoff sections, the delivery round-three findings, the design Consistency acceptance table, and the round-one production Code findings and remediation plan. [Original docking design](PyRolyzeExtensionsDockingDesign.md) · [Delivery Code](MagicTabsDelivery-ReviewCode-3.md) · [Delivery State](MagicTabsDelivery-ReviewState-3.md) · [Design Consistency](MagicTabsResponsiveAndDropRedesign-ReviewConsistency-2.md) · [Prior Code](MagicTabsResponsiveAndDropImplementation-ReviewCode.md) · [Remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan.md)
- Traced shared `_responsive.py:29–91,119–197`, `_workbench.py:184–341,399–509`, and `drag.py:12–141`. Traced AppKit `extensions/_tab_docking.py:23–102,125–218,309–482` and strip teardown in `extensions/magic_tabs.py:90–114`, Tk `extensions/_tab_docking.py:54–119,143–343`, Qt `extensions/_tab_drag.py:274–275`, and Admin `shell/magic_tabs_inspector.py`.
- Ran all seven cases in `magic_tabs_redesign_acceptance.py` in Transactional Mode. All passed. Additional in-memory probes drove public `Workbench` commands, dispatched `NSEvent` through `NSApplication.sendEvent_`, replayed the actual posted AppKit delivery thunk, and drove mounted Aqua Tk notebook events. [Originating acceptance runner](probes/magic_tabs_redesign_acceptance.py)
- Ran the permitted pytest targets with bytecode and pytest cache writes disabled and absolute pinned source imports. Shared `test_magic_tabs.py` passed 24. AppKit `test_magic_tabs.py` and `test_managed_windows.py` passed 10. Aqua Tk `test_magic_tabs_tk.py` and `test_rr_l27_notebook_tab_text.py` passed 14. Qt `test_magic_tabs_qt.py` passed 15 offscreen. Admin `test_workbench.py` passed 20 offscreen, including the live Inspector pilot. I used the published Admin interpreter for both offscreen targets because the expected standalone Qt environment was absent.

## Problem, requirement provenance, and scope

The user authorized production implementation after both design reviewers accepted the focused redesign. The delivery failures concerned committed placement after responsive changes, remembered selection and emergency order, exact native target roles, and whether a painted cue could still authorize a release. The authorized components are the shared Magic Tabs controller, the AppKit and Tk extension adapters and fixtures, and the review evidence. Qt, the Admin Inspector, generic hosts, GRIP, database code, and released packages are regression references. This remediation changes only the shared controller, AppKit docking adapter, their fixtures, and review records. [Delivery brief](MagicTabsDeliveryReviewBrief.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

The remaining failures affect exact empty-pane outline geometry and revocation of a queued release. Both requirements follow directly from the accepted Native drop handoff. The mounted controls establish that AppKit already supplies fractional pane geometry, floating-point drawing rectangles, and the relevant native mouse-down event through the existing local monitor. Both remedies fit the docking adapter’s existing responsibilities and use the supported host route. The findings add no dependency or infrastructure prerequisite. The fixes target AppKit `main` for the current alpha development checkpoint. No Magic Tabs release line or level has been assigned. [Accepted design, lines 35–45 and 69–79](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff)

## 1. Findings

### [P2-1] AppKit measures an empty pane exactly and draws its receiving outline at rounded bounds

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/drag.py:77–91` preserves the exact target in `PaneHit.native_bounds`, then assigns integer `pane.bounds` to the empty cue’s `incoming` rectangle. AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:44–58,89–102,344–350` uses that rounded rectangle for the fill and required strokes. The AppKit docking adapter owns the requirement to derive the empty-pane outline from the original registered pane geometry and check exposure of those same strokes. Cocoa accepts fractional rectangles, as the corrected insertion path demonstrates. [Accepted design, lines 37–45](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff)

**Reproduction and impact.** In the mounted `680 × 400` fixture, close the right pane’s resident tab and shift the registered empty pane’s x origin from `342` to `342.375` while keeping its size. A native center hover paints the left outline from x `342`. Add an opaque sibling at x `[342.0625, 342.25)` and y `[10, 14)`. The sibling lies wholly outside the registered pane and away from the pointer. Mouse-up cancels solely because the sibling intersects the rounded outline. Removing the cover lets the same gesture commit. In the inverse test, shift the pane to x `341.625` and place the sibling at x `[341.6875, 341.875)`. The sibling covers part of the native left outline, while the rounded stroke still starts at `342`. The native drop commits one revision despite that cover. Both results come from the same footprint mismatch.

**Correction and closure.** Derive the AppKit empty-pane outline and fill from the measured native pane. Use the same outline for drawing, acknowledgment, and both release exposure checks. The split cue can continue using its integer allocation. Replay both fractional offsets through native events. An outside-only cover must permit one ordinary move with the original tree and binding. A cover on the native outline must cancel with both arrangement identities preserved.

### [P2-2] A new press in a non-key owned window leaves the previous AppKit release authorized

**Location and invariant.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:383–395` rejects events from another window before the mouse-down revocation. The posted callback at `:436–469` can then consume the previous authorization. The adapter owns revocation when a new press arrives before delivery. The accepted production oracle requires the old callback to leave the arrangement and any newer cue alone. [Accepted design, lines 43 and 76](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff)

**Reproduction and impact.** In the mounted workbench, paint a valid strip insertion and send mouse-up. Capture the actual posted delivery thunk. Before invoking it, use `NSApplication.sendEvent_` to deliver a left mouse-down to a visible, borderless owned window away from both the cue and the release point. The docking local monitor receives the event, and the child view’s `mouseDown_` also receives it. The workbench window’s key status stays constant and the child remains non-key. The old authorization stays pending and the overlay still reports the cue exposed. Delivering the original thunk advances revision `2` to `3` and moves the tab. The same-window supersession control passes.

**Correction and closure.** Revoke a pending authorization when the local monitor observes a new left press in the owned non-key window. Keep ordinary event delivery to that window. Extend the mounted supersession test with the stroke-clear child window, verify that its mouse-down handler runs, then deliver the old thunk and assert zero revisions. Keep the same-window newer-cue control and the unobstructed control that commits exactly once under duplicate delivery.

## 2. Invariant analysis

### Prior production-finding closure

| Prior finding | Independent replay on this tuple | Disposition |
| --- | --- | --- |
| Code P2-1 and State P2-1, first-profile reselect | Opened `A` and `B` in `left`, entered `single` at `300 × 240` with `B` selected, and reselected `B` from `single`. The resize notified only the presentation feed. The reselect returned `Unchanged`, preserved both arrangement identities, and notified neither feed. A subsequent selection of `A` notified each feed exactly once with both arrangements already materialized. | Closed |
| Code P2-2, explicit floating move and split | Replayed each command from a fresh workbench. Both preserved former `left` order `(A, C)` and selection `A`, consumed the exact floating host, committed once, retained the binding, and rejected its stale close. The edited profile used the explicit destination and the other profile used its fallback. A vertical split issued in emergency `single` also edited the fitting fallback, preserved its source selection, and kept the separate emergency order. | Closed |
| State P2-2, exact AppKit geometry | Shifted the real target pane x origin from `342` to `341.875` with the pointer still over the same strip and the same rounded pane geometry. A shift before mouse-up queued no release. A shift after mouse-up canceled delivery of the captured thunk. Native right and bottom samples accepted strictly inside, and rejected on and outside, at both integer and truly fractional pane edges. | Original target equality and edge reproductions closed. This report’s P2-1 concerns the empty-pane drawing branch. |
| State P2-3, clipped AppKit insertion | The real strip began at x `476.5`. The required insertion stroke was x `[476.5, 478.5)` and y `[0, 23)`. A cover intersecting the old rounded fringe alone allowed one commit. A cover intersecting the required clipped stroke canceled before paint, after paint, and after queueing with the pointer still on the strip. | Closed |

### Originating production acceptance

| Origin | Production result |
| --- | --- |
| Delivery State P2-1, collapsed open and detach | Both commands ran on fresh workbenches. Each preserved unrelated wide placements and published once. Wide restoration emitted zero commits, and detach preserved the binding. |
| Delivery Code P2-3, close remembers selection | Closing onto `B`, reselecting it, selecting `A`, and expanding left `B` selected in its own wide pane. The reselect and resize preserved the committed revision. |
| Delivery Code P2-12 and State P2-2, emergency order | Both the native-style insertion case and the original `C`-before-`A` emergency reorder survived repeat extent, wide, and fitting narrow visits. The fitting split and original bindings survived. |
| Delivery Code P2-1, fractional strip ownership | The original fractional lower-boundary native hit painted and committed insertion. Crossing from the strip to the pane body after paint canceled the insertion. |
| Delivery Code P2-11, queued source detach | Unmount and native removal of the actual source control after mouse-up canceled delivery with the committed snapshot preserved. |
| Delivery State P2-4 and design owned-window oracle | The insertion cover canceled when introduced before paint, after paint, or after mouse-up. A same-process non-key child covering only the stroke also canceled at all three stages. The uncovered control committed. |
| Delivery State P2-3 and Design Consistency P2-4, complete Tk cue | A clear split exposed all nine disjoint frames and committed once. One-pixel corner and divider covers canceled before acknowledgment and after paint with unchanged pointer ownership. Marker-excluding hit lookup restored the complete sibling order with a foreign sibling interleaved. A partial exposure left the release unauthorized. An obsolete callback could neither acknowledge nor disturb the next generation. The production adapter creates fresh frames for each generation. |
| Design Consistency P2-1, floating return | The focused shared cases covered both detach and window-close resize directions, one revision, home or fallback, stable binding, and stale host rejection after re-detach. The explicit move, split, and emergency split controls appear in the closure table. |
| Design Consistency P2-2, registered empty pane | Both mounted adapters accepted the integral clear center drop with the same tree and binding, and canceled with an outline-only cover. This report’s P2-1 records the additional fractional AppKit failure. |
| Design Consistency P2-3, queued authorization | A new press in the workbench revoked the old release and preserved the newer cue. Duplicate delivery of an unobstructed thunk committed once. The cleared overlay stayed attached for revalidation. This report’s P2-2 records the cross-window sequence. |
| Design Consistency P3-1, initial and remembered order | Wide order `B,A,C` seeded the first narrow visit. After a narrow reorder to `C,B,A`, the next narrow visit restored that order. Both resize paths preserved the committed snapshot. |

The shared focused tests also exercised pending geometry after rejected binding, disposal during notification, and once-only binding retirement. Retained Qt still supplies its original two-argument resolver call with integer hit geometry. The optional `PaneHit` geometry keeps that call compatible. The Admin pilot retained the outer `TabEnv` descriptor and moved the existing live Inspector through the pinned Qt and shared code.

Both blockers are manifestations of existing native geometry and gesture-lifecycle responsibilities inside the AppKit adapter. The exact hit model, serialized controller, and one-shot authorization architecture remain viable. This review identifies zero new architectural roots.

## 3. Risks and next action

Qualification covers macOS Transactional Mode, Aqua Tk, AppKit same-process windows, and offscreen Qt and Admin. The cross-window reproduction observed the workbench already non-key and exercised the later press without a key transition. A true resign-key sequence, compositor timing, other-process occlusion, other Tk window systems, Direct Mode, and full-suite results were outside the evidence gathered here.

Keep this production tuple unaccepted. Correct P2-1 and P2-2 together in the AppKit adapter on `main` and rerun the mounted closure cases and focused gate.
