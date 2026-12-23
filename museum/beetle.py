# SPDX-License-Identifier: MIT
"""Draw a bug.

beetle() turns an exhibit into an SVG beetle. The drawing is evidence, not
decoration: colour is the room, size is the length of the repro, and the
damage says what the bug did (one mark out of place, a broken wing, folded
legs, or only an outline). Everything else (pattern, proportions, horns)
comes from a hash of the exhibit's name, so a bug always looks the same.
"""

from __future__ import annotations

import hashlib

HUES = {   # wing: (dark edge, body, sheen, marks)
    "gcobol": ("#16294d", "#2c559c", "#86aee6", "#f0c14b"),
    "gnucobol": ("#4a2b06", "#a8690f", "#ecc06a", "#2c1a05"),
    "cobol2rust": ("#4d160a", "#b03f1f", "#ef9a78", "#2a0d07"),
    "shared": ("#35143a", "#7b3a84", "#c793d0", "#f3d9a0"),
    "ferrobol": ("#0d3336", "#1f7278", "#80c6c5", "#f2e3b3"),
    "ourobol": ("#1c3510", "#4b7d2c", "#a9cf80", "#1a2a10"),
    "false-alarms": ("#5b6660", "#5b6660", "#5b6660", "#5b6660"),
}


class Dice:
    """Repeatable choices from a name."""

    def __init__(self, name: str):
        self.bytes = hashlib.sha256(name.encode()).digest()
        self.at = 0

    def roll(self, low: float, high: float) -> float:
        b = self.bytes[self.at % len(self.bytes)]
        self.at += 1
        return low + (high - low) * b / 255

    def pick(self, options):
        return options[int(self.roll(0, len(options) - 0.01))]


def elytron(w: float, n: float) -> str:
    """The right wing case, hinged at 0,0."""
    return (f"M0 0L{w * .62:.1f} 0C{w:.1f} {n * .06:.1f} {w * 1.06:.1f} "
            f"{n * .42:.1f} {w * .92:.1f} {n * .64:.1f}C{w * .78:.1f} "
            f"{n * .88:.1f} {w * .34:.1f} {n:.1f} 0 {n:.1f}Z")


def marks(kind: str, w: float, n: float, colour: str, odd: bool) -> str:
    """The pattern on one wing case; odd puts one mark out of place."""
    out = []
    if kind == "spots":
        spots = [(.45, .17, .15), (.62, .43, .17), (.28, .62, .13),
                 (.5, .8, .1)]
        for i, (x, y, r) in enumerate(spots):
            if odd and i == 1:
                x, y = .2, .36
            out.append(f'<circle cx="{x * w:.1f}" cy="{y * n:.1f}" '
                       f'r="{r * w:.1f}" fill="{colour}"/>')
    elif kind == "bands":
        for i, y in enumerate((.2, .47, .73)):
            dy = .13 if odd and i == 1 else 0
            out.append(f'<path d="M-2 {(y + dy) * n:.1f}Q{w * .5:.1f} '
                       f'{(y + dy + .08) * n:.1f} {w * 1.1:.1f} '
                       f'{(y + dy) * n:.1f}" stroke="{colour}" '
                       f'stroke-width="{n * .085:.1f}" fill="none"/>')
    elif kind == "chevrons":
        for i, y in enumerate((.12, .36, .6)):
            flip = -1 if odd and i == 1 else 1
            out.append(f'<path d="M0 {(y + .08) * n:.1f}L{w * .5:.1f} '
                       f'{(y + .08 + flip * .1) * n:.1f}L{w * 1.1:.1f} '
                       f'{(y + .08) * n:.1f}" stroke="{colour}" '
                       f'stroke-width="{n * .055:.1f}" fill="none" '
                       'stroke-linejoin="round"/>')
    else:   # dashes, in three columns
        for col, x in enumerate((.24, .5, .75)):
            for row, y in enumerate((.12, .33, .54, .75)):
                if x > .7 and y > .7:
                    continue
                path = f"M{x * w:.1f} {y * n:.1f}v{n * .12:.1f}"
                if odd and (col, row) == (1, 2):    # this one lies down
                    path = (f"M{(x - .2) * w:.1f} {(y + .06) * n:.1f}"
                            f"h{w * .42:.1f}")
                out.append(f'<path d="{path}" stroke="{colour}" '
                           f'stroke-width="{w * .11:.1f}" '
                           'stroke-linecap="round"/>')
    return "".join(out)


