# MIDI Control Mode and scenes

✅ Standalone · ✅ Desktop (through a connected MPC) · ✅ Validator · ✅ Agent skill

In MIDI Control Mode the MPC's pads, Q-Links, buttons, touch strip and on-screen XY pad send MIDI,
so the MPC works as a MIDI controller for external gear or a DAW. A **scene** says what each
control sends: a note or CC, channel, range, toggle and LED behaviour, separately for each of 8
banks. Scenes are saved inside projects and can be exchanged as `.mcn` files.

With this folder you can generate scene files, for example a controller layout for a particular
synth or DAW template, and read or convert existing ones.

Do not confuse this with:

- [MIDI controller scripting](../../code/midi-controller-scripts/README.md), where an **external**
  controller drives MPC. Control names are shared between the two.
- MIDI Learn, which maps external MIDI to MPC parameters (`.xmm` files, documented in [MIDI Learn maps](../midi-learn-maps/README.md)).
- [Controller Mode](../../protocols/controller-mode/README.md), where the MPC hardware becomes the surface of the
  desktop software over USB.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes. Output goes through a connected MPC. | 3.11 or later |

## Quick start

1. Write a spec listing the controls you want to change. Start from
   [examples/drum-and-synth-scene.spec.json](examples/drum-and-synth-scene.spec.json).
2. Build and check it. Run from the repository root:
   ```
   python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py build my-scene.spec.json "My Scene.mcn"
   python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py check --strict "My Scene.mcn"
   ```
3. Copy `My Scene.mcn` to the MPC (any drive or folder the browser can reach) and load it from the
   browser. MPC loads the scene and opens MIDI Control Mode.
4. On standalone, choose the output under **Preferences → MIDI / Sync → MIDI CONTROL MODE OUTPUT**
   (some models default to `<none>`). Save the project to keep the scene.

## Contents

| Path | What it is |
| --- | --- |
| [docs/midi-control-mode.md](docs/midi-control-mode.md) | The mode: entering it, banks, exactly what each control sends, MIDI ports, LED feedback |
| [docs/scene-file-format.md](docs/scene-file-format.md) | Both `.mcn` encodings, how MPC tells them apart, every field, and how tolerant the parser is |
| [docs/control-reference.md](docs/control-reference.md) | All 265 control slots: index, name, type, default mapping, which hardware they belong to |
| [docs/scene-locations.md](docs/scene-locations.md) | Where scenes are saved and loaded, the factory scenes and their known problems |
| [examples/](examples/README.md) | A generated current-encoding scene, its spec, and a hand-written legacy XML scene |
| [skills/create-mpc-midi-control-scene/](skills/create-mpc-midi-control-scene/SKILL.md) | Agent instructions and `mcn_tool.py` (build / check / dump) |

## Next steps

- Look up every control slot in [control-reference.md](docs/control-reference.md).
- Read [midi-control-mode.md](docs/midi-control-mode.md) for exactly what each control sends.
- Want an external controller to drive MPC instead? See [Which controller or screen feature do I need?](../../../docs/choosing-a-control-feature.md)
