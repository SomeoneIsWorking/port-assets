#!/usr/bin/env python3
"""Author sets/gamepad-picture: a controller seen level from the front, shaded,
and one layer per button that shows it lit.

    python3 tools/draw_gamepad_picture.py [--check]

Every file shares one viewBox, so a consumer draws `gamepad` and lays the layer of
the button it points at over it, cropped or whole. Positions are millimetres of
the real pad (153 wide) from its middle and its top, scaled by MM.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sets" / "gamepad-picture"

WIDTH, HEIGHT = 600, 432
MM = 3.66
MIDDLE, TOP = 300.0, 26.0

LEFT_STICK = (-41.5, 34.0)
RIGHT_STICK = (20.5, 56.0)
DPAD = (-20.5, 56.0)
FACE = (41.5, 34.0)
FACE_STEP = 10.6
FACE_RADIUS = 5.7
WELL = 13.2
CAP = 9.0
GUIDE = (0.0, 18.8)
VIEW = (-10.0, 34.0)
MENU = (10.0, 34.0)

LIT = "#FFB21E"
LIT_PALE = "#FFF0B8"
LIT_DEEP = "#F07A00"

LETTERS = {
    "a": ("M-3.1 3.6 L0 -3.8 L3.1 3.6 M-2 1.3 H2", (0, 1), "#7ED348"),
    "b": ("M-2.3 -3.7 V3.7 H0.7 A2 2 0 0 0 0.7 -0.2 H-2.3 "
          "M0.4 -0.2 A1.75 1.75 0 0 0 0.4 -3.7 H-2.3", (1, 0), "#FF5A4E"),
    "x": ("M-2.7 -3.7 L2.7 3.7 M2.7 -3.7 L-2.7 3.7", (-1, 0), "#4FA8FF"),
    "y": ("M-2.9 -3.7 L0 0.2 L2.9 -3.7 M0 0.2 V3.7", (0, -1), "#FFD23C"),
}
DIRECTIONS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def n(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".") if value else "0"


def at(place: tuple[float, float]) -> tuple[float, float]:
    return MIDDLE + place[0] * MM, TOP + place[1] * MM


def path(commands: str, side: int = 1) -> str:
    """Path data in millimetres from the middle and top -> viewBox units;
    `side` -1 mirrors it to the other hand."""
    out: list[str] = []
    axis = 0
    for token in commands.split():
        if token.isalpha():
            out.append(token)
            axis = 0
        else:
            value = float(token)
            out.append(n(MIDDLE + side * value * MM if axis == 0
                         else TOP + value * MM))
            axis ^= 1
    return " ".join(out)


def both(commands: str, paint: str) -> str:
    return "\n".join(f'  <path d="{path(commands, side)}" {paint}/>'
                     for side in (-1, 1))


def circle(place: tuple[float, float], radius: float, paint: str) -> str:
    x, y = at(place)
    return f'  <circle cx="{n(x)}" cy="{n(y)}" r="{n(radius * MM)}" {paint}/>'


# The matte face, its right half down from the visor and back to the middle.
FACE_HALF = ("L 17 27.6 C 20.5 27.6 22.2 25.6 23.6 22 L 27 13.4 "
             "C 28.4 10 30.6 8.6 34.4 8.8 C 46 9.4 56 12.6 61.4 20.4 "
             "C 66.6 28 70.4 44 73.2 60 C 75.4 72 77 85 76 93.6 "
             "C 75 102 70 107 62.6 106.2 C 55.4 105.4 51.4 98.6 47.6 91.4 "
             "C 43.4 83.4 39.4 75.4 30 75.4")
TRIGGER = ("M 33.6 6 C 34.6 -2 38.6 -6 44.6 -5.4 C 53 -4.6 58.6 1.6 61.6 13 "
           "L 60 16 L 36 9 Z")
BUMPER = ("M 22.6 10.4 C 24.6 5.4 28.6 3 35 3 C 48 2.8 58.4 7 63.4 15.6 "
          "C 65.6 19.4 65.6 23.4 63.6 24.2 C 62.8 22.6 62.2 21.6 61.4 20.4 "
          "C 56 12.6 46 9.4 34.4 8.8 C 30.6 8.6 28.4 10 27 13.4 L 24.6 19.4 Z")
BUMPER_SHINE = ("M 27.4 7 C 29.4 5.2 31.8 4.6 35.4 4.6 C 46 4.4 55 7.4 60.4 13.8 "
                "C 54 9.2 45.4 7 35 6.8 C 32 6.8 29.6 6.8 27.4 7 Z")
VISOR = ("M -24.8 18.8 L -22.6 10.4 C -21.6 6.6 -20 5.2 -16 4.8 "
         "C -6 3.9 6 3.9 16 4.8 C 20 5.2 21.6 6.6 22.6 10.4 L 24.8 18.8 "
         "L 23.6 22 C 22.2 25.6 20.5 27.6 17 27.6 "
         "L -17 27.6 C -20.5 27.6 -22.2 25.6 -23.6 22 Z")


def mirrored_face() -> str:
    """The whole face: the right half drawn on, the left half drawn back."""
    right = path("M 0 27.6 " + FACE_HALF + " L 0 75.4")
    left = path("M 0 27.6 " + FACE_HALF + " L 0 75.4", -1)
    return right + " Z " + left + " Z"


def rim() -> str:
    """The face's outline without the seam down its middle."""
    return " ".join(path("M 0 27.6 " + FACE_HALF + " L 0 75.4", side)
                    for side in (-1, 1))


