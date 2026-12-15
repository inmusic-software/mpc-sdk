# Protocol overview

This document describes the MIDI protocol MPC speaks while in **Ableton Live Control** mode: how the
connection is made, how the two ends identify each other, what the conversation looks like, and the
ordering and timing rules a host must follow. The byte-level tables are in:

- [message-reference.md](message-reference.md) – everything that drives the touch screen
  (clip grid, mixer, device, transport/extra controls, SysEx text and colour).
- [hardware-surface-reference.md](hardware-surface-reference.md) – pads, buttons, Q-Links and their
  LEDs.
- [colour-palette.md](colour-palette.md) – the indexed colour table.

Terminology: **host** is the software driving the MPC (Ableton Live's control-surface script, or your
own application). **MPC** is the hardware unit. Channels are written 1–16; hex bytes are written `0x..`
or as bare hex in byte dumps.

## 1. Model

MPC is a thin terminal. It holds no knowledge of the host's song:

- The host pushes *state* (clip states, names, colours, fader positions, meter levels, parameter
  names…) and MPC draws it.
- MPC sends *gestures* (a clip slot was touched, a fader was moved, a pad was hit, a knob was turned)
  and does **not** change its own display in response, with the few exceptions noted in the message
  reference. The host is expected to apply the gesture and send the resulting state back.

The screen always shows a fixed window of **8 tracks × 8 scenes**. Scrolling that window over a larger
session is entirely the host's job: MPC sends cursor/bank gestures, and the host re-sends the content of
the 8 × 8 window.

Which of the three pages (clips, mixer, device) is on screen is chosen locally on the MPC and is **not**
reported to the host. Keep all three pages' state up to date at all times.

## 2. Availability

| | Supported |
| --- | --- |
| MPC / Force standalone firmware | Yes, on the models listed below |
| MPC desktop software (macOS / Windows) | No – the feature is not part of the desktop application |

This page describes the protocol as MPC 3.11 implements it.

Models with Live Control and the **model ID** each one uses on the wire (see §4):

| Product | Model ID on the wire | Dedicated USB Live Control MIDI port |
| --- | --- | --- |
| MPC X, MPC X SE | `0x3A` | no |
| MPC XL | `0x3A` | yes |
| MPC Live | `0x3B` | no |
| MPC Live II | `0x3B` | no |
| MPC Live III | `0x3B` | yes |
| MPC One, MPC One+ | `0x3B` | no |
| MPC One (Gen 2) | `0x3B` | yes |
| MPC Key 37 (Gen 2) | `0x3B` | yes (MPC Key 37 has no Live Control) |
| Force | `0x40` | no |

Only three model IDs are ever used: newer products deliberately present themselves as MPC X (`0x3A`),
MPC Live (`0x3B`) or Force (`0x40`) so that existing host scripts recognise them. The model ID therefore
tells a host which *surface family* it is talking to, not the exact product:

