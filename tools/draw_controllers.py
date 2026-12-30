#!/usr/bin/env python3
"""Draws the controllers set: the front of the controllers players own, each told apart by its shape and colours.

Writes sets/controllers/*.svg and set.json. The drawings are simplified by hand and carry no logo.
"""

import argparse
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "sets" / "controllers"
INK = "#1B1B20"
# The body of a controller and its shaded parts: these two only there, so that a program can swap them for another
# colour of the same controller. A dark controller has a pair of its own.
BODY, BODY_SHADE = "#F1F2F4", "#D3D5DB"
DARK_BODY, DARK_SHADE = "#44464E", "#2A2B30"
MIRROR = 'transform="matrix(-1 0 0 1 256 0)"'
Point = tuple[float, float]


def svg(*body: str) -> str:
    """Every drawing fills the same 256 by 180 box, so they stand at one height side by side."""
    return "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 54 256 180" width="256" height="180">',
            '  <g stroke-linejoin="round" stroke-linecap="round">',
            *(f"  {line}" for line in body),
            "  </g>",
            "</svg>",
            "",
        ]
    )


def path(d: str, fill: str, stroke: str = INK, width: float = 2, more: str = "") -> str:
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {more}/>'.replace(" />", "/>")


def circle(at: Point, r: float, fill: str, stroke: str = "none", width: float = 1.5) -> str:
    return f'<circle cx="{at[0]}" cy="{at[1]}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def pill(at: Point, w: float, h: float, fill: str, stroke: str = "none") -> str:
    x, y, r = at[0] - w / 2, at[1] - h / 2, min(w, h) / 2
    return f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{r:g}" fill="{fill}" stroke="{stroke}"/>'


def both(line: str) -> list[str]:
    """`line` and its mirror image."""
    return [line, f"<g {MIRROR}>{line}</g>"]


def stick(at: Point, r: float, well: str, ring: str, cap: str, dish: str) -> list[str]:
    x, y = at
    return [
        circle(at, r, well, INK),
        circle((x, y + r * 0.05), r * 0.82, ring),
        circle((x, y - r * 0.05), r * 0.74, cap),
        circle((x, y - r * 0.05), r * 0.5, dish),
    ]


def cross(at: Point, arm: float, half: float, fill: str, stroke: str = INK) -> str:
    x, y = at
    d = (
        f"M{x - half:g} {y - arm:g} h{2 * half:g} v{arm - half:g} h{arm - half:g} v{2 * half:g} h{half - arm:g} "
        f"v{arm - half:g} h{-2 * half:g} v{half - arm:g} h{half - arm:g} v{-2 * half:g} h{arm - half:g} Z"
    )
    return path(d, fill, stroke, 1.5)


LETTERS = {
    "A": "M-3.4 4 L0 -4 L3.4 4 M-2.2 1.6 H2.2",
    "B": "M-2.6 -4 V4 H0.6 A2.1 2.1 0 0 0 0.6 -0.2 H-2.6 M0.4 -0.2 A1.9 1.9 0 0 0 0.4 -4 H-2.6",
    "X": "M-3 -4 L3 4 M3 -4 L-3 4",
    "Y": "M-3.2 -4 L0 0.2 L3.2 -4 M0 0.2 V4",
    "triangle": "M0 -4 L4 3 H-4 Z",
    "circle": "M4 0 A4 4 0 1 1 -4 0 A4 4 0 1 1 4 0 Z",
    "square": "M-3.5 -3.5 H3.5 V3.5 H-3.5 Z",
}


def faces(
    at: Point, apart: float, r: float, names: str, inks: tuple[str, str, str, str], cap: str, edge: str = "none"
) -> list[str]:
    """The four buttons, `names` and `inks` from the top clockwise."""
    x, y = at
    spots = ((x, y - apart), (x + apart, y), (x, y + apart), (x - apart, y))
    lines = []
    for spot, name, ink in zip(spots, names.split(), inks, strict=True):
        lines.append(circle(spot, r, cap, edge, 1.2))
        lines.append(
            f'<path transform="translate({spot[0]:g} {spot[1]:g}) scale({r / 9.2:.3g})" d="{LETTERS[name]}" '
            f'fill="none" stroke="{ink}" stroke-width="2"/>'
        )
    return lines


