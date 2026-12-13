# Magic Tabs responsive state and native drop implementation — State-axis review

**Review object:** Production review round 4, the bounded AppKit supersession correction against the Magic Tabs redesign accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263`. [Controlling design](MagicTabsResponsiveAndDropRedesign.md) · [Acceptance checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

**Date:** 2026-12-13.

**Axis:** Responsive state ownership, binding lifetime, and native release authorization. Independent, adversarial, read-only, and peer-blind.

**Verdict: GO.** The retained State P2-1 is closed. All 12 independent default-Cocoa trials rejected the older release and allowed the newer gesture to commit once. Seven trials exercised the original failure order, where the newer workbench consumed the press before the older monitor received it. Prior State closures held. I found zero new findings and zero new architectural roots.

## 0. Evidence base

| Component | Prior revision | Reviewed revision |
| --- | --- | --- |
| Design and review records | `75af7c188e0f3c7114a33ef15618e24dd01bcb46` | `3412034068e57177a821c2716c739565ef2da881` |
| PyRolyze | `55ec96b415d4663fea6a4971e76e07fe78b28b74` | `55ec96b415d4663fea6a4971e76e07fe78b28b74` |
| AppKit | `7494da1578a9d193e7802710a16ad7d45323ecb7` | `162e02a167f4824a4bf20eabd40fd78a456aee8b` |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | `2f45600a1409ac72996dda79fc925efa2370d704` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- All six HEADs and clean porcelain statuses matched at both review boundaries. I compared each `prior..HEAD` range. `git diff --check` passed, and the controlling design text matches the accepted revision.
- I read the filed State finding and remediation plan before examining the AppKit delta. I inspected `src/pyrolyze_appkit/extensions/_tab_docking.py:135–209,403–510`, the mounted `cross-workbench-release` fixture at `tests/test_magic_tabs.py:130–198`, and the same-window, owned-child, geometry, and lifecycle controls in the mounted `native-docking` fixture. [Remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan-3.md) · [Originating State review](MagicTabsResponsiveAndDropImplementation-ReviewState-3.md)
- The three canonical AppKit cases and all **11 focused AppKit tests** passed with the pinned sources and interpreter, Transactional Mode, bytecode writes disabled, and `pytest -p no:cacheprovider -q --tb=short`. I reused round-3 evidence on the identical non-AppKit pins, comprising four canonical cases and **24 PyRolyze, 14 Tk, 15 Qt offscreen, and 20 Admin** focused tests.
- The independent replay used two mounted workbenches, native `NSEvent` dispatch, native paint acknowledgment, and the default Cocoa queue. Temporary tracing recorded which monitor saw the press and whether the old authorization remained pending. The tracing forwarded the production handler and its result. I also reran the prior mounted AppKit geometry, footprint, and authorization probes. Native cases ran sequentially.

## Problem, requirement provenance, and scope

The operator authorized the implementation after both design axes accepted a shared controller with independent committed and visible state, stable tab bindings, and a native release conditioned on the matching exposed cue. Redesign line 43 requires a newer press to revoke an earlier AppKit authorization. The original docking design permits independent workbenches under one root. On the preceding tuple, one session could consume the newer press before the other session’s monitor saw it, letting the older posted insertion advance its workbench’s revision.

The AppKit extension owns this authorization. The correction publishes a private press identity at monitor ingress, captures it in the gesture, and compares it during posted delivery alongside the one-shot local authorization. The default Cocoa replay exercised both monitor orders through the existing mounted workbenches and native queue. The earlier feasibility probe also established local revocation at consuming ingress as a viable alternative. The current patch stays within the AppKit extension and its fixture. No generic host, dispatcher, dependency, or infrastructure prerequisite was established.

Shared PyRolyze and Tk remain part of the combined implementation gate. Qt, Admin, generic hosts, GRIP, databases, and packaging are reference components for this correction. The recorded AppKit nested-root shutdown and Admin release dependency diagnostic retain their deferred disposition. [Original docking design](PyRolyzeExtensionsDockingDesign.md) · [AppKit shutdown disposition](MagicTabsBackends-ShutdownFinding.md)

## 2. Invariant analysis

### Remediation closure

| Originating finding or prior closure | Evidence on the reviewed tuple | Disposition |
| --- | --- | --- |
| Round-3 State P2-1, cross-workbench press supersession | In two nonoverlapping windows, I painted and queued an insertion in A, then pressed and dragged a tab in B before draining Cocoa. I ran six fresh processes in each direction. In seven trials only B handled the press, and A’s local authorization stayed present until its callback ran. A’s revision stayed at 2 and both snapshot identities were preserved. B’s cue survived the old callback, its release committed exactly once, and its binding was preserved. An extra button-up added zero revisions. The other five trials also passed when A saw the newer press first. | **Closed** |
| Same-window and owned-child supersession | The mounted fixture preserved the newer same-window cue when the older callback arrived. The owned non-key child received exactly one native press and the older release canceled. The source-unmount, same-widget registration replacement, queued Escape, and duplicate-delivery controls also passed. | **Retained** |
| Prior State P2-1, first-entry no-op selection | The retained controller gate preserves the committed and visible arrangement identities and emits zero notifications on reselect. A subsequent genuine selection emits one notification on each feed. | **Retained** |
| Prior State P2-2, AppKit exact geometry | A `−0.125` point pane movement canceled both before mouse-up and after authorization before Cocoa delivery, with equal rounded bounds and the pointer still on the registered strip. Exact right and bottom edge controls resolved and painted just inside, and rejected points at and beyond the boundaries. Crossing from strip to body after paint canceled. | **Retained** |
| Prior State P2-3, AppKit insertion footprint | A cover on the clipped stroke canceled before paint, after paint, and before delivery. A cover entirely in the former out-of-strip fringe allowed one insertion even under duplicate callback delivery. | **Retained** |
| Fractional empty-pane drawing | The focused mounted fixture kept the outline at the fractional native edge. Intersection with the required stroke canceled, and a cover confined to the former rounded fringe allowed a single queued move into the empty pane. The tree and binding survived. | **Retained** |

### Originating production acceptance

| Requirement or originating finding | Recheck |
| --- | --- |
| Delivery State P2-1 and P2-2, collapsed commands and emergency order | Retained `collapsed-open-and-detach` and `emergency-order` preserve unrelated placements and binding identity and recover saved order across wide, fitting narrow, and emergency extents. The same controller pin retains the first-entry and separate-feed controls. |
| Close selection and design Safety P2-4, inverse floating transition | Retained controller evidence covers close onto the active replacement, window close, explicit move, and explicit split across wide and narrow profiles, including stale host rejection and the emergency-to-fallback split. Current mounted AppKit lifecycle tests passed. |
| Safety P2-3, fractional pane-body and strip roles | Fresh `fractional-strip` and the exact-geometry controls above passed. The retained Qt and Tk tests cover integer resolution. |
| Delivery State P2-4 and Safety P2-5, AppKit stroke exposure | Fresh `covered-insertion` and the mounted owned-window controls canceled with the pointer still over the strip. The mounted suite exercised coverage before paint, after paint, and before queued delivery. A fresh uncovered release succeeded. |
| Safety P2-1, queued authorization | The consuming-monitor order, newer-gesture commit, same-window and owned-child cases, source loss, and duplicate delivery all passed on the new AppKit pin. |
| Delivery State P2-3 and Safety P2-2, Tk exposure and generation | The identical Tk pin retains the canonical divider case and mounted evidence for nine disjoint strokes, one-pixel corner and divider covers, full stack restoration, stale-generation rejection, and a clear single-commit split. |
| Empty-pane move and binding retirement | The new AppKit pin passed the empty-pane and managed-window controls. The retained Tk evidence covers an exposed empty-pane move and cancellation under stroke-only coverage. |

## 3. Risks and next action

Qualification covers macOS AppKit and Aqua Tk in Transactional Mode, with Qt tested offscreen. OS-driven key loss and separate capture loss remain unverified. The mounted AppKit notification and Escape paths revoked pending authorization. Partial native Aqua redraw was unobserved in the retained evidence. Other-process occlusion, other window systems, Direct Mode, and compositor timing remain outside this gate.

File this State GO and merge the verdicts against the exact tuple above. The bounded correction targets AppKit `main` for the Magic Tabs development checkpoint. Release line and level remain unassigned.
