# Combined Magic Tabs delivery remediation round 2 — State-axis review

**Review object:** Shared Magic Tabs controller, Qt, Tk and AppKit adapters and fixtures, and the opt-in Admin Inspector pilot at the pinned revisions below. The controlling DRAFT is `dev-docs/PyRolyzeExtensionsDockingDesign.md`, marked “Proposed implementation design and test strategy.”

**Baseline:** The delivery baseline and prior reviewed revision for each component are recorded below. I compared both ranges with Git and inspected the source in the verified clean snapshots.

**Date:** 2026-12-13

**Axis:** State and lifecycle correctness under resize, reentrancy, retirement, and native input. Independent, adversarial, read-only. The other axis runs in parallel. This report relies on evidence gathered independently. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Five P2 findings block. One is a new architectural root cause. I pre-commit to GO on a revision that resolves P2-1 through P2-5 as specified.

---

## 0. Evidence base

| Component | Delivery baseline | Prior reviewed | Round 2 reviewed |
| --- | --- | --- | --- |
| Core | `7ee3148645933e3196b89ff05d7f740f5330f370` | `9b33087593fdb1ea67c124748697b46f1d1a4fdc` | `96e8a56b4f07cf322dbbe5c2b58c5510cfedf18a` |
| Qt | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` | `91510f336f85a62cab51a370435e88517382d478` | `cb43e61db9a50485c2a2a741cbb92ecb9f88a1d4` |
| Tk | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` | `7e12459eb8eb0cbbf44548ae0661ef8afb8908ed` | `f40fd7a086f39ec710f984f0053a54e7c363a356` |
| AppKit | `39a6f69989580f511ee7265393dbd1cf93eabf25` | `ca7f17ba7fb3784132cd4487f921b12eb6e00916` | `91e303bd6d4a75325fc4454964eb3f2089b613a1` |
| Admin | `e35e43f18767bd76f932ce07b14b54e6de31e29a` | `a3b5706f014287e9dabe3705934ca08eb394a326` | `a3b5706f014287e9dabe3705934ca08eb394a326` |
| Design | New document snapshot | `5cd08d55585d2a7b07f8f786bbdb8e74b1f7b3b9` | `c8fbafd6e0128a82208411a1b302a118345ec1e8` |

