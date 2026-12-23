"""Wide drawings for the project repositories. Every curve is computed, none is traced."""
import math

import theme
from cards import bubble, camera, corners, fmt, small_arm
from lettering import Lettering

W = 846


def frame(colors, h, title, desc, body, ink, extra=""):
    return theme.svg(W, h, title, desc, colors + ".lw{stroke:#fff}" + extra,
                     ink.defs() + f'<clipPath id="c"><rect width="{W}" height="{h}" rx="8"/></clipPath>',
                     f'<g clip-path="url(#c)"><rect class="panel" width="{W}" height="{h}"/>{body}</g>'
                     f'<rect class="no lf" x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="7.5"/>')


# ---------------------------------------------------------------- SO-101 arm

def so101(colors):
    """The whole idea in one picture: see, decide, plan, move."""
    ink, h, table = Lettering(), 372, 262
    out = camera(262, 40, 1.35, 86, table - 40)
    out += f'<path class="no lb" stroke-width="2.4" d="M40 {table}H806"/>'
    out += "".join(f"<path class='no lm' stroke-width='1' opacity='.45' d='M{x} {table + 6}v{8 if i % 5 == 0 else 4}'/>" for i, x in enumerate(range(40, 807, 16)))
    for x, cls in ((196, "gold"), (300, "blue"), (238, "dark")):
        out += f'<rect class="{cls}" x="{x}" y="{table - 33}" width="32" height="32" rx="3"/>'
    out += corners(291, table - 42, 341, table + 8, 9, "lb", 2)
    out += f'<path class="no lm r" stroke-width="2.2" stroke-dasharray="6 5" d="M642 {table - 42}v38h78v-38"/>'
    out += small_arm(476, table, (316, table - 74), 1.72, 13.5, eye=True)
    out += f'<path class="no lb r" stroke-width="2" stroke-dasharray="1 7" d="M352 {table - 62}C410 40 640 56 680 {table - 58}"/>'
    out += f'<path class="no lb r" stroke-width="2.2" d="M671.5 {table - 67}l9 10l5.5 -12.5"/>'
    out += bubble(ink, 560, 34, "Put the blue block on the tray", 15)
    out += f'<path class="sheet" d="M0 {h - 78}H{W}V{h}H0z"/><path class="no ll" d="M0 {h - 78}H{W}"/>'
    steps = [("See", "Two USB cameras"), ("Decide", "SmolVLA and ACT policies"), ("Plan", "ROS 2 and MoveIt 2"), ("Move", "Six STS3215 servos")]
    for i, (word, detail) in enumerate(steps):
        x = 36 + i * 204
        out += ink.text(x, h - 43, word, 20, 600, "blue") + ink.text(x, h - 20, detail, 14.5, 400, "muted")
        if i:
            out += f'<path class="no lb r" stroke-width="1.8" d="M{x - 26} {h - 46}h10m-5 -5l5 5l-5 5"/>'
    return frame(colors, h, "How the SO-101 arm works", "Cameras look at the table, a policy turns the picture and an instruction into an action, MoveIt 2 plans it and six servos move the arm.", out, ink)


# ---------------------------------------------------------------- robotics lab

def two_link(x, y, l1, l2, sign=1):
    """Inverse kinematics of the 2R arm, as in exp11. Returns None outside the workspace."""
    c2 = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if abs(c2) > 1 + 1e-9:
        return None
    t2 = sign * math.acos(max(-1, min(1, c2)))
    t1 = math.atan2(y, x) - math.atan2(l2 * math.sin(t2), l1 + l2 * math.cos(t2))
    return t1, t2


