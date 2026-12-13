"""PyRolyze Tk native layout experiment. Pass --check for the integration exercise."""

import sys
import tkinter as tk

from pyrolyze_tk.native_host import mount_root

from native_reflow import NativeReflow, component, exercise
from run_layout_motion_tk import TkColumn


class TkReflow(NativeReflow, TkColumn):
    def attach(self, frame):
        self.frame = frame
        frame.pack_propagate(False)
        frame.configure(width=680, height=600)
        self.pending = None
        self.stage = None
        frame.bind("<Configure>", lambda e: self.schedule(), add="+")
        self.schedule()

    def controls(self, panel):
        super().controls(panel)
        style = dict(bg=panel.cget("bg"), fg="#233552", font=("Segoe UI", 10))
        tk.Label(panel, text="Layout", **style).grid(row=2, column=0, sticky="w")
        self.mode = tk.StringVar(panel, "Box")
        self.gaps = tk.BooleanVar(panel, False)
        for i, name in enumerate(("Box", "Grid")):
            button = tk.Radiobutton(panel, text=name, variable=self.mode, value=name,
                                    command=self.reflow, **style)
            self.options[name] = button
            button.grid(row=2, column=i+1, sticky="w", padx=6, pady=3)
        gaps = tk.Checkbutton(panel, text="Wide gaps", variable=self.gaps,
                              command=self.reflow, **style)
        gaps.grid(row=2, column=3, columnspan=2, sticky="w")
        self.options["Gaps"] = gaps

    def feedback(self, button):
        super().feedback(button)
        if button.cget("text") in ("↑", "↓", "Resize", "Remove"):
            button.configure(padx=3, pady=1, width=2 if button.cget("text") in ("↑", "↓") else 7)

    def reflow(self):
        self.configure_layout(self.mode.get() == "Grid", self.gaps.get())

    def schedule(self):
        if self.pending is None:
            self.pending = self.frame.after_idle(self.relayout)

    def relayout(self):
        self.pending = None
        if self.frame.winfo_ismapped():
            self.begin()

    def arrange(self):
        # Restore presentation immediately after PyRolyze replays pack.
        for k in self.order + self.exits:
            row = self.rows[k]
            if row.winfo_manager() == "pack":
                row.pack_forget()
            if k in self.positions:
                x, y, w, h = self.rect(k)
                row.place(x=x, y=y, width=w, height=h)
        if self.stage:
            self.stage.destroy()
        self.stage = tk.Frame(self.frame, bg=self.frame.cget("bg"))
        self.stage.place(relwidth=1, relheight=1)
        self.stage.lower()
        self.stage.pack_propagate(False)
        self.stage.grid_propagate(False)
        self.slots = {}
        gap = 8 if self.roomy else 3
        self.frame.update_idletasks()
        for index, k in enumerate(self.order):
            row = self.rows[k]
            slot = tk.Frame(self.stage, width=row.winfo_reqwidth(), bg=self.stage.cget("bg"),
                            height=row.winfo_reqheight() + (32 if k == self.expanded else 0))
            self.slots[k] = slot
            if self.grid:
                r, c = divmod(index, 2)
                slot.grid(row=r, column=c, sticky="ew", padx=gap, pady=gap)
            else:
                slot.pack(fill="x", padx=gap, pady=gap)
        if self.grid:
            for c in range(2):
                self.stage.columnconfigure(c, weight=1, uniform="cards")
        self.stage.update_idletasks()

    @staticmethod
    def geometry(widget):
        return widget.winfo_x(), widget.winfo_y(), widget.winfo_width(), widget.winfo_height()

    def measure(self):
        return {k: self.geometry(slot) for k, slot in self.slots.items()}

    def start_clock(self):
        self.timer = self.frame.after(15, self.tick)

    def stop_clock(self):
        if self.timer:
            self.frame.after_cancel(self.timer)
            self.timer = None

    def paint(self):
        self.caption.configure(text=self.status())
        for k in self.order + self.exits:
            row = self.rows[k]
            x, y, w, h = self.rect(k)
            row.place(x=x, y=y, width=w, height=h)
            colour = self.colour(k)
            row.configure(bg=colour, highlightbackground="#284676" if k == self.initiator else colour)
            for child in row.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg=colour)
                elif isinstance(child, tk.Button):
                    child.configure(state="disabled" if k in self.exits else "normal")
        if self.initiator in self.positions:
            self.rows[self.initiator].lift()


def check(lab, window):
    def wait(ms):
        window.after(ms, window.quit)
        window.mainloop()

    def button(action, key=None):
        if action in lab.options:
            return lab.options[action]
        label = {"slow": "Slow motion", "add": "+ Add"}.get(action, action.title())
        parent = lab.rows[key] if key is not None else lab.frame.master.winfo_children()[2]
        return next(child for child in parent.winfo_children()
                    if "text" in child.keys() and child.cget("text") == label)

    def hit(key):
        target = button("resize", key)
        x = target.winfo_rootx() + target.winfo_width() // 2
        y = target.winfo_rooty() + target.winfo_height() // 2
        return window.winfo_containing(x, y) == target

    def resize():
        window.geometry(f"{window.winfo_width()+60}x{window.winfo_height()}")

    exercise(lab, wait, lambda *args: button(*args).invoke(), resize, hit)


if __name__ == "__main__":
    lab = TkReflow()
    root = mount_root(component("layout_motion_tk"), lab, title="PyRolyze   /   Tk native reflow")
    window = root.host.root
    window.protocol("WM_DELETE_WINDOW", window.quit)
    window.geometry("+755+45")
    header, hint = lab.frame.master.winfo_children()[:2]
    header.configure(text="Native layouts   /   Tk")
    hint.configure(text="Switch Box ↔ Grid mid-slide, widen gaps, or resize a card or the window.")
    window.minsize(704, 836)
    try:
        if "--check" in sys.argv:
            root.host.show()
            check(lab, window)
        else:
            sys.exit(root.host.run())
    finally:
        root.close()
