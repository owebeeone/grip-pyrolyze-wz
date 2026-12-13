# Magic Tabs Inspector — STATE-AXIS REVIEW

**Review object:** First committed Inspector workflow on the two local `main` branches. PyRolyze `e0c655eda69b25aa0e5549eac56d78d323aa774f` and PyRolyze Qt6 `46d67e7fe20f4165d472687fcd0efd18dab4c3e4`. Controlling accepted draft `PyRolyzeExtensionsDockingDesign.md` at `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Baseline:** PyRolyze `3305021fb62ce865d9999a158dce8d7a6cbb18f0` and PyRolyze Qt6 `44126a5412d7013a639665d0da4a9824830ca61d`. Production and test sources read with `git show HEAD:<path>`.  
**Date:** 2026-12-13  
**Axis:** State and lifetime across logical commits, native reconciliation, callback delivery, and shutdown. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — five P2 findings block. I pre-commit to GO on a revision that resolves P2-1 through P2-5 as specified.

---

## 0. Evidence base

- Read `src/pyrolyze/magic_tabs/_workbench.py:1–372`, `_view.py:1–24`, `__init__.py:1–37`, and `tests/test_magic_tabs.py:1–61`. Read Qt `src/pyrolyze_qt6/extensions/magic_tabs.py:1–102` and `tests/test_magic_tabs_qt.py:1–169`.
- Read the design’s requirements, Workbench attachment, and Workbench state and tab binding interfaces, especially lines 49–53 and 75–99. Read `MagicTabsInspectorReviewBrief.md:1–18` and `MagicTabsInterface-RemPlan.md:5–27`.
- Traced Qt `native_host.py:77–102,157–202,247–294`, `windows.py:65–66,103–131`, `engine.py:531–578`, core `mountable_engine.py:203–215,1709–1729`, and Qt `examples/run_grid_app_unified.py:28–33`.
- Both permitted pytest commands passed with bytecode writes and pytest caching disabled. Core passed 2 tests and Qt passed 1. Read-only stdin probes exercised the stock fixture in offscreen Transactional Mode, plus two controller-only callback sequences. All three checkouts matched the exact tuple and had empty `git status --short` at entry and exit.

## Problem, requirement provenance, and scope

The user authorized an Inspector that opens in an explicit region, retains one binding through move, tear-out and native re-dock, and retires that binding exactly once, including close before first render. The brief and accepted draft specify the close, shutdown, callback, and selection invariants. The committed fixture verifies the ordinary lifecycle with manual deferred-delete drainage. The probes exposed failures on the normal shutdown path, across a coalesced floating-host replacement, and in native input and controller callback handling.

Authorized production changes are within the new Magic Tabs modules and Qt extension, with focused lifecycle tests. The design, existing compiler, runtime and mount machinery, generic Qt host, Admin, GRIP, AppKit, and Tk are references. In-memory probes demonstrated an adapter-local shutdown completion path and a working floating presentation key with the existing window outlet. No dependency change is established as a prerequisite. Capturing close callbacks in the generic Qt window implementation could separately benefit other consumers that replace handlers on a retained window. The Qt extension and its outlet composition can enforce Inspector presentation identity with the current API.

## 1. Findings

### [P2-1] Normal Qt shutdown leaves mounted Inspector retirement pending

**Location and invariant.** Qt `extensions/magic_tabs.py:20–25` ends the presentation hold only on `QObject.destroyed`. The accepted draft at lines 97–99 requires release and one disposal notification after the final consumer unmounts.

**Reproduction and impact.** Open and render an Inspector. Close the main window from a Qt timer during `root.host.exec()`, then call `root.close()` in `finally`, as the Qt launcher does. At return, the fixture recorded `bind`, `mount`, and `unmount`, with an empty mounted set and no `release` or `disposed`. Manually sending `DeferredDelete` produced both missing callbacks. The fixture’s `flush()` after `root.close()` masks the failure. An application leaving the event loop through the normal host path can miss its binding cleanup and logical disposal notice.

**Correction and closure.** End the hold through adapter-owned completion after the content subtree’s unmount handlers, with no dependency on another event-loop turn. An in-memory adapter probe placed a trailing native lifecycle hook after the content subtree and observed `unmount → release → disposed` before deferred deletes, following move, detach, and re-dock. Add a host shutdown regression that asserts that order and exactly-once counts immediately on return from `root.close()`.

### [P2-2] A queued close from a replaced floating host re-docks its successor

**Location and invariant.** Qt `extensions/magic_tabs.py:91–102` and `tests/test_magic_tabs_qt.py:60–63` compose the native window under a stable tab key. The draft at lines 49 and 53 requires old native close events to retain their own presentation identity.

**Reproduction and impact.** Float a tab and drain the event loop. Move it to a different docked region and detach it again in the same turn. Before the queued reconciliation runs, call `close()` on the still-visible old window. Reconciliation retains that widget and replaces its close handler with the new `Floating` object. The queued delivery reads the replacement handler through `windows.py:118–123`. The new float disappears into its new home, although the close targeted its predecessor. The controller’s identity check at `_workbench.py:223–226` accepts the successor identity supplied by Qt.

**Correction and closure.** Preserve presentation provenance across native reuse, for example by specifying and using the `Floating` object as the app-supplied outlet iteration key while preserving the logical content’s tab ID key. The outlet-key probe retired the old widget, preserved the successor and its edit count, and allowed the successor’s own close to re-dock. Add that same-turn sequence to the native fixture.

### [P2-3] Keyboard selection changes the native pane without committing activation

**Location and invariant.** Qt `extensions/magic_tabs.py:42–72` reports only `tabBarClicked`. The draft at lines 51 and 81 requires genuine keyboard actions to resolve against attached page IDs and commit selection and activation, with reconciliation echoes suppressed.

**Reproduction and impact.** Open two tabs in one pane and let selection settle on the second. Focus the tab bar and deliver Left with `QTest.keyClick`. Qt displays index `0`. After draining events, `Region.selected` and `Arrangement.active` both still name tab `2`. An application command using the active ID can act on a different tab from the one on screen.

**Correction and closure.** Handle genuine keyboard selection against attached native IDs and suppress selection caused by page reconciliation or programmatic application. Test keyboard navigation on a real tab bar, plus a programmatic selection and a page move that should produce no extra activation.

### [P2-4] Disposal runs another tab’s retirement callbacks inside an active close callback

**Location and invariant.** Core `_workbench.py:258–268,348–372` allows `dispose()` to publish and re-enter retirement delivery while an app callback is active. The draft at line 83 makes disposal immediately invalidating and defers teardown until the active callback returns.

**Reproduction and impact.** Open two tabs without a view. In the first tab’s `on_closed`, call `dispose()`. The observed order is first release, first close callback begins, second release, second close callback completes, `dispose()` returns, first close callback ends. A shared plugin host is re-entered during bookkeeping for the first tab despite the controller’s callback discipline.

**Correction and closure.** Mark disposal terminal immediately and defer disposal publication and retirement delivery until the active callback unwinds. Test that a command issued after the disposal request is rejected immediately, the first callback returns before second-tab cleanup starts, and both bindings retire once with their respective reasons.

### [P2-5] Retirement errors escape a command after its close has committed

**Location and invariant.** Core `_workbench.py:248–256,348–372` raises aggregated cleanup errors before returning `Applied`. The draft at lines 83 and 97–99 defines the dispatch outcome separately from one-shot retirement and logical close delivery.

**Reproduction and impact.** Open a tab without a view. Have its release callback record its invocation and raise `RuntimeError`. `close(id)` removes the tab and delivers `on_closed`, then raises `ExceptionGroup` instead of returning the committed outcome. Retrying returns `Rejected("tab is closed")`. An app performing bookkeeping from the documented command result loses the success signal after an irreversible logical close.

**Correction and closure.** Report cleanup errors through a diagnostic path that preserves the committed command result and allows independent retirement and notification to complete. Test a throwing release callback and verify `Applied`, one diagnostic, one release attempt, one logical notice, and no additional callbacks on retry.

## 2. Invariant analysis

- Close before first render excluded native acquisition in both focused tests. The mounted fixture retained the binding and edit count across ordinary move, detach, and native re-dock. Move plus close in one turn completed native unmount before release and close notification.
- The core rejected a stale `Floating` object passed directly to the controller. The counterexample in P2-2 occurs before that check, when Qt substitutes the newer callback during native reconciliation.
- Two workbenches under one `WindowRoot` independently opened and floated local tab ID `1`. Their native content retained distinct contexts, and closing one window re-docked only its owning workbench.
- Throwing during release consumed the one invocation and still delivered the logical notice. P2-5 concerns reporting the committed outcome. The reviewed slice keeps arrangement state in memory and introduces no persistent write or restart transition.

## 3. Risks and next action

The new probes ran offscreen in Transactional Mode. The earlier macOS and wheel qualification is evidence from the brief. Remediate the five findings in the Inspector checkpoint on the two local `main` branches, with no release assigned, then rerun the original counterexamples and focused suites on the revised tuple.
