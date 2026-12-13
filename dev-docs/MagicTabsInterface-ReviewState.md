# Magic Tabs adapter and tab lifecycle interfaces — STATE-AXIS REVIEW

**Review object:** `PyRolyzeExtensionsDockingDesign.md` at `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e`, proposed implementation design and test strategy.  
**Baseline:** Single isolated design and probe repository at `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e`. The controlling draft was read with `git show <SHA>:PyRolyzeExtensionsDockingDesign.md`.  
**Date:** 2026-12-13  
**Axis:** State and lifecycle invariants under failure, reentrancy, remount, and disposal. Independent, adversarial, read-only. The other axis runs in parallel. This report relies solely on this review’s evidence. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Six P2 findings block. I pre-commit to GO on a revision that resolves P2-1 through P2-6 as specified.

---

## 0. Evidence base

- `PyRolyzeExtensionsDockingDesign.md`, lines 9–33, 39–86, 104–115, 123–152, and 154–249. These cover authority, ownership, binding, responsive projection, native routing, and the fixture and probe results.
- `probe/shared_probe.py`, lines 11–17, 94–112, and 162–189. The fixture preloads tab definitions, publishes logical changes synchronously, and renders live content by stable key.
- `probe/qt_probe.py`, lines 20–51, 133–174, and 217–344. The fixture queues native selection, routes floating close directly to re-dock, and flushes the event loop between moves and close assertions. Its second top-level window is a plain peer. `probe/test_probe.py`, lines 11–53, establishes what the automated entry points check.
- `probe/qt_drag_probe.py`, lines 85–157, and `probe/verify_drag.py`, lines 20–120, document the drag callback path and the existing same-turn paint check. `MagicTabsDropPreview-RemPlan.md`, lines 5–17, records the accepted animation scope.
- `MagicTabsInterfaceReviewBrief.md`, lines 3–18, the workspace `AGENTS.md` and `AGENTS_GWZ.md`, and the review-loop skill establish process and scope. `git rev-parse HEAD` returned the baseline SHA at both ends. `git status --short` was empty both times. Evidence comprises source inspection and paper traces. Probe results are taken from the draft and inspected assertions.

## Problem, requirement provenance, and scope

The user authorized review of the adapter and tab lifetime interfaces after the Qt feasibility probe. The required boundary keeps core independent of native backends and GRIP, places native adapters in backend packages, and lets the app supply the floating outlet and tab context. Stable tab state through host moves, original-widget hit-testing, and exact painted feedback are explicit requirements. The binding table also promises placeholder retry, rollback on open failure, and exactly-once release. The findings below concern missing transitions and ownership rules behind those promises.

The supported Qt Transactional route provides concrete evidence for keyed content surviving a native remount, app-owned floating outlets, and successful re-dock. The fixture preloads its tab definitions, leaves its peer without a second controller, and flushes between lifecycle actions. Those limits leave the failure cases below unverified. They establish no prerequisite to alter PyRolyze runtime APIs, toolkits, or GRIP. In particular, P2-3 requires defining the retirement condition at the lifecycle boundary. The draft and fixture leave the existing runtime mechanism for observing that condition open for implementation validation.

The lane owner may revise the draft and review artifacts. PyRolyze, Qt, AppKit, Tk, GRIP, Admin, and the probe are reference material. The remedies stay within the controller, binding, and adapter contracts. They require no adoption of the candidate persistence requirements or changes to the accepted animation behavior.

## 1. Findings

### [P2-1] The binding contract leaves the tab ID namespace implicit

**Location and invariant.** Draft lines 43–45, 63–82, and 166–167. Each controller owns one record and placement per live tab ID. Independent workbenches must also keep their contexts and mounts separate.

