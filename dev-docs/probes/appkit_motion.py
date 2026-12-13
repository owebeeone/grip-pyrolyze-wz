"""macOS GUI probe. Run with the AppKit member environment, optionally --capture.

Only the probe's content view is rendered to PNGs in the current directory.
No desktop capture, event injection, app activation or production hooks.
"""

import argparse
import sys
from time import perf_counter

SOURCE = """
from pyrolyze.api import pyrolyze
from pyrolyze_appkit.generated_library import AppKitUiLibrary as UI

@pyrolyze
def probe(clicked):
    with UI.view(frame=((0, 0), (400, 260))):
        with UI.view(frame=((20, 20), (360, 60))):
            UI.button(title="Track me", frame=((120, 13), (120, 34)), on_click=clicked)
"""


def run(capture):
    import AppKit as A
    from Foundation import NSDate, NSRunLoop
    from pyrolyze.compiler import load_transformed_namespace
    from pyrolyze.runtime import RenderContext, dirtyof
    from pyrolyze_appkit.native_host import NativeAppKitHost

    def pump(seconds):
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(seconds))

    A.NSApplication.sharedApplication()
    host = NativeAppKitHost(content_rect=((60, 60), (400, 260)), title="PyRolyze motion probe")
    context = RenderContext()
    clicks = []
    try:
        form = load_transformed_namespace(SOURCE, module_name="motion_form")["probe"]
        form._pyrolyze_meta._func(context, dirtyof(clicked=True), lambda: clicks.append(True))
        host.reconcile(context.committed_ui())
        window = host.window
        root = window.contentView()
        row = root.subviews()[0]
        button = row.subviews()[0]
        root.setWantsLayer_(True)
        row.setWantsLayer_(True)
        fill = A.NSBox.alloc().initWithFrame_(row.bounds())
        fill.setBoxType_(A.NSBoxCustom)
        fill.setBorderWidth_(0)
        fill.setCornerRadius_(10)
        row.addSubview_positioned_relativeTo_(fill, A.NSWindowBelow, button)
        base = A.NSColor.colorWithSRGBRed_green_blue_alpha_(0.89, 0.92, 0.97, 1)
        accent = A.NSColor.colorWithSRGBRed_green_blue_alpha_(0.15, 0.74, 0.66, 1)
        fill.setFillColor_(base)
        window.orderBack_(None)
        pump(0.15)

        def hit(y):
            return root.hitTest_((200, y + 30)) is button

        def snapshot(name):
            if capture:
                bitmap = root.bitmapImageRepForCachingDisplayInRect_(root.bounds())
                root.cacheDisplayInRect_toBitmapImageRep_(root.bounds(), bitmap)
                png = bitmap.representationUsingType_properties_(A.NSBitmapImageFileTypePNG, {})
                assert png.writeToFile_atomically_(name + ".png", True)

        def presentation():
            return row.layer().presentationLayer().frame().origin.y

        def rgb():
            colour = fill.fillColor().colorUsingColorSpace_(A.NSColorSpace.sRGBColorSpace())
            return tuple(round(channel * 255) for channel in
                         (colour.redComponent(), colour.greenComponent(), colour.blueComponent()))

        print("initial", row.frame(), button.frame(), hit(20), window.isVisible(), rgb())
        assert hit(20) and not hit(180) and abs(presentation() - 20) < 1
        original = rgb()
        snapshot("start")
        A.NSAnimationContext.beginGrouping()
        A.NSAnimationContext.currentContext().setDuration_(0.6)
        row.animator().setFrameOrigin_((20, 180))
        A.NSAnimationContext.endGrouping()
        misses = 0
        for _ in range(5):
            pump(0.1)
            model = row.frame().origin.y
            shown = presentation()
            misses += not hit(shown)
            print("animator", round(model, 1), round(shown, 1), hit(shown), hit(180))
        pump(0.25)
        print("animator visible-centre misses", misses, "of 5")
        assert hit(180) and abs(presentation() - 180) < 1

        # Update real geometry on the main run loop. Interrupt the descent and
        # use the current frame and fill as the start of the return trip.
        samples = []
        captured_return = False
        for leg, target in enumerate((20, 180)):
            start = row.frame().origin.y
            start_colour = fill.fillColor()
            end_colour = accent if leg == 0 else base
            started = perf_counter()
            first = True
            while True:
                fraction = 0 if first else min(1, (perf_counter() - started) / 0.65)
                if not leg:
                    fraction = min(fraction, 0.55)
                progress = 1 - (1 - fraction) ** 3
                y = start + (target - start) * progress
                row.setFrameOrigin_((20, y))
                fill.setFillColor_(start_colour.blendedColorWithFraction_ofColor_(progress, end_colour))
                window.displayIfNeeded()
                pump(0.016)
                actual = row.frame().origin.y
                shown = presentation()
                samples.append((actual, shown, hit(shown), hit(actual)))
                if leg and first:
                    print("retarget", round(start, 2), round(actual, 2), rgb())
                    assert abs(actual - start) < 1 and rgb() == interrupted
                first = False
                if not leg and fraction >= 0.55:
                    interrupted = rgb()
                    print("interrupted", round(actual, 2), round(shown, 2), interrupted)
                    assert 20 < actual < 180 and interrupted != original
                    snapshot("interrupted")
                    break
                if leg and fraction >= 1:
                    break
                if leg and fraction >= 0.2 and not captured_return:
                    snapshot("returning")
                    captured_return = True
        print("direct frames", len(samples), "model hits", sum(s[3] for s in samples),
              "presentation hits", sum(s[2] for s in samples),
              "max layer lag pt", round(max(abs(s[0] - s[1]) for s in samples), 2))
        print("final", row.frame().origin.y, presentation(), rgb(), hit(180), hit(20))
        assert all(s[3] for s in samples)
        assert row.frame().origin.y == 180 and hit(180) and not hit(20) and rgb() == original
        snapshot("settled")
        button.performClick_(None)
        pump(0.05)
        assert len(clicks) == 1
        print("PASS: original native button action fired once")
    finally:
        host.close()
        context.close_app_contexts()


if __name__ == "__main__":
    if sys.platform != "darwin":
        raise SystemExit("Requires a macOS GUI session with PyRolyze AppKit and PyObjC Cocoa")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    run(parser.parse_args().capture)
