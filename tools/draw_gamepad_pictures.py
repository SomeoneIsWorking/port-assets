#!/usr/bin/env python3
"""Author the sets gamepad-picture-playstation, -nintendo and -steamdeck: that make's controller from the front, and one
layer per button that shows it lit.

    python3 tools/draw_gamepad_pictures.py [--check]

They hold the same names in the same viewBox as gamepad-picture, the Xbox-shaped one: a button goes by its place, so
`face_a` is the lower one on every make. The PlayStation and Switch Pro controllers are those of the controllers set
(tools/draw_controllers.py), with triggers added behind the shoulders; the Steam Deck is drawn here to match them.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import draw_controllers as fronts

SETS = Path(__file__).resolve().parent.parent / "sets"
WIDTH, HEIGHT = 600, 440
LIT, LIT_PALE, LIT_DEEP = "#FFB21E", "#FFF0B8", "#F07A00"
INK = "#15161A"
SHELL = "#333C42"
EDGE = "#657179"
DIRECTIONS = {"up": (0, -1, 0), "right": (1, 0, 90), "down": (0, 1, 180), "left": (-1, 0, 270)}
# The box of the controllers set, brought to this one's width less a margin for the glow.
BOX_SCALE, BOX_LEFT, BOX_TOP = 2.25, 12.0, 54.0
Point = tuple[float, float]


@dataclass(frozen=True)
class Pad:
    """One controller. Places and paths are in the units of its own drawing, `scale` of this box each."""

    name: str
    maker: str
    front: str
    scale: float
    origin: Point
    body: str
    bumper: str  # the left one; the right one mirrors it about `middle`
    trigger: str
    middle: float
    sticks: tuple[Point, Point]
    stick_radius: float
    dpad: Point
    arm: str  # the upper one, from the middle of the d-pad
    face: Point
    face_apart: float
    face_radius: float
    marks: dict[str, tuple[str, str]]  # by place: the sign of fronts.LETTERS and the button's colour when lit
    small: dict[str, tuple[str, str]]  # back and start: the shape and its sign, in ink

    def placed(self, *lines: str) -> str:
        x, y = self.origin
        return f'<g transform="translate({x:g} {y:g}) scale({self.scale:g})">{"".join(lines)}</g>'

    def mirrored(self, line: str) -> str:
        return f'<g transform="matrix(-1 0 0 1 {2 * self.middle:g} 0)">{line}</g>'


def inner(front: str) -> str:
    """What is inside a drawing of the controllers set."""
    return front[front.index(">") + 1 : front.rindex("</svg>")]


def svg(pad: Pad, *body: str) -> str:
    far = "M-400 -400H1600V1400H-400Z"
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}">',
            "  <defs>",
            '    <linearGradient id="lit" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{LIT_PALE}"/><stop offset="0.45" stop-color="{LIT}"/>'
            f'<stop offset="1" stop-color="{LIT_DEEP}"/></linearGradient>',
            '    <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">'
            '<feGaussianBlur stdDeviation="5"/></filter>',
            f'    <clipPath id="behind"><path clip-rule="evenodd" d="{far}{pad.body}"/></clipPath>',
            f'    <clipPath id="above"><path clip-rule="evenodd" d="{far}{pad.bumper}"/></clipPath>',
            "  </defs>",
            *(f"  {line}" for line in body),
            "</svg>",
            "",
        ]
    )


def lit(pad: Pad, shape: str, paint: str = "", over: str = "") -> str:
    """The layer of `shape`: its glow, itself filled with `paint`, and `over` on top."""
    halo = f'fill="{LIT}" stroke="{LIT}" stroke-width="{9 / pad.scale:g}" stroke-linejoin="round" opacity="0.95"'
    fill = paint or f'fill="url(#lit)" stroke="#101114" stroke-width="{2 / pad.scale:g}" stroke-linejoin="round"'
    return f'<g filter="url(#glow)">{pad.placed(f"<g {halo}>{shape}</g>")}</g>' + pad.placed(f"<g {fill}>{shape}</g>", over)


def shoulder(pad: Pad, trigger: bool, right: bool) -> str:
    """It lights behind the body, and a trigger behind its bumper too, as they lie."""
    shape = f'<path d="{pad.trigger if trigger else pad.bumper}"/>'
    thin = f'stroke-width="{2 / pad.scale:g}" stroke-linejoin="round"'
    glow = f'<g fill="{LIT}" stroke="{LIT}" stroke-width="{9 / pad.scale:g}" stroke-linejoin="round" filter="url(#near)">{shape}</g>'
    piece = f'{glow}<g fill="url(#lit)" stroke="#101114" {thin}>{shape}</g>'
    if trigger:
        piece = f'<g clip-path="url(#above)">{piece}</g>'
    piece = f'<g clip-path="url(#behind)">{piece}</g>'
    near = (
        '<defs><filter id="near" x="-60%" y="-60%" width="220%" height="220%">'
        f'<feGaussianBlur stdDeviation="{5 / pad.scale:g}"/></filter></defs>'
    )
    return near + pad.placed(pad.mirrored(piece) if right else piece)


def stick(pad: Pad, at: Point, push: str | None) -> str:
    r, (x, y) = pad.stick_radius, at
    dx, dy, turn = DIRECTIONS[push] if push else (0, 0, 0)
    cap = (x + 0.2 * r * dx, y + 0.2 * r * dy)
    top = [
        fronts.circle(at, r * 0.84, "#141E25"),
        fronts.circle(cap, r * 0.76, "url(#lit)", "#101114", 1.4 / pad.scale),
        fronts.circle(cap, r * 0.58, "#2F3A42", "#1B272F", 1.4 / pad.scale),
    ]
    if push:
        size = max(0.36 * r, 15 / pad.scale)
        tip = (x + dx * (r + 1.05 * size), y + dy * (r + 1.05 * size))
        top.append(
            f'<path transform="translate({tip[0]:g} {tip[1]:g}) rotate({turn}) scale({size:g})" '
            'd="M0 -0.75 L1 0.5 H-1 Z" fill="url(#lit)" stroke="#101114" stroke-width="0.14" stroke-linejoin="round"/>'
        )
    return lit(pad, f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}"/>', 'fill="#202A31"', "".join(top))


def face(pad: Pad, place: str) -> str:
    dx, dy = {"a": (0, 1), "b": (1, 0), "x": (-1, 0), "y": (0, -1)}[place]
    x, y = pad.face[0] + dx * pad.face_apart, pad.face[1] + dy * pad.face_apart
    sign, colour = pad.marks[place]
    mark = (
        f'<path transform="translate({x:g} {y:g}) scale({pad.face_radius / 7.6:g})" d="{fronts.LETTERS[sign]}" '
        f'fill="none" stroke="{INK}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    paint = f'fill="{colour}" stroke="#FFFFFF" stroke-width="{2 / pad.scale:g}"'
    return lit(pad, f'<circle cx="{x:g}" cy="{y:g}" r="{pad.face_radius:g}"/>', paint, mark)


def drawings(pad: Pad) -> dict[str, str]:
    behind = f'<path d="{pad.trigger}" fill="{SHELL}" stroke="{EDGE}" stroke-width="{1 / pad.scale:g}"/>'
    left, top = BOX_LEFT, pad_top(pad)
    out = {
        "gamepad": svg(
            pad,
            pad.placed(behind, pad.mirrored(behind)),
            f'<g transform="translate({left:g} {top - BOX_TOP * BOX_SCALE:g}) scale({BOX_SCALE})">{inner(pad.front)}</g>',
        )
    }
    for side, right in (("l", False), ("r", True)):
        out[f"{side}b"] = svg(pad, shoulder(pad, False, right))
        out[f"{side}t"] = svg(pad, shoulder(pad, True, right))
        out[f"{side}s"] = svg(pad, stick(pad, pad.sticks[right], None))
        for push in DIRECTIONS:
            out[f"{side}s_{push}"] = svg(pad, stick(pad, pad.sticks[right], push))
    for push, (_, _, turn) in DIRECTIONS.items():
        x, y = pad.dpad
        out[f"dpad_{push}"] = svg(
            pad, lit(pad, f'<path transform="translate({x:g} {y:g}) rotate({turn})" d="{pad.arm}"/>')
        )
    for place in "abxy":
        out[f"face_{place}"] = svg(pad, face(pad, place))
    for name, (shape, sign) in pad.small.items():
        out[name] = svg(pad, lit(pad, shape, over=sign))
    return out


def pad_top(pad: Pad) -> float:
    """Where the top of the controllers set's box lies."""
    return TOPS[pad.maker]


