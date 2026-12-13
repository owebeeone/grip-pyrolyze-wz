"""PyRolyze component for run_layout_motion_tk.py."""

from pyrolyze.api import keyed, mount, pyrolyze, use_state
from pyrolyze_tk.generated_library import TkinterUiLibrary as Tk

from motion_common import COLORS, INITIAL, NAMES

BG = "#f2f5fa"
INK = "#233552"


@pyrolyze
def card(key, change, column):
    with Tk.CFrame(bg="white", on_mount=lambda widget: column.register(key, widget)):
        with mount(Tk.mounts.pack(side="left", padx=8, pady=8, fill="y")):
            Tk.CFrame(width=8, bg=COLORS[key])
            Tk.CLabel(text=NAMES[key], bg="white", fg=INK, font="SegoeUI 11 bold")
        with mount(Tk.mounts.pack(side="right", padx=4, pady=10)):
            Tk.CButton(on_mount=column.feedback, text="Remove", on_command=lambda: column.action("remove", change, key))
            Tk.CButton(on_mount=column.feedback, text="↓", width=4, on_command=lambda: column.action("down", change, key))
            Tk.CButton(on_mount=column.feedback, text="Resize", on_command=lambda: column.action("resize", change, key))
            Tk.CButton(on_mount=column.feedback, text="↑", width=4, on_command=lambda: column.action("up", change, key))


@pyrolyze
def probe(column):
    state, change = use_state((INITIAL, ()))
    order, exits = state

    with Tk.CFrame(bg=BG, padx=12, pady=10):
        with mount(Tk.mounts.pack(fill="x")):
            Tk.CLabel(text="Layout motion", anchor="w", bg=BG, fg=INK, font="SegoeUI 18 bold")
            Tk.CLabel(text="Try Resize, then Reverse mid-slide. Tab and Space work on buttons.",
                      anchor="w", bg=BG, fg="#566783", font="SegoeUI 10", pady=6)
            with Tk.CFrame(bg=BG, pady=8):
                with mount(Tk.mounts.pack(side="left", expand=True, fill="x", padx=3)):
                    Tk.CButton(on_mount=column.feedback, text="Rotate", state="normal" if len(order) > 1 else "disabled",
                                  on_command=lambda: column.action("rotate", change))
                    Tk.CButton(on_mount=column.feedback, text="Reverse", state="normal" if len(order) > 1 else "disabled",
                                  on_command=lambda: column.action("reverse", change))
                    Tk.CButton(on_mount=column.feedback, text="+ Add", state="normal" if len(order) < len(NAMES) else "disabled",
                                  on_command=lambda: column.action("add", change))
                    Tk.CButton(on_mount=column.feedback, text="Reset", on_command=lambda: column.action("reset", change))
                    Tk.CCheckbutton(text="Slow motion", bg=BG, fg=INK, command=column.toggle)
            Tk.CFrame(bg=BG, height=74, on_mount=column.controls)
            with Tk.CFrame(bg=BG, width=566, height=544, on_mount=column.attach):
                with mount(Tk.mounts.pack()):
                    for item in keyed(order + exits, key=lambda value: value):
                        card(item, change, column)
