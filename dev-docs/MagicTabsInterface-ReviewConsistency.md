# Magic Tabs adapter and tab lifecycle interface — CONSISTENCY-AXIS REVIEW

**Review object:** `PyRolyzeExtensionsDockingDesign.md`, proposed implementation design and test strategy, at `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e`  
**Baseline:** One isolated design and evidence snapshot at that SHA. The design was read using `git show <SHA>:PyRolyzeExtensionsDockingDesign.md`. The snapshot includes no production repository revisions or release branch.  
**Date:** 2026-12-13  
**Axis:** Consistency and app-facing Surface. Independent, adversarial, read-only. The other axis runs in parallel. This report relies on independently inspected evidence and is filed verbatim by the lane owner.

**Verdict: NO-GO** — eight P2 findings block interface freeze. Two P3 findings document narrower gaps. I pre-commit to GO on a revision that resolves P2-1 through P2-8 as specified.

---

## 0. Evidence base

- `PyRolyzeExtensionsDockingDesign.md` lines 9–86, 94–113, and 123–196 for requirements, ownership, lifecycle, adapter behavior, and fixtures. Lines 198–249 describe the probe and delivery sequence.
- `MagicTabsDropPreview-RemPlan.md` lines 5–17 for the accepted animation behavior and the scope of that acceptance. Earlier re-review reports are referenced there and absent from the snapshot.
- `probe/shared_probe.py` lines 45–189, `probe/qt_probe.py` lines 20–51 and 88–344, `probe/qt_drag_probe.py` lines 16–202, `probe/verify_drag.py` lines 20–125, and `probe/test_probe.py` lines 11–53. Probe results are attributed to the design write-up. This review executed no tests.
- `MagicTabsInterfaceReviewBrief.md` lines 3–18 for operator authorization, component boundaries, and the evidence limits. The snapshot workspace instructions and review-loop skill supply the review process.
- `git rev-parse HEAD` returned the stated SHA at both boundaries. `git status --short` produced no output at either boundary.

## Problem, requirement provenance, and scope

The operator requested a draft-stage review after the native Qt drag proof. Requirements 1–13 authorize a backend- and GRIP-independent core, native adapters in their backend packages, app-supplied floating-window composition and tab context, stable tab identity and state, original-widget hit testing, and exact painted feedback. The observed problem is that the Qt fixture demonstrates several required behaviors through fixture-specific coordination while the draft leaves key exchanges between the shared controller, adapter, and app implicit. The findings trace those gaps to the requirements or to specific behaviors promised by the draft.

Existing supported routes have concrete evidence. The fixture injects an adapter, uses keyed content mounts, puts two native floating windows under the chosen owner, and compares the painted split to the eventual outer pane allocations. These routes justify localized interface refinements. The findings require no change to PyRolyze, Qt, AppKit, Tk, GRIP, Admin, or the scratch probe during this review. Those components are reference-only. The lane owner may edit the review artifacts and the scoped design. Production work, native qualification, adoption of candidate requirements, and freeze approval are later decisions.

The draft describes feasible entry points for Qt Widgets tab controls, AppKit drag-session and destination callbacks, and Tk notebook and pointer bindings. Only the narrow Qt Transactional paths in the recorded probe have evidence. AppKit, Tk, Qt Direct Mode, and operating-system cross-window drag behavior remain unverified. Those qualification gaps do not block correcting the draft seam.

## Surface walkthrough

| App step | What the draft exposes | Open issue |
| --- | --- | --- |
| Assemble and observe | Inject an adapter, supply a layout and content factory, use one controller per workbench, read an arrangement, and subscribe with an unsubscribe function. GRIP unsubscribes on disposal. | The native adapter attachment has no matching scoped teardown. Resize publication has no defined reader or subscriber. P2-3, P2-7. |
| Open or reject | Bind synchronously after placement validation. A rejected or failed bind leaves the arrangement intact. Dispatch reports applied, unchanged, or rejected. | The caller has no specified way to obtain the opened tab ID or the promised error from the operation. The binding has no defined metadata shape for rendering the tab. P2-5, P2-6. |
| Select or reveal | Dispatch selection and use the same transition as native selection. The chooser transfers focus on selection. | Native selection needs a reliable mapping to attached pages. Reveal remains a candidate, with app-controlled reuse versus open. P2-2. |
| Move or split | Dispatch a semantic action. The drag path uses a region and anchor or a region edge, and publishes one committed arrangement on success. | The shared transition needs a defined entry from the adapter’s painted release. P2-1. |
| Detach or re-dock | Explicit detach precedes drag qualification. The app puts per-tab windows under its chosen `child_windows` outlet. Native close requests go through app policy. | Outlet availability, disabled behavior, and host retention on rejected re-dock are unspecified. P2-4. |
| Close or dispose | Remove the tab, unmount content, notify the app, and release the binding. | Logical close notification and binding release lack distinct delivery rules, including the aborted-open path. P2-8. |

