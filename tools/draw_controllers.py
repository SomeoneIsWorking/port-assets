#!/usr/bin/env python3
"""Draws the controllers set: the front of the controllers players own, each told apart by its shape and colours.

Writes sets/controllers/*.svg and set.json. None carries a logo. The Xbox, PlayStation and Switch Pro ones are the
drawings of tools/controllers (its LICENSE) without theirs; the others are drawn here to match.
"""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "sets" / "controllers"
INK = "#172129"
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


def path(d: str, fill: str, stroke: str = INK, width: float = 0.8, more: str = "") -> str:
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
        circle((x, y + r * 0.03), r, well, "#546169", 0.6),
        circle(at, r * 0.84, ring),
        circle((x, y - r * 0.03), r * 0.76, cap, "#748189", 0.5),
        circle((x, y - r * 0.03), r * 0.63, dish, INK, 0.8),
    ]


def cross(at: Point, arm: float, half: float, fill: str, stroke: str = INK) -> str:
    x, y = at
    d = (
        f"M{x - half:g} {y - arm:g} h{2 * half:g} v{arm - half:g} h{arm - half:g} v{2 * half:g} h{half - arm:g} "
        f"v{arm - half:g} h{-2 * half:g} v{half - arm:g} h{half - arm:g} v{-2 * half:g} h{arm - half:g} Z"
    )
    return path(d, fill, stroke, 0.6)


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
    at: Point, apart: float, r: float, names: str, inks: tuple[str, str, str, str], cap: str, edge: str = "#657179"
) -> list[str]:
    """The four buttons, `names` and `inks` from the top clockwise."""
    x, y = at
    spots = ((x, y - apart), (x + apart, y), (x, y + apart), (x - apart, y))
    lines = []
    for spot, name, ink in zip(spots, names.split(), inks, strict=True):
        lines.append(circle(spot, r, cap, edge, 0.5))
        lines.append(
            f'<path transform="translate({spot[0]:g} {spot[1]:g}) scale({r / 9.2:.3g})" d="{LETTERS[name]}" '
            f'fill="none" stroke="{ink}" stroke-width="1.3"/>'
        )
    return lines


SOURCES = Path(__file__).resolve().parent / "controllers"
SVG = "http://www.w3.org/2000/svg"
HREF = "{http://www.w3.org/1999/xlink}href"


def expanded(node: ET.Element, shapes: dict[str, ET.Element]) -> ET.Element:
    """`node` with every `use` made the shape it names, for programs whose SVG reader knows none."""
    if node.tag == f"{{{SVG}}}use":
        group = ET.Element(f"{{{SVG}}}g", {key: value for key, value in node.attrib.items() if key != HREF})
        group.append(expanded(shapes[node.attrib[HREF].removeprefix("#")], shapes))
        return group
    copy = ET.Element(node.tag, {key: value for key, value in node.attrib.items() if key != "id"})
    copy.extend(expanded(child, shapes) for child in node)
    return copy


def adopted(
    name: str, body: tuple[str, str], fill: str, painted: tuple[str, ...], replaced: dict[str, str | None]
) -> str:
    """`tools/controllers/<name>.svg` in the set's box. The paths starting with one of `painted` take `body` as their
    gradient instead of `fill`; the groups `replaced` names, which hold a logo, become the shape given or go."""
    ET.register_namespace("", SVG)
    root = ET.parse(SOURCES / f"{name}.svg").getroot()
    shapes = {node.attrib["id"]: node for node in root.iter() if "id" in node.attrib}
    for node in root.iter(f"{{{SVG}}}path"):
        if node.attrib["d"].startswith(painted):
            assert node.attrib["fill"] == f"url(#{fill})"
            node.attrib["fill"] = "url(#body)"
    for group, shape in replaced.items():
        held = shapes[group]
        kept = {"transform": held.attrib["transform"]}
        held.clear()
        held.attrib.update(kept)
        if shape is not None:
            held.append(ET.fromstring(shape.replace("<circle", f'<circle xmlns="{SVG}"')))
    gradients = "".join(
        ET.tostring(node, encoding="unicode").replace(f' xmlns="{SVG}"', "").strip()
        for node in root.iter()
        if node.tag.endswith("Gradient")
    )
    drawing = ET.tostring(expanded(shapes["controller"], shapes), encoding="unicode")
    drawing = drawing.replace(f' xmlns="{SVG}"', "")
    height = float(root.attrib["height"]) * 0.32
    return svg(
        f"<defs>{' '.join(gradients.split())}{body_gradient(body, (240, 120, 520, 560))}</defs>",
        f'<g transform="matrix(.32 0 0 .32 0 {54 + (180 - height) / 2:g})" stroke-linejoin="miter" stroke-linecap="butt">',
        " ".join(drawing.split()),
        "</g>",
    )


