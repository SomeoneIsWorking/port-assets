#!/usr/bin/env python3
"""Author the `gamepad-playstation` glyph set.

It has the names of `gamepad-xbox360`, by where a button sits (`face_a` is the lowest one, the cross),
so a consumer changes the set and nothing else. The d-pad and the sticks are that set's own drawings:
both pads have the same ones. What differs is drawn here, in the same box, weights and tones.

    python3 tools/draw_playstation.py            # rewrite sets/gamepad-playstation/
    python3 tools/draw_playstation.py --check    # fail if the checked-in files differ
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import draw_xbox360 as pad

ROOT = Path(__file__).resolve().parent.parent
SET = "gamepad-playstation"
OUT = ROOT / "sets" / SET

# The four marks, in the colours players know them by, light enough for the dark button.
MARKS = {
    "a": ("#8DB4F2", "M22.5 22.5L49.5 49.5M49.5 22.5L22.5 49.5"),
    "b": ("#FF6B6B", "M52 36A16 16 0 1 1 20 36A16 16 0 1 1 52 36Z"),
    "x": ("#F29AC8", "M22 22H50V50H22Z"),
    "y": ("#4FD6A8", "M36 17.5L53.5 47.5H18.5Z"),
}
MARK_WEIGHT = 6.6

# In the strokes of the shared lettering.
pad.LETTERS.update({
    "1": (0.3, [(0, 0.2, 0.3, 0), (0.3, 0, 0.3, 1)]),
    "2": (0.6, [("arc", 0.3, 0.29, 0.29, 180, 215), (0.54, 0.46, 0, 1), (0, 1, 0.6, 1)]),
    "3": (0.56, [("arc", 0.28, 0.25, 0.25, 200, 250), ("arc", 0.28, 0.75, 0.25, -90, 250)]),
    "P": (0.76, [(0, 0, 0, 1), (0, 0, 0.48, 0), ("arc", 0.48, 0.28, 0.28, -90, 180), (0.48, 0.56, 0, 0.56)]),
})
SHOULDERS = {"lb": "L1", "rb": "R1", "lt": "L2", "rt": "R2"}
CLICKS = {"ls": "L3", "rs": "R3"}


def disc() -> str:
    return ('<circle cx="36" cy="36" r="32.2" fill="%s" stroke="%s" stroke-width="3.4"/>'
            % (pad.BODY_DARK, pad.LIGHT))


def stroke(d: str, colour: str, weight: float) -> str:
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" '
            'stroke-linejoin="round"/>' % (d, colour, pad.num(weight)))


def face(name: str) -> str:
    colour, mark = MARKS[name]
    return pad.svg(disc(), stroke(mark, colour, MARK_WEIGHT))


def shoulder(name: str) -> str:
    shape, centre = ((pad.BUMPER[name], pad.BUMPER_CENTRE) if name in pad.BUMPER
                     else (pad.TRIGGER[name], pad.TRIGGER_CENTRE))
    return pad.svg('<path d="%s" fill="%s" stroke="%s" stroke-width="2.8"/>' % (shape, pad.BODY_DARK, pad.LIGHT),
                   *pad.lettering(SHOULDERS[name], 36, centre, pad.SHOULDER_LETTERS, pad.SHOULDER_WEIGHT))


def click(side: str) -> str:
    return pad.svg(disc(),
                   '<circle cx="36" cy="36" r="23.6" fill="none" stroke="#8A8A8A" stroke-width="3.4"/>',
                   *pad.lettering(CLICKS[side], 36, 36.5, 20, 4.6))


# The two small upright buttons beside the touch pad. The mark printed above each is drawn inside it, larger than
# life: above it, both were a smudge at 18x18. Lines are Options, rays Create, an arrow out of a tray Share.
SMALL_BUTTON = '<rect x="12.5" y="3.8" width="47" height="64.4" rx="21" fill="%s" stroke="%s" stroke-width="3.4"/>'
LINES = "M24.5 25H47.5M24.5 36H47.5M24.5 47H47.5"
RAYS = "M36 21V34M22.5 28L28.5 39M49.5 28L43.5 39M29 50H43"
SHARE = "M36 41V20M28 27.5L36 19.5L44 27.5M24.5 41V51.5H47.5V41"


def small(mark: str) -> str:
    return pad.svg(SMALL_BUTTON % (pad.BODY_DARK, pad.LIGHT), stroke(mark, pad.WHITE, 5))


def touchpad() -> str:
    """The wide pad itself, with the spot a finger presses."""
    return pad.svg('<path d="M9 15.5h54a5 5 0 0 1 5 5l-4.5 31a6 6 0 0 1 -6 5h-43a6 6 0 0 1 -6 -5l-4.5 -31a5 5 0 0 1 5 -5z" '
                   'fill="%s" stroke="%s" stroke-width="3.4"/>' % (pad.BODY_DARK, pad.LIGHT),
                   '<circle cx="36" cy="35.5" r="11" fill="none" stroke="%s" stroke-width="3.6"/>' % pad.WHITE,
                   '<circle cx="36" cy="35.5" r="4.6" fill="%s"/>' % pad.WHITE)


def home() -> str:
    return pad.svg(disc(), *pad.lettering("PS", 36, 36.5, 24, 5.2))


def build() -> dict[str, str]:
    out = pad.build()
    for name in MARKS:
        out["face_" + name] = face(name)
    for name in SHOULDERS:
        out[name] = shoulder(name)
    for side in CLICKS:
        out[side] = click(side)
    # Newer pads print other names on the same two buttons; here both names are one picture.
    out["start"] = out["menu"] = small(LINES)
    out["back"] = out["view"] = small(RAYS)
    out["guide"] = home()
    # What only these pads have: Create's name and mark on the older ones, and the touch pad's click.
    out["share"] = small(SHARE)
    out["touchpad"] = touchpad()
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare against the checked-in files, write nothing")
    check = parser.parse_args().check
    files = {name + ".svg": body for name, body in build().items()}
    files["set.json"] = json.dumps({
        "name": SET,
        "description": "PlayStation controller button glyphs under gamepad-xbox360's names, drawn for cells as small as 18x18",
        "authored_by": "tools/draw_playstation.py",
        "glyphs": sorted(build()),
    }, indent=2) + "\n"
    there = {path.name: path.read_text() for path in OUT.glob("*")} if OUT.is_dir() else {}
    differ = sorted(name for name in files.keys() | there.keys() if files.get(name) != there.get(name))
    if check:
        if differ:
            print("draw_playstation --check: differ from this script: %s" % ", ".join(differ), file=sys.stderr)
            return 1
        print("draw_playstation --check: all %d files match" % len(files))
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (OUT / name).write_text(body, encoding="ascii")
    print("wrote %d files into %s" % (len(files), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
