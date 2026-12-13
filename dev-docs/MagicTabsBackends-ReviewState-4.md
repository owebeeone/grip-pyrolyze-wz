# Magic Tabs AppKit and Tk — State review, round 4

**NO-GO.** The immediate-close regression cases pass. P2-4 remains open when an ordinary AppKit control handler runs a nested Cocoa loop during shutdown.

## P2-4 — Shutdown can still publish a tab selection

I reproduced this through the Transactional AppKit host with the default dispatcher and native target-action delivery.

1. Open tabs A and B, with B active. Give B’s Inspector button an ordinary `on_click` handler that pumps a nested Cocoa turn.
2. Send the button action, then send the tab strip’s action for A. Both are pending. Call `root.close()` before dispatcher delivery.
3. The button handler runs with `root.closed=True` and the host guard active. Its Cocoa turn admits A’s action to the guarded queue. The outer drain then commits A before workbench teardown.

A subscriber observed `(revision=3, active=A, root.closed=True)`, then disposal at revision 4. The native target and action cleared, and both bindings released exactly once. The extra selection commit is visible to application observers during shutdown.

`AppKitRoot.close()` sets its closed flag before entering `boundary.run(teardown)`. That call pre-drains the guarded queue while admission is still open. The extension’s deferred ingress has access to the guard, whose close flag is set later. Normal reconciliation and shutdown pre-drain can therefore present the same guard state to the extension. This is a host lifecycle boundary problem. A further scheduling hop alone cannot guarantee the attachment invalidation required by the accepted design at line 49. Closure needs native input admission to observe the root’s closing state and a regression covering the nested handler above. [Adapter ingress](src/pyrolyze_appkit/extensions/magic_tabs.py#L112) · [Root close](src/pyrolyze_appkit/native_host.py#L916) · [Guard pre-drain](src/pyrolyze_appkit/_contracts.py#L111)

## Verified behavior

- **P2-1, P2-2, and P2-3 remain closed.** The native fixtures passed retained and departed strip input, busy selection rejection, action delivery during placement, and nested native unmount.
- **The simpler P2-4 cases pass.** Closing before dispatcher delivery drops the pending selection with both dispatchers. Delivering one custom dispatcher tick before close commits the selection while the root is live.
- **Focused suites passed 9 AppKit and 9 Tk tests.** Both backends and all three reference checkouts matched their pins with clean working trees at entry and exit.

Reviewed AppKit `39a6f69989580f511ee7265393dbd1cf93eabf25`, Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b`, core `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt6 `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`, and design `530d5e1dfc609c4b490f7f236510a88f960e3f32`. The blocker affects the authorized Transactional Inspector workflow. The underlying change would target AppKit `main`, with release line and level unassigned.
