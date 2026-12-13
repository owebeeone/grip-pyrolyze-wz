# Magic Tabs Responsive and Drop Implementation — CODE-AXIS REVIEW

**Review object:** Production review round 3, the second remediation of the Magic Tabs responsive and native drop implementation. The controlling design was accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263` and is byte-for-byte identical at the reviewed design HEAD. [Accepted design](MagicTabsResponsiveAndDropRedesign.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

**Baseline:** The six pinned worktrees below. I compared the `prior..HEAD` ranges and inspected the pinned sources.

**Date:** 2026-12-13

**Axis:** Architecture, interface contracts, native call paths, and compatibility. Independent, adversarial, read-only. The evidence was gathered independently of the parallel review.

**Verdict: NO-GO** — One P2 blocks acceptance. Both original round-2 counterexamples pass. A native press in a second mounted AppKit workbench still admits a stale release from the first workbench. I pre-commit to GO on a revision that resolves P2-1 as specified and passes the relevant focused regressions.

---

## 0. Evidence base

| Component | Reviewed HEAD | Prior |
| --- | --- | --- |
| Design | `75af7c188e0f3c7114a33ef15618e24dd01bcb46` | `5b4149da251c5f04380d116b5808328e418a8144` |
| PyRolyze | `55ec96b415d4663fea6a4971e76e07fe78b28b74` | Same |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | Same |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | Same |
| AppKit | `7494da1578a9d193e7802710a16ad7d45323ecb7` | `cecb8c283a488815b63ca1ff092adc6970f7d7ce` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | Same |

- Verified all six HEADs and empty Git porcelain status at entry and exit. All six ranges passed `git diff --check`. The AppKit delta changes `src/pyrolyze_appkit/extensions/_tab_docking.py` and `tests/test_magic_tabs.py`. The design delta files prior testimony and the remediation plan. [Prior Code review](MagicTabsResponsiveAndDropImplementation-ReviewCode-2.md) · [Remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan-2.md)
- Traced AppKit `_tab_docking.py:28–119,144–178,400–443,457–503` and `tests/test_magic_tabs.py:425–453,514–562,598–665`. Compared the result against the design handoff and production oracles. Checked the retained shared `DockDrag.resolve` and `DockDrag.release` paths and their Qt, Tk, and Admin consumers. [Accepted handoff](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff) · [Original docking design](PyRolyzeExtensionsDockingDesign.md) · [Design Consistency review](MagicTabsResponsiveAndDropRedesign-ReviewConsistency-2.md)
- Ran the seven acceptance cases in Transactional Mode. All passed. Ran the authorized pytest targets with cache and bytecode writes disabled and absolute pinned imports. Shared passed 24, AppKit passed 10, Aqua Tk passed 14, Qt passed 15 offscreen, and Admin passed 20 offscreen, including the live Inspector pilot. The offscreen targets used the published Admin interpreter. [Originating acceptance runner](probes/magic_tabs_redesign_acceptance.py)
- Supplemental read-only fixture probes sent native events through `NSApplication.sendEvent_`, delivered AppKit’s actual posted callback, and drove mounted Aqua Tk notebook events. The two-workbench AppKit probe used two `WorkbenchView` components under the same standard `WindowRoot`, with a separate mounted window and controller for each.

## Problem, requirement provenance, and scope

The user authorized production implementation after both design reviewers accepted the focused redesign. The delivery failures concerned responsive placement and selection, exact native target roles, and whether paint and exposure still authorized the user’s drop. This remediation corrects AppKit’s fractional empty-pane drawing and native press ingress. The AppKit Magic Tabs adapter and fixture are the only implementation changes. The shared controller, Tk, Qt, Admin, generic hosts, GRIP, database code, and packaging were reference components for this remediation. [Delivery brief](MagicTabsDeliveryReviewBrief.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

The accepted contract requires a new press to revoke the pending AppKit release. The remaining failure occurs between two ordinary Magic Tabs workbenches. The receiving adapter already sees the superseding press before it consumes the native event. That observed path is sufficient for a bounded correction inside AppKit Magic Tabs. It adds no generic-host prerequisite or independent verification requirement. The fix target is AppKit `main` at the current alpha development checkpoint. The Magic Tabs release line and level remain unassigned. [Accepted design, lines 43 and 76](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff)

## 1. Findings

### [P2-1] A press consumed by one AppKit workbench can leave another workbench’s release authorized

**Location and invariant.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:161–169,400–426,457–490`. Each adapter installs a local event monitor and clears its own pending gesture when its handler observes a left press. A monitor that accepts a press on its own strip returns `None` to Cocoa. The previous workbench’s queued callback checks only its own pending identity. The AppKit adapter owns the requirement that a newer press revoke the old release. [Accepted design, lines 43 and 76](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff)