def body_gradient(colours: tuple[str, str], line: tuple[int, int, int, int]) -> str:
    """Along `line` in the drawing's own units: nanosvg shades no gradient given in shares of its shape."""
    x1, y1, x2, y2 = line
    return (
        f'<linearGradient id="body" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
        f'<stop offset="0" stop-color="{colours[0]}"/>'
        f'<stop offset="1" stop-color="{colours[1]}"/></linearGradient>'
    )


def xbox() -> str:
    light = '<circle r="24" fill="#FFFFFF" stroke="#748087" stroke-width="1.2"/>'
    return adopted("xbox", (BODY, BODY_SHADE), "face", ("M180 47C231 38",), {"xbox-button": light})


def playstation() -> str:
    button = '<circle r="19" fill="#59666f" stroke="#63717b" stroke-width="1.2"/>'
    return adopted(
        "playstation", (BODY, BODY_SHADE), "white", ("M133 53C166 43", "M262 42Q400 33"), {"ps-button": button}
    )


def switch_pro() -> str:
    return adopted(
        "switch_pro",
        (DARK_BODY, DARK_SHADE),
        "face",
        ("M153 57C218 34 300 40 400 39C500 40 582 34 647 57C696 75 716",),
        {"switch-mark": None},
    )


def rog_ally() -> str:
    line, well, ring = "#A4AFBA", "#202A31", "#141E25"
    dark, cap, dish = "#303A41", "#536169", "#38444C"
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
        f"<defs>{body_gradient((BODY, BODY_SHADE), (100, 100, 170, 205))}</defs>",
        *both(path("M19 95 C22 87 30 84 40 84 H54 L57 91 H26 Z", "#2C353B")),
        path(body, "url(#body)"),
        *both(path(grip, "#172129", "none", 0, 'fill-opacity=".1"')),
        *both(path("M4 143 L26 178 Q33 189 46 194.5", "none", line, 0.8)),
        '<rect x="56" y="93.5" width="144" height="98" rx="3" fill="#101014" stroke="#1B1B20" stroke-width="1.5"/>',
        '<defs><linearGradient id="screen" gradientUnits="userSpaceOnUse" x1="61" y1="104" x2="195" y2="180"><stop offset="0" stop-color="#3B2A78"/>'
        '<stop offset="1" stop-color="#7A4DF0"/></linearGradient></defs>',
        '<rect x="61" y="104" width="134" height="76" rx="1.5" fill="url(#screen)"/>',
        '<path d="M61 170 L127 104 H160 L84 180 H61 Z" fill="#FFFFFF" fill-opacity=".08"/>',
        circle((25, 112), 13.6, "none", "#48D6FF", 2),
        *stick((25, 112), 11.8, well, ring, cap, dish),
        circle((217.5, 138), 13.6, "none", "#FF5FC4", 2),
        *stick((217.5, 138), 11.8, well, ring, cap, dish),
        circle((38.5, 138), 11.6, well, line, 0.6),
        cross((38.5, 138), 9, 3.2, dark),
        *faces((231, 111), 9, 5.2, "Y B A X", ("#F6C83A", "#FF5F55", "#7ED957", "#5AA9FF"), dark),
        *both(pill((49.5, 105), 5, 7.6, dark)),
        *both(pill((49.5, 117), 5, 7.6, dark)),
        *both(speaker),
    )


def joy_cons() -> str:
    """The two halves side by side, as they are held together."""
    dark, well, ring, cap, dish = "#303A41", "#202A31", "#141E25", "#536169", "#38444C"
    left = "M112 62 H92 C70 62 58 76 58 98 V190 C58 212 70 226 92 226 H112 Z"
    right = "M144 62 H164 C186 62 198 76 198 98 V190 C198 212 186 226 164 226 H144 Z"
    lone = ((85, 146), (97, 158), (85, 170), (73, 158))
    faces_at = (171, 104)
    return svg(
        path("M100 60 H116 V228 H100 Z M140 60 H156 V228 H140 Z", "#3A3B41"),
        path(left, "#2FB4E0"),
        path(right, "#F2564B"),
        *stick((85, 104), 17, well, ring, cap, dish),
        *(circle(at, 6.4, dark, "#657179", 0.5) for at in lone),
        *faces(faces_at, 12, 6.6, "X A B Y", ("#E8E9EC",) * 4, dark),
        *stick((171, 158), 17, well, ring, cap, dish),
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