There is no CLI surface. Persistence and the full command inventory remain candidate decisions. The findings concern operations and callbacks the draft already promises.

## 1. Findings

### [P2-1] The draft gives the adapter the painted cue but leaves its release handoff undefined

`PyRolyzeExtensionsDockingDesign.md` lines 47, 57–71, 125–136, and 168–169. Requirements 5, 6, and 8 and the animation remediation at lines 7–9 require the adapter to use original surfaces and authorize release only for the exact painted proposal. The shared controller owns the mutation. The draft gives native events and app commands the same transition path, while its only documented input is a semantic action. A backend can follow that entry point by converting a pointer release directly into `move` after resolving B, even though A is still the only cue that painted. Conversely, the core cannot validate painted identity from a destination action alone. The probe bridges this gap locally by comparing a fresh resolution to `shown` before calling `apply` (`probe/qt_drag_probe.py` lines 98–106 and 145–151).

**Correction.** Define the drag-specific handoff before the shared mutation. Identify the drag, proposed placement, and original geometry or equivalent identity, and assign release validation to the side holding that evidence. Define which native surfaces are eligible when hosts overlap or use different coordinate frames. The adapter may perform the paint and geometry check and forward the authorized placement. The controller can then validate its model preconditions and commit once.

**Closure test.** Paint A, queue B, and release at B through the actual adapter/controller seam. Observe zero commits. After B paints, release at B with fill alpha zero and observe one commit. Repeat with stale callbacks from a replaced geometry or host and verify they cannot authorize a release.

### [P2-2] Native selection has no readiness rule for the page mapping

`PyRolyzeExtensionsDockingDesign.md` lines 47, 51, 160, 171, and 191. Requirements 2, 4, and 8 make the adapter responsible for reporting genuine native selection and applying the controller’s selected ID. The draft says to apply selection after attachment and suppress layout echoes, but leaves the mapping used during reconciliation undefined. Commit `[B, A]` while native pages still display `[A, B]`. If a keyboard selection for native index `0` is decoded against the new order, the app receives `B` for a gesture on `A`. A delayed application of the old index can also override the newer native selection. The probe schedules index application with a zero-delay timer and translates click indices via the current snapshot (`probe/qt_probe.py` lines 37–51, 98–101, and 134–137). It does not establish the required keyboard and reconcile behavior.

**Correction.** Specify when an attached page-to-ID mapping becomes authoritative for outbound native input and inbound selection application. Require the adapter to discard superseded applications and suppress incidental selection throughout page reconciliation.

**Closure test.** Reorder the same two pages, interleave a genuine keyboard selection and a delayed layout callback before attachment completes, and verify the selected ID corresponds to the page acted on and that the layout callback emits no extra commit.

### [P2-3] The adapter attachment has no workbench-scoped lifetime

`PyRolyzeExtensionsDockingDesign.md` lines 41–47, 69–73, 156–158, and 166. Requirements 3, 4, and 11 and the independent-workbench contract at line 45 require adapter registrations and callbacks to resolve within their owning controller. The controller subscription has a teardown, while the adapter’s region and event registrations have no declared session boundary or disposal pair. Compose two workbenches with a region named `detail` in each and reuse an injected adapter object. An adapter keyed by the declared region ID can overwrite the first registration, as the fixture’s `panes` map would if shared. The fixture creates a fresh adapter in `show_workbench`, pairs pane registration with unregistration, and installs a drag filter from the native workbench (`probe/qt_probe.py` lines 20–35, 98–101, 134–137, and 251–255, plus `probe/qt_drag_probe.py` lines 85–96). The test’s peer is a plain window, so it exercises neither colliding IDs nor independent docking sessions.

**Correction.** Define one adapter attachment per controller with its own registrations, callback validity, and teardown, or explicitly define independent sessions on a reusable adapter provider. Use that scope for pane and floating host lookup.