def gradient(name: str, stops: str, line: str = 'x1="0" y1="0" x2="0" y2="1"',
             units: str = "") -> str:
    parts = "".join(f'<stop offset="{stop.split(":")[0]}" '
                    f'stop-color="{stop.split(":")[1]}"'
                    + (f' stop-opacity="{stop.split(":")[2]}"'
                       if stop.count(":") == 2 else "") + "/>"
                    for stop in stops.split())
    return f'    <linearGradient id="{name}" {line}{units}>{parts}</linearGradient>'


def radial(name: str, stops: str, where: str = "") -> str:
    parts = "".join(f'<stop offset="{stop.split(":")[0]}" '
                    f'stop-color="{stop.split(":")[1]}"'
                    + (f' stop-opacity="{stop.split(":")[2]}"'
                       if stop.count(":") == 2 else "") + "/>"
                    for stop in stops.split())
    return f'    <radialGradient id="{name}" {where}>{parts}</radialGradient>'


DEFS = "\n".join([
    "  <defs>",
    gradient("face", "0:#8D929B 0.28:#6A6E77 0.62:#484B53 1:#2B2D33"),
    radial("shoulder", "0:#D5DAE2:0.5 0.5:#AEB4BE:0.16 1:#8D929B:0"),
    radial("palm", "0:#0C0D10:0.55 1:#0C0D10:0"),
    gradient("gloss", "0:#5D626B 0.35:#2C2E34 1:#131418"),
    gradient("trigger", "0:#7B8089 0.4:#474A52 1:#1D1F24"),
    gradient("shine", "0:#FFFFFF:0.62 1:#FFFFFF:0.08"),
    gradient("dish", "0:#23252A 0.55:#4A4D55 1:#8B9099"),
    gradient("pit", "0:#08090B 1:#24262B"),
    radial("cap", "0:#2A2C31 0.62:#3B3E45 1:#5B5F68", 'cy="0.62"'),
    gradient("capedge", "0:#8E939C 0.5:#3A3D44 1:#191A1E"),
    gradient("cross", "0:#5A5E67 0.45:#2E3036 1:#17181C"),
    radial("button", "0:#3A3D44 0.7:#1B1C20 1:#0B0C0E", 'cy="0.32"'),
    radial("guide", "0:#FFFFFF 0.6:#E3E7EC 1:#A7ADB7", 'cy="0.35"'),
    gradient("lit", f"0:{LIT_PALE} 0.45:{LIT} 1:{LIT_DEEP}"),
    '    <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">'
    '<feGaussianBlur stdDeviation="5"/></filter>',
    "  </defs>",
])


