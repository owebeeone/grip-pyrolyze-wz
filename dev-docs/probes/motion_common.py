"""Shared state, spring and colour timeline for the two native probes."""

from math import cos, exp, sin
from time import perf_counter

NAMES = ("Coral", "Amber", "Mint", "Lagoon", "Iris", "Rose", "Moss", "Cobalt")
COLORS = ("#ed765c", "#edae34", "#32b58a", "#219abc", "#9372df", "#dc6396", "#87ad49", "#527ee6")
INITIAL = (0, 1, 2, 3, 4)
POLICIES = ("Ease", "Spring", "Reduced", "Instant")
SCOPES = ("All moving", "Initiator only")


def tint(key, strength):
    accent = bytes.fromhex(COLORS[key][1:])
    return "#" + bytes(round(255 - (255 - c) * strength * 0.55) for c in accent).hex()


def sample(start, end, speed, fraction, duration, spring):
    """Return position and velocity in pixels per second, including inherited velocity."""
    if fraction >= 1:
        return end, 0
    if not spring:
        return (end + (start - end) * (1 - fraction) ** 3,
                3 * (end - start) * (1 - fraction) ** 2 / duration)
    # Analytic underdamped oscillator. Normalized time keeps slow motion comparable.
    a = start - end
    b = (speed * duration + 7 * a) / 8
    c, s = cos(8 * fraction), sin(8 * fraction)
    decay = exp(-7 * fraction)
    offset = decay * (a * c + b * s)
    return end + offset, (8 * decay * (b * c - a * s) - 7 * offset) / duration


class Motion:
    """The framework mounts keyed rows. The adapter places their native widgets."""

    def __init__(self):
        self.order = INITIAL
        self.exits = ()
        self.expanded = self.initiator = None
        self.policy, self.scope, self.slow = POLICIES[0], SCOPES[0], False
        self.positions = self.targets()
        self.velocity = {}
        self.strengths = {}
        self.running = False
        self.change = None

    def targets(self):
        y = 0
        result = {}
        for key in self.order:
            height = 96 if key == self.expanded else 56
            result[key] = (0, y, height)
            y += height + 8
        for key in self.exits:
            _, top, height = self.positions[key]
            result[key] = (52, top + height / 2, 0)
        return result

    def action(self, action, change, key=None):
        if key is not None and key not in self.order:
            return
        self.change = change
        old = self.order
        order = list(old)
        if action in ("up", "down"):
            i = order.index(key)
            order.insert((i + (-1 if action == "up" else 1)) % len(order), order.pop(i))
        elif action == "resize":
            self.expanded = None if self.expanded == key else key
        elif action == "remove":
            order.remove(key)
        elif action == "add":
            if len(order) == len(NAMES):
                return
            key = next(i for i in range(len(NAMES)) if i not in order)
            order.append(key)
        elif action in ("rotate", "reverse"):
            if len(order) < 2:
                return
            key = order[0]
            order = order[1:] + order[:1] if action == "rotate" else order[::-1]
        elif action == "reset":
            order = list(INITIAL)
            key = next((k for i, k in enumerate(order) if old[i:i+1] != (k,)),
                       self.expanded if self.expanded is not None else next(iter(old[5:]), None))
            self.expanded = None
        if self.expanded not in order:
            self.expanded = None
        self.initiator = key
        self.order = tuple(order)
        self.exits = tuple(k for k in old + self.exits if k not in order and k in self.positions)
        self.running = False
        change((self.order, self.exits))
        self.schedule()

    def select(self, policy=None, scope=None, slow=None):
        if policy is not None:
            self.policy = policy
        if scope is not None:
            self.scope = scope
        if slow is not None:
            self.slow = slow
        if self.running:
            self.begin()

    def begin(self):
        self.ends = self.targets()
        self.starts = {k: self.positions.get(k, (52, y + h / 2, 0))
                       for k, (_, y, h) in self.ends.items()}
        self.initial_velocity = {k: self.velocity.get(k, (0, 0, 0)) for k in self.ends}
        self.initial_strengths = self.strengths.copy()
        self.duration = (0.42 if self.policy == "Spring" else 0.18) * (5 if self.slow else 1)
        self.started = perf_counter()
        self.running = True
        self.draw(1 if self.policy == "Instant" else 0)

    def tick(self):
        if self.running:
            self.draw(min(1, (perf_counter() - self.started) / self.duration))

    def draw(self, t):
        spatial = self.policy in ("Ease", "Spring")
        for k, end in self.ends.items():
            start = self.starts[k]
            values = [sample(a, b, v, t if spatial else 1, self.duration, self.policy == "Spring")
                      for a, b, v in zip(start, end, self.initial_velocity[k])]
            self.positions[k], self.velocity[k] = zip(*values)
            active = (start != end or k == self.initiator)
            peak = float(active and (self.scope == SCOPES[0] or k == self.initiator))
            initial = self.initial_strengths.get(k, 0)
            strength = (initial + (peak - initial) * t / 0.24 if t < 0.24
                        else peak * (1 - t) / 0.76)
            self.strengths[k] = strength
        self.paint()
        if t >= 1:
            self.running = False
            if self.exits:
                for k in self.exits:
                    self.positions.pop(k, None)
                    self.velocity.pop(k, None)
                    self.strengths.pop(k, None)
                self.exits = ()
                self.change((self.order, ()))

    def bounds(self, k):
        x, y, height = self.positions[k]
        return round(x), round(y), max(1, round(height))

    def colour(self, k):
        return tint(k, self.strengths.get(k, 0))

    def status(self):
        name = NAMES[self.initiator] if self.initiator is not None else "—"
        return f"Initiator   {name}"
