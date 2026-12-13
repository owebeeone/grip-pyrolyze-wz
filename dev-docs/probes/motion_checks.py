"""Shared integration exercise against real controls and widget bounds."""


def exercise(m, click, wait, geometry, background):
    wait(200)
    original = [m.rows[i] for i in range(5)]

    def settled(order):
        wait(100 if not m.running else int(m.duration * 1000) + 100)
        assert m.order == tuple(order) and not m.exits and not m.running, (m.order, m.exits)
        y = 0
        for key in order:
            row = m.rows[key]
            height = 96 if m.expanded == key else 56
            assert geometry(row) == (0, y, height), (key, geometry(row), y)
            assert background(row) == "#ffffff", background(row)
            y += height + 8

    settled(range(5))
    click("slow")
    assert m.slow
    click("rotate")
    wait(120)
    assert 0 < geometry(original[0])[1] < 256
    assert background(original[1]) != "#ffffff"
    click("Initiator only")
    wait(275)
    assert background(original[1]) == "#ffffff"
    assert background(original[0]) != "#ffffff"
    click("Spring")
    wait(120)
    assert m.policy == "Spring"
    speed = m.velocity[0][1]
    click("reverse")
    wait(45)
    print("Spring velocity before and after retarget:", speed, m.initial_velocity[0][1])
    assert speed and m.initial_velocity[0][1] * speed > 0
    click("Reduced")
    wait(110)
    assert geometry(original[0]) == (0, 0, 56)
    assert background(original[1]) != "#ffffff"
    click("Instant")
    settled([0, 4, 3, 2, 1])
    click("reset")
    settled(range(5))
    click("Ease")
    click("All moving")
    click("resize", 1)
    wait(150)
    assert 56 < geometry(original[1])[2] < 96, geometry(original[1])
    settled(range(5))
    click("remove", 1)
    wait(140)
    assert 0 < geometry(original[1])[2] < 96
    assert 64 < geometry(original[2])[1] < 168
    settled([0, 2, 3, 4])
    assert all(m.rows[i] is original[i] for i in m.order)
    click("add")
    wait(140)
    assert 0 < geometry(m.rows[1])[2] < 56
    settled([0, 2, 3, 4, 1])
    click("slow")
    click("up", 1)
    wait(40)
    settled([0, 2, 3, 1, 4])
    click("Spring")
    click("reset")
    wait(80)
    settled(range(5))
    for i in range(5):
        click("remove", i)
        wait(40)
    settled([])
    for _ in range(8):
        click("add")
        wait(40)
    settled(range(8))
    print("PASS: policies, colour, interruption, identity, sizing, exits, add and bounds")
