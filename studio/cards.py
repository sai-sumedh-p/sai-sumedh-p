"""Project cards and link buttons."""
import base64
import math
from pathlib import Path

import theme
from arm import Cell
from lettering import Lettering, width, wrap

# A drawing is ART high. It sits in the middle of the picture area, which is PICTURE high.
W, ART, PICTURE, H = 415, 176, 216, 358


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def polygon(x, y, r, n, turn):
    return " ".join(f"{fmt(x + r * math.cos(math.radians(turn + 360 * i / n)))},{fmt(y + r * math.sin(math.radians(turn + 360 * i / n)))}"
                    for i in range(n))


def part(kind, x, y, r, turn, cls):
    """A part on the table: circle, square or triangle."""
    if kind == "circle":
        return f'<circle class="{cls}" cx="{x}" cy="{y}" r="{fmt(r * 0.92)}"/>'
    n, grow = (4, 1.22) if kind == "square" else (3, 1.25)
    return f'<polygon class="{cls} l{cls} r" stroke-width="2.5" points="{polygon(x, y, r * grow, n, turn)}"/>'


def corners(x0, y0, x1, y1, d, cls, w):
    return (f'<path class="no {cls} r" stroke-width="{w}" d="M{x0} {y0 + d}V{y0}H{x0 + d}M{x1 - d} {y0}H{x1}V{y0 + d}'
            f'M{x1} {y1 - d}V{y1}H{x1 - d}M{x0 + d} {y1}H{x0}V{y1 - d}"/>')


# ---------------------------------------------------------------- drawings, each 415 x 176

def sorting():
    """What the camera sees, and where each part goes."""
    seen = [("square", 74, 60, 15, 63, "blue"), ("circle", 126, 114, 15, 0, "gold"), ("triangle", 184, 56, 16, -78, "dark"),
            ("circle", 128, 48, 13, 0, "dark"), ("square", 200, 118, 14, 80, "gold"), ("triangle", 66, 118, 15, 40, "blue")]
    out = '<rect class="link ll" x="26" y="20" width="212" height="136" rx="6"/>' + corners(34, 28, 230, 148, 12, "lm", 1.6)
    trays = {"triangle": 24, "circle": 70, "square": 116}
    for kind, x, y, r, turn, cls in seen:
        if (kind, cls) in (("circle", "gold"), ("triangle", "dark"), ("square", "gold")):
            ty = trays[kind] + 18
            bend, lift = (70, 22) if kind == "circle" else (24, 0)
            out += (f'<path class="no lb r" stroke-width="1.4" stroke-dasharray="1 5" d="M{x + 24} {y}C{x + 24 + bend} {y - lift} {282 - bend} {ty} 282 {ty}"/>'
                    f'<path class="no lb r" stroke-width="1.6" d="M277 {ty - 4}l5 4l-5 4"/>')
    for kind, x, y, r, turn, cls in seen:
        g = 22 if kind != "circle" else r + 6
        out += part(kind, x, y, r, turn, cls) + corners(x - g, y - g, x + g, y + g, 6, "lb", 1.5)
        out += f'<path class="no {"lo2" if cls == "gold" else "lw"} r" stroke-width="1.4" d="M{x - 4} {y}h8M{x} {y - 4}v8"/>'
    for kind, y in trays.items():
        out += f'<rect class="link lb" stroke-width="1.8" x="290" y="{y}" width="99" height="36" rx="5"/>'
        for i, cls in enumerate(("blue", "gold", "dark")):
            turn = {"circle": 0, "square": 45, "triangle": -90}[kind]
            out += part(kind, 314 + 26 * i, y + (19.5 if kind == "triangle" else 18), 8, turn, cls)
    return out


