"""PyRolyze component for run_layout_motion.py."""

from PySide6.QtWidgets import QBoxLayout
from pyrolyze.api import keyed, pyrolyze, use_state
from pyrolyze_qt6 import PySide6UiLibrary as Qt

from motion_common import COLORS, INITIAL, NAMES

STYLE = """
QWidget#panel { background: #f2f5fa; }
QLabel, QCheckBox { color: #233552; font: 11pt "Segoe UI"; }
QLabel#heading { font: 600 18pt "Segoe UI"; }
QLabel#hint { color: #566783; font-size: 10pt; }
QPushButton { background: white; color: #243856; border: 1px solid #ccd6e5;
              border-radius: 6px; padding: 6px 12px; font: 10pt "Segoe UI"; }
QPushButton:hover { background: #e2edff; border-color: #88adef; }
QPushButton:focus { border: 2px solid #1747aa; }
QPushButton:pressed, QPushButton#rotate:pressed { background: #143878; color: white; }
QRadioButton { color: #233552; font: 10pt "Segoe UI"; }
QPushButton:disabled { color: #abb7c9; }
QPushButton#rotate { background: #265cca; color: white; border-color: #265cca; }
QPushButton#rotate:hover { background: #1747aa; }
QPushButton#rotate:focus { border: 2px solid #f4a221; }
QWidget[objectName^="card"] { background: white; border-radius: 9px; }
"""


@pyrolyze
def card(key, change, column):
    with Qt.CQWidget(objectName=f"card{key}", minimumHeight=1):
        with Qt.CQHBoxLayout(spacing=6):
            Qt.CQLabel("", minimumWidth=8, maximumWidth=8,
                       styleSheet=f"background: {COLORS[key]}; border-radius: 4px;")
            Qt.CQLabel(NAMES[key], styleSheet="font-weight: 600; padding-left: 8px;")
            Qt.CQPushButton("Resize", objectName=f"resize{key}", maximumWidth=86,
                            on_clicked=lambda: column.action("resize", change, key))
            Qt.CQPushButton("↑", objectName=f"up{key}", maximumWidth=44, toolTip="Move up",
                            on_clicked=lambda: column.action("up", change, key))
            Qt.CQPushButton("↓", objectName=f"down{key}", maximumWidth=44, toolTip="Move down",
                            on_clicked=lambda: column.action("down", change, key))
            Qt.CQPushButton("Remove", objectName=f"remove{key}", maximumWidth=96,
                            on_clicked=lambda: column.action("remove", change, key))


@pyrolyze
def probe(column):
    state, change = use_state((INITIAL, ()))
    order, exits = state
    with Qt.CQWidget(objectName="panel", windowTitle="PyRolyze   /   Qt 6 motion lab",
                     minimumWidth=590, styleSheet=STYLE):
        with Qt.CQBoxLayout(QBoxLayout.Direction.TopToBottom, spacing=10):
            Qt.CQLabel("Layout motion", objectName="heading")
            Qt.CQLabel("Try Resize, then Reverse mid-slide. Tab and Space work on buttons.", objectName="hint")
            with Qt.CQHBoxLayout():
                Qt.CQPushButton("Rotate", objectName="rotate", enabled=len(order) > 1,
                                on_clicked=lambda: column.action("rotate", change))
                Qt.CQPushButton("Reverse", objectName="reverse", enabled=len(order) > 1,
                                on_clicked=lambda: column.action("reverse", change))
                Qt.CQPushButton("+ Add", objectName="add", enabled=len(order) < len(NAMES),
                                on_clicked=lambda: column.action("add", change))
                Qt.CQPushButton("Reset", objectName="reset", on_clicked=lambda: column.action("reset", change))
                Qt.CQCheckBox("Slow motion", objectName="slow")
            Qt.CQWidget(objectName="policies", minimumHeight=74)
            with Qt.CQWidget(objectName="rows", minimumHeight=544):
                with Qt.CQVBoxLayout(spacing=8, objectName="motion"):
                    for item in keyed(order + exits, key=lambda value: value):
                        card(item, change, column)
