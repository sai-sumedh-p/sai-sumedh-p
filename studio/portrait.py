"""The second card: a print head on rails prints my portrait, next to the tools I use."""
import json
import math
from pathlib import Path

from PIL import Image

import theme
from content import SKILLS, SKILLS_TITLE
from lettering import Lettering, width

HERE = Path(__file__).parent
ICONS = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))
SWEEP, SWEEPS = 5.5, 6      # seconds for one sweep of the head; a loop prints, goes over the picture four times and clears it
CYCLE = SWEEP * SWEEPS
WET = 1.7                   # seconds until fresh ink has dried
FIRST_PRINT = 8.5           # the page opens with a finished picture; the first new print starts when the header has ended
RAMP = 0.1                  # share of a sweep for speeding up, and for slowing down
FRESH = {"light": "#00153A", "dark": "#F2F7FF"}
LEVELS = 9          # dot sizes


def tones(box, columns, rows):
    """Average brightness of the photo for every dot, None where there is no person. Rows are offset like bricks."""
    photo = Image.open(HERE / "portrait.png")
    x0, y0, x1, y1 = box
    step_x, step_y = (x1 - x0) / columns, (y1 - y0) / rows
    light, cover = photo.getchannel("L"), photo.getchannel("A")
    out = []
    for j in range(rows):
        row, shift = [], step_x / 2 if j % 2 else 0
        for i in range(columns - (1 if j % 2 else 0)):
            area = (round(x0 + i * step_x + shift), round(y0 + j * step_y), round(x0 + (i + 1) * step_x + shift), round(y0 + (j + 1) * step_y))
            spot = lambda layer: sum(layer.crop(area).tobytes()) / ((area[2] - area[0]) * (area[3] - area[1]) * 255)
            row.append(spot(light) if spot(cover) > 0.5 else None)
        out.append(row)
    return out


def amount(tone, dark):
    """How much ink a dot gets: shadows on paper, highlights on a dark sheet."""
    return min(1, tone ** 1.55 * 0.96 + 0.035) if dark else min(1, (1 - tone) ** 1.12 + 0.055)


def dots(grid, dark, x, y, pitch, rise):
    """One group per row. Dots of one size share a path, drawn as points with round ends."""
    out = []
    for j, row in enumerate(grid):
        sizes = {}
        for i, tone in enumerate(row):
            if tone is not None:
                level = round(math.sqrt(amount(tone, dark)) * LEVELS)
                if level:
                    sizes.setdefault(level, []).append(i)
        paths = ""
        for level, places in sorted(sizes.items()):
            d, last = "", None
            for i in places:
                d += f"M{i} 0h.01" if last is None else f"m{i - last - 0.01:.2f} 0h.01".replace("m0.", "m.")
                last = i
            paths += f'<path class="d{level}" d="{d}"/>'
        if paths:
            left = x + pitch / 2 + (pitch / 2 if j % 2 else 0)
            out.append((y + (j + 0.5) * rise, f'<g class="q q{j}" transform="translate({left:.2f} {y + (j + 0.5) * rise:.2f}) scale({pitch})">{paths}</g>', j))
    return out


def glide(t):
    """Trapezoidal velocity profile: where the head is, from 0 to 1, at a share of the sweep."""
    if t < RAMP:
        return t * t / (2 * RAMP * (1 - RAMP))
    return 1 - glide(1 - t) if t > 1 - RAMP else (t - RAMP / 2) / (1 - RAMP)


def reach(place):
    """The other way round: when the head gets to a place."""
    edge = glide(RAMP)
    if place < edge:
        return math.sqrt(2 * RAMP * (1 - RAMP) * place)
    return 1 - reach(1 - place) if place > 1 - edge else place * (1 - RAMP) + RAMP / 2


