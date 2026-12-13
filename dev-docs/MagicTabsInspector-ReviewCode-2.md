# Magic Tabs Inspector — CODE-AXIS REVIEW

**Review object:** Inspector implementation and corrective commits on local `main`. PyRolyze `7ee3148645933e3196b89ff05d7f740f5330f370` and PyRolyze Qt6 `c99c32696508f036e794b4e21ecf913a17c303e9`. Controlling accepted interface draft `PyRolyzeExtensionsDockingDesign.md` at `530d5e1dfc609c4b490f7f236510a88f960e3f32`. Release target unassigned.  
**Baseline:** PyRolyze `3305021fb62ce865d9999a158dce8d7a6cbb18f0` and PyRolyze Qt6 `44126a5412d7013a639665d0da4a9824830ca61d`. Sources read with `git show HEAD:<path>` and `git diff HEAD^ HEAD`.  
**Date:** 2026-12-13  
**Axis:** Code, covering composition, callable contracts, ownership, and native input. Independent, adversarial, read-only. The other axis runs in parallel and this report relies on independent evidence. Filed verbatim by the lane owner.

**Verdict: NO-GO** — all six original blockers close. One new P2 blocks. I pre-commit to GO on a revision that resolves P2-6 as specified.

---

## 0. Evidence base

- Read core `src/pyrolyze/magic_tabs/_view.py:1–40`, `_workbench.py:1–407`, and `tests/test_magic_tabs.py:1–108`. Read Qt `src/pyrolyze_qt6/extensions/magic_tabs.py:1–171`, `tests/test_magic_tabs_qt.py:1–323`, and the host entry and teardown paths in `README.md:72–95`, `native_host.py:247–294,371–387`, `windows.py:103–131`, and `engine.py:559–578`.
- Read the draft’s attachment, selection, and lifetime contracts at lines 39–99, its delivery and test strategy at lines 177–220, and the implementation brief, first Code report, and merged remediation plan.
- The allowed focused pytest commands passed with 4 core tests and 7 Qt tests. Read-only offscreen Transactional probes through `mount_root` exercised documented last-window shutdown, simultaneous controllers with matching local IDs, and pointer input against stock and managed tab widgets. An import guard confirmed that the shared module loads with toolkit and GRIP imports blocked.
- Both baseline and corrective ranges passed `git diff --check`. All three HEADs matched the tuple at entry and exit, with empty `git status --short` output.

## Problem, requirement provenance, and scope

The user authorized one Inspector with explicit open placement, stable content and binding across move, tear-out and native re-dock, and exactly-once retirement including close before first render. The draft assigns genuine native selection and projection-echo suppression to the toolkit adapter at lines 49–51 and 81. P2-6 is a reproduced mismatch on that path. The stock Qt control and the focused fixture establish feasibility through the existing native APIs. A correction belongs in the Qt Magic Tabs adapter and its focused fixture. The core Magic Tabs modules and tests are also within the reviewed scope. The runtime, compiler, mount engine, Qt host infrastructure, other toolkits and integrations remain reference dependencies. No infrastructure prerequisite was established.

### Prior-Finding Closure Table

| Finding | Disposition | Counterexample rerun |
| --- | --- | --- |
| P0-1 | Closed | `replace_workbench` reused local ID 1 and showed the successor context at `Edits: 0`, with each binding released after its own unmount. A simultaneous two-workbench probe also isolated content and outlet ownership. |
| P2-1 | Closed | Both shutdown cases verified unmount, release and disposal notice after `exec()` returned, without a deferred-delete drain. The original variant using native close of the last window passed too. |
| P2-2 | Closed | With detach enabled and no outlet, `detach` rejected, preserved the snapshot and kept the native page docked. A separate run produced no render error. |
| P2-3 | Closed | Real Qt arrow and Ctrl+Tab gestures updated the selected and active IDs. Projection and reconciliation produced no extra activation revision. |
| P2-4 | Closed | With the old timer pending, the newer click stayed authoritative and the obsolete native index never appeared. |
| P2-5 | Closed | A click on the page queued to leave its region preserved the controller snapshot. A click on the retained page still selected it. |
| P3-1 | Documented follow-up | The declaration remains `ComponentRef[[object]]`. A cache-free mypy probe of the equivalent protocol reproduced rejection of `InspectorContext`-specific content. |

### Changed-Range Analysis

The core patch keys the authored attachment by controller, registers and unregisters the app-provided outlet, checks the sending region for native selection, and revises retirement dispatch and diagnostics. The Qt patch gives each floating presentation its own composition key, ends presentation holds after native content unmount, and applies selection by attached page ID with a live controller check. The patches stay within the introduced Magic Tabs modules and focused tests. The new root at the Qt pointer translation boundary is recorded in P2-6.

## 1. Findings

### [P2-6] Qt pointer input diverges from workbench selection

`pyrolyze-qt6/src/pyrolyze_qt6/extensions/magic_tabs.py:59–81,129–138` uses `tabBarClicked` as its pointer activation signal. That signal includes presses Qt treats as nonactivating and misses wheel-driven selection. The adapter is responsible for reporting genuine native activation by attached tab ID while suppressing projection echoes. The controlling draft specifies this at lines 51 and 81.

Open two Inspectors in one pane and select the second. A `QTest` right-click on the first tab emits `tabBarClicked(0)` on a stock `QTabWidget` while its current index remains 1. The same action on the managed pane commits the first tab and displays it on the selection timer. Reset to the second tab and deliver a `QWheelEvent` with a vertical angle delta of `+120` to the tab bar. On the tested Qt configuration both stock and managed widgets change to index 0. The managed pane’s `Region.selected` and `Arrangement.active` still identify the second tab after the event drain. As a result, the controller can report a different Inspector from the one the user sees.

Distinguish pointer activation from other tab-bar input and route native pointer selection through the attached page identity and sending-region checks. Preserve reactivation of an already selected tab and suppress reconciliation echoes. Add a `mount_root` regression that right-clicks an inactive tab and verifies an unchanged snapshot and native index, delivers wheel selection and verifies agreement between the native page and active ID, then applies a controller selection and verifies zero echo commits.

## 2. Invariant analysis

The normal `WorkbenchView` → `DockedTabs` or app-owned `FloatingTab` route kept one binding and preserved the Inspector’s edit state through docked move, tear-out and native re-dock. The replacement floating window retained the edit state and ignored the predecessor’s close. Close before first render retired once without mounting. Closing from a native content mount callback also produced one unmount, one release and one close notice, in order. Controller replacement and simultaneous workbenches with repeated local IDs preserved separate content and outlet ownership.

## 3. Risks and next action

Correct the Qt pointer translation and rerun the focused suite plus the stock-versus-managed pointer regression. Round-two native evidence came from offscreen Transactional Qt. Visible-desktop qualification remains unverified for the corrective commits.
