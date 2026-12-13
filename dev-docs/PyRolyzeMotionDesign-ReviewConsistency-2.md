# PyRolyzeMotionDesign — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/PyRolyzeMotionDesign.md`, uncommitted, SHA256 `9A178E6F3E46B0DA350F29438093CC20C43DFE36FCDEBD58F4A386C696ADD344`  
**Baseline:** `PyRolyzeMotionDesign-Snapshot-2.md` tuple, root `a3318dc`, core `4a7199a`, Qt `dc4a091`, Tk `903e316`, AppKit `a2da63d`. Member sources read at HEAD.  
**Date:** 2026-12-13  
**Axis:** Consistency and Surface. Independent, adversarial, read-only replacement reviewer. No reliance on the parallel review. Filed verbatim by the lane owner.

**Verdict: GO** — all inherited findings closed. One new advisory documentation finding. Design only.

---

## 0. Evidence base

Verified root HEAD, eight digests and four member HEADs before and after inspection. Read author API 46–212 cold, remaining draft, draft 1, prior Consistency report, remediation plan, workspace rules and review-loop skill. Inspected `motion_checks.py` 1–78, `appkit_motion.py` 59–140 and member sources below using `git show` and `git grep`. No execution or writes.

## Problem, requirement provenance, and scope

The operator requests concrete proposed syntax and testable minimums across three backends. Custom placement demonstrates feasibility but cannot establish native layout ownership or policy propagation. Existing state setters, context scopes and generated signatures support localized proposals. Only design remediation is authorized. No new infrastructure prerequisite or production acceptance follows. Research and run logs were outside the frozen tuple.

## 1. Findings

### [P3-2] Tk example omits one input from its row description

Lines 150–153 and 176. Supplying only the listed `id`, `title` and `open` members causes `row.colour` lookup to fail before motion binding. Document the Tk-specific colour member. Walk the example with a row constructed from the revised description and change its colour.

## 2. Invariant analysis

**Surface walkthrough.** Seed once, enable locally, reduce, restore and disable are discoverable. Qt `native_host.py` 308 and generated facades Qt 6118, Tk 622 and AppKit 75 support the illustrated existing argument conventions. Registration gates new typed keywords. Runtime fallback preserves committed targets.

Core `hooks.py` 40, 189, `runtime/app_context.py` 54, `runtime/direct.py` 1391 and `context_state_lcm/override_lookup.py` 138–158 confirm why the proposed resolver must distinguish store provision, authored overrides and null handling.

## 3. Risks and next action

Native layout and system preference integration remain unverified. Merge this design verdict with the independent axis.

## Prior-finding closure table

Replacement reviewer independently retraced each original counterexample.

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P2-1 | Define policy propagation | 118–146. Both modes start off when absent, accept a static baseline, reject null before divergence, preserve ancestor restriction through nested NORMAL, refresh clean consumers on replacement and restore baseline on scope removal. | Closed |
| P2-2 | Gate by effect | 5–17. Stationary colour reversal, button input and easing-only reflow stand independently. Combined spring and colour retain interruption coverage. | Closed |
| P3-1 | Specify presets | 54–58, 102–116. Under spring, omission keeps spring, DEFAULT selects ease, explicit spring retains spring and OFF disables interpolation. | Closed |

## Changed-range analysis

Draft 1 comparison shows scoped acceptance, focus fallback, mount retirement, defaults, state replacement and resolver parity additions. Same-key reinsertion now requires fresh state and rejects stale callbacks. Examples and evidence retain their earlier limits. P3-2 predates remediation. **No new architectural root cause.**
