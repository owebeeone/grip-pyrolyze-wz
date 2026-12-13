# Magic Tabs Inspector — CODE-AXIS REVIEW

**Review object:** First committed Inspector workflow and lifecycle tests on local `main`, with release target unassigned. PyRolyze `e0c655eda69b25aa0e5549eac56d78d323aa774f` and PyRolyze Qt6 `46d67e7fe20f4165d472687fcd0efd18dab4c3e4`. Controlling `PyRolyzeExtensionsDockingDesign.md` is the accepted interface draft at `530d5e1dfc609c4b490f7f236510a88f960e3f32`.  
**Baseline:** PyRolyze `3305021fb62ce865d9999a158dce8d7a6cbb18f0` and PyRolyze Qt6 `44126a5412d7013a639665d0da4a9824830ca61d`, verified as the respective parents. Implementation and design sources read with `git show HEAD:<path>`.  
**Date:** 2026-12-13  
**Axis:** Code, covering composition, callable contracts, ownership, native input and production entry points. Independent, adversarial, read-only. The other axis runs in parallel and this report relies on independent evidence. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 and five P2 findings block, with one P3 finding. I pre-commit to GO on a revision that resolves P0-1 and P2-1 through P2-5 as specified.

---

## 0. Evidence base

- Read core `magic_tabs/__init__.py:1–37`, `_view.py:1–24`, `_workbench.py:1–372` and `tests/test_magic_tabs.py:1–61`. Read Qt `extensions/magic_tabs.py:1–102` and `tests/test_magic_tabs_qt.py:1–169`.
- Read the design’s workbench attachment, state and binding contracts at lines 39–99, its packaging and test strategy at lines 177–220, `MagicTabsInterface-RemPlan.md:5–27`, and `MagicTabsInspectorReviewBrief.md:3–18`.
- Traced reference behavior through Qt `README.md:72–95`, `native_host.py:77–102,247–294,371–387`, `windows.py:103–129`, `engine.py:559–578`, and core `api.py:60–75` and `backends/mountable_engine.py:203–215,1710–1729`.
- The allowed focused pytest commands passed, with two core tests and one Qt test. Both implementation ranges passed `git diff --check`. Read-only offscreen Transactional probes reused the Qt fixture and exercised controller replacement, actual event-loop shutdown, absent outlet, keyboard navigation, a stale selection timer and a queued move followed by native input. An import guard rejecting toolkit and GRIP imports allowed core Magic Tabs to import.
- All three HEADs matched the specified tuple at entry and exit, with empty `git status --short` output.

## Problem, requirement provenance, and scope

The user authorized one Inspector workflow with an explicit open destination, stable content and binding across move, detach and native re-dock, and exactly-once retirement including close before first render. The accepted draft governs controller-scoped identity, native selection, outlet eligibility and retirement. The original fixture demonstrates the ordinary journey, while the probes below expose failures through the same `mount_root` entry point.

Corrections belong in the Magic Tabs core module, Qt extension and focused tests. Core runtime, compiler, mount engine, Qt host infrastructure, Admin, GRIP and other toolkit integrations are reference-only. Two in-memory probes confirmed that an attachment keyed by workbench and an ordered native teardown hook can resolve the respective failures using the existing APIs. No dependency or infrastructure prerequisite was established. Direct Mode, other integrations and the remaining roadmap are deferred.

## 1. Findings

### [P0-1] Replacing the workbench reuses another workbench’s Inspector

`_view.py:16–24` keys authored content only by local `tab.id`, while `_workbench.py:156–157` allocates the same first ID in each controller. The corresponding Qt page also keys only by local ID at `extensions/magic_tabs.py:74–77`. The design requires mounts, adapter events and binding ownership to follow the owning attachment, even when local IDs recur (lines 47–49, 85–89).

Using the same mounted `WorkbenchView` call site, select between two workbenches through app `use_state`. Pre-open tab 1 in `left` on both, with contexts `First desk` and `Second desk`. Edit the first, then switch. The label changed to `Second desk` while the same native button retained `Edits: 1`. The first workbench was logically disposed but retained its page hold, and closing the second released its binding before the retained control unmounted. This composes the second tool context with the first tool’s state and presentation ownership.

Scope both logical and native composition to workbench identity. An in-memory workbench-keyed wrapper preserved the original fixture and produced a fresh second Inspector at `Edits: 0`. Add a regression with distinct ownership logs that verifies fresh state on replacement and each binding releasing once after its own content unmounts.

### [P2-1] Standard Qt shutdown can leave the binding unretired

`extensions/magic_tabs.py:20–25` ends the presentation only on `QObject.destroyed`. Qt’s engine posts `deleteLater()` during unmount. The backend’s documented entry point runs `root.host.exec()` and calls `root.close()` in `finally`, after the event loop returns.

