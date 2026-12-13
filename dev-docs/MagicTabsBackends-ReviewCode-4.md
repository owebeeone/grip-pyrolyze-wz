# Magic Tabs AppKit and Tk — Code re-review, round 4

**Verdict — NO-GO.** AppKit’s shutdown selection finding remains open. The prior Code findings are closed, and Tk has no blocking finding.

**Reviewed revisions.** AppKit `39a6f69989580f511ee7265393dbd1cf93eabf25`, Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b`, core `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt6 `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`, and design `530d5e1dfc609c4b490f7f236510a88f960e3f32`. All five matched at entry and exit with clean working trees. Both backend diffs passed `git diff --check`. The focused native suites passed **9 AppKit tests and 9 Tk tests**.

## P2-4 — AppKit still delivers selection during root shutdown

Through the ordinary Transactional AppKit root, open A and B with B selected. Send a native content button action whose handler pumps a nested Cocoa run loop, then send the tab strip action for A. Call `root.close()` before the dispatcher runs. Immediately before close, B is active and no callback has run. During close, the button handler begins and ends with B active and `root.closed=True`. The workbench then publishes A as active with `root.closed=True`, followed by the disposal publication. Both bindings retire once.

`AppKitRoot.close()` sets its closed flag and enters `_retire()` through `boundary.run()`, which drains pending work before teardown. The earlier button callback lets the nested run loop admit the strip action into that drain. The guard correctly defers it until the button callback returns, while root teardown is still pending. See `src/pyrolyze_appkit/native_host.py:916–944`, `_contracts.py:111–117`, and `extensions/magic_tabs.py:112–137`.

This is the same P2-4 shutdown fence with a stronger native counterexample. The adapter receives the authored mount engine and its guard. Neither exposes the root’s closing state at this point. I found no supported extension-only route to that state. A read-only, in-memory probe began the host operation before invoking `_retire()`, bypassing the pre-drain. The same native actions then produced only the disposal publication, cleared the strip’s action and target, and released both bindings once. A root-owned closing predicate or revised root teardown ordering would require authorization for the AppKit host lifecycle seam.

## Prior finding closure

| Finding | Native evidence |
| --- | --- |
| Code P2-1 | The still-arranged old strip captured the intended tab. The replacement selected it once after placement and cleared the retired target. |
| Code P2-2 | A native click during a rejected open preserved the snapshot and restored the highlight to the visible tab. |
| Code P2-3 | A separate native probe selected a tab from a retained strip in another pane while a placement callback pumped Cocoa. The active tab and revision stayed stable during placement. The selected tab became active and visible once afterward. |
| State P2-4 | The committed shutdown cases passed with the default and custom dispatchers. The older pending native callback above still allows a shutdown-time selection. |

The blocker applies to the accepted AppKit Inspector attachment and disposal contract on `main`, with release line and level unassigned. Tk and package release qualification have separate dispositions.
