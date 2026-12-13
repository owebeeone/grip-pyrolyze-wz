# Magic Tabs responsive state and native drop redesign — Consistency-axis review

**Review object:** `dev-docs/MagicTabsResponsiveAndDropRedesign.md` and its two executable probes at `ea47e45c54736536844f7cf5b23e41aefaf2b7d2`. Status is draft. This verdict applies to the redesign. The originating production delivery remains NO-GO.

**Date:** 2026-12-13  
**Axis:** Agreement among the redesign, governing docking contract, pinned implementation, and acceptance conditions. Independent, adversarial, read-only. The other axis runs in parallel. This report uses only independently gathered evidence.

**Verdict: NO-GO** — Four P2 findings block and one P3 finding is nonblocking. I pre-commit to GO on a revision that resolves P2-1 through P2-4 as specified.

## 0. Evidence base

| Component | Verified HEAD |
| --- | --- |
| Design and probes | `ea47e45c54736536844f7cf5b23e41aefaf2b7d2` |
| PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- Verified all six HEADs and empty porcelain status at entry and exit. Read the isolated worktrees and made no file or Git changes.
- Read the workspace instructions, review-loop skill, redesign, original docking design, delivery brief, and the originating Code and State round-3 reviews. The governing clauses cited below are in [the original docking design](PyRolyzeExtensionsDockingDesign.md) and [the delivery brief](MagicTabsDeliveryReviewBrief.md).
- Read Core `magic_tabs/_workbench.py:118–132,178–342,390–519`, `_responsive.py:35–150`, `drag.py:17–111`, and `tests/test_magic_tabs.py:36–64,147–186,239–304`. Inspected AppKit `extensions/_tab_docking.py:26–51,83–161,255–409`, `extensions/magic_tabs.py:180–201`, Tk `extensions/_tab_docking.py:161–169,194–318`, and Qt `extensions/_tab_drag.py:189–281`.
- Ran the prescribed acceptance runner for Core, AppKit, and Tk using the supplied interpreters and isolated sources, with Transactional Mode and bytecode writes disabled. All seven cases reached their intended failing assertions. The combined Core case independently reported both open and detach as rewriting unrelated committed placements. Both standalone native visibility probes passed, including the Aqua remap exposure assertion before the second idle callback. [Acceptance runner](probes/magic_tabs_redesign_acceptance.py) · [Visibility probe](probes/magic_tabs_cue_visibility.py)
- Ran additional read-only probes in memory. Core confirmed the existing first-visit order, collapsed floating home, and fallback on re-dock. Mounted AppKit accepted a drop into an empty pane without a strip and delivered a queued release after a second drag had established a new hover. Aqua Tk rejected an unobstructed pair of same-cue strokes when the standalone per-frame exposure predicate was applied to their overlapping corner.

## Problem, requirement provenance, and scope

The operator authorized a focused redesign after two remediation patches left seven distinct delivery blockers. The deliverables are a shared responsive-state design, an AppKit and Tk native handoff design, executable cases reproducing the seven failures, and macOS feasibility evidence. Implementation is conditional on both review axes returning GO. [Delivery brief, lines 41–52 and 67](MagicTabsDeliveryReviewBrief.md)

The controller owns the committed and presentation feeds, per-profile placement and selection, floating placements, and binding lifetime. The native adapters own the registered source and destination, original hit geometry, cue acknowledgment, and release validity. The original design assigns these responsibilities directly in Workbench state interface, Responsive layouts, and Native release handoff. The probes confirm that the reported failures affect those existing responsibilities. No finding requires independent enforcement by an application or generic host. [Original docking design, lines 47–53, 75–99, 120–150](PyRolyzeExtensionsDockingDesign.md)

The review scope covers the draft and evidence. Future changes belong in the Core, AppKit, and Tk Magic Tabs modules and fixtures on their respective `main` branches. Release line and level remain unassigned. Qt, Admin, GRIP, generic native hosts, released dependencies, and release infrastructure are reference-only. The existing native hosts can expose the evidence needed for the proposed checks. The additional probes likewise use those hosts and support localized remedies. The operator's AppKit nested-root shutdown disposition and the separate Admin diagnostic are outside this verdict. [Redesign, lines 3–5 and 32–42](MagicTabsResponsiveAndDropRedesign.md)

## 1. Findings

### [P2-1] The transition table applies the detach mutation to re-docking

**Location and invariant.** The redesign's line 27 combines “Detach or re-dock on window close” with “Record a floating host once and remove the tab from docked presentation in all profiles.” The controller must reverse floating placement when a current host re-docks. Each materialized arrangement must contain one placement for the tab, with the same binding. The original design also requires stale host-close requests to leave the current host alone. [Redesign, lines 17–28](MagicTabsResponsiveAndDropRedesign.md) · [Original docking design, lines 53, 93–99, 189–201](PyRolyzeExtensionsDockingDesign.md)