**Closure test.** Mount two real docking workbenches under one root with identical local region and tab IDs. Dispose one while a callback is queued. Verify the other’s registrations, gestures, and floating outlet continue to resolve correctly and the queued callback cannot mutate either controller.

### [P2-4] Floating placement can be committed without an available outlet

`PyRolyzeExtensionsDockingDesign.md` lines 17, 43–45, 128, 167, 172, and 178. Requirements 4 and 7 make the app responsible for supplying the optional outlet and close policy, and the controller responsible for keeping each tab in a region or a floating host. The draft gives an app floating IDs after a commit, but specifies no capability input or default when the app omits the outlet. Enable detach for a tab in a dock-only composition and dispatch `detach`. An implementation can remove the tab from its docked region and publish a floating ID that no composition consumes. The fixture always mounts its outlet and routes native close straight to the stored region (`probe/qt_probe.py` lines 145–164 and `probe/shared_probe.py` lines 162–173).

**Correction.** Define how the app supplies outlet capability and close policy to its workbench. Specify rejection while the outlet is absent or the tab is ineligible, and require any mounted outlet to remain responsible for its existing floating tabs until they are re-docked or closed. A rejected re-dock must retain a reachable floating host. This can be an app capability contract without a separate native-window verification step.

**Closure test.** Compose without an outlet and request detach. Verify rejection and unchanged placement and binding. Then detach with an outlet, make the proposed re-dock destination unavailable, and verify that the declared policy either finds a valid destination or keeps the existing window and binding.

### [P2-5] Open gives the caller no specified stable handle or error result

`PyRolyzeExtensionsDockingDesign.md` lines 57, 63–71, 77–82, and 121. Requirement 12 and the draft’s normal app open path require opening a specific logical tab with an observable outcome. The factory receives the ID. The app command caller gets only the generic dispatch status in the state interface, even though the tab binding table promises an error on rejection or bind failure. Open two Inspectors with the same descriptor from separate app actions. Both calls can report applied, yet neither call contract associates its result with its created tab. If the factory rejects one call, the documented dispatch result also leaves the caller unable to surface the validation reason.

**Correction.** Specify the open input and ID allocation boundary. Either accept an ID from the caller or return the assigned ID on success. Define how rejected placement and binding errors reach the open caller, with unchanged arrangement on failure. This requires no decision about reveal or app persistence.

**Closure test.** Open two identical descriptors, capture two distinct handles through the public operation, and select or close the second by its handle. Then reject an invalid descriptor and verify that the originating caller receives the prescribed error and no tab or commit is published.

### [P2-6] The tab binding does not carry the metadata the adapter needs

`PyRolyzeExtensionsDockingDesign.md` lines 20, 63–67, 77, 150, 171, and 180. Requirement 10 requires the app to supply enough title or context for the adapter to distinguish similar tabs. The binding result defines content and optional preview and release hooks. The descriptor is opaque, and neither the binding nor another documented adapter input supplies a title and disambiguating label. Two same-title Inspectors with different project contexts therefore cannot be distinguished from the prescribed input. The probe handles this with explicit `Tab.title` and `Tab.context` fields (`probe/shared_probe.py` lines 11–17 and `probe/qt_probe.py` lines 98–105 and 145–148).

**Correction.** Define where the app supplies tab titles and context labels, what the adapter receives, and the fallback when optional context is absent. Keep descriptor decoding in the app.

**Closure test.** Open two same-title tabs with distinct project labels through the documented hook. Reach both via pointer and keyboard in the overflow chooser and verify the presentation and selection identify the intended stable ID.

### [P2-7] The presentation-change feed has no defined consumer

`PyRolyzeExtensionsDockingDesign.md` lines 69–73, 108–113, 166, and 190. Requirements 11 and 13 make the controller responsible for preserving remembered placements and supplying the current presentation. The controller interface exposes a snapshot and a successful-commit subscription. The responsive section requires a separate presentation publication, but defines neither how an adapter reads it nor which subscription receives it. On a wide-to-single-pane resize without a docking action, an adapter using only the specified commit subscription stays on the wide tree. Treating the resize as a docking commit can instead feed an unwanted wide-layout replacement to the integration.

**Correction.** Specify the adapter’s read and observation contract for the current projection, including how it resolves the active tab across the source regions. Define which signal the committed arrangement observer sees when only presentation changes.