# The drawing of each in the middle of the height, its triggers counted.
TOPS = {"playstation": 27.0, "nintendo": 24.0, "steamdeck": 28.0}


def adopted_origin(maker: str, offset: float) -> Point:
    """Where the source drawing's own corner lies; `offset` is where the controllers set puts it in its box."""
    return BOX_LEFT, TOPS[maker] + (offset - BOX_TOP) * BOX_SCALE


def small_round(at: Point, r: float) -> str:
    return f'<circle cx="{at[0]:g}" cy="{at[1]:g}" r="{r:g}"/>'


def small_pill(at: Point, w: float, h: float, turn: float = 0) -> str:
    x, y = at
    return (
        f'<rect transform="translate({x:g} {y:g}) rotate({turn:g})" x="{-w / 2:g}" y="{-h / 2:g}" width="{w:g}" '
        f'height="{h:g}" rx="{min(w, h) / 2:g}"/>'
    )


def playstation() -> Pad:
    return Pad(
        name="gamepad-picture-playstation",
        maker="playstation",
        front=fronts.playstation(),
        scale=0.72,
        origin=adopted_origin("playstation", 56.32),
        body=(
            "M133 53C192 34 293 37 400 37C507 37 608 34 667 53C723 107 753 187 770 285C783 365 780 447 756 493"
            "C744 516 713 529 677 529C660 528 641 476 614 420C597 385 581 356 553 355C487 357 313 357 247 355"
            "C219 356 203 385 186 420C159 476 140 528 123 529C87 529 56 516 44 493C20 447 17 365 30 285"
            "C47 187 77 107 133 53Z"
        ),
        bumper="M113 61V42C142 24 177 23 218 24L219 60Z",
        trigger="M122 50C122 14 138 -8 166 -10C192 -11 210 -2 212 34L212 50Z",
        middle=400,
        sticks=((282, 282), (518, 282)),
        stick_radius=52.7,
        dpad=(166, 174),
        arm="M-10 -66H10Q21 -66 21 -55V-38Q21 -33 16 -29L5 -19Q0 -15 -5 -19L-16 -29Q-21 -33 -21 -38V-55Q-21 -66 -10 -66Z",
        face=(634, 174),
        face_apart=54,
        face_radius=25,
        marks={
            "a": ("X", "#8FA8FF"),
            "b": ("circle", "#FF7A72"),
            "x": ("square", "#F08CE0"),
            "y": ("triangle", "#4FE0A4"),
        },
        small={"back": (small_pill((231, 92), 18, 34, -13), ""), "start": (small_pill((569, 92), 18, 34, 13), "")},
    )


