# Magic Tabs responsive state and native drop redesign

**Status — draft with executable acceptance cases and native feasibility results.** This revises the responsive and native handoff sections of the Magic Tabs design. The prior combined delivery verdict remains NO-GO. [Original design](PyRolyzeExtensionsDockingDesign.md) · [Combined review](MagicTabsDeliveryReviewBrief.md#remediation-reviews)

The user authorized trying the focused redesign after two remediation patches exposed the same ownership gaps. This phase delivers a controller and adapter design, failing acceptance cases for the reported blockers, and native probes for cue exposure. Future implementation belongs in the shared Magic Tabs controller, AppKit and Tk extension adapters, and their fixtures on the respective `main` branches. Release line and level are unassigned. Qt, the Admin Inspector pilot, generic native hosts, GRIP, and the released packages are reference components. The existing AppKit nested-root shutdown deferral still applies.

## Requirements

1. Resize selects a visible profile and preserves the last committed snapshot. Opening, closing, or detaching a tab changes the shared tab record while preserving unrelated placements in every affected profile.
2. A deliberate placement edit belongs to the profile in which the user made it. The emergency single-pane view remembers its order through resize cycles and preserves each fitting profile's saved geometry and order.
3. Choosing a tab or closing onto a replacement updates the remembered selection of panes containing the newly selected tab. A no-op selection publishes no committed revision. Open, move, detach, and close keep the original binding lifetime rules.
4. A native insertion must originate from the registered strip and use its exact hit point. A pane-body hit may resolve a split or an ordinary move into an empty pane. Crossing the strip boundary changes the proposal even when the integer rectangle or rounded point is unchanged.
5. A release can commit once after its cue is drawn or acknowledged, if the same source and target presentations still exist, the current proposal matches, and every required stroke remains exposed. A covers-only change can invalidate a cue even when the native hit at the pointer is unchanged. Deferred AppKit delivery repeats the check at commit time.

## Shared controller

Keep `Workbench`, `Arrangement`, and the committed and presentation feed contracts. Store one authoritative collection of live tabs and floating hosts. An initialized profile stores a tree, ordered tab IDs per pane, and each pane's selected ID. Shared active selection stays on the controller. Derive native presentation from the selected profile and current tab records, and use the committed profile to materialize the app-facing snapshot on a successful command. A resize can choose a different visible profile without changing the committed revision or relabeling the committed profile.

Initialize the starting profile at construction and each other named profile on first visit. Seed the new profile from the outgoing live docked order. Place each tab into its opening region, or its recorded home after re-docking, if that region exists in the new profile. Use the profile's fallback otherwise. Subsequent visits use that profile's own remembered order. The app's initial geometry and fallback rules determine whether the profile can be selected at the measured extent.

Use the existing serialized command boundary for a transition across the tab records, affected profiles, and activation. Complete the transition and materialize both arrangements before delivering observers. An observer's reentrant report follows the existing pending-extent path. The current tab lifetime and post-unmount retirement rules still apply.

| Operation | Profile update | Publication |
| --- | --- | --- |
| Resize | Choose a fitting profile using the remembered tree and the reported extent. Derive its current view from live records. | Presentation only, and only when it changes. |
| Open | Add the stable ID in the requested region where each initialized profile contains it. Else use that profile's placement fallback. Record the requested region for future first visits. Preserve all existing order. | One commit for the current committed profile and one synchronized presentation update. |
| Close | Remove the ID from all remembered orders and floating state. Choose the next active ID in the visible arrangement. Update selection in remembered panes containing that ID when the close changes activation. | One close commit. Retire the binding once after its last native consumer. |
| Select | Use the native source region for provenance. Apply the selection to panes containing the tab in each profile. | One commit for a changed selection. |
| Detach | Create one floating host with home set to the sending visible pane. Remove its docked placement from initialized profiles and preserve all other placements. | One commit in the current committed profile. Keep the same binding. |
| Re-dock on window close | Validate the exact current floating host and consume it once. In each initialized profile append the tab in its recorded home when available or in that profile's fallback. Remember the home for profiles first visited later. Reject a callback from a former host. | One commit in the current committed profile. Keep the same binding. |
| Move or split | Edit the active profile using its measured destination. For a floating tab, consume the current host and place the returning tab once in other initialized profiles using the window-close rule. The active profile uses the explicit destination instead. | One atomic placement commit describing the edited profile. |

Use a dedicated internal single-pane profile for the emergency order. Seed it when first needed from the outgoing arrangement, and then reconcile opens, closes, and floats by live ID. Record an accepted one-pane reorder there immediately. A valid split from the emergency pane still edits the designated narrow fallback variant, seeded from the visible arrangement, and persists when that edited tree fits. Returning to an emergency extent reuses its saved single-pane order. Other named variants keep their profile placements. This preserves the tested distinction between a resize-driven collapse and a deliberate split.

## Native drop handoff

Each adapter owns native attachment identity. Give the source strip and destination pane or strip an identity for the lifetime of each registration. Bind each proposed cue to those attachments, the workbench presentation, the original geometry, and one gesture. Carry the resolved surface role and fractional point into the placement calculation. Round where native marker geometry requires it. A strip hit with no usable insertion anchor has no proposal. An empty-pane hit uses the registered pane and its receiving outline. Its release moves the tab without splitting.

For fractional AppKit body hits, apply half-open containment in original pane coordinates. Measure top and left proximity from the corresponding leading edges. Measure bottom and right proximity from the last logical point of the pane, with distances floored at zero within the final fractional interval. Use the existing proximity cutoffs and tie order. This preserves integer sample results while allowing a point strictly inside the trailing fractional band. A point on or beyond the trailing boundary fails containment.

At hover, derive the required insertion line, empty-pane outline, or split outlines and divider from original geometry. For an insertion stroke, establish its intended drawable rectangle within the strip and workbench before drawing it. A foreground sibling overlapping any required stroke invalidates it. The paint acknowledgment belongs to the same gesture and proposal and is conditional on exposure then. At release recheck geometry, attachment identity, and cue exposure before clearing the marker.

AppKit stores a one-shot pending release when mouse-up passes those checks. Clearing only the cue drawing preserves that authorization until delivery. A new press, Escape, loss of focus or capture, or attachment invalidation revokes it. Capture the authorization identity in the posted callback. After confirming the current pending identity, consume it and recheck the captured release point, geometry, source and target registrations, and exposure. Perform the final checks and the shared mutation within one GUI turn. A revoked or duplicate callback leaves any newer press or cue alone.

**AppKit.** Keep the dedicated hit-transparent overlay. Use Cocoa hit testing for the target and the overlay's view hierarchy for cue exposure. Check each stroke against the overlay's bounds and visible rect. Walk to the window's public content view, converting the stroke to each ancestor's coordinates and testing intersecting visible siblings above the corresponding branch. Treat an overlapping foreground view conservatively when its drawing cannot be ruled out. A hit-transparent foreground view can still paint over a cue. Continue in screen coordinates by checking the application's ordered window list up to the owning window. Treat a visible foreground window intersecting a stroke as obstructing it, including an owned non-key window. A matching draw callback supplies paint evidence. At mouse-up keep the overlay attached, hit-transparent, and unhidden at its current stack position while removing the drawing. The queued callback can then test its geometry and exposure even with no cue drawn.

**Tk.** Partition each outline into disjoint rectangles. Place its top and bottom at full width and its side strokes between them. Use one filled rectangle when the outlined area is too small for these strokes. Split divider rectangles are disjoint from the pane outlines. Evaluate all these marker frames against viewable ancestor bounds and sibling stacking. For native input lookup below the markers, save the entire sibling order, lower the relevant marker frames, and restore their exact positions before any exposure check. Check the current cue generation, mapped geometry, exposure and idle redraw boundary before acknowledging a required stroke. The Aqua probe observed a full-frame `<Expose>` on initial placement and on remapping the same frame before the second idle callback. Qualify generation changes with reused marker frames and partial redraw in the mounted fixture.

The native evidence covers AppKit and Aqua Tk on macOS in Transactional Mode. AppKit includes same-process foreground windows. Other-process occlusion, other Tk window systems, Direct Mode, and screen compositor timing remain open. The Tk event probe measures the order of native exposure and idle callbacks. The AppKit probe observes its drawing callback.

## Acceptance cases and evidence

The [acceptance runner](probes/magic_tabs_redesign_acceptance.py) uses current controller entry points and the existing mounted AppKit and Tk fixture hosts. All seven cases reached their intended failing assertion on the reviewed implementation. The single open-and-detach case runs each command on a fresh workbench and reproduced both defects independently.

| Finding | Runnable case | What completion must show |
| --- | --- | --- |
| State P2-1 | `collapsed-open-and-detach` | Each command while collapsed changes just the affected tab's placement. Wider placement and bindings survive, with one commit per command and no commit on resize. |
| Code P2-3 | `close-remembers-selection` | Close onto B while collapsed, explicitly reselect B, switch to A, then grow. B stays selected in its own pane and the reselect adds no revision. |
| Code P2-12 and State P2-2 | `emergency-order` | A native-style insertion in the emergency pane survives visits to the wide and fitting narrow profiles. The split tree and all bindings survive. |
| Code P2-1 | `fractional-strip` | A raw AppKit hit at the fractional lower strip boundary commits an insertion, with no split. The implementation regression should also cross that boundary after paint and check cancellation. |
| Code P2-11 | `queued-source-detach` | Unmount the actual source strip after mouse-up and before native queue delivery. The model revision stays unchanged. |
| State P2-4 | `covered-insertion` | Cover the AppKit insertion stroke alone after mouse-up. The pointer still hits the correct strip and queued delivery cancels. Also qualify the cover before paint and between paint and mouse-up. |
| State P2-3 | `covered-divider` | Cover the Tk divider alone after paint. The pointer still hits the destination notebook and release cancels. Also qualify a cover introduced before idle acknowledgment. |

The [visibility probe](probes/magic_tabs_cue_visibility.py) passed on AppKit and Aqua Tk. It exercised a clear stroke, clipping, a one-point cover away from the pointer and midpoint, and recovery when the cover was removed. AppKit also detected a hit-transparent cover above an ancestor. Tk preserved the cover during a marker-excluding hit query by restoring stack order.

The existing mounted AppKit docking fixture passed. The three Aqua Tk docking and clipping fixtures also passed. These controls exercise valid drops and existing cancellation behavior alongside the new failing cases.

### Additional acceptance from the design review

| Behavior | Closure sequence |
| --- | --- |
| First named-profile visit | Reorder wide tabs before the first shrink. The first narrow order follows the outgoing live order. Change the narrow order and grow and shrink again. The second visit uses its remembered order. Neither resize publishes a revision. |
| Floating return | Detach while collapsed, expand, then close the current float using the wide fallback. Also detach while wide and close while collapsed. Each initialized profile uses home or its own fallback independently. Verify one revision, original binding, preserved unrelated placements, and rejection of a stale close after re-detach. Repeat with an explicit move and split from a floating tab and verify the active profile takes the explicit placement. |
| Empty pane | In AppKit and Tk move a tab into the center of a registered empty pane without a strip. The original tree and binding survive. An opaque cover on the receiving outline alone cancels the same gesture. |
| Queued authorization | After AppKit mouse-up queue a new press or cancel before delivery. The old callback updates neither arrangement nor any newer cue. Current unobstructed authorization commits once, including when the callback is delivered twice. |
| Fractional pane edge | Exercise native points just inside, on, and outside the AppKit right and bottom pane boundaries. Expect the correct edge while inside and no proposal at or beyond the trailing boundary. Cross the strip/body boundary after paint and verify cancellation. Retain integer edge controls. |
| Complete Tk split cue | Draw both disjoint outlines and divider. Verify a clear split commits once. Introduce a one-pixel foreign cover over a corner or divider before and after acknowledgment. Both cancel while the pointer remains over the destination. Restore whole sibling order during native lookup. Reject a callback from an earlier marker generation. |
| Owned AppKit cover | Order a non-key owned window above only the landing stroke. Check cancellation before draw acknowledgment, after paint, and after mouse-up before delivery. Removing the child permits one fresh commit. The attached transparent overlay still supplies exposure geometry during the clear queued control. |

Run from the workspace root with the existing test environments.

```sh
PYTHONPATH=pyrolyze/src PYROLYZE_RUNTIME_MODE=transactional \
  pyrolyze/.venv/bin/python dev-docs/probes/magic_tabs_redesign_acceptance.py core
PYTHONPATH=pyrolyze/src:pyrolyze-appkit/src PYROLYZE_RUNTIME_MODE=transactional \
  pyrolyze-appkit/.venv/bin/python dev-docs/probes/magic_tabs_redesign_acceptance.py appkit
PYTHONPATH=pyrolyze/src:pyrolyze-tk/src PYROLYZE_RUNTIME_MODE=transactional \
  pyrolyze/.venv/bin/python dev-docs/probes/magic_tabs_redesign_acceptance.py tk
pyrolyze-appkit/.venv/bin/python dev-docs/probes/magic_tabs_cue_visibility.py appkit
pyrolyze/.venv/bin/python dev-docs/probes/magic_tabs_cue_visibility.py tk
```

Implement the controller transitions first and port the three controller cases into its test suite. Then wire native attachment and exposure checks into AppKit and Tk, port the four mounted cases, and extend the timing coverage against the exact-gesture controls already in the fixture. Run the full shared and backend suites and the retained Qt and Admin regressions before a combined review of production changes.
