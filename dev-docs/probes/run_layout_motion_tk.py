"""Tk motion lab. Pass --check to exercise the controls."""
import sys
import tkinter as tk
from pathlib import Path

from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_tk.native_host import mount_root

from motion_common import Motion, POLICIES, SCOPES


class TkColumn(Motion):
    def __init__(self):
        super().__init__()
        self.rows = {}
        self.options = {}
        self.timer = None

    def attach(self, frame):
        self.frame = frame
        frame.pack_propagate(False)
        frame.after_idle(self.paint)

    def register(self, key, widget):
        self.rows[key] = widget
        widget.configure(highlightthickness=2)

    def controls(self, panel):
        self.variables = []
        style = dict(bg=panel.cget("bg"), fg="#233552", font=("Segoe UI", 10))
        for i, (name, choices) in enumerate([("Motion", POLICIES), ("Highlight", SCOPES)]):
            var = tk.StringVar(panel, choices[0])
            self.variables.append(var)
            tk.Label(panel, text=name, **style).grid(row=i, column=0, sticky="w")
            for j, label in enumerate(choices):
                button = tk.Radiobutton(panel, text=label, variable=var, value=label,
                                        command=lambda v=label: self.choose(v), **style)
                button.grid(row=i, column=j + 1, sticky="w", padx=6, pady=3)
                self.options[label] = button
        self.caption = tk.Label(panel, **style)
        self.caption.grid(row=1, column=3, columnspan=2, sticky="w")

    def choose(self, value):
        if value in POLICIES:
            self.select(policy=value)
        else:
            self.select(scope=value)

    def toggle(self):
        self.select(slow=not self.slow)

    def feedback(self, button):
        button.configure(bg="white", fg="#233552", activebackground="#dbeaff",
                         highlightcolor="#1747aa", highlightbackground="#ccd6e5",
                         highlightthickness=2, bd=1, relief="flat", padx=7, pady=3, takefocus=True)
        timer = None

        def press(event):
            if timer:
                button.after_cancel(timer)
            button.configure(bg="#99beff", activebackground="#99beff")

        def release(event):
            nonlocal timer
            if self.policy == "Instant":
                restore()
            else:
                button.configure(bg="#bce3ff", activebackground="#bce3ff")
                timer = button.after(100, restore)

        def restore():
            hovered = button.winfo_containing(*button.winfo_pointerxy()) == button
            button.configure(bg="#dbeaff" if hovered else "white", activebackground="#dbeaff")

        for event in ("<ButtonPress-1>", "<KeyPress-space>"):
            button.bind(event, press, add="+")
        for event in ("<ButtonRelease-1>", "<KeyRelease-space>"):
            button.bind(event, release, add="+")
        button.bind("<Enter>", lambda e: button.configure(bg="#dbeaff"), add="+")
        button.bind("<Leave>", lambda e: button.configure(bg="white"), add="+")
        button.bind("<FocusIn>", lambda e: button.configure(highlightbackground="#1747aa"), add="+")
        button.bind("<FocusOut>", lambda e: button.configure(highlightbackground="#ccd6e5"), add="+")

    def schedule(self):
        self.frame.after_idle(self.begin)

    def begin(self):
        if self.timer:
            self.frame.after_cancel(self.timer)
            self.timer = None
        super().begin()
        if self.running:
            self.timer = self.frame.after(15, self.tick)

    def tick(self):
        self.timer = None
        super().tick()
        if self.running:
            self.timer = self.frame.after(15, self.tick)

    def draw(self, t):
        retiring = t >= 1 and self.exits
        super().draw(t)
        if retiring:
            # Reconciliation packs survivors again when it unmounts the exits.
            self.frame.after_idle(self.paint)

    def paint(self):
        self.caption.configure(text=self.status())
        for k in self.order + self.exits:
            row = self.rows[k]
            x, y, height = self.bounds(k)
            row.place(x=x, y=y, relwidth=1, height=height)
            colour = self.colour(k)
            edge = "#284676" if k == self.initiator else colour
            row.configure(bg=colour, highlightbackground=edge)
            for child in row.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg=colour)
                elif isinstance(child, tk.Button):
                    child.configure(state="disabled" if k in self.exits else "normal")
        if self.initiator in self.positions:
            self.rows[self.initiator].lift()


def build():
    source = Path(__file__).with_name("layout_motion_tk.py")
    namespace = load_transformed_namespace(
        source.read_text(encoding="utf-8"), module_name="layout_motion_tk", filename=str(source)
    )
    column = TkColumn()
    root = mount_root(namespace["probe"], column, title="PyRolyze   /   Tk motion lab")
    return root, column


def check(window, column):
    from motion_checks import exercise

    def wait(ms):
        window.after(ms, window.quit)
        window.mainloop()

    def click(action, key=None):
        if action in column.options:
            column.options[action].invoke()
            return
        labels = {"slow": "Slow motion", "up": "↑", "add": "+ Add"}
        parent = column.rows[key] if key is not None else column.frame.master.winfo_children()[2]
        for child in parent.winfo_children():
            if "text" in child.keys() and child.cget("text") == labels.get(action, action.title()):
                child.invoke()
                return
        raise AssertionError(action)

    def geometry(row):
        assert row.winfo_ismapped() and row.winfo_width() == column.frame.winfo_width()
        return row.winfo_x(), row.winfo_y(), row.winfo_height()

    exercise(column, click, wait, geometry, lambda row: row.cget("bg"))
    window.geometry(f"{window.winfo_width()+50}x{window.winfo_height()}")
    wait(50)
    geometry(column.rows[0])
    target = column.frame.master.winfo_children()[2].winfo_children()[1]
    target.focus_force()
    wait(50)
    target.event_generate("<Enter>")
    assert target.cget("bg") == "#dbeaff"
    target.event_generate("<KeyPress-space>")
    assert target.cget("bg") == "#99beff" and window.focus_get() == target
    target.event_generate("<KeyRelease-space>")
    assert target.cget("bg") == "#bce3ff"
    wait(200)
    assert column.order == tuple(reversed(range(8))) and target.cget("bg") != "#bce3ff"
    print("PASS: Tk width, hover, Space press, release, focus and activation")


if __name__ == "__main__":
    root, column = build()
    window = root.host.root
    window.protocol("WM_DELETE_WINDOW", window.quit)
    window.geometry("+690+55")
    try:
        if "--check" in sys.argv:
            root.host.show()
            check(window, column)
        else:
            sys.exit(root.host.run())
    finally:
        root.close()

