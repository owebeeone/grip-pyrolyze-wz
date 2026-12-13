# Magic Tabs Inspector review corrections, pointer cancellation

The re-review verified the earlier wheel, right-click and pane reordering fixes. Both axes reproduced a remaining case in the existing Qt pointer translation. This bounded correction stays in the Qt extension and its fixture. It leaves the shared interface and controller unchanged. [Code re-review](MagicTabsInspector-ReviewCode-3.md) · [State re-review](MagicTabsInspector-ReviewState-3.md)

| Finding | Correction | Regression |
| --- | --- | --- |
| Code P2-6 and State P2-7 | In a release-to-select style, require a matching primary press on the same attached page before reporting reactivation. Keep normal Qt selection changes and validate the originating region as before. | With B selected on the left and C active on the right, press A and release over B. Expect no arrangement revision. Then click B normally and expect it to become active. Exercise right-click, wheel, reorder and stale-page checks again. |
