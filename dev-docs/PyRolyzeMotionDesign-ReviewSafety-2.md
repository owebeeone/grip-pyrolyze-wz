# PyRolyzeMotionDesign — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/PyRolyzeMotionDesign.md`, uncommitted SHA256 `9A178E6F3E46B0DA350F29438093CC20C43DFE36FCDEBD58F4A386C696ADD344`  
**Baseline:** Exact root, probe hashes and four member revisions in `PyRolyzeMotionDesign-Snapshot-2.md`. Core inspected via `git show HEAD:` and `git grep` at HEAD.  
**Date:** 2026-12-13  
**Axis:** Runtime correctness, lifecycle, input, accessibility and evidence limits. Independent, adversarial, read-only replacement reviewer. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — Both inherited findings closed. No new findings. Design only.

---

## 0. Evidence base

Read workspace instructions, review-loop skill, entire corrected draft, archived draft 1, prior Safety review and remediation plan. Inspected Windows keyed loops, placement and checks, `motion_common.py` lines 61–148, `appkit_motion.py` lines 75–144, core `mount_reconciler.py` lines 262–296 and 398–421 and `direct.py` lines 4581–4625. Root HEAD, eight file hashes and four member HEADs matched at start and end using `git rev-parse`, `Get-FileHash` and GWZ. No tests or measurements rerun.

## Problem, requirement provenance, and scope

The user requested testable minimums and concrete PyRolyze syntax for native motion. Windows probes retain exiting keys, while core disposes removed nodes. AppKit’s reported presentation misses demonstrate why visible input requires its own gate. Immediate removal and direct placement remain viable alternatives within the proposal. Only the design is editable by the owner. No new infrastructure, generic context changes or production implementation are prerequisites.

## 2. Invariant analysis

Lines 21–44 distinguish surviving mounts from reused identifiers and invalidate superseded writes. Owner closure discards outstanding visuals and callbacks. Lines 109–146 prevent nested NORMAL or explicit spring from weakening REDUCED or INSTANT, including unchanged descendants. Scope removal restores inherited policy, and null rejection precedes generic handling. Lines 9–17 permit stationary background reversal and easing-only tests independently. Runtime fallback settles unavailable effects without delaying commands.

## 3. Risks and next action

Qt disables native placement, Tk uses `place`, and AppKit calls `performClick_` after settling. Physical input during reflow, exit accessibility and live system preferences remain unverified. Merge this design-only verdict.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
| --- | --- | --- | --- |
| P2-1 | Bound continuity to retained mounts | Replacement reviewer retraced edited A → absence → new A before exit → drain callbacks. Lines 29–44 require fresh state, one new action and no stale writes or disposal. | Closed |
| P3-1 | Permit focus fallback | Replacement reviewer retraced focused removal with an eligible sibling and with no target. Line 23 requires transfer or host fallback/clearing and excludes exit input. | Closed |

## Changed-range analysis

Compared with draft 1, lines 5–44 narrow route gates and define lifetime and focus. Lines 54–146 add defaults, state replacement, restrictive inheritance and parity traces. Generated examples and evidence retain their earlier limits. Changes fit the dispositions. **No new architectural root cause identified.**
