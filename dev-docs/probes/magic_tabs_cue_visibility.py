"""Feasibility probe for same-window cue exposure in AppKit and Tk."""

import argparse


def appkit_probe() -> None:
    from AppKit import (
        NSApplication, NSBackingStoreBuffered, NSColor, NSContainsRect, NSIntersectsRect,
        NSRectFill, NSView, NSWindow, NSWindowAbove, NSWindowStyleMaskBorderless, NSWindowStyleMaskTitled,
    )
    from Foundation import NSDate, NSRunLoop

    class CueView(NSView):
        def hitTest_(self, _point):
            return None

        def drawRect_(self, dirty):
            self.drawn.append(dirty)
            if self.drawing:
                NSColor.blueColor().setFill()
                NSRectFill(dirty)

    class OpaqueCover(NSView):
        def drawRect_(self, dirty):
            NSColor.redColor().setFill()
            NSRectFill(dirty)

    class PassThroughCover(OpaqueCover):
        def hitTest_(self, _point):
            return None

    def exposed(overlay, rectangle):
        window = overlay.window()
        if window is None or not window.isVisible() or overlay.isHiddenOrHasHiddenAncestor():
            return False
        if not all(NSContainsRect(area, rectangle) for area in (overlay.bounds(), overlay.visibleRect())):
            return False
        content = window.contentView()
        view = overlay
        while view is not content:
            parent = view.superview()
            if parent is None:
                return False
            footprint = overlay.convertRect_toView_(rectangle, parent)
            siblings = list(parent.subviews())
            for above in siblings[siblings.index(view) + 1:]:
                if not above.isHidden() and above.alphaValue():
                    extent = above.convertRect_toView_(above.visibleRect(), parent)
                    if NSIntersectsRect(footprint, extent):
                        return False
            view = parent
        screen_stroke = window.convertRectToScreen_(overlay.convertRect_toView_(rectangle, None))
        for foreground in NSApplication.sharedApplication().orderedWindows():
            if foreground is window:
                return True
            if foreground.isVisible() and foreground.alphaValue() and NSIntersectsRect(screen_stroke, foreground.frame()):
                return False
        return False

    NSApplication.sharedApplication()
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        ((140, 140), (250, 180)), NSWindowStyleMaskTitled, NSBackingStoreBuffered, False,
    )
    window.setReleasedWhenClosed_(False)
    try:
        content = window.contentView()
        holder = NSView.alloc().initWithFrame_(((10, 10), (180, 140)))
        content.addSubview_(holder)
        target = NSView.alloc().initWithFrame_(holder.bounds())
        holder.addSubview_(target)
        overlay = CueView.alloc().initWithFrame_(holder.bounds())
        overlay.drawn = []
        overlay.drawing = True
        holder.addSubview_(overlay)
        line = ((72, 30), (3, 80))
        # This intersects only the final point of the stroke, away from the pointer and its midpoint.
        obscured = ((73, 109), (1, 1))
        pointer = (60, 80)
        window.orderFrontRegardless()
        overlay.setNeedsDisplayInRect_(line)
        window.displayIfNeeded()
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.025))
        assert content.hitTest_(pointer) is target
        assert any(NSContainsRect(painted, line) for painted in overlay.drawn), overlay.drawn
        assert exposed(overlay, line)
        assert not exposed(overlay, ((72, 139), (3, 3))), "clipped stroke passed"

        cover = OpaqueCover.alloc().initWithFrame_(obscured)
        holder.addSubview_(cover)
        assert content.hitTest_(pointer) is target
        assert not exposed(overlay, line), "a front sibling can hide the cue while the pointer hit stays valid"
        cover.setHidden_(True)
        assert exposed(overlay, line)
        cover.removeFromSuperview()

        above_holder = PassThroughCover.alloc().initWithFrame_(
            holder.convertRect_toView_(obscured, content),
        )
        content.addSubview_(above_holder)
        covered_point = (83.5, 119.5)
        assert content.hitTest_(covered_point) is target
        assert not exposed(overlay, line), "a hit-transparent ancestor sibling can still cover a stroke"
        above_holder.removeFromSuperview()
        assert exposed(overlay, line)

        overlay.drawing = False
        overlay.setNeedsDisplayInRect_(line)
        window.displayIfNeeded()
        assert exposed(overlay, line), "clearing the drawing must preserve the pending authorization's geometry"

        frame = window.convertRectToScreen_(overlay.convertRect_toView_(obscured, None))
        child = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            frame, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, False,
        )
        child.setReleasedWhenClosed_(False)
        child.setBackgroundColor_(NSColor.redColor())
        try:
            window.addChildWindow_ordered_(child, NSWindowAbove)
            child.orderFrontRegardless()
            assert not child.isKeyWindow() and child.parentWindow() is window
            assert content.hitTest_(pointer) is target
            assert not exposed(overlay, line), "a non-key owned window can obscure a queued release's cue"
        finally:
            window.removeChildWindow_(child)
            child.close()
        assert exposed(overlay, line)
        print("AppKit PASS | clipping, sibling covers, clear pending overlay, and non-key owned window cover")
    finally:
        window.close()


