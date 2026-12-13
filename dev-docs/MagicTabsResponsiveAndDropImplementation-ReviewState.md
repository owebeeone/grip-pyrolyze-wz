# Magic Tabs responsive state and native drop implementation — State-axis review

**Review object** — The combined implementation of the redesign accepted at design revision `cd3cbdec8f43bed373c45196e878b1b47bab6263`, as recorded in `dev-docs/MagicTabsResponsiveAndDropRedesign-Checkpoint.md`.

**Date** — 2026-12-13.

**Axis** — Responsive profile ownership, committed and visible state, tab and binding lifetimes, and native release under cancellation, geometry changes, and occlusion. Independent, peer-blind, and read-only.

**Verdict — NO-GO.** Three P2 findings block. All seven original acceptance cases passed. Additional probes reproduced an extra committed revision on a no-op selection, AppKit accepting a drop after its target geometry changed, and AppKit rejecting an insertion because a cover touched only the portion of its marker outside the actual strip. Each correction fits within the existing controller or adapter ownership boundary.

## 0. Evidence base

| Component | Prior revision | Reviewed revision |
| --- | --- | --- |
| Design | `cd3cbdec8f43bed373c45196e878b1b47bab6263` | `9f6e99752f057a89a17f7b3e32849dc42e52365c` |
| PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` | `97cb2ff195997623e6bbdcdcb52ae4cfebb5c267` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` | `ce72ebe8f7860e39b14cf1792daaa1d042438d46` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` | `2f45600a1409ac72996dda79fc925efa2370d704` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- HEAD and clean porcelain status matched at both review boundaries. `git diff --check` passed for all implementation ranges. The design range reports three intentional Markdown hard breaks in the filed design review reports.
- I compared the pinned ranges and read the accepted redesign at lines 7–79, its checkpoint, the originating and revised Safety reports, and both delivery round-3 reports. I checked the redesign against the original `PyRolyzeExtensionsDockingDesign.md` requirements and its state, binding, responsive, and release contracts.
- Source inspection covered the shared `magic_tabs/_workbench.py:129–509`, `_responsive.py:29–205`, `_layout.py:48–88`, and `drag.py:44–133`, the AppKit and Tk `_tab_docking.py` adapters and mounted fixtures, and the retained Qt resolver and Admin Inspector mount and retire paths.
- The canonical acceptance runner passed three core, three AppKit, and one Tk case. Focused gates on the current pinned source paths passed **21 core, 10 AppKit, 14 Tk, 15 Qt offscreen, and 20 Admin** tests. The Admin result includes the Inspector pilot. All gates used Transactional Mode, disabled bytecode generation, and disabled the pytest cache. I reran the retained Qt and Admin gates with absolute source paths after confirming their checkout paths resolve through links to the round-3 directories.
- Additional read-only probes used `Workbench` commands, the mounted AppKit fixture and real `NSEvent` dispatch with native draw and queue delivery, and the mounted Aqua Tk fixture with native event and exposure delivery. The production acceptance table below identifies observations and unverified stages.

## Problem, requirement provenance, and scope

The operator authorized the replacement implementation after the separate design review passed. The requested result is a shared controller that preserves unrelated responsive placements and binding identity, and AppKit and Tk adapters that commit only a matching, exposed native cue. The prior delivery reproduced four State blockers involving collapsed open and detach, lost emergency reorder, and covered markers. The approved redesign also requires zero committed revisions for no-op selection and exact surface, geometry, and exposure validation.

The controller owns profile and tab transitions and both feeds. AppKit and Tk own their native attachment, drawing, and release checks. The passing controls demonstrate the existing serialized controller, Cocoa overlay and posted callback, and Aqua marker frames are usable for this work. The three required corrections can use those paths. The reviewed changes are confined to the authorized shared Magic Tabs code, its AppKit and Tk adapters and fixtures, and design review records. Qt and Admin remain regression references. Generic native hosts, GRIP, databases, packaging, and release remain outside implementation scope. No external prerequisite was established. The previously approved deferrals retain their recorded disposition.

## 1. Findings

### [P2-1] Selecting the already-active tab after first profile entry publishes a new revision

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/_responsive.py:85–92,185–194` seeds each new pane’s saved selection with its first ID and materializes the active ID over that value. `src/pyrolyze/magic_tabs/_workbench.py:219–232` treats any resulting change to a profile’s saved selection as grounds for a commit. Redesign requirement 3 requires the controller to avoid committing a no-op selection. The original workbench interface reserves the committed feed for successful state changes.

