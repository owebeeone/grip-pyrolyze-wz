# Magic Tabs drop-preview animation — Consistency re-review

**Verdict: GO.** All three Consistency findings are closed at the design stage. The revised test strategy specifies the regression cases for the future docking fixture.

**Review object:** `MagicTabsDesign.md` at `dd1aa99885a1ed31bdd47daf32d09f9b00dfd76e`  
**Baseline:** `454913729a1b01f3b482fae8ef66cb91fd1d1e8d`  
**Date:** 2026-12-12

## Evidence

Read the committed revision, its diff from the baseline, and `MagicTabsDropPreview-RemPlan.md`. `git rev-parse HEAD` returned the exact review SHA at both boundaries, and `git status --short` was empty both times. This read-only review evaluated the specified behavior and test assertions. The docking implementation and its fixture tests are pending.

## Finding closure

| Finding | Replayed case and closure evidence |
| --- | --- |
| **P2-1 — Release before paint** | After A is painted, queuing B clears the prior eligibility. A release at B before its first paint preserves layout and selection. After B paints, the same release can commit exactly once at zero fill alpha. Lines 128, 136, and 168 establish the rule, and line 192 specifies the before-and-after cases and static parity. |
| **P2-2 — Split bounds diverge** | A split with chrome, divider spacing, and a binding pane minimum uses one adapter allocation calculation for preview and commit. Lines 144 and 170 identify the outer pane and divider bounds in workbench coordinates. Lines 191–192 require comparing those bounds with the realized layout, starting at first paint. The draft’s historical 158-pixel preview and 146-pixel inner tab-widget measurement illustrate why corresponding bounds matter. |
| **P2-3 — Receiving side missing on first paint** | Equal splits on opposite edges now show the same divider with different full-strength receiving-pane outlines. Line 132 requires the outline at first paint, and line 192 checks the outlined destination at zero fill alpha and with motion disabled. |

## Changed-range analysis and provenance

The diff changes only `MagicTabsDesign.md`. The drag procedure, animation policy, and drop-planning table agree on the adapter’s first paint as the point when a proposal becomes eligible for release. The split example and adapter fixture use matching allocation boundaries. Original-widget hit-testing, cancellation, and stale-callback handling remain coherent with those changes.

The changes implement the requested exact hover preview under requirements 5, 6, 8, and 9. The shared controller owns semantic placement and commit. The adapter owns rendering, measurement, and split allocation. The draft and review records are the authorized deliverables. The scratch probe and toolkit, PyRolyze, GRIP, and Admin sources serve as references. The remediation plan records a Qt feasibility check for queued paint and fixed-geometry fading. Runtime qualification belongs to the future docking fixture.
