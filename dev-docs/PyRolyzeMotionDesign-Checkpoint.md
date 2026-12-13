# PyRolyze motion design checkpoint · 2026-12-13

**Accepted for design only** at [snapshot 2](PyRolyzeMotionDesign-Snapshot-2.md) after [Consistency and Surface](PyRolyzeMotionDesign-ReviewConsistency-2.md) and [Safety](PyRolyzeMotionDesign-ReviewSafety-2.md) both reported GO. [Design](PyRolyzeMotionDesign.md) SHA-256 `9A178E6F3E46B0DA350F29438093CC20C43DFE36FCDEBD58F4A386C696ADD344`. The proposed API has no production approval.

## Authority and evidence

The user authorized dual peer-blind review and bounded design-only remediation of uncommitted snapshots, with no Git writes. The lane owner drafted and merged. Root AGENTS and AGENTS_GWZ apply. CurrentProgramCheckpoint, AgentProcessRules and GwzProcessOptimization were absent in both workspace roots. The review-loop skill supplied the process and report templates. The user’s hash freeze replaces the skill’s usual commit prerequisite. Member HEADs are reference sources, not attestations about the environments of earlier probe runs.

| Revision | Evidence | Result |
| --- | --- | --- |
| [Original](PyRolyzeMotionDesign-Draft-1.md) · [tuple](PyRolyzeMotionDesign-Snapshot.md) | [Consistency](PyRolyzeMotionDesign-ReviewConsistency.md), [Safety](PyRolyzeMotionDesign-ReviewSafety.md), [merge](PyRolyzeMotionDesign-Merge.md) | NO-GO. Three P2 and two P3 findings. Two architectural roots. |
| [One remediation](PyRolyzeMotionDesign-RemPlan.md) · [corrected tuple](PyRolyzeMotionDesign-Snapshot-2.md) | [Consistency](PyRolyzeMotionDesign-ReviewConsistency-2.md), [Safety](PyRolyzeMotionDesign-ReviewSafety-2.md), [merge](PyRolyzeMotionDesign-Merge-2.md) | GO. All inherited findings closed. One pre-existing P3 missed in round 1. |

The corrective patch specifies live policy resolution across both rendering modes, per-effect acceptance, lifetime-bound cancellation, focus fallback and presets. Five examples passed Python syntax parsing and five probe links resolved. Reviewers traced design cases without executing the proposed API or repeating historical measurements.

**Open advisory P3-2.** The Tk example additionally needs a row with a Tk-compatible `colour` field for `bg`. Preserve the frozen draft. Include this field when next revising the example.

**Remaining evidence questions.** Can native box and grid layouts expose targets while preserving hit testing during reflow? Can exits reliably leave focus and accessibility immediately? Do live system settings reach both render modes? The Windows custom columns and single AppKit view do not answer those questions. No implementation, release, commit or further review round is authorized by this verdict.
