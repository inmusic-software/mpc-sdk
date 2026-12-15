# MIDI Learn maps (`.xmm`)

⚠️ Standalone (engine only; no way to choose a map) · ✅ Desktop · ✅ Validator · ✅ Agent skill

A MIDI Learn map is a small XML file that makes a third-party keyboard, pad controller or control
surface drive MPC's built-in functions: pads, pad banks, Q-Links, transport, modes, looper,
sequence parameters and (on desktop) window panels. Each entry pairs a fixed MPC **target** with
the note, CC or pitch-bend message that drives it. A map can also name the controller's MIDI ports
so that MPC sends it set-up messages (a sysex "preamble") and MIDI clock.

It is for controller manufacturers who want to ship a ready-made map, and for users who want to
share or hand-edit the maps they made in MPC. For two-way integration (lights, displays,
device-specific logic) use [controller scripting](../../code/midi-controller-scripts/README.md) instead.

## Limits

- **Cannot be chosen on standalone.** The standalone engine reads maps, but the current
  touchscreen software has no way to choose one. See
  [Standalone hardware and the plugin](docs/loading-and-selection.md#standalone-hardware-and-the-plugin).
- **One map at a time.** The user chooses one map, and it applies to every MIDI port set to
  CONTROL; MPC does not pick a map per device. See
  [loading-and-selection.md](docs/loading-and-selection.md).
- **No feedback.** A map cannot light LEDs or draw on displays; apart from a one-off preamble it
  only receives. See
  [relationship-to-other-features.md](docs/relationship-to-other-features.md).

For any of these, use [controller scripting](../../code/midi-controller-scripts/README.md).

MPC ships 70 factory maps (Akai, Alesis, M-Audio, Novation, Native Instruments, Korg, Arturia,
Ableton).

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC desktop (macOS / Windows), application | ✅ Yes: maps are chosen, created and edited in the MIDI Learn browser panel | 3.11 or later |
| MPC desktop, as a plugin in a DAW | ✅ Yes: maps apply to MIDI the DAW sends to the plugin | 3.11 or later |
| MPC standalone | the engine reads maps, but the current touchscreen UI cannot choose one; see [details](docs/loading-and-selection.md#standalone-hardware-and-the-plugin) | 3.11 or later |

## Quick start

Run these commands from the repository root.

1. Generate a complete starting map. The file name, without `.xmm`, is the name shown in MPC.

   ```sh
   python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py new "My Controller.xmm" \
       --manufacturer Acme --port "My Controller" \
       --assign "Pad 1=note:10:36:4" --assign Play=cc:1:118:3
   ```

   This lists all 121 targets (unused ones as `Mapping_type="0"`) and sets `Version` to match the
   sections you ask for. Main options (all are in `xmm_tool.py new --help`):
   - `--manufacturer`: your company name (the map then appears under **Factory › *your name***),
     or `User` (the default) for an ordinary editable user map;
   - `--port`, `--input`, `--output`: port names exactly as MPC shows them in its MIDI
     preferences, needed only for a preamble (`--preamble F0 … F7`) or clock sync (`--sync`);
   - `--assign TARGET=TYPE:CHANNEL:DATA1:CONTROL`, or `--spec FILE.json` for many assignments,
     using the [target table](docs/target-controls.md).

   Or copy [`examples/Acme Keys 25.xmm`](examples/Acme%20Keys%2025.xmm) and edit its `Mapping_*`
   values, keeping a pairing for every target from 0 to 120.
2. Check it: `python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py check --strict "My Controller.xmm"`
3. Quit MPC, and copy the file into the user `Midi Learn` folder for your platform (see
   [Folders](docs/loading-and-selection.md#folders)).
4. Start MPC. In MIDI preferences, switch **CONTROL** on for the controller's input port. Open the
   **MIDI Learn** browser panel, **GLOBAL** tab, and choose the map from the mapping menu.

## Contents

| Path | What it is |
| --- | --- |
| [docs/file-format.md](docs/file-format.md) | **The specification**: every element and attribute, versions, port names, the preamble encoding, clock sync, and what MPC writes back. |
| [docs/target-controls.md](docs/target-controls.md) | Every `Target_control` index (0–120): name, what it does, which control types it accepts, platform limits. |
| [docs/mapping-behaviour.md](docs/mapping-behaviour.md) | How incoming MIDI is matched, the seven control types, thresholds, and learning. |
| [docs/loading-and-selection.md](docs/loading-and-selection.md) | Folders per platform, when files are read, factory and user maps, how a map is chosen, the MIDI Learn UI, `VERSION.xml`. |
| [docs/parser-and-errors.md](docs/parser-and-errors.md) | What MPC tolerates, what makes it skip a file, and which errors it shows. |
| [docs/relationship-to-other-features.md](docs/relationship-to-other-features.md) | Controller scripts (which wins), project MIDI Learn, MIDI control scenes. |
| [examples/](examples/) | A hand-written map and one factory map as a reference. |
| [skills/create-mpc-midi-learn-map/](skills/create-mpc-midi-learn-map/SKILL.md) | Instructions for AI coding agents, and `xmm_tool.py` (`new` map generator, `check` validator, preamble `encode`/`decode`, `dump`, `targets`). |

## Next steps

- Find the target for each control in [target-controls.md](docs/target-controls.md).
- Need lights, displays or device-specific logic? Use [MIDI controller scripts](../../code/midi-controller-scripts/README.md).
- Not sure this is the right feature? See [Which controller or screen feature do I need?](../../../docs/choosing-a-control-feature.md)
