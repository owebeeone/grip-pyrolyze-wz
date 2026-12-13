# Magic Tabs drop-preview animation — Safety-axis re-review

**Review object:** `MagicTabsDesign.md` at `dd1aa99885a1ed31bdd47daf32d09f9b00dfd76e`, proposed implementation design and test strategy.  
**Baseline:** `454913729a1b01f3b482fae8ef66cb91fd1d1e8d`.  
**Date:** 2026-12-12  
**Verdict:** **GO**. Both Safety P2 findings are closed at the design stage. No new blocker in the changed ranges.

## Evidence

Reviewed the committed diff, revised design lines 123–146, 168–170, and 191–192, and `dev-docs/MagicTabsDropPreview-RemPlan.md`. The isolated draft repository matched the reviewed SHA and had a clean status at the start and finish. The review retraced the specified event sequences. The docking fixture tests remain to be implemented.

## Closure

| Finding | Disposition | Retraced sequence |
| --- | --- | --- |
| Safety P2-1 — Queued marker can authorize release before paint | Closed. Lines 128, 136, and 168 tie eligibility to the exact painted proposal and current geometry. | Paint A, queue B, then release at B before paint. Superseding A clears its eligibility, and B has yet to gain it, so layout and selection are preserved. Once B paints, a matching release commits once even at zero fill alpha. Line 192 specifies both cases and static/animated parity. |
| Safety P2-2 — First-frame split cue can leave the receiving pane ambiguous | Closed. Line 132 requires a full-strength outline around the receiving pane from the first paint. | With transparent fill and equal splits on opposite edges, the divider can coincide but the receiving outline switches sides. Line 192 checks both outlines and release into the indicated pane, including with motion disabled. |

## Changed ranges and provenance

Requirements 6 and 8 authorize the exact painted cue and the release check. The adapter owns paint and geometry, and the shared controller retains validation and commit. The remediation plan records an offscreen Qt check in which a queued update was superseded before paint, supporting the concrete ordering behind P2-1. Resize or scroll invalidates the shown geometry. Cancellation, capture loss, and host removal clear the preview, and stale callbacks cannot restore it.

Requirements 6 and 9 authorize the destination outline and matching split bounds. Lines 144, 170, and 191 use the same adapter allocation for preview and commit, accounting for chrome, margins, divider spacing, minimum sizes, and rounding. The revised test compares corresponding outer pane and divider bounds. The original widgets still supply hit-testing. These are changes to the design and test strategy within the authorized scope, with the scratch probe and dependencies serving as references.

Native event ordering, cue legibility, and realized layout parity remain implementation qualification work under the revised fixture strategy.
