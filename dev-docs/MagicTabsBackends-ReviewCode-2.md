# Magic Tabs AppKit and Tk — Code-axis review

**Review object:** Combined Transactional Mode Inspector checkpoint, AppKit `60b28d48c4d72ac994c66a371618ab42a0aa8091` and Tk `c751b40449eccd9e9998cb45c1d1dcb33951a58b`, governed by the accepted `PyRolyzeExtensionsDockingDesign.md`.  
**Baseline:** AppKit parent `b965f154cefc1f74a656b374ebc800fbe3205b9f`, Tk parent `32c87d436536e325ffbf9c5a7fefdead659c05af`, core `7ee3148645933e3196b89ff05d7f740f5330f370`, Qt6 `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c`, design `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Date:** 2026-12-13  
**Axis:** Native call paths, attachment and selection contracts, and compatibility. Independent, adversarial, read-only. The other axis runs in parallel. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One prior P2 remains open and one new AppKit architectural P2 blocks acceptance.

## 0. Evidence base

- Verified the five reference and backend HEADs and clean trees at entry and exit. Read the backend review brief, accepted interface and Qt checkpoint, first Code report, and merged remediation plan.
- Inspected AppKit `HEAD^..HEAD`, which changes only `extensions/magic_tabs.py` and `tests/test_magic_tabs.py`. Traced AppKit `native_host.py:551–569,886–914`, `_contracts.py:119–199`, and the exact core `mountable_engine.py:1367–1406` using `git show` and line-numbered source. Checked Tk’s `engine.py:84–138` and `extensions/magic_tabs.py:39–173`.
- Prescribed focused suites passed **5 AppKit** and **9 Tk** tests. Read-only Cocoa probes reused the mounted AppKit fixture and verified imports from the clone and exact core reference.

## Problem, requirement provenance, and scope

The user authorized the accepted Qt Inspector workflow on AppKit and Tk, commits for both implementations, and one combined review. The accepted design’s Workbench attachment section requires the adapter to capture the tab ID from attached native controls and handle actions after reconciliation when the ID is still attached in that region. The controller owns committed selection. The findings concern AppKit’s enforcement of that contract.

The first-round host probes demonstrated that the ordinary AppKit route needed authored-mount engine registration and the ordinary Tk route needed Notebook parent inference for nested pages. AppKit follows the Qt host’s registration pattern and reuses its own engine. Tk’s focused cases cover implicit and explicit `master`. The revised AppKit action handoff and its native fixture are within scope. Core, Qt, GRIP, and Admin are reference-only. AppKit already has a guarded dispatch queue and native placement machinery available for a localized correction.

**Separate release follow-up.** Both manifests admit core `v0.1.4`, which lacks `pyrolyze.magic_tabs`. Set the dependency floor and check an isolated install when qualifying a release. The exact core reference supplies the module for this checkpoint.

## 1. Findings

### [P2-1] AppKit removes the action target before the strip leaves the pane

AppKit `extensions/magic_tabs.py:99–104,153–160` restores the old target and action during `on_unmount`. Core invokes that hook before physical child replacement. In the original native probe, open A, B, C in the left pane, move B before A, and activate segment 0 from the engine’s `placement_probe`. The old strip is still attached to its pane and window and displays A, B, C. Its action and target are already `None`, `sendAction_to_` returns false, and the revision, highlight, and visible page remain on B.

Keep the attached strip capable of capturing input through actual native detachment. Add the placement-probe regression and assert exactly one activation of A after placement. Keep the tests for ignoring actions from departed tabs or disposed workbenches.

### [P2-3] AppKit delivers captured selection on a queue outside host reconciliation

AppKit `extensions/magic_tabs.py:106–123` schedules activation directly on `NSRunLoop`. A nested Cocoa loop can run that block while the host’s mutation guard is active. With the default dispatcher, reorder E before D in the right pane. In the placement probe, activate A on the retained left strip and pump a nested Cocoa turn. Before the probe returns, `boundary._active` remains true and the committed active ID changes from E to A. A second probe using the supported `post` hook also committed A while the pending native reconciliation was withheld and C remained visible.

This is a new architectural root. It affects a retained strip whose action target stays installed throughout the update. Deliver captured actions through AppKit’s guarded sequencing after native reconciliation. The nested placement regression must leave the snapshot unchanged while placement is active, then commit and display A once after placement completes.

## 2. Invariant analysis

| Prior finding | Independent closure result |
| --- | --- |
| Code P2-1 | **Open.** The original A/B/C action before publication selects and displays A exactly once. Departed and disposed actions are ignored. The original action during placement still fails. |
| Code P2-2 | **Closed.** The rejected-bind probe observed exactly one `select` call, a busy rejection, the identical snapshot, visible B, and the highlight restored to B. |

The focused suites retain coverage for owned floating windows, stale native closes, re-docking, and one-shot binding release. Tk’s committed bytes match round one. The Notebook fixture continued to pass attached-page input and projection tests without selection echoes.

## 3. Risks and next action

Return the AppKit selection handoff for a bounded correction covering both physical attachment lifetime and guarded dispatch. Rerun the original placement, nested-loop, and rejected-selection probes against the revised tuple.
