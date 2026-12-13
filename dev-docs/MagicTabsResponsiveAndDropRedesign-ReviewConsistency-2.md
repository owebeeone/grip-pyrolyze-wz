# Magic Tabs responsive state and native drop redesign — Consistency-axis re-review

**Review object:** Revised draft `dev-docs/MagicTabsResponsiveAndDropRedesign.md` and its two executable probes at `cd3cbdec8f43bed373c45196e878b1b47bab6263`. Prior design revision `ea47e45c54736536844f7cf5b23e41aefaf2b7d2`.

**Date:** 2026-12-13  
**Axis:** Agreement among the revised design, governing docking contract, pinned reference implementation, and acceptance conditions. Independent, adversarial, read-only. The other axis runs in parallel. This report uses only independently gathered evidence.

**Verdict: GO** — All four prior P2 findings and the prior P3 finding close at the design gate. Both strengthened native feasibility probes passed. The originating production delivery remains NO-GO.

---

## 0. Evidence base

| Component | Verified HEAD |
| --- | --- |
| Design and probes | `cd3cbdec8f43bed373c45196e878b1b47bab6263` |
| PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- Verified HEAD and empty porcelain status in all six isolated checkouts at entry and exit. Inspected the revision diff, merged remediation plan, and prior filed Consistency report. The scoped `git diff --check` passed for the revised draft, remediation plan, and probes. The reference implementation pins and red acceptance runner are unchanged. [Revised draft](MagicTabsResponsiveAndDropRedesign.md) · [Remediation plan](MagicTabsResponsiveAndDropRedesign-RemPlan.md) · [Prior Consistency report](MagicTabsResponsiveAndDropRedesign-ReviewConsistency.md)
- Reread the governing clauses on workbench attachment, floating hosts, feeds and selection, binding retirement, responsive variants, and native release validity. Checked the draft against the seven findings recorded in the originating delivery review. [Original docking design, lines 39–53, 75–99, 120–129, and 139–169](PyRolyzeExtensionsDockingDesign.md) · [Delivery brief, lines 39–52 and 67](MagicTabsDeliveryReviewBrief.md)
- Ran the prescribed Core, AppKit, and Tk acceptance runner from the pinned sources in Transactional Mode with bytecode writes disabled. All seven cases reached their intended failing assertions. Open and detach both reproduced the unrelated committed-placement change on fresh workbenches. [Acceptance runner](probes/magic_tabs_redesign_acceptance.py)
- Ran the strengthened AppKit and Aqua Tk visibility probes sequentially. AppKit passed same-window clipping and sibling covers, exposure checks after clearing the drawing, and a non-key owned window obscuring the stroke alone. Aqua Tk passed all nine strokes of a complete split, one-pixel corner and divider covers, and exact stack restoration after native hit lookup. [Visibility probe](probes/magic_tabs_cue_visibility.py)
- Replayed the prior Consistency counterexamples in memory on the unchanged references. Core confirmed first-visit order, collapsed floating home, wide fallback, binding identity, and stale-close rejection. Mounted AppKit confirmed the valid empty-pane drop and reproduced the old queued release committing after a second hover. Aqua reproduced the old per-frame false rejection at a same-cue corner.

## Problem, requirement provenance, and scope

The operator authorized a focused redesign after two production remediation patches left seven blockers involving committed placement, remembered selection and order, and native drop validation. The requested outcome is a controller and AppKit/Tk design with executable red references and native feasibility evidence. Production implementation is conditional on GO from both design axes. [Delivery brief, lines 41–52 and 67](MagicTabsDeliveryReviewBrief.md)

The controller owns live tab records, profile placements, the two feeds, and the binding and floating-host lifetimes. Each native adapter owns hit provenance, cue exposure, and release validity. The revision uses the existing serialized controller, native registrations, and toolkit APIs. The strengthened probes establish a supported route for both the same-process AppKit cover and the complete Tk split cue. No dependency, generic native host change, or independent application-side check is a prerequisite. [Original docking design, lines 47–53, 75–99, and 146–159](PyRolyzeExtensionsDockingDesign.md) · [Revised draft, lines 15–49](MagicTabsResponsiveAndDropRedesign.md)

The editable scope for this gate is the draft and evidence. Subsequent implementation is scoped to the shared Magic Tabs controller, the AppKit and Tk extension adapters, and their fixtures on the respective `main` branches. Release line and level remain unassigned. Qt, Admin, GRIP, generic native hosts, and released dependencies serve as references. The AppKit nested-root shutdown deferral and separate Admin diagnostic retain their existing dispositions. [Revised draft, lines 3–5](MagicTabsResponsiveAndDropRedesign.md) · [Remediation plan, line 15](MagicTabsResponsiveAndDropRedesign-RemPlan.md)

