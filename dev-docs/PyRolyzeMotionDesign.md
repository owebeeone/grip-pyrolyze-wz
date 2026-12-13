# PyRolyze motion design draft

**Post-review amendment · 2026-12-14 · unreviewed.** The [native reflow
results](#native-reflow-results) below extend the evidence for the proposal.
The [design-only GO](PyRolyzeMotionDesign-Checkpoint.md) applies exclusively
to the [archived draft](PyRolyzeMotionDesign-Draft-2.md) identified by
[snapshot 2](PyRolyzeMotionDesign-Snapshot-2.md). The proposed API is unchanged.

## Proposed minimum requirements and acceptance cases

Motion should help users track what changed. Use instant mode as the reference
for logical state, final geometry and input behaviour. Gate each registered
route on the effects it claims.

- **Every route** must preserve commits, cancellation, state cues and live
  preferences. Interrupt each supported effect on its own and test fallback.
- **Layout** must pass continuity, lifetime and visible hit/focus cases for
  supported operations. An easing-only route needs no spring. Require velocity
  continuity only for the velocity-preserving spring.
- **Button feedback** must pass the input sequence even without layout.
  **Background** must pass bounded colour reversal on a stationary surface
  even without buttons. When combined, interrupt colour during each supported
  layout curve and test any interactive children during movement.

| Minimum | Acceptance case |
| --- | --- |
| Preserve spatial continuity for stable keys. | Reorder and resize a middle row, insert one above it, then remove it. Surviving rows retain their native identity and local state, move through intermediate bounds and finish at the layout’s exact targets. Neighbours close the gap together. |
| Commit logical changes immediately. | Remove a row and issue another command before the exit finishes. The second command sees the updated order. Cancelling the animation or closing the window never delays, repeats or reverses the action. |
| Keep input aligned with the display. | Click a moving control at its visible position. Only the visible target responds. Focus follows a surviving mount. Remove the focused row with and without an eligible sibling. Immediately transfer focus to a valid target or use native host fallback or focus clearing if none remains. An exit visual receives no pointer or keyboard input and has no accessibility presence. |
| Give immediate, persistent feedback. | Hover, press, release, cancel, then Tab to a button and activate it with Space. Press feedback begins on input. Release and cancellation clear it. Activation fires once. Focus and meaningful state remain legible with animation and colour removed, using outlines, labels or symbols. |
| Retarget from the current presentation. | Reverse halfway through a move, then resize during the reversal. Sample either side of each interruption. There is no jump to an earlier endpoint, queued replay or stale completion. A velocity-preserving spring also carries the sampled velocity forward. |
| Separate space from bounded effects. | Interrupt a highlight during a spring reversal. Colour stays between the base and accent values and returns to the current base state. Spatial overshoot cannot drive colour outside its range. |
| Honour motion preferences live. | Switch to reduced motion mid-flight through either the app or the system. Geometry settles immediately. Brief nonspatial feedback may remain. Instant mode cancels all interpolation. Both retain focus and state cues. |

### Mount lifetime and cancellation

Continuity requires the reconciler to retain a compatible mount under the same
owner across consecutive commits. A key alone cannot restore a retired mount.
On removal, replacement or owner teardown, perform normal logical unmount and
release subscriptions and actions immediately. An optional inert visual can
finish independently. Otherwise remove instantly. Bind frame and completion
work to the mount lifetime and current transition generation. Supersession
invalidates earlier writes. Closing the owner discards remaining visuals and
callbacks.

**Regression case.** Edit A, commit its absence, then insert another A with
the same key and a new callback before the exit finishes. Drain old callbacks.
Expect fresh local state, one new action on activation and no stale movement,
focus, disposal or activation. Compare with instant mode. The Windows probes
keep exiting keys in the live loop, so they cannot establish this guarantee.

## Proposed author API

**Draft only.** The examples use existing PyRolyze mounting, context and keyed
loop conventions. The `pyrolyze.motion` module, policy key and generated
`motion=` parameters are proposals. The probes use local adapters.

### App defaults and subtree scope

Use immutable policy and recipe values. `MotionPolicy()` defaults to
`Mode.NORMAL` with all three families off. `Motion.DEFAULT` selects
`LayoutMotion()` (equivalent to `LayoutMotion(curve=Curve.EASE)`),
`ButtonMotion()` (native input feedback) or `BackgroundMotion()` (bounded
colour) according to the registered family. The host can seed a static
baseline once using the selected backend’s `mount_root`.

```python
from pyrolyze.api import app_context_override, keyed, mount, pyrolyze, use_state
from pyrolyze.motion import (
    MOTION_POLICY, BackgroundMotion, ButtonMotion, Curve, LayoutMotion,
    Mode, Motion, MotionPolicy,
)

policy = MotionPolicy(
    mode=Mode.NORMAL,
    layout=Motion.OFF,
    button=ButtonMotion(),
    background=Motion.OFF,
)

@pyrolyze
def App():
    current, replace_policy = use_state(policy)
    with app_context_override[MOTION_POLICY](current):
        with Qt.CQWidget():
            with Qt.CQVBoxLayout():
                Qt.CQPushButton("Reduce", on_clicked=lambda: replace_policy(
                    current.with_defaults(mode=Mode.REDUCED)))
                Qt.CQPushButton("Restore", on_clicked=lambda: replace_policy(policy))
                ResultsPane(current, rows)

root = mount_root(App, configure_store=lambda store: store.provide(MOTION_POLICY, policy))
```

The Qt sketch assumes application data `rows` and a `Results` component.
An optional scope changes defaults for descendants without adding a native
wrapper. In this example `inherited` is the current policy passed to the component.
`with_defaults` returns a copy, retaining unspecified fields.

```python
@pyrolyze
def ResultsPane(inherited, rows):
    local = inherited.with_defaults(layout=LayoutMotion(curve=Curve.SPRING))
    with app_context_override[MOTION_POLICY](local):
        Results(rows)
```

| Node argument | Resolution for that node |
| --- | --- |
| Omitted | Inherit the nearest policy’s setting for the family, including off. |
| `motion=Motion.DEFAULT` | Explicitly enable the family’s standard preset, even when its inherited default is off. |
| `motion=LayoutMotion(curve=Curve.EASE)` | Use this typed local recipe for the container’s direct keyed children. Descendant button defaults are unchanged. |
| `motion=Motion.OFF` | Skip local interpolation. Keep native interaction, focus and state cues. A child can still move when its parent owns placement. |

Resolve preferences **after** selecting the recipe. The most restrictive of
system, app and enclosing scope limits wins. `Mode.INSTANT` suppresses all
interpolation. `Mode.REDUCED` settles geometry immediately and permits bounded
nonspatial feedback. `Mode.NORMAL` allows the requested effects. A subtree can
tighten the limit, never weaken it. Apply changes to work already in flight.
An off family default is an opt-in choice, distinct from a hard mode limit.
Under an inherited spring layout, omission keeps spring, DEFAULT selects
easing, an explicit spring selects spring and OFF skips local interpolation.

### Live resolution in both rendering modes

The proposed motion resolver starts from the host store’s `MOTION_POLICY`
value or the key factory’s `MotionPolicy()` if unconfigured. Store provision
is single assignment. It does not create an authored provider. Never require
an unconditional `use_app_context` read of an absent authored key.

At each authored motion override, derive the effective policy from the parent
before the child can shadow it. Take the child’s full family defaults and
the stricter of its mode and the accumulated ancestor limit. Apply the live
system limit last. Reject `None` at the motion binding boundary before
generic override handling in either mode. Omit the scope to inherit. A
missing key and an explicit null must never share a meaning.

Replace values through state as shown above. Mutation and repeated store
provision are unsupported. The resolver tracks scope dependencies for
registered consumers, including omitted keywords and otherwise clean
descendants. A committed replacement, scope removal or system preference
change recomputes affected policies and retargets or settles active effects
without waiting for a layout change. Drop dependencies on unmount.

**Parity trace.** In direct and transactional rendering, start without a
provider (all off), then mount with the static button baseline alone (button
on). Enter a state-backed spring scope, reduce it mid-move and nest a NORMAL
scope. Geometry stays settled even for a locally requested spring. Restore
the parent to NORMAL and the next move uses the selected curve unless the
system still restricts it. Remove the scopes and expect the static baseline.
Repeat with unchanged child props. Reject a null policy identically in both
modes. These are proposed motion semantics, not changes to generic context.

### Generated node examples

These examples specify candidate capabilities, conditional on each family
passing the acceptance cases. Import the generated libraries as `Qt`, `Tk`
or `UI` respectively. Each row has a stable `id`, a `title` and an `open`
callback. The existing keyed loop owns identity.

```python
@pyrolyze
def QtRows(rows):
    with Qt.CQWidget():
        with Qt.CQVBoxLayout(motion=LayoutMotion(curve=Curve.EASE)):
            for row in keyed(rows, key=lambda item: item.id):
                Qt.CQPushButton(row.title, on_clicked=row.open, motion=ButtonMotion())
```

The layout owns move, resize, entry and exit. The button owns hover, immediate
press, release and focus feedback. Keep the generated event binding intact.
A local button recipe cannot change the layout’s curve.

```python
@pyrolyze
def TkRows(rows):
    with Tk.CFrame(motion=Motion.DEFAULT):
        with mount(Tk.mounts.pack(fill="x")):
            for row in keyed(rows, key=lambda item: item.id):
                with Tk.CFrame():
                    with mount(Tk.mounts.pack(side="left")):
                        Tk.CLabel(text=row.title, bg=row.colour, motion=BackgroundMotion())
                        Tk.CButton(text="Open", on_command=row.open)
```

Here the outer frame requests the default layout transition. The button
inherits its app setting. The label’s `bg` supplies the committed colour.
`BackgroundMotion()` interpolates subsequent changes from the displayed colour
to that target without overshoot. Initial mount sets the target directly.
A transient movement highlight is optional and must clear to the latest
committed colour. Avoid inferring a colour target from arbitrary stylesheets.

```python
@pyrolyze
def MacCommand(open_item):
    UI.button(title="Open", on_click=open_item, motion=Motion.DEFAULT)
```

This last example would require AppKit button feedback registration. It makes
no claim about automatic `NSStackView` animation.

### Generation and runtime boundaries

1. **Backend registration** lists effects per family and placement route.
   Record who owns geometry, colour, hit testing and exit cleanup. Prove each
   route separately, including Tk pack versus grid.
2. **Generation** exposes a keyword-only `motion` only for registered nodes.
   For a button its type is `ButtonMotion | Motion | MissingType` with default
   `MISSING`. `Motion` contains only `DEFAULT` and `OFF`. A layout accepts
   `LayoutMotion` in place of `ButtonMotion`. Reject unsupported keywords or
   mismatched recipes during author validation. Never forward them as toolkit
   properties.
3. **Runtime helpers** resolve policy, match keys across commits, sample
   displayed bounds and effects, retarget on the backend clock and retire
   resources on completion, interruption or unmount. If a registered route is
   unavailable at runtime, apply the final state immediately for that effect.
   Keep command delivery independent of frame callbacks.

## Evidence and limits

*UI Motion Research and Architecture.docx*, especially “Empirical Evidence on
Learnability, Orientation, and Cognitive Trade-Offs” and “Platform Motion
Systems”, supports using motion to explain spatial relationships and treating
colour separately. The requirements and API above are design recommendations.

The Windows [Qt 6](probes/run_layout_motion.py) and [Tk](probes/run_layout_motion_tk.py)
probes exercised real keyed controls in a custom column. The
[shared checks](probes/motion_checks.py) sampled intermediate and final bounds,
colour, identity and spring velocity across interruptions. The probes also
compared highlighting all moving rows with highlighting only the initiator.
They establish feasibility for that column. They do not establish a preferred
highlight, universal layout support or a performance guarantee.

The [probe timings](probes/motion_common.py) of 180 ms for easing and 420 ms for
the spring are tunable examples. Spring behaviour, extra emphasis and decorative
delight are optional. Reduced motion was selected manually. System preference
integration, accessibility during exits and overlapping hit targets remain
unverified.

The macOS [AppKit probe](probes/appkit_motion.py) moved one PyRolyze-mounted
native button inside a layer-backed view. With `NSView.animator()`, the model
frame jumped to the destination. Native hit testing missed the presentation
centre in three of five samples. Direct frame updates hit that centre in all
48 samples of a separate run. At reversal, y stayed at 34.58 points and the
background stayed at RGB (63, 193, 176). The button action fired once on a
programmatic click after settling. That first experiment used a single view.

### Native reflow results

**All three toolkits computed the destination rectangles.** Each probe gave
the native manager a placeholder for each active key, with size hints or
constraints, spacing and order. The probe read the resulting slot bounds and
directly positioned the real controls over them, interpolating from their
displayed frames. The manager remained free to reflow the slots. The probe
chose how an entering or departing control grew or collapsed, since one end
of that transition has no layout slot.

| Probe | Native placement | Observed behaviour |
| --- | --- | --- |
| [Qt 6 on Windows](probes/run_native_reflow_qt.py) | `QVBoxLayout` and `QGridLayout` | On a box-to-grid switch, Amber moved from x=0 through 117 to 332 while its width changed from 658 to 326 pixels. `childAt` found the moving Resize button. |
| [Tk on Windows](probes/run_native_reflow_tk.py) | `pack` and `grid` | Amber moved from x=3 through 129 to 343 while its width changed from 674 to 334 pixels. `winfo_containing` found the moving Resize button. |
| [AppKit on macOS](probes/run_native_reflow_appkit.py) | `NSStackView` and `NSGridView` | Direct frame updates passed 143 of 143 programmatic hit tests at the foreground button’s presentation centre. Surviving buttons retained identity. Reinserting Amber produced a fresh button. |

The [Windows checks](probes/native_reflow.py) compared settled controls with
fresh reads of the slots after layout switches, reordering, card and window
resizing, gap changes, removal and insertion. They also interrupted a switch
and changed motion policies mid-flight. AppKit checked exact settled bounds,
card resizing, an interrupted reversal, removal and reinsertion. Widening the
Mac window separately increased the native stack slot width from 484 to 544
points. Programmatic actions on a survivor and the reinserted button fired
after settling.

These results support **native measurement with separate presentation**.
The managers owned placeholders throughout the transitions. The probes did
not show that a manager can continuously own a moving control’s frame while
another writer animates it. Sampled hit tests do not establish physical
pointer delivery, focus continuity or correct targeting at every overlap.
The Windows probes retain exiting keys during collapse. The AppKit probe
temporarily reparents buttons and commits removal after collapse. Neither
demonstrates immediate logical teardown or accessible, inert exits.

**Next experiment.** Compare the slot approach with controls kept under
native layout ownership during interrupted reflow and live window resizing.
Test physical clicks, keyboard focus and accessibility during overlap and
same-key reinsertion. Require the same logical lifetime as instant mode.
Use instant placement wherever a route cannot meet those guarantees.
