# Magic Tabs adapter and tab lifecycle interfaces — STATE-AXIS RE-REVIEW

**Review object:** `PyRolyzeExtensionsDockingDesign.md` at `530d5e1dfc609c4b490f7f236510a88f960e3f32`, revised interface draft.  
**Baseline:** `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e`.  
**Date:** 2026-12-13  
**Verdict:** **GO for the scoped draft.** All six State P2 findings are closed at the design stage. One nonblocking P3 remains. No new architectural root was found.

## Evidence and scope

`git rev-parse HEAD` returned the revised SHA at entry and exit, and `git status --short` was empty both times. The diff changes only the controlling draft. I read it at the revised SHA, checked `MagicTabsInterface-RemPlan.md` lines 5–19, and retraced the original counterexamples. I also checked the revised Qt event description against `probe/verify_drag.py` lines 38–84. No tests or builds ran.

The remediation fits the authorized draft scope. The Qt Transactional probe supports keyed content moves and the app-owned outlet. The remaining retirement and callback checks belong in the production fixture. This verdict covers the draft contract and test strategy. Production qualification and public API freeze remain later decisions.

## Closure table

All line references are to the revised draft.

| Finding | Disposition | Original counterexample retraced |
| --- | --- | --- |
| State P2-1 | **Closed**, lines 49, 87–94 | Ordinary open allocates its own workbench-local ID. Restore validates the entire input before calling factories and holds retiring IDs through cleanup. Two workbenches with the same local ID use distinct binding, mount, and adapter scopes. |
| State P2-2 | **Closed**, lines 77–83, 93 and 99 | Disposal during a factory callback invalidates the open before it can publish, and the returned binding retires. A nested B during A’s delivery receives a busy rejection. A later B delivers its own snapshot after A. |
| State P2-3 | **Closed**, lines 87, 93 and 97–99 | Open and close before render can release after excluding pending presentation. A move and close in one turn waits for the last mounted or queued consumer. An old-host unmount cannot retire a live binding. Abandoned opens release without a logical close notice. |
| State P2-4 | **Closed**, lines 89 and 94–101 | A failed retry leaves the moved placeholder in place. A successful retry replaces its binding and metadata while preserving ID, placement, selection, and the follower’s link identity. Forward references can use descriptors and scoped IDs supplied before the first bind. |
| State P2-5 | **Closed**, lines 49, 53 and 97 | F1’s late close cannot affect F2. Rejected re-dock leaves F2 usable. Accepted re-dock preserves the binding, while ordinary close retires it once. |
| State P2-6 | **Closed**, lines 51, 79–81 and 126–129 | Activating either already-selected tab updates the controller’s workbench-wide active ID despite identical per-pane selections. Shrinking uses that ID, growing recovers remembered placements, and reconciliation echoes do not change activation. |

## Changed-range analysis

The attachment changes at lines 47–53 and release handoff at lines 139–150 give late input explicit provenance. Queued paint, removed hosts, and a consumed release cannot authorize a transition. The controller and lifecycle changes at lines 67–101 specify commit delivery, terminal disposal, and binding retirement. Lines 211–214 add fixture coverage for the previously untested sequences. The probe note at line 250 accurately distinguishes ordinary Qt Test delivery from direct same-turn event injection.

### [P3-1] Active-tab fallback leaves a floating-only case ambiguous

Line 81 uses pane adjacency, then the first selected visible tab in layout order, then clears activation if no tab is selectable. If the active floating tab closes while all docked panes are empty and another float remains, the draft gives the controller no explicit fallback for that remaining float. Define the active ID for this case and test closing one of two floats with empty docked panes. This is a bounded default decision within the revised model.
