# Control-surface MIDI

✅ Standalone (in Controller Mode) · ➖ Desktop (host side) · ✅ Validator (maps) · ❌ Agent skill

Every MPC and Force control surface speaks USB MIDI. Its buttons and pads send notes, its knobs,
wheel and touch strip send controller changes, and the computer lights its LEDs, colours its pads
and draws on its OLED displays by sending MIDI back. This folder specifies those messages, model
by model, so software other than MPC can use the hardware as a controller.

Use it together with [Controller Mode](../controller-mode/README.md), which is how a standalone
MPC hands its control surface to a computer. Its screen is covered separately by
[Controller Mode remote screen](../controller-mode-screen/README.md).

> [!IMPORTANT]
> **Controller Mode first.** A standalone-capable MPC or Force hands its controls to a computer
> only in Controller Mode; while it runs its own software, its controls drive that software. Put
> the device in Controller Mode ([entering-and-leaving.md](../controller-mode/docs/entering-and-leaving.md))
> before sending or expecting these messages. Controller-only models, such as MPC Studio mk II, are
> USB MIDI devices all the time.

## Scope

Covered: buttons and their LEDs, pads (notes, pressure, colour), Q-Link knobs, the data wheel,
touch strips, the Force crossfader, and drawing on OLED displays.

Not covered: device setup and configuration messages (port modes, device handshake, firmware,
audio interface, pad sensitivity and keybed settings, LED brightness levels). The control surface
works with its default settings.

## Availability

| Model | Map |
| --- | --- |
| MPC X, MPC X SE | [mpc-x](docs/maps/mpc-x.md) |
| MPC Live, MPC Touch | [mpc-live](docs/maps/mpc-live.md) |
| MPC Live II | [mpc-live-ii](docs/maps/mpc-live-ii.md) |
| MPC Live III | [mpc-live-iii](docs/maps/mpc-live-iii.md) |
| MPC XL | [mpc-xl](docs/maps/mpc-xl.md) |
| MPC One, MPC One+ | [mpc-one](docs/maps/mpc-one.md) |
| MPC One (Gen 2) | [mpc-one-gen-2](docs/maps/mpc-one-gen-2.md) |
| MPC Studio mk II | [mpc-studio-mk-ii](docs/maps/mpc-studio-mk-ii.md) |
| MPC Key 61 | [mpc-key-61](docs/maps/mpc-key-61.md) |
| MPC Key 37 | [mpc-key-37](docs/maps/mpc-key-37.md) |
| MPC Key 37 (Gen 2) | [mpc-key-37-gen-2](docs/maps/mpc-key-37-gen-2.md) |
| Force | [force](docs/maps/force.md) |
| MPC Renaissance, MPC Studio, MPC Element, MPC Studio Black (legacy; not used by MPC 3) | believed to share the [mpc-x](docs/maps/mpc-x.md) tables |

[docs/maps/README.md](docs/maps/README.md) lists every model with its SysEx model ID.

Which port to open is in Controller Mode's
[control surface page](../controller-mode/docs/control-surface.md).

## Quick start

1. Find the model in the table above and open its map page.
2. Open the control surface's MIDI input and output ports.
3. Buttons arrive as notes on channel 1 and pads as notes on channel 10. Knobs arrive as relative
   CCs on channel 1.
4. To light a button, send a CC on channel 1, with the LED's CC number and value `0x03` for on or
   `0x00` for off ([buttons-and-leds.md](docs/buttons-and-leds.md)).
5. To colour a pad, send the pad colour SysEx ([pads.md](docs/pads.md#pad-colour)).

Nothing in this folder has been tested against hardware by the authors of this document. The
values come from the MPC software, which drives every current model listed. MPC 3 does not use the
legacy controllers.

## Contents

| Path | What it is |
| --- | --- |
| [docs/protocol.md](docs/protocol.md) | Channels, message conventions, SysEx header and model IDs. Read first. |
| [docs/buttons-and-leds.md](docs/buttons-and-leds.md) | Button notes and LED values for every kind of LED |
| [docs/pads.md](docs/pads.md) | Pad notes, pressure, four-zone pads and pad colour |
| [docs/knobs-and-strips.md](docs/knobs-and-strips.md) | Q-Links, data wheel, touch strip and crossfader |
| [docs/oled-displays.md](docs/oled-displays.md) | Drawing on the OLED displays |
| [docs/maps/](docs/maps/README.md) | One page per model: every note and CC (generated) |
| [data/](data/) | The same maps as JSON, one file per map. The source of truth for the map pages. |
| [tools/mapgen.py](tools/mapgen.py) | Validates `data/` and regenerates `docs/maps/` |

For software, read the JSON: each control has a stable `control` ID that means the same function
on every model, so code can work across models by ID rather than by note number.

## Next steps

- Read [protocol.md](docs/protocol.md) first, then your model's [map](docs/maps/README.md).
- Put the device in Controller Mode: [Controller Mode](../controller-mode/README.md).
- Draw on its touch screen too: [Controller Mode remote screen](../controller-mode-screen/README.md).
