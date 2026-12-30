#!/usr/bin/env python3
"""Author the `keyboard` set: a blank key cap, and labelled caps on demand.

Taken from zelda3d, which draws its HUD key badges this way and is the reason
this is a SHARED set rather than a per-project one. The important idea there is
that **the label is not baked into the art**: one cap is drawn, and the text
composited over it comes from the key that is actually bound, so a rebind
changes the prompt with no new asset. Keeping that split is what makes a
keyboard set finite -- there are a hundred key names and one cap.

    python3 tools/draw_keyboard.py                 # rewrite sets/keyboard/
    python3 tools/draw_keyboard.py --label ENTER   # print a labelled cap to stdout
    python3 tools/draw_keyboard.py --check

`cap.svg` is the blank. `cap(width, label)` composes one, and a consumer that
rasterises into a fixed cell should ask for the WIDE cap when the label is more
than a character or two -- a five-letter key name squeezed into a square cell
is the same unreadable mush that a two-letter one is at 18x18.

Labels are lettered in the set's own typeface, `port_assets.key_font()`.

`label(text)` is the same label WITHOUT the cap, in the same box. It is for a
consumer whose cap width is decided at runtime by the text layout it sits in:
stretching a labelled cap to that width stretches its letters and its rounded
corners, so such a consumer stretches only the blank cap's straight middle and
draws this label over it at its own proportions. Either way the letters are
this set's, never the host game's font.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sets" / "keyboard"

# The set's own typeface, fonts/NotoSans-Bold-keys.ttf (tools/subset_key_font.py).
# A renderer is handed that file; naming a family a host may not have made the
# letters differ on every machine.
FONT = 'font-family="Noto Sans" font-weight="bold"'
# The label's metrics in the 72-unit cap box, for a consumer that letters a
# key itself with the same font: size, baseline, and the margin either side
# that a fitted label keeps from the cap's outer edge.
CAP_UNITS = 72
LABEL_SIZE = 38
LABEL_BASELINE = 50
LABEL_MARGIN = 12
FACE_TOP, FACE_BOTTOM = "#F4F4F5", "#D8D8DA"
EDGE, INK = "#3A3A3E", "#101014"


def cap(width: int = 72, label: str | None = None, mark: str | None = None) -> str:
    """A key cap `width` units wide in a 72-unit-tall box, optionally labelled,
    or with a drawn `mark` for a key whose print is no letter.

    The cap is drawn as a face with a lighter top bevel, which is what makes it
    read as a KEY rather than as a plain box at small sizes -- the same reason
    the square brackets it replaces read as a key in text.
    """
    inner = width - 10
    body = [
        '<defs>',
        '  <linearGradient id="cap" x1="0" y1="0" x2="0" y2="1">',
        '    <stop offset="0%%" stop-color="%s"/>' % FACE_TOP,
        '    <stop offset="100%%" stop-color="%s"/>' % FACE_BOTTOM,
        '  </linearGradient>',
        '</defs>',
        '<rect x="5" y="6" width="%d" height="60" rx="10" ry="10" '
        'fill="url(#cap)" stroke="%s" stroke-width="5"/>' % (inner, EDGE),
        '<rect x="11" y="12" width="%d" height="9" rx="4" ry="4" '
        'fill="#FFFFFF" fill-opacity="0.6"/>' % (inner - 12),
    ]
    if label:
        # In a cap too narrow for it a name is squeezed instead of overflowing
        # invisibly; anywhere else the letters keep their proportions.
        fits = width >= label_width(label)
        body.append(_label_text(width, label, fit=0 if fits else width - 2 * LABEL_MARGIN))
    if mark:
        body.append(mark)
    return _svg(width, body)


def label_width(text: str) -> int:
    """The cap width, in viewBox units, that fits `text` at its natural size."""
    return max(72, 34 + 26 * len(text))


def label(text: str, width: int = 0) -> str:
    """`text` in the cap's typeface, size and baseline, with no cap drawn.

    Unlike `cap`, the letters keep their natural proportions: `textLength`
    would stretch a lone "E" across a whole cap. A consumer that must fit a
    long name scales the label uniformly instead."""
    width = width or label_width(text)
    return _svg(width, [_label_text(width, text)])


def _label_text(width: int, text: str, fit: int = 0) -> str:
    fitted = (' textLength="%d" lengthAdjust="spacingAndGlyphs"' % fit
              if fit else "")
    return ('<text x="%d" y="%d" %s font-size="%d" fill="%s" '
            'text-anchor="middle"%s>%s</text>'
            % (width // 2, LABEL_BASELINE, FONT, LABEL_SIZE, INK, fitted,
               escape(text)))


def _svg(width: int, body: list[str]) -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
            'width="%d" height="%d">\n' % (width, CAP_UNITS, width, CAP_UNITS)
            + "".join("  " + line + "\n" for line in body)
            + "</svg>\n")


def escape(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;"))


# The arrow keys' marks. The typeface has no arrows, so they are drawn.
ARROW = ('<path d="M36 19L54 38H42V54H30V38H18Z" fill="%s" '
         'transform="rotate(%d 36 37)"/>')
ARROWS = {"up": 0, "right": 90, "down": 180, "left": 270}


def arrow(direction: str) -> str:
    """The arrow key of a direction."""
    return cap(mark=ARROW % (INK, ARROWS[direction]))


# The mouse's body in the 72-unit box, and the part of it each button is.
MOUSE_BUTTONS = {
    "left": '<path d="M18 30V24A18 18 0 0 1 36 6V30Z" fill="%s"/>' % INK,
    "right": '<path d="M54 30V24A18 18 0 0 0 36 6V30Z" fill="%s"/>' % INK,
    "middle": '<rect x="31" y="11" width="10" height="16" rx="5" fill="%s"/>' % INK,
}


def mouse(button: str = "") -> str:
    """A mouse with one button inked: the prompt for that button, or with none, for moving it.

    Drawn in the cap's colours so it sits beside key caps as one family."""
    body = [
        '<defs>',
        '  <linearGradient id="cap" x1="0" y1="0" x2="0" y2="1">',
        '    <stop offset="0%%" stop-color="%s"/>' % FACE_TOP,
        '    <stop offset="100%%" stop-color="%s"/>' % FACE_BOTTOM,
        '  </linearGradient>',
        '</defs>',
        '<rect x="18" y="6" width="36" height="60" rx="18" ry="18" '
        'fill="url(#cap)" stroke="%s" stroke-width="5"/>' % EDGE,
        *([MOUSE_BUTTONS[button]] if button else []),
        '<path d="M18 30H54M36 6V30" fill="none" stroke="%s" stroke-width="3"/>' % EDGE,
    ]
    return _svg(CAP_UNITS, body)


