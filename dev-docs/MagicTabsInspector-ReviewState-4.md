# Magic Tabs Inspector — State re-verdict

**GO.** State P2-7 is closed. Earlier State findings remain closed.

**Reviewed tuple:** PyRolyze `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt6 `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`, and design `530d5e1dfc609c4b490f7f236510a88f960e3f32`. All three checkouts matched and were clean at entry and exit.

## Evidence and closure

- **State P2-7.** With Qt’s built-in macOS style, pressing A and releasing over already-selected B preserved active C and the arrangement revision. A genuine click on B then activated B with exactly one revision.
- **State P2-6.** Reordering `[A, B]` to `[B, A]` kept A visible. Moving A out of `[A, B, C]` and clicking its stale page kept C visible. Neither reconciliation emitted an extra commit.
- The focused suites passed **4 core and 10 Qt tests**.

## Changed-range analysis

The Qt6 `0175faa..6fa89d0` range implements `MagicTabsInspector-RemPlan-3.md` within the Qt extension and fixture. It matches a primary press and release by attached widget identity before reactivating the current tab. The correction stays within the existing adapter boundary. No new architectural root was found.