**Reproduction and impact.** Open A and then B in `left`, with B active and selected. Report `390 × 300` for the first visit to the narrow `single` pane. Both the committed and visible arrangements already show B active and selected. `select(B, from_region="single")` returns `Applied` and advances revision 2 to 3. Both arrangements compare equal to their previous values when normalized to the previous revision. This emits an extra commit and replaces the presentation a live `DockDrag` uses for stale-release validation.

**Correction and regression.** Keep remembered selection coherent with first-entry presentation, and decide selection publication from an actual change in the committed or visible arrangement. Retain the required remembered selection updates so a later activation and resize recover the right selection. Reproduce the first narrow visit and assert `Unchanged`, both arrangement identities preserved, and no notification. Keep the close-onto-replacement and dormant-selection controls.

### [P2-2] AppKit rounds away native target geometry before resolving and authorizing a drop

**Location and invariant.** AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:298–308,330–364,399–406,432–444` rounds the pane, strip, and slot rectangles during measurement. Shared `src/pyrolyze/magic_tabs/drag.py:75–101,126–132` uses those measurements for containment, proposal resolution, and release equality. Redesign requirements 4 and 5 and lines 37–43 require original native coordinates for placement and current original geometry for release. Marker rendering may round independently.

**Reproduction and impact.** In the mounted AppKit fixture, paint a left-to-right insertion and move the registered right pane’s native x origin from `342` to `341.875` while the pointer stays over the same strip. The native pane and strip move. The rounded `PaneHit` and cue still equal the painted ones. Deliver native mouse-up and drain the actual posted callback. The stale cue commits one revision. In a separate run, move the pane origin to `341.375`, yielding a native right boundary of `679.375`. Cocoa hits the pane at `(679.25, 200)`, but the rounded right boundary is `679` and the adapter produces no cue. Rounding admits an invalid release in one case and rejects an eligible body hit in the other.

**Correction and regression.** Use original native geometry for the AppKit target and slot calculation and to validate the painted proposal at mouse-up and deferred delivery. Derive rounded drawing geometry from the validated native proposal. Run the mounted native release with a fractional target change both before mouse-up and after queuing. Run inside, on, and outside controls against a pane whose native boundary is itself fractional. Keep the existing integer backend and fractional strip controls.

### [P2-3] AppKit includes pixels outside the registered strip in its required insertion stroke

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/drag.py:118–124` creates a three-point line around the insertion anchor. AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:35–50,75–88` intersects an insertion stroke with overlay bounds only and then requires exposure of the resulting rectangle. Redesign line 41 assigns the adapter responsibility for establishing the intended drawable insertion rectangle within both the strip and workbench before drawing it.

**Reproduction and impact.** In the mounted `680 × 400` fixture the real destination strip begins at x `476.5`. The acknowledged insertion stroke occupies x `[475, 478)` and y `[0, 23)` in overlay coordinates. Paint the cue and add an opaque view covering x `[475, 476)` and y `[1, 9)`, wholly outside the native strip. The pointer still resolves to the actual strip and the drawable portion inside the strip stays exposed. The native release is rejected because the cover intersects the extra footprint. This also puts the painted cue outside the contracted surface.

**Correction and regression.** Clip the intended insertion stroke against the registered strip and the overlay before drawing and use the same footprint for acknowledgment and release exposure. Keep this correction even when measurement retains exact geometry, since a line centered at a true strip edge can still extend past it. Add a mounted control that commits once with a cover entirely outside the strip and cancels when the same cover intersects the clipped stroke. Retain the cover timing cases.

## 2. Invariant analysis and originating production acceptance

| Originating requirement or finding | Evidence on the reviewed tuple | Disposition |
| --- | --- | --- |
| Delivery State P2-1, collapsed open and detach | Both isolated commands in `collapsed-open-and-detach` preserved other wide placements, published once, and restored the wide projection without a resize commit. Detach preserved the binding. | Original reproduction closed. |
| Delivery State P2-2, emergency order | `emergency-order` drove insertion through `DockDrag`, then visited wide and fitting narrow layouts before returning to the emergency extent. The reorder, the narrow split, and bindings survived. The first-visit test also verified that the outgoing live order seeds the first narrow visit. | Original reproduction closed. |
| Delivery Code P2-3, selection after close | `close-remembers-selection` closed onto B, reselected B without a revision, selected A, and expanded with B still selected in its wide pane. The first-entry no-op sequence separately fails. | Original reproduction closed. P2-1 remains open. |
| Delivery State P2-3 and Safety P2-2, Tk split cue | `covered-divider` passed. Additional mounted native gestures rejected one-pixel corner and divider covers before and after acknowledgment, with the pointer still on the notebook. A clear split had nine markers, preserved the complete sibling stack during marker-excluding lookup, and committed once. Old cue callbacks could neither acknowledge a new cue nor disturb its acknowledgment. The current implementation destroys its frames at proposal changes. The observed exposure events in a cover-removal run were full-frame, so partial native redraw was not exercised. | Original reproduction and independent generation check passed. |
| Delivery State P2-4, AppKit insertion cover | `covered-insertion` rejected a cover introduced after mouse-up, with the pointer still on the strip. The mounted AppKit suite also tested same-process owned coverage at all three timings. A cover entirely outside the strip exposes the independent footprint defect in P2-3. | Original reproduction closed. |
| Delivery Code P2-1 and Safety P2-3, AppKit fractional point and role | `fractional-strip` committed insertion. Additional native events verified strip-to-body crossing after paint cancels, and ordinary right and bottom pane boundaries accept just-inside points and reject exact and exterior points. A native pane whose boundary is itself fractional produces the discrepancy in P2-2. | Original reproductions passed at integral pane geometry. Full original-geometry acceptance remains open. |
| Delivery Code P2-11 and Safety P2-1, AppKit queued authorization | Source detachment, same-widget target registration replacement, a new press with its own cue, and queued Escape revoked the old release. Queueing kept the cleared overlay’s geometry available. Unobstructed delivery committed once under duplicate callback delivery. The fixture could not make its initial window key in the independent focus probe, so that probe did not exercise a native key-loss transition. | Named stale-host and supersession reproductions closed. |
| Safety P2-4, inverse floating transition | Six probes exercised window close, explicit move, and explicit split with detach and return spanning wide and narrow profiles in both directions. They verified exact current-host consumption, stale-window rejection after re-detach, one revision, profile-local explicit placement, home or fallback elsewhere, and binding identity. | Production replay passed. |
| Safety P2-5, AppKit non-key owned cover | The mounted fixture put the child above only the stroke at pre-paint, painted, and queued stages. All three canceled, with unchanged pointer ownership. Removing the child allowed one fresh commit. | Production replay passed. |
| Accepted empty-pane move | AppKit and Tk accepted the mounted clear empty-pane receiving outline without creating a split. Stroke-only covers canceled. The same logical tab binding survived. | Production replay passed. |

Open, detach, return, and close kept shared records and initialized placements synchronized in the replays. Resize changed only the presentation. The focused tests also exercised pending extent after a rejected bind, terminal disposal during observer delivery, continuing notification after a thrown observer, and binding retirement exactly once. No persistent storage format or recovery sequence changes in this tuple.

## 3. Risks and next action

The native qualification applies to macOS AppKit and Aqua Tk in Transactional Mode. The Qt regression ran offscreen. Other window systems, Direct Mode, other-process occlusion, and compositor timing were outside the gate.

Resolve P2-1 through P2-3 in one implementation revision and replay the stated counterexamples. The findings are bounded within existing state and adapter responsibilities and identify no new architectural root. The implementation targets are shared PyRolyze, AppKit, and Tk `main` for the Magic Tabs development checkpoint. Release line and level remain unassigned.
