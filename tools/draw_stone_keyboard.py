#!/usr/bin/env python3
"""Author the stone keyboard: an on-screen keyboard cut in stone, for a game with a carved menu.

The consumer lays the pieces out and letters them (`fonts/NotoSans-Bold-keys.ttf`, white with a dark
outline). Three units are one pixel of a 320x240 screen, on which the pieces are this large:
`key`, `key_caps` 24x24, `key_shift` 36x24, `key_space` 127x24, `key_delete` 22x47, `page` 126x23,
`button_cancel`, `button_ok` 100x35, `panel` 322x166, `name_plate` 286x33, `letter` 20x20. `letter_lit`
fades over `letter`, `arrow` and `space` are marks for `key_delete`, and the four `corner_*` 10x10 stand round what
is chosen.

    python3 tools/draw_stone_keyboard.py
    python3 tools/draw_stone_keyboard.py --check
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sets" / "stone-keyboard"
UNITS = 3

# A stone: its shadowed rim, its face from the top down, its lit edge, and its specks, dark and light.
SAND = ("#4E4630", "#D8D0A6", "#B4AA7E", "#FBF8E6", "#6E6444", "#F0EACB")
BLUE = ("#2E3052", "#9C9CD2", "#7478B0", "#E8E8FA", "#3E427A", "#C6C8EC")
RED = ("#571C26", "#D47880", "#A8434F", "#FCE6E6", "#6E1F2B", "#F0A8AC")
GREEN = ("#1D3D23", "#86C987", "#559A5C", "#ECFBEA", "#2F6B3A", "#B4E6B0")
SKY = ("#252E56", "#8C9FDC", "#5367AE", "#F0F4FF", "#2C3A78", "#B9C8F2")


def svg(width: float, height: float, markup: list[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
            f'width="{width:g}" height="{height:g}">\n' + "".join(f"  {line}\n" for line in markup) + "</svg>\n")


def gradient(name: str, *stops: tuple[float, str]) -> str:
    return (f'<defs><linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">'
            + "".join(f'<stop offset="{at:g}" stop-color="{colour}"/>' for at, colour in stops)
            + "</linearGradient></defs>")


def box(x: float, y: float, w: float, h: float, r: float, paint: str) -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" {paint}/>'


def specks(rng: random.Random, x: float, y: float, w: float, h: float, colours: tuple[str, str], each: float) -> list[str]:
    """Rough flat flecks inside the rectangle, one for every `each` square units."""
    out = []
    for i in range(int(w * h / each)):
        rx, ry = rng.uniform(2, 8), rng.uniform(1, 3.4)
        cx, cy = rng.uniform(x + rx, x + w - rx), rng.uniform(y + ry, y + h - ry)
        points = []
        for turn in ((-1, 0), (-0.5, -0.9), (0.4, -1), (1, -0.2), (0.6, 0.8), (-0.4, 1)):
            points.append(f"{cx + turn[0] * rx * rng.uniform(0.6, 1):.1f} {cy + turn[1] * ry * rng.uniform(0.6, 1):.1f}")
        out.append(f'<path d="M{" ".join(points)}Z" fill="{colours[i % 2]}" fill-opacity="{rng.uniform(0.10, 0.30):.2f}"/>')
    return out


def slab(name: str, w: float, h: float, stone: tuple[str, ...]) -> str:
    """A key: a stone with its corners off, lit from above."""
    rim, top, foot, lit, dark, light = stone
    rng = random.Random(name)
    r = 9
    return svg(w, h, [
        gradient("face", (0, top), (1, foot)),
        box(0.5, 1.5, w - 1, h - 1.5, r, f'fill="{rim}"'),
        box(2, 2, w - 4, h - 6, r - 1, f'fill="{foot}"'),
        # The lit edge along the top, thinner down the sides.
        f'<path d="M3 {h - 14:g}V11Q3 2 12 2H{w - 12:g}Q{w - 3:g} 2 {w - 3:g} 11V{h * 0.45:g}L{w - 7:g} 13Q{w - 8:g} 9 {w - 13:g} 8'
        f'H13Q8 9 7 13L6 {h * 0.6:g}Z" fill="{lit}" fill-opacity="0.92"/>',
        box(6, 8, w - 12, h - 15, 6, 'fill="url(#face)"'),
        *specks(rng, 7, 9, w - 14, h - 17, (dark, light), 130),
        # The shade the face throws at its foot.
        f'<path d="M7 {h - 13:g}Q9 {h - 7:g} 14 {h - 7:g}H{w - 14:g}Q{w - 9:g} {h - 7:g} {w - 7:g} {h - 13:g}" fill="none" '
        f'stroke="{rim}" stroke-opacity="0.45" stroke-width="2"/>',
    ])


def cut(x: float, y: float, w: float, h: float, c: float) -> str:
    """An outline with its corners cut."""
    return (f"M{x + c:g} {y:g}H{x + w - c:g}L{x + w:g} {y + c:g}V{y + h - c:g}L{x + w - c:g} {y + h:g}"
            f"H{x + c:g}L{x:g} {y + h - c:g}V{y + c:g}Z")


def button(name: str, w: float, h: float, stone: tuple[str, ...]) -> str:
    """A larger stone, bevelled, with a carved frame and a scroll at each end."""
    rim, top, foot, lit, dark, light = stone
    rng = random.Random(name)
    b = 17
    scroll = "M0 0c6-9 18-7 18 2c0 8-12 9-12 2c0-4 6-5 7-1"
    return svg(w, h, [
        gradient("face", (0, top), (1, foot)),
        f'<path d="{cut(0, 0, w, h, 17)}" fill="#12303A"/>',
        f'<path d="{cut(5, 5, w - 10, h - 10, 14)}" fill="{foot}"/>',
        f'<path d="M19 5H{w - 19:g}L{w - 5 - b:g} {5 + b:g}H{5 + b:g}Z" fill="{lit}"/>',
        f'<path d="M5 19L19 5L{5 + b + 4:g} {5 + b:g}V{h - 5 - b:g}L19 {h - 5:g}L5 {h - 19:g}Z" fill="{light}" fill-opacity="0.55"/>',
        f'<path d="M19 {h - 5:g}H{w - 19:g}L{w - 5 - b:g} {h - 5 - b:g}H{5 + b:g}Z" fill="{rim}" fill-opacity="0.8"/>',
        f'<path d="M{w - 5:g} 19L{w - 19:g} 5L{w - 9 - b:g} {5 + b:g}V{h - 5 - b:g}L{w - 19:g} {h - 5:g}L{w - 5:g} {h - 19:g}Z" '
        f'fill="{dark}" fill-opacity="0.35"/>',
        f'<path d="{cut(b + 4, b + 1, w - 2 * b - 8, h - 2 * b - 2, 9)}" fill="url(#face)"/>',
        *specks(rng, b + 8, b + 4, w - 2 * b - 16, h - 2 * b - 8, (dark, light), 110),
        f'<path d="{cut(b + 7, b + 4, w - 2 * b - 14, h - 2 * b - 8, 8)}" fill="none" stroke="{dark}" stroke-opacity="0.75" stroke-width="2.2"/>',
        f'<path d="{cut(b + 7, b + 6, w - 2 * b - 14, h - 2 * b - 8, 8)}" fill="none" stroke="{light}" stroke-opacity="0.5" stroke-width="1.2"/>',
        *(f'<path d="{scroll}" transform="translate({x:g} {h / 2 + 5:g}) scale({way} 1)" fill="none" stroke="{dark}" '
          'stroke-opacity="0.6" stroke-width="2.4" stroke-linecap="round"/>' for x, way in ((b + 15, 1), (w - b - 15, -1))),
    ])


def panel(w: float, h: float) -> str:
    rng = random.Random("panel")
    return svg(w, h, [
        gradient("face", (0, "#1C2B40"), (1, "#131D30")),
        f'<rect width="{w:g}" height="{h:g}" fill="#0B111C"/>',
        f'<path d="M0 0H{w:g}L{w - 6:g} 6H6V{h - 6:g}L0 {h:g}Z" fill="#6A6E70"/>',
        f'<rect x="6" y="6" width="{w - 12:g}" height="{h - 12:g}" fill="url(#face)"/>',
        *specks(rng, 8, 8, w - 16, h - 16, ("#2C3F57", "#0E1626"), 700),
    ])


def name_plate(w: float, h: float) -> str:
    # The line inside, with a hollow at each end.
    line = (f"M24 6H{w - 24:g}Q{w - 24:g} 17 {w - 15:g} 21Q{w - 6:g} {h / 2:g} {w - 15:g} {h - 21:g}Q{w - 24:g} {h - 17:g} "
            f"{w - 24:g} {h - 6:g}H24Q24 {h - 17:g} 15 {h - 21:g}Q6 {h / 2:g} 15 21Q24 17 24 6Z")
    return svg(w, h, [
        box(0, 0, w, h, 12, 'fill="#030F30" fill-opacity="0.92"'),
        f'<path d="{line}" fill="none" stroke="#5E6C80" stroke-width="2.4" stroke-linejoin="round"/>',
    ])


def corner(flip_x: bool, flip_y: bool) -> str:
    side = 30
    turn = f'translate({side if flip_x else 0} {side if flip_y else 0}) scale({-1 if flip_x else 1} {-1 if flip_y else 1})'
    return svg(side, side, [
        f'<path d="M1 1H29V13H13V29H1Z" transform="{turn}" fill="#5A4300"/>',
        f'<path d="M3 3H27V11H11V27H3Z" transform="{turn}" fill="#F2B90C"/>',
        f'<path d="M3 3H27V6H6V27H3Z" transform="{turn}" fill="#FFF3A0"/>',
    ])


def build() -> dict[str, str]:
    u = UNITS
    return {
        "key": slab("key", 24 * u, 24 * u, SAND),
        "key_space": slab("key_space", 127 * u, 24 * u, SAND),
        "key_caps": slab("key_caps", 24 * u, 24 * u, BLUE),
        "key_shift": slab("key_shift", 36 * u, 24 * u, BLUE),
        "key_delete": slab("key_delete", 22 * u, 47 * u, RED),
        "page": slab("page", 126 * u, 23 * u, GREEN),
        "button_cancel": button("button_cancel", 100 * u, 35 * u, RED),
        "button_ok": button("button_ok", 100 * u, 35 * u, SKY),
        "panel": panel(322 * u, 166 * u),
        "name_plate": name_plate(286 * u, 33 * u),
        "letter": svg(20 * u, 20 * u, ['<rect x="1" y="1" width="58" height="58" fill="#12404A" fill-opacity="0.95"/>']),
        "letter_lit": svg(20 * u, 20 * u, ['<rect x="1" y="1" width="58" height="58" fill="#B8C41C"/>']),
        "arrow": svg(16 * u, 14 * u, ['<path d="M4 21 21 5V14H44V28H21V37Z" fill="#FFFFFF" stroke="#101014" stroke-width="4" stroke-linejoin="round"/>']),
        "space": svg(16 * u, 14 * u, ['<path d="M6 12V28H42V12" fill="none" stroke="#101014" stroke-width="11" stroke-linecap="round" '
                                       'stroke-linejoin="round"/>', '<path d="M6 12V28H42V12" fill="none" stroke="#FFFFFF" stroke-width="5" '
                                       'stroke-linecap="round" stroke-linejoin="round"/>']),
        "corner_top_left": corner(False, False),
        "corner_top_right": corner(True, False),
        "corner_bottom_left": corner(False, True),
        "corner_bottom_right": corner(True, True),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="only say whether the files are what this draws")
    check = parser.parse_args().check
    pieces = build()
    manifest = {"name": OUT.name,
                "description": "An on-screen keyboard in stone: its panel, keys, pages, buttons, the name's plate and the cursor",
                "authored_by": "tools/draw_stone_keyboard.py", "glyphs": sorted(pieces)}
    files = {f"{name}.svg": text for name, text in pieces.items()} | {"set.json": json.dumps(manifest, indent=2) + "\n"}
    if check:
        stale = [name for name, text in files.items()
                 if not (OUT / name).is_file() or (OUT / name).read_text() != text]
        print("stale: " + ", ".join(stale) if stale else "up to date")
        return 1 if stale else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_text(text)
    print(f"{len(pieces)} pieces in {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