def nintendo() -> Pad:
    colour = "#F4F5F7"
    return Pad(
        name="gamepad-picture-nintendo",
        maker="nintendo",
        front=fronts.switch_pro(),
        scale=0.72,
        origin=adopted_origin("nintendo", 52.8),
        body=(
            "M153 57C218 34 300 40 400 39C500 40 582 34 647 57C696 75 720 128 738 220C754 301 776 414 780 458"
            "C785 512 763 543 723 552C681 560 658 529 631 480L597 421Q586 405 566 405H234Q214 405 203 421L169 480"
            "C142 529 119 560 77 552C37 543 15 512 20 458C24 414 46 301 62 220C80 128 104 75 153 57Z"
        ),
        bumper="M105 94C114 49 155 23 231 22L275 46L198 98Z",
        trigger="M112 70C116 24 138 -6 178 -10C208 -12 226 0 232 26L226 50Z",
        middle=400,
        sticks=((190, 181), (500, 306)),
        stick_radius=62,
        dpad=(294, 306),
        arm="M-15 -57H15Q18 -57 18 -54V-18L0 0L-18 -18V-54Q-18 -57 -15 -57Z",
        face=(610, 190),
        face_apart=52,
        face_radius=26.5,
        marks={"a": ("B", colour), "b": ("A", colour), "x": ("Y", colour), "y": ("X", colour)},
        small={
            "back": (small_round((301, 117), 17), f'<path d="M292 115H310V120H292Z" fill="{INK}"/>'),
            "start": (
                small_round((499, 117), 17),
                f'<path d="M496.5 106H501.5V115H510V120H501.5V129H496.5V120H488V115H496.5Z" fill="{INK}"/>',
            ),
        },
    )


DECK_BODY = (
    "M28 92 H228 C241 92 249 99 251 110 C253.5 126 254 150 252.5 168 C251.5 186 243 197 230 198 C221 198.6 214 195 206 194 "
    "H50 C42 195 35 198.6 26 198 C13 197 4.5 186 3.5 168 C2 150 2.5 126 5 110 C7 99 15 92 28 92 Z"
)
DECK_BUMPER = "M10 103 C12 91 20 85.5 33 85 H55 L59 95 H24 Z"
DECK_TRIGGER = "M15 95 C15 83 22 76.5 32 76 C42 75.6 49 78 50 88 V95 Z"