**Closure test.** Subscribe through both documented paths, give two wide regions distinct selections, activate a tab, and resize to one pane and back. Verify one rendered copy of every tab, the same active ID, restored wide placement, projection updates, and zero docking commits from resize alone.

### [P2-8] App cleanup has two descriptions with different lifecycle coverage

`PyRolyzeExtensionsDockingDesign.md` lines 22, 63–64, 77–84, and 188–189. Requirement 12 requires an app close notification. The ownership table tells the host to clean up on that notification. The binding table separately makes the release callback optional and calls for release after close, workbench disposal, or an aborted successful bind. Consider a host that follows the ownership table by registering context during bind and retiring it on close notification. If binding succeeds and open then aborts, no logical close occurred and the documented callback is optional. If the host registers both routes and both clean up on ordinary close, the same context can be retired twice.

**Correction.** Specify which event delivers the required logical close notification and which operation disposes a successful binding. A combined callback needs a documented reason and delivery rules. Separate callbacks need distinct ownership and ordering. Include the optional callback’s meaning and the abort and disposal paths.

**Closure test.** Instrument app notification and resource retirement for ordinary close, workbench disposal, and open aborted after successful bind. Verify the documented notification count and exactly one retirement of each acquired binding after its last mount. Verify that move and re-dock produce neither event.

### [P3-1] The evidence write-up obscures how the repaint race is delivered

`PyRolyzeExtensionsDockingDesign.md` lines 226 and 228–236. The write-up describes window-level Qt Test delivery immediately before the repaint race. The race injects same-turn `QMouseEvent`s directly into the source bar using `app.sendEvent`; window-level `QTest` delivery exercises the ordinary insertion, split, and Escape paths (`probe/verify_drag.py` lines 38–40 and 52–106). This distinction matters when the write-up is used as evidence for native routing.

**Correction and closure check.** Name both delivery paths in the write-up and verify each claim against those call sites.

### [P3-2] Placeholder retry is promised without an operation

`PyRolyzeExtensionsDockingDesign.md` lines 71, 82, 166, 189, and 194. The restore row says the host can retry an unavailable binding in place. The exposed dispatch operations and restore fixture specify no retry entry or outcome. An app that restores a missing Inspector can display its placeholder but has no documented way to replace it once the content becomes available.

**Correction and closure check.** If the draft keeps the retry promise, name the action and its success and failure effects. Walk through unavailable content becoming available and verify the same tab ID, descriptor, placement, and selection survive. Otherwise explicitly defer retry with the persistence decision.

## 2. Invariant analysis

- The dependency direction is internally consistent. The shared fixture imports PyRolyze core APIs, and its subprocess import guard blocks toolkit and GRIP packages. The Qt fixture injects its native adapter. The planned wheel metadata check remains appropriate. [`probe/shared_probe.py` lines 4–8, `probe/test_probe.py` lines 11–30, `probe/qt_probe.py` lines 242–255.]
- The accepted animation outcomes remain intact in the draft. Eligibility begins after exact marker paint, the receiving outline is identifiable at zero fill alpha, and the geometry comparison uses outer pane allocations and divider bounds. The accepted outcome is scoped to the animation design and tests. No broader supersession is claimed. [`MagicTabsDropPreview-RemPlan.md` lines 5–17, `PyRolyzeExtensionsDockingDesign.md` lines 130–146 and 191–192.]
- The initial synthetic probe measures an inner tab widget against a preview, while the later native Qt case compares the outer pane and divider like-for-like. The draft acknowledges the first mismatch and supplies the later right-edge evidence. Exact insertion gaps, other split edges, repeated splits, and cross-window drag remain fixture work. [`PyRolyzeExtensionsDockingDesign.md` lines 209–216 and 228–238, `probe/verify_drag.py` lines 89–114.]
- The keyed mount route preserves app-owned content in the observed moves and supports one native window component per detached tab. It provides a feasible local route for the production outlet, with native widget continuity independent of tab identity. [`probe/shared_probe.py` lines 181–189, `probe/qt_probe.py` lines 145–164 and 288–342.]

## 3. Risks and next action

The first Qt prototype still needs to exercise full insertion-gap rendering, all split edges, keyboard focus, and the adapter contract across responsive projection changes. Other native backends and operating-system cross-window interaction remain qualification work. The next action is one scoped draft revision specifying the missing exchanges and lifecycle pairs, with closure walkthroughs against the same Qt evidence and later regression cases for each affected seam.
