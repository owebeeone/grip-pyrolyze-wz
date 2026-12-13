# Magic Tabs Responsive and Drop Implementation — CODE-AXIS REVIEW

**Review object:** Production review round 4, the bounded AppKit correction for cross-workbench gesture supersession. The controlling design was accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263` and is byte-for-byte identical at the reviewed design HEAD. [Accepted design](MagicTabsResponsiveAndDropRedesign.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

**Baseline:** The six pinned worktrees below. I compared each `prior..HEAD` range and inspected the pinned sources.

**Date:** 2026-12-13

**Axis:** Architecture, interface contracts, native call paths, and compatibility. Independent, adversarial, read-only.

**Verdict: GO** — Prior Code P2-1 is closed. Both native window directions preserved the old arrangements and let the newer gesture commit exactly once. The receiving monitor consumed the press before the older monitor saw it in one direction. Zero open findings and zero new architectural roots.

---

## 0. Evidence base

| Component | Reviewed HEAD | Prior |
| --- | --- | --- |
| Design | `3412034068e57177a821c2716c739565ef2da881` | `75af7c188e0f3c7114a33ef15618e24dd01bcb46` |
| PyRolyze | `55ec96b415d4663fea6a4971e76e07fe78b28b74` | Same |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | Same |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | Same |
| AppKit | `162e02a167f4824a4bf20eabd40fd78a456aee8b` | `7494da1578a9d193e7802710a16ad7d45323ecb7` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | Same |

- Verified all six HEADs and empty Git porcelain status at entry and exit. All six ranges passed `git diff --check`. The sole member delta changes AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py` and `tests/test_magic_tabs.py`. The design delta records the prior reviews and remediation plan. [Prior Code review](MagicTabsResponsiveAndDropImplementation-ReviewCode-3.md) · [Remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan-3.md)
- Traced AppKit `_tab_docking.py:135–178,403–503` from the local NSEvent monitor through the active gesture and the queued commit. Read the two-workbench fixture at `tests/test_magic_tabs.py:69–73,130–198` and the same-window and owned-child controls at `:602–637`. [Accepted native handoff](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff) · [Original docking design](PyRolyzeExtensionsDockingDesign.md#native-release-handoff)
- Ran AppKit `tests/test_magic_tabs.py` and `tests/test_managed_windows.py` in Transactional Mode with absolute pinned imports, bytecode disabled, and `-p no:cacheprovider`. All 11 passed. The three originating AppKit acceptance cases also passed. Per the bounded review scope, I reused round-3 results on the identical Shared, Tk, Qt, and Admin pins. Those focused suites passed 24, 14, 15, and 20 respectively. [Originating acceptance runner](probes/magic_tabs_redesign_acceptance.py) · [Retained qualification](MagicTabsResponsiveAndDropImplementation-ReviewCode-3.md)
- Independently mounted two `WorkbenchView` components under a standard `WindowRoot`. The probe sent NSEvents through `NSApplication.sendEvent_`, recorded which monitored handlers ran, and captured and replayed the actual posted callbacks. The instrumentation preserved the native handler results and order.

## Problem, requirement provenance, and scope

The user authorized production implementation after both design reviewers accepted the responsive and native drop redesign. The accepted native handoff requires a new press to revoke AppKit’s pending release and requires an obsolete callback to preserve any newer gesture and cue. In the prior reproduction, a second mounted workbench consumed the press before the first workbench’s monitor saw it. The older workbench then committed a stale drop. [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md) · [Accepted design, lines 43 and 76](MagicTabsResponsiveAndDropRedesign.md#native-drop-handoff) · [Prior reproduction](MagicTabsResponsiveAndDropImplementation-ReviewCode-3.md)

The correction stays within the authorized AppKit Magic Tabs adapter and mounted fixture. The existing receiving monitor supplies the new press before consuming the event, and the existing GUI-thread commit checks that press alongside its one-shot authorization, geometry, attachments, and exposure. The mounted replays establish that the existing ingress and delivery routes suffice. The shared controller, Tk, Qt, Admin, generic hosts, GRIP, database, and packaging remain references for this remediation. The fix targets AppKit `main` at the current alpha development checkpoint. The Magic Tabs release line and level remain unassigned. [Remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan-3.md)

## 2. Invariant analysis

### Prior Code P2-1 closure

| Native trial | Monitor behavior | Older and newer gesture results |
| --- | --- | --- |
| A posts, then B presses | A received and forwarded the mouse-down. B consumed it and started its gesture. | Invoking A’s actual callback twice preserved both committed and presentation identities and emitted zero commit notifications. B kept the exact press and painted cue. Invoking B’s callback twice committed exactly once and moved its tab before the resident with the original binding. |
| B posts, then A presses | A consumed the mouse-down first. B’s handler received no press. B’s old authorization was still installed, its old cue geometry was still exposed, and both windows’ key states stayed constant. | Invoking B’s actual callback twice preserved both committed and presentation identities and emitted zero commit notifications. A kept the exact press and painted cue. Invoking A’s callback twice committed exactly once, with the intended insertion order and original binding. |

The consuming-first trial isolates the correction. The old callback reached the existing one-shot gate with its old authorization still present and then failed the shared press-identity check. There was no intervening focus change or cue occlusion. The newer press received the current identity before its monitor consumed the event. This closes the retained supersession root within the existing adapter and transaction boundaries.

### Originating production acceptance

| Origin | Disposition on the reviewed tuple |
| --- | --- |
| Delivery Code P2-1, fractional strip and pane hits | The native fractional strip case passed on this AppKit pin. Additional replay passed right and bottom integer and fractional edge controls, and canceled at mouse-up and deferred delivery after a subpoint target move. The strip-to-body crossing after paint passed in round 3. |
| Delivery Code P2-3 and P2-12, responsive close selection and emergency order | Retained from the identical Shared pin. Close remembered the selected replacement without a redundant reselect commit, and emergency order survived the fitting and wide visits. |
| Delivery Code P2-11, queued source detach | The original native detach-after-mouse-up probe passed on this AppKit pin. |
| Design Consistency P2-1 and P3-1, floating return and profile order | Retained from the identical Shared pin. Both float-close directions, explicit move and split, emergency split, stale-host rejection, and first and repeat profile order passed in round 3. |
| Design Consistency P2-2 and P2-3, empty pane and queued authorization | The AppKit focused suite passed the fractional receiving-outline cases. Independent same-window and owned non-key child controls also passed. The child received its mouse-down, the old release canceled before and after queueing, and the newer same-window cue survived stale delivery. Both cross-workbench directions passed this round. Tk empty-pane evidence is retained on the identical Tk pin. |
| Design Consistency P2-4 and Delivery State P2-3, Tk exposure and stack restoration | Retained from the identical Tk pin. Corner and divider covers canceled, partial and obsolete acknowledgments failed, all nine clear strokes acknowledged, and native lookup restored the complete sibling order. |
| Prior State AppKit exposure controls | The original covered insertion and focused non-key owned-window controls passed. Independent replay passed the clipped stroke and outside-only fringe controls and both fractional target-motion stages. |

The retained Qt resolver and Admin Inspector run against identical source pins. The change is private to AppKit docking and introduces no shared-interface or architectural change.

## 3. Risks and next action

This evidence covers macOS Transactional Mode, AppKit same-process windows, Aqua Tk, and offscreen Qt and Admin. Both windows were non-key during the independent cross-workbench replay. A true resign-key transition, other-process occlusion, other Tk window systems, compositor timing, Direct Mode, and full-suite results remain outside the evidence gathered here.

Use this GO in the combined verdict for the exact pinned tuple.