def press(x, y, w, h, source, both, dark):
    """The printed picture, its rails and the moving print head."""
    pitch = 4.0
    rise = pitch * 0.87
    columns, rows = round(w / pitch), round(h / rise)
    grid = tones(source, columns, rows)
    share = lambda t: f"{100 * t / CYCLE:.2f}%"
    frames, picture, seen = "", "", {}
    for polarity, name in ((False, "day"), (True, "night")) if both else ((dark, "one"),):
        rows_out = dots(grid, polarity, x, y, pitch, rise)
        picture += f'<g class="{name} no lb dot">' + "".join(g for _, g, _ in rows_out) + "</g>"
        seen.update({j: at for at, _, j in rows_out})
    for j, at in sorted(seen.items()):
        place = (at - y) / h
        visits = [SWEEP * (n + reach(place if n % 2 == 0 else 1 - place)) for n in range(SWEEPS)]
        first, last = visits[0], visits[-1]
        steps = [(0, "opacity:0"), (first, "opacity:0"), (first + 0.04, "opacity:1")]
        for n, now in enumerate(visits[:-1]):           # every visit leaves wet ink that dries slowly
            if n == 0 or now - visits[n - 1] > WET + 0.1:
                steps += [(now, "stroke:var(--dry)"), (now + 0.05, "stroke:var(--fresh)")]
            if visits[n + 1] - now > WET + 0.1:
                steps.append((now + WET, "stroke:var(--dry)"))
        steps += [(last - 0.02, "opacity:1;stroke:var(--dry)"), (last + 0.02, "opacity:0"), (CYCLE, "opacity:0")]
        frames += f"@keyframes q{j}{{" + "".join(f"{share(max(0, min(CYCLE, t)))}{{{what}}}" for t, what in steps) + "}"
    names = "".join(f".q{j}{{animation-name:q{j}}}" for j in sorted(seen))

    left, right, top, foot = x - 12, x + w + 12, y - 4, y + h + 4
    ticks = "".join(f"M{left - 3} {top + 10 * n}h{-7 if n % 5 == 0 else -4}M{right + 3} {top + 10 * n}h{7 if n % 5 == 0 else 4}" for n in range(int((foot - top) / 10) + 1))
    rails = (f'<path class="no lm" stroke-width="1" opacity=".5" d="{ticks}"/><path class="no lb" stroke-width="2" d="M{left} {top}V{foot}M{right} {top}V{foot}"/>')
    head = (f'<g class="bar"><path class="link lb r" stroke-width="1.8" d="M{left - 5} -4H{right + 5}V4H{left - 5}z"/>'
            f'<g class="cart"><path class="blue" d="M-15 -9h30v15h-30z"/><path class="ink" d="M-5 6h10l-3 6h-4z"/><circle class="on" cx="-7" cy="-2" r="2"/><circle class="on" cx="7" cy="-2" r="2"/></g></g>')
    a, b = x + 16, x + w - 16
    spots = sorted({n * RAMP / 4 for n in range(5)} | {1 - n * RAMP / 4 for n in range(5)})
    bar = {SWEEP * (n + t): glide(t) if n % 2 == 0 else 1 - glide(t) for n in range(SWEEPS) for t in spots}
    frames += ("@keyframes bar{" + "".join(f"{share(t)}{{transform:translateY({y + h * place:.1f}px)}}" for t, place in sorted(bar.items())) + "}"
               f"@keyframes cart{{from{{transform:translateX({a}px)}}to{{transform:translateX({b}px)}}}}")
    unit = 2 * 0.60 / LEVELS
    css = (".dot{stroke-linecap:round}" + "".join(f".d{n}{{stroke-width:{unit * n:.3f}}}" for n in range(1, LEVELS + 1))
           + f".bar{{transform:translateY({y + h}px)}}.cart{{transform:translateX({b}px)}}"
           f".q{{animation:q0 {CYCLE:g}s {FIRST_PRINT - CYCLE:g}s linear infinite}}{names}.bar{{animation:bar {CYCLE:g}s {FIRST_PRINT - CYCLE:g}s linear infinite}}.cart{{animation:cart .6s ease-in-out infinite alternate}}")
    return picture + rails + head, css + frames


def chips(ink, x, y, limit, items):
    """Rows of labels with icons. Returns the drawing and the height it used."""
    out, left, top, size, high = "", x, y, 13.5, 27
    for icon, name in items:
        wide = width(name, size, 500) + 18 + (18 if icon else 0)
        if left + wide > x + limit and left > x:
            left, top = x, top + high + 6
        out += f'<rect class="link ll" x="{left:.1f}" y="{top}" width="{wide:.1f}" height="{high}" rx="6"/>'
        if icon:
            out += f'<use href="#i-{icon}" class="blue" transform="translate({left + 9:.1f} {top + 7}) scale(.5417)"/>'
        out += ink.text(left + (27 if icon else 9), top + 18.2, name, size, 500, "ink")
        left += wide + 6
    return out, top + high - y


def skills(ink, x, y, limit, small):
    """The groups of tools, one under the other. Returns the drawing and where it ends."""
    body = ink.text(x, y, SKILLS_TITLE, 22, 600, "ink")
    y += 26 if small else 24
    for group, items in SKILLS:
        body += ink.text(x, y + (14 if small else 18), group, 14.5, 600, "blue")
        drawing, used = chips(ink, x, y + 24, limit, items) if small else chips(ink, x + 108, y, limit - 108, items)
        body += drawing
        y += used + (40 if small else 13)
    return body, y


def build(small, colors, dark=False):
    ink = Lettering()
    if small:
        w, panel, area = 400, (400, 352), (32, 24, 336, 304)
        body, end = skills(ink, 20, 392, 360, True)
        h, source = round(end + 6), (8, 14, 602, 551)
    else:
        w = 846
        body, end = skills(ink, 348, 46, 476, False)
        h = round(end + 9)
        panel, area = (320, h), (32, 22, 256, h - 44)
        tall = 376 * area[3] / area[2]
        source = (112, 8, 488, 8 + tall)
        if source[3] > 648:
            raise ValueError("the card is taller than the photo")
    art, css = press(*area, source, small, dark)
    ink_of = lambda mode: f"svg{{--dry:{(theme.DARK if mode == 'dark' else theme.LIGHT)['blue']};--fresh:{FRESH[mode]}}}"
    if small:
        css += ink_of("light") + ".night{display:none}@media (prefers-color-scheme:dark){" + ink_of("dark") + ".night{display:inline}.day{display:none}}"
    else:
        css += ink_of("dark" if dark else "light")
    names = ". ".join(f"{group}: {', '.join(name for _, name in items)}" for group, items in SKILLS)
    used = {icon for _, items in SKILLS for icon, _ in items if icon}
    icons = "".join(f'<path id="i-{name}" d="{d}"/>' for name, d in ICONS.items() if name in used)
    return theme.svg(w, h, "Portrait of Sai Sumedh P, and the tools", names, colors + css,
                     ink.defs() + icons + f'<clipPath id="c"><rect width="{w}" height="{h}" rx="8"/></clipPath>',
                     f'<g clip-path="url(#c)"><rect class="sheet" width="{w}" height="{h}"/><rect class="panel" width="{panel[0]}" height="{panel[1]}"/>{art}</g>{body}'
                     f'<rect class="no lf" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7.5"/>')
