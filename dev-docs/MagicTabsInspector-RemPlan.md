# Magic Tabs Inspector review corrections

The first implementation review applies to the two commits in the [brief](MagicTabsInspectorReviewBrief.md). Corrections stay in the new Magic Tabs modules and focused fixtures. [Code review](MagicTabsInspector-ReviewCode.md) · [State review](MagicTabsInspector-ReviewState.md)

| Finding | Correction | Regression |
| --- | --- | --- |
| Code P0-1 | Key the authored workbench attachment by controller identity. | Replace a live workbench with another using the same local ID. Inspect fresh state and independent release. |
| Code P2-1 and State P2-1 | End the Qt presentation hold after content unmount in the same native teardown. | Exit the real Qt event loop and dispose docked and floating Inspectors without a further event drain. |
| Code P2-2 | Require explicit outlet registration before detaching. | Leave the outlet absent while opting in to detach and check rejection without moving or unmounting the tab. |
| State P2-2 | Give each float its own composition key while retaining the tab’s logical content key. | Replace a float in one turn and deliver a close from the old window. The successor remains until its own close. |
| Code P2-3 and State P2-3 | Route Qt arrow and Ctrl+Tab gestures to the controller using attached page identities. | Deliver real key events. Applying selection and moving a page does not publish a second activation. |
| Code P2-4 | Check current controller selection before a delayed native selection can apply. | Click a newer selection while the earlier timer is pending and observe native indices. |
| Code P2-5 | Validate the native action against its sending region. | Click a departing tab and a retained tab before reconciling a queued move. |
| State P2-4 | Invalidate on disposal immediately and defer teardown until an active callback returns. | Call dispose from the first close callback and reject a further command. Verify the second tab is retired afterwards. |
| State P2-5 | Send one-shot retirement errors to diagnostics while preserving the committed command result. | Throw from a release callback and check one diagnostic, one release attempt, a close notice, and an applied result. |

Code P3-1 records a bounded typing limitation for host-specific component context. It remains a follow-up for the public interface.
