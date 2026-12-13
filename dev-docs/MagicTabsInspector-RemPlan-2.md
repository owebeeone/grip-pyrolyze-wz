# Magic Tabs Inspector review corrections, round two

Both reviews verified the original fixes at core `7ee3148645933e3196b89ff05d7f740f5330f370` and Qt6 `c99c32696508f036e794b4e21ecf913a17c303e9`. The next correction stays within the Qt extension and its fixture. [Code review](MagicTabsInspector-ReviewCode-2.md) · [State review](MagicTabsInspector-ReviewState-2.md)

| Finding | Correction | Regression |
| --- | --- | --- |
| Code P2-6 | Route only genuine mouse activation and native wheel selection through the scoped controller command. | Compare right-click and wheel behavior with a stock tab bar. Verify no commit on right-click, one on wheel activation, and no echo when the controller applies selection. |
| State P2-6 | Reapply the selected ID after the pane's ordered pages change. Retain the live selection check. | Put current A after B and verify that Qt still shows A. Remove another page and reject a stale click in the same turn. Confirm the remaining selected page is visible and its revision has not changed. |

The State reviewer also reproduced a generic Qt host issue when closing a root synchronously from a native mount callback. A plain window reproduced it, and posting the close through Qt's event queue avoided it. The affected runtime path is outside this checkpoint. Normal post-loop shutdown already passed and remains covered here.
