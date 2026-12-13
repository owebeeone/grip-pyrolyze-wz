"""Opt-in Magic Tabs redesign acceptance cases using the existing fixture hosts."""

import argparse
from pathlib import Path
import runpy
import subprocess
import sys


WORKSPACE = Path(__file__).resolve().parents[2]

CORE = r'''
from pyrolyze.compiler import load_transformed_namespace
from pyrolyze.magic_tabs import Applied, LayoutVariant, PaneGroup, TabBinding, Unchanged, Workbench
from pyrolyze.magic_tabs.drag import DockDrag, PaneHit, TabHit

content = load_transformed_namespace("""
from pyrolyze.api import pyrolyze
@pyrolyze
def inspector(_context):
    pass
""", module_name="redesign_acceptance")["inspector"]

wide = PaneGroup(("left", "right"))
variants = (LayoutVariant("wide", wide, "right", min_width=600),
            LayoutVariant("narrow", "single", "single"))
def workbench():
    desk = Workbench(("left", "right"), lambda request: TabBinding(request.descriptor, content),
                     responsive=variants, allow_detach=True)
    desk.register_outlet()
    return desk

desk = workbench()

def open_tab(name, pane):
    result = desk.open(name, region=pane)
    assert isinstance(result, Applied)
    return result.tab_id

def pane_order(arrangement):
    return {pane.id: tuple(tab.id for tab in pane.tabs) for pane in arrangement.regions}
'''

CORE_CASES = {
    "collapsed-open-and-detach": '''
failures = []
for command in ("open", "detach"):
    desk = workbench()
    a = open_tab("A", "left")
    b = open_tab("B", "left")
    c = open_tab("C", "right")
    binding = desk._binding(b)
    desk.report_extent(390, 300)
    before = desk.snapshot
    if command == "open":
        expected_left = (a, b, open_tab("D", "left"))
    else:
        expected_left = (a,)
        assert isinstance(desk.detach(b), Applied)
        assert desk.presentation.floating[0].tab.id == b and desk._binding(b) is binding
    committed = desk.snapshot
    assert committed.revision == before.revision + 1
    desk.report_extent(680, 300)
    expected = {"left": expected_left, "right": (c,)}
    assert desk.snapshot is committed and pane_order(desk.presentation) == expected
    if pane_order(committed) != expected:
        failures.append(command)
assert not failures, f"commands rewrote unrelated committed placements: {failures}"
''',
    "close-remembers-selection": '''
a = open_tab("A", "left")
e = open_tab("E", "left")
b = open_tab("B", "right")
open_tab("C", "right")
desk.select(e)
desk.report_extent(390, 300)
assert isinstance(desk.close(e), Applied)
closed = desk.snapshot
assert closed.active == desk.presentation.active == b and closed.regions[1].selected == b
assert isinstance(desk.select(b, from_region="single"), Unchanged) and desk.snapshot is closed
desk.select(a, from_region="single")
committed = desk.snapshot
desk.report_extent(680, 300)
assert desk.snapshot is committed
assert desk.presentation.regions[1].selected == b, "wide pane recovered a stale selection"
''',
    "emergency-order": '''
a = open_tab("A", "left")
b = open_tab("B", "left")
c = open_tab("C", "right")
bindings = tuple(desk._binding(item) for item in (a, b, c))
desk.report_extent(300, 240)
assert isinstance(desk.split(c, region="single", edge="right"), Applied)
narrow_split = desk.presentation.docking_layout
desk.report_extent(90, 300)
before = desk.snapshot
drag = DockDrag(desk, "single", b)
pane = PaneHit("single", (0, 0, 90, 300),
               (TabHit(a, (0, 0, 24, 24)), TabHit(b, (24, 0, 24, 24)), TabHit(c, (48, 0, 24, 24))),
               (0, 0, 90, 24))
cue = drag.resolve(pane, (4, 12))
assert cue is not None and cue.before == a
assert isinstance(drag.release(cue, cue), Applied)
committed = desk.snapshot
assert committed.revision == before.revision + 1
assert pane_order(desk.presentation) == {"single": (b, a, c)}
desk.report_extent(680, 300)
assert pane_order(desk.presentation) == {"left": (a, b), "right": (c,)}
desk.report_extent(300, 300)
assert desk.presentation.docking_layout == narrow_split
desk.report_extent(90, 300)
assert desk.snapshot is committed and desk.presentation.active == b
assert all(desk._binding(item) is binding for item, binding in zip((a, b, c), bindings, strict=True))
assert pane_order(desk.presentation) == {"single": (b, a, c)}, "emergency reorder was lost"
''',
}

