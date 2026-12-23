"""The animated header: the robot letters my name, puts the pen away and goes to work."""
from dataclasses import dataclass

import arm
import theme
from content import FACTS, NAME, ROLE, STRIP, TAGLINE
from lettering import Lettering, face, layout, outline, wrap

SECONDS = "{:.2f}".format


@dataclass
class Sheet:
    w: int
    h: int
    margin: int
    name_size: float
    name_y: float
    speed: float
    cell: arm.Cell
    small: bool = False


WIDE = Sheet(846, 450, 32, 96, 136, 800, arm.Cell(floor=368, base=786, left=618, right=706, stand=570))
SMALL = Sheet(400, 556, 20, 55, 70, 520, arm.Cell(floor=250, base=350, left=224, right=289, stand=184, size=0.74, lean=-97, limit=326), True)


def robot(cell):
    """The drawing of the robot in its parts. Joints turn around their own origin."""
    k = cell.size
    n = lambda v: f"{v * k:.2f}".rstrip("0").rstrip(".")
    joint = lambda r, d: (f'<circle class="link lb" stroke-width="{n(2)}" r="{n(r)}"/><circle class="blue" r="{n(d)}"/>')
    finger = lambda side: (f'<g class="f{side}"><path class="link lb r" stroke-width="{n(1.6)}" '
                           f'd="M{n(18)} {n(0 if side == 2 else -4.4)}h{n(25)}v{n(4.4)}h{n(-25)}z"/></g>')
    pen = (f'<path class="ink" d="M{n(15)} {n(-3.4)}H{n(49)}L{n(60)} 0L{n(49)} {n(3.4)}H{n(15)}z"/>'
           f'<path class="gold" d="M{n(45)} {n(-3.4)}H{n(49)}L{n(60)} 0L{n(49)} {n(3.4)}H{n(45)}z"/>')
    block = f'<rect class="blue" x="{n(24.8)}" y="{n(-11.2)}" width="{n(22.4)}" height="{n(22.4)}" rx="{n(2.5)}"/>'
    tool = (f'<g class="hand"><g class="held">{block}</g><g class="penhand">{pen}</g></g>{finger(1)}{finger(2)}'
            f'<path class="link lb r" stroke-width="{n(1.8)}" d="M{n(10)} {n(-19)}h{n(9)}v{n(38)}h{n(-9)}z"/>'
            f'<path class="blue" d="M0 {n(-5)}H{n(10)}V{n(5)}H0z"/>{joint(7.5, 3)}')
    fore = (f'<path class="link lb r" stroke-width="{n(2)}" d="{theme.capsule(cell.fore, 13 * k, 8 * k)}"/>'
            f'<path class="no lb r" stroke-width="{n(1)}" opacity=".4" d="M{n(20)} 0H{cell.fore - 15 * k:.2f}"/>')
    upper = (f'<path class="link lb r" stroke-width="{n(2)}" d="{theme.capsule(cell.upper, 18 * k, 13.5 * k)}"/>'
             f'<path class="no lb r" stroke-width="{n(1)}" opacity=".4" d="{theme.capsule(cell.upper - 44 * k, 8 * k, 6 * k)}" '
             f'transform="translate({n(26)} 0)"/>')
    top = cell.shoulder - cell.floor
    foot = (f'<path class="body lb r" stroke-width="{n(2)}" d="M{n(-29)} {n(-15)}L{n(-17)} {top:.2f}H{n(17)}L{n(29)} {n(-15)}z"/>'
            f'<path class="blue" d="M{n(-36)} {n(-15)}H{n(36)}V{n(-5)}H{n(-36)}z"/>'
            f'<path class="dark" d="M{n(-30)} {n(-5)}h{n(16)}v{n(5)}h{n(-16)}zM{n(14)} {n(-5)}h{n(16)}v{n(5)}h{n(-16)}z"/>')
    return (f'<g transform="translate(0 {cell.floor})"><g class="base">{foot}<g transform="translate(0 {top:.2f})"><g class="j1">{upper}'
            f'<g transform="translate({cell.upper:.2f} 0)"><g class="j2">{fore}{joint(13.5, 5)}'
            f'<g transform="translate({cell.fore:.2f} 0)"><g class="j3">{tool}</g></g></g></g>'
            f'{joint(18, 7)}</g></g></g></g>')


