"""The robot in the header: path, inverse kinematics and keyframes.

Coordinates follow SVG: x to the right, y down, angles clockwise in degrees.
The arm has a sliding base and three joints. Everything it does is planned as
a path for the tool, and the joint angles are solved from that path.
"""
import math
from dataclasses import dataclass

STEP = 1 / 240          # planning step, seconds
CYCLE = 9.3             # seconds to move the stack once: the real robot cell's cycle time
BLOCKS = 3
EASE = (0.36, 0.0, 0.64, 1.0)   # the same curve drives the pen and the ink

# Center line of each letter in font units (y up): one list per pen stroke.
CENTER_LINES = {
    "S": ["M497 440L497 500C497 605 415 661 298 661C182 661 113 600 113 512C113 425 180 385 300 357"
          "C440 325 512 285 512 196C512 100 430 38 308 38C180 38 97 110 97 230L97 268"],
    "a": ["M104 330C130 425 195 461 278 461C380 461 430 410 430 318L430 120C430 75 450 48 490 48L562 48",
          "M430 253L232 253C150 253 98 215 98 145C98 75 150 33 232 33C330 33 430 90 430 205"],
    "i": ["M131 500L131 -6", "dot 130.4 632"],
    "u": ["M126 500L126 200C126 95 185 40 283 40C400 40 485 120 485 250", "M485 500L485 -6"],
    "m": ["M130 500L130 -6", "M130 300C130 400 205 455 305 455C385 455 430 410 430 320L430 -6",
          "M430 300C430 400 505 455 605 455C685 455 730 410 730 320L730 -6"],
    "e": ["M104 257L478 257C478 395 400 458 293 458C175 458 108 375 108 247C108 115 185 36 300 36"
          "C385 36 440 75 486 158"],
    "d": ["M480 360C440 425 375 458 295 458C180 458 107 375 107 247C107 120 180 36 295 36C375 36 440 68 480 135",
          "M508 706L508 -6"],
    "h": ["M130 706L130 -6", "M130 280C130 390 210 454 330 454C435 454 489 395 489 295L489 -6"],
    "P": ["M129 706L129 -6", "M129 645L355 645C455 645 516 580 516 481C516 382 455 316 355 316L129 316"],
}


# ---------------------------------------------------------------- small maths

def bezier_ease(t, curve=EASE):
    """CSS cubic-bezier(): progress for a share of time."""
    if t <= 0 or t >= 1:
        return max(0.0, min(1.0, t))
    x1, y1, x2, y2 = curve
    low, high = 0.0, 1.0
    for _ in range(40):
        s = (low + high) / 2
        x = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
        low, high = (s, high) if x < t else (low, s)
    return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3


def smooth(t, start=0.0, end=1.0):
    """Minimum-jerk profile: starts and stops with no speed and no acceleration."""
    t = max(0.0, min(1.0, (t - start) / (end - start)))
    return t ** 3 * (10 - 15 * t + 6 * t * t)


def mix(a, b, s):
    return a + (b - a) * s


class Stroke:
    """A pen stroke as a dense polyline that can be read by distance."""

    def __init__(self, path, place):
        self.path, points, i = path, [], 0
        tokens = path.replace("M", " M ").replace("L", " L ").replace("C", " C ").split()
        while i < len(tokens):
            command, i = tokens[i], i + 1
            count = 3 if command == "C" else 1
            nums = [float(v) for v in tokens[i:i + 2 * count]]
            i += 2 * count
            pts = list(zip(nums[::2], nums[1::2]))
            if command == "M":
                points.append(pts[0])
            elif command == "L":
                a, b = points[-1], pts[0]
                points += [(mix(a[0], b[0], k / 24), mix(a[1], b[1], k / 24)) for k in range(1, 25)]
            else:
                a, (b, c, d) = points[-1], pts
                for k in range(1, 61):
                    s, r = k / 60, 1 - k / 60
                    points.append(tuple(r**3 * a[n] + 3 * r * r * s * b[n] + 3 * r * s * s * c[n] + s**3 * d[n]
                                        for n in (0, 1)))
        self.points = [place(*p) for p in points]
        self.at = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.at.append(self.at[-1] + math.dist(a, b))
        self.length = self.at[-1]

    def point(self, share):
        want, low, high = share * self.length, 0, len(self.at) - 1
        while high - low > 1:
            middle = (low + high) // 2
            low, high = (middle, high) if self.at[middle] <= want else (low, middle)
        gap = self.at[high] - self.at[low]
        s = (want - self.at[low]) / gap if gap else 0
        return tuple(mix(self.points[low][n], self.points[high][n], s) for n in (0, 1))