APPKIT = r'''
from AppKit import (
    NSApplication, NSColor, NSEvent, NSEventTypeLeftMouseDown, NSEventTypeLeftMouseDragged,
    NSEventTypeLeftMouseUp, NSRectFill, NSView,
)
from pyrolyze_appkit.extensions._tab_docking import AppKitDocking

class ForegroundCover(NSView):
    def isOpaque(self):
        return True
    def drawRect_(self, dirty):
        NSColor.redColor().setFill()
        NSRectFill(dirty)

sessions = []
initialize = AppKitDocking.__init__

def capture(self, *args, **kwargs):
    initialize(self, *args, **kwargs)
    sessions.append(self)

AppKitDocking.__init__ = capture
events = []
workbench = Workbench(("left", "right"), bind)
root = mount_root(namespace["app"], workbench)

def setup(width):
    root.show()
    main, = root.windows
    main.setContentSize_((width, 400))
    moving = open_tab("Inspector", "left")
    resident = open_tab("Resident", "right")
    drain()
    docking, = sessions
    return main, docking, moving, resident

def tab_point(docking, region):
    slot = docking._measure(region, docking._panes[region]).tabs[0]
    x, y, _, height = slot.bounds
    return x + 4, y + height / 2

def send(main, docking, kind, point):
    event = NSEvent.mouseEventWithType_location_modifierFlags_timestamp_windowNumber_context_eventNumber_clickCount_pressure_(
        kind, docking._to_view(point, None), 0, 0.0, main.windowNumber(), None, 1, 1, 1.0,
    )
    NSApplication.sharedApplication().sendEvent_(event)

def paint(main):
    main.displayIfNeeded()
    drain()
'''

APPKIT_CASES = {
    "fractional-strip": '''
try:
    main, dock, moving, resident = setup(180)
    pane = dock._measure("right", dock._panes["right"])
    x, _, _, _ = pane.tabs[0].bounds
    _, y, _, height = pane.strip
    target = (x + 2, y + height - 0.25)
    strip = dock._strips["right"][0]
    assert dock._hit(target) is strip, (target, pane)
    send(main, dock, NSEventTypeLeftMouseDown, tab_point(dock, "left"))
    send(main, dock, NSEventTypeLeftMouseDragged, target)
    paint(main)
    assert dock._marker.painted is not None
    send(main, dock, NSEventTypeLeftMouseUp, target)
    drain()
    assert tuple(pane.id for pane in workbench.presentation.regions) == ("left", "right"), (
        "native strip hit committed a split instead of an insertion"
    )
    assert tuple(tab.id for tab in workbench.presentation.regions[1].tabs) == (moving, resident)
finally:
    root.close()
''',
    "queued-source-detach": '''
try:
    main, dock, _, _ = setup(680)
    start, target = tab_point(dock, "left"), tab_point(dock, "right")
    before = workbench.snapshot
    send(main, dock, NSEventTypeLeftMouseDown, start)
    send(main, dock, NSEventTypeLeftMouseDragged, target)
    paint(main)
    assert dock._marker.painted is not None
    send(main, dock, NSEventTypeLeftMouseUp, target)
    source = dock._strips["left"][0]
    dock.strip_unmounted("left", source)
    source.removeFromSuperview()
    assert source.window() is None and workbench.snapshot is before
    drain()
    assert workbench.snapshot is before, "queued release outlived its source attachment"
finally:
    root.close()
''',
    "covered-insertion": '''
try:
    main, dock, _, _ = setup(680)
    start, target = tab_point(dock, "left"), tab_point(dock, "right")
    before = workbench.snapshot
    send(main, dock, NSEventTypeLeftMouseDown, start)
    send(main, dock, NSEventTypeLeftMouseDragged, target)
    paint(main)
    cue = dock._marker.painted
    assert cue is not None and cue.edge is None
    x, y, width, height = cue.marker
    marker = dock._marker
    frame = marker.convertRect_toView_(((x, y), (width, height)), marker.superview())
    cover = ForegroundCover.alloc().initWithFrame_(frame)
    send(main, dock, NSEventTypeLeftMouseUp, target)
    marker.superview().addSubview_(cover)
    assert dock._hit(target) is dock._strips["right"][0]
    assert dock._hit((x + 1, y + height / 2)) is cover
    drain()
    assert workbench.snapshot is before, "queued release used an insertion line now covered by another view"
finally:
    root.close()
''',
}

