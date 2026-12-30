#!/usr/bin/env python3
"""Author the `gamepad-nintendo` and `gamepad-steamdeck` glyph sets.

Both have the names of `gamepad-xbox360`, by where a button sits, so on Nintendo's pads `face_a`, the
lowest button, is lettered B. Dark buttons with white letters, on the shapes `draw_playstation.py` uses.

    python3 tools/draw_lettered_pads.py            # rewrite both sets
    python3 tools/draw_lettered_pads.py --check    # fail if the checked-in files differ
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

import draw_playstation as dark
import draw_xbox360 as pad

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = "tools/draw_lettered_pads.py"

pad.LETTERS["Z"] = (0.7, [(0, 0, 0.7, 0), (0.7, 0, 0, 1), (0, 1, 0.7, 1)])

PLUS = "M36 20V52M20 36H52"
MINUS = "M20 36H52"
HOUSE = "M18 36L36 20L54 36M24 34V52H48V34"
MENU = "M22 25H50M22 36H50M22 47H50"
VIEW = "M30 21H52V41H30ZM42 41V51H20V31H30"


@dataclass(frozen=True)
class Pad:
    description: str
    faces: dict[str, str]
    shoulders: dict[str, str]
    clicks: dict[str, str]
    start: str
    back: str
    guide: str


PADS = {
    "gamepad-nintendo": Pad(
        "Nintendo Switch controller button glyphs under gamepad-xbox360's names, drawn for cells as small as 18x18",
        {"a": "B", "b": "A", "x": "Y", "y": "X"}, {"lb": "L", "rb": "R", "lt": "ZL", "rt": "ZR"},
        {"ls": "L", "rs": "R"}, PLUS, MINUS, HOUSE),
    "gamepad-steamdeck": Pad(
        "Steam Deck button glyphs under gamepad-xbox360's names, drawn for cells as small as 18x18",
        {"a": "A", "b": "B", "x": "X", "y": "Y"}, {"lb": "L1", "rb": "R1", "lt": "L2", "rt": "R2"},
        {"ls": "L3", "rs": "R3"}, MENU, VIEW, HOUSE),
}


def marked(mark: str) -> str:
    return pad.svg(dark.disc(), dark.stroke(mark, pad.WHITE, 6))


def shoulder(name: str, text: str) -> str:
    shape, centre = ((pad.BUMPER[name], pad.BUMPER_CENTRE) if name in pad.BUMPER
                     else (pad.TRIGGER[name], pad.TRIGGER_CENTRE))
    return pad.svg('<path d="%s" fill="%s" stroke="%s" stroke-width="2.8"/>' % (shape, pad.BODY_DARK, pad.LIGHT),
                   *pad.lettering(text, 36, centre, pad.SHOULDER_LETTERS, pad.SHOULDER_WEIGHT))


def click(text: str) -> str:
    return pad.svg(dark.disc(), '<circle cx="36" cy="36" r="23.6" fill="none" stroke="#8A8A8A" stroke-width="3.4"/>',
                   *pad.lettering(text, 36, 36.5, 20, 4.6))


def build(kind: Pad) -> dict[str, str]:
    out = pad.build()
    for name, letter in kind.faces.items():
        out["face_" + name] = pad.svg(dark.disc(), *pad.lettering(letter, 36, 36.5, 31.5, 6.2))
    for name, text in kind.shoulders.items():
        out[name] = shoulder(name, text)
    for name, text in kind.clicks.items():
        out[name] = click(text)
    out["start"] = out["menu"] = marked(kind.start)
    out["back"] = out["view"] = marked(kind.back)
    out["guide"] = marked(kind.guide)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare against the checked-in files, write nothing")
    check = parser.parse_args().check
    failed = False
    for name, kind in PADS.items():
        glyphs = build(kind)
        files = {glyph + ".svg": body for glyph, body in glyphs.items()}
        files["set.json"] = json.dumps({"name": name, "description": kind.description, "authored_by": SCRIPT,
                                        "glyphs": sorted(glyphs)}, indent=2) + "\n"
        folder = ROOT / "sets" / name
        there = {path.name: path.read_text() for path in folder.glob("*")} if folder.is_dir() else {}
        differ = sorted(file for file in files.keys() | there.keys() if files.get(file) != there.get(file))
        if check:
            failed = failed or bool(differ)
            print("%s: %s" % (name, "differs: " + ", ".join(differ) if differ else "all %d files match" % len(files)),
                  file=sys.stderr if differ else sys.stdout)
            continue
        folder.mkdir(parents=True, exist_ok=True)
        for file, body in files.items():
            (folder / file).write_text(body, encoding="ascii")
        print("wrote %d files into %s" % (len(files), folder.relative_to(ROOT)))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
