# MIDI Learn map file format (`.xmm`)

A MIDI Learn map is a UTF-8 XML file with the extension `.xmm` (lower case; MPC compares the
extension case-sensitively). One file describes one controller. It pairs **targets** (fixed MPC
functions such as "Pad 1", "Play" or "Q-Link 3", identified by number) with the **MIDI message**
that drives each one.

## Skeleton

```xml
<?xml version="1.0" encoding="UTF-8"?>

<MidiLearnMap_ Manufacturer="Acme" Version="0.3">
  <device>
    <Input  UnixPortName="Acme Keys 25" WindowsPortName="Acme Keys 25"/>
    <Output UnixPortName="Acme Keys 25" WindowsPortName="Acme Keys 25"/>
  </device>
  <midiPreamble>
    <message base64:payload="6.v62eFDv8"/>
  </midiPreamble>
  <shouldSyncMidi/>
  <pairing>
    <Target_ Target_control="0"/>
    <Mapping_ Mapping_type="1" Mapping_channel="10" Mapping_data1="36" Mapping_control="4"
              Mapping_reverse="0"/>
  </pairing>
  <!-- one <pairing> per target, 0 to 120 -->
</MidiLearnMap_>
```

Element and attribute names are case-sensitive. Element order does not matter, but MPC and the
factory maps put `<device>`, `<midiPreamble>` and `<shouldSyncMidi/>` before the pairings.

## Root element `<MidiLearnMap_>`

The root element must be named `MidiLearnMap_` (with the trailing underscore) and must have at
least one child element. Otherwise MPC skips the file.

| Attribute | Type | Default | Meaning |
| --- | --- | --- | --- |
| `Manufacturer` | string | empty | `User` marks a **user map**: editable in MPC and listed under **User**. Any other non-empty value marks a **factory map**: read-only in MPC and listed under **Factory › *Manufacturer***. If missing or empty, the map is loaded but appears in neither menu, so it cannot be selected. See [Loading and selection](loading-and-selection.md). |
| `Version` | `major.minor` string | `0.0` | Format version. Only the minor number is used, to switch on optional sections (table below). Always write both numbers with a dot between them (for example `0.3`); a value without a dot is not handled safely. |

| `Version` | Adds |
| --- | --- |
| `0.0` (or no attribute) | Pairings only. Any `<device>` section is ignored. |
| `0.1` | `<device>` port names are read. |
| `0.2` | `<midiPreamble>` is read. |
| `0.3` | `<shouldSyncMidi/>` is read. |

Each feature needs the minor version to be **at least** the value shown, so `0.3` enables all
three. The major number is ignored, so `1.0` behaves like `0.0`: keep the major number at `0`. No
later version exists in MPC 3.11. The factory maps use no `Version`, `0.1` or `0.3`.

Recognised child elements are `<device>`, `<midiPreamble>`, `<shouldSyncMidi>` and `<pairing>`.
Any other child element is ignored.

## `<device>`: port names

```xml
<device>
  <Input  UnixPortName="MPK225 Port A" WindowsPortName="MPK225"/>
  <Input  UnixPortName="MPK225 Port B" WindowsPortName="MIDIIN2 (MPK225)"/>
  <Output UnixPortName="MPK225 Port A" WindowsPortName="MPK225"/>
</device>
```

| Element | Attribute | Meaning |
| --- | --- | --- |
| `<Input>` (zero or more) | `UnixPortName` | Input port name on macOS and on standalone hardware. |
| | `WindowsPortName` | Input port name on Windows. |
| `<Output>` (zero or more) | `UnixPortName`, `WindowsPortName` | The same, for output ports. |

On each platform MPC reads only its own attribute. A missing attribute is read as an empty name,
which never matches a port. Other child elements of `<device>` are ignored. Only the first
`<device>` element is read.

