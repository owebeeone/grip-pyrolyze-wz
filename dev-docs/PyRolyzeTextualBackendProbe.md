# PyRolyze Textual backend probe

**Decision: defer.** Revisit when a specific workflow benefits from staying in
the terminal, such as an interactive selector that returns a value to a shell
pipeline. We found no compelling first application in this workspace. GWZ is
already under active development, Gadren covers remote monitoring and Gyldan
Admin already has a suitable desktop UI.

## What the generator handled

The in-memory probe used Python 3.12 and Textual 8.2.8. It ran PyRolyze's
`discover_widget_classes` on `textual.widgets` and `textual.containers` with
`textual.widget:Widget` as the base, then kept classes exported by those
modules. This filter matters. An unrestricted scan included internal widgets
whose class-valued defaults produced invalid Python source.

| Public surface | Classes | Typed, non-variadic constructor parameters |
| --- | ---: | ---: |
| Widgets | 42 | 317 |
| Containers | 14 | 79 |
| Total | 56 | 396 |

`generate_grouped_library_sources` emitted 6,119 lines of Python. All 56
classes passed the source compilation check. The probe did not import the
generated library or run a PyRolyze view through it.

The generic scanner inferred **zero updateable properties and zero mount
points**. Separate inspection found 105 directly declared reactive descriptors
and 60 nested message classes. These are candidates for discovery rules.
They do not establish which values are safe to set or which messages should
become public callbacks. The experiment gives no reliable percentage for
total implementation effort.

## What remains uncertain

The existing MountableEngine could handle reconciliation. A Textual host
would need to schedule flushes on the app loop, map messages to the current
callbacks and coordinate mount and removal completion with PyRolyze lifecycle
hooks. Textual's [widget API](https://textual.textualize.io/api/widget/)
returns awaitable handles for mounting and removal.

If revisited, test a keyed list of editable rows first. Reorder the rows
while editing, then remove the focused row. Check widget identity, draft text,
focus, callback bindings and disposal order. Textual's built-in
[recompose](https://textual.textualize.io/guide/reactivity/#recompose)
replaces children, so using it for the entire list would defeat that test.

## What PUI demonstrated

Run the [PUI cookbook](https://github.com/buganini/PUI#cookbook) locally with

```powershell
uv run --no-project --python 3.12 --with "QPUIQ[textual,cookbook]==1.13" --with "textual==8.2.8" python -m PUI.cookbook textual
```

The cookbook ran in Windows Terminal. In a separate headless run,
[Textual Pilot](https://textual.textualize.io/guide/testing/) selected
ProgressBar and clicked +5 five times. The value rose from 50 to 75.
This exercised PUI's adapter. We found no independent production application
using PUI with Textual in the public material reviewed.

## Why PUI switched from Urwid

The author gave no explicit reason in the commits, changelog or issues reviewed.
In March 2023, PUI [changed its reconciler](https://github.com/buganini/PUI/commit/5aa9d541d233332671c36fafcdf9fa3f18f470ea)
to accommodate child-first construction for Urwid and parent-first construction
for Flet. The flag was already gone [before the switch](https://github.com/buganini/PUI/blob/e50b0fcb6b4ae9c874b53e542e2f4bbcd0648eb8/PUI/dom.py).

On 15 May 2023, PUI [removed Urwid](https://github.com/buganini/PUI/commit/dc75e6a6ca2761d9f2270cec097f84aeaa3d44de)
and [added Textual](https://github.com/buganini/PUI/commit/5ab77de6e2fbe4f2e836014fd4bbc1c010c07f32)
in consecutive commits. Both adapters initially allowed one window. By that
evening the [Textual adapter](https://github.com/buganini/PUI/blob/fb935283a2f5487d7d9aa757da5ac5103369f747/PUI/textual/__init__.py)
covered scrolling, text input, radio buttons and checkboxes. Broader widget
coverage is a plausible motivation. The history establishes neither a
limitation of Urwid itself nor a performance advantage for Textual.
