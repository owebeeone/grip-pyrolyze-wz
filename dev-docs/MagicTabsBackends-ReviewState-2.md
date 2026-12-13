# Magic Tabs AppKit and Tk — STATE-AXIS REVIEW

**Review object:** Round-two acceptance review of the combined AppKit and Tk Inspector workflow.  
**Baseline:** AppKit `60b28d48c4d72ac994c66a371618ab42a0aa8091` over `b965f154cefc1f74a656b374ebc800fbe3205b9f`. Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b` over `32c87d436536e325ffbf9c5a7fefdead659c05af`. Core `7ee3148645933e3196b89ff05d7f740f5330f370`. Qt `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`. Design `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Date:** 2026-12-13  
**Axis:** Native input ordering, presentation lifetime, and disposal. Independent, adversarial, read-only, and peer-blind. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One new AppKit P2 blocks the combined checkpoint. I pre-commit to GO on a revision that resolves P2-3 as specified.

## 0. Evidence base

- Verified the five exact revisions with `git rev-parse HEAD` and empty `git status --short` at entry and exit. Inspected the AppKit remediation diff, the prior State report and merged plan, the accepted interface and Qt checkpoint, and the pinned design’s “Workbench attachment” and “Tab binding interface” sections using `git show`.
- The prescribed cache-disabled AppKit suite passed 5 tests and the Tk suite passed 9. Native stdin probes verified imports against the reviewed AppKit clone and pinned core. The new failure reproduced on unmodified adapter code. Tracing and an in-memory scheduling shim confirmed the cause and feasibility of the correction.

## Problem, requirement provenance, and scope

The user authorized implementing and jointly reviewing the first Qt Inspector workflow in AppKit and Tk. The backend review brief and original native probes establish the need for AppKit’s authored-mount engine registration and Tk’s notebook parenting. Round two changes only the AppKit extension and its fixture. Core, Qt, GRIP, and Admin remain reference dependencies. The new blocker is in the AppKit extension’s action handoff. AppKit already has a guarded queue for this class of work, and the native probe passed when delivery used it.

## 1. Findings

### [P2-3] AppKit can drain queued input before the replacement strip mounts

`src/pyrolyze_appkit/extensions/magic_tabs.py:99–122` captures the correct ID but schedules delivery directly on `NSRunLoop`. A nested turn can run it during guarded native reconciliation, after the old strip unmounts and before the replacement registers. `_activate` sees no current strip and drops the action. This is a new architectural root in the action handoff. The adapter owns the contract in `PyRolyzeExtensionsDockingDesign.md:51` to handle captured input after reconciliation when its tab remains in the region.

Through Transactional `mount_root`, open A, B, and C in one pane. Queue `close(C)`, send A’s native action on the old strip, and call `root.show()` to drain pending publication. Let C’s ordinary content `on_unmount` run a nested `NSRunLoop` turn. The delivery ran while the host guard was active and the strip was absent. After draining, B was still active, highlighted, and visible, and there was no selection commit. With the nested turn removed, A became active and visible with one selection commit.

Keep capture at native delivery and serialize activation after reconciliation. An in-memory probe that deferred into the existing `MainThreadBoundary.submit` passed the counterexample. Add a native regression asserting no activation during C’s unmount and exactly one activation afterward, with A active, highlighted, and visible.

## 2. Invariant analysis

| Prior finding | Replacement reviewer’s rerun |
| --- | --- |
| State P2-1 | The original reorder counterexample passed. A click on B survived replacement and selected B once. The departed-page case also passed. The new nested-reconciliation failure is P2-3. |
| State P2-2 | The original rejected-open counterexample passed. The snapshot retained identity and the highlight and visible page remained on B. |

The focused suites passed early close, floating-host replacement, re-dock, and retirement after native unmount. A separate AppKit probe preserved native view identity across deactivation and reactivation. Closing with an action queued cleared the strip’s target and action, retired both bindings once, and prevented another commit. Tk’s committed bytes are unchanged and its focused frame and selection checks passed again.

## 3. Risks and next action

Correct AppKit’s handoff on `main`, with release line and level unassigned. Rerun the nested-unmount counterexample, both original closure cases, and the combined focused gates on the revised tuple.