def sprayer(ground=150):
    """The vehicle from the front, with a spinning-disc sprayer on each arm."""
    out = ""
    for x in list(range(30, 160, 25)) + list(range(262, 400, 25)):
        out += (f'<path class="no lk r" stroke-width="2" d="M{x} {ground}v-11"/>'
                f'<path class="no lk r" stroke-width="2" d="M{x} {ground - 9}c-1 -7 -6 -9 -11 -9c0 6 4 10 11 9zM{x} {ground - 9}c1 -7 6 -9 11 -9c0 6 -4 10 -11 9z"/>')
    out += f'<path class="no lk" stroke-width="2" stroke-dasharray="14 6" d="M14 {ground + 1}H402"/>'
    for x in (92, 323):         # drops leave the disc sideways and fall in a parabola
        for side in (-1, 1):
            for n, speed in enumerate((9, 21, 34, 47)):
                drops = ""
                for t in (0.32, 0.5, 0.66, 0.8, 0.92):
                    drops += f'<circle cx="{fmt(x + side * (9 + speed * t))}" cy="{fmt(61 + (ground - 75) * t * t)}" r="{fmt(1.1 + 0.7 * t)}"/>'
                out += f'<g class="blue" opacity="{fmt(0.95 - 0.12 * n)}">{drops}</g>'
    out += ('<path class="no lb r" stroke-width="3" d="M174 94V40H92V50M241 94V40H323V50"/>'
            '<path class="no lb r" stroke-width="1.6" d="M174 62L138 40M241 62L277 40"/>')
    for x in (92, 323):
        out += (f'<rect class="blue" x="{x - 6}" y="44" width="12" height="11" rx="2"/><path class="ink" d="M{x - 1.2} 55h2.4v4h-2.4z"/>'
                f'<ellipse class="ink" cx="{x}" cy="60" rx="12" ry="2.6"/>')
    out += ('<path class="body lb r" stroke-width="2" d="M184 92V78q0 -10 10 -10h27q10 0 10 10v14z"/><path class="link lb" stroke-width="1.6" d="M201 62h13v6h-13z"/>'
            '<rect class="link lb r" stroke-width="2.2" x="160" y="92" width="95" height="34" rx="4"/>'
            '<path class="no lb" stroke-width="1.4" d="M160 108H255"/><rect class="dark" x="196" y="98" width="23" height="5" rx="2.5"/>')
    for x in (177, 238):
        spokes = "".join(f"M{x} {ground - 17}L{fmt(x + 15 * math.cos(a))} {fmt(ground - 17 + 15 * math.sin(a))}" for a in (0.3, 1.87, 3.44, 5.01))
        out += (f'<circle class="link lb" stroke-width="2.6" cx="{x}" cy="{ground - 17}" r="17"/><path class="no lk" stroke-width="2" d="{spokes}"/>'
                f'<circle class="blue" cx="{x}" cy="{ground - 17}" r="4.5"/>')
    return out