def pid_track(ts=0.001, period=6, kp=200, ki=20, kd=30):
    """The controller and the simplified dynamics of exp17_pid_trajectory_tracking.m, line by line."""
    l1 = l2 = m1 = m2 = 1
    i1 = i2 = 0.1
    n = round(period / ts) + 1
    want = [(0.85 + 0.25 * math.cos(2 * math.pi * k * ts / period), 0.25 * math.sin(2 * math.pi * k * ts / period)) for k in range(n)]
    ref = [two_link(x, y, l1, l2) for x, y in want]
    a, b = ref[0]
    wa = wb = ia = ib = ea0 = eb0 = 0
    path = [want[0]]
    for k in range(1, n):
        ea, eb = ref[k][0] - a, ref[k][1] - b
        ia, ib = ia + ea * ts, ib + eb * ts
        da, db = (0, 0) if k == 1 else ((ea - ea0) / ts, (eb - eb0) / ts)
        ea0, eb0 = ea, eb
        ta, tb = kp * ea + ki * ia + kd * da, kp * eb + ki * ib + kd * db
        aa = (ta - m2 * l1 * l2 * math.sin(b) * wb**2 - m1 * l1**2 * math.sin(a) * wa**2) / (i1 + m2 * l1**2 + m1 * l1**2)
        ab = (tb - m2 * l1 * l2 * math.sin(b) * wa**2) / (i2 + m2 * l1**2)
        wa0, wb0 = wa, wb
        wa, wb = wa + ts * aa, wb + ts * ab
        a, b = a + ts * wa0, b + ts * wb0
        path.append((l1 * math.cos(a) + l2 * math.cos(a + b), l1 * math.sin(a) + l2 * math.sin(a + b)))
    worst = max(math.dist(p, q) for p, q in zip(path, want))
    return want, path, worst


def lab(colors):
    """Four experiments from the lab, redrawn from their own equations."""
    ink, h, cell = Lettering(), 300, W / 4
    out = "".join(f'<path class="no ll" d="M{fmt(cell * i)} 0V{h}"/>' for i in (1, 2, 3))

    def axes(i, ox, oy, scale):
        x0 = cell * i
        return lambda x, y: (x0 + ox + x * scale, oy - y * scale)

    def poly(points, cls, w, more=""):
        return f'<path class="no {cls} r" stroke-width="{w}" {more} d="M' + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in points) + '"/>'

    # Work envelope of the 2R arm: every pose of exp10, study 2.
    at, l1, l2 = axes(0, 62, 122, 126), 0.5, 0.3
    dots, arms = "", ""
    for t1 in range(-45, 46, 15):
        for t2 in range(-170, 171, 20):
            a, b = math.radians(t1), math.radians(t1 + t2)
            e = (l1 * math.cos(a), l1 * math.sin(a))
            p = (e[0] + l2 * math.cos(b), e[1] + l2 * math.sin(b))
            (ex, ey), (px, py) = at(*e), at(*p)
            arms += f"M{fmt(ex)} {fmt(ey)}L{fmt(px)} {fmt(py)}"
            dots += f'<circle cx="{fmt(px)}" cy="{fmt(py)}" r="1.7"/>'
    out += f'<path class="no lb" stroke-width=".8" opacity=".28" d="{arms}"/><g class="blue">{dots}</g>'
    for t1 in range(-45, 46, 15):
        out += poly([at(0, 0), at(l1 * math.cos(math.radians(t1)), l1 * math.sin(math.radians(t1)))], "li", 1.4)
    ox, oy = at(0, 0)
    out += f'<circle class="link li" stroke-width="2" cx="{fmt(ox)}" cy="{fmt(oy)}" r="5"/>'

    # Inverse kinematics: both elbow solutions along a horizontal line, exp11 study 2.
    at = axes(1, cell / 2, 196, 146)
    for sign, cls, more in ((-1, "lm", 'stroke-dasharray="4 4" opacity=".75"'), (1, "lb", "")):
        for n in range(-5, 6):
            x, y = n / 10, 0.6
            t1, _ = two_link(x, y, l1, l2, sign)
            out += poly([at(0, 0), at(l1 * math.cos(t1), l1 * math.sin(t1)), at(x, y)], cls, 1.6, more)
    for n in range(-6, 7):
        x, y = at(n / 10, 0.6)
        inside = abs(n) < 6
        out += f'<circle class="{"gold" if inside else "no lo"}" stroke-width="1.8" cx="{fmt(x)}" cy="{fmt(y)}" r="{3.4 if inside else 3}"/>'
    ox, oy = at(0, 0)
    out += f'<circle class="link li" stroke-width="2" cx="{fmt(ox)}" cy="{fmt(oy)}" r="5"/>'

    # 3R arm keeps its hand at 60 degrees along a vertical line, exp12b.
    at, l3, phi = axes(2, 32, 150, 176), 0.2, math.radians(60)
    for n in range(10):
        x, y = 0.8, 0.1 + 0.05 * n
        wx, wy = x - l3 * math.cos(phi), y - l3 * math.sin(phi)
        t1, _ = two_link(wx, wy, l1, l2)
        elbow = (l1 * math.cos(t1), l1 * math.sin(t1))
        out += poly([at(0, 0), at(*elbow), at(wx, wy)], "lb", 1.5, f'opacity="{fmt(0.35 + 0.065 * n)}"') + poly([at(wx, wy), at(x, y)], "li", 2)
        px, py = at(x, y)
        out += f'<circle class="gold" cx="{fmt(px)}" cy="{fmt(py)}" r="3"/>'
    ox, oy = at(0, 0)
    out += f'<circle class="link li" stroke-width="2" cx="{fmt(ox)}" cy="{fmt(oy)}" r="5"/>'

    # PID control follows a circle, exp17. The error is drawn ten times larger so it can be seen.
    want, path, worst = pid_track()
    at = axes(3, cell / 2 - 0.85 * 300, 122, 300)
    seen = [(w[0] + 10 * (p[0] - w[0]), w[1] + 10 * (p[1] - w[1])) for w, p in zip(want, path)][::60]
    out += poly([at(*p) for p in want[::60]], "lm", 1.6, 'stroke-dasharray="4 5"') + poly([at(*p) for p in seen], "lb", 2.4)

    out += f'<path class="sheet" d="M0 {h - 74}H{W}V{h}H0z"/><path class="no ll" d="M0 {h - 74}H{W}' + "".join(f"M{fmt(cell * i)} {h - 74}V{h}" for i in (1, 2, 3)) + '"/>'
    words = [("Work envelope", "2-link arm, all poses"), ("Inverse kinematics", "elbow up, elbow down"),
             ("Fixed hand angle", "3-link arm, 60 degrees"), ("PID control", "error shown 10 times larger")]
    for i, (word, detail) in enumerate(words):
        out += ink.text(cell * i + 20, h - 42, word, 17, 600, "ink") + ink.text(cell * i + 20, h - 20, detail, 13.5, 400, "muted")
    return frame(colors, h, "Four experiments from the lab", "The work envelope of a 2-link arm, both solutions of its inverse kinematics, a 3-link arm that keeps its hand at 60 degrees, and a PID controller following a circle.", out, ink), worst


