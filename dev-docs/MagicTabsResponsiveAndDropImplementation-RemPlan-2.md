# Magic Tabs AppKit release and empty-pane correction

Both production axes verified their originating corrections. State returned GO. Code reopened two bounded AppKit cases involving exact empty-pane drawing and gesture supersession, so the combined checkpoint remains NO-GO. No reviewer identified a new architectural root. [Code re-review](MagicTabsResponsiveAndDropImplementation-ReviewCode-2.md) · [State re-review](MagicTabsResponsiveAndDropImplementation-ReviewState-2.md)

| Finding | Correction and closure |
| --- | --- |
| Code P2-1 | Derive the AppKit empty-pane fill and outline from the measured fractional pane. The exposure check and both release phases use those exact strokes. Replay covers inside and outside the native outline with unchanged pointer ownership. |
| Code P2-2 | Invalidate the old gesture or posted authorization on a new left press observed by the local AppKit monitor, including an event addressed to an owned non-key window. Forward the foreign event normally. Test both delivery to the child and no old commit. |

Changes target the existing AppKit Magic Tabs adapter and its mounted fixture on `main`. Release line and level remain unassigned. The approved design and the shared, Tk, Qt, and Admin pins serve as references. The earlier AppKit root-shutdown deferral still applies.