## 2. Invariant analysis

### Prior-finding closure

| Prior ID | Original counterexample replayed | Revised design and closure condition | Status |
| --- | --- | --- | --- |
| P2-1 | Detach B from collapsed `single`, expand to wide, close the float, then re-detach and send the old close callback. The reference preserved `single` as the home, used `right` as the wide fallback, retained the binding, and rejected the old callback. | Separate detach and return transitions consume the exact current host once and place the returning ID according to each initialized profile's home or fallback. An explicit move or split uses its measured destination for the edited profile. The production oracle checks both resize directions, stale close, explicit return, one revision, and binding identity. [Draft, lines 29–31 and 74](MagicTabsResponsiveAndDropRedesign.md) | Closed at design gate |
| P2-2 | Mounted AppKit committed an ordinary drop at the center of a registered empty pane with no strip, using a receiving outline and preserving the tree. | The registered pane is an explicit target and its outline receives the common paint, exposure, and release checks. The mounted oracle includes a cover over only that outline in both adapters. [Draft, lines 12, 37–41, and 75](MagicTabsResponsiveAndDropRedesign.md) | Closed at design gate |
| P2-3 | A painted AppKit mouse-up was queued, then a second press and hover ran before delivery. The old callback still committed on the reference. | A new press revokes the pending authorization, as do Escape, loss of focus or capture, and attachment invalidation. Clearing only the drawing preserves an ordinary release. Identity verification prevents an expired callback from affecting a newer cue. The production oracle includes both the supersession case and duplicate delivery of a valid authorization. [Draft, lines 43–45 and 76](MagicTabsResponsiveAndDropRedesign.md) | Closed at design gate |
| P2-4 | The prior Aqua exposure predicate rejected the lower of two same-cue frames at their unobstructed overlapping corner. | The draft partitions the strokes into disjoint rectangles. The strengthened probe exposed all nine strokes, detected a one-pixel foreign corner or divider cover, and restored exact sibling order. The mounted oracle adds acknowledgment, release, and marker-generation timing. [Draft, lines 47 and 78](MagicTabsResponsiveAndDropRedesign.md) · [Visibility probe](probes/magic_tabs_cue_visibility.py) | Closed at design gate |
| P3-1 | After a wide reorder to B, A, C, the first narrow visit presented B, A, C without a commit. Eager placement in a never-visited profile could instead preserve opening order. | A named profile initializes on first visit from outgoing live docked order and applies its placement rule. A subsequent visit uses the initialized profile's own order. The production oracle covers both visits and checks for resize-only presentation updates. [Draft, lines 17–26 and 73](MagicTabsResponsiveAndDropRedesign.md) | Closed at design gate |

I traced open, detach, close fallback, narrow selection, emergency reorder, and emergency split through the revised controller rules. The committed profile retains its identity across resize. Shared tab changes preserve unrelated profile placements. Close applies the replacement selection before either feed notifies observers. An accepted emergency reorder has a persistent owner, and a fitting split from the emergency pane still edits the designated fallback variant. These rules cover the three controller cases without adding a resize commit or rebinding a live tab. [Revised draft, lines 9–33 and 55–59](MagicTabsResponsiveAndDropRedesign.md)

The fractional pane-edge rule preserves the pinned integer threshold and tie order while distinguishing points inside the final fractional interval from those at or beyond the pane boundary. The resolved strip or body role remains part of proposal resolution, so crossing that boundary can invalidate a painted proposal even when rounding yields the same point. For deferred AppKit delivery, retaining an attached, transparent overlay preserves the exposure measurement geometry after the cue drawing clears. The owned-window probe also showed that a valid pointer hit and a covered stroke can coexist in the existing host. [Revised draft, lines 35–49 and 77–79](MagicTabsResponsiveAndDropRedesign.md)

## 3. Risks and next action

The native evidence covers macOS Transactional Mode, including Aqua Tk and same-process AppKit foreground windows. Other-process occlusion, other Tk window systems, Direct Mode, and compositor timing remain open. The mounted production oracles will need to pass when the controller and adapters implement the design.

If the peer axis returns GO on the same tuple, proceed with the authorized implementation and run the listed production acceptance cases before the combined delivery review.
