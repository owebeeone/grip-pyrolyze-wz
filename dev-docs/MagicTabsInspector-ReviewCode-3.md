# Magic Tabs Inspector — CODE-AXIS RE-REVIEW

**Review object:** Local `main` checkpoint at PyRolyze `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt6 `0175faa1edcff876f8f72af863b0fdaa00f14daf`, and accepted interface draft `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Changed range:** Qt6 `c99c32696508f036e794b4e21ecf913a17c303e9..0175faa1edcff876f8f72af863b0fdaa00f14daf`.  
**Date:** 2026-12-13. Independent, read-only Code review.

**Verdict: NO-GO** — P2-6 remains open. The original right-click and wheel sequences pass, but the macOS style still lets a cancelled click change the active Inspector.

## Evidence and scope

Read `MagicTabsInspector-RemPlan-2.md` and the Qt diff. The patch stays within the Qt Magic Tabs extension and its focused test. `git diff --check` passed, and all three repositories matched the exact clean tuple at entry and exit. Focused pytest passed with 4 core tests and 9 Qt tests. Independent offscreen Transactional probes reran the original sequence and exercised the built-in Qt `macOS` style through `mount_root`. The controlling draft assigns genuine pointer activation, attached page identity and projection-echo suppression to the adapter at lines 51 and 81. The remaining correction belongs in that adapter and its fixture.

## Prior-finding closure

| Finding | Disposition |
|---|---|
| Code P2-6 | Right-click preserves the native index and snapshot. Wheel updates the native page and controller exactly once. Controller projection adds zero echo commits. A cancelled click still activates the release target under the built-in macOS style. |
| Code P0-1 and P2-1 through P2-5 | Remain closed. The focused suite passed replacement, retirement, outlet eligibility, keyboard selection and both prior stale-selection cases. |
| Code P3-1 | Remains a documented typing follow-up. |

## Changed-range analysis

The Qt adapter now delegates pointer events to the tab bar and observes the resulting native selection. It also reapplies the selected ID when the ordered page list changes. The reorder and stale-click projection regression passed. The remaining defect shares the existing pointer-translation root.

## [P2-6] A cancelled macOS tab click changes the active Inspector

In `src/pyrolyze_qt6/extensions/magic_tabs.py:94–111`, the adapter treats a left release over the currently selected page as reactivation. It checks the release target alone. Qt’s built-in `macOS` style selects on release and can cancel a click when the press and release land on different tabs.

Using that style, open A and B in the left pane with B selected, and make C active in the right pane. With `QTest`, press A, move to B and release over B. A stock `QTabWidget` keeps B selected and reports a click only on the pressed tab A. The managed pane also keeps B selected, but changes the workbench’s active ID from C to B and adds one revision. The repro uses a non-movable tab bar and exercises click cancellation.

For same-page reactivation on release, require a matching primary press on the same attached tab. Add a release-style regression that checks the cross-tab cancellation preserves the snapshot and that a complete click on the selected B still activates B. The existing right-click, wheel and projection-echo checks should continue passing.
