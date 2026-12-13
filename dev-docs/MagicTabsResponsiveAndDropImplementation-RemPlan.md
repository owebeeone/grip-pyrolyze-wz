# Magic Tabs redesign implementation remediation

Both production reviewers returned NO-GO on the first replacement tuple. All seven original reproductions passed. The reviewers independently found a spurious first-profile reselect revision. Their other findings concern the former home pane's selection after an explicit placement of a float, fractional AppKit target geometry, and insertion cue clipping. The reviews found bounded corrections within the authorized controller and AppKit adapter. [Code review](MagicTabsResponsiveAndDropImplementation-ReviewCode.md) · [State review](MagicTabsResponsiveAndDropImplementation-ReviewState.md)

| Finding | Correction and closure |
| --- | --- |
| Code P2-1 and State P2-1 | Seed an initialized profile's active selection and treat selecting the already-active tab as unchanged. Check both snapshot identities and feeds through first narrow entry, reselect, and genuine selection. |
| Code P2-2 | Return a float using the home policy only in other profiles. Apply the explicit placement directly in the edited profile, including a split that edits the narrow fallback. Check former home selection, binding, one commit, and stale close rejection. |
| State P2-2 | Use native AppKit pane, strip, and slot geometry for placement and live comparison. Keep integer allocation for the split cue. Test mouse-up and deferred delivery after a subpoint target move, and points inside, on, and outside an actual fractional boundary. |
| State P2-3 | Derive the AppKit insertion footprint from its native strip and slot and clip it to the strip and overlay. Test a cover touching only the old out-of-strip fringe and a cover on the required stroke. |

The correction targets shared PyRolyze and AppKit Magic Tabs on `main`, with release line and level unassigned. The Tk implementation remains part of the combined gate, alongside the retained Qt and Admin references. The separately recorded AppKit shutdown deferral remains in effect.