def deck_front() -> str:
    """The controllers set's look for the handheld of 2022: pads under its sticks, both sticks at the screen."""
    line, well, ring = "#59636B", "#171D22", "#0E1418"
    dark, cap, dish = "#1E252A", "#454F56", "#2C363D"
    body = fronts.body_gradient(("#3E4349", "#25282D"), (100, 100, 170, 205))
    return fronts.svg(
        f"<defs>{body}</defs>",
        *fronts.both(fronts.path(DECK_BUMPER, "#2C353B", EDGE, 0.5)),
        fronts.path(DECK_BODY, "url(#body)"),
        *fronts.both(fronts.path("M8 112 C10 101 17 95.5 28 95.5 H60", "none", "#87939A", 0.7, 'stroke-opacity=".7"')),
        '<rect x="61" y="96" width="134" height="94" rx="3" fill="#0B0D10" stroke="#15181C" stroke-width="1.2"/>',
        '<defs><linearGradient id="screen" gradientUnits="userSpaceOnUse" x1="66" y1="102" x2="190" y2="184">'
        '<stop offset="0" stop-color="#17486B"/><stop offset="1" stop-color="#2E8FC4"/></linearGradient></defs>',
        '<rect x="66" y="102" width="124" height="78" rx="1.5" fill="url(#screen)"/>',
        '<path d="M66 170 L130 102 H162 L88 180 H66 Z" fill="#FFFFFF" fill-opacity=".08"/>',
        fronts.cross((19.5, 117), 9, 3.1, dark, line),
        *fronts.stick((45, 117), 11.2, well, ring, cap, dish),
        *fronts.stick((211, 117), 11.2, well, ring, cap, dish),
        *fronts.faces((236, 117), 8.2, 4.6, "Y B A X", ("#E8E9EC",) * 4, dark, line),
        *fronts.both('<rect x="28" y="135" width="26" height="26" rx="3" fill="#2B3137" stroke="#59636B" stroke-width=".8"/>'),
        *fronts.both(fronts.pill((50, 100.8), 8.6, 5, dark, line)),
        *fronts.both(fronts.pill((48, 168), 9, 4, dark, line)),
    )


def steamdeck() -> Pad:
    colour = "#F4F5F7"
    return Pad(
        name="gamepad-picture-steamdeck",
        maker="steamdeck",
        front=deck_front(),
        scale=BOX_SCALE,
        origin=(BOX_LEFT, TOPS["steamdeck"] - BOX_TOP * BOX_SCALE),
        body=DECK_BODY,
        bumper=DECK_BUMPER,
        trigger=DECK_TRIGGER,
        middle=128,
        sticks=((45, 117), (211, 117)),
        stick_radius=11.2,
        dpad=(19.5, 117),
        arm="M-3.1 -9H3.1V-3.1L0 0L-3.1 -3.1Z",
        face=(236, 117),
        face_apart=8.2,
        face_radius=4.6,
        marks={"a": ("A", colour), "b": ("B", colour), "x": ("X", colour), "y": ("Y", colour)},
        small={"back": (small_pill((50, 100.8), 8.6, 5), ""), "start": (small_pill((206, 100.8), 8.6, 5), "")},
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="only tell whether the sets' files are what this draws")
    args = parser.parse_args()
    stale = []
    for pad in (playstation(), nintendo(), steamdeck()):
        files = drawings(pad)
        wanted = {f"{name}.svg": text for name, text in files.items()}
        manifest = {
            "name": pad.name,
            "description": f"gamepad-picture as the {pad.maker} controller: the front, and a layer per button that shows it lit",
            "authored_by": "tools/draw_gamepad_pictures.py",
            "glyphs": sorted(files),
        }
        wanted["set.json"] = json.dumps(manifest, indent=2) + "\n"
        out = SETS / pad.name
        if args.check:
            stale += [f"{pad.name}/{n}" for n, t in wanted.items() if not (out / n).is_file() or (out / n).read_text() != t]
            continue
        out.mkdir(parents=True, exist_ok=True)
        for name, text in wanted.items():
            (out / name).write_text(text)
    if stale:
        print("draw_gamepad_pictures --check: differs: " + ", ".join(stale), file=sys.stderr)
    return 1 if stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