def svg(body: list[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} '
            f'{HEIGHT}" width="{WIDTH}" height="{HEIGHT}">\n{DEFS}\n'
            + "\n".join(body) + "\n</svg>\n")


EDGE = 'stroke="#101114" stroke-width="2.2" stroke-linejoin="round"'


def dish(place: tuple[float, float], radius: float) -> list[str]:
    """The ring a stick or the d-pad sits in: lit from above, so its near
    lip is bright and its far wall dark."""
    return [circle(place, radius, 'fill="url(#dish)"'),
            circle(place, radius - 1.1, 'fill="url(#pit)"')]


def stick(place: tuple[float, float], push: tuple[int, int] = (0, 0),
          lit: bool = False) -> list[str]:
    x, y = place[0] + 2.7 * push[0], place[1] + 2.7 * push[1]
    out = dish(place, WELL)
    out.append(circle((x, y + 1.3), CAP + 0.5, 'fill="#000000" opacity="0.55"'))
    edge = "url(#lit)" if lit else "url(#capedge)"
    out.append(circle((x, y), CAP, f'fill="{edge}" stroke="#0B0C0E" '
                                   'stroke-width="1.4"'))
    out.append(circle((x, y), CAP - (1.9 if lit else 1.5), 'fill="url(#cap)"'))
    out.append(circle((x, y), CAP - 3.4, 'fill="none" stroke="#6D727B" '
                                         'stroke-width="1" opacity="0.55"'))
    return out


def cross(place: tuple[float, float], arm: float = 9.6,
          half: float = 3.2) -> str:
    x, y = at(place)
    a, h = arm * MM, half * MM
    return (f"M{n(x - h)} {n(y - a)} h{n(2 * h)} v{n(a - h)} h{n(a - h)} "
            f"v{n(2 * h)} h{n(h - a)} v{n(a - h)} h{n(-2 * h)} v{n(h - a)} "
            f"h{n(h - a)} v{n(-2 * h)} h{n(a - h)} Z")


def pad_button(name: str, lit: bool = False) -> list[str]:
    strokes, (dx, dy), colour = LETTERS[name]
    place = (FACE[0] + FACE_STEP * dx, FACE[1] + FACE_STEP * dy)
    x, y = at(place)
    scale = f'transform="translate({n(x)} {n(y)}) scale({MM})"'
    out = [circle(place, FACE_RADIUS + 0.7, 'fill="url(#dish)"')]
    if lit:
        out.append(circle(place, FACE_RADIUS, f'fill="{colour}" '
                                              'stroke="#FFFFFF" stroke-width="2"'))
        out.append(f'  <path d="{strokes}" {scale} fill="none" stroke="#15161A" '
                   'stroke-width="1.7" stroke-linecap="round" '
                   'stroke-linejoin="round"/>')
        return out
    out.append(circle(place, FACE_RADIUS, 'fill="url(#button)" '
                                          'stroke="#08090B" stroke-width="1.2"'))
    out.append(f'  <path d="{strokes}" {scale} fill="none" stroke="{colour}" '
               'stroke-width="1.5" stroke-linecap="round" '
               'stroke-linejoin="round"/>')
    shine_y = y - 0.5 * FACE_RADIUS * MM
    out.append(f'  <ellipse cx="{n(x)}" cy="{n(shine_y)}" '
               f'rx="{n(0.62 * FACE_RADIUS * MM)}" '
               f'ry="{n(0.3 * FACE_RADIUS * MM)}" fill="#FFFFFF" opacity="0.13"/>')
    return out


