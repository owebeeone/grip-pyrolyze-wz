# Magic Tabs drop-preview animation review and remediation

The review covers the drop-preview animation and its tests in the existing Magic Tabs design. The draft was snapshotted in an isolated local repository at `454913729a1b01f3b482fae8ef66cb91fd1d1e8d` for both read-only reviews. Reviewers read the same revision independently. Changes are confined to the draft and the review records.

| Finding | Disposition | Closure test specified in the revision |
| --- | --- | --- |
| Consistency P2-1 and Safety P2-1 | Record the exact proposal and geometry only after the adapter paints its full-strength marker. A queued paint cannot authorize a drop. Revalidate the painted proposal against the release position and original widgets. | Paint A, request B, and release at B before it paints. The layout and selection stay unchanged. Repeat after B's first paint with its fill still at zero alpha. B commits exactly once. Repeat with motion disabled. |
| Consistency P2-2 | Use the same adapter allocation calculation for the preview and committed layout, including divider, margins, minimum sizes and rounding. Compare corresponding outer pane bounds and divider in workbench coordinates. | Split a pane with visible chrome and nonzero splitter spacing. Verify the first painted bounds of both panes and the divider match the realized layout, including a case constrained by pane minimums. |
| Consistency P2-3 and Safety P2-2 | Outline the receiving pane at full strength from the first paint. The fill may start at zero alpha. | Hold the fill at zero, preview equal splits on opposite sides, and check that the outline identifies the receiving side in both cases. Release during the fade and check the same destination with motion disabled. |

A separate offscreen Qt check confirmed that a queued widget update can be superseded before its paint event. Another confirmed that the fill can interpolate without changing the widget rectangle. The closure tests here are requirements for the future docking fixture.

## Review outcome

Status: **accepted at isolated draft revision `dd1aa99885a1ed31bdd47daf32d09f9b00dfd76e` after both re-reviews reported GO. Acceptance covers drop-preview animation behavior and the design-stage test strategy.** [Consistency verdict](MagicTabsDropPreview-ReviewConsistency-2.md) · [Safety verdict](MagicTabsDropPreview-ReviewSafety-2.md)

Both reviewers independently identified the pending-paint release and ambiguous first-frame split. Consistency also identified the mismatch between preview and realized pane bounds. All findings closed after one amendment. The local snapshot bundle is in `scratch/magic-tabs-drop-preview-review.bundle`. Production code and native drag qualification are future work.
