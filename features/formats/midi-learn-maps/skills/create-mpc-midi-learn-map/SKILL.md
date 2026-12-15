---
name: create-mpc-midi-learn-map
description: Create, edit, convert or validate an MPC MIDI Learn map (.xmm file) that makes a MIDI keyboard or controller drive MPC's pads, Q-Links, transport and modes. Use when asked to write an .xmm map, map a controller's notes/CCs to MPC functions without scripting, decode or build a MIDI Learn preamble, or debug a map that MPC does not list or that does nothing.
---

# Create an MPC MIDI Learn map

## Before writing

1. Read [file-format.md](../../docs/file-format.md) and the [target table](../../docs/target-controls.md).
   Read [mapping-behaviour.md](../../docs/mapping-behaviour.md) to choose control types.
2. Confirm that a map is the right tool. A map has no feedback to lights or displays, is selected
   by hand (one map for all CONTROL ports, not per device), and in the current software cannot be
   chosen on standalone hardware (see [Limits](../../README.md#limits)). For any of those, point
   the user to [controller scripting](../../../../code/midi-controller-scripts/README.md).
3. Collect from the user, or from the controller's documentation: each control's message (note, CC
   or pitch bend), its channel (1–16) and number, and whether buttons send 127/0 or note on/off.
   Note whether encoders are absolute or relative, and which relative encoding they use. Ask for the
   exact port names as MPC's MIDI preferences show them, if a preamble or clock sync is needed.
   Do not guess these values; mark anything unknown and tell the user.

## Writing the file

Run the commands below from the repository root.

Below, `xmm_tool.py` means `python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py`.

1. **Generate the starting map with `xmm_tool.py new`; do not write the 121 pairings by hand.** It
   writes the XML declaration, the root `<MidiLearnMap_>`, the right `Version`, the `<device>`,
   `<midiPreamble>` and `<shouldSyncMidi/>` sections you ask for, and one `<pairing>` for every
   target 0–120 in order, with unused targets set to
   `Mapping_type="0" Mapping_channel="0" Mapping_data1="0" Mapping_control="4" Mapping_reverse="0"`.
   It then runs `check` on the result.

   ```sh
   python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py new "Acme Keys 25.xmm" \
       --manufacturer Acme --port "Acme Keys 25" --preamble "F0 7E 7F 06 01 F7" \
       --assign "Pad 1=note:10:36:4" --assign Play=cc:1:118:3 --assign "Q-Link 1=cc:1:70:5" \
       --strict
   ```

   For more than a few assignments put them in a JSON file and pass `--spec FILE.json` (format in
   `xmm_tool.py new --help`). Write the JSON spec outside the repository unless the user wants it
   kept. `xmm_tool.py targets` lists the target names and indices.
2. **File name.** `<Display Name>.xmm`: the file name without `.xmm` is the name MPC shows.
3. **`--manufacturer`**: the vendor name for a map that is distributed (read-only in MPC, never
   rewritten, listed under Factory › vendor), or `User` (the default) for a personal map the user
   will keep editing in MPC. A `User` map loses its ports, preamble and sync the first time MPC
   saves it, so use a vendor name when those are needed.
4. **Ports.** `--port NAME` adds an `<Input>` and an `<Output>`; `--input` and `--output` add one
   each. Write `"MACOS NAME::WINDOWS NAME"` when the names differ, and repeat the option for each
   variant. Leave ports out if no preamble or clock sync is needed. `Version` follows
   automatically: `0.1` with ports, `0.2` with `--preamble`, `0.3` with `--sync`.
5. **Preamble.** `--preamble "F0 … F7"`, one complete MIDI message per option, in sending order.
   The tool encodes it in MPC's base64 variant. To add a message to an existing file by hand,
   `xmm_tool.py encode F0 … F7` prints the `<message …/>` element. Never use standard base64.
6. **Assignments.** `--assign TARGET=TYPE:CHANNEL:DATA1:CONTROL[:r]`, where TYPE is `note`, `cc`
   or `pb`, CHANNEL is 1–16, and `:r` sets `Mapping_reverse`. Choose CONTROL per target:
   - pads: `4` (Note) for note pads; `5` for CC pads;
   - one-shot actions (Play, Stop, Undo, Tap Tempo, modes, pad banks, browser panels): `3` (Fixed
     Button);
   - latching settings (Record, Overdub, Metronome, Loop Enable, Full Level, Note Repeat to latch):
     `1` (Toggle Button), or `2` (Momentary Button) to act only while held;
   - knobs and faders: `5` (Abs CC); endless encoders: `6` (sends 64 ± n) or `7` (sends 1…63 up,
     127…65 down);
   - Time Correct (57) accepts only `6` or `7`.

   `new` refuses values `check` would reject (channel outside 1–16, pitch bend with data1 not 0,
   relative types on non-CC messages, Time Correct without a relative type).

To edit an existing map instead, change its `<Mapping_>` attributes in place and keep a pairing for
every target. [`examples/Acme Keys 25.xmm`](../../examples/Acme%20Keys%2025.xmm) shows the
layout `new` writes; the tool reproduces it byte for byte.

## Validate

```sh
python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py check --strict "My Controller.xmm"
python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py dump "My Controller.xmm"     # human-readable list of every assignment
```

Fix every `error`. `--strict` also fails on warnings: fix each one unless it is intended (one
message driving two targets, for example, is allowed), and in that case run without `--strict`
and say why. The checker does not know the hardware, so also check against the
controller's documentation:

- [ ] every active pairing has channel 1–16, data1 0–127 (0 for pitch bend), control 1–7;
- [ ] the channel is 1-based (a controller's "channel 10" is `10`);
- [ ] button targets that should fire on any velocity use type `3`, not `4` (type 4 treats velocity
      below 64 as released);
- [ ] port names are character-for-character what MPC shows, including case and spaces; Windows
      names often differ (`MIDIIN2 (…)`) — list each variant as its own `<Input>`/`<Output>`;
- [ ] the preamble decodes to the intended bytes and is safe to receive several times.

## Hand over

Tell the user to quit MPC, copy the file to the user `Midi Learn` folder
([locations](../../docs/loading-and-selection.md#folders)), restart MPC, switch **CONTROL** on for
the controller's input in MIDI preferences, and choose the map in the MIDI Learn panel's GLOBAL tab
(mapping menu, Factory or User). Say that the map was validated but not tested in MPC.

## Pitfalls

- Omitting targets: unlisted targets keep the **previous** map's assignments.
- Editing a file while MPC runs: MPC does not re-read a known file (Refresh only adds new ones), and
  it overwrites the loaded user map on the next change and on quit.
- `Manufacturer="User"` maps lose `Version`, `<midiPreamble>` and `<shouldSyncMidi/>` (and with
  them the port names) the first time MPC saves them. Ship maps that need those as vendor
  (factory-style) maps.
- Expecting the map to load itself when the device is plugged in: it does not.
- `base64:payload` breaks namespace-aware XML parsers (`xml.etree`); `xmm_tool.py` uses plain expat.
- Upper-case `.XMM`, files in sub-folders, a root element without children: silently skipped.