**Reproduction and impact.** Mount two standard `WorkbenchView` windows with populated left and right strips. Choose positions so the second window leaves the first cue exposed. In window A, paint a valid left-to-right insertion, send mouse-up, and capture the actual posted delivery callback. Before invoking it, send a native mouse-down to the left strip in window B. B’s monitor receives and consumes the press and starts a real gesture. A’s monitor receives no press, A’s authorization stays pending, and both windows retain their key status. Delivering A’s callback advances A’s revision from 2 to 3 and moves its tab after the newer press. Reversing the two workbenches produced the same result.

**Correction and closure.** Make newer Magic Tabs press identity available to the existing pending-release check before any Magic Tabs monitor consumes that press. A private application-local press identity within the docking adapter can carry this information while retaining each drag’s one-shot token and its source, target, geometry, and exposure checks. Replay both window directions with unchanged key status. B must start its gesture and A’s prior callback must leave both arrangements and B’s current gesture intact. Retain the owned-child forwarding, same-window supersession, queued Escape, and unobstructed duplicate-delivery controls.

**Classification.** This is a retained AppKit authorization and supersession root with a newly reproduced cross-workbench manifestation. The bounded adapter correction fits the accepted architecture and preserves the existing public interfaces and GUI-thread commit boundary. This review identifies zero new architectural roots.

## 2. Invariant analysis

### Round-2 finding closure

| Prior finding | Independent mounted result | Disposition |
| --- | --- | --- |
| Code P2-1, empty-pane outline rounds away native geometry | The fill and required strokes now derive from the measured native empty pane. At x `341.625`, the original narrow inside cover canceled before paint, after paint, and after mouse-up with both arrangements preserved. At x `342.375`, the original outside-only cover allowed one move when introduced before mouse-up or during deferred delivery. I kept the far edge inside the overlay to isolate the original fringe from whole-cue clipping. Both successful controls preserved the tree and binding and committed once even when the callback was invoked twice. The checked-in left-pane controls also passed. | Closed |
| Code P2-2, newer press in a non-key owned child | The original press reached both the docking monitor and the child’s mouse-down handler. The old gesture or pending authorization cleared with key status unchanged. The posted release made no revision. Same-window supersession preserved the newer cue, and an unobstructed duplicate callback committed once. | Original counterexample closed. The broader supersession invariant remains open in this report’s P2-1. |

### Originating production acceptance

| Origin | Result on the reviewed tuple |
| --- | --- |
| Delivery Code P2-1, fractional strip role | The native fractional lower-boundary hit committed insertion. Crossing to the pane body after paint canceled. Integer and truly fractional right and bottom boundaries accepted just-inside points and rejected on-edge and outside points. |
| Delivery Code P2-3 and P2-12, responsive close selection and emergency order | Close remembered the selected replacement and a reselect added no commit. The emergency reorder survived wide and fitting narrow visits. Collapsed open and detach preserved unrelated placements. |
| Delivery Code P2-11, queued source detach | Unmount and native removal of the source strip after mouse-up canceled delivery. Queued Escape also canceled an otherwise valid drop. |
| Design Consistency P2-1 and P3-1, float return and profile initialization | The suite passed both window-close directions and stale-host rejection. An independent replay passed explicit float move, split, and emergency split with the original binding and one placement commit. First and repeat profile visits preserved the required orders and added zero commits. |
| Design Consistency P2-2 and P2-3, empty pane and queued authorization | AppKit and Tk passed the empty-pane move and outline-cover controls. The single-workbench AppKit authorization cases passed. The two-workbench press remains open in P2-1. |
| Design Consistency P2-4 and Delivery State P2-3, complete Tk cue | Divider and corner covers canceled with unchanged pointer ownership. A partial exposure and an obsolete callback failed to acknowledge the cue. Nine clear strokes acknowledged, the marker-excluding lookup restored the full native sibling order, and the clear split committed once. |
| Prior State geometry, insertion footprint, and owned-window exposure | A one-eighth-point target move canceled before mouse-up and again between queueing and delivery. The inside insertion stroke cover canceled before paint, after paint, and after queueing. The old fringe-only cover allowed a commit. The mounted non-key owned-window cover controls passed at all three stages. |

Retained Qt still uses the same shared resolver call and integer hit data. The offscreen Admin pilot retained the outer `TabEnv` descriptor and moved the same live Inspector through the pinned Qt and shared controller.

## 3. Risks and next action

The evidence covers macOS AppKit and Aqua Tk in Transactional Mode, and offscreen Qt and Admin. In the two-workbench reproduction, both windows were already non-key. A true resign-key transition, other-process occlusion, other Tk window systems, compositor timing, Direct Mode, and full-suite results remain unverified in this review.

Keep the pinned tuple unaccepted and return P2-1 to the lane owner for disposition under the review-loop budget.
