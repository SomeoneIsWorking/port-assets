#!/usr/bin/env python3
"""Author the `gamepad-xbox360` glyph set.

The SVGs are CHECKED IN -- they are the resource, and a consumer must never
need this script to get them. It exists so the set stays internally consistent
when it grows: one place holds the palette, the stroke weights and the cell
geometry, so a glyph added next year matches the ones drawn today instead of
being eyeballed against them.

    python3 tools/draw_xbox360.py            # rewrite sets/gamepad-xbox360/
    python3 tools/draw_xbox360.py --check    # fail if the checked-in files differ

Every glyph is drawn in a 72x72 viewBox and is meant to be rasterised into a
SQUARE cell as small as 18x18. That size is the whole design constraint and it
is measured, not assumed -- see `tools/sheet.py` and the README.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sets" / "gamepad-xbox360"

# ---- palette -------------------------------------------------------------
# The 360's own button colours, plus a light body and a dark outline. Light
# fill and dark outline together are what let a glyph survive BOTH a dark HUD
# panel and a bright scene: on a dark background the fill carries it, on a
# light one the outline does.
DARK = "#101010"
LIGHT = "#DCDCDC"
WHITE = "#FFFFFF"
BODY_DARK = "#303030"
STICK_LIGHT = "#BEBEBE"
FACE = {"a": "#5FB13A", "b": "#D13B33", "x": "#2E6DB4", "y": "#E8B21F"}

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72"'
        ' width="72" height="72">\n')
TAIL = "</svg>\n"


def svg(*body: str) -> str:
    return HEAD + "".join("  " + line + "\n" for line in body) + TAIL


# ---- lettering -----------------------------------------------------------
# Letters are round-capped strokes, not filled outlines: a stroke keeps the same
# weight in every letter, and its round ends and joins stay clean when the
# glyph is rasterised small. Each letter is drawn in a box one unit high, as
# segments (x0, y0, x1, y1) and arcs ("arc", cx, cy, r, from, sweep) in
# degrees with y down, so 90 is straight down and the sweep runs clockwise.
LETTERS = {
    "A": (0.8, [(0, 1, 0.4, 0), (0.4, 0, 0.8, 1), (0.14, 0.66, 0.66, 0.66)]),
    "B": (0.78, [(0, 0, 0, 1), (0, 0, 0.48, 0), ("arc", 0.48, 0.25, 0.25, -90, 180),
                 (0.48, 0.5, 0, 0.5), (0, 0.5, 0.53, 0.5),
                 ("arc", 0.53, 0.75, 0.25, -90, 180), (0.53, 1, 0, 1)]),
    "X": (0.8, [(0, 0, 0.8, 1), (0.8, 0, 0, 1)]),
    "Y": (0.8, [(0, 0, 0.4, 0.5), (0.8, 0, 0.4, 0.5), (0.4, 0.5, 0.4, 1)]),
    "L": (0.62, [(0, 0, 0, 1), (0, 1, 0.62, 1)]),
    "T": (0.8, [(0, 0, 0.8, 0), (0.4, 0, 0.4, 1)]),
    "R": (0.78, [(0, 0, 0, 1), (0, 0, 0.5, 0), ("arc", 0.5, 0.26, 0.26, -90, 180),
                 (0.5, 0.52, 0, 0.52), (0.36, 0.52, 0.78, 1)]),
    "S": (0.62, [("arc", 0.31, 0.25, 0.25, 90, 235),
                 ("arc", 0.31, 0.75, 0.25, -90, 235)]),
}
LETTER_GAP = 0.28


def num(v: float) -> str:
    return ("%.2f" % v).rstrip("0").rstrip(".")


def text_path(text: str, cx: float, cy: float, height: float) -> str:
    """The path data of `text` set `height` units high, centred on (cx, cy)."""
    width = sum(LETTERS[c][0] for c in text) + LETTER_GAP * (len(text) - 1)
    x = cx - width * height / 2
    top = cy - height / 2
    d = []
    for c in text:
        for st in LETTERS[c][1]:
            if st[0] == "arc":
                _, ax, ay, r, frm, sweep = st
                a0, a1 = math.radians(frm), math.radians(frm + sweep)
                x0 = x + (ax + r * math.cos(a0)) * height
                y0 = top + (ay + r * math.sin(a0)) * height
                x1 = x + (ax + r * math.cos(a1)) * height
                y1 = top + (ay + r * math.sin(a1)) * height
                d.append("M%s %sA%s %s 0 %d 1 %s %s" % (
                    num(x0), num(y0), num(r * height), num(r * height),
                    1 if sweep > 180 else 0, num(x1), num(y1)))
            else:
                x0, y0, x1, y1 = st
                d.append("M%s %sL%s %s" % (
                    num(x + x0 * height), num(top + y0 * height),
                    num(x + x1 * height), num(top + y1 * height)))
        x += (LETTERS[c][0] + LETTER_GAP) * height
    return "".join(d)


def lettering(text: str, cx: float, cy: float, height: float, weight: float,
              edge: float = 0.0) -> list[str]:
    """White strokes, over a translucent dark edge `edge` wide when asked."""
    d = text_path(text, cx, cy, height)
    out = []
    if edge:
        out.append('<path d="%s" fill="none" stroke="%s" stroke-opacity="0.55" '
                   'stroke-width="%s" stroke-linecap="round" '
                   'stroke-linejoin="round"/>' % (d, "#000000",
                                                  num(weight + 2 * edge)))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" '
               'stroke-linecap="round" stroke-linejoin="round"/>'
               % (d, WHITE, num(weight)))
    return out


# ---- face buttons --------------------------------------------------------
def face(letter: str) -> str:
    return svg(
        '<circle cx="36" cy="36" r="32.2" fill="%s" stroke="%s" '
        'stroke-width="3.4"/>' % (FACE[letter], DARK),
        *lettering(letter.upper(), 36, 36.5, 31.5, 6.2, 1.7))


# ---- shoulders and triggers ----------------------------------------------
# TWO letters, because the platform prints two and because one letter cannot
# say which of the four a prompt means. An earlier version of this set drew a
# single `R` and distinguished bumper from trigger by INVERTING the fill; at
# 18x18 that is not a cue a player can act on, and the report that killed it
# asked whether R meant RB or RT.
# The shape differs too: a low bumper and a taller, rounder trigger still tell apart
# where the letters blur. One outer corner is round, as the button is on the pad.
# `gamepad-flat` cuts its marks out of these same shapes.
BUMPER = {"lb": "M21 15.5h38a5 5 0 0 1 5 5v31a5 5 0 0 1 -5 5h-46a5 5 0 0 1 -5 -5v-23a13 13 0 0 1 13 -13z",
          "rb": "M51 15.5h-38a5 5 0 0 0 -5 5v31a5 5 0 0 0 5 5h46a5 5 0 0 0 5 -5v-23a13 13 0 0 0 -13 -13z"}
TRIGGER = {"lt": "M35 7.8h24.2a5 5 0 0 1 5 5v46.4a5 5 0 0 1 -5 5h-46.4a5 5 0 0 1 -5 -5v-24.2a27.2 27.2 0 0 1 27.2 -27.2z",
           "rt": "M37 7.8h-24.2a5 5 0 0 0 -5 5v46.4a5 5 0 0 0 5 5h46.4a5 5 0 0 0 5 -5v-24.2a27.2 27.2 0 0 0 -27.2 -27.2z"}
SHOULDER_LETTERS = 21
SHOULDER_WEIGHT = 4.8
BUMPER_CENTRE = 36.5
TRIGGER_CENTRE = 38


def shoulder(name: str) -> str:
    shape, centre = ((BUMPER[name], BUMPER_CENTRE) if name in BUMPER
                     else (TRIGGER[name], TRIGGER_CENTRE))
    return svg('<path d="%s" fill="%s" stroke="%s" stroke-width="2.8"/>'
               % (shape, BODY_DARK, LIGHT),
               *lettering(name.upper(), 36, centre, SHOULDER_LETTERS,
                          SHOULDER_WEIGHT))


# ---- menu buttons --------------------------------------------------------
def start() -> str:
    return svg(
        '<circle cx="36" cy="36" r="30" fill="%s" stroke="%s" stroke-width="6"/>'
        % (LIGHT, DARK),
        '<g fill="%s"><rect x="18" y="25" width="36" height="9" rx="4"/>'
        '<rect x="18" y="40" width="36" height="9" rx="4"/></g>' % DARK)


def back() -> str:
    return svg(
        '<circle cx="36" cy="36" r="30" fill="%s" stroke="%s" stroke-width="6"/>'
        % (LIGHT, DARK),
        '<path d="M46 20 L26 36 L46 52 z" fill="%s"/>' % DARK,
        '<rect x="18" y="20" width="7" height="32" rx="3" fill="%s"/>' % DARK)


# The names newer Xbox pads print on the same two buttons.
def menu() -> str:
    return svg(
        '<circle cx="36" cy="36" r="30" fill="%s" stroke="%s" stroke-width="6"/>'
        % (LIGHT, DARK),
        '<g fill="%s"><rect x="19" y="21" width="34" height="6.4" rx="3"/>'
        '<rect x="19" y="32.8" width="34" height="6.4" rx="3"/>'
        '<rect x="19" y="44.6" width="34" height="6.4" rx="3"/></g>' % DARK)


def view() -> str:
    return svg(
        '<circle cx="36" cy="36" r="30" fill="%s" stroke="%s" stroke-width="6"/>'
        % (LIGHT, DARK),
        '<g fill="%s" stroke="%s" stroke-width="5" stroke-linejoin="round">'
        '<rect x="29" y="19" width="22" height="19"/>'
        '<rect x="20" y="31" width="22" height="19"/></g>' % (LIGHT, DARK))


def guide() -> str:
    return svg(
        '<circle cx="36" cy="36" r="30" fill="%s" stroke="%s" stroke-width="6"/>'
        % (LIGHT, DARK),
        '<path d="M36 14 a22 22 0 0 1 0 44 a14 22 0 0 0 0 -44 z" fill="%s"/>'
        % "#5FB13A")


# ---- d-pad ---------------------------------------------------------------
# The named direction is shown by LIGHTING that arm of the cross. The cross
# itself is kept -- a prompt for a d-pad direction has to read as the d-pad,
# not as a bare arrow -- and the lit arm is what says which one. All four
# collapsed to a single unlit cross once, and a screen offering four d-pad
# choices then drew the same picture four times.
CROSS = "M27 8 h18 v19 h19 v18 h-19 v19 h-18 v-19 h-19 v-18 h19 z"
ARM = {"up":    "M28 9 h16 v18 h-16 z",
       "down":  "M28 45 h16 v18 h-16 z",
       "left":  "M9 28 h18 v16 h-18 z",
       "right": "M45 28 h18 v16 h-18 z"}


# An axis ("left or right") lights both of its arms.
AXIS = {"horizontal": ("left", "right"), "vertical": ("up", "down")}


def dpad(direction: str | None) -> str:
    body = ('<path d="%s" fill="%s" stroke="%s" stroke-width="6" '
            'stroke-linejoin="round"/>' % (CROSS, BODY_DARK, LIGHT))
    if direction is None:
        return svg(body)
    return svg(body, *('<path d="%s" fill="%s"/>' % (ARM[d], WHITE)
                       for d in AXIS.get(direction, (direction,))))


# ---- sticks --------------------------------------------------------------
# A stick is the cap seen from above. Click marks the centre; a direction hangs
# a SOLID WEDGE off the side it is pushed -- the same device as the d-pad's lit
# arm, and for the same measured reason. The first version drew the cap
# slightly off-centre inside a dashed travel ring, which at 18x18 rasterised
# into four circles nobody could tell apart.
STICK_WEDGE = {
    "up":    "M36 3 l22 26 h-44 z",
    "down":  "M36 69 l22 -26 h-44 z",
    "left":  "M3 36 l26 -22 v44 z",
    "right": "M69 36 l-26 -22 v44 z",
}
STICK_CAP = {"up": (36, 46), "down": (36, 26), "left": (46, 36),
             "right": (26, 36), "click": (36, 36), "horizontal": (36, 36),
             "vertical": (36, 36)}


# The cap carries its side's letter: the two sticks were one picture, and a
# prompt naming both ("press R3, look around with the left stick") drew the
# same glyph twice.
def stick_letter(side: str, cx: float, cy: float, height: float) -> str:
    return "\n  ".join(lettering(side[0].upper(), cx, cy + 0.3, height,
                                 height * 0.24))


# A stick to push, not click: the cap from above with one letter, or none when
# either stick does. Without a letter the cap is light: a dark one reads as a hole
# on a dark bar. `press` puts an arrow on it for a click of either stick.
def stick_cap(letter: str) -> str:
    return svg(
        '<circle cx="36" cy="36" r="32.2" fill="%s" stroke="%s" '
        'stroke-width="3.4"/>' % (LIGHT, DARK),
        '<circle cx="36" cy="36" r="22.6" fill="%s" stroke="%s" '
        'stroke-width="4.4"/>' % (BODY_DARK if letter else STICK_LIGHT, DARK),
        *(lettering(letter, 36, 36.4, 22, 5.6) if letter else ()))


def stick_press() -> str:
    return svg(
        '<circle cx="36" cy="43" r="25.6" fill="%s" stroke="%s" '
        'stroke-width="3.4"/>' % (LIGHT, DARK),
        '<circle cx="36" cy="43" r="17" fill="%s" stroke="%s" '
        'stroke-width="3.4"/>' % (STICK_LIGHT, DARK),
        '<path d="M29.5 3 h13 v18 h11 L36 42 L18.5 21 h11 z" fill="%s" '
        'stroke="%s" stroke-width="4" stroke-linejoin="round"/>'
        % (WHITE, DARK))


def stick_vertical() -> str:
    return svg(*('<path d="%s" fill="%s" stroke="%s" stroke-width="4" '
                 'stroke-linejoin="round"/>'
                 % (STICK_WEDGE[d], WHITE, BODY_DARK) for d in AXIS["vertical"]),
               '<circle cx="36" cy="36" r="13" fill="%s" stroke="%s" '
               'stroke-width="6"/>' % (BODY_DARK, LIGHT))


def stick(side: str, what: str) -> str:
    if what == "click":                          # the cap, its ring, its name
        return svg(
            '<circle cx="36" cy="36" r="32.2" fill="%s" stroke="%s" '
            'stroke-width="3.4"/>' % (BODY_DARK, LIGHT),
            '<circle cx="36" cy="36" r="23.6" fill="none" stroke="%s" '
            'stroke-width="3.4"/>' % "#8A8A8A",
            *lettering(side.upper(), 36, 36.5, 20, 4.6))
    cx, cy = STICK_CAP[what]
    cap = ('<circle cx="%d" cy="%d" r="16" fill="%s" stroke="%s" '
           'stroke-width="6"/>' % (cx, cy, BODY_DARK, LIGHT))
    if what in AXIS:                             # both wedges, the cap between
        return svg(*('<path d="%s" fill="%s" stroke="%s" stroke-width="4" '
                     'stroke-linejoin="round"/>'
                     % (STICK_WEDGE[d], WHITE, BODY_DARK) for d in AXIS[what]),
                   '<circle cx="36" cy="36" r="13" fill="%s" stroke="%s" '
                   'stroke-width="6"/>' % (BODY_DARK, LIGHT),
                   stick_letter(side, 36, 36, 11))
    return svg('<path d="%s" fill="%s" stroke="%s" stroke-width="4" '
               'stroke-linejoin="round"/>'
               % (STICK_WEDGE[what], WHITE, BODY_DARK), cap,
               stick_letter(side, cx, cy, 14))


# ---- the set -------------------------------------------------------------
def build() -> dict[str, str]:
    out: dict[str, str] = {}
    for letter in ("a", "b", "x", "y"):
        out["face_" + letter] = face(letter)
    for name in ("lb", "rb", "lt", "rt"):
        out[name] = shoulder(name)
    out["start"] = start()
    out["back"] = back()
    out["guide"] = guide()
    out["menu"] = menu()
    out["view"] = view()
    out["stick"] = stick_cap("")
    out["stick_l"] = stick_cap("L")
    out["stick_r"] = stick_cap("R")
    out["stick_press"] = stick_press()
    out["stick_vertical"] = stick_vertical()
    out["dpad"] = dpad(None)
    for d in ("up", "down", "left", "right", "horizontal", "vertical"):
        out["dpad_" + d] = dpad(d)
    for side in ("ls", "rs"):
        out[side] = stick(side, "click")
        for d in ("up", "down", "left", "right", "horizontal", "vertical"):
            out["%s_%s" % (side, d)] = stick(side, d)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="compare against the checked-in files, write nothing")
    args = ap.parse_args()

    glyphs = build()
    OUT.mkdir(parents=True, exist_ok=True)
    differ, wrote = [], 0
    for name, body in sorted(glyphs.items()):
        path = OUT / (name + ".svg")
        old = path.read_text() if path.is_file() else None
        if old == body:
            continue
        if args.check:
            differ.append(name)
            continue
        path.write_text(body, encoding="ascii")
        wrote += 1

    if args.check:
        extra = sorted(p.stem for p in OUT.glob("*.svg")
                       if p.stem not in glyphs)
        if differ or extra:
            print("draw_xbox360 --check: %d glyph(s) differ from this script "
                  "(%s), %d checked-in file(s) it does not author (%s)"
                  % (len(differ), ", ".join(differ) or "none",
                     len(extra), ", ".join(extra) or "none"), file=sys.stderr)
            return 1
        print("draw_xbox360 --check: all %d glyph(s) match the checked-in set"
              % len(glyphs))
        return 0

    manifest = OUT / "set.json"
    manifest.write_text(json.dumps({
        "name": "gamepad-xbox360",
        "description": "Xbox 360 controller button glyphs, drawn for cells as "
                       "small as 18x18",
        "authored_by": "tools/draw_xbox360.py",
        "glyphs": sorted(glyphs),
    }, indent=2) + "\n", encoding="ascii")
    print("wrote %d changed glyph(s) of %d into %s"
          % (wrote, len(glyphs), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
