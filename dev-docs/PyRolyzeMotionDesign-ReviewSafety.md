# PyRolyzeMotionDesign — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/PyRolyzeMotionDesign.md`, uncommitted SHA256 `73AEAF08D0CE3061D664BFCCDA5F20A54C776A09D0AEE1900C08F184FB034376`, 2026-12-13  
**Baseline:** Exact tuple in `PyRolyzeMotionDesign-Snapshot.md`. Root `a3318dc296f1675fc1155d9a277d03b6d5719c27`, core `4a7199ae02a151facb8a4f61af89c1fbd3e80cb4`, Qt `dc4a0914b2ca3ca4f70637e2e239c4cf41f0515a`, Tk `903e316a993aa0ad710563554249784b8c67daa5`, AppKit `a2da63d2809f7f34a175d1b6ed488713847499cc`. Core inspected via `git show HEAD:` and `git grep` at HEAD.  
**Date:** 2026-12-13  
**Axis:** Runtime correctness, lifecycle, input, accessibility and evidence limits. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P2 blocks. One P3 remains. I pre-commit to GO on a revision that resolves P2-1 as specified.

---

## 0. Evidence base

Read root instructions, draft lines 1–172 and all seven frozen probe sources using `Get-Content`. Checked core `runtime/mount_reconciler.py` lines 262–296 and 398–421 and `runtime/direct.py` lines 4581–4625. Root revision, eight file hashes and four member revisions matched at both boundaries via `git rev-parse`, `Get-FileHash` and GWZ. No tests executed or measurements independently reproduced.

## Problem, requirement provenance, and scope

The user requested testable minimums and concrete syntax for native motion. AppKit’s observed presentation hit misses and the Windows probes’ custom placement justify per-route gates and instant fallback. The requested design must preserve logical state and input across interruptions. Only the draft needs correction. Probes and member repositories remain references. No infrastructure change, universal native support or new verification component is required.

## 1. Findings

### [P2-1] Key matching lacks a lifetime boundary

Draft lines 7, 11–15, 78 and 132–136. Architectural root cause in the runtime identity contract. Remove A, commit its absence, then add a different A before the exit ends. Matching by key alone permits resurrecting the removed control with old local state. Instant removal instead disposes it. The probes illustrate the ambiguity. `motion_common.py` lines 73–77 and 91–95 reuse a removed key, while `layout_motion.py` lines 64–67 and `layout_motion_tk.py` lines 46–49 keep exits keyed in the live loop. Core reconciliation disposes detached or replaced nodes and direct unmount releases effects and native roots.

Require continuity only for compatible surviving mounts in the same owner. Preserve normal logical teardown. Any retained exit must be independently inert and its callbacks confined to that lifetime. Test same-key reinsertion with changed callback and local state before exit completion, then drain old callbacks and compare against instant mode. Verify fresh state, one new action and no stale disposal.

### [P3-1] Focus transfer assumes a surviving control

Draft line 13 requires immediate focus transfer to a valid control. Remove the only focusable row in `QtRows` with no external focus target. The backend cannot satisfy that requirement. Allow native focus clearing or host fallback when no eligible control remains. Test last-row removal with and without a focusable sibling and verify no keyboard activation reaches the exit.

## 2. Invariant analysis

Lines 16–17 and 66–71 prevent spring-driven colour overshoot and preference weakening. Lines 123–136 and 145–172 correctly limit capability claims. Qt disables layout placement, Tk uses `place`, and AppKit samples `hitTest_` before a settled `performClick_`. None establishes interactive native reflow.

## 3. Risks and next action

System preference integration, overlapping controls and accessibility remain unverified. Revise the lifecycle and focus acceptance cases, then recheck the bounded design changes.
