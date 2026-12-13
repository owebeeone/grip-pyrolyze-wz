# Magic Tabs AppKit and Tk implementation review

The user authorized implementing the reviewed Qt Inspector workflow for AppKit and Tk, committing both implementations, and running one combined review. The review covers the Transactional Mode workflow with explicit open placement, native selection, logical moves, owned floating windows, re-docking on native close, and one-shot retirement including close before first render. The accepted shared interface and Qt Inspector checkpoint supply the contract and comparison. [Interface decision](MagicTabsInterface-RemPlan.md#review-outcome) · [Qt checkpoint](MagicTabsInspectorReviewBrief.md#review-outcome)

| Component | Baseline | Initial review checkpoint |
| --- | --- | --- |
| PyRolyze AppKit | `6cee7fe30ac874e3e474889923f201ec89a93112` | `b965f154cefc1f74a656b374ebc800fbe3205b9f` |
| PyRolyze Tk | `32c87d436536e325ffbf9c5a7fefdead659c05af` | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` |
| Shared PyRolyze | Reference | `7ee3148645933e3196b89ff05d7f740f5330f370` |
| Qt6 fixture | Reference | `6fa89d0df94c33b350e6b7ee1a4851e09b28df4c` |
| Accepted interface draft | Reference | `530d5e1dfc609c4b490f7f236510a88f960e3f32` |

The implementation includes one backend-specific prerequisite on each side. AppKit supplies its existing native mount engine to Transactional authored-mount planning. Tk supplies the native Notebook as the implicit parent of nested tab pages. Both prerequisites were reproduced in the normal entry points before making changes. Corrections during review stay in the backends' new extensions, those approved backend seams, and related fixtures. Core, Qt6, other integrations, broader roadmap work and unrelated AppKit and workspace edits are outside the implementation scope.

AppKit uses a native segmented control backed by retained page views. Tk uses its native `ttk.Notebook`. The original live-tree tests passed 363 AppKit checks and 86 Tk checks. Native Inspector scenarios also passed using the built wheels. The reviewers will read and test clean clones containing only the committed backend changes.

## Two independent axes

- **Code.** Review both adapters and entry-point fixes together. Check package dependencies, native attached-page input and projection, valid use of the existing backend APIs, and compatibility with existing callers.
- **State.** Review both backends' tab-state and binding lifetime through moves, queued closes, inactive pages, disposal, input versus reconciliation, and callback teardown. Reproduce defects through the affected native host where feasible.

## Review outcome

**Checkpoint may proceed by user decision.** AppKit P2-4 stays open as a deferred known issue. The user judged the required event ordering unlikely in normal use and chose to defer the host-level fix. Tk had no blocking finding. [Known issue and feasibility probe](MagicTabsBackends-ShutdownFinding.md)

The two reviewers originally returned NO-GO on the revisions below. Both confirmed AppKit can publish a tab selection after the root begins closing when an older callback pumps a nested Cocoa turn. The Inspector workflow, selection during reconciliation, rejected selection, re-docking, and binding retirement passed their fixtures. The deferred host fix is outside this adapter checkpoint. [Code re-review](MagicTabsBackends-ReviewCode-4.md) · [State re-review](MagicTabsBackends-ReviewState-4.md)

| Repository | Final local `main` review checkpoint | Full suite at the checkpoint |
| --- | --- | --- |
| PyRolyze AppKit | `39a6f69989580f511ee7265393dbd1cf93eabf25` | 366 passed, 2 skipped |
| PyRolyze Tk | `c751b40449eccd9e9998cb45c1d1dcb33951a58b` | 86 passed, 1 skipped, 1 expected failure |

The core, Qt6, and design revisions in the initial checkpoint table apply to the final review. Both backend suites used clean checkouts on macOS, including Aqua Tk 9.0.3. The original two AppKit findings and the reconciliation race were closed. The simplest shutdown case was corrected, and the final native counterexample remains open. [First correction](MagicTabsBackends-RemPlan.md) · [Second correction](MagicTabsBackends-RemPlan-2.md) · [Third correction](MagicTabsBackends-RemPlan-3.md)

Both implementations and the AppKit corrections are committed locally. GWZ refreshed the workspace's staged lock and integrity metadata. Those metadata changes are outside the backend commits. The review targets the recorded source revisions, with release line and level unassigned. A release needs a PyRolyze dependency floor that includes `pyrolyze.magic_tabs` and an isolated installation check. [Release follow-up in Code review](MagicTabsBackends-ReviewCode-2.md#problem-requirement-provenance-and-scope)