I opened the Inspector, scheduled native close of the last window during `exec()`, and followed that entry point. After `root.close()`, events were `bind`, `mount`, `unmount`. `release` and `disposed` appeared only after a separate manual drain of deferred deletes. The stock fixture drains those events after closing the root, which masks the failure. The design requires retirement and close notification after the final presentation ends (lines 97–99).

End the adapter’s hold after mounted consumers unmount, with a completion path that works when the event loop has stopped. An in-memory probe used an ordered native unmount hook after the content and passed the original fixture plus docked shutdown with no event drain. Add that shutdown regression for both docked and floating Inspectors, asserting unmount, release and disposed notification in order.

### [P2-2] Opting into detach authorizes it without an outlet

`_workbench.py:122–134,206–217` treats `allow_detach=True` as proof of an available outlet. The design requires rejection with placement unchanged when the outlet is absent (line 53).

Remove only the fixture’s `mount(child_windows)` block and retain `allow_detach=True`. `detach` returned `Applied` and the snapshot became floating, while rendering logged an `AuthoredMountError` and the native Inspector stayed docked. A command outcome therefore claims a placement the surface cannot present.

Have the app’s outlet register availability with its owning workbench and require that registration before accepting detach. Test a missing outlet with detach enabled. Require rejection, an unchanged snapshot and docked native page, and no render error. Retain the positive owned-window journey.

### [P2-3] Qt keyboard selection never reaches the controller

`extensions/magic_tabs.py:42–48,64–73` reports only `tabBarClicked`. With two pages in one pane, genuine `QTest` Ctrl+Tab changed the native current tab from ID 2 to ID 1 while `Region.selected`, `Arrangement.active` and the revision stayed unchanged. A tab-bar arrow key reproduced the divergence in the other direction. The design requires genuine keyboard and pointer activation to update selection through the controller (lines 51, 81).

Handle genuine keyboard selection by attached page identity and suppress incidental native changes from reconciliation. Test Ctrl+Tab and tab-bar arrows through real Qt delivery, then apply a workbench selection and verify that projection produces no extra activation commit.

### [P2-4] Deferred selection can replay after a newer native click

`extensions/magic_tabs.py:42–61` updates `pending` only when projection runs. A newer native click commits immediately but leaves the old timer eligible. With native page 2 displayed, select page 1 through the controller and process the posted reconciliation while leaving its zero-delay timer queued. Click the still-visible page 2. The model selected page 2, then Qt emitted native index changes to page 1 and back to page 2. The transient switch re-exposes an obsolete page and can move focus despite the accepted click. The design explicitly requires superseded applications to be dropped (line 51).

Invalidate queued selection applications when a genuine newer selection is accepted. Add the same two-turn test and assert that page 1 never becomes native current after the click.

### [P2-5] A click on a page leaving one pane can select it in another

`extensions/magic_tabs.py:42–48` decodes an attached ID correctly but sends it straight to the global `select` command without checking the sending pane’s placement after reconciliation. I queued moving tab 1 from `left` to `right`, selected tab 3 in `right`, and clicked the still-displayed tab 1 in `left` before its removal. The callback selected tab 1 in `right`, overriding tab 3. The design requires queued input to apply only if the page remains attached in the relevant region (line 51).

Carry the pane and page identity with input received while reconciliation is pending, then verify attachment in that pane before dispatch. Test both the departing page and a still-attached page so valid input survives a queued layout change.

### [P3-1] `TabBinding` rejects precisely typed Inspector components

`_workbench.py:22–30` and `_view.py:21–24` fix content to `ComponentRef[[object]]` even though the factory supplies a particular context value. A component declared as `inspector(context: InspectorContext)` does not satisfy that callable type. A standalone mypy check using the declarations’ equivalent `ParamSpec` protocol reported the incompatibility. The available mypy interpreter could not parse the checkout’s Python 3.12 syntax for a direct package check. The Qt fixture’s unannotated content parameter leaves this authoring issue uncovered.

Type the context and component together at factory construction and erase the concrete type for heterogeneous internal storage. Verify that a typed Inspector and its matching context pass type checking and that an incompatible context is diagnosed.

## 2. Invariant analysis

The ordinary composition route forwarded the same keyed Inspector through `DockedTabs`, the app’s `child_windows` outlet and `FloatingTab`. The real Qt fixture confirmed native transient ownership and preserved the Inspector’s edit counter across move, detach and native re-dock. The binding was created once. Opening and closing before the first content render retired once without a native mount. The core test also confirmed that an old floating presentation’s close request could not affect its replacement, and the import guard confirmed one-way dependencies.

## 3. Risks and next action

Make one bounded remediation in the new modules and focused tests, then rerun the counterexamples through the same Transactional Qt host. The new probes ran offscreen. Visible-desktop behavior is still unverified for the proposed corrections.
