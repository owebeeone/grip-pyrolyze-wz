# Magic Tabs interface review and remediation

The first review of snapshot `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e` found gaps in the draft contract. The Qt probe remains evidence for the paths it exercised. The remediation is one design revision with one closure case for each finding. [Consistency report](MagicTabsInterface-ReviewConsistency.md) · [State report](MagicTabsInterface-ReviewState.md)

| Finding | Disposition | Closure case |
| --- | --- | --- |
| Consistency P2-1 | Bind painted release to a single drag and proposal. The adapter checks original geometry and the native hit host. The controller validates current model state and consumes the proposal once. | Paint A, queue B, release on B before it paints, then repeat after B paints. Retire a host or replace geometry during a drag and deliver an old callback. |
| Consistency P2-2 | Use attached native page IDs for user input. Suppress reconciliation signals and discard superseded applications. | Reorder two pages, deliver keyboard selection for a still-attached page, then deliver the delayed layout selection. |
| Consistency P2-3 and State P2-1 | Use one adapter attachment per workbench, local tab and region IDs, a scoped binding key, and teardown. Reject duplicate IDs before binding. | Open and float the same local tab ID in two workbenches sharing a plugin host. Reject duplicate opens and restore IDs before calling the factory. Dispose one while a callback is queued. |
| Consistency P2-4 and State P2-5 | Default to dock-only without a registered outlet. Bind close requests to the current native host, and defer native close until the controller accepts an outcome. | Reject detach without an outlet. Re-float a tab and deliver a late close from its previous host. Reject re-dock into a removed region and confirm the current window stays usable. |
| Consistency P2-5 | Return the allocated tab ID on open success and a structured rejection with its reason on failure. | Open two identical descriptors and act on the second by its returned ID. Submit an invalid descriptor and confirm the caller sees the error and observers see no commit. |
| Consistency P2-6 | Make title and optional context label explicit app-supplied metadata. Provide a stable chooser fallback for duplicate titles. | Find two same-title tools by distinct context using keyboard and pointer, and verify their IDs. Repeat with missing context. |
| Consistency P2-7 and State P2-6 | Define an adapter projection feed and a workbench-wide active ID independently of per-pane selections. | Keep identical pane selections and activate each of the already-selected tabs in turn, then shrink and expand. The projection feed updates without a resize-only docking commit. |
| Consistency P2-8 and State P2-3 | Distinguish logical close notifications from binding release. Retire each binding after its final presentation, including never-mounted and aborted binds. | Close before first render, move and close in one turn with a late old-host callback, dispose both mounted and queued content, and observe exactly-once release and the documented close notices. |
| State P2-2 | Reject nested commands during callbacks and deliver each accepted commit in order. Disposal invalidates an in-flight action and prevents a late commit. | Dispose in a factory before it returns a successful binding. Have an observer request B while handling A, then submit B after callback delivery. |
| State P2-4 and Consistency P3-2 | Add a named retry on the existing placeholder with an atomic binding replacement. | Restore and move an unavailable tab with an existing follower. Fail one retry, then successfully bind the available tool while preserving ID, placement, selection, and link identity. |
| Consistency P3-1 | Document which Qt events exercise the ordinary drag and deterministic repaint sequence. | Trace the window-level Qt Test calls and direct same-turn `QMouseEvent` injection to their separate test assertions. |

These are revisions to the interface draft and test strategy. The cases are requirements for the production fixture. No production change or additional dependency is required to complete this review.

## Review outcome

Status: **accepted at isolated draft revision `530d5e1dfc609c4b490f7f236510a88f960e3f32` after both reviewers returned GO. Acceptance covers the adapter and tab lifecycle draft and its closure cases.** [Consistency re-review](MagicTabsInterface-ReviewConsistency-2.md) · [State re-review](MagicTabsInterface-ReviewState-2.md)

The reviewers independently identified gaps around workbench-local identity, stale floating-window callbacks, resource retirement, and carrying the last active tab into a narrow layout. One revision resolved all first-round findings. The two re-reviews identified nonblocking defaults to settle with the fixture. Decide the outcome when an open supplies neither a destination nor a placement rule, and when the active floating tab closes with other floats still open and the docked panes empty.

The next planned checkpoint is implementing and qualifying the shared module and Qt adapter against the fixture. In particular, the design-level retirement rule still needs a Qt test that observes queued and mounted content through render completion. Production qualification and public API freeze remain separate decisions.