def small_button(which: str, lit: bool = False) -> list[str]:
    place = VIEW if which == "view" else MENU
    x, y = at(place)
    ink = "#15161A" if lit else "#E4E7EC"
    marks = {"menu": "M-1.7 -1.3 H1.7 M-1.7 0 H1.7 M-1.7 1.3 H1.7",
             "view": "M-1.9 -1.7 H0.7 V0.6 H-1.9 Z M0.7 -0.5 H1.9 V1.8 H-0.7 V0.6"}
    return [circle(place, 3.9, 'fill="url(#dish)"'),
            circle(place, 3.4, ('fill="url(#lit)" stroke="#FFFFFF" '
                                'stroke-width="1.4"') if lit
                   else 'fill="url(#button)" stroke="#08090B" stroke-width="1"'),
            f'  <path d="{marks[which]}" transform="translate({n(x)} {n(y)}) '
            f'scale({MM})" fill="none" stroke="{ink}" stroke-width="0.6" '
            'stroke-linejoin="round"/>']


def pad() -> str:
    left, right = at((-46, 21)), at((46, 21))
    body = [
        both(TRIGGER, f'fill="url(#trigger)" {EDGE}'),
        both(BUMPER, f'fill="url(#gloss)" {EDGE}'),
        both(BUMPER_SHINE, 'fill="url(#shine)" opacity="0.7"'),
        f'  <path d="{path(VISOR)}" fill="url(#gloss)" {EDGE}/>',
        f'  <path d="{path("M -20.4 8.4 C -19.6 6.8 -18.4 6.4 -15.6 6.2 C -6 5.4 6 5.4 15.6 6.2 C 18.4 6.4 19.6 6.8 20.4 8.4 C 13 9.4 -13 9.4 -20.4 8.4 Z")}" '
        'fill="url(#shine)" opacity="0.6"/>',
        f'  <path d="{mirrored_face()}" fill="url(#face)"/>',
    ]
    for x, y in (left, right):
        body.append(f'  <ellipse cx="{n(x)}" cy="{n(y)}" rx="100" ry="62" '
                    'fill="url(#shoulder)" clip-path="url(#body)"/>')
    for side in (-1, 1):
        x, y = at((side * 52, 104))
        body.append(f'  <ellipse cx="{n(x)}" cy="{n(y)}" rx="105" ry="95" '
                    'fill="url(#palm)" clip-path="url(#body)"/>')
    # The seam where the grip's back half starts, and the light on its edge.
    seam = ("M 72.4 62 C 74 73 75 85 74 92.6 C 73 99.6 69 104.2 62.8 103.6 "
            "C 57 103 53.6 97 50 90.2 C 45.4 81.6 41 72.6 30 72.6 L 0 72.6")
    body.append(both(seam, 'fill="none" stroke="#000000" stroke-width="1.4" '
                           'opacity="0.42"'))
    body.append(f'  <path d="{rim()}" fill="none" {EDGE}/>')
    light = ("M 28.9 13.6 C 29.8 11 31.6 10.2 34.6 10.4 C 45.6 11 55 14 60 21.4 "
             "C 65 28.8 68.8 44.4 71.6 60")
    body.append(both(light, 'fill="none" stroke="#EEF1F5" stroke-width="1.6" '
                            'stroke-linecap="round" opacity="0.55"'))
    body.append(circle(GUIDE, 6.6, 'fill="#08090B"'))
    body.append(circle(GUIDE, 5.8, 'fill="url(#guide)"'))
    body.append(circle(GUIDE, 3.7, 'fill="none" stroke="#9AA0AA" '
                                   'stroke-width="1.4" opacity="0.7"'))
    body += stick(LEFT_STICK) + stick(RIGHT_STICK)
    body += dish(DPAD, WELL)
    body.append(f'  <path d="{cross(DPAD)}" fill="url(#cross)" stroke="#08090B" '
                'stroke-width="2" stroke-linejoin="round"/>')
    body.append(f'  <path d="{cross(DPAD, 8.6, 2.2)}" fill="none" '
                'stroke="#8A8F98" stroke-width="1.1" stroke-linejoin="round" '
                'opacity="0.55"/>')
    for name in LETTERS:
        body += pad_button(name)
    body += small_button("view") + small_button("menu")
    clip = (f'  <clipPath id="body"><path d="{mirrored_face()}"/></clipPath>')
    return svg([clip, *body])


def glow(shape: str) -> str:
    return (f'  <g filter="url(#glow)" fill="{LIT}" stroke="{LIT}" '
            f'stroke-width="9" stroke-linejoin="round" opacity="0.95">\n'
            f'  {shape.strip()}\n  </g>')