**Reproduction and impact.** Open A and B in `left` and C in `right`. At `390 × 300`, detach B from `single`. In the pinned API, the host's `home` is `single`. Grow to `680 × 300`, where that home is absent, then close the current floating window. The pinned controller re-docks B into the visible wide fallback, `right`. The draft's only specified mutation for this request instead records a host and removes the docked placement. Its `Move or split` row does not resolve the omission. The pinned controller accepts explicit `move` and `split` of a floating tab through `_place`, which removes the float globally. A profile-local edit alone leaves the returning tab's placement in other profiles undefined. See `_workbench.py:248–281,287–309,396–411`.

**Correction and closure.** Specify both directions of the host transition. For an accepted window close, define how each affected profile resolves the same recorded home and its existing fallback, how the current host identity is consumed, and how the tab is restored once while other orders and the binding are preserved. Specify how explicit move or split of a float shares the global host transition and applies the deliberate placement only to the edited profile. Extend the collapsed detach case through a successful window-close re-dock with distinct visible and committed profiles. Check original home, fallback placement, one commit, no binding retirement, and a stale close after re-detach. Exercise an explicit move from a float as a separate route.

### [P2-2] The native handoff omits the existing empty-pane drop

**Location and invariant.** The redesign's lines 12 and 34–36 describe a registered-strip insertion and a pane-body split, and derive required strokes from insertion or split geometry. The original requirements and hit-testing contract also guarantee an ordinary native drop into an empty region. Its target is the pane body and its cue is an incoming-pane outline. The adapter owns target classification and exposure. The shared resolver owns the legal placement. [Redesign, lines 12 and 32–40](MagicTabsResponsiveAndDropRedesign.md) · [Original docking design, lines 13, 41, 141–144, 192–193, 210](PyRolyzeExtensionsDockingDesign.md)

**Reproduction and impact.** In the mounted AppKit fixture, close the only right-pane tab. The right pane remains registered and has no registered strip. Drag the left tab to the center of the empty right pane. The pinned fixture paints a cue with `incoming` equal to the pane bounds and no split edge. Release commits one move with no new pane. AppKit conditionally mounts the strip only for a populated region. Core `drag.py:61–79` and Tk `_tab_docking.py:250–258` also distinguish an empty target before strip or edge resolution. The draft provides no target role or strokes for this valid gesture. Requiring a strip or split would remove the app's empty region as a drop target.

**Correction and closure.** Include an explicit empty-pane drop in the role and stroke rules. Bind it to the registered pane, use its existing receiving outline, and apply the common acknowledgment and release checks. In mounted AppKit and Tk cases, hover and release at the center of a registered empty pane. Assert one move, unchanged tree and binding, and no strip prerequisite. Cover a required outline stroke while leaving the native hit valid and assert zero commits.

### [P2-3] The AppKit queue checks omit supersession by a newer gesture

**Location and invariant.** The redesign binds a cue to one gesture and rechecks current registrations, geometry, and exposure at deferred delivery. It gives no rule for invalidating the posted release if a newer gesture establishes a different current proposal before delivery. The original Native release handoff says a new proposal invalidates the prior presentation and requires the controller to verify the current drag and proposal. The AppKit adapter owns the outstanding release lifetime. [Redesign, lines 13 and 32–38](MagicTabsResponsiveAndDropRedesign.md) · [Original docking design, lines 146–159](PyRolyzeExtensionsDockingDesign.md)

**Reproduction and impact.** In the mounted AppKit fixture, paint a left-to-right insertion and send mouse-up. Before draining the real posted boundary, send mouse-down on the right strip and drag to the left strip. The adapter now holds a second press and a different hover cue. The model, original source and target registrations, geometry at the original release point, and exposure remain valid. Draining commits the first drag and makes the second gesture stale. Re-resolving the first drag at its captured point can still return its old proposal. Binding that old proposal to its own token proves identity and leaves its eligibility after supersession unresolved. See AppKit `_tab_docking.py:327–360,374–409` and Core `drag.py:47–59,104–111`.

**Correction and closure.** Specify the lifetime of the posted authorization across gesture supersession and cancellation. Preserve the normal authorization when mouse-up intentionally hides the marker. At delivery consume only a still-current authorization, or serialize admission of a subsequent gesture until the pending release settles. Add the mounted two-gesture interleaving with the original geometry and registrations unchanged. Verify that no superseded authorization mutates the model, that a fresh eligible gesture can commit once, and that an ordinary deferred release still commits once.

### [P2-4] The Tk exposure rule can reject an unobstructed split at its own corners