- `git rev-parse HEAD` matched all six pins before and after the review. All six `git status --porcelain=v1 --untracked-files=all` results were empty at both checks. `git diff --check` passed for the five implementation ranges since the prior review. It flagged Markdown hard breaks in the filed first-round reports in the design range.
- Authority read included the review-loop skill, the governing workspace and member instructions, the delivery brief, the prior State report, the remediation plan, and the controlling draft’s Requirements, Workbench state interface, Tab binding interface, Responsive layouts, Native release handoff, and Edge split design.
- Code inspected included core `src/pyrolyze/magic_tabs/_workbench.py:117–510`, `_responsive.py:18–138`, `_view.py:9–40`, and `drag.py:44–111`. Native code included Tk `src/pyrolyze_tk/extensions/_tab_docking.py:136–299`, AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:255–403`, and Qt `src/pyrolyze_qt6/extensions/_tab_chooser.py:12–97`. I also traced Admin `src/gyldan_admin/shell/desktop.py:393–454` and `magic_tabs_inspector.py:12–34`.
- The prescribed no-cache gates passed with the supplied interpreters and pinned source paths. Core passed **14** tests, Tk on Aqua **13**, AppKit **10**, and Qt offscreen **15** on rerun. The first Qt run timed out in the `pointer_selection` subprocess after 25 seconds and passed 14 other cases. That timeout did not recur on a separate rerun of the full Qt gate. I inspected the Admin pilot and its fixture without rerunning its gate.
- Additional probes ran in memory. The AppKit probe used the mounted native fixture and sent real `NSEvent` objects. Tk probes used realized Aqua widgets, native `winfo_containing`, and the production press, hover, and release handlers. Core probes used `DockDrag` and public workbench commands.

## Problem, requirement provenance, and scope

The operator authorized Qt edge splits, the crowded-tab chooser and responsive layouts, one existing Admin Inspector pilot, AppKit and Tk parity, and one combined review with remediation of its blockers. The draft requires exact, visible release cues measured against the original native widgets, stable identity and binding, remembered responsive placements, and separate committed and presentation feeds. The second round repairs several original counterexamples. The remaining failures allow native releases through foreground controls or against a hidden cue, discard a successful split after resize, or publish temporary projection geometry on the committed feed.

Each fix belongs in the responsible Magic Tabs controller or adapter. AppKit already checks actual strip identity for presses and clicks. Tk already exposes native hit and stacking information. An Aqua feasibility probe lowered a preview frame, queried `winfo_containing`, and lifted the frame again without an event-loop turn. The query distinguished the notebook from an unrelated foreground button. The controller already supports publishing separate committed and presentation arrangements for selection. These existing routes support bounded fixes without a new dependency, generic host change, or a second layer of validation by the app. The emergency split requires a defined transition within the shared responsive model.

The Admin pilot and its fixture are part of the reviewed tuple. Generic native hosts, GRIP, GyldanDB, other Admin tools, desktop persistence, and release infrastructure are reference-only. No external prerequisite or separate external blocker was established. The operator-approved AppKit nested root-shutdown deferral retains its recorded disposition.

## 1. Findings

### [P2-1] AppKit accepts a strip insertion through a foreground control inside the target pane

AppKit `src/pyrolyze_appkit/extensions/_tab_docking.py:280–314,349–380` accepts any native hit descended from a registered pane. It then uses strip geometry even when the hit belongs to an unrelated control covering the strip. Requirements 5 and 8 and the Native release handoff assign eligibility to the AppKit adapter and require the original native hit for the surface used by the proposal.

In the mounted fixture, drag Inspector from left into the right strip and wait for `marker.painted`. Add an `NSButton` above that location as a sibling of the right strip inside the same pane. The native content hit test returned the button. The button was a descendant of the pane and outside the strip subtree. Mouse-up and deferred delivery still moved Inspector to the right before Resident.

Require an insertion to resolve through the live registered strip. Retain pane-level native hits for eligible edges. Use the same check on hover, release, and deferred delivery. The closure test should add a pane-local cover before hover, after paint, and after mouse-up. Each obstruction must cancel, and removing the cover must allow exactly one move. This is a bounded correction to prior State P2-6.

### [P2-2] Tk acknowledges a fully clipped insertion marker

Tk `src/pyrolyze_tk/extensions/_tab_docking.py:194–229,260–299` checks clipping for split cues. Insertion cues return eligible immediately, and mapped marker geometry can acknowledge a line that the ancestor clips entirely. Requirements 6 and 8 and Drop preview animation require the exact cue to be visible before release. Tk owns this check.

Place a 450-pixel surface inside a 60-pixel-wide clipping ancestor and realize two vertically stacked notebooks. At the release point `(270, 316)`, native hit testing returned the destination notebook. The resolved insertion line was `(203, 306, 3, 20)`, wholly outside the ancestor’s left boundary at `250`. A native hit on the line returned the outer toplevel. After idle, Tk still acknowledged the cue and committed the move before the first destination tab.

Check actual clipping of the required marker rectangles for every cue type at acknowledgment and release. The closure test should reject an insertion whose pointer remains over the notebook while its line is clipped, then accept the same proposal once the line is visible. Keep the existing clipped-split control. This is a bounded extension of the visibility correction made for prior State P2-7.

### [P2-3] Tk accepts a release through an unrelated foreground control inside the workbench

Tk `src/pyrolyze_tk/extensions/_tab_docking.py:161–169,194–213` reduces the result of `winfo_containing` to workbench-root membership. It selects the target pane by rectangle afterward. This allows an unrelated foreground control belonging to the workbench to stand in for the original target widget. Requirements 5 and 8 and the Native release handoff assign this validation to Tk.

Paint an insertion cue over the right notebook. Place and raise a `ttk.Button` directly under the release point as a child of the workbench root and a sibling of the target pane. `winfo_containing` returned that exact button. The production release path committed the move to the right notebook anyway.

Resolve the foremost native hit to the registered pane or strip appropriate to the proposal and exclude the preview frames from eligibility. The existing native hit path supports this correction. The closure test should show that the control blocks the proposal before hover and invalidates it after paint, that removing the control permits one commit, and that the cue itself preserves the target under a stationary pointer. This is a bounded adapter correction, independent of whether the cue itself is clipped.

### [P2-4] A fitting split committed from the emergency projection disappears on the next resize

Core `src/pyrolyze/magic_tabs/_responsive.py:72–89,126–138` and `_workbench.py:253–273` allow a split from the emergency single pane. The controller commits and presents the new tree, but the responsive model remains in emergency mode and continues testing only the old saved split. Requirements 9 and 13 and Responsive layouts items 2–4 require a successful edit to belong to a remembered responsive arrangement.

Split the narrow `single` pane horizontally at `300 × 240`. Shrink to `90 × 300`, which correctly projects one emergency pane. Make a below-edge drop through `DockDrag` on that pane. Both proposed panes measured `90 × 148` and the release returned `Applied`. Report `90 × 301`. The presentation reverted to `single` while the committed snapshot still named `single.split-2`. Grow to `300 × 301` and the old horizontal `single.split-1` returns. The successful vertical split has no responsive recovery path.

Give a fitting edit from the emergency pane an explicit transition into the appropriate remembered profile and evaluate that edited tree on the next extent. Preserve other profiles and existing tab bindings. The closure test should commit an orthogonal split that fits in the emergency geometry, apply a one-pixel resize that still fits, visit another variant, and return to the edited profile. Assert the same split ID, bindings, and active tab throughout applicable extents, with one docking commit. This is a **new architectural root cause** introduced by adding an emergency presentation without defining where an accepted edit to it lives.

### [P2-5] Closing a tab publishes the temporary projection as the committed layout

Core `src/pyrolyze/magic_tabs/_workbench.py:303–333,420–426` constructs a close entirely from `_presentation` and publishes it to both feeds. The Workbench state interface gives the app an authoritative committed arrangement. Responsive layouts items 2–4 distinguish a logical close of one record from a deliberate edit to pane placement.

Open A in `left` and B then C in `right`. Shrink to `390 × 300`. The committed snapshot correctly retains `left` and `right` while the presentation shows `single`. Close the non-active B. The new committed snapshot moves both surviving tabs into `single`, though the command only closed B. Expanding to `680 × 300` makes the presentation show A in `left` and C in `right` again. The committed snapshot still shows both in `single`. An app consuming only the committed feed receives an unrequested move and no update when the original placement returns.

Apply removal to the committed and presented arrangements separately, keep activation consistent with the close fallback, and remove the closed ID from dormant profiles. The closure test should assert one close commit, unchanged committed pane IDs and placements for surviving tabs, correct narrow presentation, and exact wide restoration without a second commit. This is a retained controller defect in the same committed-versus-projected mutation boundary addressed for selection in the prior remediation. The separate-publication path added for selection shows the supported route.

## 2. Invariant analysis

- Resize-only transitions preserved snapshot identity, tab IDs, active ID, and binding identity in the original narrow-fallback sequence. A previously saved split returned when the extent fit again. P2-4 concerns a second, successful edit made while the emergency projection is active.
- A rejected Tk binding that pumped a resize still received the latest extent without an additional resize or docking commit. The disposed variant dropped the queued extent. Disposal from either observer feed cut off further live delivery, rejected nested commands, and delivered terminal state.
- A throwing committed-state observer no longer stranded a closed mounted tab. The continuing observer saw the close, the native tab unmounted, and both release and logical close ran once.
- Floating close followed the actual layout tree in the original reversed arrangement. An additional reversed, nested arrangement activated the selected tab in the first visible pane and retained that active ID after collapse.
- Crowded Tk notebooks retained all attached IDs even when slots were clipped. The native edge split painted and committed, and the core fixture rejected append through an unseen trailing slot. The successful single-use, early-release, and Escape controls exercised the normal release paths.
- The unchanged Admin pilot still passes the existing `TabEnv` into the shared binding while the outer Admin record owns taps and teardown. Source inspection found no new Admin state defect.

## 3. Risks and next action

The native counterexamples are macOS evidence. This review adds no qualification for other window systems or Direct Mode. The isolated Qt retry passed after one nonrecurring timeout.

Keep the checkpoint unaccepted and have the lane owner apply the review-loop cap to the architectural classification before dispatching any further correction. The affected implementation targets are the core, AppKit, and Tk `main` branches for the working Magic Tabs delivery. Release line and level remain unassigned.

## Prior-finding closure table

| Prior State ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Preserve a fitting emergency single pane and remember the narrow split. | Replayed a narrow split, shrink to 90, return to 300, visit wide, and shrink again. The narrow split returned at 300 with the same binding and ID. | Original closed. The new edit-from-emergency sequence fails in current P2-4. |
| P2-2 | Retain the latest extent while the controller is busy and clear it on disposal. | The mounted Tk factory resized from 680 to 390, pumped idle work, and rejected the bind. The narrow presentation arrived after unwinding. The disposal control remained terminal. | Closed. |
| P2-3 | Stop interrupted live delivery and publish terminal state. | Replayed disposal from the first projection observer and from the committed feed. Later presentation observers received only the terminal state and bindings retired once. | Closed. |
| P2-4 | Isolate committed-observer exceptions. | Replayed mounted Tk close with a throwing observer. Close returned `Applied`, the continuing observer saw empty state, and unmount, release, and logical close each ran once. | Closed. |
| P2-5 | Choose fallback in display tree order. | Replayed an active float close in the reversed arrangement. An additional nested and reversed arrangement retained the correct active tab after resize. | Closed. |
| P2-6 | Reject AppKit targets covered by a foremost native control at each handoff stage. | The original content-level cover canceled before hover, after paint, and after mouse-up. A pane-local sibling cover still allowed release. | Partially closed. Current P2-1. |
| P2-7 | Check full split-cue visibility and revalidate at release. | The original Tk ancestor clip canceled at resolve and when introduced after paint. Removing it allowed the split. An insertion with a completely clipped line still committed. | Original split case closed. Current P2-2 covers insertion. |
| P2-8 | Separate attached membership from measurable insertion slots. | The Aqua fixture measured fewer slots than attached tabs and committed the eligible edge. The core test rejected an insertion requiring an unseen trailing anchor. | Closed. |

## Changed-range analysis

Core added the emergency fallback, serialized pending extent and retirement, interrupted live delivery on disposal, isolated observer failures, selected fallback by tree order, added a per-tab tear-out flag, and split the committed and visible selection paths. Its shared drag model now distinguishes live membership from visible slots. P2-4 is the new architectural root cause in the emergency transition. P2-5 is the retained committed/projection root in an unchanged close path, adjacent to the round-2 selection correction.

AppKit added native hit testing and root, window, pane, and screen-point checks for deferred release. P2-1 is a bounded correction within that validation. Tk added marker containment and acknowledgment checks, native membership tracking, and chooser leave restoration. P2-2 and P2-3 are bounded adapter corrections for separate visibility and hit-ownership checks. Neither requires changing native host infrastructure.

Qt changed chooser preview restoration and its fixture. Admin has no remediation delta. The design delta records the previous verdict and adds its review materials. The inspected changes stayed within the authorized Magic Tabs components and their evidence.