def lit_shoulder(commands: str, side: int, over: str | None = None) -> str:
    shape = f'<path d="{path(commands, side)}"/>'
    body = [glow(shape),
            f'  <path d="{path(commands, side)}" fill="url(#lit)" {EDGE}/>']
    if over:
        body.append(f'  <path d="{path(over, side)}" fill="url(#gloss)" {EDGE}/>')
    else:
        body.append(f'  <path d="{path(BUMPER_SHINE, side)}" '
                    'fill="url(#shine)" opacity="0.7"/>')
    return svg(body)


def lit_stick(place: tuple[float, float], push: tuple[int, int]) -> str:
    body = [glow(circle(place, WELL, "")), *stick(place, push, True)]
    if push != (0, 0):
        x, y = at((place[0] + push[0] * 18.4, place[1] + push[1] * 18.4))
        turn = {(0, -1): 0, (1, 0): 90, (0, 1): 180, (-1, 0): 270}[push]
        body.append(f'  <path transform="translate({n(x)} {n(y)}) rotate({turn}) '
                    f'scale({MM})" d="M0 -3.2 L4.6 2.2 H-4.6 Z" fill="url(#lit)" '
                    'stroke="#101114" stroke-width="0.6" stroke-linejoin="round"/>')
    return svg(body)


def lit_dpad(push: tuple[int, int]) -> str:
    x, y = at(DPAD)
    turn = {(0, -1): 0, (1, 0): 90, (0, 1): 180, (-1, 0): 270}[push]
    a, h = 9.6 * MM, 3.2 * MM
    arm = f"M{n(-h)} {n(-a)} H{n(h)} V{n(-h)} L0 0 L{n(-h)} {n(-h)} Z"
    place = f'transform="translate({n(x)} {n(y)}) rotate({turn})"'
    return svg([glow(f'<path {place} d="{arm}"/>'),
                f'  <path {place} d="{arm}" fill="url(#lit)" {EDGE}/>'])


def drawings() -> dict[str, str]:
    out = {"gamepad": pad(),
           "lt": lit_shoulder(TRIGGER, -1, BUMPER),
           "rt": lit_shoulder(TRIGGER, 1, BUMPER),
           "lb": lit_shoulder(BUMPER, -1), "rb": lit_shoulder(BUMPER, 1),
           "ls": lit_stick(LEFT_STICK, (0, 0)),
           "rs": lit_stick(RIGHT_STICK, (0, 0))}
    for name, push in DIRECTIONS.items():
        out[f"ls_{name}"] = lit_stick(LEFT_STICK, push)
        out[f"rs_{name}"] = lit_stick(RIGHT_STICK, push)
        out[f"dpad_{name}"] = lit_dpad(push)
    for name, (_, (dx, dy), _colour) in LETTERS.items():
        place = (FACE[0] + FACE_STEP * dx, FACE[1] + FACE_STEP * dy)
        out[f"face_{name}"] = svg([glow(circle(place, FACE_RADIUS, "")),
                                   *pad_button(name, True)])
    for which, place in (("back", VIEW), ("start", MENU)):
        out[which] = svg([glow(circle(place, 3.4, "")),
                          *small_button("view" if which == "back" else "menu",
                                        True)])
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = drawings()
    manifest = {"name": "gamepad-picture",
                "description": "A controller from the front, shaded, and a layer "
                               "per button that shows it lit; one viewBox",
                "authored_by": "tools/draw_gamepad_picture.py",
                "glyphs": sorted(files)}
    wanted = {f"{name}.svg": text for name, text in files.items()}
    wanted["set.json"] = json.dumps(manifest, indent=2) + "\n"
    if args.check:
        stale = [name for name, text in wanted.items()
                 if not (OUT / name).is_file()
                 or (OUT / name).read_text(encoding="utf-8") != text]
        if stale:
            print("gamepad-picture: stale " + ", ".join(stale), file=sys.stderr)
            return 1
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in wanted.items():
        (OUT / name).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
