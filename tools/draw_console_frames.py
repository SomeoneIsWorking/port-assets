#!/usr/bin/env python3
"""Draw `sets/console-frames`: the picture an old console's game plays in on a tall screen.

Each frame is one drawing with a clear screen in it, for the game's picture to show through
(`SCREENS` has its rectangle), and the console under it, on black so a taller room shows no seam. No maker's name, logo or character
is drawn. `--png DIR` also rasterises each at its own size, for a consumer that takes a PNG (needs
the cairosvg package: `uv run --with cairosvg python tools/draw_console_frames.py --png sets/console-frames`).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

SET = Path(__file__).resolve().parent.parent / "sets" / "console-frames"
WIDTH, HEIGHT = 1200, 1500
# x, y, width and height of the 4:3 screen in each frame.
SCREENS = {"front_loader_portrait": (40, 60, 1120, 840)}


def around(screen: tuple[int, int, int, int], x: int, y: int, w: int, h: int, r: int, fill: str) -> str:
    """A rectangle with round corners and `screen` cut out of it."""
    sx, sy, sw, sh = screen
    return (f'<path fill-rule="evenodd" fill="{fill}" d="M{x + r} {y} H{x + w - r} Q{x + w} {y} {x + w} {y + r} '
            f'V{y + h - r} Q{x + w} {y + h} {x + w - r} {y + h} H{x + r} Q{x} {y + h} {x} {y + h - r} '
            f'V{y + r} Q{x} {y} {x + r} {y} Z M{sx} {sy} H{sx + sw} V{sy + sh} H{sx} Z"/>')


def front_loader() -> str:
    """A grey front-loading console of the eighties under a television's screen."""
    screen = SCREENS["front_loader_portrait"]
    x, y, w, h = screen
    top, seam, foot = 960, 1140, 1440
    parts = [
        '<defs>'
        '<linearGradient id="set" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/>'
        '<stop offset=".05" stop-color="#34343a"/><stop offset="1" stop-color="#1a1a1e"/></linearGradient>'
        '<linearGradient id="lid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dcdad5"/>'
        '<stop offset=".12" stop-color="#cfcdc8"/><stop offset="1" stop-color="#b9b7b2"/></linearGradient>'
        '<linearGradient id="body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f8d8a"/>'
        '<stop offset=".7" stop-color="#7c7a77"/><stop offset="1" stop-color="#5b5957"/></linearGradient>'
        '<linearGradient id="dark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a292a"/>'
        '<stop offset="1" stop-color="#3a393a"/></linearGradient>'
        '<radialGradient id="glow"><stop offset="0" stop-color="#ff4a33" stop-opacity=".7"/>'
        '<stop offset="1" stop-color="#ff4a33" stop-opacity="0"/></radialGradient>'
        '</defs>',
        around(screen, 0, 0, WIDTH, HEIGHT, 0, "#000"),
        # The television around the screen.
        around(screen, 4, 14, WIDTH - 8, h + 92, 44, "url(#set)"),
        around(screen, x - 14, y - 14, w + 28, h + 28, 26, "#050506"),
        # The console: the light lid, the dark band the cartridge door closes, the darker body.
        f'<path d="M60 {top + 22} Q60 {top} 82 {top} H1118 Q1140 {top} 1140 {top + 22} V{seam} H60 Z" fill="url(#lid)"/>',
        f'<rect x="84" y="{top}" width="1032" height="3" rx="1.5" fill="#f3f1ec" opacity=".8"/>',
    ]
    # Vents across the lid's left part.
    for i in range(11):
        parts.append(f'<rect x="{104 + i * 25}" y="{top + 36}" width="11" height="112" rx="5.5" fill="#8d8b87"/>')
        parts.append(f'<rect x="{104 + i * 25}" y="{top + 36}" width="4" height="112" rx="2" fill="#6d6b68"/>')
    parts += [
        # The cartridge door, a shade lighter, with the lip a finger lifts it by.
        f'<path d="M430 {top + 24} H1096 V{seam} H430 Z" fill="#d5d3ce"/>',
        f'<path d="M430 {top + 24} H1096" stroke="#a19f9a" stroke-width="3" fill="none"/>',
        f'<path d="M430 {top + 24} V{seam} M1096 {top + 24} V{seam}" stroke="#a19f9a" stroke-width="3"/>',
        f'<rect x="610" y="{seam - 34}" width="306" height="34" rx="6" fill="#aeaca7"/>',
        f'<rect x="610" y="{seam - 34}" width="306" height="5" rx="2.5" fill="#8b8985"/>',
        # The dark band.
        f'<rect x="60" y="{seam}" width="1080" height="62" fill="url(#dark)"/>',
        f'<rect x="60" y="{seam}" width="1080" height="4" fill="#161516"/>',
        # The body narrows to its foot.
        f'<path d="M60 {seam + 62} H1140 V{foot - 46} Q1140 {foot - 30} 1124 {foot - 28} L1086 {foot} H114 '
        f'L76 {foot - 28} Q60 {foot - 30} 60 {foot - 46} Z" fill="url(#body)"/>',
        f'<rect x="60" y="{seam + 62}" width="1080" height="3" fill="#a9a7a3"/>',
        # Power light and the two buttons.
        f'<rect x="100" y="{seam + 104}" width="372" height="96" rx="10" fill="#4b4a49"/>',
        f'<circle cx="138" cy="{seam + 152}" r="34" fill="url(#glow)"/>',
        f'<rect x="130" y="{seam + 144}" width="16" height="16" rx="3" fill="#ff5a40"/>',
    ]
    for left in (180, 326):
        parts += [
            f'<rect x="{left}" y="{seam + 118}" width="126" height="68" rx="7" fill="#1f1e1f"/>',
            f'<rect x="{left + 5}" y="{seam + 121}" width="116" height="56" rx="5" fill="#c9c7c2"/>',
            f'<rect x="{left + 5}" y="{seam + 121}" width="116" height="5" rx="2.5" fill="#efede8"/>',
            f'<rect x="{left + 28}" y="{seam + 145}" width="70" height="8" rx="4" fill="#b23a2c"/>',
        ]
    # Two controller sockets, seven pins each.
    for left in (690, 900):
        parts += [
            f'<rect x="{left}" y="{seam + 92}" width="170" height="130" rx="12" fill="#1c1b1c"/>',
            f'<path d="M{left + 34} {seam + 112} H{left + 136} V{seam + 178} L{left + 112} {seam + 202} '
            f'H{left + 58} L{left + 34} {seam + 178} Z" fill="#0b0b0c" stroke="#3c3b3c" stroke-width="3"/>',
        ]
        for row, pins in enumerate((3, 4)):
            for pin in range(pins):
                cx = left + 85 + (pin - (pins - 1) / 2) * 22
                parts.append(f'<circle cx="{cx:g}" cy="{seam + 140 + row * 28}" r="6" fill="#b79a56"/>')
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
            f'width="{WIDTH}" height="{HEIGHT}">\n{body}\n</svg>\n')


FRAMES = {"front_loader_portrait": front_loader}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--png", type=Path, metavar="DIR", help="also write each frame as a PNG here")
    args = parser.parse_args()
    SET.mkdir(parents=True, exist_ok=True)
    (SET / "set.json").write_text(json.dumps({
        "name": "console-frames",
        "description": "The picture an old console's game plays in on a tall screen",
        "authored_by": "tools/draw_console_frames.py",
        "glyphs": sorted(FRAMES)}, indent=2) + "\n")
    for name, draw in FRAMES.items():
        svg = draw()
        (SET / f"{name}.svg").write_text(svg)
        if args.png:
            import cairosvg
            args.png.mkdir(parents=True, exist_ok=True)
            cairosvg.svg2png(bytestring=svg.encode(), write_to=str(args.png / f"{name}.png"))
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
