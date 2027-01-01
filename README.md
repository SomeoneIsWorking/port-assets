# port-assets

The art every game port in this tree keeps redrawing, in one place instead of
one copy per project.

Everything here is **SVG** and scales; nothing is authored at a pixel size.
What varies between consumers is the cell they rasterise into, and that ranges
from a 2005 font atlas's 18x18 to a modern HUD badge, so the sets are drawn
once in a 72-unit box and checked at the smallest size anything ships them at.

| Set | What it is |
|---|---|
| `sets/console-frames` | A whole picture for an old console's game on a tall screen: a clear 4:3 screen the game shows through (its rectangle is in `tools/draw_console_frames.py`) in a television, with the console under it, as SVG and as a PNG for a consumer that downloads one. `front_loader_portrait` is a grey front-loading console of the eighties, without a maker's name or logo. |
| `sets/controllers` | The front of the controllers players own, in colour: `xbox`, `playstation`, `switch_pro`, `joy_cons` and the handheld `rog_ally`, all in one 256 by 180 box, for a list that shows which one is which (100 pixels and up). A body and its shade are `#F1F2F4` and `#D3D5DB` (`#44464E` and `#2A2B30` on the dark one) and nothing else is, so a program can swap them for another colour. |
| `sets/devices` | Generic keyboard and gamepad silhouettes for device indicators and mapping-column headers. A menu that shows the pad itself in colour takes `controllers/xbox`; `gamepad_front` is one seen level, in flat greys with thin lines, for a help page that points at its buttons (128 pixels and up), and `gamepad_flat` its white silhouette. |
| `sets/gamepad-flat` | Xbox buttons as one white shape with the mark cut out: face buttons, bumpers, triggers, Menu, View, the d-pad with its lit directions, and the sticks (to push, to click, each direction and each axis). For a game that tints its own prompts. |
| `sets/gamepad-picture` | A shaded controller from the front, for a page that shows which button does what (240 pixels wide and up): `gamepad` is the whole pad, and each other file is one button, trigger or direction lit, on the same viewBox, to lay over it. |
| `sets/gamepad-picture-playstation`, `sets/gamepad-picture-nintendo`, `sets/gamepad-picture-steamdeck` | The same as the PlayStation controller, the Switch Pro Controller and the Steam Deck, under the same names by where a button sits and on the same viewBox. `tools/draw_gamepad_pictures.py`. |
| `sets/gamepad-playstation` | PlayStation controller glyphs under the Xbox set's names, so a consumer changes only the set: the four shapes in their colours, L1, R1, L2, R2, L3, R3, Options (`menu`), Create (`view`), the touchpad, and that set's d-pad and sticks. `tools/draw_playstation.py`. |
| `sets/gamepad-nintendo`, `sets/gamepad-steamdeck` | Nintendo Switch and Steam Deck glyphs under the Xbox set's names, by where a button sits: white letters on dark buttons, L, R, ZL, ZR, + (`menu`) and - (`view`) on the one, L1, R1, L2, R2, Menu and View on the other, and that set's d-pad and sticks. `tools/draw_lettered_pads.py`. |
| `sets/gamepad-xbox360` | Xbox 360 controller glyphs — face buttons, bumpers, triggers, d-pad (neutral, **one per direction** and one per axis), sticks (click, each direction and each axis; the cap to push with or without its letter), Guide, Menu and View (the older pads' Start and Back). |
| `sets/hud` | The frames and counters a game HUD is put together from: a heart and its empty shell, a rupee, a round and a square glass button, a meter and its fill. The consumer composites what changes (a glyph or an item icon in a button, a cropped heart or fill). |
| `sets/kenney-xbox`, `sets/kenney-playstation`, `sets/kenney-nintendo`, `sets/kenney-steamdeck`, `sets/kenney-keyboard` | The flat glyphs of [Kenney](https://www.kenney.nl)'s [Input Prompts](https://kenney.nl/assets/input-prompts) (CC0), unchanged, the pads' under the Xbox set's names; the keys are lettered (`key_a`, `key_enter`, `arrow_up`), with the mouse (`mouse_left`, `mouse_wheel_up`). White or coloured shapes with the marks cut out, 48 of the box's 64 units wide. Credit Kenney where they are used. `tools/import_kenney.py`. |
| `sets/zacksly-xbox`, `sets/zacksly-playstation`, `sets/zacksly-nintendo` | The white glyphs of [Zacksly](https://zacksly.itch.io)'s Button Icons and Controls ([Xbox Series](https://zacksly.itch.io/xbox-series-button-icons-and-controls), [PS5](https://zacksly.itch.io/ps5-button-icons-and-controls), [Switch](https://zacksly.itch.io/switch-button-icons-and-controls); CC BY 3.0), unchanged, under the Xbox set's names: the pack's "Full Solid" style, one white shape with the mark cut out. No `dpad_horizontal` and `dpad_vertical`; `guide` is the maker's logo on Xbox and PlayStation. **Credit is required** where they are used: "Button Icons and Controls by Zacksly (CC BY 3.0, https://zacksly.itch.io)", and a note if they are changed. `tools/import_kenney.py --pack zacksly`. |
| `sets/keyboard` | Key caps, the four arrow keys, the mouse's buttons and the mouse itself. The **label is not baked in** — the consumer composites the key that is actually bound, so a rebind changes the prompt with no new asset. Labels are lettered in the set's own typeface, `fonts/NotoSans-Bold-keys.ttf` (`port_assets.key_font()`, SIL OFL 1.1, reproduced by `tools/subset_key_font.py`), so a consumer that letters a key at runtime draws the same letters. Taken from zelda3d, which is why it is here rather than in that project. |
| `sets/stone-keyboard` | A keyboard for typing a name, as grey stone keys in a ring of stone and gold: the key and its lit state's lettering, the wide keys, the page tab, Cancel and OK, the panel, its corners and the plate the name stands on. The letters are not baked in: the consumer composites them. `tools/draw_stone_keyboard.py`. |
| `sets/touch-controls` | Circular direction buttons and font-independent action silhouettes: attack, smash, interact, jump, roll, powers, pause, four ability marks, and what an adventure game's prompts name on a touch screen: sword, shield, target, view, map, bag, stick, tap, confirm, back, skip, options. |
| `sets/touch-painted` | Touch buttons' marks painted as an adventure game's item icons are, in colour with light, shade and a dark outline, for a layer that also shows the game's own icons: target, options, confirm, back, skip. Drawn by hand as SVG for this set (MIT, as the rest); no game's picture was used. |

## Using it from a project

```python
import port_assets
port_assets.sets()                             # ['console-frames', 'controllers', 'devices', 'gamepad-flat', 'gamepad-nintendo', 'gamepad-picture', 'gamepad-picture-nintendo', 'gamepad-picture-playstation', 'gamepad-picture-steamdeck', 'gamepad-playstation', 'gamepad-steamdeck', 'gamepad-xbox360', 'hud', 'kenney-keyboard', 'kenney-nintendo', 'kenney-playstation', 'kenney-steamdeck', 'kenney-xbox', 'keyboard', 'stone-keyboard', 'touch-controls', 'touch-painted', 'zacksly-nintendo', 'zacksly-playstation', 'zacksly-xbox']
port_assets.names('gamepad-xbox360')           # every glyph, checked against the files
port_assets.path('gamepad-xbox360', 'dpad_up') # -> .../dpad_up.svg
port_assets.path('devices', 'keyboard')         # generic device indicator
port_assets.key_font()                         # the typeface key labels use
python3 tools/draw_keyboard.py --label ENTER   # a labelled cap, to stdout
python3 tools/draw_keyboard.py --label ESC --label-only  # its letters alone, for a cap stretched at runtime
```

`resolve()` looks at `$PORT_ASSETS_DIR`, then `$SHARED_DIR/port-assets`, then
the sibling checkout the standard `shared/` layout implies, and **refuses by
naming every path it tried** rather than falling back to an in-tree copy. A
stale vendored copy that silently wins is the failure this split exists to end.

`names()` refuses a set whose manifest and files disagree in either direction.
A consumer that publishes ten of eleven glyphs draws a blank for one prompt and
looks like a game bug.

## The design rules, and why each one is here

Every one of these was learned by rasterising something that looked fine at
72x72 and was useless at 18x18. **Look at `tools/sheet.py` output before
accepting a glyph** — over a light, a dark and a mid-tone background, zoomed
with a point filter so the pixels are the pixels.

- **Fill and outline in opposite tones.** A face button is a coloured disc in a
  dark rim; a shoulder or stick is a dark body in a light rim. Whatever the
  background, one of the two carries the shape. A mark drawn in the outline's
  own colour vanishes into a background of that tone.
- **Letters are round-capped strokes** (`lettering()` in the author script): one
  weight in every letter, and clean ends when rasterised small.
- **Name the thing, do not recolour it.** `LB` and `RB` and `LT` and `RT` all
  say so in two letters. An earlier set drew a single `R` and distinguished
  bumper from trigger by *inverting the fill*; the report that killed it
  asked whether R meant RB or RT. Inverted colour is not a cue a
  player can act on.
- **Give the same family different silhouettes as well.** A bumper is the flat
  bar across the top of the pad; a trigger is the paddle underneath. When two
  small letters blur, the outline is what is left.
- **Device icons read from their outline first.** The keyboard is low and wide;
  the gamepad has a narrow centre and visible handles. Dense key grids and busy
  centre controls looked descriptive at 72 units but became a calculator and an
  undifferentiated blob in an 18-pixel character-select cell.
- **A direction is shown by lighting the arm, not by an interior mark.** The
  d-pad's named arm is filled; the stick's named direction hangs a solid wedge
  off the cap. Measured alternatives that failed at 18x18: an arm inset to keep
  a rim (a 2-pixel dot), an arrowhead drawn inside the arm (invisible), the cap
  nudged off-centre inside a travel ring (four identical circles).
- **One glyph per meaning.** The d-pad had a single unlit cross for all four
  directions once, and a screen offering four d-pad choices drew the same
  picture four times — strictly less than the `[UP] [LEFT]` text it replaced.
  `tests/test_sets.py` now fails if two members of a direction family
  rasterise identically.

## Checking a change

```sh
python3 tests/test_sets.py                        # every set; ctest-style, 77 = SKIP
python3 tools/sheet.py gamepad-xbox360            # look at it at 18px
python3 tools/sheet.py gamepad-xbox360 --size 48  # and at a HUD size
python3 tools/draw_xbox360.py --check             # the SVGs match their author script
python3 tools/draw_playstation.py --check         # so do the PlayStation ones
python3 tools/draw_lettered_pads.py --check       # and the Nintendo and Steam Deck ones
python3 tools/draw_flat_prompts.py --check         # and the one-colour ones
python3 tools/draw_controllers.py --check          # the controllers do too
python3 tools/draw_gamepad_pictures.py --check     # and the controllers with their lit buttons
python3 tools/draw_devices.py --check              # the device silhouettes do too
python3 tools/draw_touch_controls.py --check       # touch direction buttons stay consistent
```

The `draw_*.py` scripts author the sets and the SVGs are **checked in** — a
consumer never needs them. They exist so the set stays internally consistent
as it grows: one place holds the palette, the stroke weights and the geometry,
so a glyph added next year matches the ones drawn today instead of being
eyeballed against them. `--check` is the ratchet that keeps the two in step.

## Licence and what the art is not

MIT — see `LICENSE` — except the sets by other authors, each with its own `LICENSE.txt`: `sets/kenney-*` (Kenney, CC0) and
`sets/zacksly-*` (Zacksly, CC BY 3.0, credit required). **Every other glyph here is drawn from scratch**, except the Xbox, PlayStation and Switch Pro
controllers of `sets/controllers`, `sets/gamepad-picture-playstation` and `sets/gamepad-picture-nintendo`, made from the MIT-licensed drawings in `tools/controllers` (its `LICENSE`), in
`tools/draw_*.py`, and no console manufacturer's art is copied, traced or
shipped. That is deliberate and it is the reason the sets exist: the obvious
source for button prompts is a console build's own font atlas, and using one
means asking the player to own that build. The shapes here are the generic
public forms of the controls (a cross, a bar, a paddle, a lettered disc), not
anyone's assets.

`sets/keyboard` follows the design used in zelda3d.

## Adding a set

A directory under `sets/`, a `set.json` declaring its glyphs, and an entry in
`FAMILIES` in the selftest for any group a player must tell apart. If it is
authored by a script, add the script and wire its `--check`.

Built with AI assistance (Claude and other LLMs).
