# Magic Tabs responsive state and native drop redesign — SAFETY-AXIS REVIEW

**Review object** `dev-docs/MagicTabsResponsiveAndDropRedesign.md`, draft design and two executable evidence probes at `ea47e45c54736536844f7cf5b23e41aefaf2b7d2`.  
**Date** 2026-12-13.  
**Axis** Native cue exposure, release authorization, cancellation, and fail-closed state advancement. Independent, adversarial, read-only. This report relies on no evidence from the parallel reviewer.

**Verdict: NO-GO** — Five P2 findings block design acceptance. I pre-commit to GO on a revision that resolves P2-1 through P2-5 as specified.

---

## 0. Evidence base

I read the tracked files in the isolated checkout. `git rev-parse HEAD` and read-only porcelain status verified these pins and clean worktrees at both review boundaries.

| Repository | Reviewed HEAD |
| --- | --- |
| Design | `ea47e45c54736536844f7cf5b23e41aefaf2b7d2` |
| PyRolyze | `0ec0f8b636742a3d96c17c673676d19e9ed32e14` |
| Qt | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c2e5a1e30c13302d3beb8f4ed7cbb13d2f5311bd` |
| AppKit | `6424a52380afde33ffd1af3b50982c6e3ee9698a` |
| Gyldan Admin | `a3b5706f014287e9dabe3705934ca08eb394a326` |

- I read redesign lines 3–75, the original design’s requirements and native handoff, the round-three Code and State findings, and the delivery brief. I traced the paths through shared `src/pyrolyze/magic_tabs/drag.py`, `_layout.py`, and `_workbench.py`, both adapters’ `extensions/_tab_docking.py`, and AppKit’s `_contracts.py:132–194`.
- I ran `magic_tabs_redesign_acceptance.py` for `core`, `appkit`, and `tk` with the specified interpreters, Transactional Mode, and bytecode writes disabled. All seven cases reached the intended red assertions. The open-and-detach case reproduced both commands independently.
- I ran `magic_tabs_cue_visibility.py` for AppKit and Aqua Tk sequentially. Both passed. The AppKit probe demonstrated a draw callback, clipping and a one-point overlap away from the pointer, including a hit-transparent cover above an ancestor. The Tk probe demonstrated clear and clipped geometry, a one-pixel overlap, stack restoration for one marker, and a full-frame `<Expose>` before the second idle callback on reuse.
- I ran read-only stdin extensions of the pinned harnesses. They exercised an AppKit release superseded by a fresh press, a full Aqua Tk split’s native frame order, fractional AppKit pane-body hits, re-docking a floating tab while collapsed, and an owned AppKit window above only the cue. Results are given below. No files were changed.

## Problem, requirement provenance, and scope

The operator authorized a focused redesign after the prior delivery review reproduced seven remaining failures. The original design requires a native drag to apply the exact cue shown, consume release once, and leave layout and selection unchanged when canceled. It also requires shared tab identity and unrelated responsive placements to survive host transitions. The draft is responsible for specifying how the controller and the two adapters preserve those invariants.

The review deliverables are the draft, runnable red cases, and native feasibility evidence. The supported routes use the existing serialized controller, AppKit overlay and posted boundary, and Aqua Tk marker frames. Those routes worked in the probes. The findings can be addressed within the draft and evidence, with subsequent implementation confined to the shared controller, AppKit and Tk Magic Tabs adapters, and their fixtures. Qt, Admin, GRIP, generic native hosts, release infrastructure, and unqualified platform variants remain reference components. The deferred AppKit nested-root shutdown is excluded.

The same-process window case in P2-5 exercises a docked drag within one workbench and an owned foreground window. The original design already allows owned and independent native windows. Existing AppKit window ordering was sufficient to detect the reproduced overlap. Other processes’ windows and screen compositor timing remain qualification limits. They do not add prerequisites to this checkpoint.

## 1. Findings

### [P2-1] Posted AppKit release survives supersession by a new gesture

**Location and invariant.** Redesign lines 13 and 34–38 bind a cue to one gesture and require final checks. They identify registration and geometry changes as queue invalidators without specifying how cancellation or supersession reaches the posted release after mouse-up has cleared the active gesture. The original design’s Native release handoff requires the adapter to invalidate canceled and superseded cues.

**Reproduction and impact.** In the mounted AppKit fixture I painted a left-to-right insertion, sent mouse-up, and verified the model stayed unchanged. Before draining the boundary, I sent a new mouse-down on the destination tab and verified that the adapter held the new press. The old insertion still committed on drain. Native attachments, geometry, and the arrangement matched throughout the interval. The pinned `_tab_docking.py:322–345,354–360,374–400` clears the active press and retains a separate closure that has no supersession check. Proposal ownership alone allows that sequence.

**Correction and closure test.** Specify a one-shot pending release whose validity survives intentional cue clearing and is revoked by cancellation, supersession, or attachment invalidation. Validate and consume it in the actual guarded commit callback. Replay the fresh-press interleaving and a cancellation or focus-loss interleaving before drain. Assert zero old commits and no stale callback clearing the newer cue. Include a fresh unobstructed release and duplicate delivery control with exactly one commit.

### [P2-2] Tk’s sibling exposure rule makes a complete split cue obstruct itself

**Location and invariant.** Redesign lines 36 and 40 require every stroke to pass sibling exposure checks while retaining the placed marker frames. The standalone Tk check rejects any overlapping viewable sibling above its one marker in `probes/magic_tabs_cue_visibility.py:113–127`. Under original requirements 6, 8, and 9, the Tk adapter owns the composed visual cue and must accept a valid, unobstructed split.

**Reproduction and impact.** A clear mounted Aqua split had nine marker frames and eight above-sibling intersections between rectangles of the current cue. Each horizontal outline stroke overlapped its vertical stroke at both corners. The existing fixture committed this clear split. Applying the single-frame exposure rule to each production frame rejects that same cue. Ignoring every marker frame would also ignore stale or displaced marker widgets.

**Correction and closure test.** Define the required visual footprint for the current cue. Use disjoint stroke rectangles or allow exact same-generation, same-style coverage where the current frames intentionally overlap. Test the full nine-frame split with a clear single-commit control, a one-pixel foreign cover over a corner or divider before acknowledgment and after acknowledgment, and reused frames with a stale-generation callback. Run marker-excluding input lookup in those cases and assert that it preserves the entire native stack order.

### [P2-3] Fractional pane-body coordinates lack an edge eligibility rule

**Location and invariant.** Redesign lines 12 and 34 require placement to use the exact native role and point and reserve rounding for marker geometry. The acceptance table at line 53 exercises a strip insertion and proposes a role-crossing test. Shared `_layout.py:48–60` defines right and bottom distance using the last integer sample and rejects negative distances. The AppKit adapter and shared resolver together own the exact native role-to-placement mapping under original requirements 5 and 9.

**Reproduction and impact.** In the mounted AppKit fixture the right pane measured `(342, 0, 338, 400)`. Cocoa returned that pane or a descendant at `(679.75, 200)` and `(511, 399.75)`. Both points passed shared containment. Passing the exact points to the pinned split helper returned no edge. Points one point inward returned `right` and `below`, respectively. Carrying the unrounded point and verified pane role into the integer eligibility math leaves a no-drop band inside two eligible edges.

**Correction and closure test.** Specify the continuous bounds and edge-distance rule used with fractional native geometry. Keep the existing integer controls for Tk and Qt. Replay mounted points inside, on, and outside the right and bottom boundaries, and both sides of the fractional strip boundary. Assert the cue role and placement before release, cancellation when the painted role changes, and one commit for each valid, unchanged cue.

### [P2-4] Re-docking on window close has no inverse profile transition

**Location and invariant.** Redesign line 27 assigns “Detach or re-dock on window close” one transition that records a floating host and removes docked placement from every profile. Line 28 assigns a move to the visible profile and switches the committed profile. The controller must implement the inverse of detach on an accepted floating-window close and preserve unrelated committed placement. Authority comes from redesign requirement 1 and the original design’s floating host and responsive layout contracts.

**Reproduction and impact.** I opened A and B on the left and C on the right, detached B while wide, collapsed, and closed B’s current floating host. The pinned controller routed the request through a visible-profile move at `_workbench.py:302–309`. It emitted one revision with committed `single=(A,C,B)` in place of committed `left=(A), right=(C)`. Expanding restored `left=(A,B), right=(C)` only in presentation. The draft’s combined row leaves either the detach action or the existing visible-profile move available as an interpretation.

**Correction and closure test.** Specify separate detach and accepted re-dock transitions. Re-dock validates the current floating-host identity, removes that host once, and places the tab in each affected profile using its home or that profile’s fallback. Specify the committed profile used for publication and preserve the existing binding. Test wide detach, collapsed close, and expansion. Assert a single re-dock revision, preserved unrelated placements and binding, home and fallback outcomes, and zero changes from a stale close request.

### [P2-5] A visible owned window can cover the cue without invalidating the drop

**Location and invariant.** Redesign lines 36–42 stop AppKit exposure traversal at the public content view and leave cross-window occlusion open. The exposure requirement in line 13 and original requirements 6 and 8 still apply to an ordinary docked drag in a workbench that has an owned foreground window. AppKit owns the authorization decision.

**Reproduction and impact.** After painting an insertion in the mounted AppKit fixture, I ordered an opaque borderless child `NSWindow` above the main window, directly over the marker’s `3 × 24` screen rectangle. The child remained non-key, the fixture’s key state stayed unchanged, and the original target pointer still hit the right strip. The press and paint acknowledgment remained live. Mouse-up and queue drain committed the move. A separate probe reported the visible child ahead of its parent in `NSApplication.orderedWindows()` and confirmed the child relationship. A content-view traversal cannot see this cover.

**Correction and closure test.** Define how the AppKit adapter declines a release when a known foreground owned window intersects a required stroke. The observed public window ordering and frames support a conservative local check. Test the owned window ordered over only the cue before acknowledgment, between paint and mouse-up, and after mouse-up before drain. Verify zero commits while covered and one commit in a fresh gesture after removal. The closure concerns the reproduced same-process window case.

## 2. Invariant analysis

| Prior native blocker | Observed evidence and required production acceptance |
| --- | --- |
| Code P2-1, fractional strip | The red fixture hit the registered strip and committed a split. The draft’s explicit surface role addresses the original classification error. A mounted green case must show insertion at the original point and reject departure from the painted role. P2-3 covers the separate pane-body edge calculation. |
| Code P2-11, detached source | The red fixture unmounted the actual source before drain while the target and model stayed valid. Binding both native registrations addresses that cause. The green fixture must cancel on source or target removal or same-geometry replacement, and an unchanged control must commit once. P2-1 covers a separate invalidation event with both registrations still live. |
| State P2-4, covered AppKit insertion | The red fixture covered only the stroke after mouse-up. The standalone probe shows that same-window geometry detects covers missed by hit testing. A mounted green case must cover pre-paint, post-paint, and queued delivery, then commit an unobstructed control. At queued delivery the marker itself is intentionally hidden. I measured its `visibleRect()` becoming empty, so the green control must exercise the current ancestor clipping and stack checks without relying on the hidden marker’s own visible rect. |
| State P2-3, covered Tk divider | The red fixture committed despite a raised divider cover and a valid notebook hit. The standalone probe supports detecting one-pixel overlap and restoring one marker’s stack order. The mounted case needs a full split, before- and after-acknowledgment covers, and a clear split control. P2-2 specifies what exposure means when its own strokes overlap. |

The standalone native probes establish bounded same-window mechanics on macOS. They do not establish transactional acknowledgment across reused collections of markers, the AppKit hidden-marker queue path, or compositor timing. The draft’s proposed mounted controls can establish the first two within the existing adapters.

## 3. Risks and next action

Qualification applies to AppKit and Aqua Tk in Transactional Mode. Other Tk window systems, Direct Mode, other-process occlusion, and compositor timing remain open.

Revise the draft and its acceptance oracles for P2-1 through P2-5 and submit the revised design for independent re-review. The proposed implementation targets are PyRolyze, AppKit, and Tk `main` for the Magic Tabs development checkpoint. Release line and level remain unassigned.