def xbox() -> str:
    white, shade = BODY, BODY_SHADE
    dark, cap, dish = "#26262B", "#4A4B52", "#5E6068"
    body = (
        "M128 68 C112 68 100 68 88 67 C68 65 45 67 33 87 C21 108 10 152 6 186 C3 215 12 231 29 231 "
        "C45 231 53 216 61 202 C69 187 78 180 94 180 H162 C178 180 187 187 195 202 C203 216 211 231 227 231 "
        "C244 231 253 215 250 186 C246 152 235 108 223 87 C211 67 188 65 168 67 C156 68 144 68 128 68 Z"
    )
    grip = "M7.5 180 C4 213 12 229.5 29 229.5 C44 229.5 52 215 60 201 C64 193 69 187 75 183.5 C52 186 40 206 25 206 C14 206 8.5 195 7.5 180 Z"
    return svg(
        *both(path("M31 92 C38 70 56 58 79 57.5 C90 57.3 96 59 99 63 L101 69 L70 76 Z", "#3A3B41")),
        path(body, white),
        *both(path(grip, shade, "none", 0)),
        path("M92 68 C96 79 101 85 112 85 H144 C155 85 160 79 164 68 Z", "#2B2C31"),
        circle((128, 76), 5.6, "#FFFFFF"),
        *stick((61, 101), 20, shade, dark, cap, dish),
        *stick((160, 134), 20, shade, dark, cap, dish),
        circle((96, 134), 20, shade, INK),
        cross((96, 134), 15, 5.2, "#33343A"),
        *faces((193, 101), 17, 9.2, "Y B A X", ("#F6C83A", "#FF5F55", "#7ED957", "#5AA9FF"), dark),
        circle((108, 101), 6, dark),
        circle((148, 101), 6, dark),
        '<path d="M105.1 100.1 h3.8 v3.8 h-3.8 z M107.1 98.1 h3.8 v3.8 M145 98.2 h6 m-6 2.8 h6 m-6 2.8 h6" '
        'fill="none" stroke="#F0F0F2" stroke-width="1.1"/>',
        pill((128, 111), 11, 5, dark),
    )


def playstation() -> str:
    white, shade = BODY, "#D6D9E0"
    black, cap, dish, grey = "#232328", "#3D3E45", "#50525B", "#7D818C"
    body = (
        "M128 71 H176 C187 62 212 61 221 74 C234 94 246 140 250 180 C252 213 243 231 227 231 "
        "C212 231 204 216 197 199 C191 184 185 177 172 177 H84 C71 177 65 184 59 199 C52 216 44 231 29 231 "
        "C13 231 4 213 6 180 C10 140 22 94 35 74 C44 61 69 62 80 71 Z"
    )
    middle = (
        "M88 116 C76 116 70 126 66 143 C62 160 60 178 59.5 197 C65 184 71 177 84 177 H172 C185 177 191 184 196.5 197 "
        "C196 178 194 160 190 143 C186 126 180 116 168 116 Z"
    )
    lozenge = "M-5 -14.5 Q-5 -17 -2.5 -17 H2.5 Q5 -17 5 -14.5 V-9 L0 -4 L-5 -9 Z"
    return svg(
        *both(path("M37 74 C42 59 68 56 80 65 L82 72 L60 78 Z", "#3A3B41")),
        path(body, white),
        path(middle, black, "none", 0),
        path("M82 71.5 H174 L169 112 Q168 120 160 120 H96 Q88 120 87 112 Z", white, "#A7ABB6", 1.5),
        *both('<path d="M81.4 78 L85.6 113" fill="none" stroke="#4DB2FF" stroke-width="2.4"/>'),
        *(
            f'<path transform="translate(54 105) rotate({turn})" d="{lozenge}" fill="{shade}" stroke="#A7ABB6" stroke-width="1.2"/>'
            for turn in (0, 90, 180, 270)
        ),
        *faces((202, 105), 15.5, 8.4, "triangle circle X square", (grey, grey, grey, grey), white, "#A7ABB6"),
        *both(pill((72.5, 85), 4, 9, shade, "#A7ABB6")),
        *stick((93, 146), 18.5, "#17171B", "#0E0E11", cap, dish),
        *stick((163, 146), 18.5, "#17171B", "#0E0E11", cap, dish),
        circle((128, 144), 5, "#5B5E68"),
        pill((128, 157), 11, 4, "#5B5E68"),
    )


def switch_pro() -> str:
    dark, grip, well = DARK_BODY, DARK_SHADE, "#2F3036"
    cap, dish, light = "#5C5F69", "#6E717C", "#E8E9EC"
    body = (
        "M128 66 C108 66 92 64 76 64 C52 64 36 76 28 98 C16 130 8 164 6 190 C4 216 13 231 28 231 "
        "C42 231 50 220 58 206 C66 192 74 186 90 186 H166 C182 186 190 192 198 206 C206 220 214 231 228 231 "
        "C243 231 252 216 250 190 C248 164 240 130 228 98 C220 76 204 64 180 64 C164 64 148 66 128 66 Z"
    )
    side = "M25 107 C15 134 8.5 165 7 190 C5 215 13.5 230 28 230 C41 230 49 219 57 205.5 C46 170 44 140 25 107 Z"
    return svg(
        *both(path("M32 88 C40 68 56 58 78 57.5 C88 57.5 94 60 97 65 L70 74 Z", "#26272C")),
        path(body, dark),
        *both(path(side, grip, "none", 0)),
        *stick((62, 104), 19.5, well, "#17171B", cap, dish),
        *stick((158, 138), 19.5, well, "#17171B", cap, dish),
        cross((98, 138), 15, 5.2, "#26272C"),
        *faces((194, 104), 17, 9.2, "X A B Y", (light, light, light, light), "#26272C"),
        '<path d="M95 84 h8 M157 84 h8 M161 80 v8" fill="none" stroke="#E8E9EC" stroke-width="2.4"/>',
        '<rect x="107.5" y="99.5" width="9" height="9" rx="2" fill="#26272C"/>',
        circle((112, 104), 2.4, light),
        circle((144, 104), 5.4, "#26272C"),
        circle((144, 104), 3, "none", light, 1.3),
    )


