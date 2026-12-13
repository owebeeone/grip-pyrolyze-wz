# Magic Tabs AppKit and Tk — Code re-review

**Verdict — GO.** AppKit `df74648d66e9fab497662772307ecf7bd3f0e8cb` and Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b` satisfy the scoped Transactional Mode Inspector checkpoint. All prior Code findings are closed.

| Finding | Native replay |
| --- | --- |
| P2-1 • Selection during strip replacement | The retiring AppKit strip still accepted a click while physically arranged. The nested Cocoa turn preserved the current snapshot. After placement, the replacement strip selected the intended tab exactly once and showed its page. The old target and action were cleared. |
| P2-2 • Rejected input | A native click during a rejected open reached the controller exactly once and received a busy rejection. The committed snapshot stayed identical, the original page stayed visible, and the strip restored its highlight without an action echo. |
| P2-3 • Dispatch during reconciliation | A native action from a retained strip in another pane could not change selection while a placement callback pumped Cocoa. It committed once after placement. With a custom dispatcher, Cocoa pumping alone left selection and content intact until the host ran its queued work. |

The AppKit adapter reuses the existing host queue through the established authored-mount registration. A disposal probe confirmed that queued input could not select a tab after workbench disposal, the old target and action were cleared, and both bindings released exactly once. A separate probe used matching region and tab IDs in two workbenches on one host and confirmed that selection stayed with the originating workbench.

The focused suites passed **8 AppKit tests and 9 Tk tests**. Both backend diffs passed `git diff --check`. The five checkouts matched their pinned commits with clean status at entry and exit. The references were PyRolyze `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt6 `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`, and the accepted design `530d5e1dfc609c4b490f7f236510a88f960e3f32`.

This correction stays within the AppKit extension and its fixture and implements the accepted workbench attachment contract. The release dependency floor remains a follow-up for package qualification.
