"""A snake robot that eats my GitHub contributions: python snake.py output_folder

A GitHub Action runs this every day, so the picture follows my real activity.
Every module repeats the path of the head. Real snake robots move through pipes
the same way, and engineers call it "follow the leader".
"""
import json
import math
import os
import sys
import urllib.request
from collections import deque
from pathlib import Path

import theme
from lettering import Lettering

USER = "sai-sumedh-p"
SPEED, MODULE, MODULES = 165, 24, 7      # pixels per second, pixels, count
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
SHADES = {"light": ["#DEDED7", "#B4C8E8", "#7C9FD9", "#3C72C6", "#0047AB"], "dark": ["#1A2740", "#294C82", "#3C6CB6", "#5589DB", "#7DB1FF"]}
QUERY = "query($user:String!){user(login:$user){contributionsCollection{contributionCalendar{weeks{contributionDays{date weekday contributionLevel}}}}}}"


def fetch(token):
    """The contribution calendar, as {(week, weekday): level} plus the first date of every week."""
    request = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"user": USER}}).encode(),
                                     {"Authorization": f"bearer {token}", "User-Agent": "contribution-snake"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        data = json.load(answer)
    if data.get("errors"):
        raise SystemExit(f"GitHub answered: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


# ---------------------------------------------------------------- the route

def walk(start, goal, blocked, low, high, top, foot):
    """Shortest way across the grid that keeps off the snake's own body."""
    queue, came = deque([start]), {start: None}
    while queue:
        here = queue.popleft()
        if here == goal:
            way = []
            while here != start:
                way.append(here)
                here = came[here]
            return way[::-1]
        back = came[here]
        steps = [(1, 0), (0, 1), (0, -1), (-1, 0)]
        if back:            # go straight on when there is a choice
            steps.sort(key=lambda s: s != (here[0] - back[0], here[1] - back[1]))
        for dx, dy in steps:
            to = (here[0] + dx, here[1] + dy)
            if to not in came and to not in blocked and low <= to[0] <= high and top <= to[1] <= foot:
                came[to] = here
                queue.append(to)
    return None


def route(food, columns):
    """A closed loop: eat every active day from left to right, then wind back to the start."""
    path = [(0, 3), (1, 3), (2, 3)]
    opening = path[1:] + [(3, 3)]
    left = set(food) - set(path)
    side = 1

    def go(goal, closing=False):
        for length in range(MODULES + 1, 1, -1):        # stay on the grid if possible, then use the edge, then cross the tail
            blocked = set(path[-length:-1]) | (set(opening) if closing else set())
            for low, high, top, foot in ((0, columns - 1, 0, 6), (-1, columns, -1, 7)):
                way = walk(path[-1], goal, blocked, low, high, top, foot)
                if way:
                    path.extend(way)
                    left.difference_update(way)
                    return
        raise ValueError(f"no way from {path[-1]} to {goal}")

    def wind(step):
        nonlocal side
        goal = (path[-1][0] + step, 3 + 2 * side)
        side = -side
        if goal != path[-1]:
            go(goal)

    while left:
        first = min(c for c, _ in left)
        near = min((cell for cell in left if cell[0] <= first + 1), key=lambda cell: abs(cell[0] - path[-1][0]) + abs(cell[1] - path[-1][1]))
        while near in left and near[0] - path[-1][0] > 4:
            wind(2)
        if near in left:
            go(near)
    while columns - 1 - path[-1][0] > 2:
        wind(2)
    while path[-1][0] > 4:                              # and all the way back, in wider bends
        wind(-3)
    go((0, 6 if path[-1][1] >= 3 else 0))
    go((0, 3), closing=True)
    path.pop()

    # Start the loop in the middle of a straight stretch, so the seam cannot be seen.
    n = len(path)
    turn = lambda i: (path[(i + 1) % n][0] - path[i][0], path[(i + 1) % n][1] - path[i][1])
    seam = next(i for i in range(n) if turn(i - 1) == turn(i))
    return path[seam:] + path[:seam]


def smooth(points, radius):
    """Round the corners. Returns the path data and [(distance, x, y, heading)] along it."""
    corners = [points[0]] + [b for a, b, c in zip(points, points[1:], points[2:]) if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1])
                             and (b[0] - a[0]) * (c[1] - b[1]) != (b[1] - a[1]) * (c[0] - b[0])] + [points[-1]]
    (x, y), at = corners[0], 0.0
    heading = math.atan2(corners[1][1] - y, corners[1][0] - x)
    d, track = f"M{x:.1f} {y:.1f}", [(0.0, x, y, heading)]
    for i in range(1, len(corners)):
        cx, cy = corners[i]
        last = i == len(corners) - 1
        dx, dy = math.cos(heading), math.sin(heading)
        long = math.hypot(cx - x, cy - y) - (0 if last else radius)
        x, y, at = x + dx * long, y + dy * long, at + long
        d += f"L{x:.1f} {y:.1f}"
        track.append((at, x, y, heading))
        if last:
            break
        nx, ny = corners[i + 1]
        turn = math.atan2(ny - cy, nx - cx) - heading
        turn = math.atan2(math.sin(turn), math.cos(turn))
        sign = 1 if turn > 0 else -1
        mx, my = x - sign * dy * radius, y + sign * dx * radius
        for n in range(1, 5):
            a = heading + turn * n / 4
            track.append((at + radius * math.pi / 2 * n / 4, mx + sign * math.sin(a) * radius, my - sign * math.cos(a) * radius, a))
        at, x, y, heading = track[-1]
        d += f"A{radius:g} {radius:g} 0 0 {1 if sign > 0 else 0} {x:.1f} {y:.1f}"
    return d, track