def rog_ally() -> str:
    white, shade, line = BODY, BODY_SHADE, "#A9AEBA"
    dark, cap, dish = "#26262B", "#3F4047", "#53555E"
    body = (
        "M30 90 H226 C238 90 245 97 247 108 C251 124 254 146 253 164 C252 184 243 199 230 199 C222 199 214 196 204 195 "
        "H52 C42 196 34 199 26 199 C13 199 4 184 3 164 C2 146 5 124 9 108 C11 97 18 90 30 90 Z"
    )
    grip = "M4 143 L26 178 Q33 189 46 194.5 C38 196 32 198 26 198 C14 198 5 184 4 164 Z"
    speaker = "".join(
        circle((39 + 3.4 * column - 0.5 * row, 160 + 3.4 * row), 0.95, "#6A6E7A")
        for row in range(8)
        for column in range(4)
    )
    return svg(
        *both(path("M19 95 C22 87 30 84 40 84 H54 L57 91 H26 Z", "#3A3B41")),
        path(body, white),
        *both(path(grip, shade, "none", 0)),
        *both(path("M4 143 L26 178 Q33 189 46 194.5", "none", line, 1.4)),
        '<rect x="56" y="93.5" width="144" height="98" rx="3" fill="#101014" stroke="#1B1B20" stroke-width="1.5"/>',
        '<defs><linearGradient id="screen" gradientUnits="userSpaceOnUse" x1="61" y1="104" x2="195" y2="180"><stop offset="0" stop-color="#3B2A78"/>'
        '<stop offset="1" stop-color="#7A4DF0"/></linearGradient></defs>',
        '<rect x="61" y="104" width="134" height="76" rx="1.5" fill="url(#screen)"/>',
        '<path d="M61 170 L127 104 H160 L84 180 H61 Z" fill="#FFFFFF" fill-opacity=".08"/>',
        circle((25, 112), 13.6, "none", "#48D6FF", 2),
        *stick((25, 112), 11.8, shade, dark, cap, dish),
        circle((217.5, 138), 13.6, "none", "#FF5FC4", 2),
        *stick((217.5, 138), 11.8, shade, dark, cap, dish),
        circle((38.5, 138), 11.6, shade, line),
        cross((38.5, 138), 9, 3.2, dark),
        *faces((231, 111), 9, 5.2, "Y B A X", ("#F6C83A", "#FF5F55", "#7ED957", "#5AA9FF"), dark),
        *both(pill((49.5, 105), 5, 7.6, dark)),
        *both(pill((49.5, 117), 5, 7.6, dark)),
        *both(speaker),
    )


def joy_cons() -> str:
    """The two halves side by side, as they are held together."""
    dark, cap, dish = "#26262B", "#4A4B52", "#5E6068"
    left = "M112 62 H92 C70 62 58 76 58 98 V190 C58 212 70 226 92 226 H112 Z"
    right = "M144 62 H164 C186 62 198 76 198 98 V190 C198 212 186 226 164 226 H144 Z"
    lone = ((85, 146), (97, 158), (85, 170), (73, 158))
    faces_at = (171, 104)
    return svg(
        path("M100 60 H116 V228 H100 Z M140 60 H156 V228 H140 Z", "#3A3B41"),
        path(left, "#2FB4E0"),
        path(right, "#F2564B"),
        *stick((85, 104), 17, "#1F1F24", dark, cap, dish),
        *(circle(at, 6.4, dark) for at in lone),
        *faces(faces_at, 12, 6.6, "X A B Y", ("#E8E9EC",) * 4, dark),
        *stick((171, 158), 17, "#1F1F24", dark, cap, dish),
        '<path d="M96 74 h8 M152 74 h8 M156 70 v8" fill="none" stroke="#1F1F24" stroke-width="2.6"/>',
        '<rect x="94" y="187" width="8" height="8" rx="1.6" fill="#26262B"/>',
        circle((158, 191), 4.6, dark),
    )


def build() -> dict[str, str]:
    return {
        "joy_cons": joy_cons(),
        "playstation": playstation(),
        "rog_ally": rog_ally(),
        "switch_pro": switch_pro(),
        "xbox": xbox(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="only tell whether the set's files are what this draws")
    args = parser.parse_args()
    glyphs = build()
    if args.check:
        stale = [name for name, drawing in glyphs.items() if (OUT / f"{name}.svg").read_text() != drawing]
        print("draw_controllers --check: " + (f"differs: {', '.join(stale)}" if stale else "all match"))
        return 1 if stale else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, drawing in glyphs.items():
        (OUT / f"{name}.svg").write_text(drawing)
    manifest = {
        "name": "controllers",
        "description": "The front of the controllers players own, for lists that show which one is which",
        "authored_by": "tools/draw_controllers.py",
        "glyphs": sorted(glyphs),
    }
    (OUT / "set.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
