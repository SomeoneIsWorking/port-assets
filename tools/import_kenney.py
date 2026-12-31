#!/usr/bin/env python3
"""Takes the kenney-* sets from Kenney's Input Prompts pack (https://kenney.nl/assets/input-prompts, CC0), unchanged.

Reads the unpacked pack and writes sets/kenney-xbox, sets/kenney-playstation, sets/kenney-nintendo and sets/kenney-keyboard:
its SVGs under the names the other sets use, a set.json and the pack's licence. With --check it writes nothing and exits 1 when they differ.

    python3 tools/import_kenney.py <unpacked pack>
"""

from __future__ import annotations

import argparse
import json
import pathlib
import string

SETS = pathlib.Path(__file__).resolve().parent.parent / "sets"
WAYS = ("up", "down", "left", "right", "horizontal", "vertical")


def pad(make: str) -> dict[str, str]:
    names = {"dpad": f"{make}_dpad"} | {f"dpad_{way}": f"{make}_dpad_{way}" for way in WAYS}
    for side in "lr":
        names |= {f"{side}s": f"{make}_stick_{side}_press", f"stick_{side}": f"{make}_stick_{side}"}
        names |= {f"{side}s_{way}": f"{make}_stick_{side}_{way}" for way in WAYS}
    return names


def faces(make: str, marks: tuple[str, str, str, str]) -> dict[str, str]:
    return {f"face_{place}": f"{make}_button_color_{mark}" for place, mark in zip("abxy", marks)}


CONTENTS = {
    "kenney-xbox": ("Xbox controller", pad("xbox") | faces("xbox", ("a", "b", "x", "y")) | {
        "lb": "xbox_lb", "rb": "xbox_rb", "lt": "xbox_lt", "rt": "xbox_rt", "menu": "xbox_button_menu", "view": "xbox_button_view",
        "share": "xbox_button_share", "guide": "xbox_guide"}),
    "kenney-playstation": ("PlayStation controller", pad("playstation") | faces("playstation", ("cross", "circle", "square", "triangle")) | {
        "lb": "playstation_trigger_l1", "rb": "playstation_trigger_r1", "lt": "playstation_trigger_l2", "rt": "playstation_trigger_r2",
        "menu": "playstation5_button_options", "view": "playstation5_button_create", "touchpad": "playstation5_touchpad"}),
    # By where a button sits, as the other sets: face_a is the bottom one, B on these controllers.
    "kenney-nintendo": ("Nintendo Switch controller", pad("switch") | {
        f"face_{place}": f"switch_button_{letter}" for place, letter in zip("abxy", "bayx")} | {
        "lb": "switch_button_l", "rb": "switch_button_r", "lt": "switch_button_zl", "rt": "switch_button_zr",
        "menu": "switch_button_plus", "view": "switch_button_minus", "guide": "switch_button_home"}),
    "kenney-keyboard": ("Keyboard and mouse, the letters in the picture,", {
        **{f"key_{key}": f"keyboard_{key}" for key in string.ascii_lowercase + string.digits},
        **{f"key_{name}": f"keyboard_{key}" for name, key in (
            ("enter", "enter"), ("esc", "escape"), ("shift", "shift"), ("ctrl", "ctrl"), ("alt", "alt"), ("tab", "tab"),
            ("space", "space"), ("backspace", "backspace"))},
        **{f"key_f{number}": f"keyboard_f{number}" for number in range(1, 13)},
        **{f"key_{name}": f"keyboard_{key}" for name, key in (
            ("capslock", "capslock"), ("insert", "insert"), ("delete", "delete"), ("home", "home"), ("end", "end"),
            ("page_up", "page_up"), ("page_down", "page_down"), ("minus", "minus"), ("equals", "equals"),
            ("bracket_open", "bracket_open"), ("bracket_close", "bracket_close"), ("backslash", "slash_back"),
            ("semicolon", "semicolon"), ("apostrophe", "apostrophe"), ("backtick", "tilde"), ("comma", "comma"),
            ("period", "period"), ("slash", "slash_forward"), ("numpad_enter", "numpad_enter"),
            ("numpad_plus", "numpad_plus"))},
        **{f"mouse_{name}": f"mouse_{button}" for name, button in (
            ("left", "left"), ("right", "right"), ("middle", "scroll"), ("wheel_up", "scroll_up"),
            ("wheel_down", "scroll_down"), ("back", "side_back"), ("forward", "side_forward"))},
        **{f"arrow_{way}": f"keyboard_arrow_{way}" for way in ("up", "down", "left", "right")}}),
}


def build(pack: pathlib.Path) -> dict[pathlib.Path, bytes]:
    found = {path.name: path for path in sorted(pack.rglob("*")) if path.is_file()}
    files = {}
    for name, (what, glyphs) in CONTENTS.items():
        for glyph, source in glyphs.items():
            if f"{source}.svg" not in found:
                raise SystemExit(f"{pack} has no {source}.svg")
            files[SETS / name / f"{glyph}.svg"] = found[f"{source}.svg"].read_bytes()
        manifest = {"name": name, "description": f"{what} glyphs of Kenney's Input Prompts, flat, with the marks cut out",
                    "author": "Kenney (www.kenney.nl)", "licence": "CC0 1.0", "authored_by": "tools/import_kenney.py",
                    "glyphs": sorted(glyphs)}
        files[SETS / name / "set.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
        files[SETS / name / "LICENSE.txt"] = found["License.txt"].read_bytes().replace(b"\r\n", b"\n")
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pack", type=pathlib.Path, help="the folder the pack was unpacked in")
    parser.add_argument("--check", action="store_true", help="only compare")
    arguments = parser.parse_args()
    differs = False
    for path, content in build(arguments.pack).items():
        if path.is_file() and path.read_bytes() == content:
            continue
        differs = True
        if arguments.check:
            print(f"differs: {path.relative_to(SETS)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    return int(differs and arguments.check)


if __name__ == "__main__":
    raise SystemExit(main())
