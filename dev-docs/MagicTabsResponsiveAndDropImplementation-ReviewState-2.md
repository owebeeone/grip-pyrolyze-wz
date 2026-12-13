# Magic Tabs responsive state and native drop implementation — State-axis review

**Review object:** Production remediation round 2 for the Magic Tabs redesign accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263`. The controlling design is [MagicTabsResponsiveAndDropRedesign.md](MagicTabsResponsiveAndDropRedesign.md) and its [acceptance checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md).

**Date:** 2026-12-13.

**Axis:** Responsive state ownership, snapshot publication, binding lifetime, and native release authorization. Independent, adversarial, read-only, and peer-blind.

**Verdict: GO.** All three originating State P2 findings are closed on the reviewed tuple. The seven canonical acceptance cases and 83 focused tests passed. I found zero new findings and zero new architectural roots.

## 0. Evidence base

| Component | Prior revision | Reviewed revision |
| --- | --- | --- |
| Design and review records | `9f6e99752f057a89a17f7b3e32849dc42e52365c` | `5b4149da251c5f04380d116b5808328e418a8144` |
| PyRolyze | `97cb2ff195997623e6bbdcdcb52ae4cfebb5c267` | `55ec96b415d4663fea6a4971e76e07fe78b28b74` |
| AppKit | `ce72ebe8f7860e39b14cf1792daaa1d042438d46` | `cecb8c283a488815b63ca1ff092adc6970f7d7ce` |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | `2f45600a1409ac72996dda79fc925efa2370d704` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- All six `git rev-parse HEAD` results and clean porcelain statuses matched at the start and end. I compared each `prior..HEAD` range and verified that the controlling design text matches the accepted design revision. `git diff --check` passed for the member ranges. The design range flagged one Markdown hard break in the verbatim prior Code report.
- I read the originating State report and merged remediation plan before inspecting the code diff. I checked the implementation against the original docking design’s workbench, binding, responsive, and native handoff sections, the delivery round-3 findings, and both design Safety reports. [Originating State report](MagicTabsResponsiveAndDropImplementation-ReviewState.md) · [Remediation plan](MagicTabsResponsiveAndDropImplementation-RemPlan.md) · [Original docking design](PyRolyzeExtensionsDockingDesign.md) · [Design Safety re-review](MagicTabsResponsiveAndDropRedesign-ReviewSafety-2.md)
- Source inspection covered PyRolyze `magic_tabs/_responsive.py:29–208`, `_workbench.py:184–509`, `_layout.py:48–88`, and `drag.py:46–141`; AppKit `extensions/_tab_docking.py:28–102,135–215,288–469`; Tk `extensions/_tab_docking.py:71–113,143–343`; and the retained Qt resolver and Admin Inspector mount path. I read the mounted fixtures and the controller tests for profile entry, stale close, pending extent, observer delivery, and binding retirement.
- `magic_tabs_redesign_acceptance.py` passed all seven cases across `core`, `appkit`, and `tk`. Focused `pytest -p no:cacheprovider -q --tb=short` runs passed **24 PyRolyze, 10 AppKit, 14 Tk, 15 Qt offscreen, and 20 Admin** tests with Transactional Mode, bytecode writes disabled, and absolute pinned source paths. The initial Qt interpreter lookup found no member-local virtual environment. A workspace-root interpreter attempt failed in lifecycle dependency initialization. The completed Qt run used the published PyRolyze test interpreter with the pinned Qt and PyRolyze sources. Admin used its published interpreter.
- The additional probes ran in memory against the pinned controller and mounted fixtures. AppKit probes used `NSEvent` dispatch, actual draw acknowledgment, and the production posted delivery. Duplicate delivery replayed the captured production callback. Aqua Tk probes used native widget events, stacking, and `<Expose>` delivery. Native cases ran sequentially.

## Problem, requirement provenance, and scope

The operator authorized replacement implementation after the separate redesign received two GO verdicts. The prior delivery had reproduced four State failures involving collapsed open and detach, lost emergency order, and releases over covered cues. The accepted design requires independent committed and visible arrangements, stable logical tab bindings, profile-local placement edits, and a native release that advances state once after the matching exposed cue has painted.

The controller owns tab records, profile selections, floating hosts, and publication. AppKit and Tk own native attachment identity, hit and paint evidence, and release authorization. The round-2 changes use existing entry points: serialized controller commands, the Cocoa overlay and posted boundary, and the already qualified Aqua marker paths. The mounted controls demonstrate those routes can apply a valid release and cancel stale or covered ones. No dependency or infrastructure prerequisite was established. The alternative of wider host or dispatcher changes is unnecessary for the reproduced failures.

The authorized implementation covers shared Magic Tabs, the AppKit and Tk extension adapters and fixtures, and supporting review evidence. The round-2 production diff is confined to shared Magic Tabs and AppKit. Tk remains part of the combined regression gate. Qt, the Admin Inspector, generic native hosts, GRIP, databases, packaging, and other release qualification are reference components. The recorded AppKit nested-root shutdown and Admin release dependency diagnostic remain deferred. [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md) · [AppKit shutdown disposition](MagicTabsBackends-ShutdownFinding.md)

## 2. Invariant analysis

### Originating State findings

| Round-1 finding | Independent replay and evidence | Disposition |
| --- | --- | --- |
| **P2-1 — Selecting an already-active tab after first profile entry publishes a new revision** | Opened A and B in `left`, entered narrow at `390 × 300`, and selected the already-active tab from `single`. The focused regression and independent feed replay returned `Unchanged`, preserved both arrangement identities, and delivered zero notifications. A genuine selection delivered one notification to each feed in the focused regression. Close onto a replacement and subsequent activation in another wide pane retained the remembered selection. First-entry seeding records the active ID in the new profile’s pane. | **Closed** |
| **P2-2 — AppKit rounds away original target geometry** | Painted a left-to-right insertion and moved the registered target pane by `−0.125` points, with the rounded bounds and pointer’s strip hit unchanged. Placement canceled both when the pane moved before mouse-up and when it moved after a valid mouse-up but before the actual Cocoa-posted callback. In separate mounted controls, right and bottom targets `0.125` points inside actual fractional boundaries resolved and painted the correct edge. Exact-boundary and exterior points produced no cue. With native layout settled, each unchanged inside cue committed its indicated split once and preserved the binding. Exact pane, strip, and slot geometry now participate in the proposal comparison. | **Closed** |
| **P2-3 — AppKit requires insertion pixels outside the registered strip** | The clipped line began at the native strip edge. A cover wholly in the former fringe intersected the old footprint and left the current pointer on the registered strip. The insertion committed once, including when the posted callback was delivered twice. A cover touching the clipped stroke canceled before paint, after paint, and after mouse-up before delivery with the target strip still hit. Draw, acknowledgment, and release exposure use the same clipped footprint. | **Closed** |

### Originating production acceptance

| Originating requirement or finding | Recheck on the reviewed production tuple |
| --- | --- |
| Delivery State P2-1, collapsed open and detach | `collapsed-open-and-detach` ran each command on a fresh workbench. Each published one revision, preserved unrelated wide placements, and restored the wide projection on resize without a commit. The detached tab kept its binding. |
| Delivery State P2-2, emergency order; first named-profile entry | `emergency-order` drove a reorder through `DockDrag`, visited wide and fitting narrow layouts, and returned to the emergency extent with the edited order, split, and bindings intact. An independent named-profile replay seeded the first narrow order from the reordered wide arrangement and recovered the later edited narrow order across both resize directions. |
| Delivery Code P2-3, close onto a replacement | `close-remembers-selection` selected B by closing E, reselected B without a commit, selected A, and expanded with B still selected in the appropriate wide pane. |
| Delivery Code P2-1 and Safety P2-3, native fractional hit and role | `fractional-strip` committed insertion through the exact strip hit. Crossing from that strip role to body after acknowledgment canceled. The exact-geometry closure above exercised both fractional trailing edges and valid releases. The focused AppKit and retained Tk and Qt gates exercised integer geometry. |
| Delivery Code P2-11 and Safety P2-1, AppKit queued authorization | `queued-source-detach` unmounted the actual source before posted delivery and preserved the revision. A new press with its own live cue, same-widget target registration replacement, queued Escape, and a posted key-resignation notification each revoked the old release. The stale callback left the newer cue alone. The clear control used the attached, unhidden overlay after its cue was cleared and committed once under duplicate delivery. |
| Delivery State P2-4 and Safety P2-5, AppKit stroke exposure | `covered-insertion` canceled under a stroke-only cover introduced after mouse-up. The mounted suite canceled for a non-key owned window introduced before paint, after paint, and before queued delivery, while the pointer kept hitting the strip. Removing the window allowed a fresh insertion. The fringe replay above established the corresponding clipped-footprint control. |
| Delivery State P2-3 and Safety P2-2, Tk split exposure and generation | `covered-divider` passed. Independent mounted gestures canceled for one-pixel corner and divider covers both before and after acknowledgment, with the pointer still over the destination notebook. A clear split exposed nine disjoint strokes, preserved the complete interleaved sibling order during marker-excluding lookup, and committed once. Proposal replacement destroyed the old marker frames. Stale callbacks neither acknowledged a new proposal nor cleared its acknowledgment. |
| Safety P2-4, inverse floating transition; explicit float placement | I replayed window close, move, and split across both wide-to-narrow and narrow-to-wide transitions. Each consumed the exact current host, made one commit, kept the binding, and rejected a former host after re-detach. Window close used independent home or fallback placement and preserved the committed profile. Explicit move and split used the edited profile’s destination and preserved the former home pane’s selection in the focused regression. A float split from the emergency view also persisted in the fitting narrow fallback while the wide and emergency orders recovered independently. |
| Empty-pane move in AppKit and Tk | Each mounted adapter showed a receiving outline and moved the tab into the empty pane without a split. Stroke-only covers canceled the move. The binding survived the valid transition. |

The controller drains pending extent changes after the serialized command boundary and materializes both arrangements before notifying observers. The focused gates exercised a rejected bind followed by a queued extent, disposal during delivery, continued notification after an observer exception, and retirement after the last native consumer. The reviewed range changes no persistent storage or recovery format.

## 3. Risks and next action

The native qualification covers macOS AppKit and Aqua Tk in Transactional Mode, and the retained Qt gate ran offscreen. The AppKit fixture could not make its window key, so OS-driven key loss and separate native capture loss remain unverified. The adapter’s notification path and queued Escape both revoked authorization in the mounted fixture. The Aqua cover-removal trace delivered full-frame `<Expose>` events and recovered acknowledgment. Partial native redraw was unobserved. Current Tk proposal changes allocate new marker frames, so the stale-generation replay exercised frame replacement. Other-process occlusion, other Tk window systems, Direct Mode, and screen compositor timing remain outside this qualification.

File this State GO and merge verdicts on the exact tuple above. The production remediation targets shared PyRolyze and AppKit `main`, with Tk included in the combined Magic Tabs development checkpoint. Release line and level remain unassigned.