def build() -> dict[str, str]:
    """The checked-in files: the blanks, in the three widths a prompt needs,
    the arrow keys, the mouse's three buttons and the mouse itself."""
    return {
        "cap": cap(72),
        "cap_wide": cap(120),
        "cap_extra_wide": cap(180),
    } | {"arrow_" + way: arrow(way) for way in ARROWS} | {"mouse_" + button: mouse(button) for button in MOUSE_BUTTONS} | {"mouse": mouse()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--label", help="print a labelled cap instead of writing")
    ap.add_argument("--label-only", action="store_true",
                    help="with --label: print the label without its cap")
    ap.add_argument("--width", type=int, default=0,
                    help="cap width in viewBox units (default: fits the label)")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    if args.label_only and not args.label:
        ap.error("--label-only needs --label")
    if args.label:
        width = args.width or label_width(args.label)
        sys.stdout.write(label(args.label, width) if args.label_only
                         else cap(width, args.label))
        return 0

    caps = build()
    OUT.mkdir(parents=True, exist_ok=True)
    differ, wrote = [], 0
    for name, body in sorted(caps.items()):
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
        if differ:
            print("draw_keyboard --check: %d cap(s) differ from this script: %s"
                  % (len(differ), ", ".join(differ)), file=sys.stderr)
            return 1
        print("draw_keyboard --check: all %d cap(s) match" % len(caps))
        return 0

    (OUT / "set.json").write_text(
        '{\n  "name": "keyboard",\n'
        '  "description": "Keyboard key caps, the arrow keys and mouse buttons. A key\'s LABEL is composited by the '
        'consumer, not baked in -- see tools/draw_keyboard.py --label.",\n'
        '  "authored_by": "tools/draw_keyboard.py",\n'
        '  "glyphs": [%s]\n}\n'
        % ", ".join('"%s"' % n for n in sorted(caps)), encoding="ascii")
    print("wrote %d changed cap(s) of %d into %s" % (wrote, len(caps), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
