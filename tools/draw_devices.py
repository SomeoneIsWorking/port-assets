#!/usr/bin/env python3
"""Author generic keyboard and gamepad device icons.

These identify an input-device column; individual button prompts continue to use the
keyboard and gamepad-xbox360 sets. Both icons use the shared 72-unit cell and remain legible
at the library's 18-pixel minimum.

    python3 tools/draw_devices.py
    python3 tools/draw_devices.py --check
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sets" / "devices"
INK = "#101014"
LIGHT = "#F0F0F2"
PAD_DARK = "#2E2A2C"


def svg(*body: str) -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72" '
            'width="72" height="72">\n'
            + "".join("  " + line + "\n" for line in body)
            + "</svg>\n")


def keyboard() -> str:
    keys = []
    for y, start, count in ((28, 9, 8), (37, 12, 7)):
        for index in range(count):
            keys.append('<rect x="%d" y="%d" width="5" height="5" rx="1"/>'
                        % (start + index * 7, y))
    return svg(
        '<path d="M8 21 H64 Q67 21 68 25 L70 53 Q70 58 65 58 H7 '
        'Q2 58 2 53 L4 25 Q5 21 8 21 Z" fill="%s" stroke="%s" '
        'stroke-width="5" stroke-linejoin="round"/>' % (LIGHT, INK),
        '<g fill="%s">%s</g>' % (INK, "".join(keys)),
        '<rect x="9" y="46" width="8" height="5" rx="1" fill="%s"/>' % INK,
        '<rect x="21" y="46" width="30" height="5" rx="2" fill="%s"/>' % INK,
        '<rect x="55" y="46" width="8" height="5" rx="1" fill="%s"/>' % INK)


# The label pad: the level pad's outline with only what 18 pixels can show.
LABEL_STICKS = ((63, 104, 18), (159, 142, 17))
LABEL_CROSS = (98, 142)
LABEL_FACE = ((188, 126, "#5DB836"), (207, 107, "#EE4B40"),
              (169, 107, "#3F8FEA"), (188, 88, "#F2B91D"))


def gamepad() -> str:
    """A light controller with its four buttons in their colours."""
    body = ['<g transform="translate(36 36) scale(0.262) translate(-128 -148)">',
            '<path d="%s" fill="%s" stroke="%s" stroke-width="14" '
            'stroke-linejoin="round"/>' % (front_shell(), LIGHT, INK)]
    body += ['<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (x, y, r, INK)
             for x, y, r in LABEL_STICKS]
    body.append('<path d="%s" fill="%s"/>' % (cross(*LABEL_CROSS, 19, 7), INK))
    body += ['<circle cx="%d" cy="%d" r="10.5" fill="%s"/>' % (x, y, colour)
             for x, y, colour in LABEL_FACE]
    return svg(*body, '</g>')


# The level pad, in a 256-unit space with x = 128 its middle: the left half of
# the outline, mirrored for the right one.
FRONT_LEFT = ((128, 68), ((112, 68), (100, 68), (88, 67)),
              ((68, 65), (45, 67), (33, 87)), ((21, 108), (10, 152), (6, 186)),
              ((3, 215), (12, 231), (29, 231)), ((45, 231), (53, 216), (61, 202)),
              ((69, 187), (78, 180), (94, 180)), ((106, 180), (118, 180), (128, 180)))
FRONT_STICKS = ((61, 101), (160, 132))
FRONT_CROSS = (96, 132)
FRONT_FACE = ((193, 118, "A", "#7BC94F"), (210, 101, "B", "#EE5A50"),
              (176, 101, "X", "#4F9BEA"), (193, 84, "Y", "#F6C83A"))
FRONT_CENTRE = ((108, 100), (148, 100))
FRONT_LETTER = {"A": "M-3.4 4 L0 -4 L3.4 4 M-2.2 1.6 H2.2",
                "B": "M-2.6 -4 V4 H0.6 A2.1 2.1 0 0 0 0.6 -0.2 H-2.6 M0.4 -0.2 "
                     "A1.9 1.9 0 0 0 0.4 -4 H-2.6",
                "X": "M-3 -4 L3 4 M3 -4 L-3 4",
                "Y": "M-3.2 -4 L0 0.2 L3.2 -4 M0 0.2 V4"}


def front_shell() -> str:
    start, *curves = FRONT_LEFT
    path = "M%g %g" % start
    for curve in curves:
        path += " C" + " ".join("%g %g" % point for point in curve)
    points = [start] + [point for curve in curves for point in curve]
    back = [(256 - x, y) for x, y in reversed(points)][1:]
    for i in range(0, len(back), 3):
        path += " C" + " ".join("%g %g" % point for point in back[i:i + 3])
    return path + " Z"


def cross(x: float, y: float, arm: float, half: float) -> str:
    long = arm - half
    return ("M%g %g h%g v%g h%g v%g h-%g v%g h-%g v-%g h-%g v-%g h%g Z" % (
        x - half, y - arm, 2 * half, long, long, 2 * half, long, long,
        2 * half, long, long, 2 * half, long))


def gamepad_front() -> str:
    """An Xbox controller level, in flat greys with thin even lines, for a help
    page whose lines point at its buttons (128 pixels and up)."""
    line = 'stroke="%s" stroke-width="1.5"' % PAD_DARK
    bumper = ("M31 92 C38 70 56 58 79 57.5 C90 57.3 96 59 99 63 L101 69 "
              "L70 76 Z")
    body = ['<g transform="scale(0.28125)" stroke-linejoin="round" '
            'stroke-linecap="round">',
            '<path d="%s" fill="%s" %s/>' % (bumper, PAD_DARK, line),
            '<path transform="matrix(-1 0 0 1 256 0)" d="%s" fill="%s" %s/>'
            % (bumper, PAD_DARK, line),
            '<path d="%s" fill="#9B9CA0" %s/>' % (front_shell(), line),
            '<path d="M92 67.4 C96 78 101 84 112 84 H144 C155 84 160 78 164 67.4" '
            'fill="none" %s/>' % line]
    for x, y in FRONT_STICKS:
        body += ['<circle cx="%g" cy="%g" r="20" fill="none" %s/>' % (x, y, line),
                 '<circle cx="%g" cy="%g" r="16.5" fill="%s"/>' % (x, y + 1, PAD_DARK),
                 '<circle cx="%g" cy="%g" r="14" fill="#545457"/>' % (x, y - 1.5)]
    x, y = FRONT_CROSS
    body += ['<circle cx="%g" cy="%g" r="20" fill="none" %s/>' % (x, y, line),
             '<path d="%s" fill="%s" %s/>' % (cross(*FRONT_CROSS, 15, 5.2), PAD_DARK, line)]
    for x, y, letter, colour in FRONT_FACE:
        body += ['<circle cx="%g" cy="%g" r="9.2" fill="%s"/>' % (x, y, PAD_DARK),
                 '<path transform="translate(%g %g)" d="%s" fill="none" stroke="%s" '
                 'stroke-width="2"/>' % (x, y, FRONT_LETTER[letter], colour)]
    for x, y in FRONT_CENTRE:
        body.append('<circle cx="%g" cy="%g" r="6.2" fill="%s"/>' % (x, y, PAD_DARK))
    (vx, vy), (mx, my) = FRONT_CENTRE
    body += ['<path d="M%g %g h3.8 v3.8 h-3.8 z M%g %g h3.8 v3.8" fill="none" '
             'stroke="%s" stroke-width="1"/>' % (vx - 2.9, vy - 0.9, vx - 0.9, vy - 2.9, LIGHT),
             '<path d="M%g %g h6 m-6 2.8 h6 m-6 2.8 h6" fill="none" stroke="%s" '
             'stroke-width="1.1"/>' % (mx - 3, my - 2.8, LIGHT),
             '<circle cx="128" cy="76" r="5.6" fill="%s"/>' % LIGHT,
             '<circle cx="128" cy="76" r="5.6" fill="none" %s/>' % line,
             '<rect x="123" y="109" width="10" height="4.6" rx="2.3" fill="%s"/>' % PAD_DARK,
             '</g>']
    return svg(*body)


def gamepad_flat() -> str:
    """Its silhouette in white, the buttons cut out."""
    def hole(x: float, y: float, r: float) -> str:
        return "M%.4g %.4g a%s %s 0 1 0 %s 0 a%s %s 0 1 0 -%s 0 Z" % (
            x - r, y, r, r, 2 * r, r, r, 2 * r)
    holes = [hole(x, y, 13) for x, y in FRONT_STICKS]
    holes += [hole(x, y, 7.6) for x, y, _, _ in FRONT_FACE]
    return svg('<path transform="scale(0.28125)" d="%s" fill="#FFFFFF" '
               'fill-rule="evenodd"/>'
               % " ".join([front_shell(), cross(*FRONT_CROSS, 15, 5.2), *holes]))


def build() -> dict[str, str]:
    return {"keyboard": keyboard(), "gamepad": gamepad(),
            "gamepad_front": gamepad_front(), "gamepad_flat": gamepad_flat()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    icons = build()
    OUT.mkdir(parents=True, exist_ok=True)
    different = []
    wrote = 0
    for name, body in sorted(icons.items()):
        path = OUT / (name + ".svg")
        old = path.read_text() if path.is_file() else None
        if old == body:
            continue
        if args.check:
            different.append(name)
        else:
            path.write_text(body, encoding="ascii")
            wrote += 1
    if args.check:
        if different:
            print("draw_devices --check: generated SVG differs: " + ", ".join(different),
                  file=sys.stderr)
            return 1
        print("draw_devices --check: all %d icons match" % len(icons))
        return 0
    (OUT / "set.json").write_text(json.dumps({
        "name": "devices",
        "description": "Generic keyboard and gamepad icons for device labels",
        "authored_by": "tools/draw_devices.py",
        "glyphs": sorted(icons),
    }, indent=2) + "\n", encoding="ascii")
    print("wrote %d changed icon(s) of %d into %s" % (wrote, len(icons), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
