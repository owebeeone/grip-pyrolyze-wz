"""Shared animation for native slot rectangles. No destination layout arithmetic."""

from pathlib import Path
from time import perf_counter

from pyrolyze.compiler import load_transformed_namespace


def component(name):
    path = Path(__file__).with_name(name + ".py")
    return load_transformed_namespace(
        path.read_text(encoding="utf-8"), module_name=name, filename=str(path)
    )["probe"]


class NativeReflow:
    """Reuse the original keyed actions, easing, spring, policy and highlight timeline."""

    grid = False
    roomy = False
    ready = False

    def targets(self):
        # Called by Motion.__init__ before the toolkit has mounted any widgets.
        return {}

    def configure_layout(self, grid, roomy):
        self.grid, self.roomy = grid, roomy
        self.schedule()

    def begin(self):
        self.stop_clock()
        self.arrange()
        self.ends = self.measure()
        if not self.ready:
            self.positions = self.ends.copy()
            self.ready = True
        for key in self.exits:
            # Exiting widgets have no native destination. Collapse in place.
            x, y, width, _ = self.positions[key]
            self.ends[key] = (x, y, width, 1)
        self.starts = {}
        for key, (x, y, width, _) in self.ends.items():
            self.starts[key] = self.positions.get(key, (x, y, width, 1))
        self.initial_velocity = {k: self.velocity.get(k, (0,) * 4) for k in self.ends}
        self.initial_strengths = self.strengths.copy()
        self.duration = (0.42 if self.policy == "Spring" else 0.18) * (5 if self.slow else 1)
        animate = self.policy != "Instant" and (
            self.starts != self.ends or any(self.strengths.values())
            or (self.policy == "Reduced" and self.initiator is not None)
        )
        self.started = perf_counter()
        self.running = True
        self.draw(0 if animate else 1)
        if self.running:
            self.start_clock()

    def rect(self, key):
        x, y, w, h = self.positions[key]
        return round(x), round(y), max(1, round(w)), max(1, round(h))


def exercise(lab, wait, click, resize, hit):
    """Compare live native controls against a fresh read of the manager's slots."""
    wait(250)
    original = dict(lab.rows)

    def settled(order):
        wait(60)
        if lab.running:
            wait(round(lab.duration * 1000) + 100)
        assert not lab.running and not lab.exits and lab.order == tuple(order), lab.order
        actual = {k: lab.geometry(lab.rows[k]) for k in order}
        assert actual == lab.measure(), (actual, lab.measure())
        return actual

    initial = settled(range(5))
    click("slow")
    click("Grid")
    wait(145)
    assert lab.grid and lab.running
    middle = lab.geometry(lab.rows[1])
    destination = lab.measure()[1]
    print("Box -> Grid", initial[1], middle, destination)
    assert initial[1][0] < middle[0] < destination[0]
    assert destination[2] < middle[2] < initial[1][2]
    click("Box")
    wait(75)
    assert middle[0] - 1 <= lab.starts[1][0] < destination[0]
    assert settled(range(5)) == initial
    click("slow")
    for mode in ("Box", "Grid"):
        click(mode)
        before = settled(range(5))
        assert lab.grid == (mode == "Grid")
        click("resize", 0)
        wait(70)
        h = lab.geometry(lab.rows[0])[3]
        after = settled(range(5))
        assert before[0][3] < h < after[0][3], (before[0], h, after[0])
        click("rotate")
        wait(65)
        assert lab.running and hit(0), "moving initiator must receive hits"
        settled([1, 2, 3, 4, 0])
        click("remove", 2)
        wait(60)
        assert 1 < lab.geometry(lab.rows[2])[3] < after[2][3]
        settled([1, 3, 4, 0])
        click("add")
        wait(65)
        assert 1 < lab.geometry(lab.rows[2])[3] < lab.measure()[2][3]
        settled([1, 3, 4, 0, 2])
        click("reset")
        normal = settled(range(5))
        click("Gaps")
        wide = settled(range(5))
        assert normal != wide
        resize()
        changed = settled(range(5))
        assert changed[0][2] != wide[0][2]
        assert all(lab.rows[k] is original[k] for k in (0, 1, 3, 4))
        print(mode, "resize", before[0], "->", after[0], "window resize", wide[0], changed[0])
        click("Gaps")
        settled(range(5))
    click("Initiator only")
    click("Spring")
    click("reverse")
    wait(80)
    click("rotate")
    wait(65)
    assert lab.running and any(lab.initial_velocity[0])
    click("Reduced")
    wait(60)
    assert lab.running and lab.geometry(lab.rows[0]) == lab.measure()[0]
    click("Instant")
    settled([3, 2, 1, 0, 4])
    click("reset")
    settled(range(5))
    click("Ease")
    for k in range(5):
        click("remove", k)
        wait(35)
    settled([])
    for _ in range(8):
        click("add")
        wait(35)
    settled(range(8))
    click("Gaps")
    click("Box")
    click("resize", 3)
    settled(range(8))
    click("Grid")
    settled(range(8))
    print("PASS: native slots, interruption, resize, identity, hit tests, insert/remove and policies")
