#!/usr/bin/env python3
"""Takes the kenney-* and zacksly-* sets from their authors' packs, the pictures unchanged.

Kenney's Input Prompts (https://kenney.nl/assets/input-prompts, CC0) and Zacksly's Button Icons and Controls for Xbox Series,
PS5 and Switch (https://zacksly.itch.io, CC BY 3.0; the three packs unpacked in one folder). Writes each set's SVGs under the
names the other sets use, a set.json and the pack's licence. With --check it writes nothing and exits 1 when they differ.

    python3 tools/import_kenney.py [--pack zacksly] <unpacked pack>
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import pathlib
import string

SETS = pathlib.Path(__file__).resolve().parent.parent / "sets"
WAYS = ("up", "down", "left", "right", "horizontal", "vertical")
UNLETTERED_STICK = {"stick": "generic_stick", "stick_press": "generic_stick_press", "stick_vertical": "generic_stick_vertical"}


def pad(make: str) -> dict[str, str]:
    names = {"dpad": f"{make}_dpad"} | {f"dpad_{way}": f"{make}_dpad_{way}" for way in WAYS}
    for side in "lr":
        names |= {f"{side}s": f"{make}_stick_{side}_press", f"stick_{side}": f"{make}_stick_{side}"}
        names |= {f"{side}s_{way}": f"{make}_stick_{side}_{way}" for way in WAYS}
    return names


def faces(make: str, marks: tuple[str, str, str, str]) -> dict[str, str]:
    return {f"face_{place}": f"{make}_button_color_{mark}" for place, mark in zip("abxy", marks)}


CONTENTS = {
    "kenney-xbox": ("Xbox controller", pad("xbox") | UNLETTERED_STICK | faces("xbox", ("a", "b", "x", "y")) | {
        "lb": "xbox_lb", "rb": "xbox_rb", "lt": "xbox_lt", "rt": "xbox_rt", "menu": "xbox_button_menu", "view": "xbox_button_view",
        "share": "xbox_button_share", "guide": "xbox_guide"}),
    "kenney-playstation": ("PlayStation controller", pad("playstation") | UNLETTERED_STICK | faces("playstation", ("cross", "circle", "square", "triangle")) | {
        "lb": "playstation_trigger_l1", "rb": "playstation_trigger_r1", "lt": "playstation_trigger_l2", "rt": "playstation_trigger_r2",
        "menu": "playstation5_button_options", "view": "playstation5_button_create", "touchpad": "playstation5_touchpad"}),
    # By where a button sits, as the other sets: face_a is the bottom one, B on these controllers.
    "kenney-nintendo": ("Nintendo Switch controller", pad("switch") | UNLETTERED_STICK | {
        f"face_{place}": f"switch_button_{letter}" for place, letter in zip("abxy", "bayx")} | {
        "lb": "switch_button_l", "rb": "switch_button_r", "lt": "switch_button_zl", "rt": "switch_button_zr",
        "menu": "switch_button_plus", "view": "switch_button_minus", "guide": "switch_button_home"}),
    "kenney-steamdeck": ("Steam Deck", pad("steamdeck") | UNLETTERED_STICK | {
        f"face_{letter}": f"steamdeck_button_{letter}" for letter in "abxy"} | {
        "lb": "steamdeck_button_l1", "rb": "steamdeck_button_r1", "lt": "steamdeck_button_l2", "rt": "steamdeck_button_r2",
        "menu": "steamdeck_button_options", "view": "steamdeck_button_view", "guide": "steamdeck_button_guide"}),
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
            ("numpad_plus", "numpad_plus"), ("win", "win"), ("command", "command"), ("option", "option"), ("fn", "function"),
            ("printscreen", "printscreen"), ("scroll_lock", "scroll_lock"), ("pause", "pause"), ("numlock", "numlock"),
            ("any", "any"), ("return", "return"), ("plus", "plus"), ("asterisk", "asterisk"), ("caret", "caret"), ("colon", "colon"),
            ("exclamation", "exclamation"), ("question", "question"), ("quote", "quote"), ("underscore", "underscore"),
            ("less", "bracket_less"), ("greater", "bracket_greater"))},
        "mouse": "mouse",
        **{f"mouse_{name}": f"mouse_{button}" for name, button in (
            ("left", "left"), ("right", "right"), ("middle", "scroll"), ("wheel_up", "scroll_up"),
            ("wheel_down", "scroll_down"), ("wheel", "scroll_vertical"), ("move", "move"),
            ("horizontal", "horizontal"), ("vertical", "vertical"), ("back", "side_back"), ("forward", "side_forward"))},
        **{f"arrow_{way}": f"keyboard_arrow_{way}" for way in ("up", "down", "left", "right")}}),
}


def zacksly_sticks(names: dict[str, str]) -> dict[str, str]:
    for side, word in (("l", "Left Stick"), ("r", "Right Stick")):
        names |= {f"{side}s": f"{word} Click", f"stick_{side}": word, f"{side}s_horizontal": f"{word} Left-Right",
                  f"{side}s_vertical": f"{word} Up-Down"}
        names |= {f"{side}s_{way}": f"{word} {way.title()}" for way in ("up", "down", "left", "right")}
    return names


def zacksly_pad(product: str, dpad: str, buttons: dict[str, str]) -> dict[str, str]:
    names = {"dpad": dpad} | {f"dpad_{way}": f"{dpad} {way.title()}" for way in ("up", "down", "left", "right")}
    return {glyph: f"{product}/Buttons Full Solid/White/SVG/{source}" for glyph, source in (zacksly_sticks(names) | buttons).items()}


@dataclasses.dataclass(frozen=True)
class Pack:
    author: str
    licence: str
    look: str
    contents: dict[str, tuple[str, dict[str, str]]]
    # The licence file of each set; one for the whole pack where a set is not named.
    licence_files: dict[str, str] = dataclasses.field(default_factory=dict)


XBOX, PLAYSTATION, SWITCH = (f"{make} Button Icons and Controls" for make in ("Xbox Series", "PS5", "Switch"))
PACKS = {
    "kenney": Pack("Kenney (www.kenney.nl)", "CC0 1.0", "glyphs of Kenney's Input Prompts, flat, with the marks cut out", CONTENTS),
    "zacksly": Pack("Zacksly (https://zacksly.itch.io)", "CC BY 3.0",
                    "glyphs of Zacksly's Button Icons and Controls, white, with the marks cut out", {
        "zacksly-xbox": ("Xbox controller", zacksly_pad(XBOX, "D-Pad", {
            "face_a": "A", "face_b": "B", "face_x": "X", "face_y": "Y", "lb": "Left Bumper", "rb": "Right Bumper",
            "lt": "Left Trigger", "rt": "Right Trigger", "menu": "Menu", "view": "View", "share": "Share", "guide": "Home"})),
        "zacksly-playstation": ("PlayStation 5 controller", zacksly_pad(PLAYSTATION, "D-Pad", {
            "face_a": "Cross", "face_b": "Circle", "face_x": "Square", "face_y": "Triangle", "lb": "L1", "rb": "R1", "lt": "L2",
            "rt": "R2", "menu": "Options", "view": "Create", "touchpad": "Touch Pad Press", "guide": "Home"})),
        "zacksly-nintendo": ("Nintendo Switch controller", zacksly_pad(SWITCH, "Pro D-Pad", {
            "face_a": "B", "face_b": "A", "face_x": "Y", "face_y": "X", "lb": "L", "rb": "R", "lt": "ZL", "rt": "ZR",
            "menu": "Plus", "view": "Minus", "guide": "Home", "capture": "Capture"})),
    }, {"zacksly-xbox": f"{XBOX}/LICENSE.txt", "zacksly-playstation": f"{PLAYSTATION}/LICENSE.txt",
        "zacksly-nintendo": f"{SWITCH}/LICENSE.txt"}),
}


class Unpacked:
    """The files of an unpacked pack, found by name or by the end of their path."""

    def __init__(self, folder: pathlib.Path) -> None:
        self.folder = folder
        self.files: dict[str, list[pathlib.Path]] = {}
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                self.files.setdefault(path.name, []).append(path)

    def read(self, source: str) -> bytes:
        for path in self.files.get(source.rsplit("/", 1)[-1], []):
            # The first folder wins: Kenney's Switch 2 folder repeats names of the Switch one.
            if path.as_posix().endswith(f"/{source}"):
                return path.read_bytes()
        raise SystemExit(f"{self.folder} has no {source}")


def build(pack: Pack, folder: pathlib.Path) -> dict[pathlib.Path, bytes]:
    unpacked = Unpacked(folder)
    files = {}
    for name, (what, glyphs) in pack.contents.items():
        for glyph, source in glyphs.items():
            files[SETS / name / f"{glyph}.svg"] = unpacked.read(f"{source}.svg")
        manifest = {"name": name, "description": f"{what} {pack.look}", "author": pack.author, "licence": pack.licence,
                    "authored_by": "tools/import_kenney.py", "glyphs": sorted(glyphs)}
        files[SETS / name / "set.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
        files[SETS / name / "LICENSE.txt"] = unpacked.read(pack.licence_files.get(name, "License.txt")).replace(b"\r\n", b"\n")
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pack", choices=PACKS, default="kenney", help="whose pack it is (default: kenney)")
    parser.add_argument("folder", type=pathlib.Path, help="the folder the pack was unpacked in")
    parser.add_argument("--check", action="store_true", help="only compare")
    arguments = parser.parse_args()
    differs = False
    for path, content in build(PACKS[arguments.pack], arguments.folder).items():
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