**Counterexample and impact.** Open `inspector` twice in one controller. The open rule validates placement before calling the factory. A second valid placement can therefore reach a factory that keys context by `inspector`, where it can overwrite the live registration before the controller detects a conflict. In a second scenario, workbenches A and B each open `inspector` under one root and share a plugin host. Both binding requests carry the same ID and neither explicitly establishes the workbench scope. A shared registry following the draft’s “hold the binding by tab ID” rule can replace A’s context with B’s, then retire B’s when A closes.

**Correction and closure.** Define IDs as unique within the controller and establish workbench scope for binding, mount routing, and cleanup. A controller-scoped factory or an explicit workbench identity suffices. Check live ID collisions before invoking the factory and define how duplicate IDs in a restore input are rejected before either conflicting entry binds. Verify both collision paths leave the original binding and arrangement intact. In one root, open and float the same ID from two workbenches that share a plugin host, then close one. Check distinct contexts, correct native owners, and an intact binding in the surviving workbench.

### [P2-2] Commands have no reentrancy rule across app callbacks and commit delivery

**Location and invariant.** Draft lines 69–84. The controller must validate and publish complete arrangements in command order, preserve intervening commits, and reject mutations after disposal. UI-thread scheduling still allows synchronous callbacks to reenter the controller.

**Counterexample and impact.** An open validates region R and calls the app factory. The factory synchronously disposes the workbench, then returns a successful binding. A continuation based on the initial validation can publish into the disposed controller. Separately, observer 1 dispatches commit B while receiving commit A. With immediate nested delivery, observer 2 can receive B before A and leave its GRIP output at the older arrangement. A read-only notification can also make observer 2 read B twice.

**Correction and closure.** Define when nested mutations are rejected or scheduled, when an open attempt becomes invalid, and how each committed snapshot reaches subscribers in order. Honor the reported dispatch outcome under the chosen rule. Have a factory attempt a nested mutation and disposal, then return a binding. Verify the documented outcome, no publication after disposal, and correct cleanup of any aborted binding. Have the first observer submit B during A and verify every continuing observer sees A and B in order if B is accepted.

### [P2-3] Binding retirement has no completion condition for coalesced renders

**Location and invariant.** Draft lines 63–64, 77–84, and 187–190. Magic Tabs owes one release per successful binding. Release must happen after every presentation using that binding has unmounted or after the runtime establishes that none can mount.

**Counterexample and impact.** Open a tab successfully and close it before the first render. The runtime can skip its view entirely, so a release tied to that view’s unmount never runs. An aborted open after a successful bind has the same issue. Conversely, after a detach or responsive remount, a delayed unmount from the old host does not establish that the current presentation is gone. A close and reopen of the same ID before reconciliation can also preserve a keyed view or let cleanup for the old binding affect its replacement.

**Correction and closure.** Define retirement per successful binding. Cover presentations that never mounted, presentations still queued, and terminal removal after a move. Distinguish releasing an abandoned successful bind from notifying the app of a real logical close. If an ID can be reused before retirement completes, distinguish binding lifetimes in rendering and cleanup. Deferring reuse is also sufficient. Verify aborted open, open and close before the first render, move and close in one render turn with the old unmount delivered late, and dispose with mounted and never-mounted tabs. Assert one release per binding, after its final use, and no release for a move alone.

### [P2-4] A restored placeholder has no retry transition

**Location and invariant.** Draft lines 63–64 and 75–86. The restore contract promises the app can retry an unavailable tool while preserving its recorded identity and descriptor. The binding table otherwise retains the original binding for the record’s lifetime.

**Counterexample and impact.** Restore an unavailable Inspector as a placeholder, move it, then make the plugin available. A new open with its saved ID collides with the live record. Closing and reopening it is a real logical close and can lose its current placement, selection, and incoming links. No defined operation replaces the content of the existing record, so the promised recovery can remain stuck.

**Correction and closure.** Define an operation on the existing placeholder that retries binding with the stored descriptor. A failed retry preserves the placeholder and context graph. Success substitutes the binding on the same record and retires any resource-owning placeholder under the normal retirement rule. Keep the choice of when to retry with the app. Restore and move an unavailable source tab that has a follower. Force one retry failure, then install the tool and retry successfully. Verify the same ID, current placement and selection, preserved follower reference under the app’s link policy, and one release for each successful resource-owning binding when retired.

