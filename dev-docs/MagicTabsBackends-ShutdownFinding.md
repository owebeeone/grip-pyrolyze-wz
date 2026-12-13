# AppKit root shutdown and queued Magic Tabs input

**P2-4 is open and deferred.** The user accepted this known issue for the combined AppKit and Tk checkpoint because it requires a close request to coincide with a queued tab selection and an older callback that runs a nested Cocoa loop. The reviewed AppKit revision is `39a6f69989580f511ee7265393dbd1cf93eabf25`. [Checkpoint decision](MagicTabsBackendsReviewBrief.md#review-outcome)

Both final-round reviewers reproduced an AppKit selection commit after `AppKitRoot.close()` had set `closed=True`. The case requires a pending native control callback that runs a nested Cocoa loop. An ordinary Inspector button handler reproduced it without replacing the host or its dispatcher.

1. Open tabs A and B and leave B active. Give B's native button a handler that pumps a Cocoa turn.
2. Send the button's target-action and then select A through the segmented control's target-action. Call `root.close()` before the dispatcher delivers them.
3. Observe the workbench snapshots. The reviewed AppKit commit publishes A while the root is closing and then publishes disposal. Both bindings still retire once.

The AppKit root currently calls `boundary.run()` when entering teardown. Its pre-drain runs the older button handler before invalidation. The nested loop admits the new tab action to the same open queue. The extension can see the host's queue state, and the root's earlier close flag is unavailable through that route. Another dispatcher hop leaves that ordering open.

An in-memory feasibility probe entered the existing guarded operation directly, retired the root, and closed host admission before the guard could drain. The exact native sequence then published only disposal, cleared the strip target and action, and released each binding once. Entering the guard without closing admission still allowed an inactive native handler to reach the drain. These probes changed no repository files.

The extra selection can reach application observers after shutdown begins. This was the sole blocker in both final-round reports. A future fix would have the AppKit root stop admitting native input when close starts and verify the nested native handler against ordinary shutdown, deferred shutdown during a flush, and normal reconciliation. Target AppKit `main`, with release line and level unassigned. [Code re-review](MagicTabsBackends-ReviewCode-4.md) · [State re-review](MagicTabsBackends-ReviewState-4.md)
