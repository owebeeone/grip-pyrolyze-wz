# Magic Tabs Responsive and Drop Implementation — CODE-AXIS REVIEW

**Review object:** The replacement Magic Tabs implementation at the exact revisions below. The controlling design is `dev-docs/MagicTabsResponsiveAndDropRedesign.md`, accepted at `cd3cbdec8f43bed373c45196e878b1b47bab6263`. This review covers its implementation and the retained Qt and Admin call paths.

**Date:** 2026-12-13  
**Axis:** Architecture, interface contracts, native call paths, and compatibility. Independent, adversarial, read-only. This report uses independently gathered evidence.

**Verdict: NO-GO** — Two P2 findings block acceptance. Both have bounded fixes within the existing controller and its fixtures. I pre-commit to GO on a revision that resolves P2-1 and P2-2 as specified and passes the relevant regression checks.

---

## 0. Evidence base

| Component | Reviewed HEAD | Prior |
| --- | --- | --- |
| Design | `9f6e99752f057a89a17f7b3e32849dc42e52365c` | `cd3cbdec8f43bed373c45196e878b1b47bab6263` |
| PyRolyze | `97cb2ff195997623e6bbdcdcb52ae4cfebb5c267` | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt6 | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` | Same |
| Tk | `2f45600a1409ac72996dda79fc925efa2370d704` | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `ce72ebe8f7860e39b14cf1792daaa1d042438d46` | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` | Same |

- Verified all six HEADs and empty Git porcelain status at entry and exit. Read the pinned worktree sources, compared each `prior..HEAD` range, and used `git show` for the previous controller and retained call paths. The accepted design text is byte-for-byte unchanged. All five implementation ranges passed `git diff --check`. The design range reported three Markdown hard-break lines in the filed design reports.
- Read the original docking contract’s attachment, binding retirement, responsive layout, and native release sections, together with the redesign, design checkpoint, and originating round-three reports. [Original docking design](PyRolyzeExtensionsDockingDesign.md) · [Accepted redesign](MagicTabsResponsiveAndDropRedesign.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md) · [Round-three Code](MagicTabsDelivery-ReviewCode-3.md) · [Round-three State](MagicTabsDelivery-ReviewState-3.md) · [Design Consistency re-review](MagicTabsResponsiveAndDropRedesign-ReviewConsistency-2.md)
- Traced `pyrolyze`’s `_responsive.py:29–92,98–205`, `_workbench.py:184–341,399–507`, `_view.py:34`, `drag.py:44–133`, and `_layout.py:45–57`. Traced AppKit’s `extensions/_tab_docking.py:28–88,121–201,274–466` and strip teardown in `extensions/magic_tabs.py:94–109`. Traced Tk’s `extensions/_tab_docking.py:54–113,143–343`, Qt’s `extensions/_tab_drag.py:199–228,274–275`, and Admin’s `shell/magic_tabs_inspector.py:12–34`.
- Ran the seven originating cases through `dev-docs/probes/magic_tabs_redesign_acceptance.py` in Transactional Mode. All seven passed. Additional in-memory probes used production `Workbench` commands, mounted AppKit native events and delivery, and mounted Aqua Tk events. Results appear in the acceptance table. [Originating acceptance runner](probes/magic_tabs_redesign_acceptance.py)
- Ran the authorized pytest targets with bytecode and pytest cache writes disabled and pinned source imports. Core `tests/test_magic_tabs.py` passed 21. AppKit `tests/test_magic_tabs.py` and `tests/test_managed_windows.py` passed 10. Aqua Tk `tests/test_magic_tabs_tk.py` and `tests/test_rr_l27_notebook_tab_text.py` passed 14. Qt `tests/test_magic_tabs_qt.py` passed 15 offscreen. Admin `tests/test_workbench.py` passed 20 offscreen, including the pilot, after using absolute pinned import paths with its published environment. The earlier relative-path run passed 19 and skipped the pilot because the Admin pin is a symlink into the earlier review workspace.

## Problem, requirement provenance, and scope

The user authorized implementation of the focused redesign after both design reviewers returned GO. The original delivery left seven reproducible failures involving committed placement after resize, remembered selection and emergency order, fractional native hit classification, and source or cue validity at release. The approved implementation updates the shared controller and the AppKit and Tk Magic Tabs adapters and fixtures. The changes in these ranges stay within those components and the design checkpoint evidence. Qt, the Admin Inspector, generic hosts, GRIP, database code, and released dependencies are reference components. The implementation target is `main` in the affected projects for the Magic Tabs development checkpoint. Release line and level are unassigned. [Delivery brief](MagicTabsDeliveryReviewBrief.md) · [Design checkpoint](MagicTabsResponsiveAndDropRedesign-Checkpoint.md)

