# Magic Tabs AppKit and Tk review corrections

Both reviewers reproduced the same two AppKit selection bugs. The correction stays in the AppKit extension and focused native fixture. The Tk revision and shared controller are settled references for the re-review. [Code review](MagicTabsBackends-ReviewCode.md) · [State review](MagicTabsBackends-ReviewState.md)

| Finding | Disposition | Native closure case |
| --- | --- | --- |
| Code P2-1 and State P2-1 | Resolve the segment to its attached tab ID when AppKit delivers the action. Defer the logical selection across native reconciliation. Validate the live pane and region before applying it. | Queue a reorder of A, B, C, click the old strip's B, and verify that the new strip and visible content select B once. Click a page that left its pane and verify its queued action is rejected. |
| Code P2-2 and State P2-2 | If a native selection is rejected, reapply the controller's selected ID on the current strip without an action echo. | Trigger a selection in a nested run-loop turn during an open that ultimately fails. Verify the original snapshot, revision, highlight, and visible page. |

The permitted backend dependency floor remains a release follow-up. The reviewed source tuple supplies the shared Magic Tabs module. A future release needs to declare a core version that includes it.