# ---------------------------------------------------------------- the machine

@dataclass
class Cell:
    """Where things stand on the sheet, in pixels."""
    floor: float            # top of the rail
    base: float             # where the base parks
    left: float             # center of the left pallet
    right: float            # center of the right pallet
    stand: float            # center of the pen stand
    size: float = 1.0       # scale of the robot
    lean: float = -120.0    # direction of the pen while writing
    limit: float = 1e9      # the base goes no further right than this while writing

    def __post_init__(self):
        k = self.size
        self.upper, self.fore, self.grip, self.pen = 106 * k, 96 * k, 36 * k, 60 * k
        self.shoulder = self.floor - 74 * k
        self.block, self.pallet = 24 * k, 5 * k
        self.clear = self.floor - self.pallet - BLOCKS * self.block - 32 * k

    def level(self, n):
        return self.floor - self.pallet - (n + 0.5) * self.block

    def solve(self, base, wrist):
        """Inverse kinematics of the two links. Returns the shoulder and elbow angles."""
        dx, dy = wrist[0] - base, wrist[1] - self.shoulder
        reach = math.hypot(dx, dy)
        if not abs(self.upper - self.fore) < reach < self.upper + self.fore:
            raise ValueError(f"wrist {wrist} is out of reach from base {base:.0f} ({reach:.0f} px)")
        inside = math.acos((self.upper**2 + reach**2 - self.fore**2) / (2 * self.upper * reach))
        shoulder = math.atan2(dy, dx) + inside
        elbow = (base + self.upper * math.cos(shoulder), self.shoulder + self.upper * math.sin(shoulder))
        forearm = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0])
        return math.degrees(shoulder), math.degrees(forearm - shoulder)

    def forward(self, base, a1, a2, a3, tool):
        """Forward kinematics, used to check the result."""
        one, two, three = (math.radians(v) for v in (a1, a1 + a2, a1 + a2 + a3))
        return (base + self.upper * math.cos(one) + self.fore * math.cos(two) + tool * math.cos(three),
                self.shoulder + self.upper * math.sin(one) + self.fore * math.sin(two) + tool * math.sin(three))


class Motion:
    """A sampled path of the tool: position, direction, tool length and gripper opening."""

    def __init__(self):
        self.rows, self.time = [], 0.0

    def add(self, seconds, pose):
        steps = round(seconds / STEP)
        for n in range(steps):
            self.rows.append(pose(n / steps))
        self.time = len(self.rows) * STEP


def unwrap(values):
    out = [values[0]]
    for v in values[1:]:
        out.append(v + 360 * round((out[-1] - v) / 360))
    return out