| Model ID | Family | Hardware surface layout |
| --- | --- | --- |
| `0x3A`, `0x3B` | MPC | 4 × 4 pads windowed onto an 8 × 8 grid – see [hardware-surface-reference.md](hardware-surface-reference.md#mpc-family) |
| `0x40` | Force | 8 × 8 pads, track and scene buttons, crossfader – see [hardware-surface-reference.md](hardware-surface-reference.md#force) |

MPC Key 61, MPC Studio and other models not in the table do not offer the mode.

## 3. Transport

All traffic is ordinary MIDI 1.0: Note On/Off, Control Change and System Exclusive. No other message
types are used. Nothing in the protocol is specific to the physical link.

MPC listens on up to two links and treats them identically:

| Link | Present on | Notes |
| --- | --- | --- |
| **Remote MIDI** (network, Wi-Fi or Ethernet) | every model in the table above | Provided by a separate network-MIDI service on the unit, which the MPC application reaches through a private virtual MIDI port pair. The user-visible device name and the unit's IP addresses are shown under the *Remote MIDI* heading of the mode's Settings dialogue. |
| **USB Live Control MIDI port** | models marked "yes" above | An extra USB-device MIDI in/out pair exposed to the computer alongside the unit's ordinary MIDI ports. |

The network protocol of the Remote MIDI link is not part of this specification. A host on a computer
reaches it through network MIDI software that supports it; the USB port needs nothing extra.

On MPC XL and MPC Live III the unit appears to the computer as one USB MIDI device with the model's
name as its product string (for example `MPC XL`), and a MIDI interface named `<model> MIDI`. The Live
Control pair is the **last** input and output port of that interface. MPC gives the individual ports no
names of their own, so the computer labels them itself: pick the last port, not a name.

Link selection rules implemented by MPC:

1. Until something arrives, MPC transmits on **every** available link.
2. The first link on which any MIDI message arrives becomes the *active* link. From then on MPC only
   listens to, and only transmits on, that link. Messages arriving on the other link are discarded.
3. When the connection is declared lost (§5.3) the active link is forgotten and rule 1 applies again.

### Entering the mode

The user enters the mode on the unit. It is listed among the unit's modes as **Control**, and the
control type is **Ableton Live Control**.

The mode's Settings dialogue
has a *DAW Control Type* selector, a *Control Bar* layout selector (Session / Arrangement / Performance –
a local presentation choice, not reported to the host) and the Remote MIDI details.

The host cannot switch the MPC into the mode. However, on current firmware MPC keeps answering pings and
keeps accepting state messages while the user is in another mode, so a host may keep its picture of the
session up to date regardless. Hardware-surface messages (channels 13/14) are also accepted at any
time, but LEDs only show them, and pads, buttons and knobs only transmit, while the mode is active.

## 4. Addressing

### MIDI channels

| Channel | Status bytes (Note On, Note Off, CC) | Purpose | Reference |
| --- | --- | --- | --- |
| 1 | `90 80 B0` | Clip grid: tracks, clips, scenes | [message-reference.md](message-reference.md#channel-1--clip-grid) |
| 2–9 | `91…98`, `81…88`, `B1…B8` | Mixer strip for column 0–7 (channel = 2 + column) | [message-reference.md](message-reference.md#channels-29--mixer-strips) |
| 10 | `99 89 B9` | Device (instrument/effect) control page | [message-reference.md](message-reference.md#channel-10--device-control) |
| 11 | `9A 8A BA` | Extra controls: transport-bar toggles, quantise, view switches | [message-reference.md](message-reference.md#channel-11--extra-controls) |
| 12 | – | Not used | |
| 13 | `9C 8C BC` | Hardware pads and buttons, and their LEDs | [hardware-surface-reference.md](hardware-surface-reference.md) |
| 14 | `9D 8D BD` | Hardware Q-Link knobs (and Force crossfader) | [hardware-surface-reference.md](hardware-surface-reference.md) |
| 15–16 | – | Not used | |

Any Note or CC on channels 1–11, 13 or 14 that MPC does not recognise is silently discarded. Notes and
CCs on channels 12, 15 and 16, and all other message types, are not part of the protocol: do not send
them.

### SysEx envelope

Every SysEx message in either direction starts with the same header:

| Offset | Byte | Meaning |
| --- | --- | --- |
| 0 | `F0` | SysEx start |
| 1 | `47` | Manufacturer ID (Akai) |
| 2 | device ID | MPC always sends `00`. MPC **ignores** this byte on receive. |
| 3 | model ID | See §2. MPC sends its own model ID. |
| 4 | message ID | `00` ping, `01` pong, `10` set text, `11` set colour |
| … | payload | |
| last | `F7` | SysEx end |

Model ID matching on receive:

- `ping`/`pong`: accepted if byte 3 equals MPC's model ID **or** the broadcast ID `7F`.
- `set text`/`set colour`: accepted only if byte 3 equals MPC's model ID exactly. Broadcast is **not**
  accepted, so a host must learn the model ID from a pong before sending any text or colour.

A message whose manufacturer or model ID does not match is not treated as part of the protocol.

## 5. Handshake and keep-alive

### 5.1 Messages

**Ping** (host → MPC)

```
F0 47 <dev> <model | 7F> 00 [payload…] F7
```

**Pong** (MPC → host)

```
F0 47 00 <model> 01 [payload…] F7
```

- MPC answers every ping with a pong of the same length. The reply is a copy of the ping with the device
  ID forced to `00`, the model ID replaced by MPC's real model ID, and the message ID changed to `01`.
  Any payload bytes are echoed unchanged; a host can use them as a nonce or sequence number.
- The ping must contain at least the four bytes `47 <dev> <model> 00` between `F0` and `F7`.
- MPC answers pings whether or not the mode is on screen.
- A pong sent *to* MPC is accepted and ignored.

### 5.2 Connection sequence

```mermaid
sequenceDiagram
    participant M as MPC
    participant H as Host
    Note over M: The user enters the mode
    loop Every 1000 ms while the mode is on screen and the link is offline
        M->>H: Pong, no payload (F0 47 00 mm 01 F7)
    end
    H->>M: Ping (F0 47 00 7F 00 [nonce] F7)
    M->>H: Pong (F0 47 00 mm 01 [nonce] F7)
    Note over H: The host now knows the model ID mm
    H->>M: Full state dump (section 6)
    loop Every 2 s or less (recommended)
        H->>M: Ping
        M->>H: Pong
    end
```

In words: when the user enters the mode, MPC sends an unsolicited pong with no payload
(`F0 47 00 mm 01 F7`, "I am here") every 1000 ms for as long as the mode is on screen and MPC
considers the link offline. The host pings with the broadcast model ID (`F0 47 00 7F 00 [nonce] F7`);
MPC's pong (`F0 47 00 mm 01 [nonce] F7`) tells the host the model ID `mm`. The host then sends a full
state dump ([section 6](#6-ordering-requirements)) and keeps pinging, every 2 seconds or less.

A host should treat an unsolicited pong (one with no payload, or one that does not match an outstanding
ping) as "the MPC has just entered the mode or lost contact": identify it with a ping if the model ID is
not yet known, then send a full state dump.

### 5.3 Liveness

MPC tracks a two-state connection status:

| State | Entered when | Effect on the unit |
| --- | --- | --- |
| **Receiving** | MPC receives a ping, or any Note/CC/SysEx command it recognises | Normal display |
| **Offline** | 5000 ms pass with none of the above | Screen is covered with "Waiting for communication from Ableton Live"; the active link is forgotten (§3); if the mode is on screen, the 1000 ms unsolicited pong resumes |

Unrecognised messages do not count. A host with nothing to say must therefore ping at least once every
5 seconds; pinging every 1–2 seconds is recommended.

There is no explicit "goodbye" message in either direction. MPC does not tell the host when the user
leaves the mode.

## 6. Ordering requirements

Most messages are independent property setters and may be sent in any order. The exceptions:

1. **Model ID before text/colour.** Complete a ping/pong before sending any `set text` or `set colour`
   SysEx (§4).
2. **Scene count before clip and scene states.** Channel 1 CC `0x08` (number of scenes) *resets* the
   state of all 64 clip slots and all 8 scene rows as a side effect. Send it first, then the clip and
   scene states. Clip/scene names and colours are not reset.
3. **Send count on channel 2 only.** Mixer CC `0x02` (number of sends) is recognised on channel 2 only
   and applies to all eight strips.
4. **Pad colour and pad state are both required.** A hardware pad stays dark until it has been given a
   state of `2` or higher, whatever its colour
   ([details](hardware-surface-reference.md#pad-lighting)).
5. **One SysEx may carry many commands**, processed in order. Parsing stops at the first command MPC does
   not support or that is truncated; the rest of that message is dropped. Do not mix item IDs you are
   unsure of into a batch.

Recommended full state dump after connecting, and after every change of the 8 × 8 window:

1. Channel 1: scene count; track types; track, clip and scene names (SysEx) and colours; clip states;
   scene states; track/scene selection; track progress.
2. Channels 2–9: send count (channel 2), then per strip level, pan, sends, button states and value
   strings.
3. Channel 10: device count/index, device and bank names, parameter enabled flags, names, values and
   value strings.
4. Channel 11: every toggle and enumerated control; tempo, position, loop start and loop length (SysEx).
5. Channels 13/14: button LEDs, pad colours and states, Q-Link styles, values, names and value strings.

MPC keeps the last state it was sent for as long as it is powered on, including across leaving and
re-entering the mode, but a host should not rely on this after a disconnect.

## 7. Timing and refresh

- MPC applies no rate limiting and requests no refreshes. Send changes only.
- Screen-related messages are queued to MPC's user-interface thread and drawn on its next repaint.
  Hardware-surface messages (channels 13/14) are applied immediately.
- Track progress (channel 1 CC `0x00–0x07`) and meters (mixer CC `0x7C–0x7F`) are the only continuously
  changing values.

Send progress and meter CCs only when the value changes, and no faster than the screen can show them
(a few tens of updates per second is plenty).

- Momentary gestures from the touch screen (track select, track stop, scene launch, device/bank
  previous/next, and the trigger buttons on channel 11) arrive as a Note On immediately followed by a
  Note Off, so no hold duration can be inferred from them. Clip slots, mixer buttons and hardware
  controls send separate press and release messages.

## 8. Value conventions

| Convention | Encoding |
| --- | --- |
| Boolean state, host → MPC | Note On velocity > 0 = on; Note On velocity 0 or Note Off = off |
| Note Off, host → MPC | Always treated exactly as Note On velocity 0 |
| Continuous value (level, pan, parameter, progress, meter) | CC value 0–127, linear, 0 = minimum, 127 = maximum. Pan centre is 64 (there is no exact centre). |
| Enumerated value | Note On, velocity = enum value |
| Relative value, MPC → host | CC value in 7-bit two's complement: `0x01…0x3F` = +1…+63, `0x7F…0x40` = −1…−64 |
| Indexed colour | CC value = index into the [palette](colour-palette.md) |
| RGB colour | SysEx `set colour`, 7 bits per component |
| Text | SysEx `set text`, 7-bit ASCII (see [message-reference.md](message-reference.md#text-encoding)) |
| Grid index | `column + row × 8`, column 0 = leftmost track, row 0 = top scene |

Releases from the touch screen are sent as true Note Off (`8n kk 00`). Releases from hardware controls
on channels 13/14 are sent as Note On with velocity 0 (`9n kk 00`). Accept both everywhere.
