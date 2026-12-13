# Magic Tabs responsive state and native drop implementation — State-axis review

**Review object:** Production review round 3, second remediation, against the Magic Tabs redesign accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263`. [Controlling design](MagicTabsResponsiveAndDropRedesign.md) · [Acceptance checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

**Date:** 2026-12-13.

**Axis:** Responsive state ownership, binding lifetime, and native release authorization. Independent, adversarial, read-only, and peer-blind.

**Verdict: NO-GO.** One P2 blocks. A press consumed by a second mounted Magic Tabs workbench can leave the first workbench’s earlier release authorized. The fractional empty-pane correction and all three prior State closures passed. This is an incomplete correction of the existing AppKit supersession finding, with zero new architectural roots.

## 0. Evidence base

| Component | Prior revision | Reviewed revision |
| --- | --- | --- |
| Design and review records | `5b4149da251c5f04380d116b5808328e418a8144` | `75af7c188e0f3c7114a33ef15618e24dd01bcb46` |
| PyRolyze | `55ec96b415d4663fea6a4971e76e07fe78b28b74` | `55ec96b415d4663fea6a4971e76e07fe78b28b74` |
| AppKit | `cecb8c283a488815b63ca1ff092adc6970f7d7ce` | `7494da1578a9d193e7802710a16ad7d45323ecb7` |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | `2f45600a1409ac72996dda79fc925efa2370d704` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- HEAD and clean porcelain status matched for all six checkouts at both review boundaries. I compared every `prior..HEAD` range. `git diff --check` passed, and the controlling design text matches its accepted revision.
- I read the second remediation plan and filed State re-review before examining the AppKit delta. Inspection covered `src/pyrolyze_appkit/extensions/_tab_docking.py:28–119` for stroke geometry, `152–205` for monitor lifetime, and `400–503` for ingress and posted release. I read the mounted `native-docking` fixture and checked the retained controller and adapter evidence against the design Safety closure table. [Second remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan-2.md) · [Prior State review](MagicTabsResponsiveAndDropImplementation-ReviewState-2.md) · [Design Safety re-review](MagicTabsResponsiveAndDropRedesign-ReviewSafety-2.md)
- All seven cases in `magic_tabs_redesign_acceptance.py` passed. Focused `pytest -p no:cacheprovider -q --tb=short` runs passed **24 PyRolyze, 10 AppKit, 14 Tk, 15 Qt offscreen, and 20 Admin** tests. Runs used Transactional Mode, disabled bytecode writes, and absolute pinned source paths. Native desktop cases ran sequentially.
- Supplemental in-memory probes exercised mounted AppKit workbenches with real `NSEvent` dispatch, draw acknowledgment, and posted delivery. The two-workbench reproduction ran with the default Cocoa dispatcher and with the existing public `mount_root(..., post=...)` route. The feasibility control described below altered ingress in memory only. Supplemental Aqua Tk probes exercised actual widget stacking, exposure, and release.

## Problem, requirement provenance, and scope

The operator authorized implementation after the separate redesign received two GO verdicts. The requested behavior includes preservation of responsive placements and bindings and a one-shot native release conditioned on the same exposed proposal. The current remediation addresses fractional empty-pane cues and revocation of an earlier AppKit gesture when a newer press occurs.

The AppKit extension owns both obligations under redesign lines 35–45. The original docking design explicitly permits independent workbenches under one root. That supported composition exposed P2-1. The mounted native fixture proves that the existing Cocoa overlay, local event routing, and posted callback can exercise the scenario. The in-memory feasibility control shows that revocation at the consuming adapter’s ingress can enforce the invariant. Generic host or dispatcher changes, guarantees about unrelated consumers of Cocoa events, and external infrastructure are outside the required correction.

The reviewed delta is confined to the AppKit Magic Tabs adapter, its mounted fixture, and review records. Shared PyRolyze and Tk remain in the combined implementation gate. Qt, Admin, generic hosts, GRIP, databases, and packaging are reference components. The recorded AppKit nested-root shutdown and Admin release dependency diagnostic remain deferred. [Original docking design](PyRolyzeExtensionsDockingDesign.md) · [AppKit shutdown disposition](MagicTabsBackends-ShutdownFinding.md)

## 1. Findings

### [P2-1] A second Magic Tabs monitor can consume a newer press before the older release is revoked

**Location and invariant.** `src/pyrolyze_appkit/extensions/_tab_docking.py:161–175,400–426,457–490`. Each mounted session installs a local monitor. It returns `None` when handling a press on its own tab strip. The new foreign-window branch revokes a pending release only when that session’s monitor receives the event. Redesign line 43 requires a new press to revoke the pending authorization. AppKit Magic Tabs owns ingress and cancellation for its mounted sessions.

**Reproduction and impact.** Mount two `WorkbenchView` instances under one `WindowRoot`, each with two populated panes. Place their windows side by side so neither overlaps the other’s cue. Both fixture windows reported non-key. In A, dispatch a left-to-right drag through `NSApplication.sendEvent_`, paint the insertion, and dispatch mouse-up. Confirm A still has a pending release at revision 2. Before draining, dispatch a new left mouse-down to B’s registered tab strip. B creates its new press. When B’s monitor consumes the event first, A receives no call, retains its authorization, and its posted callback advances A to revision 3. The stale insertion therefore applies after the user has started the next gesture.

The failure occurred in **5 of 8 fresh-process trials with the default Cocoa dispatcher**, across both directions between the windows. In every failing trial B alone handled the press. In all three passing trials A saw the press first, canceled, and forwarded the event to B. The supported configurable poster reproduced the same discriminator in a separate run, with **2 of 8** failures. The existing owned-child regression passed because that child’s ordinary press reaches the old session and is forwarded to the child.

**Required correction and closure.** Revoke older Magic Tabs authorizations when an AppKit Magic Tabs session accepts a newer press, before its monitor consumes the event. Preserve normal forwarding and the new session’s gesture. A feasibility probe invoked the existing `cancel()` on the other mounted session before the consuming handler returned. In four trials the older authorization was still live at that entry point. All four canceled the old release, and the new gesture committed once. Add a mounted regression that exercises the consuming session receiving the press first and asserts zero old revisions, an intact newer gesture, and one valid new commit. Keep the ordinary owned-child control. This is the remaining case of the round-2 supersession finding and fits within the existing AppKit adapter boundary.

## 2. Invariant analysis

### Remediation closure

| Finding or retained invariant | State replay | Disposition |
| --- | --- | --- |
| Round-2 exact empty-pane drawing | Used a cover intersecting only the native fractional outline. The pointer kept hitting the registered empty pane. The cover blocked acknowledgment or release before paint, after paint, and after mouse-up before Cocoa delivery. A cover intersecting only the former rounded fringe allowed one queued move with the tree and binding preserved. | **Closed** |
| Round-2 supersession by a press in another window | The owned non-key child received its press and the earlier drop canceled. A press consumed by a second mounted Magic Tabs session reproduced the stale commit. | **Open, P2-1** |
| Prior State P2-1, first-entry no-op selection | The focused regression preserved committed and presentation identities and emitted zero notifications on reselect. Genuine selection emitted one notification on each feed. | **Closed** |
| Prior State P2-2, exact AppKit target geometry | A `−0.125` point movement with equal rounded bounds and unchanged strip ownership canceled both at mouse-up and after authorization before actual posted delivery. The inside, on, and outside controls resolved exact right and bottom edges as expected. | **Closed** |
| Prior State P2-3, insertion stroke clipping | A cover on the clipped stroke canceled at all three phases. A cover wholly in the former out-of-strip fringe allowed one insertion even under duplicate callback delivery. | **Closed** |

### Originating production acceptance

| Originating finding or oracle | Evidence on the reviewed tuple |
| --- | --- |
| Delivery State P2-1 and P2-2; first named-profile entry | `collapsed-open-and-detach` preserved unrelated wide placements and the detached binding. `emergency-order` recovered the reordered emergency view after visits to the wide and fitting narrow profiles. The focused first-entry test passed on the same controller revision. |
| Close selection and Safety P2-4, inverse floating transition | `close-remembers-selection` and the focused controller suite passed. The retained controller revision also carries the prior independent window-close, explicit move and split matrix in both resize directions, stale close rejection, and the emergency-to-fallback float split. |
| Safety P2-3, fractional pane-body and strip roles | `fractional-strip` committed insertion and the mounted role-crossing replay canceled after paint. Right and bottom fractional boundary checks passed. The focused AppKit, Tk, and Qt tests exercised integer controls. |
| Delivery State P2-4 and Safety P2-5, AppKit exposure | `covered-insertion` passed. The mounted fixture rejected a stroke-only cover from an owned non-key window at all three stages and accepted a fresh gesture after removal. The new fractional empty-pane controls passed independently. |
| Safety P2-1, queued authorization | The actual source unmount, same-widget target registration replacement, same-workbench fresh press, queued Escape, key-resignation notification, and duplicate delivery controls passed. Revocation remains sensitive to monitor order across mounted Magic Tabs sessions, as described in P2-1. |
| Delivery State P2-3 and Safety P2-2, Tk complete split and generation | `covered-divider` and independent one-pixel corner and divider covers canceled before and after acknowledgment. A clear nine-stroke split restored the complete interleaved sibling stack, ignored stale callbacks after marker replacement, and committed once. |
| Empty-pane move and binding retirement | Mounted AppKit and Tk accepted a valid empty-pane move without a split. The focused suites passed the binding lifetime and managed-window tests, including retirement after the last native consumer. |

## 3. Risks and next action

Qualification covers AppKit and Aqua Tk on macOS in Transactional Mode and the retained Qt tests offscreen. OS-driven key loss, separate native capture loss, other-process occlusion, partial Aqua redraw, Direct Mode, other window systems, and compositor timing remain outside the verified evidence. The AppKit key-resignation notification path was exercised with a posted notification. The current Tk code replaces marker frames on proposal changes, and the generation probe exercised that replacement.

File this NO-GO and apply the bounded review decision to P2-1. The affected target is AppKit `main` for the Magic Tabs development checkpoint. Release line and level remain unassigned.
