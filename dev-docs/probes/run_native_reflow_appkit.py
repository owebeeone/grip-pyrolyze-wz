"""AppKit automatic reflow check. Run on macOS, optionally with --capture.

NSStackView and NSGridView lay out empty slots. Mounted controls move over
those slots. Capture renders this window's own content view only.
"""
import argparse
import sys

SOURCE = """
from pyrolyze.api import keyed, pyrolyze
from pyrolyze_appkit.generated_library import AppKitUiLibrary as UI

@pyrolyze
def card(key, clicked):
    with UI.view():
        UI.button(title=key, on_click=lambda: clicked(key))

@pyrolyze
def probe(keys, clicked):
    with UI.view():
        with UI.column(spacing=10):
            for key in keyed(keys, key=lambda name: name):
                card(key, clicked)
"""

KEYS = ("Coral", "Amber", "Mint", "Lagoon", "Iris", "Rose")


def rect(native):
    (x, y), (w, h) = native
    return x, y, w, h


def run(capture):
    import AppKit as A
    import objc
    from Foundation import NSDate, NSRunLoop
    from pyrolyze.compiler import load_transformed_namespace
    from pyrolyze.runtime import RenderContext, dirtyof
    from pyrolyze_appkit.native_host import NativeAppKitHost

    def pump(seconds):
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(seconds))

    A.NSApplication.sharedApplication()
    host = NativeAppKitHost(content_rect=((60, 60), (524, 470)), title="PyRolyze native reflow")
    context = RenderContext()
    form = load_transformed_namespace(SOURCE, module_name="native_reflow")["probe"]
    clicks = []
    try:
        form._pyrolyze_meta._func(context, dirtyof(keys=True, clicked=True), KEYS, clicks.append)
        host.reconcile(context.committed_ui())
        window = host.window
        root = window.contentView()
        root.setWantsLayer_(True)
        stack = root.subviews()[0]
        slots = dict(zip(KEYS, stack.arrangedSubviews(), strict=True))
        buttons = {k: slot.subviews()[0] for k, slot in slots.items()}
        stack.removeFromSuperview()
        background = A.NSBox.alloc().initWithFrame_(root.bounds())
        background.setBoxType_(A.NSBoxCustom)
        background.setBorderWidth_(0)
        background.setFillColor_(A.NSColor.windowBackgroundColor())
        background.setAutoresizingMask_(A.NSViewWidthSizable | A.NSViewHeightSizable)
        root.addSubview_(background)
        tiles = {}

        def present(key):
            button = buttons[key]
            assert button.title() == key
            button.removeFromSuperview()
            button.setTranslatesAutoresizingMaskIntoConstraints_(True)
            button.setBordered_(False)
            button.setFont_(A.NSFont.boldSystemFontOfSize_(15))
            button.setContentTintColor_(A.NSColor.blackColor())
            tile = A.NSBox.alloc().initWithFrame_(button.frame())
            tile.setBoxType_(A.NSBoxCustom)
            tile.setCornerRadius_(10)
            tile.setBorderWidth_(0)
            tint = A.NSColor.colorWithCalibratedHue_saturation_brightness_alpha_(
                KEYS.index(key) / len(KEYS), 0.28, 0.98, 1)
            tile.setFillColor_(tint)
            tiles[key] = tile
            root.addSubview_(tile)
            root.addSubview_(button)
            button.setWantsLayer_(True)

        for key in KEYS:
            present(key)
        header = A.NSTextField.labelWithString_("Native layout")
        header.setFont_(A.NSFont.boldSystemFontOfSize_(19))
        header.setFrame_(((20, 428), (480, 30)))
        root.addSubview_(header)
        window.orderBack_(None)
        pump(0.1)
        manager = None
        constraints = []

        def detach():
            nonlocal manager, constraints
            A.NSLayoutConstraint.deactivateConstraints_(constraints)
            constraints = []
            if manager is not None:
                manager.removeFromSuperview()
                manager = None
            for slot in slots.values():
                slot.removeFromSuperview()

        def reconcile(keys):
            # Return the native children to their declared owners during the
            # synchronous PyRolyze commit. Rehost without pumping the run loop.
            nonlocal slots, buttons
            detach()
            previous = buttons
            for k, slot in slots.items():
                tiles.pop(k).removeFromSuperview()
                slot.addSubview_(buttons[k])
                stack.addArrangedSubview_(slot)
            root.setSubviews_([stack])
            form._pyrolyze_meta._func(context, dirtyof(keys=True, clicked=True), keys, clicks.append)
            host.reconcile(context.committed_ui())
            assert window.contentView() is root and root.subviews()[0] is stack
            slots = dict(zip(keys, stack.arrangedSubviews(), strict=True))
            buttons = {k: slot.subviews()[0] for k, slot in slots.items()}
            root.setSubviews_([background, header])
            for k in keys:
                if k in previous:
                    assert previous[k] is buttons[k], k
                present(k)

        def layout(keys, grid, expanded=None):
            nonlocal manager, constraints
            detach()
            for slot in slots.values():
                slot.setTranslatesAutoresizingMaskIntoConstraints_(False)
            views = [slots[k] for k in keys]
            if grid:
                rows = [views[i:i+2] for i in range(0, len(views), 2)]
                if len(rows[-1]) == 1:
                    rows[-1].append(A.NSGridCell.emptyContentView())
                manager = A.NSGridView.gridViewWithViews_(rows)
                manager.setRowSpacing_(10)
                manager.setColumnSpacing_(12)
                manager.setXPlacement_(A.NSGridCellPlacementFill)
                manager.setYPlacement_(A.NSGridCellPlacementFill)
            else:
                manager = A.NSStackView.stackViewWithViews_(views)
                manager.setOrientation_(A.NSUserInterfaceLayoutOrientationVertical)
                manager.setDistribution_(A.NSStackViewDistributionFill)
                manager.setAlignment_(A.NSLayoutAttributeLeading)
                manager.setSpacing_(10)
            manager.setTranslatesAutoresizingMaskIntoConstraints_(False)
            root.addSubview_positioned_relativeTo_(manager, A.NSWindowBelow, None)
            constraints = [
                manager.leadingAnchor().constraintEqualToAnchor_constant_(root.leadingAnchor(), 20),
                manager.trailingAnchor().constraintEqualToAnchor_constant_(root.trailingAnchor(), -20),
                manager.topAnchor().constraintEqualToAnchor_constant_(root.topAnchor(), 56),
            ]
            for k in keys:
                slot = slots[k]
                height = slot.heightAnchor().constraintEqualToConstant_(82 if k == expanded else 52)
                height.setPriority_(999 if k == expanded else 750)
                constraints.append(height)
                if not grid:
                    constraints.append(slot.widthAnchor().constraintEqualToAnchor_(manager.widthAnchor()))
                elif slot is not views[0]:
                    constraints.append(slot.widthAnchor().constraintEqualToAnchor_(views[0].widthAnchor()))
            A.NSLayoutConstraint.activateConstraints_(constraints)
            root.layoutSubtreeIfNeeded()
            pump(0.025)
            return measure(keys)

        def measure(keys):
            return {k: rect(slots[k].convertRect_toView_(slots[k].bounds(), root)) for k in keys}

        frame_index = 0

        def record():
            nonlocal frame_index
            if capture:
                with objc.autorelease_pool():
                    bitmap = root.bitmapImageRepForCachingDisplayInRect_(root.bounds())
                    root.cacheDisplayInRect_toBitmapImageRep_(root.bounds(), bitmap)
                    png = bitmap.representationUsingType_properties_(A.NSBitmapImageFileTypePNG, {})
                    assert png.writeToFile_atomically_(f"frame-{frame_index:03}.png", True)
            frame_index += 1

        def place(k, bounds):
            x, y, width, height = bounds
            for view in (tiles[k], buttons[k]):
                view.setFrame_(((x, y), (width, height)))

        def current():
            return {k: rect(button.frame()) for k, button in buttons.items()}

        initial = layout(KEYS, False)
        for k, bounds in initial.items():
            place(k, bounds)
        window.setContentSize_((584, 470))
        root.layoutSubtreeIfNeeded()
        wider = measure(KEYS)
        assert wider["Amber"][2] > initial["Amber"][2]
        print("stack width", initial["Amber"], wider["Amber"])
        window.setContentSize_((524, 470))
        root.layoutSubtreeIfNeeded()
        assert measure(KEYS) == initial
        pump(0.08)
        first_buttons = buttons.copy()
        checks = hits = 0

        def transition(title, keys, grid, focus, expanded=None, stop=16):
            nonlocal checks, hits
            header.setStringValue_(title)
            starts = current()
            added = set(keys) - set(starts)
            removed = set(starts) - set(keys)
            if added:
                reconcile(keys)
                for k in keys:
                    if k in starts:
                        place(k, starts[k])
                    else:
                        buttons[k].setHidden_(True)
                        tiles[k].setHidden_(True)
            targets = layout(keys, grid, expanded)
            ends = targets.copy()
            for k in added:
                starts[k] = (*targets[k][:3], 1)
                buttons[k].setHidden_(False)
                tiles[k].setHidden_(False)
            for k in removed:
                buttons[k].setEnabled_(False)
                ends[k] = (*starts[k][:3], 1)
            for v in (tiles[focus], buttons[focus]):
                root.addSubview_positioned_relativeTo_(v, A.NSWindowAbove, None)
            for i in range(stop + 1):
                progress = 1 - (1 - i / 16) ** 3
                for k, end in ends.items():
                    place(k, tuple(a + (b - a) * progress for a, b in zip(starts[k], end)))
                window.displayIfNeeded()
                pump(0.016)
                displayed = current()
                if i == 0:
                    assert displayed == starts, (title, starts, displayed)
                if i == 5:
                    assert displayed[focus] not in (starts[focus], ends[focus])
                    print(title, focus, starts[focus], "via", displayed[focus], "to", ends[focus])
                x, y, w, h = rect(buttons[focus].layer().presentationLayer().frame())
                if h >= 30:
                    checks += 1
                    hits += root.hitTest_((x + w/2, y + h/2)) is buttons[focus]
                record()
            if stop == 16:
                assert displayed == ends, displayed
                if removed:
                    reconcile(keys)
                    for k in keys:
                        place(k, ends[k])
                    layout(keys, grid, expanded)
                assert current() == measure(keys) == targets
                for _ in range(4):
                    record()
            return displayed

        transition("Stack to grid", KEYS, True, "Amber")
        transition("Grid  ·  resize Amber", KEYS, True, "Amber", "Amber")
        interrupted = transition("Reverse order", KEYS[::-1], True, "Coral", stop=6)
        assert current() == interrupted
        transition("Retarget before settling", KEYS, True, "Coral")
        less = tuple(k for k in KEYS if k != "Amber")
        transition("Remove Amber", less, True, "Mint")
        transition("Insert Amber", KEYS, True, "Mint")
        transition("Grid to stack", KEYS, False, "Amber")
        transition("Stack  ·  resize Mint", KEYS, False, "Mint", "Mint")
        transition("Restore stack", KEYS, False, "Mint")
        assert all(buttons[k] is first_buttons[k] for k in less)
        assert buttons["Amber"] is not first_buttons["Amber"]
        buttons["Mint"].performClick_(None)
        buttons["Amber"].performClick_(None)
        pump(0.06)
        print("frames", frame_index, "visible-centre hits", hits, "/", checks, "actions", clicks)
        assert clicks == ["Mint", "Amber"] and hits == checks
    finally:
        host.close()
        context.close_app_contexts()


if __name__ == "__main__":
    if sys.platform != "darwin":
        raise SystemExit("Requires macOS with the PyRolyze AppKit member environment")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    run(parser.parse_args().capture)
