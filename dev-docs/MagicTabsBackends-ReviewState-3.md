# Magic Tabs AppKit and Tk — State review, round 3

**Verdict: NO-GO.** The prior state findings are closed. One AppKit shutdown regression blocks acceptance of the combined checkpoint.

**Reviewed revisions.** AppKit `df74648d66e9fab497662772307ecf7bd3f0e8cb`, Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b`, core `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`, and design `530d5e1dfc609c4b490f7f236510a88f960e3f32`. All five matched at entry and exit with clean working trees. The focused AppKit suite passed 8 tests and the focused Tk suite passed 9. Native probes ran through the ordinary Transactional AppKit host using the reviewed source.

## P2-4 — AppKit delivers a pending native selection after root close starts

Open A and B, leave B selected, and send a native selection action for A. Call `root.close()` immediately, before the dispatcher delivers the pending action. A workbench subscriber observes A selected at revision 3 with `root.closed=True`, followed by disposal at revision 4. The same sequence reproduces with both the default dispatcher and `post=posted.append`. Substituting the prior round’s action ingress in memory produces only disposal at revision 3.

At `extensions/magic_tabs.py:111–123`, native ingress puts activation directly on the guarded host queue. At `native_host.py:916–944`, `AppKitRoot.close()` marks the root closed and enters the teardown through `boundary.run()`. That method drains the queue before entering teardown, leaving the native strip and its workbench live when activation runs. An app observer can therefore act on a selection published after shutdown starts. The strip’s action and target are subsequently cleared, and bindings retire once. Explicit `Workbench.dispose()` has its own terminal guard and passed the analogous probe.

This is a shutdown edge of the same native selection ingress and a bounded extension correction. An in-memory shim posted ingress once through the existing configured dispatcher, then used `boundary.submit` for the actual action. This leaves the action outside the queue drained by an immediate close and preserves the reconciliation guard when dispatcher delivery occurs. The shim passed all six native AppKit scenarios and the shutdown probes under both dispatchers. Add the close regression with assertions for a sole disposal commit, cleared target and action, and one release per binding. This closes against the accepted design’s attachment invalidation contract at line 49, within the AppKit Inspector slice. It requires no change to the shared controller, Tk, or generic AppKit host.

## Prior finding closure

| Finding | Evidence |
| --- | --- |
| State P2-1 | Selection of a retained tab survived reorder and committed once. The departed-tab action had no effect. |
| State P2-2 | A rejected action during an aborted open left the snapshot, native highlight, and visible page on B. |
| State P2-3 | A queued A action stayed pending through C’s nested native unmount. After reconciliation, A became active, highlighted, and visible with exactly one selection commit. The placement and custom dispatcher cases also passed. |

A separate native probe replaced a workbench with one using the same local tab IDs. The old action was ignored, old bindings retired once, and the replacement remained independently selectable. Tk’s committed revision remains covered by the combined focused gate. The correction targets AppKit `main`, with release line and level unassigned.
