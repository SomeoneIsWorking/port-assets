#!/usr/bin/env python3
"""Author the `gamepad-flat` glyph set.

Xbox buttons in one colour: a white shape with its mark cut out of it, for a game that
tints its prompts or draws them on any background. The letters and the
shoulder shapes are those of `gamepad-xbox360`.

    python3 tools/draw_flat_prompts.py            # rewrite sets/gamepad-flat/
    python3 tools/draw_flat_prompts.py --check    # fail if the checked-in files differ
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from draw_xbox360 import (AXIS, BUMPER, BUMPER_CENTRE, HEAD, SHOULDER_LETTERS, SHOULDER_WEIGHT, STICK_CAP, STICK_WEDGE,
                          TAIL, TRIGGER, TRIGGER_CENTRE, WHITE, text_path)

OUT = Path(__file__).resolve().parent.parent / "sets" / "gamepad-flat"

DISC = '<circle cx="36" cy="36" r="28.2"/>'
CROSS = ("M29 8h14a2.5 2.5 0 0 1 2.5 2.5v16h16a2.5 2.5 0 0 1 2.5 2.5v14a2.5 2.5 0 0 1 -2.5 2.5h-16v16"
         "a2.5 2.5 0 0 1 -2.5 2.5h-14a2.5 2.5 0 0 1 -2.5 -2.5v-16h-16a2.5 2.5 0 0 1 -2.5 -2.5v-14"
         "a2.5 2.5 0 0 1 2.5 -2.5h16v-16a2.5 2.5 0 0 1 2.5 -2.5z")
ARROW = {"up": "M36 12l7 11h-14z", "down": "M36 60l7 -11h-14z",
         "left": "M12 36l11 -7v14z", "right": "M60 36l-11 -7v14z"}
DIRECTIONS = {"dpad": (), "dpad_up": ("up",), "dpad_down": ("down",), "dpad_left": ("left",),
              "dpad_right": ("right",), "dpad_horizontal": ("left", "right"), "dpad_vertical": ("up", "down"),
              "dpad_all": ("up", "down", "left", "right")}


def cut(shape: str, *marks: str) -> str:
    """The shape in white without its marks."""
    if not marks:
        return HEAD + '  <g fill="%s">%s</g>\n' % (WHITE, shape) + TAIL
    return (HEAD + '  <mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="72" height="72">\n'
            '    <rect width="72" height="72" fill="#FFFFFF"/>\n'
            + "".join("    " + mark + "\n" for mark in marks) + "  </mask>\n"
            '  <g fill="%s" mask="url(#cut)">%s</g>\n' % (WHITE, shape) + TAIL)


def letters(text: str, cy: float, height: float, weight: float, cx: float = 36) -> str:
    return ('<path d="%s" fill="none" stroke="#000000" stroke-width="%s" stroke-linecap="round" '
            'stroke-linejoin="round"/>' % (text_path(text, cx, cy, height), weight))


def path(data: str) -> str:
    return '<path d="%s"/>' % data


def bars() -> str:
    return "".join('<rect x="21" y="%s" width="30" height="5" rx="2" fill="#000000"/>' % y
                   for y in (23, 33.5, 44))


def windows() -> str:
    return ('<rect x="29.5" y="21.5" width="21" height="17" rx="1.5" fill="none" stroke="#000000" stroke-width="4"/>'
            '<rect x="21.5" y="31.5" width="21" height="17" rx="1.5" fill="#FFFFFF" stroke="#000000" stroke-width="4"/>')


def ring(cx: float, cy: float, radius: float, width: float) -> str:
    return ('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="#000000" stroke-width="%s"/>'
            % (cx, cy, radius, width))


def stick(name: str, weight: float, height: float) -> str:
    """A stick's cap from above: a rim, and the letters in it."""
    return cut(DISC, ring(36, 36, 22.6, 2.6), letters(name, 36, height, weight))


def pushed(letter: str, direction: str) -> str:
    """The cap with a wedge on the side it is pushed to, on both for an axis."""
    cx, cy = STICK_CAP[direction]
    radius, height = (13, 13) if direction in AXIS else (16.5, 17)
    wedges = "".join(path(STICK_WEDGE[side]) for side in AXIS.get(direction, (direction,)))
    cap = '<circle cx="%s" cy="%s" r="%s"/>' % (cx, cy, radius)
    return cut(wedges + cap, ring(cx, cy, radius + 2, 4), letters(letter, cy, height, height * 0.22, cx))


def glyphs() -> dict[str, str]:
    out = {"face_" + name: cut(DISC, letters(name.upper(), 36, 26, 5)) for name in "abxy"}
    out |= {name: cut(path(shape), letters(name.upper(), BUMPER_CENTRE, SHOULDER_LETTERS, SHOULDER_WEIGHT))
            for name, shape in BUMPER.items()}
    out |= {name: cut(path(shape), letters(name.upper(), TRIGGER_CENTRE, SHOULDER_LETTERS, SHOULDER_WEIGHT))
            for name, shape in TRIGGER.items()}
    out |= {"menu": cut(DISC, bars()), "view": cut(DISC, windows())}
    out |= {name: cut(path(CROSS), *('<path d="%s" fill="#000000"/>' % ARROW[lit] for lit in arms))
            for name, arms in DIRECTIONS.items()}
    for side in "LR":
        out["stick_" + side.lower()] = stick(side, 4.8, 20)
        out[side.lower() + "s"] = stick(side + "S", 4, 16)
        out |= {side.lower() + "s_" + direction: pushed(side, direction) for direction in STICK_CAP if direction != "click"}
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare instead of writing; exits 1 on a difference")
    check = parser.parse_args().check
    files = {name + ".svg": text for name, text in glyphs().items()}
    files["set.json"] = json.dumps(
        {"name": "gamepad-flat",
         "description": "Xbox buttons as one white shape with the mark cut out, for prompts a game tints itself",
         "authored_by": "tools/draw_flat_prompts.py", "glyphs": sorted(glyphs())}, indent=2) + "\n"
    if check:
        wrong = [name for name, text in files.items()
                 if not (OUT / name).is_file() or (OUT / name).read_text() != text]
        for name in wrong:
            print("differs: " + name, file=sys.stderr)
        return 1 if wrong else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_text(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