def blur(values, seconds):
    """Smooth a signal in both directions, so it does not lag behind."""
    radius = round(3 * seconds / STEP)
    kernel = [math.exp(-0.5 * (n * STEP / seconds) ** 2) for n in range(-radius, radius + 1)]
    padded = [values[0]] * radius + values + [values[-1]] * radius
    stride = 4      # the signal is smooth, so every 4th sample is enough
    coarse = [sum(padded[i + n] * kernel[n] for n in range(0, len(kernel), stride)) for i in range(0, len(values), stride)]
    total = sum(kernel[::stride])
    coarse = [v / total for v in coarse] + [values[-1]]
    return [mix(coarse[i // stride], coarse[i // stride + 1], i % stride / stride) for i in range(len(values))]


def plan(cell, letters, speed, hover=0.10):
    """Plan the whole show. letters: [(char, place)], where place maps font units to pixels."""
    pen_out, writing = cell.lean, Motion()
    strokes, dots, k = [], [], cell.size
    direction = (math.cos(math.radians(pen_out)), math.sin(math.radians(pen_out)))

    def tip(point, lift=0.0, spread=3.6 * k, angle=pen_out, tool=cell.pen):
        return (point[0] - lift * direction[0], point[1] - lift * direction[1], angle, tool, spread)

    jobs = []
    for char, place in letters:
        for path in CENTER_LINES[char]:
            if path.startswith("dot"):
                jobs.append((char, place, None, place(*map(float, path.split()[1:]))))
            else:
                jobs.append((char, place, Stroke(path, place), None))

    here = jobs[0][2].point(0)
    writing.add(0.45, lambda s: tip(here, 7 * k * (1 - smooth(s, 0.3, 1))))
    for char, place, stroke, dot in jobs:
        goal = dot or stroke.point(0)
        gap = math.dist(here, goal)
        if gap > 0.5:
            seconds = hover + gap / (speed * 3.2)
            writing.add(seconds, lambda s, a=here, b=goal: tip(
                (mix(a[0], b[0], smooth(s)), mix(a[1], b[1], smooth(s))), 7 * k * math.sin(math.pi * s)))
        if dot:
            dots.append((char, place, writing.time))
            writing.add(0.12, lambda s, p=goal: tip(p))
            here = goal
        else:
            seconds = 0.05 + stroke.length / speed
            strokes.append((char, place, stroke.path, writing.time, round(seconds / STEP) * STEP))
            writing.add(seconds, lambda s, line=stroke: tip(line.point(bezier_ease(s))))
            here = stroke.point(1)
    written = writing.time

    # Put the pen away: turn the tool to point down and lower the pen into its stand.
    down, hold, open_, shut = -270.0, 3.6 * k, 17 * k, 12 * k
    grip = lambda x, y, angle=down, spread=hold: (x, y, angle, cell.grip, spread)
    start = (here[0] - (cell.pen - cell.grip) * direction[0], here[1] - (cell.pen - cell.grip) * direction[1])
    rest = cell.floor - 30 * k
    over = rest - 44 * k

    def swing(s):
        turn = smooth(s, 0.05, 0.9)
        u, r = smooth(s), 1 - smooth(s)
        a, b, c, d = start, (start[0] + 46 * k, start[1] + 34 * k), (cell.stand + 16 * k, over - 70 * k), (cell.stand, over)
        x, y = (r**3 * a[n] + 3 * r * r * u * b[n] + 3 * r * u * u * c[n] + u**3 * d[n] for n in (0, 1))
        return grip(x, y, mix(pen_out, down, turn))

    tail = Motion()
    tail.add(0.95, swing)
    tail.add(0.30, lambda s: grip(cell.stand, mix(over, rest, smooth(s))))
    parked = written + tail.time + 0.06
    tail.add(0.16, lambda s: grip(cell.stand, rest, spread=mix(hold, open_, smooth(s))))
    tail.add(0.28, lambda s: grip(cell.stand, mix(rest, over, smooth(s)), spread=open_))
    tail.add(0.95, lambda s: grip(mix(cell.stand, cell.left, smooth(s, 0, 0.9)),
                                  mix(over, cell.clear, smooth(s, 0, 0.8)), spread=open_))
    tail.add(0.35, lambda s: grip(cell.left, cell.clear, spread=open_))

    # The base follows the wrist from a set distance and ends at its parking place.
    intro = writing.rows + tail.rows + [tail.rows[-1]]
    leave = round((parked + 0.1) / STEP)
    slide = []
    for i, (x, _, angle, tool, _) in enumerate(intro):
        turned = smooth(i, len(writing.rows), len(writing.rows) + 0.9 / STEP)
        follow = min(x - tool * math.cos(math.radians(angle)) + mix(52, 84, turned) * k, cell.limit)
        slide.append(mix(follow, cell.base, smooth(i, leave, leave + 1.0 / STEP)))
    slide = blur(slide + [cell.base] * 200, 0.2)[:len(intro)]
    slide[-1] = cell.base

    # The endless part: move the stack to the other pallet and back again.
    loop, events = Motion(), []
    each = CYCLE / BLOCKS
    for lap, (source, target) in enumerate(((cell.left, cell.right), (cell.right, cell.left))):
        for n in range(BLOCKS):
            low, high = cell.level(BLOCKS - 1 - n), cell.level(n)
            loop.add(0.46, lambda s, x=source, y=low: grip(x, mix(cell.clear, y, smooth(s)), spread=open_))
            loop.add(0.14, lambda s, x=source, y=low: grip(x, y, spread=mix(open_, shut, smooth(s))))
            events.append((loop.time, "pick", lap, BLOCKS - 1 - n))
            loop.add(1.10, lambda s, a=source, b=target, y0=low, y1=high: grip(
                mix(a, b, smooth(s, 0.16, 0.84)),
                mix(mix(y0, cell.clear, smooth(s, 0, 0.46)), y1, smooth(s, 0.54, 1)), spread=shut))
            events.append((loop.time, "place", 1 - lap, n))
            loop.add(0.14, lambda s, x=target, y=high: grip(x, y, spread=mix(shut, open_, smooth(s))))
            home = source if n < BLOCKS - 1 else target
            loop.add(1.0, lambda s, a=target, b=home, y=high: grip(
                mix(a, b, smooth(s, 0.12, 0.95)), mix(y, cell.clear, smooth(s, 0, 0.6)), spread=open_))
            loop.add(each - 2.84, lambda s, x=home: grip(x, cell.clear, spread=open_))
    loop.rows.append(loop.rows[0])

    return dict(strokes=strokes, dots=dots, written=written, parked=parked, events=events,
                intro=channels(cell, intro, slide), loop=channels(cell, loop.rows, [cell.base] * len(loop.rows)),
                intro_time=(len(intro) - 1) * STEP, loop_time=(len(loop.rows) - 1) * STEP)


# ---------------------------------------------------------------- joints and keyframes

def channels(cell, rows, slide):
    """Solve every sample, then keep only the keyframes that matter."""
    limits = dict(base=0.8, shoulder=0.09, elbow=0.12, wrist=0.25, spread=0.2)
    slides = thin(slide, limits["base"])
    slide = list(expand(slides))        # solve for the base as it will really move
    shoulder, elbow, wrist = [], [], []
    for (x, y, angle, tool, _), base in zip(rows, slide):
        a = math.radians(angle)
        one, two = cell.solve(base, (x - tool * math.cos(a), y - tool * math.sin(a)))
        shoulder.append(one)
        elbow.append(two)
        wrist.append(angle - one - two)
    raw = dict(shoulder=unwrap(shoulder), elbow=unwrap(elbow), wrist=unwrap(wrist), spread=[r[4] for r in rows])
    keys = dict(base=slides) | {name: thin(values, limits[name]) for name, values in raw.items()}
    return dict(rows=rows, slide=slide, keys=keys, count=len(rows))


def thin(values, limit):
    """Drop samples that a straight line between keyframes already covers."""
    keep, stack = {0, len(values) - 1}, [(0, len(values) - 1)]
    while stack:
        a, b = stack.pop()
        worst, where = limit, None
        for i in range(a + 1, b):
            error = abs(values[i] - mix(values[a], values[b], (i - a) / (b - a)))
            if error > worst:
                worst, where = error, i
        if where:
            keep.add(where)
            stack += [(a, where), (where, b)]
    return [(i, values[i]) for i in sorted(keep)]


def read(keys, i):
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= i <= b:
            return mix(va, vb, (i - a) / (b - a))


def check(cell, part):
    """Largest distance between the planned tool path and what the keyframes really draw."""
    worst, fastest, last = 0.0, {}, None
    cursor = {name: iter(expand(keys)) for name, keys in part["keys"].items()}
    for (x, y, _, tool, _) in part["rows"]:
        now = {name: next(values) for name, values in cursor.items()}
        px, py = cell.forward(now["base"], now["shoulder"], now["elbow"], now["wrist"], tool)
        worst = max(worst, math.hypot(px - x, py - y))
        if last:
            for name in ("shoulder", "elbow", "wrist"):
                fastest[name] = max(fastest.get(name, 0), abs(now[name] - last[name]) / STEP)
        last = now
    return worst, fastest


def expand(keys):
    yield keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        for i in range(a + 1, b + 1):
            yield mix(va, vb, (i - a) / (b - a))


def css(name, part, channel, write):
    total = part["count"] - 1
    body = "".join(f"{100 * i / total:.2f}".rstrip("0").rstrip(".") + f"%{{{write(v)}}}" for i, v in part["keys"][channel])
    return f"@keyframes {name}{{{body}}}"
