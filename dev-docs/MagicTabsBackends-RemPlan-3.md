# Magic Tabs AppKit and Tk shutdown correction

The State reviewer reproduced a queued native click committing during `AppKitRoot.close()`. The root sets its closed flag before the host drains its existing work queue, so queued selection could run before workbench teardown invalidated the binding. The State reviewer verified that dispatching ingress through the existing host scheduler closes this race within the adapter. This is a bounded correction to the native input path already reviewed in rounds two and three.

| Finding | Disposition | Closure test |
| --- | --- | --- |
| State P2-4, selection during root close | Schedule input ingress on the existing AppKit host dispatcher before admitting it to the guard's queue. Once the dispatcher delivers ingress, queue and drain within the same call so a second dispatcher tick cannot reopen the shutdown gap. | Click the native strip and close the root before delivery using both the default and custom dispatchers. Observe no selection commit during close, one release per binding, and no remaining target or action. On a custom dispatcher, also close after delivering one tick and verify any selection was committed while the root was live. |

The change stays in the AppKit extension and focused fixture on `main`, with the release line and level unassigned. The generic AppKit host, shared controller, Qt, and Tk remain references. Rerun earlier native races against the final combined tuple.

The shutdown regression recorded a selection after closure began on `df74648d66e9fab497662772307ecf7bd3f0e8cb`. The new regression and earlier focused cases passed on `39a6f69989580f511ee7265393dbd1cf93eabf25`. [Code review](MagicTabsBackends-ReviewCode-3.md) · [State review](MagicTabsBackends-ReviewState-3.md)