**What the port names are used for.** They are used **only** to decide where to send the
[preamble](#midipreamble-initialisation-messages) and whether to switch on
[MIDI clock](#shouldsyncmidi-send-midi-clock). They do **not** select the map automatically and do
**not** limit which ports the map listens to. A loaded map applies to MIDI from every input port
that has **CONTROL** switched on in MPC's MIDI preferences. See
[Loading and selection](loading-and-selection.md#how-a-map-is-chosen-for-a-device).

**How names are matched.** A connected port matches when its name is **exactly equal**
(case-sensitive, whole string) to one of the listed names of the same direction. There is no prefix,
substring or case-insensitive matching. Unlike controller scripts, there is no special handling for
the numbering that Windows sometimes adds in front of a port name (for example `2- MPK mini 3`): such
a port does not match `MPK mini 3`. To cover different names, list several `<Input>` or `<Output>`
elements. The factory maps do this, for example `MIDIIN2 (V25)` for a second Windows port.

## `<midiPreamble>`: initialisation messages

```xml
<midiPreamble>
  <message base64:payload="6.v62eFDv8"/>   <!-- F0 7E 7F 06 01 F7 -->
</midiPreamble>
```

Each `<message>` holds **one complete MIDI message** (typically a sysex message, `F0` … `F7`) in
the attribute `base64:payload`. Messages are sent in file order. `<message>` elements without the
attribute, and other child elements, are ignored. Needs `Version` 0.2 or later.

**Encoding.** The attribute value uses MPC's own base64 variant. It is **not**
RFC 4648 base64, and a standard decoder gives the wrong bytes:

```
value    = <byte count in decimal> "." <characters>
alphabet = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"   (index 0..63)
```

Treat the bytes as one little-endian bit string (bit 0 is the least significant bit of byte 0). Each
character encodes the next 6 bits, starting at bit 0, and its alphabet index is the value of those
bits. There are `ceil(8 × byteCount / 6)` characters and no padding. When decoding, the byte count
before the `.` sets the output length. Python:

```python
ALPHABET = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"

def encode(data: bytes) -> str:
    bits = int.from_bytes(data, "little")
    return f"{len(data)}." + "".join(ALPHABET[(bits >> (6 * i)) & 63]
                                     for i in range((len(data) * 8 + 5) // 6))

def decode(text: str) -> bytes:
    count, chars = text.split(".", 1)
    bits = sum(ALPHABET.index(c) << (6 * i) for i, c in enumerate(chars))
    return (bits & ((1 << (8 * int(count))) - 1)).to_bytes(int(count), "little")
```

`xmm_tool.py encode` and `xmm_tool.py decode` in the
[skill folder](../skills/create-mpc-midi-learn-map/) do the same. Known vectors:
`9.vezeTIF.ADv8` = `F0 47 7F 54 62 00 01 01 F7`, and `6.v62eFDv8` = `F0 7E 7F 06 01 F7`.

The `base64:` prefix is part of the attribute name. It is not an XML namespace, and the file does not
declare one. Namespace-aware XML parsers, such as Python's `xml.etree`, reject it ("unbound
prefix"). Parse without namespace processing, or with a plain expat parser.

**When it is sent.** MPC sends the preamble only when **all** of these hold:

- the map is the currently loaded map (see [Loading and selection](loading-and-selection.md));
- the file lists at least one `<Input>` **and** at least one `<Output>`;
- a connected input port whose name matches an `<Input>` has **CONTROL** switched on in MPC's MIDI
  preferences;
- a connected output port matches an `<Output>`.

Messages go to the matching output port. MPC checks these conditions, and sends the preamble again
if they hold, whenever the loaded map changes, when a MIDI device connects or the device list
changes, and when a port's CONTROL setting changes. **A device can therefore receive the preamble
several times in a session**, so it must be safe to repeat.

## `<shouldSyncMidi/>`: send MIDI clock

An empty element. With `Version` 0.3 or later, when the preamble conditions above hold (the
`<midiPreamble>` element itself is not required), MPC:

- switches on **Sync** for the matching output port, and
- sets the global **Sync Out** type to **MIDI Clock**.

This changes the user's MIDI/sync preferences. The factory maps for the MPK mini mkII and MPK mini 3
use it.

## `<pairing>`

Each `<pairing>` links one target to one MIDI message.

```xml
<pairing>
  <Target_ Target_control="41"/>
  <Mapping_ Mapping_type="2" Mapping_channel="1" Mapping_data1="118" Mapping_control="3"
            Mapping_reverse="0"/>
</pairing>
```

All values are written as decimal integers in attribute strings. MPC reads them with a lenient
"leading integer" conversion: text that is not a number reads as `0`.

### `<Target_>`

| Attribute | Range | Default if missing | Meaning |
| --- | --- | --- | --- |
| `Target_control` | `0`–`120` in the current software | (pairing ignored) | The MPC function. See the [target table](target-controls.md). Values at or above the current number of targets are ignored without an error, so a map written for a newer MPC still loads. Never use negative values. |

### `<Mapping_>`

| Attribute | Range | Default if missing | Meaning |
| --- | --- | --- | --- |
| `Mapping_type` | `0`–`3` | `0` | Kind of message. `0` none (unassigned), `1` note, `2` control change (CC), `3` pitch bend. |
| `Mapping_channel` | `1`–`16` | `0` | MIDI channel, **1-based**. Unassigned pairings use `0` (written by **Clear**) or `-1` (a never-assigned target). `-1` always means unassigned, whatever the type. |
| `Mapping_data1` | `0`–`127` | `0` | Note number (type 1) or CC number (type 2). Must be `0` for pitch bend (type 3). |
| `Mapping_control` | `1`–`7` | `4` | How MPC interprets the value. See [Control types](mapping-behaviour.md#control-types-mapping_control). |
| `Mapping_reverse` | `0` or `1` | `0` | `1` inverts the value (absolute values become `1 − value`; relative steps change sign). Any non-zero integer, `true` or `yes` also count as on. |

A pairing is **active** when `Mapping_type` is not `0` and `Mapping_channel` is not `-1`. An active
pairing with a channel outside 1–16 never matches anything.

If `<Mapping_>` is missing, the target is set to unassigned. If `<Target_>` is missing, the pairing
is ignored. If the same `Target_control` appears more than once, the last one wins (some factory
maps contain harmless duplicates).

**List every target.** When a map is loaded, MPC overwrites only the targets that the file lists.
Targets the file does not mention **keep the assignment from the previously loaded map**. Write a
pairing for every target from 0 to 120, using
`Mapping_type="0" Mapping_channel="0" Mapping_data1="0" Mapping_control="4" Mapping_reverse="0"` for
unused ones. This is what MPC itself writes.

## What MPC writes

When MPC saves a user map (on every change while that map is loaded, and when MPC quits), it
rewrites the whole file:

- root attributes: `Manufacturer="User"` only, so **no `Version` attribute**;
- a copy of the previous `<device>` element, if there was one;
- one `<pairing>` per target, for all targets of the running MPC version.

MPC **drops `<midiPreamble>` and `<shouldSyncMidi/>`** when it saves, and because `Version` is no
longer written, the copied `<device>` section is ignored the next time the file is loaded. MPC keeps
using the port names, preamble and sync setting it read at startup until it quits. A user map
saved by MPC is therefore a plain pairing list. Maps that need ports, a preamble or clock sync must
be distributed as **factory maps** (any `Manufacturer` other than `User`), because MPC never
rewrites those.

**Duplicate**, and **Export** to a new file, write a user map in the same way, with no `<device>`
section.

MPC wraps long `<Mapping_>` elements over two lines. Line breaks, indentation and line endings make
no difference to the parser.