def small_arm(base, table, target, k=1.0, grip=9.0, eye=False):
    """A desk-size arm in side view. Its joints are solved for the target."""
    cell = Cell(floor=table, base=base, left=0, right=0, stand=0, size=k)
    cell.upper, cell.fore, cell.grip, cell.shoulder = 66 * k, 60 * k, 27 * k, table - 34 * k
    x, y = target
    mirror = x > base       # keep the elbow up on both sides
    wrist = (x, y - cell.grip)
    a1, a2 = cell.solve(base, (2 * base - wrist[0], wrist[1]) if mirror else wrist)
    if mirror:
        a1, a2 = 180 - a1, -a2
    a3 = 90 - a1 - a2
    n = lambda v: fmt(v * k)
    servo = lambda s: f'<rect class="dark" x="{n(-s)}" y="{n(-s)}" width="{n(2 * s)}" height="{n(2 * s)}" rx="{n(2.5)}"/><circle class="link" r="{n(s * 0.42)}"/>'
    lens = (f'<rect class="dark" x="{n(3)}" y="{n(15)}" width="{n(12)}" height="{n(9)}" rx="{n(2)}"/>'
            f'<path class="blue" d="M{n(15)} {n(17)}h{n(3)}v{n(5)}h{n(-3)}z"/>') if eye else ""
    jaw = (f'{lens}<path class="link lb r" stroke-width="{n(1.8)}" d="M{n(10)} {n(-13)}h{n(7)}v{n(26)}h{n(-7)}z"/>'
           f'<path class="no lb r" stroke-width="{n(3)}" d="M{n(17)} {n(-grip - 1.6)}H{n(34)}M{n(17)} {n(grip + 1.6)}H{n(34)}"/>')
    return (f'<g transform="translate({fmt(base)} {fmt(table)})"><path class="body lb r" stroke-width="{n(2)}" d="M{n(-24)} 0V{n(-12)}q0 {n(-3)} {n(3)} {n(-3)}h{n(42)}q{n(3)} 0 {n(3)} {n(3)}V0z"/>'
            f'<path class="link lb r" stroke-width="{n(2)}" d="M{n(-11)} {n(-15)}L{n(-9)} {n(-36)}H{n(9)}L{n(11)} {n(-15)}z"/>'
            f'<g transform="translate(0 {fmt(cell.shoulder - table)}) rotate({fmt(a1)})"><path class="link lb r" stroke-width="{n(2)}" d="{theme.capsule(cell.upper, 9.5 * k, 8 * k)}"/>'
            f'<g transform="translate({fmt(cell.upper)} 0) rotate({fmt(a2)})"><path class="link lb r" stroke-width="{n(2)}" d="{theme.capsule(cell.fore, 8 * k, 6.5 * k)}"/>'
            f'<g transform="translate({fmt(cell.fore)} 0) rotate({fmt(a3)})">{jaw}{servo(6)}</g>{servo(7.5)}</g>{servo(9)}</g></g>')


def bubble(ink, x, y, text, size=13.5):
    """An instruction, as typed by a person."""
    w = width(text, size, 500) + 38
    return (f'<rect class="link ll" x="{x}" y="{y}" width="{fmt(w)}" height="30" rx="15"/>'
            f'<path class="no lb r" stroke-width="2" d="M{x + 14} {y + 10.5}l4.5 4.5l-4.5 4.5"/>' + ink.text(x + 26, y + 19.7, text, size, 500, "ink"))


def camera(x, y, k=1.0, spread=46, depth=100):
    n = lambda v: fmt(v * k)
    return (f'<path class="blue" opacity=".10" d="M{fmt(x - 5 * k)} {fmt(y + 15 * k)}L{fmt(x - spread)} {fmt(y + depth)}H{fmt(x + spread)}L{fmt(x + 5 * k)} {fmt(y + 15 * k)}z"/>'
            f'<g transform="translate({fmt(x)} {fmt(y)})"><rect class="dark" x="{n(-13)}" y="{n(-8)}" width="{n(26)}" height="{n(16)}" rx="{n(3)}"/>'
            f'<path class="blue" d="M{n(-6)} {n(8)}h{n(12)}l{n(-1.5)} {n(6)}h{n(-9)}z"/><circle class="gold" cx="{n(8)}" cy="{n(-3)}" r="{n(1.6)}"/></g>')


def instructed(ink):
    """See the scene, read the instruction, move the block."""
    table = 148
    out = camera(118, 34, 1, 44, table - 34)
    out += f'<path class="no lb" stroke-width="2" d="M16 {table}H399"/>'
    out += "".join(f'<rect class="{cls}" x="{x}" y="{table - 19}" width="18" height="18" rx="2"/>' for x, cls in ((84, "gold"), (138, "blue")))
    out += corners(133, table - 24, 161, table + 4, 6, "lb", 1.5)
    out += f'<path class="no lm r" stroke-width="1.8" stroke-dasharray="4 4" d="M326 {table - 24}v20h46v-20"/>'
    out += small_arm(236, table, (147, table - 42), 1.0, 13)
    out += f'<path class="no lb r" stroke-width="1.6" stroke-dasharray="1 6" d="M172 {table - 36}C204 34 326 30 348 {table - 32}"/>'
    out += f'<path class="no lb r" stroke-width="1.8" d="M342.5 {table - 38}l6 7l4 -8"/>'
    return out + bubble(ink, 167, 11, "Put the blue block on the tray", 13)


