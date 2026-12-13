"""Qt 6 motion lab. Pass --check to exercise the controls."""
import sys
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QGridLayout, QLabel,
                               QPushButton, QRadioButton, QWidget)
from pyrolyze.compiler import load_transformed_namespace
from pyrolyze_qt6.native_host import mount_root

from motion_common import Motion, POLICIES, SCOPES


class WidthObserver(QObject):
    def eventFilter(self, frame, event):
        if event.type() == QEvent.Type.Resize:
            for row in frame.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly):
                row.resize(event.size().width(), row.height())
        return False


class QtColumn(Motion):
    def attach(self, window):
        self.window = window
        self.frame = window.findChild(QWidget, "rows")
        self.layout = self.frame.layout()
        # Keep PyRolyze's keyed item reconciliation, take over placement only.
        self.layout.setEnabled(False)
        self.observer = WidthObserver(self.frame)
        self.frame.installEventFilter(self.observer)
        self.rows = {}
        self.options = {}
        panel = window.findChild(QWidget, "policies")
        grid = QGridLayout(panel)
        grid.setContentsMargins(0, 0, 0, 0)
        for i, (name, choices) in enumerate([("Motion", POLICIES), ("Highlight", SCOPES)]):
            group = QButtonGroup(panel)
            grid.addWidget(QLabel(name), i, 0)
            for j, label in enumerate(choices):
                button = QRadioButton(label)
                group.addButton(button)
                grid.addWidget(button, i, j + 1)
                button.setChecked(j == 0)
                button.clicked.connect(lambda checked, v=label: self.choose(v))
                self.options[label] = button
        self.caption = QLabel()
        grid.addWidget(self.caption, 1, 3, 1, 2)
        self.slow_button = window.findChild(QCheckBox, "slow")
        self.slow_button.toggled.connect(lambda v: self.select(slow=v))
        self.clock = QTimer(window)
        self.clock.timeout.connect(self.tick)
        self.clock.setInterval(15)
        self.pending = False
        self.sync()

    def choose(self, value):
        if value in POLICIES:
            self.select(policy=value)
        else:
            self.select(scope=value)

    def schedule(self):
        self.pending = True
        QTimer.singleShot(0, self.sync)

    def sync(self):
        rows = [self.layout.itemAt(i).widget() for i in range(self.layout.count())]
        self.rows = {int(row.objectName()[4:]): row for row in rows}
        if tuple(self.rows) != self.order + self.exits:
            QTimer.singleShot(5, self.sync)
            return
        for button in self.window.findChildren(QPushButton):
            if not hasattr(button, "release_timer"):
                button.release_timer = QTimer(button)
                button.release_timer.setSingleShot(True)
                button.release_timer.timeout.connect(lambda b=button: b.setStyleSheet(""))
                button.pressed.connect(lambda b=button: b.setStyleSheet(""))
                button.released.connect(lambda b=button: self.release(b))
        if self.pending:
            self.pending = False
            self.begin()
        else:
            self.paint()

    def release(self, button):
        if self.policy != "Instant":
            button.setStyleSheet("background: #9ed4ff; color: #143878;")
            button.release_timer.start(100)

    def begin(self):
        super().begin()
        if self.running:
            self.clock.start()

    def tick(self):
        super().tick()
        if not self.running:
            self.clock.stop()

    def paint(self):
        self.caption.setText(self.status())
        for k in self.order + self.exits:
            row = self.rows[k]
            row.setEnabled(k not in self.exits)
            x, y, height = self.bounds(k)
            row.setGeometry(x, y, self.frame.width(), height)
            edge = "2px solid #284676" if k == self.initiator else "2px solid transparent"
            style = f"QWidget#card{k} {{ background: {self.colour(k)}; border: {edge}; }}"
            if row.styleSheet() != style:
                row.setStyleSheet(style)
        if self.initiator in self.rows and self.initiator in self.positions:
            self.rows[self.initiator].raise_()


def build():
    source = Path(__file__).with_name("layout_motion.py")
    namespace = load_transformed_namespace(
        source.read_text(encoding="utf-8"), module_name="layout_motion", filename=str(source)
    )
    column = QtColumn()
    root = mount_root(namespace["probe"], column)
    column.attach(root.widget)
    return root, column


def check(window, column):
    from PySide6.QtTest import QTest
    from motion_checks import exercise

    def button(action, key=None):
        if action in column.options:
            return column.options[action]
        name = action if key is None else action + str(key)
        return window.findChild(QCheckBox if name == "slow" else QPushButton, name)

    def geometry(row):
        assert row.isVisible() and row.width() == column.frame.width()
        return row.x(), row.y(), row.height()

    def background(row):
        image = row.grab().toImage()
        return image.pixelColor(image.width() // 4, image.height() // 2).name()

    exercise(column, lambda *args: button(*args).click(), QTest.qWait, geometry, background)
    window.resize(window.width() + 50, window.height())
    QTest.qWait(50)
    geometry(column.rows[0])
    target = button("reverse")
    window.activateWindow()
    target.setFocus()
    QTest.qWait(60)
    QTest.keyPress(target, Qt.Key.Key_Space)
    assert target.isDown() and window.focusWidget() is target
    QTest.keyRelease(target, Qt.Key.Key_Space)
    assert not target.isDown() and target.styleSheet()
    QTest.qWait(150)
    assert not target.styleSheet() and column.order == tuple(reversed(range(8)))
    print("PASS: Qt width, Space press, release, focus and activation")


if __name__ == "__main__":
    root, column = build()
    try:
        root.host.show()
        root.widget.move(40, 55)
        column.paint()
        if "--check" in sys.argv:
            check(root.widget, column)
        else:
            if "--demo" in sys.argv:
                timer = QTimer(root.widget)
                timer.timeout.connect(root.widget.findChild(QPushButton, "rotate").click)
                timer.start(1050)
                QTimer.singleShot(16000, timer.stop)
            sys.exit(root.host.app.exec())
    finally:
        root.close()
