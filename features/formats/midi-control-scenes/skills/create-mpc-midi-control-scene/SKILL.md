---
name: create-mpc-midi-control-scene
description: Create, edit, convert or validate an MPC MIDI Control Mode scene file (.mcn), the mapping that makes the MPC's pads, Q-Links, buttons, touch strip and XY pad send MIDI to external gear or a DAW. Use when asked to make the MPC act as a MIDI controller with a particular layout, or to read, fix or convert a .mcn file. Not for MIDI Learn (.xmm) or for scripts that let an external controller drive MPC.
---

# Create an MPC MIDI control scene

## Read first

- [../../docs/scene-file-format.md](../../docs/scene-file-format.md): both encodings and the mapping
  string grammar
- [../../docs/control-reference.md](../../docs/control-reference.md): the control index, name, type
  and default mapping for every control
- [../../docs/midi-control-mode.md](../../docs/midi-control-mode.md): read this when the user asks
  what a control will actually send, or which port it goes out of

## Workflow

1. Get from the user: the target device or DAW, which MPC model they have, and per control the
   channel (1–16), the note or CC, and whether it should differ per pad bank (A–H). Only pads and
   Q-Links are normally set per bank.
2. Check that the controls exist and send MIDI: the **Sends MIDI** column must be `Yes`, and the
   control must be on the user's model. If you cannot tell whether the model has a control, say so.
3. Write a spec JSON (format below) and build it with the tool. Always produce the **current
   encoding**, which is what `build` writes. Do not write legacy XML for new scenes. Run tool
   commands from the repository root:
   `python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py build <spec>.json <file>.mcn`
4. Run `python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py check --strict <file>.mcn`.
   It must print `OK`; `--strict` also fails on warnings.
5. Tell the user to load the file from the MPC browser and, on standalone, to choose the output
   port under Preferences → MIDI / Sync → MIDI CONTROL MODE OUTPUT. Say that the file has not been
   tested on their hardware.

## Spec format (input to `mcn_tool.py build`)

```json
{
  "base": "defaults",
  "mappings": [
    {"control": "Pad 1", "banks": ["A"], "channel": 10, "note": 36, "velocity": true, "aftertouch": "off"},
    {"control": "Q-Link 1", "channel": 1, "cc": 74, "low": 0, "high": 127, "mode": "absolute", "touch_note": 0},
    {"control": "Step Seq", "channel": 1, "cc": 80, "toggle": true, "led": "midi"},
    {"control": "Touch Strip", "channel": 1, "cc": 1},
    {"control": "XYFX X-Axis", "channel": 1, "cc": 16},
    {"control": 112, "channel": 1, "cc": 90},
    {"control": "Copy", "unmap": true}
  ]
}
```

- `base`: `defaults` (the mappings a new project starts with) or `empty` (every control
  unmapped).
- `control`: the name from the control reference, or its index. Use the index for names shared by
  several controls (`Project`, `Program`, `Mute`, `TC`, `Track Mixer`, `Strip`, `Sounds`). The
  tool refuses ambiguous names.
- `banks`: `"all"` (the default) or a list of `"A"`–`"H"` or 0–7.
- `channel` is 1–16 here. The tool stores 0–15 in the file.
- Per type: button `cc`, `toggle`. Pad `note`, `velocity` (default true), `aftertouch`
  (`off`/`channel`/`poly`, default `poly`). Q-Link and touch strip `cc`, `low`, `high`, `mode`
  (`absolute`/`relative`), `touch_note` (omit it to turn touch sense off). XY `cc`, `low`, `high`.
  All types: `led` = `never`/`midi`/`local` (default `local`). XY has no LED.
- Later entries override earlier ones.

To edit an existing file, run `mcn_tool.py dump file.mcn` (same path as above) to see what
differs from the defaults, then write a spec that reproduces it with your changes.

## Validation checklist

- `check` reports `OK`. Treat its warnings as bugs unless intended.
- 8 banks × 265 entries, so nothing is left over from the scene that was loaded before.
- Every mapping's type letter matches the control's type (`B` button, `P` pad, `Q` Q-Link, `T`
  touch strip, `XY` axis).
- Relative-mode Q-Links: `low` is the value sent for anticlockwise turns and `high` for clockwise,
  for example 63/65 or 127/1, whichever the receiving device expects.

## Pitfalls

- **Index, not name.** In the current encoding a control is its array position. An off-by-one
  shifts every mapping onto the wrong control. Generate files with the tool, not by hand.
- **Channels.** Files store 0–15. Pads default to file channel 9, which is MIDI channel 10.
- **Partial files do not reset.** Anything a file leaves out keeps its previous mapping. This
  includes legacy XML files, and the factory chromatic scales, which cover only banks A–D.
- **Legacy XML names.** `QLink 1` and `Prog Edit` are not recognised by current MPC, and duplicate
  names load into the first control with that name. Booleans must be `True`/`False`, because `1`
  reads as false. Every `<Mapping>` needs all 12 child elements, or the missing fields are
  undefined.
- **No output port, no MIDI.** On several models the MIDI Control output defaults to `<none>`. On
  desktop, output goes through a connected MPC.
- Buttons that are not in the scene (transport, Shift, Menu, data wheel, Chord, …) keep their MPC
  functions and cannot be mapped.
