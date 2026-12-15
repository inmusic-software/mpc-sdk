# Message reference – screen (channels 1–11 and SysEx)

Every message that drives, or is produced by, the MPC touch screen in Ableton Live Control mode. Read
[protocol-overview.md](protocol-overview.md) first for transport, handshake, ordering and value
conventions. Hardware pads, buttons and knobs are in
[hardware-surface-reference.md](hardware-surface-reference.md).

Conventions used in the tables:

- **Dir** – `H→M` host to MPC (state), `M→H` MPC to host (gesture), `↔` both.
- `c` – column (track) 0–7, left to right. `r` – row (scene) 0–7, top to bottom. `i = c + r × 8`.
- Host → MPC: a Note Off is always treated as Note On velocity 0. "on/off" means velocity > 0 / = 0.
- MPC → host **tap**: Note On velocity 127 immediately followed by Note Off velocity 0.
- MPC → host **press/release**: Note On velocity 127 on touch, Note Off velocity 0 on release.
- Values not listed for a message are handled as stated in the "Out of range" column or note.

## Contents

- [Channel 1 – clip grid](#channel-1--clip-grid)
  - [Notes](#notes)
  - [Control changes](#control-changes)
- [Channels 2–9 – mixer strips](#channels-29--mixer-strips)
  - [Notes](#notes-1)
  - [Control changes](#control-changes-1)
- [Channel 10 – device control](#channel-10--device-control)
  - [Notes](#notes-2)
  - [Control changes](#control-changes-2)
- [Channel 11 – extra controls](#channel-11--extra-controls)
  - [Notes](#notes-3)
  - [Control changes (MPC → host only)](#control-changes-mpc--host-only)
- [SysEx commands](#sysex-commands)
  - [Set text – `0x10`](#set-text--0x10)
  - [Set colour – `0x11`](#set-colour--0x11)
  - [Parser behaviour](#parser-behaviour)
  - [Text encoding](#text-encoding)
  - [Item IDs](#item-ids)
- [What MPC sends – summary](#what-mpc-sends--summary)

## Channel 1 – clip grid

Status bytes `90` (Note On), `80` (Note Off), `B0` (CC).

### Notes

| Note | Name | Dir | Velocity / meaning | Out of range |
| --- | --- | --- | --- | --- |
| `0x00 + c` (`00–07`) | Track select | H→M | on = track `c` is the selected track | – |
| | | M→H | tap – user touched the track header | |
| `0x08 + c` (`08–0F`) | Track type | H→M | [Track type](#track-types) 0–9 | > 9 → 0 (none) |
| `0x10 + c` (`10–17`) | Track stop | M→H | tap – user touched the track's stop button | H→M: ignored |
| `0x18 + i` (`18–57`) | Clip slot | H→M | [Clip state](#clip-states) 0–8 | > 8 → 1 (empty) |
| | | M→H | press/release – user touched the slot | |
| `0x58 + r` (`58–5F`) | Scene launch | H→M | 1 = scene is queued to play, anything else = stopped | – |
| | | M→H | tap – user touched the scene launch button | |
| `0x60 + r` (`60–67`) | Scene select | H→M | on = scene `r` is the selected scene | – |

A clip slot is drawn as selected when both its track and its scene are selected. Selection is not
exclusive on the MPC side: to move the selection, send *off* for the old track/scene and *on* for the new
one.

#### Clip states

| Velocity | State | Meaning |
| --- | --- | --- |
| 0 | No slot | The slot does not exist (below the last scene, or no track) |
| 1 | Empty | Slot exists, no clip |
| 2 | Ready | Has a clip, stopped |
| 3 | Will play | Queued to start playing |
| 4 | Playing | |
| 5 | Will stop playing | Queued to stop |
| 6 | Will record | Queued to start recording |
| 7 | Recording | |
| 8 | Will stop recording | Queued to stop recording |

The same values are used for hardware pad states on channel 13.

#### Track types

| Velocity | Type | Effect on the mixer strip |
| --- | --- | --- |
| 0 | None | Strip hidden |
| 1 | MIDI track, no device | Fader, pan, sends and crossfader assign hidden |
| 2 | MIDI track, drum device | Full strip |
| 3 | MIDI drum child | Defined, not used |
| 4 | MIDI track, instrument device | Full strip |
| 5 | MIDI instrument child | Defined, not used |
| 6 | Audio track | Full strip |
| 7 | Group track | No record-arm button |
| 8 | Return track | No record-arm button |
| 9 | Master track | No record-arm, mute, solo, sends or crossfader assign |

The mixer page has three local tabs (Levels, Main, Sends) that decide which of the strip's elements are
on screen; the tab is not reported to the host.

### Control changes

| CC | Name | Dir | Value | Notes |
| --- | --- | --- | --- | --- |
| `0x00 + c` (`00–07`) | Track progress | H→M | 0–127 = 0–100 % | Play position through the clip currently playing or recording on track `c`. Drawn on slots in state 4, 5, 7 or 8; other slots show 0. |
| `0x08` | Scene count | H→M | 0–8 (larger values are clamped to 8) | Number of scene rows that exist in the window. **Side effect:** every slot in rows `< n` is set to state 1 (empty) and every slot in rows `≥ n` to state 0 (no slot); scene rows `< n` become "stopped" and rows `≥ n` are marked as not existing. Send before clip and scene states. |
| `0x10 + c` (`10–17`) | Track colour | H→M | [Palette index](colour-palette.md) | |
| `0x18 + i` (`18–57`) | Clip colour | H→M | Palette index | |
| `0x58 + r` (`58–5F`) | Scene colour | H→M | Palette index | |

Track, clip and scene colours can alternatively be set as RGB with a `set colour` SysEx; whichever
arrives last wins.

MPC sends no CCs on channel 1.

[↑ Back to contents](#contents)

## Channels 2–9 – mixer strips

Channel = `2 + c`. Status bytes `91…98` (Note On), `81…88` (Note Off), `B1…B8` (CC).

### Notes

| Note | Name | Dir | Velocity / meaning |
| --- | --- | --- | --- |
| `0x00` | Solo | H→M | on = soloed |
| | | M→H | press/release of the strip's solo button |
| `0x01` | Mute | H→M | on = muted |
| | | M→H | press/release of the mute button |
| `0x02` | Solo-mute | H→M | on = the track is silenced because another track is soloed |
| `0x03` | Cue | H→M | on = cue enabled |
| | | M→H | press/release of the cue button |
| `0x04` | Crossfader assign | H→M | 0 = off, 1 = A, 2 = B (anything else = off) |
| | | M→H | Note On, velocity = requested assignment 0, 1 or 2 (no Note Off follows) |
| `0x05` | Record arm | H→M | on = armed |
| | | M→H | press/release of the arm button |

Solo, mute, cue and arm gestures are button presses, not requested states: the host decides what a press
means (toggle, exclusive solo, …) and sends the new state back.

### Control changes

| CC | Name | Dir | Value | Notes |
| --- | --- | --- | --- | --- |
| `0x00` | Level | ↔ | 0–127 | Fader position. M→H when the user moves the fader. |
| `0x01` | Pan | ↔ | 0–127, 64 = centre | |
| `0x02` | Send count | H→M | Number of sends in use | **Channel 2 only**; applies to all eight strips. The screen has room for four sends. On channels 3–9 this CC is ignored. |
| `0x03` | Send 1 level | ↔ | 0–127 | |
| `0x04` | Send 2 level | ↔ | 0–127 | |
| `0x05` | Send 3 level | ↔ | 0–127 | |
| `0x06` | Send 4 level | ↔ | 0–127 | |
| `0x7C` | Meter left | H→M | 0–127 | |
| `0x7D` | Meter right | H→M | 0–127 | |
| `0x7E` | Meter peak-hold left | H→M | 0–127 | |
| `0x7F` | Meter peak-hold right | H→M | 0–127 | |

Level, pan and sends are positions (0 = bottom, 127 = top); MPC does not convert them to dB. The
human-readable values shown next to them are the [mixer value strings](#item-ids) sent by SysEx.

The meter scale (what level 127 represents) is chosen by the host.

[↑ Back to contents](#contents)

## Channel 10 – device control

Status bytes `99` (Note On), `89` (Note Off), `B9` (CC). The device page shows one device with a bank of
**8 parameters** (`p` = 0–7, laid out 4 × 2).

### Notes

| Note | Name | Dir | Velocity / meaning |
| --- | --- | --- | --- |
| `0x00` | Device on/off | H→M | on = device is enabled |
| | | M→H | Requested state: Note On velocity 127 = switch on, Note Off = switch off |
| `0x01` | Previous device | M→H | tap |
| `0x02` | Next device | M→H | tap |
| `0x03` | Previous bank | M→H | tap |
| `0x04` | Next bank | M→H | tap |
| `0x70 + p` (`70–77`) | Parameter enabled | H→M | on = parameter slot `p` is in use and may be edited |

### Control changes

| CC | Name | Dir | Value | Notes |
| --- | --- | --- | --- | --- |
| `0x00 + p` (`00–07`) | Parameter value | ↔ | 0–127 | Absolute, normalised. M→H when the user moves the on-screen control. |
| `0x10` | Device count | H→M | 0–127 | Number of devices on the selected track. Drawn as a row of position markers. |
| `0x11` | Device index | H→M | 0-based | Which of those devices is shown. |

Device name, bank name, parameter names and parameter value strings are sent by
[SysEx](#item-ids).

[↑ Back to contents](#contents)

## Channel 11 – extra controls

Status bytes `9A` (Note On), `8A` (Note Off), `BA` (CC). These are the transport-bar and toolbar controls
around the three pages.

### Notes

"Requested state" means MPC sends Note On velocity 127 to ask for *on* and Note Off to ask for *off*.
"Requested value" means a Note On whose velocity is the enumerated value (which may be 0), with no Note
Off. In both cases the host should apply the request and echo the resulting state.

| Note | Name | H→M | M→H |
| --- | --- | --- | --- |
| `0x00` | Metronome | on/off state | requested state |
| `0x01` | Capture MIDI | ignored | tap |
| `0x02` | Ableton Link on/off | on/off state | requested state |
| `0x03` | MIDI arrangement overdub | on/off state | requested state |
| `0x04` | Automation arm | on/off state | requested state |
| `0x05` | Loop switch | on/off state | requested state |
| `0x06` | Global launch quantisation | [value 0–13](#launch-quantisation) | requested value |
| `0x07` | Main view | 0 = arrangement, 1 = session | requested value |
| `0x08` | Follow | on/off state | requested state |
| `0x09` | Clip/device view | 0 = clip view, 1 = device view | requested value |
| `0x0A` | Device lock | on/off state | requested state |
| `0x0B` | Detail view | on/off state | requested state |
| `0x0C` | Phase nudge down | on/off state | on while the button is held, off on release |
| `0x0D` | Phase nudge up | on/off state | on while the button is held, off on release |
| `0x0E` | Delete | ignored | tap |
| `0x0F` | Clip record quantisation | [value 0–7](#record-quantisation) | requested value |
| `0x10` | Quantise | ignored | tap |
| `0x11` | Double loop | ignored | tap |
| `0x12` | New | ignored | tap |
| `0x13` | Back to arrangement | ignored | tap |
| `0x14` | Stop all clips | ignored | tap |
| `0x15` | Insert scene | ignored | tap |
| `0x16` | Arrangement record | on/off state | requested state |
| `0x17` | Launch view | 0 = clip launch, 1 = scene launch | requested value |

Out-of-range enumerated values received by MPC are treated as value 0.

Changing **launch view** on the MPC also changes how the hardware pads of MPC-family units address the
grid; see [hardware-surface-reference.md](hardware-surface-reference.md#the-pad-window).

What *New*, *Delete*, *Quantise* and *Double loop* act on is decided by the host, not by MPC.

#### Launch quantisation

| Value | Meaning | Value | Meaning |
| --- | --- | --- | --- |
| 0 | None | 7 | 1/4 |
| 1 | 8 bars | 8 | 1/4 triplet |
| 2 | 4 bars | 9 | 1/8 |
| 3 | 2 bars | 10 | 1/8 triplet |
| 4 | 1 bar | 11 | 1/16 |
| 5 | 1/2 | 12 | 1/16 triplet |
| 6 | 1/2 triplet | 13 | 1/32 |

#### Record quantisation

| Value | Meaning | Value | Meaning |
| --- | --- | --- | --- |
| 0 | 1/4 | 4 | 1/16 |
| 1 | 1/8 | 5 | 1/16 triplet |
| 2 | 1/8 triplet | 6 | 1/16 + 1/16 triplet |
| 3 | 1/8 + 1/8 triplet | 7 | 1/32 |

### Control changes (MPC → host only)

| CC | Name | Value |
| --- | --- | --- |
| `0x00` | Adjust song position | Relative, two's complement, −64…+63 steps (never 0) |
| `0x01` | Adjust loop start | as above |
| `0x02` | Adjust loop length | as above |

The host applies the adjustment and replies with the new position/loop text (items `0x0310–0x0312`).

The musical size of one step is chosen by the host.

MPC ignores CCs received on channel 11.

[↑ Back to contents](#contents)

## SysEx commands

Envelope (see [protocol-overview.md](protocol-overview.md#sysex-envelope)):

```
F0 47 <dev> <model> <command> [<command> …] F7
```

One message may contain any number of commands back to back. Each command starts with a message ID and a
two-byte item ID.

### Set text – `0x10`

| Offset | Byte | Meaning |
| --- | --- | --- |
| 0 | `10` | Message ID |
| 1 | item high | Item ID, high byte |
| 2 | item low | Item ID, low byte. `item = high × 256 + low` |
| 3 | length high | `length = high × 128 + low` |
| 4 | length low | |
| 5… | `length` bytes | Text |

### Set colour – `0x11`

| Offset | Byte | Meaning |
| --- | --- | --- |
| 0 | `11` | Message ID |
| 1 | item high | Item ID, high byte |
| 2 | item low | Item ID, low byte |
| 3 | red | 0–127 |
| 4 | green | 0–127 |
| 5 | blue | 0–127 |

For screen items MPC doubles each component to obtain 8-bit colour (so the brightest value is 254, not
255).

### Parser behaviour

- Note the asymmetry: item IDs are combined with × 256, lengths with × 128. All defined item IDs have
  both bytes below `0x80`, as SysEx requires.
- A command is accepted only if the item ID is defined for that message ID (see the table below).
- If a command is unsupported, or the message ends before the command is complete, parsing stops and
  **all remaining commands in that message are discarded**. Commands already parsed are still applied.
- A zero-length text is valid and clears the item.
- There is no acknowledgement and no error reply.

### Text encoding

Text bytes are interpreted as UTF-8, but SysEx data bytes are limited to `0x00–0x7F`, so in practice
text is **7-bit ASCII**. Replace or transliterate anything else before sending. There is no terminator
and no padding; the maximum length the format can express is 16383 bytes.

Keep names short: long text is truncated on screen.

### Item IDs

`c` = column 0–7, `i` = `c + r × 8` (0–63), `p` = device parameter 0–7, `q` = Q-Link 0–15.

| Item ID | Name | Text | Colour | Notes |
| --- | --- | --- | --- | --- |
| `0x0000 + c` | Track | name | track colour | Also heads the mixer strip |
| `0x0010 + i` (`0010–004F`) | Clip | name | clip colour | |
| `0x0050 + r` (`0050–0057`) | Scene | name | scene colour | |
| `0x0100 + c` | Mixer level string | e.g. `-6.0 dB` | – | Free text shown for the fader |
| `0x0108 + c` | Mixer peak level string | free text | – | |
| `0x0110 + c` | Mixer pan string | e.g. `12L` | – | |
| `0x0118 + c` | Send 1 string | free text | – | |
| `0x0120 + c` | Send 2 string | free text | – | |
| `0x0128 + c` | Send 3 string | free text | – | |
| `0x0130 + c` | Send 4 string | free text | – | |
| `0x0200` | Device bank name | name | – | |
| `0x0201` | Device name | name | – | |
| `0x0210 + p` (`0210–0217`) | Device parameter name | name | – | |
| `0x0220 + p` (`0220–0227`) | Device parameter value string | e.g. `440 Hz` | – | |
| `0x0300` | Tempo | decimal number | – | See below. Bidirectional. |
| `0x0310` | Song position | `bar:beat:step` | – | See below |
| `0x0311` | Loop start | `bar:beat:step` | – | |
| `0x0312` | Loop length | `bar:beat:step` | – | |
| `0x1000 + c` | Hardware track-select button | – | accepted, no effect | Reserved |
| `0x1008 + c` | Hardware track-stop button | – | accepted, no effect | Reserved |
| `0x1010 + i` (`1010–104F`) | Hardware pad | – | accepted, no effect | Reserved – set pad colours with [channel 13 CCs](hardware-surface-reference.md) |
| `0x1210 + q` (`1210–121F`) | Q-Link name | name | – | See [hardware-surface-reference.md](hardware-surface-reference.md#q-links) |
| `0x1220 + q` (`1220–122F`) | Q-Link value string | text | – | |

Any other item ID stops parsing of the message.

#### Tempo (`0x0300`)

- Host → MPC: the tempo in BPM as decimal text, e.g. `120`, `134.25`. Values outside 20–999 are ignored.
- MPC → host: when the user edits the tempo on the unit, MPC sends the same command with the requested
  tempo as decimal text. This is the only `set text` MPC ever sends. Example for 134.25 BPM on a unit
  with model ID `3B`:

  ```
  F0 47 00 3B 10 03 00 00 06 31 33 34 2E 32 35 F7
  ```

MPC sends the tempo as a plain decimal number with at most six significant digits and no trailing
zeros: `120`, `134.25`, `120.333`. Parse it as a general decimal number.

#### Position, loop start, loop length (`0x0310–0x0312`)

The text must consist of exactly three fields separated by `:`. Each field is displayed verbatim in its
own box (bar, beat, step), so the host controls numbering and padding, e.g. `1:1:1` or `12:4:3`. Text
with any other number of fields is ignored.

[↑ Back to contents](#contents)

## What MPC sends – summary

| Gesture | Message |
| --- | --- |
| Reply to ping / announce presence | SysEx pong |
| Clip slot touched / released | ch 1 Note On `18+i` vel 127 / Note Off |
| Track header, track stop, scene launch touched | ch 1 tap on `00+c`, `10+c`, `58+r` |
| Mixer solo, mute, cue, arm pressed / released | ch `2+c` Note On `00/01/03/05` vel 127 / Note Off |
| Crossfader assign changed | ch `2+c` Note On `04` vel 0–2 |
| Fader, pan, send moved | ch `2+c` CC `00`, `01`, `03–06` |
| Device parameter moved | ch 10 CC `00+p` |
| Device on/off, previous/next device or bank | ch 10 notes `00–04` |
| Toolbar toggles, selectors and trigger buttons | ch 11 notes `00–17` |
| Position / loop adjusted | ch 11 CC `00–02` (relative) |
| Tempo edited | SysEx set text item `0300` |
| Hardware pads, buttons, knobs | ch 13 / 14 – see [hardware-surface-reference.md](hardware-surface-reference.md) |