OBSTACLES = [(146, 62, 18, 14, 8), (190, 142, 20, -14, -7), (246, 54, 15, -6, 14), (300, 128, 19, 12, -10), (92, 34, 10, 12, 4)]


def avoiding():
    """A mobile robot, its laser scan and the way through."""
    rx, ry, reach = 58, 116, 124
    rays, hits = "", ""
    for n in range(60):
        a = math.radians(n * 6)
        dx, dy, d, hit = math.cos(a), math.sin(a), reach, False
        for ox, oy, r, *_ in OBSTACLES:
            b = (ox - rx) * dx + (oy - ry) * dy
            miss = (ox - rx) ** 2 + (oy - ry) ** 2 - b * b
            if b > 0 and miss < r * r and b - math.sqrt(r * r - miss) < d:
                d, hit = b - math.sqrt(r * r - miss), True
        rays += f"M{fmt(rx + 16 * dx)} {fmt(ry + 16 * dy)}L{fmt(rx + d * dx)} {fmt(ry + d * dy)}"
        if hit:
            hits += f'<circle cx="{fmt(rx + d * dx)}" cy="{fmt(ry + d * dy)}" r="2"/>'
    out = f'<path class="no lb" stroke-width=".9" opacity=".30" d="{rays}"/>'
    for x, y, r, vx, vy in OBSTACLES:
        for n, o in ((2, 0.10), (1, 0.2)):
            out += f'<circle class="dark" opacity="{o}" cx="{fmt(x - vx * n * 0.62)}" cy="{fmt(y - vy * n * 0.62)}" r="{r}"/>'
        long = math.hypot(vx, vy)
        ux, uy = vx / long, vy / long
        tx, ty = x + ux * (r + 13), y + uy * (r + 13)
        out += (f'<circle class="dark" cx="{x}" cy="{y}" r="{r}"/><path class="no ld r" stroke-width="1.8" d="M{fmt(x + ux * (r + 3))} {fmt(y + uy * (r + 3))}L{fmt(tx)} {fmt(ty)}'
                f'M{fmt(tx - 5 * ux - 3.5 * uy)} {fmt(ty - 5 * uy + 3.5 * ux)}L{fmt(tx)} {fmt(ty)}L{fmt(tx - 5 * ux + 3.5 * uy)} {fmt(ty - 5 * uy - 3.5 * ux)}"/>')
    out += f'<g class="gold">{hits}</g>'
    out += '<path class="no lb r" stroke-width="3" d="M58 116C100 112 140 104 176 98S248 96 280 84S332 64 352 50"/>'
    out += ('<g class="no lb" stroke-width="2"><circle cx="360" cy="45" r="10"/><path d="M360 29v32M344 45h32"/></g>'
            f'<rect class="ink" x="{rx - 7}" y="{ry - 17}" width="14" height="34" rx="3" transform="rotate(-6 {rx} {ry})"/>'
            f'<circle class="blue" cx="{rx}" cy="{ry}" r="13.5"/><path class="on" d="M{rx - 4.5} {ry - 5.5}L{rx + 7} {ry}L{rx - 4.5} {ry + 5.5}z"/>')
    return out


