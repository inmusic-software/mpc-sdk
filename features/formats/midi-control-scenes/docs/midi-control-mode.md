# MIDI Control Mode

In MIDI Control Mode the MPC's own pads, Q-Links, buttons, touch strip and the on-screen XY pad stop
controlling MPC and send MIDI instead, so the MPC works as a generic MIDI controller for external
gear or a DAW. What each control sends is defined by the **scene**: one mapping per control per
bank. The scene file format is in [scene-file-format.md](scene-file-format.md); the control list is
in [control-reference.md](control-reference.md).

## Entering and leaving

| Where | How |
| --- | --- |
| Every MPC | **Menu** → **MIDI Control** tile. The tile is in the default mode menu of every MPC model. |
| MPC One, MPC One+ (not MPC One (Gen 2)) | Shift + the button that opens Program Edit |
| MPC XL | Shift + Track Mute |
| MPC Key models | Shift + the Keyboard Control button, or double-press it |
| Models with a Song button | Shift + Song, or double-press Song |
| MPC Studio mk II | Hold **Mode** and press pad 11 (the mode names are printed on the pads) |
| Desktop | **MIDI Control** item in the application menu bar. Its default shortcut is Cmd+Shift+M (macOS) or Ctrl+Shift+M (Windows). |
| Any | Loading a `.mcn` file from the browser loads the scene **and** switches to MIDI Control Mode. |

To leave, press the **EXIT** function key on the MIDI Control page (it goes to the Main page) or
open any other mode.

Force has no MIDI Control tile in its mode menu and no shortcut for it.

> **TODO:** confirm the button labels for the Shift shortcuts on each model. This page names the
> functions, not the printed labels.

The controls send MIDI only while the MIDI Control page is in front. They also keep working while
the MIDI Monitor popup is open on top of it. Any other popup stops them until it is closed.

## The MIDI Control page

