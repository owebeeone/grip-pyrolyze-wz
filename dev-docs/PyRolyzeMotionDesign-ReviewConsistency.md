# PyRolyzeMotionDesign — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/PyRolyzeMotionDesign.md`, uncommitted, SHA256 `73AEAF08D0CE3061D664BFCCDA5F20A54C776A09D0AEE1900C08F184FB034376`  
**Baseline:** `PyRolyzeMotionDesign-Snapshot.md` tuple, root `a3318dc`, core `4a7199a`, Qt `dc4a091`, Tk `903e316`, AppKit `a2da63d`. Member sources read at HEAD.  
**Date:** 2026-12-13  
**Axis:** Consistency and Surface. Independent, adversarial, read-only. No reliance on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P2 findings block. One architectural root cause, policy resolution and propagation. The other finding concerns test applicability. I pre-commit to GO on a revision resolving P2-1 and P2-2 as specified.

---

## 0. Evidence base

Verified root HEAD, all eight file digests and four member HEADs before and after inspection. Read author API lines 19–137 cold, then the remaining draft, workspace rules and review-loop skill. Inspected `motion_checks.py` 1–78, `motion_common.py` 113 and `appkit_motion.py` 59–138. Used `git show` and `git grep` at HEAD for core context sources below, backend `native_host.py` mount signatures and generated widget declarations. No builds, tests or writes.

## Problem, requirement provenance, and scope

The operator requests concrete proposed syntax and testable minimums informed by three native probes. The probes demonstrate motion in manually controlled geometry. They cannot establish automatic policy propagation or native layout ownership. Corrections belong solely in the design. Existing state, authored overrides and generated keyword conventions offer localized routes. No dependency changes or production work are prerequisites. The research document was outside the frozen evidence set.

## 1. Findings

### [P2-1] The policy contract conflates two context mechanisms

Draft 17, 27–70, 132–135. The proposed resolver must preserve restrictive ancestors and live changes. `runtime/app_context.py` 44–68 makes `provide` single-assignment. `hooks.py` 189–200 and `runtime/direct.py` 688–718 distinguish authored reads from store reads. Mount with only the shown store configuration, then read the authored key. It can raise `LookupError`. Reading only the store misses subtree changes. Re-providing raises, and mutating the same value defeats identity-based change detection (`runtime/_equality.py` 15–25). An inner NORMAL policy can shadow a REDUCED ancestor. `None` falls through in `context_state_lcm/override_lookup.py` 138–158 but becomes a provider value in `direct.py` 1391–1426.

Specify one effective-policy path, including absent-key defaults, immutable state-driven replacement, reactive consumption, restrictive ancestor composition and a portable non-`None` override contract. Show the root-to-descendant update syntax. Trace both execution modes through missing policy, configured root, nested restriction, attempted relaxation, live replacement during movement and scope removal. Require identical results and specify invalid `None` handling. Architectural root cause.

### [P2-2] Universal acceptance conflicts with optional capabilities

Draft 5–17, 109, 123–135, 153–157. A background-only label cannot demonstrate button activation or keyed reflow. An easing-only layout cannot interrupt a spring highlight. Applying every case literally prevents registration of expressly permitted subsets. Assign acceptance cases to claimed effects and identify cross-effect prerequisites. Verify that background-only, button-only and easing-only registrations each have satisfiable gates while combined implementations retain interruption coverage. Bounded specification correction.

### [P3-1] Preset defaults remain ambiguous

Draft 38–43, 59–64, 127–129. Authors cannot infer which curve `Motion.DEFAULT` selects for Tk or the default mode of `MotionPolicy()`. State constructor defaults and map each family preset to its equivalent explicit recipe. Compare omitted, DEFAULT, explicit and OFF under an enabled scope.

## 2. Invariant analysis

**Surface walkthrough.** Mount, opt in, override and disable are discoverable. Live replacement failed at P2-1. Generated signatures support keyword-only missing sentinels and the illustrated callbacks. Registration separates unsupported author keywords from runtime fallback. The draft appropriately limits claims about AppKit presentation hit testing and native placement.

## 3. Risks and next action

Native box/grid behavior and system preference integration remain experimental. Revise the policy contract and acceptance applicability together, then re-review the frozen draft. No implementation acceptance follows.