The two current failures concern controller-owned selection state. The required behavior follows from the accepted rules for no-op selection, first profile initialization, and explicit float placement. The existing serialized controller and standard native entry points carried the tested behavior. The corrections can be made where the controller seeds a profile and assigns placements during a float return. Neither finding introduces a dependency, infrastructure, or application-side verification prerequisite. [Accepted redesign, requirements 1–3 and shared-controller operation table](MagicTabsResponsiveAndDropRedesign.md#shared-controller)

## 1. Findings

### [P2-1] First profile initialization makes a reselect publish a spurious revision

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/_responsive.py:85–92,168–194` and `_workbench.py:219–232`. The controller owns remembered pane selection and must publish zero committed revisions for a no-op selection. The redesign requires the first profile visit to remain a presentation-only transition. [Accepted redesign, requirement 3 and lines 17–28](MagicTabsResponsiveAndDropRedesign.md)

**Reproduction and impact.** In the responsive acceptance fixture, open `A` then `B` in `left`. `B` is active and selected at committed revision 2. Report `300 × 240` to visit `single` for the first time. The original snapshot stays current, and the mounted arrangement data reports `single.selected=B`. Call `select(B, from_region="single")`. The command returns `Applied` and publishes revision 3 with identical pane contents and selections. `_seed` records `A`, the first tab in the new pane, as its selected ID. Arrangement materialization projects the active `B` over that record. The reselect then repairs the hidden mismatch and publishes it as a user change. Committed observers receive a revision for reselecting the tab already selected in both feeds.

**Correction and closure.** Initialize a new profile’s remembered pane selection consistently with the active tab displayed on first visit. Preserve presentation-only resize and normal commits when a user selects a different tab. Replay this sequence using `Workbench.report_extent` and the region-qualified `select`. Require `Unchanged`, unchanged committed and presentation snapshot identities after the reselect, and zero observer deliveries. A genuine subsequent selection must publish exactly once. This is a bounded profile-initialization defect within the accepted controller design.

### [P2-2] Explicit float placement resets selection in the former home pane

**Location and invariant.** Shared `src/pyrolyze/magic_tabs/_workbench.py:238–270,303–309` and `_responsive.py:35–43,58–70,128–131`. On explicit move or split of a floating tab, the controller must use the explicit destination in the edited profile. Other initialized profiles use their home or fallback. The edited profile’s home pane has no removal or insertion when the explicit destination is elsewhere, so its selected ID must survive. [Accepted redesign, lines 23–33 and floating-return acceptance sequence](MagicTabsResponsiveAndDropRedesign.md#additional-acceptance-from-the-design-review) · [Original docking design, Shared state and toolkit boundary](PyRolyzeExtensionsDockingDesign.md#shared-state-and-toolkit-boundary)

**Reproduction and impact.** Open `A`, `C`, and `F` in `left` and `R` in `right`. Initialize the narrow profile and return wide. Detach `F`, then select `A` in `left`. On separate fresh workbenches, call `move(F, region="right")` and `split(F, region="right", edge="right")`. Each command consumes the correct floating host, keeps the binding, places `F` in the explicit destination and the other profile’s fallback, and commits exactly once. Both commands also change `left.selected` from `A` to `C`, with left order still `(A, C)`. The prior host’s close remains rejected. `_return_float` first appends and selects `F` in `left` in the edited profile. The explicit placement then removes that temporary entry, and `_Placement.without` picks `C` as if `F` had been the user’s selected tab in `left`. The user loses the unrelated home pane’s current selection.

**Correction and closure.** Consume the floating host and stage placements within the existing command boundary. Apply the home or fallback rule to the other initialized profiles, and place the tab directly in the explicit destination of the edited profile. Preserve the emergency split rule by identifying the edited fallback before applying the return placements. Re-run both explicit cases and verify `left.selected=A`, the expected other-profile destination, one revision, original binding identity, and stale host rejection. Include an emergency-to-fitting-fallback split control. This is a bounded transition defect. It requires separate application of two policies inside the existing transaction, with the same controller ownership and public interface.

## 2. Invariant analysis

### Originating production acceptance

| Origin | Independent production result | Disposition |
| --- | --- | --- |
| Delivery State P2-1, collapsed open and detach | In separate workbenches, both commands preserved unrelated wide placements and existing bindings, committed once per command, and restored wide presentation without a resize commit. | Original counterexamples closed. |
| Delivery Code P2-3, close remembers selection | Collapsed close onto `B`, explicit reselect, selection of `A`, and wide revisit restored `B` in its saved pane. The reselect and resize preserved revision. | Original counterexample closed. P2-1 reproduces the distinct first-visit initialization path. |
| Delivery Code P2-12 and State P2-2, emergency order | Insertion into emergency `single` survived wide and fitting narrow visits. The original split and bindings survived. The focused fixture also verified a fitting split authored in emergency `single`. | Original counterexamples closed. |
| Delivery Code P2-1, fractional AppKit strip hit | Native hit at the fractional lower strip boundary committed an insertion. A mouse-up across the native strip/body boundary canceled the painted insertion. Integer and just-inside fractional right and bottom pane samples painted the expected split. Points on and outside the trailing edges produced no proposal. | Original counterexample and fractional edge oracle closed. |
| Delivery Code P2-11, queued source detach | Unmount and native removal of the actual source strip after mouse-up canceled delivery without changing the snapshot. | Original counterexample closed. |
| Delivery State P2-4, AppKit covered insertion | A one-point same-window stroke cover with an unobstructed pointer canceled before draw acknowledgment, after paint, and after mouse-up. Removing the cover allowed one commit. The mounted owned non-key window controls passed at all three stages. | Original counterexample and owned-window oracle closed. |
| Delivery State P2-3, Tk covered divider | Aqua Tk canceled a divider-only cover before acknowledgment and after paint while the pointer still hit the destination notebook. The clear control committed. | Original counterexample closed. |

### Additional design-review acceptance

| Origin | Independent production result | Disposition |
| --- | --- | --- |
| Design Consistency P2-1, floating return | Window-close tests passed with detach and return across resize in both directions, per-profile home or fallback, stale close rejection, one revision and the same binding. Explicit move and split preserved those properties and chose the intended destination, but each reset the former home pane’s selection. | P2-2 remains open. |
| Design Consistency P2-2, registered empty pane | AppKit and Aqua Tk canceled an opaque cover over only the receiving outline. Both accepted the uncovered center drop, preserving the pane tree. AppKit’s extra probe also checked the same binding. | Closed. |
| Design Consistency P2-3, queued authorization | A second press and hover revoked the old AppKit authorization and kept the newer cue. Capturing and delivering the actual native delivery thunk twice committed once. The clear overlay stayed attached after mouse-up. | Closed for the tested production sequences. |
| Design Consistency P2-4, complete Aqua Tk split cue | All nine disjoint strokes acknowledged in the clear case. A one-pixel corner cover canceled before acknowledgment and after paint. Native lookup restored the entire sibling order with a non-marker interleaved. An old callback with an equal but superseded cue could not acknowledge the new generation. The implementation creates fresh frames per generation. In a mounted probe, withholding one full-frame exposure and supplying a partial Tk exposure left release unauthorized. | Closed for the current frame lifecycle. |
| Design Consistency P3-1, first and repeat named-profile order | First narrow visit presented `B,A,C` from the outgoing wide order. After a narrow reorder, the second visit restored its saved `C,B,A`. Resize emitted zero revisions. | Order oracle closed. P2-1 covers selection on the first visit. |

The transaction still materializes both feeds before notification. Focused tests passed for a geometry report during a rejected bind, deferred binding retirement, retirement errors, and disposal interrupting observer delivery. The new shared resolver keeps the existing Qt two-argument call and optional `PaneHit` defaults. The offscreen Qt suite exercised the actual drag, selection, responsive, and teardown paths. The Admin pilot passes the existing outer `TabEnv` as the binding descriptor and passed its live Inspector move control.

## 3. Risks and next action

The production evidence covers macOS Transactional Mode, Aqua Tk, AppKit’s same-process foreground windows, and offscreen Qt and Admin. Other-process occlusion, other Tk window systems, Direct Mode, full-suite results on this tuple, and compositor timing are unverified in this review.

Keep the checkpoint unaccepted. Correct P2-1 and P2-2 together in the shared controller on `main`, with the release line and level unassigned, and rerun the exact counterexamples and focused gate on the revised tuple.