def steps(name, marks, total):
    """Keyframes that switch a part on and off."""
    marks = sorted(marks)
    frames = "".join(f"{100 * t / total:.3f}%{{opacity:{v}}}" for t, v in marks)
    return f"@keyframes {name}{{{frames}}}"


def build(sheet, colors, title):
    ink, cell, k = Lettering(), sheet.cell, sheet.cell.size
    scale = sheet.name_size / 1000

    # The name: outlines first, then the ink inside each letter.
    placed, name_width = layout(NAME, sheet.name_size, 600, tracking=-0.6)
    letters, clips, seen = [], "", {}
    for char, glyph, x in placed:
        if char != " ":
            x0 = sheet.margin - 4 + x
            letters.append((char, x0, lambda u, v, x0=x0: (x0 + u * scale, sheet.name_y - v * scale)))
    show = arm.plan(cell, [(c, place) for c, _, place in letters], sheet.speed)
    T0, lap = show["intro_time"], show["loop_time"]

    cmap = face(600)[2]
    for char, _, _ in letters:
        if char not in seen:
            seen[char] = f"c{len(seen)}"
            clips += f'<clipPath id="{seen[char]}"><path d="{outline(cmap[ord(char)], 600)}"/></clipPath>'
    painted = ""
    for char, x0, place in letters:
        inner, done = "", 0
        for _, p, path, start, length in show["strokes"]:
            if p is place:
                done = start + length
                inner += (f'<path class="k li" pathLength="100" d="{path}" '
                          f'style="animation-duration:{SECONDS(length)}s;animation-delay:{SECONDS(start)}s"/>')
        for _, p, start in show["dots"]:
            if p is place:
                done = max(done, start + 0.08)
                inner += f'<circle class="dot ink" cx="130.4" cy="632" r="80" style="animation-delay:{SECONDS(start)}s"/>'
        shape = f'<use href="#{ink._ref(cmap[ord(char)], 600)}"'
        late = f'style="animation-delay:{SECONDS(done)}s"/>'
        painted += (f'<g transform="translate({x0:.2f} {sheet.name_y}) scale({scale:.5f} {-scale:.5f})">{shape} class="ghost lm" {late}'
                    f'<g class="wet" clip-path="url(#{seen[char]})" {late.replace("/>", ">")}{inner}</g>{shape} class="full ink" {late}</g>')

    # Words appear once the base has moved past them.
    slide = show["intro"]["slide"]

    def passed(x):
        for i, base in enumerate(slide):
            if base - 40 * k > x and i > 60:
                return min(i * arm.STEP, show["written"])
        return show["written"]

    def words(x, y, text, size, weight, cls, lag=0.0):
        return "".join(ink.text(left, y, word, size, weight, cls, extra=f'style="animation-delay:{SECONDS(passed(right) + lag)}s"')
                       .replace(f'class="{cls}"', f'class="w {cls}"') for word, left, right in ink.words(x, y, text, size, weight))

    text = ""
    if sheet.small:
        for i, line in enumerate(wrap(ROLE, 17, 500, 150)):
            text += words(sheet.margin, 122 + 22 * i, line, 17, 500, "ink", 0.05 * i)
        for i, line in enumerate(wrap(TAGLINE, 15, 400, 360)):
            text += words(sheet.margin, 294 + 21 * i, line, 15, 400, "muted", 0.4 + 0.05 * i)
        for i, (figure, one, two) in enumerate(FACTS):
            y = 362 + 38 * i
            text += words(sheet.margin, y, figure, 24, 600, "blue", 0.5 + 0.1 * i)
            text += words(sheet.margin + 128, y - 9, one, 13, 400, "muted", 0.5 + 0.1 * i)
            text += words(sheet.margin + 128, y + 7, two, 13, 400, "muted", 0.5 + 0.1 * i)
    else:
        text += words(sheet.margin, 178, ROLE, 20, 500, "ink")
        text += words(sheet.margin, 206, TAGLINE, 16, 400, "muted", 0.06)
        for i, (figure, one, two) in enumerate(FACTS):
            x = sheet.margin + i * 176
            text += words(x, 280, figure, 30, 600, "blue", 0.1)
            text += words(x, 303, one, 14, 400, "muted", 0.16)
            text += words(x, 322, two, 14, 400, "muted", 0.22)

    # Title strip, as on an engineering drawing.
    strip, cells = "", STRIP
    if sheet.small:
        top, row, half = sheet.h - 92, 46, sheet.w / 2
        strip += f'<path class="no ll" d="M0 {top}H{sheet.w}M0 {top + row}H{sheet.w}M{half} {top}V{sheet.h}"/>'
        spots = [(half * (i % 2) + (sheet.margin if i % 2 == 0 else 16), top + row * (i // 2)) for i in range(4)]
    else:
        top, edges = sheet.h - 52, [0, 186, 438, 640]
        strip += f'<path class="no ll" d="M0 {top}H{sheet.w}' + "".join(f"M{x} {top}V{sheet.h}" for x in edges[1:]) + '"/>'
        spots = [(x + (sheet.margin if x == 0 else 18), top) for x in edges]
    for (label, value, brief), (x, y) in zip(cells, spots):
        value = brief if sheet.small else value
        strip += ink.text(x, y + (18 if sheet.small else 20), label, 11.5, 400, "muted")
        strip += ink.text(x, y + (35 if sheet.small else 39), value, 14 if not sheet.small else 13.5, 500, "ink")

    # The rail and the things in the cell.
    f, m = cell.floor, sheet.margin - 4
    ticks = "".join(f"M{x} {f + 5}v{7 if i % 5 == 0 else 4}" for i, x in enumerate(range(m, sheet.w - m + 1, 12)))
    rail = (f'<path class="no lb" stroke-width="2" d="M{m} {f + 1}H{sheet.w - m}"/>'
            f'<path class="no lm" stroke-width="1" opacity=".5" d="{ticks}"/>')
    b, half, gap = cell.block, 20 * k, 0.8 * k
    pallets = "".join(f'<path class="dark" d="M{x - half:.1f} {f - 5 * k:.2f}h{2 * half:.1f}v{2.4 * k:.2f}h{-2 * half:.1f}zM{x - half:.1f} {f - 2.6 * k:.2f}h{6 * k:.2f}v{2.6 * k:.2f}h{-6 * k:.2f}z'
                      f'M{x + half - 6 * k:.1f} {f - 2.6 * k:.2f}h{6 * k:.2f}v{2.6 * k:.2f}h{-6 * k:.2f}z"/>' for x in (cell.left, cell.right))
    blocks = "".join(f'<rect class="blue b{side}{n}" x="{x - b / 2 + gap:.2f}" y="{cell.level(n) - b / 2 + gap:.2f}" width="{b - 2 * gap:.2f}" height="{b - 2 * gap:.2f}" rx="{2.5 * k:.1f}"/>'
                     for side, x in enumerate((cell.left, cell.right)) for n in range(arm.BLOCKS))
    s = cell.stand
    q = lambda v: f"{v * k:.2f}"
    stand = (f'<g class="penrest" transform="translate({s} {f - 66 * k:.2f}) rotate(90)"><path class="ink" d="M{q(15)} {q(-3.4)}H{q(49)}L{q(60)} 0L{q(49)} {q(3.4)}H{q(15)}z"/></g>'
             f'<path class="link lb r" stroke-width="{q(1.8)}" d="M{s - 9 * k:.2f} {f - 24 * k:.2f}h{q(18)}v{q(23)}h{q(-18)}z"/>')

    # Keyframes.
    turn, move = (lambda v: f"transform:rotate({v:.2f}deg)"), (lambda v: f"transform:translateX({v:.2f}px)")
    up, down = (lambda v: f"transform:translateY({-v:.2f}px)"), (lambda v: f"transform:translateY({v:.2f}px)")
    a, z = show["intro"], show["loop"]
    frames = arm.css("s0", a, "base", move)
    for joint, channel in (("j1", "shoulder"), ("j2", "elbow"), ("j3", "wrist")):
        frames += arm.css(joint + "a", a, channel, turn) + arm.css(joint + "z", z, channel, turn)
    for name_, write in (("f1", up), ("f2", down)):
        frames += arm.css(name_ + "a", a, "spread", write) + arm.css(name_ + "z", z, "spread", write)

    state = {(0, n): [(0, 1)] for n in range(arm.BLOCKS)} | {(1, n): [(0, 0)] for n in range(arm.BLOCKS)}
    held = [(0, 0)]
    for t, what, side, n in show["events"]:
        state[side, n].append((t, 0 if what == "pick" else 1))
        held.append((t, 1 if what == "pick" else 0))
    for (side, n), marks in state.items():
        frames += steps(f"b{side}{n}", marks + [(lap, marks[0][1])], lap)
    frames += steps("held", held + [(lap, 0)], lap)

    # A calm pose for people who switch animations off, and for tools that show a still.
    still = pose(cell, z, 0)
    show_at, loop = SECONDS(show["parked"]), f"{SECONDS(lap)}s {SECONDS(T0)}s linear infinite"
    first = f"{SECONDS(T0)}s linear both"
    css = colors + (
        f".k{{fill:none;stroke-width:158;stroke-dasharray:100 200;stroke-dashoffset:0}}"
        f".ghost{{fill:none;stroke-width:{1.1 / scale:.0f};opacity:0}}.wet,.penhand,.held,.b10,.b11,.b12{{opacity:0}}"
        f".base{{transform:translateX({cell.base}px)}}.j1{{transform:rotate({still['shoulder']:.2f}deg)}}.j2{{transform:rotate({still['elbow']:.2f}deg)}}"
        f".j3{{transform:rotate({still['wrist']:.2f}deg)}}.f1{{transform:translateY({-still['spread']:.2f}px)}}.f2{{transform:translateY({still['spread']:.2f}px)}}"
        ".env{opacity:.55}@media (prefers-reduced-motion:no-preference){"
        f".base{{animation:s0 {first}}}"
        + "".join(f".{j}{{animation:{j}a {first},{j}z {loop}}}" for j in ("j1", "j2", "j3", "f1", "f2"))
        + f".k{{animation:ink 1s cubic-bezier{arm.EASE} both}}.dot{{animation:show .06s both}}"
        ".full{animation:show .05s both}.ghost,.wet{animation:hide .05s both}"
        f".w{{animation:rise .5s cubic-bezier(.2,.7,.3,1) both}}.env{{animation:rise .8s {SECONDS(T0 - 0.8)}s both}}"
        f".penhand{{animation:hide .01s {show_at}s both}}.penrest{{animation:show .01s {show_at}s both}}"
        + "".join(f".b{side}{n}{{animation:b{side}{n} {SECONDS(lap)}s {SECONDS(T0)}s step-end infinite}}" for side in (0, 1) for n in range(arm.BLOCKS))
        + f".held{{animation:held {SECONDS(lap)}s {SECONDS(T0)}s step-end infinite}}}}"
        "@keyframes ink{from{stroke-dashoffset:101}}@keyframes show{from{opacity:0}}@keyframes hide{from{opacity:1}to{opacity:0}}@keyframes rise{from{opacity:0}}"
        + frames)

    reach = cell.upper + cell.fore
    envelope = (f'<g class="env no lb" clip-path="url(#sheet)"><path stroke-width="1.2" stroke-dasharray="2 5" d="M{cell.base - reach:.1f} {cell.floor}'
                f'V{cell.shoulder:.1f}A{reach:.1f} {reach:.1f} 0 0 1 {cell.base + reach:.1f} {cell.shoulder:.1f}"/></g>')
    body = (f'<rect class="sheet" width="{sheet.w}" height="{sheet.h}" rx="8"/><g clip-path="url(#sheet)">{theme.grid(sheet.w, top, 24)}</g>'
            f'{'' if sheet.small else envelope}{painted}{text}{strip}{rail}{robot(cell)}{pallets}{blocks}{stand}'
            f'<rect class="no lf" x=".5" y=".5" width="{sheet.w - 1}" height="{sheet.h - 1}" rx="7.5"/>')
    defs = ink.defs() + clips + f'<clipPath id="sheet"><rect width="{sheet.w}" height="{sheet.h}" rx="8"/></clipPath>'
    desc = "A robot arm on a rail letters the name, puts its pen into a stand and starts to move a stack of blocks between two pallets."
    out = theme.svg(sheet.w, sheet.h, title, desc, css, defs, body)
    return out, show, name_width


def pose(cell, part, i):
    return {name: arm.read(keys, i) for name, keys in part["keys"].items()}