| Item | What it does |
| --- | --- |
| **HARDWARE** tab | Edit the mapping of the last control touched, or pick a control from the list |
| **XY** tab | An on-screen XY pad that sends the `XYFX X-Axis` and `XYFX Y-Axis` mappings. **SETTINGS** shows or hides their settings. |
| Bank selector and **Set all** | Shown only for pads and Q-Links. Edits one bank, or every bank at once. |
| **MIDI OUTPUT PORT** (toolbar) | Where the MIDI goes. See [MIDI ports](#midi-ports). |

The settings shown for each control type:

| Control type | Settings, in screen order |
| --- | --- |
| Button | LED, MIDI channel, CC, Toggle |
| Pad | LED, MIDI channel, Note, Velocity, Aftertouch |
| Q-Link | LED, MIDI channel, CC, Mode (absolute/relative), Low, High, Touch sense, Touch note |
| Touch strip | LED, MIDI channel, CC, Low, High, Touch sense, Touch note |
| XY pad | X: MIDI channel, CC, Low, High. Y: MIDI channel, CC, Low, High. |

The page shows MIDI channels as 1–16. Files store them as 0–15.

## Banks

A scene has **8 banks**, A–H. They follow the MPC's **pad bank**:

- Bank buttons A–D select banks A–D.
- With Shift held, or with a double-press of the bank button that is already lit, they select E–H.

Every control has its own mapping in every bank. The page offers per-bank editing only for pads
and Q-Links, so buttons, the touch strip and the XY pad normally have the same mapping in all 8
banks. A file may still give them different mappings per bank, and MPC uses the mapping for the
current pad bank.

## What each control sends

`ch` is the mapping's MIDI channel. `d1` is its CC or note number.

| Control | Event | MIDI sent |
| --- | --- | --- |
| Button, Toggle off | press / release | CC `d1` = 127 / CC `d1` = 0 |
| Button, Toggle on | press | CC `d1` alternating 127, 0, 127, … Release sends nothing. |
| Pad | press | Note On `d1`. The velocity is the pad velocity if **Velocity** is on, otherwise 127. |
| Pad | pressure while held | **Aftertouch** Off: nothing. Channel: Channel Pressure. Poly: Polyphonic Key Pressure on `d1`. |
| Pad | release | Note Off `d1` |
| Q-Link, absolute | turn | MPC keeps a value per Q-Link per bank. Each turn moves it by the encoder delta, clamped to Low–High. A CC `d1` with the new value is sent only when the value changes. |
| Q-Link, relative | turn | CC `d1` with the value **Low** when turned anticlockwise, **High** when turned clockwise |
| Q-Link, touch strip | touch / release | If **Touch sense** is on: Note On at velocity 127 / Note Off on **Touch note** |
| Touch strip | slide | CC `d1` = Low + (High − Low) × position, truncated to a whole number |
| XY pad axis | drag | Same as the touch strip, using that axis's position |

**Full Level** is not mappable. In this mode it switches every pad to velocity 127, and Shift +
Full Level switches to a fixed half velocity (64). Pressing it again returns to normal. While Full
Level or the half level is on, pads send no aftertouch.

On MPC Key models the keybed MIDI is forwarded unchanged to the same output while MIDI Control Mode
is active.

The Q-Link values MPC keeps are saved in the scene (the `value` array, see
[scene-file-format.md](scene-file-format.md)). In a new project they start at 63.

## MIDI ports

### Standalone

MIDI goes to **one** output port, chosen in either of two places. Both change the same setting,
which is stored with the device preferences and not in the scene:

- **Preferences → MIDI / Sync → MIDI CONTROL MODE OUTPUT**. This item is hardware-only.
- the **MIDI OUTPUT PORT** selector on the MIDI Control page toolbar.

The choices are `<none>` and the output ports that are currently active. There is no "all ports"
option. The default depends on the model:

| Model | Default output |
| --- | --- |
| MPC X, MPC Live, MPC Live II | The first 5-pin DIN output (shown as **MPC A**) |
| MPC One, MPC One+ | The 5-pin DIN output (shown as **MPC**) |
| MPC Live III, MPC XL, MPC Key 61, MPC Key 37, others | `<none>`. Select a port before MIDI Control Mode sends anything. |

The USB connection to a computer appears in the list as **USB MIDI Port**, or as **USB MIDI Port 1**
and **USB MIDI Port 2** on models with two USB MIDI ports, while it is active. The port reserved for
[Ableton Live Control](../../../protocols/ableton-live-control/README.md) is not listed.

> **TODO:** the default output on MPC X SE. It is expected to match MPC X (**MPC A**), but this has
> not been confirmed.

### Desktop

On the desktop software, MIDI Control Mode messages are **not** sent from a computer MIDI port.
They go back to the connected MPC hardware, which sends them out of its own USB MIDI port, the one
the computer sees for that MPC. A DAW on the same computer receives them from that port. With no
MPC hardware connected, nothing is sent.

The desktop MIDI Control page has no output port selector. The MIDI OUTPUT PORT setting described
above applies to the hardware's own MIDI Control Mode only.

## LED feedback from incoming MIDI

While the mode is active, every incoming MIDI message, from any input, is checked against the
current bank's mappings. The first control in index order whose mapping matches is updated:

| Mapping | Matches |
| --- | --- |
| Button | CC `d1` on `ch` |
| Pad | Note On/Off `d1`, Poly Pressure on `d1` if Aftertouch is Poly, Channel Pressure if Aftertouch is Channel (all on `ch`) |
| Q-Link, touch strip, XY | CC `d1` on `ch`, or Note On/Off on the touch note when Touch sense is on |

What the **LED** setting does:

| LED value | Effect |
| --- | --- |
| `Never` | The control's light is never driven |
| `MidiInput` | The light follows matching incoming MIDI |
| `Local` | The light follows matching incoming MIDI **and** the MIDI the control itself sends |

How the light shows a message:

| Control | Display |
| --- | --- |
| Button | Lit if the CC value is above 63, off otherwise |
| Pad | Brightness = note velocity or pressure ÷ 127 |
| Q-Link | LED ring position = (CC value − Low) ÷ (High − Low) |
| Touch strip | LED bar position = (CC value − Low) ÷ (High − Low) |

The incoming message is passed on to the rest of MPC unchanged. A relative-mode Q-Link does not
light its ring from the MIDI it sends.

## Availability

| | Supported |
| --- | --- |
| MPC standalone | Yes, all current MPC models, in MPC 3.11 or later. Not Force |
| MPC desktop (macOS, Windows) | Yes, in MPC 3.11 or later. Needs a connected MPC for output, see [Desktop](#desktop). |