def tk_probe() -> None:
    import tkinter as tk

    def bounds(widget):
        return widget.winfo_rootx(), widget.winfo_rooty(), widget.winfo_width(), widget.winfo_height()

    def overlaps(a, b):
        x, y, width, height = a
        left, top, other_width, other_height = b
        return x < left + other_width and left < x + width and y < top + other_height and top < y + height

    def exposed(marker):
        x, y, width, height = stroke = bounds(marker)
        widget = marker
        while widget is not marker.winfo_toplevel():
            parent = widget.master
            left, top, w, h = bounds(parent)
            if not widget.winfo_viewable() or not (left <= x and x + width <= left + w
                                                   and top <= y and y + height <= top + h):
                return False
            siblings = parent.winfo_children()
            if any(above.winfo_viewable() and overlaps(stroke, bounds(above))
                   for above in siblings[siblings.index(widget) + 1:] if not isinstance(above, tk.Toplevel)):
                return False
            widget = parent
        return True

    root = tk.Tk()
    try:
        root.geometry("250x180")
        holder = tk.Frame(root)
        holder.place(x=10, y=10, width=180, height=140)
        target = tk.Frame(holder, background="white")
        target.place(x=0, y=0, relwidth=1, relheight=1)
        marker = tk.Frame(holder, background="blue")
        exposure = []
        marker.bind("<Expose>", lambda event: exposure.append((event.width, event.height)))
        marker.place(x=72, y=30, width=3, height=80)
        root.update()
        px, py = holder.winfo_rootx(), holder.winfo_rooty()
        assert root.winfo_containing(px + 55, py + 50) is target
        assert exposed(marker)
        assert (3, 80) in exposure
        exposure.clear()
        marker.place_forget()
        marker.place(x=72, y=30, width=3, height=80)
        acknowledged = []
        root.after_idle(lambda: root.after_idle(lambda: acknowledged.append(tuple(exposure))))
        root.update()
        assert len(acknowledged) == 1 and (3, 80) in acknowledged[0], "reused stroke did not expose before second idle"

        cover = tk.Frame(holder, background="red")
        cover.place(x=73, y=109, width=1, height=1)
        root.update()
        point = px + 73, py + 109
        assert root.winfo_containing(*point) is cover
        assert not exposed(marker)
        assert root.winfo_containing(px + 55, py + 50) is target

        # The input query can restore the marker's original position without repaint or event pumping.
        marker.lower()
        assert root.winfo_containing(px + 73, py + 50) is target
        marker.lift(target)
        assert root.winfo_containing(*point) is cover and not exposed(marker)
        cover.destroy()
        assert exposed(marker)

        cover = tk.Frame(root, background="red")
        cover.place(x=83, y=119, width=1, height=1)
        root.update()
        assert root.winfo_containing(*point) is cover and not exposed(marker)
        cover.destroy()
        assert exposed(marker)

        holder.place_configure(height=100)
        root.update()
        assert not exposed(marker), "clipped stroke passed"
        marker.destroy()
        holder.place_configure(height=140)

        def outline(x, y, width, height, stroke):
            return (
                (x, y, width, stroke),
                (x, y + height - stroke, width, stroke),
                (x, y + stroke, stroke, height - 2 * stroke),
                (x + width - stroke, y + stroke, stroke, height - 2 * stroke),
            )

        rectangles = (*outline(10, 15, 80, 100, 1), (90, 15, 4, 100), *outline(94, 15, 76, 100, 2))
        markers = []
        for x, y, width, height in rectangles:
            stroke = tk.Frame(holder, background="blue")
            stroke.place(x=x, y=y, width=width, height=height)
            markers.append(stroke)
        root.update()
        assert all(exposed(stroke) for stroke in markers), "an unobstructed full split must expose all nine strokes"

        cover = tk.Frame(holder, background="red")
        cover.place(x=10, y=15, width=1, height=1)
        root.update()
        order = holder.winfo_children()
        for stroke in markers:
            stroke.lower()
        try:
            assert root.winfo_containing(px + 91, py + 50) is target
        finally:
            for index, widget in enumerate(order):
                if widget in markers:
                    widget.lift(order[index - 1]) if index else widget.lower()
        assert holder.winfo_children() == order
        assert not exposed(markers[0])
        cover.place_configure(x=91, y=50)
        root.update()
        assert not exposed(markers[4])
        cover.destroy()
        assert all(exposed(stroke) for stroke in markers)
        system = root.tk.call("tk", "windowingsystem")
        print(f"Tk {system} PASS | full split, one-pixel corner and divider covers, and restored stack")
    finally:
        root.destroy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=("appkit", "tk"))
    if parser.parse_args().backend == "appkit":
        appkit_probe()
    else:
        tk_probe()
