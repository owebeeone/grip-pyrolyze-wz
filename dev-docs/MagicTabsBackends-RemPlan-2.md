# Magic Tabs AppKit and Tk second review correction

The two reviewers independently reproduced a selection race when the adapter queued input outside the AppKit host's reconciliation guard. Code also reproduced the original lost action while the retiring strip was still physically attached. The first correction resolved the rejected-action highlight case. Tk had no blocker.

| Finding | Disposition | Closure test |
| --- | --- | --- |
| Code P2-1, prior queued selection | Keep the native target available until pending placement completes. Capture the immutable ID only while the strip is attached, then deliver against the live pane. | Use the old still-attached strip from a native placement callback. After the reorder, verify the clicked retained tab becomes active once, the native highlight and displayed page agree, and the detached strip's target is cleared. |
| Code P2-3, native handoff outside publication guard | Reuse the AppKit host's existing guarded queue and authored mount-engine registration for selection and strip cleanup. | Spin a nested native loop during placement and verify the selection stays put until the new strip is live. Withhold the host's supported custom dispatcher, then verify a single activation when it runs. |
| State P2-3, input lost during nested unmount | Use the same guarded action handoff for input captured ahead of native retirement. | Close the active tab, send a native action for a retained tab, and spin a nested loop from the closing tab's unmount handler. Verify one activation after the replacement strip mounts. |

The correction stays in the AppKit extension and focused fixture on `main`, with the release line and level unassigned. It uses the existing AppKit queue. The shared controller, Qt, Tk, and generic AppKit host remain references for this correction.

The placement and custom-dispatch regressions failed on `60b28d48c4d72ac994c66a371618ab42a0aa8091`. The placement, nested-unmount, and custom-dispatch regressions and the existing lifecycle cases passed on `df74648d66e9fab497662772307ecf7bd3f0e8cb`. [Code review](MagicTabsBackends-ReviewCode-2.md) · [State review](MagicTabsBackends-ReviewState-2.md)
