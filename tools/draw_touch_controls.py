#!/usr/bin/env python3
"""Author generic touch-control directions and action silhouettes.

The checked-in SVGs are the portable artwork.  This script is their single
authoring source so every port gets the same clear cardinal-direction shapes.

    python3 tools/draw_touch_controls.py
    python3 tools/draw_touch_controls.py --check
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sets" / "touch-controls"

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72" '
        'width="72" height="72">\n')
TAIL = "</svg>\n"
DARK = "#101820"
FILL = "#35516A"
LIGHT = "#F2F7FA"

ARROWS = {
    "up": "M36 17 17 43h12v12h14V43h12Z",
    "down": "M36 55 17 29h12V17h14v12h12Z",
    "left": "M17 36l26-19v12h12v14H43v12Z",
    "right": "M55 36 29 17v12H17v14h12v12Z",
}

# Bold, font-independent silhouettes. Outlined light shapes remain readable
# over both the game's dark scenes and bright sky; tiny rays and text do not.
ACTIONS = {
    "attack": '<path d="M18 39V25q0-5 5-5h5V14h9v5h9v5h8v17L43 56H27Z"/>'
              '<path d="M28 22v12m9-13v13m9-8v10M19 39h14l7 7" fill="none"/>',
    "smash": '<path d="m15 18 17-9 23 23-10 15-13-7-7-13Z"/>'
             '<path d="m28 31-16 22 8 6 16-21Z"/>'
             '<path d="m45 54 8 8m2-18 9 2" fill="none"/>',
    "use": '<path d="M26 39V17a5 5 0 0 1 10 0v15l5-4 6 4 6 3v12'
           'L42 59H29L16 45q-5-8 1-10 3-1 9 4Z"/>'
           '<path d="M45 14h14m-7-7v14" fill="none" stroke-width="10"/>'
           '<path d="M45 14h14m-7-7v14" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    "jump": '<path d="M36 6 16 27h13v19h14V27h13Z"/>'
            '<path d="M14 63q22-14 44 0" fill="none" stroke-width="9"/><path d="M14 63q22-14 44 0" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    # A roll along the ground: a curled arrow over a floor line.
    "roll": '<path d="M40 54A18 18 0 1 1 54 37" fill="none" stroke-width="13"/>'
            '<path d="M40 54A18 18 0 1 1 54 37" fill="none" stroke="#F2F7FA" stroke-width="6"/>'
            '<path d="M43 36h22L54 51Z"/>'
            '<path d="M12 63h48" fill="none" stroke-width="8"/>'
            '<path d="M12 63h48" fill="none" stroke="#F2F7FA" stroke-width="3"/>',
    "powers": '<circle cx="36" cy="36" r="27"/>'
              '<path d="m39 16-18 24h13l-2 16 19-25H38Z" fill="#101820" stroke="none"/>',
    "pause": '<rect x="17" y="13" width="13" height="46" rx="3"/>'
             '<rect x="42" y="13" width="13" height="46" rx="3"/>',
    # A dash: a figure at full sprint, with a short trail.
    "dash": '<path d="M44 27 35 43 47 48 43 62M35 43 26 55 13 54M43 29 53 38 62 32M42 28 29 29 24 38" fill="none" stroke-width="13"/>'
            '<path d="M44 27 35 43 47 48 43 62M35 43 26 55 13 54M43 29 53 38 62 32M42 28 29 29 24 38" fill="none" stroke="#F2F7FA" stroke-width="6"/>'
            '<circle cx="50" cy="15" r="8"/>'
            '<path d="M8 22h12M5 32h10M8 42h10" fill="none" stroke-width="9"/>'
            '<path d="M8 22h12M5 32h10M8 42h10" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    # A dash jump: the jump's arrow and ground, leaping forward with the dash's trail.
    "dash_jump": '<path d="M64 8 37 13 45 21 25 41 35 51 55 31 60 35Z"/>'
                 '<path d="M7 20h16M5 32h13" fill="none" stroke-width="9"/>'
                 '<path d="M7 20h16M5 32h13" fill="none" stroke="#F2F7FA" stroke-width="4"/>'
                 '<path d="M14 63q22-14 44 0" fill="none" stroke-width="9"/><path d="M14 63q22-14 44 0" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    # Hold-to-fast-forward: two chevrons, the universal transport mark.
    "turbo": '<path d="M14 20 40 36 14 52Z"/><path d="M34 20 60 36 34 52Z"/>',
    # Hold-to-rewind: the same mark, mirrored.
    "rewind": '<path d="M58 20 32 36 58 52Z"/><path d="M38 20 12 36 38 52Z"/>',
    # A view/camera toggle: body, viewfinder step, and a dark lens.
    "camera": '<path d="M13 24h13l5-7h14l5 7h9q4 0 4 4v22q0 4-4 4H13q-4 0-4-4'
              'V28q0-4 4-4Z"/>'
              '<circle cx="37" cy="41" r="10" fill="#101820" stroke="none"/>',
    "power1": '<path d="M42 7 15 40h19l-5 25 29-38H39Z"/>',
    "power2": '<path d="m36 7 7 17 18-7-8 18 12 9-19 4-6 17-10-16'
              '-21 7 10-19L8 24l20 2Z"/>'
              '<circle cx="36" cy="36" r="6" fill="#101820" stroke="none"/>',
    "power3": '<path d="m36 8 23 9v18Q57 51 36 64 15 51 13 35V17Z"/>'
              '<path d="M36 23v25M24 35h24" fill="none"/>',
    "power4": '<path d="m36 5 8 21 22 10-22 9-8 22-9-22L5 36l22-10Z"/>'
              '<path d="m15 14 7 7m28 30 7 7m-42 0 7-7m28-30 7-7" fill="none"/>',
    # What a game's own prompts name when a finger is the input.
    "sword": '<path d="M57 9 61 13 59 25 34 50 22 38 47 13Z"/>'
             '<path d="m14 34 24 24-5 5-7-7-11 9-7-7 9-11-8-8Z"/>',
    "shield": '<path d="M36 8q12 6 24 6v20q0 20-24 30Q12 54 12 34V14q12 0 24-6Z"/>'
              '<path d="M36 19v34M23 32h26" fill="none"/>',
    "target": '<path d="M36 12a24 24 0 1 0 .01 0ZM36 23a13 13 0 1 1-.01 0Z" fill-rule="evenodd"/>'
              '<path d="M31 5h10v14H31ZM31 53h10v14H31ZM5 31h14v10H5ZM53 31h14v10H53Z"/>'
              '<circle cx="36" cy="36" r="4"/>',
    # A shooter's controls: a shot, a crouch, the next weapon, holding on to a target.
    "fire": '<g transform="rotate(-45 36 36)"><path d="M9 25h12v22H9Z"/>'
            '<path d="M25 25h18q17 2 22 11-5 9-22 11H25Z"/></g>',
    # Crouch is the counterpart of jump; a drawn figure reads as anything but at a button's size.
    "grenade": '<path d="M29 18h13v9H29Z"/><path d="M42 13h7q7 0 9 8l3 13-6 2-4-12H42Z"/>'
               '<path d="M35 27a18 18 0 1 0 .01 0Z"/><path d="M19 40h33M21 51h29M35 28v35" fill="none"/>'
               '<circle cx="21" cy="17" r="7" fill="none" stroke-width="10"/>'
               '<circle cx="21" cy="17" r="7" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    "crouch": '<path d="M36 49 16 28h13V8h14v20h13Z"/>'
              '<path d="M14 62h44" fill="none" stroke-width="9"/>'
              '<path d="M14 62h44" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    # A fighter's controls, and a flame.
    "punch": '<path d="M6 30h12v24H6Z"/><path d="M18 27q0-8 8-9h26q12 0 12 12v14q0 12-12 12H26q-8 0-8-8Z"/>'
             '<path d="M38 18v14M49 18v13" fill="none"/><path d="M20 32h30q7 0 7 6t-7 6H34"/>',
    "kick": '<path d="M10 10 28 6l8 26 22-9q8-2 8 5v14L30 56q-9 3-12-6Z"/>'
            '<path d="M14 65h30" fill="none" stroke-width="9"/>'
            '<path d="M14 65h30" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    "flame": '<path d="M38 5q2 12 11 21 9 10 9 21 0 19-22 19T14 47q0-11 8-18 1 7 6 9-2-19 10-33Z"/>'
             '<path d="M37 38q8 7 8 14 0 8-9 8t-9-8q0-6 5-9 1 4 4 5 0-5 1-10Z" fill="#101820" stroke="none"/>',
    # A charge head down: a horned head from above, both horns forward, with a short trail.
    "charge": '<path d="M25 30Q22 8 42 7 58 7 68 21 54 17 46 20 39 23 40 31Z"/>'
              '<path d="M25 42Q22 64 42 65 58 65 68 51 54 55 46 52 39 49 40 41Z"/>'
              '<path d="M24 27h16q15 1 18 9-3 8-18 9H24Z"/>'
              '<path d="M7 20h8M4 36h11M7 52h8" fill="none" stroke-width="9"/>'
              '<path d="M7 20h8M4 36h11M7 52h8" fill="none" stroke="#F2F7FA" stroke-width="4"/>',
    # A figure swinging on a line, and a small web to throw.
    "web_swing": '<path d="M66 5 39 29" fill="none" stroke-width="9"/>'
                 '<path d="M41 27 30 45 11 42M30 45 26 63" fill="none" stroke-width="15"/>'
                 '<circle cx="24" cy="24" r="8"/>'
                 '<path d="M66 5 39 29" fill="none" stroke="#F2F7FA" stroke-width="4"/>'
                 '<path d="M41 27 30 45 11 42M30 45 26 63" fill="none" stroke="#F2F7FA" stroke-width="8"/>',
    "web_shot": '<path d="M36 5L36 67M62.8 20.5L9.2 51.5M62.8 51.5L9.2 20.5M36 11Q43.8 22.6 57.7 '
                '23.5Q51.5 36 57.7 48.5Q43.8 49.4 36 61Q28.3 49.4 14.3 48.5Q20.5 36 14.3 '
                '23.5Q28.2 22.6 36 11ZM36 23Q40 29 47.3 29.5Q44.1 36 47.3 42.5Q40 43 36 49Q32 43 '
                '24.7 42.5Q27.9 36 24.7 29.5Q32 29 36 23Z" fill="none" stroke-width="9"/>'
                '<path d="M36 5L36 67M62.8 20.5L9.2 51.5M62.8 51.5L9.2 20.5M36 11Q43.8 22.6 57.7 '
                '23.5Q51.5 36 57.7 48.5Q43.8 49.4 36 61Q28.3 49.4 14.3 48.5Q20.5 36 14.3 '
                '23.5Q28.2 22.6 36 11ZM36 23Q40 29 47.3 29.5Q44.1 36 47.3 42.5Q40 43 36 49Q32 43 '
                '24.7 42.5Q27.9 36 24.7 29.5Q32 29 36 23Z" fill="none" stroke="#F2F7FA" stroke-'
                'width="3.5"/>',
    "swap": '<path d="M12 27a26 26 0 0 1 44-8l6-5v21H41l7-7a15 15 0 0 0-25 3Z"/>'
            '<path d="M60 45a26 26 0 0 1-44 8l-6 5V37h21l-7 7a15 15 0 0 0 25-3Z"/>',
    "lock_on": '<path d="M10 26V10h16M46 10h16v16M62 46v16H46M26 62H10V46" fill="none" stroke-width="13"/>'
               '<path d="M10 26V10h16M46 10h16v16M62 46v16H46M26 62H10V46" fill="none" stroke="#F2F7FA" '
               'stroke-width="6"/><circle cx="36" cy="36" r="9"/>',
    "map": '<path d="m9 18 17-7 20 7 17-7v43l-17 7-20-7-17 7Z"/>'
           '<path d="M26 12v41M46 19v41" fill="none"/>',
    "bag": '<path d="M25 22v-4q0-9 11-9t11 9v4" fill="none" stroke-width="12"/>'
           '<path d="M25 22v-4q0-9 11-9t11 9v4" fill="none" stroke="#F2F7FA" stroke-width="5"/>'
           '<path d="M17 22h38q6 6 6 18v15q0 7-7 7H18q-7 0-7-7V40q0-12 6-18Z"/>'
           '<path d="M12 42h48M30 38h12v11H30Z"/>',
    "back": '<path d="M32 12v12h10q19 0 19 17T42 58H24V46h17q7 0 7-5t-7-5h-9v12L9 30Z"/>',
    "confirm": '<path d="m11 38 9-10 11 11 22-26 10 9-32 38Z"/>',
    "skip": '<path d="M11 16 35 36 11 56Z"/><path d="M32 16 53 36 32 56Z"/>'
            '<path d="M53 15h9v42h-9Z"/>',
    # A fingertip on the screen: the pressing hand with the ring it makes.
    "tap": '<path d="M16 25a19 19 0 0 1 38 0" fill="none" stroke-width="12"/>'
           '<path d="M16 25a19 19 0 0 1 38 0" fill="none" stroke="#F2F7FA" stroke-width="5"/>'
           '<path d="M29 44V24a6 6 0 0 1 12 0v13l14 4q7 2 6 9l-3 15H33L18 50q-4-5 1-9 4-3 10 3Z"/>',
    "options": '<path d="M31 7h10l2 8 6 3 8-3 6 9-6 6v7l6 6-6 9-8-3-6 3-2 8H31l-2-8-6-3-8 3-6-9 6-6v-7'
               'l-6-6 6-9 8 3 6-3ZM36 26a10 10 0 1 0 .01 0Z" fill-rule="evenodd"/>',
    "view": '<path d="M6 36q14-20 30-20t30 20Q52 56 36 56T6 36Z"/>'
            '<circle cx="36" cy="36" r="11" fill="#101820" stroke="none"/>'
            '<circle cx="40" cy="32" r="3.5" stroke="none"/>',
    # A thumb's stick, drawn without a letter: a knob between four ways.
    "stick": '<circle cx="36" cy="36" r="15"/>'
             '<path d="M36 5 46 16H26ZM36 67 26 56H46ZM5 36 16 26V46ZM67 36 56 46V26Z"/>',
}


# Controller marks drawn as strokes: the PlayStation face symbols, the shoulder
# labels and Start/Select. Letters are paths, so no font is involved.
MARKS = {
    "face_cross": "M20 20 52 52M52 20 20 52",
    "face_circle": "M36 16a20 20 0 1 0 0.01 0Z",
    "face_square": "M18 18h36v36H18Z",
    "face_triangle": "M36 14 58 52H14Z",
    "shoulder_l1": "M14 20v32h15M44 27l7-7v32",
    "shoulder_r1": "M13 52V20h10a8 8 0 0 1 0 16H13m10 0 8 16M44 27l7-7v32",
    "shoulder_l2": "M12 20v32h15M38 27q1-7 8-7t8 7q0 6-16 25h16",
    "shoulder_r2": "M11 52V20h10a8 8 0 0 1 0 16H11m10 0 8 16M38 27q1-7 8-7t8 7q0 6-16 25h16",
    # The letters an Xbox controller's buttons carry, which PC games name in their menus.
    "face_a": "M20 54 36 18 52 54M26 42h20",
    "face_b": "M24 18v36h15a9.5 9.5 0 0 0 0-19H24h12a8.5 8.5 0 0 0 0-17Z",
    "face_x": "M22 18 50 54M50 18 22 54",
    "face_y": "M20 18 36 37 52 18M36 37v17",
    "shoulder_lb": "M13 20v32h15M40 20v32h11a8 8 0 0 0 0-17H40h9a7.5 7.5 0 0 0 0-15Z",
    "shoulder_rb": "M11 52V20h10a8 8 0 0 1 0 16H11m10 0 8 16M42 20v32h11a8 8 0 0 0 0-17H42h9a7.5 7.5 0 0 0 0-15Z",
    "shoulder_lt": "M14 20v32h15M36 20h24M48 20v32",
    "shoulder_rt": "M11 52V20h10a8 8 0 0 1 0 16H11m10 0 8 16M38 20h24M50 20v32",
    "start": "M24 18 52 36 24 54Z",
    "select": "M16 27h40v18H16Z",
}


def mark_icon(path: str) -> str:
    return (HEAD + '  <g fill="none" stroke-linecap="round" stroke-linejoin="round">\n'
            '    <path d="%s" stroke="%s" stroke-width="13"/>\n'
            '    <path d="%s" stroke="%s" stroke-width="6"/>\n  </g>\n' % (path, DARK, path, LIGHT)
            + TAIL)


def action_icon(markup: str) -> str:
    return (HEAD + '  <g fill="%s" stroke="%s" stroke-width="4" '
            'stroke-linecap="round" stroke-linejoin="round">\n    '
            % (LIGHT, DARK) + markup + '\n  </g>\n' + TAIL)


def button(direction: str) -> str:
    return (
        HEAD
        + '  <circle cx="36" cy="36" r="31" fill="%s" stroke="%s" '
          'stroke-width="5"/>\n' % (FILL, DARK)
        + '  <path d="%s" fill="%s"/>\n' % (ARROWS[direction], LIGHT)
        + TAIL
    )


def build() -> dict[str, str]:
    return {**{"direction_" + direction: button(direction) for direction in ARROWS},
            **{name: action_icon(markup) for name, markup in ACTIONS.items()},
            **{name: mark_icon(path) for name, path in MARKS.items()}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    glyphs = build()
    OUT.mkdir(parents=True, exist_ok=True)
    different, wrote = [], 0
    for name, content in sorted(glyphs.items()):
        path = OUT / (name + ".svg")
        old = path.read_text() if path.is_file() else None
        if old == content:
            continue
        if args.check:
            different.append(name)
        else:
            path.write_text(content, encoding="ascii")
            wrote += 1

    if args.check:
        extra = sorted(path.stem for path in OUT.glob("*.svg")
                       if path.stem not in glyphs)
        if different or extra:
            print("draw_touch_controls --check: %d glyph(s) differ (%s), "
                  "%d unowned SVG(s) (%s)" %
                  (len(different), ", ".join(different) or "none",
                   len(extra), ", ".join(extra) or "none"), file=sys.stderr)
            return 1
        print("draw_touch_controls --check: all %d glyph(s) match" % len(glyphs))
        return 0

    (OUT / "set.json").write_text(json.dumps({
        "name": "touch-controls",
        "description": "Generic touch direction buttons, action silhouettes, menu marks and controller marks",
        "authored_by": "tools/draw_touch_controls.py",
        "glyphs": sorted(glyphs),
    }, indent=2) + "\n", encoding="ascii")
    print("wrote %d changed glyph(s) of %d into %s" %
          (wrote, len(glyphs), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
