"""PyRolyze Qt native layout experiment. Pass --check for the integration exercise."""

import sys

from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QGridLayout, QLabel, QLayout, QPushButton,
    QRadioButton, QVBoxLayout, QWidget,
)
from pyrolyze_qt6.native_host import mount_root

from native_reflow import NativeReflow, component, exercise
from run_layout_motion import QtColumn


class ResizeObserver(QObject):
    def eventFilter(self, frame, event):
        if event.type() == QEvent.Type.Resize:
            self.lab.schedule()
        return False


class QtReflow(NativeReflow, QtColumn):
    def attach(self, window):
        super().attach(window)
        self.frame.removeEventFilter(self.observer)
        self.observer = ResizeObserver(self.frame)
        self.observer.lab = self
        self.frame.installEventFilter(self.observer)
        window.setWindowTitle("PyRolyze   /   Qt 6 native reflow")
        window.setMinimumWidth(680)
        window.findChild(QLabel, "heading").setText("Native layouts   /   Qt 6")
        window.findChild(QLabel, "hint").setText(
            "Switch Box ↔ Grid mid-slide, widen gaps, or resize a card or the window."
        )
        panel = window.findChild(QWidget, "policies")
        panel.setMinimumHeight(106)
        grid = panel.layout()
        grid.addWidget(QLabel("Layout"), 2, 0)
        group = QButtonGroup(panel)
        for i, name in enumerate(("Box", "Grid")):
            button = QRadioButton(name)
            group.addButton(button)
            button.setChecked(i == 0)
            grid.addWidget(button, 2, i + 1)
            self.options[name] = button
            button.clicked.connect(self.reflow)
        gaps = QCheckBox("Wide gaps")
        self.options["Gaps"] = gaps
        grid.addWidget(gaps, 2, 3, 1, 2)
        gaps.clicked.connect(self.reflow)
        self.stage = None
        self.schedule()

    def reflow(self):
        self.configure_layout(self.options["Grid"].isChecked(), self.options["Gaps"].isChecked())

    def arrange(self):
        # The disabled PyRolyze layout keeps the keyed controls mounted.
        # An independent native layout owns the actual destination slots.
        if self.stage is not None:
            self.stage.hide()
            self.stage.deleteLater()
        self.stage = QWidget(self.frame)
        self.stage.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.stage.setGeometry(self.frame.rect())
        self.stage.lower()
        manager = QGridLayout(self.stage) if self.grid else QVBoxLayout(self.stage)
        manager.setContentsMargins(0, 0, 0, 0)
        manager.setSpacing(16 if self.roomy else 6)
        manager.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        self.slots = {}
        for index, key in enumerate(self.order):
            row = self.rows[key]
            if not hasattr(row, "compact"):
                row.compact = True
                row.layout().setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
                row.layout().setContentsMargins(8, 6, 8, 6)
                row.layout().setSpacing(4)
                for button in row.findChildren(QPushButton):
                    button.setFixedWidth({"↑": 30, "↓": 30, "Resize": 64, "Remove": 74}[button.text()])
                    button.setFixedHeight(34)
                row.setMinimumSize(1, 1)
            slot = QWidget(self.stage)
            slot.setFixedHeight(row.sizeHint().height() + (32 if key == self.expanded else 0))
            self.slots[key] = slot
            if self.grid:
                manager.addWidget(slot, *divmod(index, 2))
            else:
                manager.addWidget(slot)
        if self.grid:
            for column in range(2):
                manager.setColumnStretch(column, 1)
            manager.setRowStretch(manager.rowCount(), 1)
        else:
            manager.addStretch()
        self.stage.show()
        manager.activate()

    @staticmethod
    def geometry(widget):
        return widget.geometry().getRect()

    def measure(self):
        return {k: self.geometry(slot) for k, slot in self.slots.items()}

    def stop_clock(self):
        self.clock.stop()

    def start_clock(self):
        self.clock.start()

    def paint(self):
        if not self.ready:
            return
        self.caption.setText(self.status())
        for k in self.order + self.exits:
            row = self.rows[k]
            row.setEnabled(k not in self.exits)
            row.setGeometry(*self.rect(k))
            edge = "#284676" if k == self.initiator else "transparent"
            style = (f"QWidget#card{k} {{ background: {self.colour(k)}; border: 2px solid {edge}; }}"
                     "QPushButton { padding: 2px; }")
            if row.styleSheet() != style:
                row.setStyleSheet(style)
        if self.initiator in self.positions:
            self.rows[self.initiator].raise_()


def check(lab):
    from PySide6.QtTest import QTest

    def button(action, key=None):
        if action == "slow":
            return lab.slow_button
        return lab.options.get(action) or lab.window.findChild(
            QPushButton, action if key is None else f"{action}{key}"
        )

    def hit(key):
        target = button("resize", key)
        point = target.mapTo(lab.frame, target.rect().center())
        return lab.frame.childAt(point) is target

    def resize():
        lab.window.resize(lab.window.width() + 60, lab.window.height())

    exercise(lab, QTest.qWait, lambda *args: button(*args).click(), resize, hit)


if __name__ == "__main__":
    lab = QtReflow()
    root = mount_root(component("layout_motion"), lab)
    try:
        lab.attach(root.widget)
        root.widget.move(30, 45)
        root.host.show()
        if "--check" in sys.argv:
            check(lab)
        else:
            sys.exit(root.host.app.exec())
    finally:
        root.close()

