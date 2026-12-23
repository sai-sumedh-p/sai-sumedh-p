"""Colors and shared drawing parts. They match the portfolio: paper, ink and one blue."""

LIGHT = dict(
    sheet="#F4F4F0", grid="#E9E9E3", ink="#111111", muted="#4A4D52", line="#CFCFC8", frame="#DADAD3",
    blue="#0047AB", link="#FFFFFF", body="#C9D4E6", soft="#DCE4F0", dark="#3A3F47", gold="#B07A10", on="#FFFFFF",
    panel="#ECECE6", leaf="#A6AAB0",
)
DARK = dict(
    sheet="#0C1322", grid="#131C2F", ink="#EEF2FA", muted="#A3AFC5", line="#2C3A56", frame="#22304A",
    blue="#6EA8FF", link="#17233B", body="#2A4069", soft="#1B2B49", dark="#7685A3", gold="#E2B04A", on="#0C1322",
    panel="#111B2E", leaf="#5D6B85",
)


def rules(c):
    """One class per role, so a drawing never names a color itself."""
    return (
        f".sheet{{fill:{c['sheet']}}}.panel{{fill:{c['panel']}}}.ink{{fill:{c['ink']}}}.muted{{fill:{c['muted']}}}"
        f".blue{{fill:{c['blue']}}}.gold{{fill:{c['gold']}}}.on{{fill:{c['on']}}}.leafy{{fill:{c['leaf']}}}"
        f".body{{fill:{c['body']}}}.soft{{fill:{c['soft']}}}.dark{{fill:{c['dark']}}}.link{{fill:{c['link']}}}"
        f".lb{{stroke:{c['blue']}}}.li{{stroke:{c['ink']}}}.lm{{stroke:{c['muted']}}}.ll{{stroke:{c['line']}}}"
        f".lg{{stroke:{c['grid']}}}.lf{{stroke:{c['frame']}}}.ld{{stroke:{c['dark']}}}.lk{{stroke:{c['leaf']}}}"
        f".lo{{stroke:{c['gold']}}}.no{{fill:none}}"
        ".r{stroke-linecap:round;stroke-linejoin:round}"
    )


def both():
    """A palette that follows the device, for files that serve light and dark at once."""
    return rules(LIGHT) + "@media (prefers-color-scheme:dark){" + rules(DARK) + "}"


def grid(w, h, step, x0=0, y0=0):
    lines = "".join(f"M{x} {y0}V{h}" for x in range(x0 + step, int(w), step))
    lines += "".join(f"M{x0} {y}H{w}" for y in range(y0 + step, int(h), step))
    return f'<path class="no lg" d="{lines}"/>'


def capsule(length, r0, r1):
    """Outline of a tapered link along +x: two circles joined by their tangents."""
    from math import acos, cos, sin
    a = acos((r0 - r1) / length)
    c, s = cos(a), sin(a)
    return (f"M{r0 * c:.2f} {-r0 * s:.2f}L{length + r1 * c:.2f} {-r1 * s:.2f}A{r1:.2f} {r1:.2f} 0 0 1 {length + r1 * c:.2f} {r1 * s:.2f}"
            f"L{r0 * c:.2f} {r0 * s:.2f}A{r0:.2f} {r0:.2f} 0 1 1 {r0 * c:.2f} {-r0 * s:.2f}Z")


def svg(w, h, title, desc, style, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{title}</title><desc id="d">{desc}</desc><style>{style}</style><defs>{defs}</defs>{body}</svg>\n')
