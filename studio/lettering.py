"""Turn text into SVG outlines, so the drawings look the same on every device.

GitHub shows SVG files as images. An image cannot load a web font, so every
letter is converted to a path here. Kerning is read from the font itself.
"""
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT = Path(__file__).parent / "fonts" / "SpaceGrotesk.woff2"
UPM = 1000


@lru_cache(maxsize=None)
def face(weight):
    font = instancer.instantiateVariableFont(TTFont(FONT), {"wght": weight})
    return font, font.getGlyphSet(), font.getBestCmap(), _pairs(font)


def _pairs(font):
    """Read the kerning pairs out of the GPOS table."""
    gpos = font["GPOS"].table
    wanted = set()
    for record in gpos.FeatureList.FeatureRecord:
        if record.FeatureTag == "kern":
            wanted.update(record.Feature.LookupListIndex)
    singles, classes = {}, []
    for index in sorted(wanted):
        for sub in gpos.LookupList.Lookup[index].SubTable:
            if sub.LookupType == 9:
                sub = sub.ExtSubTable
            if sub.LookupType != 2:
                continue
            if sub.Format == 1:
                for left, pairset in zip(sub.Coverage.glyphs, sub.PairSet):
                    for pair in pairset.PairValueRecord:
                        if pair.Value1 is not None:
                            singles.setdefault((left, pair.SecondGlyph), pair.Value1.XAdvance or 0)
            else:
                classes.append(sub)
    return singles, classes


def _kern(pairs, left, right):
    singles, classes = pairs
    if (left, right) in singles:
        return singles[left, right]
    for sub in classes:
        if left in sub.Coverage.glyphs:
            first = sub.ClassDef1.classDefs.get(left, 0)
            second = sub.ClassDef2.classDefs.get(right, 0)
            value = sub.Class1Record[first].Class2Record[second].Value1
            return (getattr(value, "XAdvance", 0) or 0) if value else 0
    return 0


def layout(text, size, weight=400, tracking=0.0):
    """Return [(character, glyph name, x)] and the total width, in pixels."""
    _, glyphs, cmap, pairs = face(weight)
    scale = size / UPM
    x, previous, placed = 0.0, None, []
    for char in text:
        name = cmap[ord(char)]
        if previous:
            x += _kern(pairs, previous, name) * scale
        placed.append((char, name, x))
        x += glyphs[name].width * scale + tracking
        previous = name
    return placed, x - (tracking if text else 0)


def width(text, size, weight=400, tracking=0.0):
    return layout(text, size, weight, tracking)[1]


@lru_cache(maxsize=None)
def outline(name, weight):
    glyphs = face(weight)[1]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.0f}")
    glyphs[name].draw(pen)
    return pen.getCommands()


class Lettering:
    """Collects the glyphs one drawing needs and defines each of them once."""

    def __init__(self):
        self.used = {}

    def _ref(self, name, weight):
        key = (name, weight)
        if key not in self.used:
            self.used[key] = f"g{len(self.used)}"
        return self.used[key]

    def text(self, x, y, text, size, weight=400, cls="ink", anchor="start", tracking=0.0, extra=""):
        placed, total = layout(text, size, weight, tracking)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        scale = size / UPM
        uses = "".join(
            f'<use href="#{self._ref(name, weight)}" x="{px / scale:.0f}"/>'
            for char, name, px in placed if outline(name, weight)
        )
        return (f'<g class="{cls}" transform="translate({x:.2f} {y:.2f}) scale({scale:.5f} {-scale:.5f})"'
                f'{" " + extra if extra else ""}>{uses}</g>')

    def words(self, x, y, text, size, weight=400, tracking=0.0):
        """Split a line into words: [(word, x of its left edge, x of its right edge)]."""
        placed, _ = layout(text, size, weight, tracking)
        out, start, word = [], None, ""
        for char, _, px in placed + [(" ", None, None)]:
            if char == " ":
                if word:
                    out.append((word, x + start, x + start + width(word, size, weight, tracking)))
                start, word = None, ""
            else:
                start = px if start is None else start
                word += char
        return out

    def defs(self):
        return "".join(f'<path id="{ref}" d="{outline(name, weight)}"/>' for (name, weight), ref in self.used.items())


def wrap(text, size, weight, limit):
    """Break text into lines that fit a width."""
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if width(trial, size, weight) <= limit or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]
