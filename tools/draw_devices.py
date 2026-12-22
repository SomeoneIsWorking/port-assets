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


def gamepad() -> str:
    return svg(
        '<path d="M19 23 C12 23 8 29 6 39 L4 51 C3 58 7 63 13 62 '
        'Q16 61 20 57 L27 51 Q31 48 36 48 Q41 48 45 51 L52 57 '
        'Q56 61 59 62 C65 63 69 58 68 51 L66 39 C64 29 60 23 53 23 '
        'C47 23 43 27 36 27 C29 27 25 23 19 23 Z" fill="%s" '
        'stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (LIGHT, INK),
        '<path d="M14 35 h6 v-6 h6 v6 h6 v6 h-6 v6 h-6 v-6 h-6 z" fill="%s"/>' % INK,
        '<circle cx="52" cy="31" r="3.5" fill="%s"/>' % INK,
        '<circle cx="60" cy="39" r="3.5" fill="%s"/>' % INK,
        '<circle cx="44" cy="39" r="3.5" fill="%s"/>' % INK,
        '<circle cx="52" cy="47" r="3.5" fill="%s"/>' % INK,
        '<rect x="34" y="34" width="5" height="3" rx="1.5" fill="%s"/>' % INK)


def gamepad_body() -> str:
    """The controller without its buttons, for a consumer that lays the prompt
    glyphs over it: room for two sticks, a d-pad, four face buttons and
    Back/Start, with the shoulders' row clear above it."""
    return svg(
        '<path d="M18 21 C11 21 7 27 5.5 37 L3.5 53 C2.5 61 6 66 12 65 '
        'Q16 64 19 60 L23 56 Q25 54 29 54 H43 Q47 54 49 56 L53 60 '
        'Q56 64 60 65 C66 66 69.5 61 68.5 53 L66.5 37 C65 27 61 21 54 21 '
        'C49 21 46 23.5 42 23.5 H30 C26 23.5 23 21 18 21 Z" fill="%s" '
        'stroke="%s" stroke-width="5" stroke-linejoin="round"/>' % (LIGHT, INK))


PAD_SHELL = ("M19 17.5 C11 17.5 8 23 6 32 L2.6 49 C1.4 57 5 62 11 60.6 "
             "Q15 59.6 18 55 L23 48.6 Q25.4 46 29 46 H43 Q46.6 46 49 48.6 L54 55 "
             "Q57 59.6 61 60.6 C67 62 70.6 57 69.4 49 L66 32 C64 23 61 17.5 53 17.5 "
             "C48 17.5 46 19.5 42 19.5 H30 C26 19.5 24 17.5 19 17.5 Z")
PAD_CROSS = ("M26 34.4 h3.6 v2.8 h2.8 v3.6 h-2.8 v2.8 h-3.6 v-2.8 h-2.8 "
             "v-3.6 h2.8 z")


def gamepad_picture() -> str:
    """An Xbox controller in colour, tilted, as a cartoon drawing: for a menu
    picture of the controller, not for a label (it needs about 64 pixels)."""
    return pad("translate(37.6 38.4) rotate(12) scale(0.94) translate(-36 -36)",
               "#E9EBEE", "#A9AEB8")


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


def front_cross(arm: float, half: float) -> str:
    x, y = FRONT_CROSS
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
             '<path d="%s" fill="%s" %s/>' % (front_cross(15, 5.2), PAD_DARK, line)]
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
               % " ".join([front_shell(), front_cross(15, 5.2), *holes]))


def pad(transform: str, shell: str, shade: str) -> str:
    line = 'stroke="%s" stroke-width="1.6"' % INK
    face = []
    for x, y, colour, dark in ((54, 32.6, "#6CC644", "#3F7F25"),
                               (59.4, 27.2, "#E0463C", "#8E241D"),
                               (48.6, 27.2, "#3F86D8", "#21528C"),
                               (54, 21.8, "#F4C430", "#A67C10")):
        face.append('<circle cx="%s" cy="%s" r="3.1" fill="%s" stroke="%s" '
                    'stroke-width="1.2"/>' % (x, round(y + 0.9, 1), dark, INK))
        face.append('<circle cx="%s" cy="%s" r="2.5" fill="%s"/>' % (x, y, colour))

    def stick(x: float, y: float) -> list[str]:
        return ['<circle cx="%s" cy="%s" r="7" fill="%s" %s/>' % (x, y, shade, line),
                '<circle cx="%s" cy="%s" r="4.9" fill="#4A4E57" %s/>' % (x, y - 0.8, line),
                '<circle cx="%s" cy="%s" r="2.9" fill="#7C828E"/>' % (x, y - 1.4)]

    return svg(
        '<g transform="%s">' % transform,
        # shoulders, behind the shell
        '<path d="M12 21 Q13 14.5 20 14 Q26 14 27.5 20 Z" fill="#4A4E57" %s '
        'stroke-linejoin="round"/>' % line,
        '<path d="M60 21 Q59 14.5 52 14 Q46 14 44.5 20 Z" fill="#4A4E57" %s '
        'stroke-linejoin="round"/>' % line,
        # the shell, then the shaded lower side of the grips and middle
        '<path d="%s" fill="%s" stroke="%s" stroke-width="2" '
        'stroke-linejoin="round"/>' % (PAD_SHELL, shell, INK),
        '<path d="M4 50 C3.2 56.4 6 60 10.8 59 Q14 58.2 17 54 L22 47.6 '
        'Q24.6 44.8 29 44.8 H43 Q47.4 44.8 50 47.6 L55 54 Q58 58.2 61.2 59 '
        'C66 60 68.8 56.4 68 50 Q65 55.4 61 54 Q58 52.8 55 48.4 L52.4 44.8 '
        'Q49.6 41.4 44 41.4 H28 Q22.4 41.4 19.6 44.8 L17 48.4 Q14 52.8 11 54 '
        'Q7 55.4 4 50 Z" fill="%s"/>' % shade,
        *stick(18.6, 28),
        *stick(43.6, 39.4),
        # d-pad
        '<circle cx="27.8" cy="39" r="6.6" fill="%s" %s/>' % (shade, line),
        '<path d="%s" fill="#4A4E57" stroke="%s" stroke-width="0.9" '
        'stroke-linejoin="round"/>' % (PAD_CROSS, INK),
        *face,
        # Back, Guide, Start
        '<circle cx="35.4" cy="27.6" r="3.9" fill="#C9CDD4" %s/>' % line,
        '<circle cx="35.4" cy="27.6" r="1.7" fill="#6CC644"/>',
        '<rect x="27.6" y="26.6" width="2.8" height="2" rx="1" fill="%s"/>' % INK,
        '<rect x="40.2" y="26.6" width="2.8" height="2" rx="1" fill="%s"/>' % INK,
        '</g>')


def build() -> dict[str, str]:
    return {"keyboard": keyboard(), "gamepad": gamepad(),
            "gamepad_body": gamepad_body(),
            "gamepad_picture": gamepad_picture(),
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