def beetle(name: str, wing: str, damage: str, lines: int,
           label: str = "") -> str:
    """An SVG beetle.

    damage is the judge's verdict on the bug: WRONG, CRASHED, HUNG,
    REFUSED or BAD-EXIT, or "" for a drawing with nothing wrong.
    """
    d = Dice(name)
    edge, body, sheen, mark = HUES[wing]
    ghost = wing == "false-alarms"
    uid = "b" + hashlib.sha256((name + damage).encode()).hexdigest()[:7]
    w, n = d.roll(24, 32), d.roll(56, 70)
    kind = d.pick(("spots", "bands", "chevrons", "dashes"))
    horns = d.pick(("none", "stag", "none", "rhino"))
    scale = min(1.12, .8 + lines * .012)
    folded = damage == "REFUSED"
    broken = damage in ("CRASHED", "HUNG", "BAD-EXIT")
    ink = (f'fill="none" stroke="{edge}" stroke-width="1.6" '
           'stroke-dasharray="3.5 2.6"') if ghost else ""
    leg = f'stroke="{edge}" fill="none" stroke-linejoin="round" ' \
          'stroke-linecap="round"'

    def legs(side: int) -> str:
        pairs = []
        for i, (y, up) in enumerate(((-12, -17), (8, 6), (24, 30))):
            if broken and side > 0 and i == 1:
                continue
            x0, x1 = w * .6, w + (5 if folded else 13)
            if folded:
                pts = f"M{x0:.1f} {y}L{x1:.1f} {y + 5}L{x0 + 5:.1f} {y + 13}"
            else:
                pts = (f"M{x0:.1f} {y}L{x1:.1f} {y + up * .45:.1f}"
                       f"L{x1 + 7:.1f} {y + up * 1.3:.1f}l4 "
                       f"{3 if up > 0 else -3}")
            pairs.append(f'<path d="{pts}" stroke-width="{3.4 if i else 3}"/>')
        return f'<g transform="scale({side} 1)" {leg}>{"".join(pairs)}</g>'

    def case(side: int) -> str:
        shape = elytron(w, n)
        if ghost:
            return f'<g transform="scale({side} 1)"><path d="{shape}" {ink}/></g>'
        odd = damage == "WRONG" and side > 0
        inner = (f'<path d="{shape}" fill="url(#{uid}g)"/>'
                 f'<g clip-path="url(#{uid}c)">'
                 f'{marks(kind, w, n, mark, odd)}'
                 f'<path d="M{w * .3:.1f} {n * .05:.1f}Q{w * .72:.1f} '
                 f'{n * .2:.1f} {w * .66:.1f} {n * .55:.1f}" stroke="#fff" '
                 f'stroke-opacity=".34" stroke-width="{w * .1:.1f}" '
                 'fill="none" stroke-linecap="round"/></g>'
                 f'<path d="{shape}" fill="none" stroke="{edge}" '
                 'stroke-width="1.6"/>')
        turn = ""
        if broken and side > 0:
            crack = (f'<path d="M{w * .95:.1f} {n * .3:.1f}l-7 5 4 5-9 3 3 6" '
                     'stroke="#f6f8f5" stroke-width="2.2" fill="none" '
                     'stroke-linejoin="round"/>')
            inner += crack
            turn = " rotate(-34)"
        return f'<g transform="scale({side} 1){turn}">{inner}</g>'

    hindwing = ""
    if broken:
        hindwing = (f'<path d="M2 3C{w * 1.1:.1f} {n * .1:.1f} {w * 1.25:.1f} '
                    f'{n * .7:.1f} {w * .75:.1f} {n * 1.12:.1f}C{w * .4:.1f} '
                    f'{n * 1.1:.1f} 4 {n * .7:.1f} 2 3Z" fill="{sheen}" '
                    f'fill-opacity=".38" stroke="{edge}" stroke-width=".8"/>'
                    f'<path d="M4 8Q{w * .7:.1f} {n * .4:.1f} {w * .72:.1f} '
                    f'{n}M4 10Q{w * .4:.1f} {n * .5:.1f} {w * .42:.1f} '
                    f'{n * .98:.1f}" stroke="{edge}" stroke-width=".7" '
                    'stroke-opacity=".7" fill="none"/>')
    fallen = (f'<path d="M{w + 4:.1f} {n + 6:.1f}l9 4 5 9" {leg} '
              'stroke-width="3.2"/>' if broken else "")
    abdomen = "" if ghost else (
        f'<path d="M{-w * .7:.1f} 0H{w * .7:.1f}Q{w * .8:.1f} {n * .7:.1f} 0 '
        f'{n * .96:.1f}Q{-w * .8:.1f} {n * .7:.1f} {-w * .7:.1f} 0Z" '
        f'fill="{edge}"/>')

    pw = w * d.roll(.68, .82)
    fill = ink or (f'fill="url(#{uid}g)" stroke="{edge}" stroke-width="1.6"')
    pronotum = (f'<path d="M{-pw:.1f} -1Q{-pw * 1.12:.1f} -14 {-pw * .6:.1f} '
                f'-21H{pw * .6:.1f}Q{pw * 1.12:.1f} -14 {pw:.1f} -1Q0 4 '
                f'{-pw:.1f} -1Z" {fill}/>')
    hw = pw * .52
    head = (f'<path d="M{-hw:.1f} -21Q{-hw:.1f} -33 0 -34Q{hw:.1f} -33 '
            f'{hw:.1f} -21Z" {ink or f"""fill="{edge}" """}/>')
    eyes = "" if ghost else (
        f'<circle cx="{-hw * .8:.1f}" cy="-26" r="2.3" fill="{sheen}"/>'
        f'<circle cx="{hw * .8:.1f}" cy="-26" r="2.3" fill="{sheen}"/>')
    if folded:
        feel = f"M{hw * .5:.1f} -31Q{hw + 8:.1f} -34 {hw + 6:.1f} -22"
        tip = (hw + 6, -22)
    else:
        feel = f"M{hw * .5:.1f} -32Q{hw + 4:.1f} -44 {hw + 13:.1f} -45"
        tip = (hw + 13, -45)
    antennae = "".join(
        f'<g transform="scale({s} 1)"><path d="{feel}" {leg} '
        f'stroke-width="1.8"/><circle cx="{tip[0]:.1f}" cy="{tip[1]}" '
        f'r="2.4" fill="{edge}"/></g>' for s in (-1, 1))
    front = ""
    if horns == "stag":
        front = "".join(
            f'<path transform="scale({s} 1)" d="M3 -33Q12 -40 8 -50Q3 -47 '
            f'4 -42Q5 -37 1 -33Z" {ink or f"""fill="{edge}" """}/>'
            for s in (-1, 1))
    elif horns == "rhino":
        front = (f'<path d="M-3.4 -32Q-3 -46 3 -53Q3.6 -42 3.4 -32Z" '
                 f'{ink or f"""fill="{edge}" """}/>')

    pin = ('<g transform="translate(9 9)"><path d="M0 0l16 9" '
           'stroke="#000" stroke-opacity=".16" stroke-width="2.4" '
           'stroke-linecap="round"/><circle r="3.9" fill="#dfe5e1" '
           'stroke="#59635d" stroke-width=".8"/><circle cx="-1.2" cy="-1.3" '
           'r="1.2" fill="#fff"/></g>')
    names = (f'role="img" aria-label="{label}"' if label
             else 'aria-hidden="true"')
    return (
        f'<svg class="beetle" viewBox="-60 -62 120 150" {names}>'
        f'<defs><radialGradient id="{uid}g" cx=".36" cy=".24" r=".95">'
        f'<stop offset="0" stop-color="{sheen}"/>'
        f'<stop offset=".45" stop-color="{body}"/>'
        f'<stop offset="1" stop-color="{edge}"/></radialGradient>'
        f'<clipPath id="{uid}c"><path d="{elytron(w, n)}"/></clipPath></defs>'
        f'<g transform="scale({scale:.3f})">'
        f'{legs(-1)}{legs(1)}{fallen}{antennae}{front}{abdomen}{hindwing}'
        f'{case(-1)}{case(1)}{pronotum}{head}{eyes}{pin}</g></svg>')
