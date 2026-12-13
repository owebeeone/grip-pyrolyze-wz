# Magic Tabs adapter and tab lifecycle interface — CONSISTENCY RE-REVIEW

**Review object:** `PyRolyzeExtensionsDockingDesign.md` at `530d5e1dfc609c4b490f7f236510a88f960e3f32`, revised from `a2a036699ce8ad4eb9d9dcf863dbe17f3b709d3e`.  
**Date:** 2026-12-13  
**Verdict: GO for the scoped draft.** All ten prior Consistency findings close at the design level. One bounded P3 clarification remains. No new architectural root emerged.

## Evidence and scope

I read the committed diff, the revised design, and `MagicTabsInterface-RemPlan.md` lines 5–19. I checked the corrected Qt evidence wording against `probe/verify_drag.py` lines 38–106. The isolated snapshot returned the reviewed SHA and an empty `git status --short` at both boundaries. No tests ran.

The revision uses the existing Qt probe route and defines the responsibilities needed to carry it into the shared interface. The requirements and dependency direction are unchanged. Production packages, the probe, and native qualification remain outside the editable scope. This verdict covers the draft contract and its closure cases. Production API freeze and native qualification remain separate gates.

## Prior finding closure

Line references below are to the revised design unless otherwise specified.

| Finding | Status | Counterexample replay |
| --- | --- | --- |
| P2-1 · Painted release | Closed | A painted cue cannot authorize B while B is queued. The adapter rechecks the original widgets and host, and the controller verifies and consumes the release once. Replacing the host or geometry invalidates the old cue. Lines 144–159 and 213–216. |
| P2-2 · Native selection | Closed | A keyboard action during reorder captures the attached page’s ID. Incidental signals are suppressed, and delayed selection applications lose to newer user input or projection. Lines 49–51 and 213. |
| P2-3 · Adapter attachment | Closed | Two workbenches can use matching local IDs with separate registrations and binding keys. Disposal invalidates one attachment before teardown, so queued native input cannot reach a live controller through it. Lines 49, 83–89, and 213. |
| P2-4 · Optional outlet | Closed | Detach without an outlet leaves placement intact. A rejected re-dock keeps the current window, and a late close from its predecessor cannot affect it. Lines 53, 144, and 213. |
| P2-5 · Open outcome | Closed | Identical descriptors may open as distinct tabs, each with its own returned ID. A rejected placement or bind returns a reason to the originating caller and emits no commit. Lines 77, 83, 87–93, and 213. |
| P2-6 · Tab metadata | Closed | The binding supplies title and optional context. The chooser uses stable IDs as a visible and accessible fallback for otherwise ambiguous entries. Lines 89 and 217. |
| P2-7 · Presentation feed | Closed | Activating either already-selected pane tab updates the workbench-wide active ID. The adapter observes narrow and expanded projections through its own subscription. Resize alone emits no docking commit. Lines 77–81, 126–129, and 213–214. |
| P2-8 · Cleanup callbacks | Closed | Logical close reports bookkeeping after retirement. Resource release waits for the last actual or scheduled consumer, including a preview. Never-mounted and aborted bindings have retirement rules, and old-host unmount cannot release a live binding. Lines 93–101 and 213. |
| P3-1 · Qt evidence wording | Closed | The write-up identifies direct same-turn injection for the paint race and window-level Qt Test delivery for ordinary drag and Escape. Line 250 and `probe/verify_drag.py` lines 38–106. |
| P3-2 · Placeholder retry | Closed | Retry is an action on the existing tab ID. Failure retains the placeholder, and success replaces only its binding and metadata while preserving placement, selection, and link identity. Lines 94–99 and 213. |

## Changed-range analysis

Lines 47–53 establish workbench ownership of native registrations and close requests. Lines 68–101 define controller publication, app outcomes, and binding cleanup. Lines 144–150 give the native release its own handoff while preserving the accepted zero-alpha, exact-outline, and geometry rules at lines 153–159. Lines 213 and 250 add fixture cases and correct the evidence description. The revision adds no dependency or infrastructure prerequisite.

### [P3-3] Omitted open placement has no fallback when the app supplies no rule

Line 93 allows open to omit placement and use the default rule. Lines 114 and 118 make the initial placement rule optional and opt-in. An app with two eligible regions and no initial rule has no documented outcome for `open(descriptor)` without a placement. Explicit placement remains available. Define a deterministic fallback or a rejection reason, then walk through that two-region case and verify the declared outcome.

The draft can proceed to the planned fixture work. The runtime completion boundary and broader backend behavior remain to be exercised there.