TK_CASE = r'''
from pyrolyze_tk.extensions._tab_docking import TkDocking

sessions = []
initialize = TkDocking.__init__

def capture(self, *args, **kwargs):
    initialize(self, *args, **kwargs)
    sessions.append(self)

TkDocking.__init__ = capture
show()
try:
    window.geometry("680x400")
    open_inspector("moving", "left")
    open_inspector("resident", "right")
    flush()
    dock, = sessions
    left.focus_force()
    flush()
    pane = left.master
    measured = dock._measure("left", dock._panes["left"],
                             (pane.winfo_rootx(), pane.winfo_rooty(), pane.winfo_width(), pane.winfo_height()))
    x, y, width, height = measured.tabs[0].bounds
    source = x + width // 2, y + height // 2
    pane = right.master
    target = pane.winfo_rootx() + pane.winfo_width() - 4, pane.winfo_rooty() + pane.winfo_height() // 2

    def send(sequence, point):
        x, y = point
        left.event_generate(sequence, x=x - left.winfo_rootx(), y=y - left.winfo_rooty(), rootx=x, rooty=y)

    before = desk.snapshot
    send("<ButtonPress-1>", source)
    send("<B1-Motion>", target)
    flush()
    cue = dock._painted
    assert cue is not None and cue.divider is not None
    x, y, width, height = cue.divider
    surface = dock._root
    cover = tk.Frame(surface, background="red")
    cover.place(x=x - surface.winfo_rootx(), y=y - surface.winfo_rooty(), width=width, height=height)
    cover.lift()
    flush()
    assert surface.winfo_containing(x + 1, y + height // 2) is cover
    assert surface.winfo_containing(*target) is right
    send("<ButtonRelease-1>", target)
    flush()
    assert desk.snapshot is before, "release used a split divider covered by another widget"
finally:
    root.close()
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=("core", "appkit", "tk"))
    args = parser.parse_args()
    if args.backend == "core":
        harness, cases = CORE, CORE_CASES
    elif args.backend == "appkit":
        fixture = WORKSPACE / "pyrolyze-appkit/tests/test_magic_tabs.py"
        harness, cases = runpy.run_path(str(fixture))["_HARNESS"] + APPKIT, APPKIT_CASES
    else:
        fixture = WORKSPACE / "pyrolyze-tk/tests/test_magic_tabs_tk.py"
        harness = runpy.run_path(str(fixture))["_HARNESS"]
        cases = {"covered-divider": TK_CASE}

    failed = False
    for name, case in cases.items():
        result = subprocess.run([sys.executable, "-c", harness + case], capture_output=True, text=True,
                                timeout=30, check=False)
        print(f"{name} → {'FAIL' if result.returncode else 'PASS'}", flush=True)
        if result.returncode:
            print(result.stderr or result.stdout, end="", flush=True)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
