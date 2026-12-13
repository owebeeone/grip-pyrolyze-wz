# PyRolyze motion design draft

## Proposed minimum requirements and acceptance cases

Motion should help users track what changed. Run these cases for each backend
and widget family that claims support. Use the same interaction in instant mode
as the reference for logical state, final geometry and input behaviour.

| Minimum | Acceptance case |
| --- | --- |
| Preserve spatial continuity for stable keys. | Reorder and resize a middle row, insert one above it, then remove it. Surviving rows retain their native identity and local state, move through intermediate bounds and finish at the layout’s exact targets. Neighbours close the gap together. |
| Commit logical changes immediately. | Remove a row and issue another command before the exit finishes. The second command sees the updated order. Cancelling the animation or closing the window never delays, repeats or reverses the action. |
| Keep input aligned with the display. | Click a moving control at its visible position. Only the visible target responds. Focus follows a surviving key. Removing the focused row transfers focus to a valid control immediately. Any remaining exit visual ignores pointer and keyboard input and leaves the accessibility tree. |
| Give immediate, persistent feedback. | Hover, press, release, cancel, then Tab to a button and activate it with Space. Press feedback begins on input. Release and cancellation clear it. Activation fires once. Focus and meaningful state remain legible with animation and colour removed, using outlines, labels or symbols. |
| Retarget from the current presentation. | Reverse halfway through a move, then resize during the reversal. Sample either side of each interruption. There is no jump to an earlier endpoint, queued replay or stale completion. A velocity-preserving spring also carries the sampled velocity forward. |
| Separate space from bounded effects. | Interrupt a highlight during a spring reversal. Colour stays between the base and accent values and returns to the current base state. Spatial overshoot cannot drive colour outside its range. |
| Honour motion preferences live. | Switch to reduced motion mid-flight through either the app or the system. Geometry settles immediately. Brief nonspatial feedback may remain. Instant mode cancels all interpolation. Both retain focus and state cues. |

## Proposed author API

**Draft only.** The examples use existing PyRolyze mounting, context and keyed
loop conventions. The `pyrolyze.motion` module, policy key and generated
`motion=` parameters are proposals. The probes use local adapters.

### App defaults and subtree scope

Use one typed context value. Each family starts off for compatibility with
existing apps. Here the app opts into button feedback and leaves layout and
background interpolation opt-in. Use the selected backend’s `mount_root`.

```python
from pyrolyze.api import app_context_override, keyed, mount, pyrolyze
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
root = mount_root(App, configure_store=lambda store: store.provide(MOTION_POLICY, policy))
```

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
programmatic click after settling. These are view-level measurements, without
physical pointer input or native stack reflow. Prefer direct placement for
the next interactive experiment unless hit testing can follow presentation.

**Next experiment.** Run the same cases with native box and grid layouts,
including window resize during reflow. Determine whether each backend can
obtain target bounds and animate children without competing with native
placement. Keep instant placement for families that cannot meet the contract.
