# Ableton Live Control mode

✅ Standalone · ❌ Desktop · ❌ Validator · ✅ Agent skill

MPC and Force hardware have a mode in which the unit stops being a self-contained instrument and becomes
a control surface for a DAW: the touch screen shows an 8 × 8 clip matrix, a mixer and a device-parameter
page, and the pads, buttons and Q-Links are handed to the DAW. The mode was designed for Ableton Live and
is driven by a control-surface script on the Live side, but the unit itself only speaks a MIDI protocol
(notes, CCs and a small SysEx vocabulary) and holds no Live-specific logic. This folder documents that
protocol so that **other software – another DAW, a performance tool, a test harness – can drive the same
MPC user interface**.

It is for developers writing the *host* side. Nothing is installed on the MPC.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC / Force standalone | ✅ Yes: MPC X, MPC X SE, MPC XL, MPC Live, MPC Live II, MPC Live III, MPC One, MPC One+, MPC One (Gen 2), MPC Key 37 (Gen 2), Force | 3.11 or later |
| MPC desktop (macOS / Windows) | ❌ No – the mode does not exist in the desktop application | – |

The unit must be in standalone mode with the mode selected by the user (it appears as **Control** /
**Ableton Live Control**). The link is either the unit's *Remote MIDI* network service (Wi-Fi or
Ethernet) or, on newer models, a dedicated USB MIDI port. See
[docs/protocol-overview.md](docs/protocol-overview.md#3-transport) for which models have which, and for
the parts of the transport that are not yet documented.

## Quick start

1. Open a bidirectional MIDI connection to the unit's Live Control port.
2. Send a ping with the broadcast model ID: `F0 47 00 7F 00 F7`.
3. Read the pong `F0 47 00 <model> 01 F7`. `<model>` is `3A` or `3B` for an MPC, `40` for a Force. Use it
   in every later SysEx.
4. Paint something. With model `3B`, this shows one stopped clip named "Hello" in the top-left slot:

   ```
   B0 08 01                                   scene count = 1 (always first)
   90 08 06                                   track 0 is an audio track
   90 18 02                                   slot (0,0) = has clip, stopped
   B0 18 16                                   slot (0,0) colour = palette 22
   F0 47 00 3B 10 00 10 00 05 48 65 6C 6C 6F F7   slot (0,0) name = "Hello"
   ```

5. Keep pinging at least every 5 seconds (every 1–2 s recommended) or the unit shows "Waiting for
   communication from Ableton Live".
6. When the user touches that slot you receive `90 18 7F` then `80 18 00`. Decide what it means and send
   the new state back, e.g. `90 18 04` (playing).

## Contents

| Path | What it is |
| --- | --- |
| [docs/protocol-overview.md](docs/protocol-overview.md) | Model, availability and model IDs, transport, channel map, SysEx envelope, handshake and keep-alive, ordering and timing rules, value conventions |
| [docs/message-reference.md](docs/message-reference.md) | Every screen message: clip grid (ch 1), mixer (ch 2–9), device (ch 10), extra controls (ch 11), SysEx set-text/set-colour and all item IDs |
| [docs/hardware-surface-reference.md](docs/hardware-surface-reference.md) | Pads, buttons, LEDs and Q-Links (ch 13–14) for MPC-family and Force units |
| [docs/colour-palette.md](docs/colour-palette.md) | The indexed colour table with RGB values |
| [examples/](examples/) | Constructed, annotated hex of a handshake and a clip-grid update, plus a small Python message builder |
| [skills/implement-mpc-live-control-host/SKILL.md](skills/implement-mpc-live-control-host/SKILL.md) | Task instructions for an AI coding agent implementing a host |

Related but separate: MPC can also *export* a project as an Ableton Live Set (`.als`). That is a file
export feature and has nothing to do with this protocol.

## Next steps

- Read [protocol-overview.md](docs/protocol-overview.md) first, then [message-reference.md](docs/message-reference.md).
- Run the annotated [examples](examples/) and reuse the Python message builder.
- Not sure this is the right feature? See [Which controller or screen feature do I need?](../../../docs/choosing-a-control-feature.md)
