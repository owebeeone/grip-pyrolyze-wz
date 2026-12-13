# Magic Tabs drop-preview animation — CONSISTENCY-AXIS REVIEW

**Review object:** `MagicTabsDesign.md` at `454913729a1b01f3b482fae8ef66cb91fd1d1e8d`, proposed design and test strategy  
**Baseline:** Isolated draft commit read with `git show`. Workspace instructions supplied process authority.  
**Date:** 2026-12-12  
**Axis:** Consistency with the controlling drag, placement, and adapter contracts. Independent, adversarial, read-only. The other axis runs in parallel. This report relies on independent evidence and is filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P2 findings block. I pre-commit to GO on a revision that resolves P2-1, P2-2, and P2-3 as specified.

---

## 0. Evidence base

- Read the committed requirements at lines 11–21, adapter boundary at 39–53, geometry inputs at 94–102, responsive invalidation at 108–115, drag and split design at 123–146, implementation decisions at 164–172, and test strategy and reported probe results at 182–216.
- Read the `grip-pyrolyze-wz` workspace instructions and checked the draft’s cited Qt primitives. Qt documents variant interpolation, property animation, easing and grouping, and the zero-duration style hint. `QRubberBand` supports static boundary markers. [Qt Animation Framework](https://doc.qt.io/qtforpython-6/overviews/qtcore-animation-overview.html) · [QStyle hints](https://doc.qt.io/qt-6/qstyle.html#StyleHint-enum) · [QRubberBand](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QRubberBand.html)
- `git rev-parse HEAD` returned the exact review SHA before and after inspection. `git status --short` returned no entries both times. The probe results below are evidence reported by the draft. No build or test ran.

## Problem, requirement provenance, and scope

The user requested animated drop feedback that preserves exact landing, original-widget hit-testing, and the shared app/backend contract. Requirements 5, 6, 8, and 9 govern hit-testing, hover feedback, release, and split destination identity. The reported Qt probe drew a 158-pixel preview alongside a 146-pixel realized tab widget and identified chrome and spacing as relevant. This gives a concrete case for defining and comparing corresponding bounds.

The fixed cue plus optional fill is feasible using the existing toolkit primitives. The findings require localized design and test-strategy edits, with the design and review artifacts editable by the lane owner. The scratch probe, PyRolyze, Qt, AppKit, Tk, GRIP, and Admin are reference-only. The evidence establishes no dependency or infrastructure prerequisite.

## 1. Findings

### [P2-1] Release can commit a proposal whose first paint is pending

**Location:** `MagicTabsDesign.md:132–136,168,192`. Requirement 8 assigns the adapter and controller a release contract based on the displayed placement. The design schedules the cue for the next paint, while the implementation decisions describe storing one current proposal. Paint A, hover B so its paint is pending, and release on B before that paint. Revalidating the current proposal can commit B while the last visible cue still indicated A. Define when a proposal becomes displayed for release eligibility. The adapter can establish this at its first cue paint, and the controller can enforce the semantic release rule. Test the sequence with paint held pending and require no commit. After painting B, require exactly one commit even with its fill at zero progress.

### [P2-2] The split proposal leaves the preview-to-layout bounds contract unspecified

**Location:** `MagicTabsDesign.md:132,142–146,170,191,213`. Requirement 9 and the adapter test require the cue to show both resulting panes at their eventual split bounds. The controller supplies a side and proportions, and the adapter draws within the original pane and later renders the committed layout. Those instructions permit the overlay to apply the proportions to the full original rectangle while normal layout applies them after accounting for the divider, chrome, spacing, or minimum sizes. The resulting marker can remain fixed throughout the animation and still point to the wrong split. The reported 158/146-pixel comparison shows why the reference box matters. Define the corresponding allocation boundaries and how the adapter derives them from the same proposal and layout constraints used on commit. In the Qt fixture, compare both first-frame pane bounds and the divider against the corresponding committed bounds for a split with measurable chrome and splitter space.

### [P2-3] The first split cue can omit the receiving side

**Location:** `MagicTabsDesign.md:132,136,144,192`. Requirement 9 makes receiving-side identity part of the adapter’s hover cue. For an equal split, a full-strength divider and outline enclosing both panes can look identical for left and right drops while the receiving-side fill is fully transparent. The design permits release at this point, so the cue can omit the destination when the placement becomes actionable. Require the first full-strength cue to distinguish the receiving pane, for example by outlining it. Test opposite-edge proposals with the same split geometry at the first paint, at zero fill progress, and with motion disabled.

## 2. Invariant analysis

An alpha-only overlay can preserve original-widget geometry, pointer routing, and mounted tab state. The shared planner still owns semantic placement, while animation remains adapter presentation. Cancellation, host removal, and geometry invalidation are compatible with the rule that stale callbacks cannot revive a cue. The static fallback preserves the shared contract while toolkit-specific animation is qualified.

## 3. Risks and next action

Fade duration and cue legibility remain prototype tuning questions. Revise the presentation and release contract and its fixture assertions for the three findings, then review the revised draft tuple.