# ---------------------------------------------------------------- ROS 2 learning log

def ros(colors):
    """The first thing that ran, and the road ahead."""
    ink, h = Lettering(), 268
    out = ""
    y = 86
    for x, name, kind in ((64, "talker", "node"), (584, "listener", "node")):
        out += f'<rect class="link lb" stroke-width="2.2" x="{x}" y="{y - 34}" width="198" height="68" rx="34"/>'
        out += ink.text(x + 99, y + 1, "/" + name, 20, 600, "ink", "middle") + ink.text(x + 99, y + 20, kind, 13, 400, "muted", "middle")
    out += f'<rect class="blue" x="333" y="{y - 27}" width="180" height="54" rx="6"/>' + ink.text(423, y - 1, "/chatter", 18, 600, "on", "middle") + ink.text(423, y + 17, "topic", 13, 400, "on", "middle")
    out += f'<path class="no lb r" stroke-width="2.2" d="M266 {y}H324m-8 -6l8 6l-8 6M516 {y}H575m-8 -6l8 6l-8 6"/>'
    out += f'<path class="sheet" d="M0 156H{W}V{h}H0z"/><path class="no ll" d="M0 156H{W}"/>'
    phases = ["Setup", "Core concepts", "Building blocks", "Simulation", "Perception", "Good practice", "Capstone"]
    step = (W - 116) / (len(phases) - 1)
    out += f'<path class="no ll" stroke-width="3" d="M58 194H{W - 58}"/><path class="no lb" stroke-width="3" d="M58 194H{fmt(58 + step * 0.5)}"/>'
    for i, name in enumerate(phases):
        x = 58 + step * i
        out += f'<circle class="{"blue lb" if i == 0 else "sheet lb" if i == 1 else "sheet ll"}" stroke-width="2.4" cx="{fmt(x)}" cy="194" r="9"/>'
        if i == 0:
            out += f'<path class="no lpn r" stroke-width="2.2" d="M{fmt(x - 4)} 194l3 3.2l5.2 -6"/>'
        out += ink.text(x, 226, name, 14, 500 if i < 2 else 400, "ink" if i < 2 else "muted", "middle")
        out += ink.text(x, 245, "done" if i == 0 else "next" if i == 1 else f"phase {i}", 12.5, 400, "blue" if i < 2 else "muted", "middle")
    on = colors.split(".on{fill:")[1].split("}")[0]
    return frame(colors, h, "ROS 2 learning log", "The first ROS 2 test: a talker node sends messages over a topic to a listener node. Below, seven phases from setup to a capstone project. Setup is done.", out, ink, f".lpn{{stroke:{on}}}")