def practising(ink):
    """The learning site: a terminal, a message graph and a robot that obeys, in one browser window."""
    out = '<rect class="link ll" x="20" y="14" width="375" height="148" rx="8"/><path class="no ll" d="M20 38H395"/>'
    out += "".join(f'<circle class="{cls}" cx="{x}" cy="26" r="3.6"/>' for x, cls in ((34, "gold"), (46, "blue"), (58, "leafy")))
    out += ink.text(207.5, 30, "nodetorobot.github.io", 11.5, 500, "muted", "middle")
    # what is typed, and what the computer answers
    out += '<rect class="ink" x="32" y="50" width="148" height="100" rx="5"/>'
    for y in (69, 131):
        out += f'<path class="no lo r" stroke-width="1.8" d="M42 {y - 7.5}l3.6 3.6l-3.6 3.6"/>'
    out += ink.text(53, 69, "ros2 node list", 11.5, 500, "on")
    for y, name in ((85, "/camera"), (100, "/brain"), (115, "/wheels")):
        out += ink.text(42, y, name, 11.5, 400, "on")
    out += '<rect class="on" x="53" y="122" width="6.5" height="11"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>'
    # nodes, and messages on their way
    ways = ("M243 63C262 63 254 90 266 90", "M311 90C323 90 315 63 332 63")
    for way in ways:
        out += f'<path class="no lk" stroke-width="1.6" d="{way}"/>'
        for n in range(3):
            out += (f'<circle class="blue" r="2.7"><animateMotion path="{way}" dur="1.5s" begin="{fmt(-0.5 * n)}s" repeatCount="indefinite"/></circle>')
    for x, y, w, name in ((193, 51, 50, "camera"), (266, 78, 45, "brain"), (332, 51, 50, "wheels")):
        out += f'<rect class="soft lb" stroke-width="1.5" x="{x}" y="{y}" width="{w}" height="24" rx="6"/>' + ink.text(x + w / 2, y + 15.8, name, 11.5, 500, "ink", "middle")
    # the robot drives to its goal and back
    out += '<path class="no lb" stroke-width="1.8" d="M193 146H383"/><path class="no lk r" stroke-width="1.5" stroke-dasharray="1 5" d="M244 138H352"/>'
    out += '<path class="no lo r" stroke-width="1.8" d="M366 146V120"/><path class="gold" d="M366 119.500h13l-4 4.500l4 4.500h-13z"/>'
    move = 'values="0 0;104 0;104 0;0 0;0 0" keyTimes="0;.42;.5;.92;1" calcMode="spline" keySplines=".45 0 .55 1;0 0 1 1;.45 0 .55 1;0 0 1 1" dur="7s" repeatCount="indefinite"'
    turn = 'values="0;852;852;0;0" keyTimes="0;.42;.5;.92;1" calcMode="spline" keySplines=".45 0 .55 1;0 0 1 1;.45 0 .55 1;0 0 1 1" dur="7s" repeatCount="indefinite"'
    wheel = lambda x: (f'<g transform="translate({x} 139)"><g><circle class="dark" r="7"/><path class="no lw" stroke-width="1.5" d="M-4 0H4M0 -4V4"/>'
                       f'<animateTransform attributeName="transform" type="rotate" {turn}/></g></g>')
    out += ('<g><path class="body lb r" stroke-width="1.8" d="M198 134v-9q0 -4 4 -4h28q4 0 4 4v9z"/><path class="link lb r" stroke-width="1.6" d="M210 121v-8h12v8z"/>'
            f'<circle class="blue" cx="218" cy="117" r="2.2"/>{wheel(206)}{wheel(227)}<animateTransform attributeName="transform" type="translate" {move}/></g>')
    return out


# ---------------------------------------------------------------- cards and buttons

def photo(name, height=PICTURE):
    """A photo that fills the picture area. It is part of the file, because an SVG shown as an image cannot load others."""
    data = base64.b64encode((Path(__file__).parent / "photos" / name).read_bytes()).decode()
    return f'<image width="{W}" height="{height}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{data}"/>'


def picture(art, ink, height=PICTURE):
    """A card shows a photo from the photos folder, or one of the drawings above."""
    if art.endswith(".jpg"):
        return photo(art, height)
    drawing = globals()[art]
    drawing = drawing(ink) if drawing in (instructed, practising) else drawing()
    return f'<g transform="translate(0 {fmt((height - ART) / 2)})">{drawing}</g>' if height != ART else drawing