def spot(track, at):
    for a, b in zip(track, track[1:]):
        if a[0] <= at <= b[0]:
            s = (at - a[0]) / ((b[0] - a[0]) or 1)
            return tuple(p + (q - p) * s for p, q in zip(a, b))
    return track[-1]


# ---------------------------------------------------------------- the drawing

def shades(mode):
    return "".join(f".s{n}{{fill:{color}}}" for n, color in enumerate(SHADES[mode]))


def build(calendar, small=False, mode="light"):
    ink = Lettering()
    weeks = calendar[-(13 if small else 26):]
    pitch, cell, w = (27, 23, 400) if small else (29, 25, 846)
    x0 = 26 if small else 68
    y0 = 104 if small else 84
    h = y0 + 7 * pitch + (18 if small else 20)
    place = lambda c, r: (x0 + c * pitch + cell / 2, y0 + r * pitch + cell / 2)

    levels = {(c, day["weekday"]): LEVELS.index(day["contributionLevel"]) for c, week in enumerate(weeks) for day in week["contributionDays"]}
    food = {spot_ for spot_, level in levels.items() if level}
    loop = route(food, len(weeks))
    d, track = smooth([place(c, r) for c, r in loop + loop[:1]], pitch * 0.42)
    whole, body = track[-1][0], MODULE * MODULES
    seconds = whole / SPEED
    share = lambda at: f"{100 * at / whole:.2f}%"

    # The grid. A day turns empty when the head reaches it, and grows back while the snake is far away.
    count = int(whole / 1.5)
    fine = [(n * whole / count, *spot(track, n * whole / count)[1:3]) for n in range(count)]
    board, frames = "", ""
    for (c, r), level in sorted(levels.items()):
        x, y = x0 + c * pitch, y0 + r * pitch
        board += f'<rect class="s0" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="5"/>'
        if level:
            cx, cy = place(c, r)
            near = [math.hypot(px - cx, py - cy) < pitch * 0.45 for _, px, py in fine]
            visits = [fine[n][0] for n in range(count) if near[n] and not near[n - 1]]
            gap, last = max((((b - a) % whole or whole), a) for a, b in zip(visits, visits[1:] + visits[:1]))
            grow, eaten = (last + gap * 0.5) % whole, (last + gap) % whole
            board += f'<rect class="s{level} e e{c}-{r}" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="5"/>'
            grown = min(grow + 90, whole)
            if grow < eaten:
                steps = f"0%,{share(grow)}{{opacity:0}}{share(min(grown, eaten))},{share(eaten)}{{opacity:1}}{share(min(eaten + 8, whole))},to{{opacity:0}}"
            else:
                steps = f"0%,{share(eaten)}{{opacity:1}}{share(eaten + 8)},{share(grow)}{{opacity:0}}{share(grown)},to{{opacity:1}}"
            frames += f"@keyframes e{c}-{r}{{{steps}}}.e{c}-{r}{{animation-name:e{c}-{r}}}"
    months, seen = "", None
    for c, week in enumerate(weeks):
        month = week["contributionDays"][0]["date"][5:7]
        if month != seen and c < len(weeks) - 1:
            if seen is not None or int(week["contributionDays"][0]["date"][8:]) < 15:
                months += ink.text(x0 + c * pitch, y0 - 10, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(month) - 1], 12.5, 400, "muted")
            seen = month
    names = "" if small else "".join(ink.text(x0 - 12, y0 + r * pitch + 17, name, 12.5, 400, "muted", "end") for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    title = f"My last {len(weeks)} weeks on GitHub"
    note = "A snake robot eats my contributions. New every day."
    text = ink.text(20 if small else 32, 40, title, 20, 600, "ink")
    text += ink.text(20, 63, note, 13.5, 400, "muted") if small else ink.text(w - 32, 40, note, 14.5, 400, "muted", "end")

    # The robot. One dash of the route is the body, so every module follows the head exactly.
    k = pitch / 29
    size = lambda v: f"{v * k:.1f}"
    rest_of = lambda dash: f"{whole - MODULE * (MODULES - 1) - dash:.2f}"        # every dash pattern repeats exactly once per lap
    joints = " ".join([f"2.4 {MODULE - 2.4}"] * (MODULES - 1)) + f" 2.4 {rest_of(2.4)}"
    eyes = " ".join([f".01 {MODULE - 0.01}"] * (MODULES - 1)) + f" .01 {rest_of(0.01)}"
    line = f'pathLength="{whole:.2f}" d="{d}"/>'
    robot = (f'<path class="no lb r m" stroke-width="{size(20)}" stroke-dasharray="{body} {whole - body:.2f}" {line}'
             f'<path class="no lin r m" stroke-width="{size(16)}" stroke-dasharray="{body} {whole - body:.2f}" {line}'
             f'<path class="no lb m" stroke-width="{size(16)}" stroke-dasharray="{joints}" {line}'
             f'<path class="no lb r m2" stroke-width="{size(5.5)}" stroke-dasharray="{eyes}" {line}'
             f'<g class="head"><g transform="scale({k:.3f})"><path class="blue" d="M-9 -12.5H7Q19 -12.5 19 0Q19 12.5 7 12.5H-9Q-13 12.5 -13 8.5V-8.5Q-13 -12.5 -9 -12.5z"/>'
             '<circle class="link" cx="8" cy="-5.6" r="3.7"/><circle class="link" cx="8" cy="5.6" r="3.7"/><circle class="gold" cx="9.2" cy="-5.6" r="1.9"/><circle class="gold" cx="9.2" cy="5.6" r="1.9"/>'
             '<path class="no lin r" stroke-width="1.8" d="M-6 -6V6"/></g></g>')
    turns, before = [], None
    for at, x, y, a in track:
        a = math.degrees(a)
        a = a if before is None else a + 360 * round((before - a) / 360)
        turns.append((at, f"transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.0f}deg)"))
        before = a
    rest = whole * 0.3
    _, x, y, a = spot(track, rest)
    lap = f"{seconds:.2f}s {-0.12 * seconds:.2f}s linear infinite"      # open when every day has grown back
    colors = {"light": theme.LIGHT, "dark": theme.DARK}
    inside = lambda m: f".lin{{stroke:{colors[m]['link']}}}"
    style = (theme.both() + shades("light") + inside("light") + "@media (prefers-color-scheme:dark){" + shades("dark") + inside("dark") + "}") if small \
        else theme.rules(colors[mode]) + shades(mode) + inside(mode)
    style += (f".m{{stroke-dashoffset:{body - rest:.0f}}}.m2{{stroke-dashoffset:{body - rest - MODULE / 2:.0f}}}.head{{transform:translate({x:.1f}px,{y:.1f}px) rotate({math.degrees(a):.0f}deg)}}"
              f".m{{animation:m {lap}}}.m2{{animation:m2 {lap}}}.head{{animation:head {lap}}}.e{{animation:e {lap}}}"
              f"@keyframes m{{from{{stroke-dashoffset:{body}}}to{{stroke-dashoffset:{body - whole:.2f}}}}}"
              f"@keyframes m2{{from{{stroke-dashoffset:{body - MODULE / 2}}}to{{stroke-dashoffset:{body - whole - MODULE / 2:.2f}}}}}"
              "@keyframes head{" + "".join(f"{share(at)}{{{move}}}" for at, move in turns) + f"to{{{turns[-1][1]}}}}}" + frames)
    drawing = theme.svg(w, h, title, note, style, ink.defs() + f'<clipPath id="c"><rect width="{w}" height="{h}" rx="8"/></clipPath>',
                        f'<g clip-path="url(#c)"><rect class="sheet" width="{w}" height="{h}"/>{text}{months}{names}{board}{robot}</g>'
                        f'<rect class="no lf" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7.5"/>')
    return drawing, f"{len(food)} active days, one lap {whole:.0f} px in {seconds:.1f} s, {len(drawing) / 1024:.0f} KB"


def main(folder):
    calendar = fetch(os.environ["GITHUB_TOKEN"])
    folder.mkdir(parents=True, exist_ok=True)
    for name, options in (("light", dict(mode="light")), ("dark", dict(mode="dark")), ("mobile", dict(small=True))):
        drawing, facts = build(calendar, **options)
        (folder / f"snake-{name}.svg").write_text(drawing, encoding="utf-8")
        print(f"snake-{name}: {facts}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
