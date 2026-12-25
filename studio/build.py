"""Draw everything: python build.py [output folder]"""
import sys
from pathlib import Path

import arm
import cards
import header
import portrait
import theme
from content import BUTTONS, CARDS, LEAD


def main(folder):
    folder.mkdir(parents=True, exist_ok=True)
    title = "Sai Sumedh P, robotics and automation engineering student"
    for name, sheet, colors in (
        ("header-light", header.WIDE, theme.rules(theme.LIGHT)),
        ("header-dark", header.WIDE, theme.rules(theme.DARK)),
        ("header-mobile", header.SMALL, theme.both()),
    ):
        drawing, show, width = header.build(sheet, colors, title)
        (folder / f"{name}.svg").write_text(drawing, encoding="utf-8")
        if name != "header-dark":
            worst, fastest = zip(*(arm.check(sheet.cell, show[part]) for part in ("intro", "loop")))
            keys = sum(len(k) for part in ("intro", "loop") for k in show[part]["keys"].values())
            print(f"{name}: {len(drawing) / 1024:.0f} KB, name {width:.0f} px wide, writes in {show['written']:.2f} s, "
                  f"loop starts at {show['intro_time']:.2f} s, {show['intro']['count'] + show['loop']['count']} samples, {keys} keyframes, "
                  f"largest tool error {max(worst):.2f} px (writing) / {worst[1]:.2f} px (loop), "
                  f"fastest joint {max(fastest[0].values()):.0f} deg/s")

    (folder / "portrait-mobile.svg").write_text(portrait.build(True, theme.both()), encoding="utf-8")
    lead, art, *words = LEAD
    short = [words[0], "A free website that teaches ROS 2 with real commands, robots and physics.", *words[2:]]
    (folder / f"card-{lead}-mobile.svg").write_text(cards.card(theme.both(), getattr(cards, art), *short), encoding="utf-8")
    for theme_name, colors in (("light", theme.rules(theme.LIGHT)), ("dark", theme.rules(theme.DARK))):
        (folder / f"portrait-{theme_name}.svg").write_text(portrait.build(False, colors, theme_name == "dark"), encoding="utf-8")
        (folder / f"card-{lead}-{theme_name}.svg").write_text(cards.wide_card(colors, getattr(cards, LEAD[1]), *LEAD[2:]), encoding="utf-8")
        for name, art, *words in CARDS:
            (folder / f"card-{name}-{theme_name}.svg").write_text(cards.card(colors, getattr(cards, art), *words), encoding="utf-8")
        for name, label, icon, first in BUTTONS:
            drawing, wide = cards.button(colors, label, icon, first)
            (folder / f"button-{name}-{theme_name}.svg").write_text(drawing, encoding="utf-8")
            if theme_name == "light":
                print(f"button {name}: {wide} px wide")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "assets"))