**Location and invariant.** The redesign checks each placed Tk stroke against sibling stacking. The standalone predicate rejects any viewable sibling above a marker that overlaps it. Production Tk represents each rectangular outline with four sibling frames whose horizontal and vertical strokes overlap at their corners. The adapter must establish exposure of the complete intended cue while preserving valid unobstructed splits. [Redesign, lines 36 and 40](MagicTabsResponsiveAndDropRedesign.md) · [Visibility probe, lines 108–127 and 129–151](probes/magic_tabs_cue_visibility.py) · [Original docking design, lines 18–19 and 153–159](PyRolyzeExtensionsDockingDesign.md)

**Reproduction and impact.** Using the standalone Aqua probe's helper, place an `80 × 2` horizontal stroke and a `2 × 80` vertical stroke for the same cue at the same origin. The top stroke passes. The lower stroke fails solely because their `2 × 2` corner is drawn by the adjacent stroke of the same cue. Tk `_tab_docking.py:279–310` constructs this overlap at each corner. The published feasibility probe uses a single frame and passes without exercising this production shape. Applying its sibling predicate to the existing stroke list would prevent clear splits from being acknowledged.

**Correction and closure.** Specify exposure for the complete current cue. Either make its constituent rectangles disjoint or recognize that same-generation frames drawing the same cue can contribute to the intended stroke at their shared pixels. A foreign cover above the cue must still invalidate it. Exercise all real split frames at acknowledgment and release. The unobstructed gesture must commit once. A one-pixel foreign cover over an outline corner or divider must cancel while the pointer still hits the destination.

### [P3-1] First entry into a named profile has two possible seed orders

**Location and invariant.** The original design remembers profiles separately for each visited variant. The new open row says to place a new tab in each profile, and the redesign specifies first-entry seeding only for the emergency profile. The controller owns the first visible order and needs a deterministic initialization rule consistent with the promised projection behavior. [Redesign, lines 17–30](MagicTabsResponsiveAndDropRedesign.md) · [Original docking design, lines 124–129](PyRolyzeExtensionsDockingDesign.md)

**Reproduction and impact.** Before ever entering narrow, open A and B in `left` and C in `right`. Reorder B before A in wide. Then report `390 × 300`. The pinned controller seeds the first narrow order from the outgoing arrangement and displays B, A, C. Eagerly assigning every open to an unvisited narrow order yields A, B, C. Both readings preserve already visited profiles and can satisfy all three controller acceptance cases. They produce different chooser and tab order on first shrink. See `_responsive.py:84–101,117–123`.

**Correction and closure.** State when a named placement profile is initialized and how first entry combines live IDs, the app's variant placement rule, and seed order. Record any intentional change to the original clause. Add a first-shrink case following a wide reorder, then edit the narrow order, resize away and back, and verify that the now-remembered order wins without a resize commit.

## 2. Invariant analysis

- The red cases map to all seven roots in the originating brief. I verified State P2-1 with both fresh workbenches in `collapsed-open-and-detach`, Code P2-3 with close, reselect, switch, and grow, and the shared Code P2-12 / State P2-2 root with emergency reorder and both named-profile visits. The four native cases reached the intended fractional strip, source teardown, covered insertion, and covered divider assertions. [Delivery brief, lines 43–50](MagicTabsDeliveryReviewBrief.md) · [Redesign, lines 44–56](MagicTabsResponsiveAndDropRedesign.md)
- Independent visible and committed profile references address the open and detach publication failure. A close fallback can now update remembered selection before observers run, and explicitly reselecting that already active tab can return unchanged. The dedicated emergency profile gives a deliberate reorder a stable owner, while the explicit emergency-split exception can keep editing the designated fallback variant. The draft retains the existing pending-extent and post-unmount retirement boundaries. [Redesign, lines 9–11 and 15–30](MagicTabsResponsiveAndDropRedesign.md) · [Original docking design, lines 77–99 and 124–129](PyRolyzeExtensionsDockingDesign.md)
- Native surface role and fractional position address the original AppKit strip classification error without equating pointer movement within a slot with a new proposal. Attachment identity addresses source teardown. Both probes demonstrate that valid pointer hit and cue exposure can be evaluated independently in the existing native hosts. [Redesign, lines 32–42](MagicTabsResponsiveAndDropRedesign.md)
- The Qt adapter uses the existing `DockDrag.resolve(PaneHit, point)` call. A role-aware path for AppKit and Tk can coexist with that entry point. Scope does not require changing Qt or an app dependency. Keep the retained Qt drag and Admin development regressions as controls for the shared change.

## 3. Risks and next action

The native evidence establishes same-window view geometry and callback ordering on macOS Transactional hosts. Cross-window occlusion, other Tk window systems, Direct Mode, and compositor timing remain outside that evidence.

Revise the pinned draft and its closure oracles for P2-1 through P2-4, then return the revised design tuple for focused re-review.
