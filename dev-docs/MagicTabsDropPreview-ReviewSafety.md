# Magic Tabs drop-preview animation — Safety-axis review

**Review object:** `MagicTabsDesign.md` at `454913729a1b01f3b482fae8ef66cb91fd1d1e8d`, proposed implementation design and test strategy.  
**Baseline:** Isolated draft repository at the same SHA, read through `git show <SHA>:MagicTabsDesign.md`.  
**Date:** 2026-12-12  
**Axis:** Safety of drag feedback, release, and cancellation. Independent, adversarial, read-only. The other axis runs in parallel. This report stands on its own and is filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P2 findings block. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified.

## 0. Evidence base

- Read `MagicTabsDesign.md` lines 9–19 and 35 for requirements and interruption handling, lines 39–53 and 69–73 for ownership, lines 104–113 and 123–146 for geometry and drag behavior, and lines 154–216 for implementation decisions, proposed tests, and probe results. Read the `grip-pyrolyze-wz` workspace instructions.
- `git rev-parse HEAD` returned the stated SHA and `git status --short` returned no entries at both start and finish. The interleavings below are design traces. The scratch probe results are evidence reported by the draft.

## Problem, requirement provenance, and scope

The user requested an animation design and test strategy for drag hover. The agreed contract requires exact landing feedback, hit-testing against original widgets, and release into a valid placement that was shown. The draft defers drawing the marker until the next paint and lets the fill animate independently. That leaves two gaps in the first usable preview, one in when it counts as shown and one in whether it identifies the receiving pane.

Both remedies fit in the design text and adapter tests. The draft describes an existing static Qt overlay and a probe that kept original hit geometry unchanged. The proposed overlay can retain that geometry and provide a fixed destination cue through its ordinary paint path. No dependency or infrastructure change is a prerequisite. The scratch probe, PyRolyze, Qt, AppKit, Tk, GRIP, and Admin are reference-only. Production implementation, native window motion, and the frozen API remain deferred.

## 1. Findings

### [P2-1] A queued marker can authorize release before it is drawn

**Location and invariant.** Lines 132–136, 168, and 192. Requirement 8 allows release to commit only the indicated placement. The adapter owns drawing and release translation, and the shared controller owns placement validation and commit.

**Sequence and impact.** Paint insertion marker A. Move to B and queue its paint. Deliver release at B before the paint runs. The candidate B now matches the release position and current geometry, while the last drawn cue still indicates A. The draft calls for revalidating the “last previewed proposal” but leaves when a proposal earns that status unspecified. Counting the queued proposal permits an arrangement change the user had no opportunity to see.

**Correction and closure test.** Specify that a candidate becomes eligible for release once its exact marker has been drawn through the adapter’s ordinary presentation path. Revalidate that same placement at release. In the fixture, draw A, queue B, then deliver release before drawing B and assert that placement and selection stay unchanged. Repeat with B drawn and its fill still fading, and assert that B commits once. Run both sequences with static and animated previews.

### [P2-2] A first-frame split outline can leave the receiving pane ambiguous

**Location and invariant.** Lines 132–136, 142–146, 170, and 192. Requirements 6 and 9 require the hover cue to show the result and identify which proposed pane receives the tab. The adapter owns that cue.

**Sequence and impact.** Compare proposed left and right edge splits with equal shares and the fill at its initial transparent alpha. The two pane bounds and center divider are identical in both cases. The draft allows the animated shading to be the only feature that distinguishes the receiving pane. Even after the marker has painted, a release can therefore commit a split whose destination the cue has yet to identify.

**Correction and closure test.** Require the fixed first-frame cue to identify the receiving pane independently of fill progress. A destination outline can do this within the existing overlay. Hold the fill at its initial alpha for opposite edges of the same pane and verify that each cue identifies the correct receiving half immediately. Confirm the static cue identifies the same half and release during either fade commits into the marked half.

## 2. Invariant analysis

- **Original geometry and pointer delivery.** Lines 125–127 and 132–138 reserve hit-testing for the original widgets and keep the overlay outside managed layout. Shifted tab copies and the fill have no role in target selection.
- **Repeated hover and release during a fade.** Repeated hover leaves the fade running. Once an exact cue has been drawn, fill progress has no role in release validation. A release at a different location still has to match the indicated placement.
- **Resize, scroll, and cancellation.** Lines 113, 125, 134, and 168 invalidate stale measurements and require fresh resolution after geometry changes. Escape, capture loss, drag end, and host removal clear the cue. The preview-instance rule bars an old animation callback from restoring it after cancellation, replacement, or teardown.
- **Static and reduced motion.** The draft keeps the same original-geometry hit test and release validation across modes. The findings concern the first usable cue in those paths.

## 3. Risks and next action

The draft reports a synthetic-coordinate Qt probe, so visible native drag ordering and cue legibility remain qualification work. Revise the animation contract and test strategy to close P2-1 and P2-2.