def card(colors, art, title, text, result, when):
    ink = Lettering()
    drawing = picture(art, ink)
    lines = wrap(text, 14.5, 400, W - 44)
    if len(lines) > 2:
        raise ValueError(f"{title}: the text needs {len(lines)} lines")
    body = ink.text(22, PICTURE + 33, title, 19, 600, "ink", tracking=-0.1)
    for i, line in enumerate(lines):
        body += ink.text(22, PICTURE + 58 + 20 * i, line, 14.5, 400, "muted")
    body += f'<path class="no ll" d="M22 {H - 41}H{W - 22}"/>'
    body += ink.text(22, H - 17, result, 14.5, 600, "blue") + ink.text(W - 22, H - 17, when, 13.5, 400, "muted", "end")
    room = W - 44 - width(result, 14.5, 600) - width(when, 13.5, 400)
    if room < 12 or width(title, 19, 600) > W - 44:
        raise ValueError(f"{title}: a line is too long")
    return theme.svg(W, H, title, text, colors + ".lw{stroke:#fff}.lo2{stroke:#111}", ink.defs() + f'<clipPath id="c"><rect width="{W}" height="{H}" rx="8"/></clipPath><clipPath id="a"><rect width="{W}" height="{PICTURE}"/></clipPath>',
                     f'<g clip-path="url(#c)"><rect class="sheet" width="{W}" height="{H}"/><g clip-path="url(#a)"><rect class="panel" width="{W}" height="{PICTURE}"/>{drawing}</g></g>{body}'
                     f'<rect class="no lf" x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="7.5"/>')


WIDE, TALL = 838, 236


def wide_card(colors, art, title, text, result, when):
    """The same card across both columns: the drawing on the left, the words on the right."""
    ink = Lettering()
    drawing, left, room = picture(art, ink, TALL), W + 26, WIDE - W - 52
    lines = wrap(text, 15.5, 400, room)
    if len(lines) > 4:
        raise ValueError(f"{title}: the text needs {len(lines)} lines")
    body = ink.text(left, 50, title, 23, 600, "ink", tracking=-0.1)
    for i, line in enumerate(lines):
        body += ink.text(left, 80 + 22 * i, line, 15.5, 400, "muted")
    body += f'<path class="no ll" d="M{left} {TALL - 45}H{WIDE - 26}"/>'
    body += ink.text(left, TALL - 19, result, 15, 600, "blue") + ink.text(WIDE - 26, TALL - 19, when, 13.5, 400, "muted", "end")
    if room - width(result, 15, 600) - width(when, 13.5, 400) < 12:
        raise ValueError(f"{title}: a line is too long")
    return theme.svg(WIDE, TALL, title, text, colors + ".lw{stroke:#fff}.lo2{stroke:#111}", ink.defs() + f'<clipPath id="c"><rect width="{WIDE}" height="{TALL}" rx="8"/></clipPath>',
                     f'<g clip-path="url(#c)"><rect class="sheet" width="{WIDE}" height="{TALL}"/><rect class="panel" width="{W}" height="{TALL}"/>{drawing}</g>{body}'
                     f'<rect class="no lf" x=".5" y=".5" width="{WIDE - 1}" height="{TALL - 1}" rx="7.5"/>')


ICONS = {
    "arrow": "M4.5 11.5L11.5 4.5M5.5 4.5H11.5V10.5",
    "page": "M4 2.5H9.5L12.5 5.5V13.5H4zM9.2 2.7V5.8H12.3M6.2 8.5H10.2M6.2 11H10.2",
    "mail": "M2.5 4H13.5V12.5H2.5zM2.8 4.4L8 8.9L13.2 4.4",
    "people": "M8 8a2.6 2.6 0 1 0 0 -5.2a2.6 2.6 0 0 0 0 5.2zM3 13.6c.4 -3 2.3 -4.2 5 -4.2s4.6 1.2 5 4.2",
}


def button(colors, label, icon, main=False):
    ink, size = Lettering(), 15
    w, h = round(width(label, size, 500) + 58), 42
    box = f'<rect class="{"blue" if main else "sheet lf"}" x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="8" stroke-width="1.5"/>'
    mark = f'<path class="no r {"lp" if main else "lb"}" stroke-width="1.7" transform="translate(16 13)" d="{ICONS[icon]}"/>'
    words = ink.text(40, 26.3, label, size, 500, "on" if main else "ink")
    return theme.svg(w, h, label, label, colors + ".lp{stroke:" + colors.split(".on{fill:")[1].split("}")[0] + "}", ink.defs(),
                     box + mark + words), w
