# Magic Tabs Inspector — STATE-AXIS REVIEW

**Review object:** PyRolyze `7ee3148645933e3196b89ff05d7f740f5330f370`, PyRolyze Qt6 `0175faa1edcff876f8f72af863b0fdaa00f14daf`, and accepted draft `PyRolyzeExtensionsDockingDesign.md` at `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Baseline:** Qt6 `c99c32696508f036e794b4e21ecf913a17c303e9`. Core and design unchanged.  
**Date:** 2026-12-13  
**Axis:** State and lifecycle across native selection, reconciliation, and shutdown. Independent, adversarial, and read-only.

**Verdict: NO-GO** — State P2-6 is closed. One P2 finding blocks. I pre-commit to GO on a revision that resolves State P2-7 as specified.

## Evidence base and changed range

Read `MagicTabsInspector-RemPlan-2.md` and the exact Qt6 Git range. The patch changes only `src/pyrolyze_qt6/extensions/magic_tabs.py` and `tests/test_magic_tabs_qt.py`. It reapplies selection when pane pages change and routes pointer input through the scoped controller. The focused suites passed **4 core and 9 Qt tests**. Read-only stdin probes reran both original counterexamples and compared the new mouse handler with a stock Qt tab bar using Qt’s built-in macOS style. All three checkouts matched the exact tuple and were clean at entry and exit.

## Prior-finding closure

| State finding | Result |
| --- | --- |
| P2-1 through P2-5 | Remain closed. The focused suites passed, and closing the main window during a real Qt event loop retired both a docked and a floating Inspector before `root.close()` returned. |
| P2-6 | Closed. Moving selected A after B left native order `[B, A]` and native selection A. Moving A out of `[A, B, C]` and clicking its departing native page left order `[B, C]` and selection C. Neither reconciliation emitted an extra commit. |

## Finding

### [State P2-7] Releasing over a different tab can commit a false activation

**Location and invariant.** Qt `extensions/magic_tabs.py:88–113` treats `current == tab_clicked` as evidence of a click on the current page. In a style that selects on mouse release, that equality does not establish where the gesture began. The adapter owns this validation. Design lines 51 and 81 require genuine native activation against the attached page identity.

**Reproduction and impact.** With Qt’s built-in macOS style, put A, B, and D in the left pane. Leave B selected there and activate C in the right pane. Press on A and release on B. Qt still displays B, but the workbench changes its active tab from C to B and advances its revision from 6 to 7. A stock tab bar initially on D ignored the same gesture and selected B on a matching press and release. The spurious commit can redirect the next command that acts on the active tab.

**Correction and closure.** For release-select styles, require the matching press and release to resolve to the same attached page before reporting a click on the already-current page. Exercise both cases with the built-in macOS style. A mismatched gesture must preserve C and the revision. A genuine click on already-current B must activate B exactly once.

## Scope and next action

The user authorized the Inspector workflow and its exactly-once retirement. Both the closed reconciliation defect and the remaining pointer defect belong to the Qt extension. The stock comparison demonstrates the existing toolkit behavior, and the remaining correction fits within the adapter and focused fixture. No new architectural root or dependency work is required. The previously documented generic shutdown reentry issue remains a separate follow-up. Resolve State P2-7 on local `main` before accepting this checkpoint. No release is assigned.