### [P2-5] Floating close lacks a current-host check and a defined disposition on rejection

**Location and invariant.** Draft lines 17, 43–47, 69–73, 113, and 172–178. A floating close is a request from the currently installed floating presentation. The adapter owns native callback provenance and window disposition. The controller and app policy own the logical transition.

**Counterexample and impact.** Float tab T in F1, re-dock it, then float it in F2. A queued close from F1 arrives carrying T’s stable ID. Checking only that T is live and floating accepts the stale close and can re-dock or close F2. A valid F2 close can also request re-dock into a region removed by resize. If the action is rejected and native close still destroys F2, the model retains a floating record with no window. The fixture’s successful direct re-dock callback does not decide either case. (`probe/qt_probe.py`, lines 145–151 and 309–341.)

**Correction and closure.** Bind the request to the currently installed floating presentation and invalidate it when that host is replaced or disposed. Define how the adapter holds, keeps, or removes the native host according to the application policy and dispatch outcome. Programmatic host removal must leave the logical close decision settled. Test F1’s delayed close after F2 mounts, rejection of a current close with an invalid re-dock destination, successful re-dock, and ordinary close while floating. Check that a rejected request leaves a usable host, re-dock preserves the binding, and ordinary close retires it once.

### [P2-6] Responsive projection has no authoritative update for the workbench’s active tab

**Location and invariant.** Draft lines 20–23, 41, 69–73, 108–115, and 166–171. Requirement 13 preserves the active tab across resize. The responsive text refers to a single active ID, while the state interface defines selection per region without defining what changes the workbench-wide active ID.

**Counterexample and impact.** The wide layout shows A selected in the left pane and B selected in the right pane. The user activates B by clicking its already-selected tab. Per-region selections are identical before and after the click, so a controller working from the specified arrangement can report no change. Shrinking to one pane from the same arrangement then has to choose between A and B without the information needed to preserve the user’s active tool.

**Correction and closure.** Identify the owner of the active tab ID and define how user activation and app selection update it, including activation of an already-selected tab. Specify how responsive projection reads it and how applying native selection avoids echoing an activation. Run both activation orders with identical pane selections. Shrink to one pane and grow back. Each run must preserve the last active tab and the remembered wide placements. Native selection echoes must leave the active tab intact.

## 2. Invariant analysis

- **Bind failure and rollback.** The open contract assigns partial-resource cleanup to the factory when it returns a failure and withholds the logical record until binding succeeds. That division holds for an ordinary synchronous failure. P2-2 covers an invalidated attempt that returns a successful binding, and P2-3 covers release of that binding.
- **Follower before source.** The app has the saved IDs and descriptors before binding and owns the link graph. It can establish a source entry from those descriptors before rendering the source, then resolve tool data reactively as allowed by the bind contract. This trace establishes no need for core to order plugins, interpret descriptors, or add a graph API. Placeholder replacement must preserve that source reference under the app’s policy.
- **Moves and responsive remounts.** One logical binding and a retargeted mount are consistent with the probe’s edit and context retention across split, detach, and re-dock. Removing closed tabs from every remembered profile prevents resize from resurrecting a closed record. Native host changes require callback invalidation and retirement rules at the boundaries identified above.
- **Preview and failed release.** The original-widget geometry and exact painted cue checks already prevent a queued or stale cue from committing. The review found no state-lifecycle reason to revisit the accepted animation behavior.

## 3. Risks and next action

Actual render completion and native close behavior remain to be verified in the Qt Transactional fixture. The existing evidence establishes successful host moves and leaves responsive remount, callback ordering, and resource retirement for the closure cases above. Revise the draft’s lifecycle and adapter contracts against P2-1 through P2-6, then rerun this review on the revised snapshot.
