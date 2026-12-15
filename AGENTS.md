# Instructions for AI agents

This repository is the MPC SDK: specifications and examples for extending Akai Professional MPC
(standalone hardware and desktop software). It contains documentation and examples, not MPC itself.
Use it as the reference when a user asks you to build something for MPC.
This is version 1.0 of the SDK. It describes MPC 3.11.

## How to use this repository

1. Find the task in the table below and read that feature's `README.md` first.
2. If the feature has a skill, read its `SKILL.md` and follow it. Skills are plain markdown files
   in `features/<group>/<feature>/skills/<skill>/`; you do not need them installed to use them.
3. Read the specification files in the feature's `docs/` folder before generating any file.
   Copy structure from `examples/`, not from memory.
4. Run the feature's validator script on your output where one exists, with `--strict` so that
   warnings also fail. Every tool takes `--help`.
5. Tell the user where to put the result. Install locations differ between macOS, Windows and
   standalone, and each feature documents them.

## Task routing

| The user wants to… | Read | Skill | Validator |
| --- | --- | --- | --- |
| Build or package an expansion, or debug one that does not show up | [features/formats/expansions](features/formats/expansions/README.md) | [build-mpc-expansion](features/formats/expansions/skills/build-mpc-expansion/SKILL.md) | `features/formats/expansions/examples/tools/make_xpn.py` |
| Generate a drum groove, bass line or melody as a pattern file | [features/formats/patterns](features/formats/patterns/README.md) | [create-mpc-pattern-file](features/formats/patterns/skills/create-mpc-pattern-file/SKILL.md) | `validate_mpcpattern.py` in the skill folder |
| Add a custom arpeggiator pattern | [features/formats/arpeggiator-patterns](features/formats/arpeggiator-patterns/README.md) | [create-mpc-arp-pattern](features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/SKILL.md) | `arp_pattern_tool.py check` in the skill folder |
| Add a custom chord progression | [features/formats/chord-progressions](features/formats/chord-progressions/README.md) | [create-mpc-progression](features/formats/chord-progressions/skills/create-mpc-progression/SKILL.md) | `validate_progression.py` in the skill folder |
| Add a tile to the mode menu that runs a script | [features/code/launchers](features/code/launchers/README.md) | [create-mpc-launcher](features/code/launchers/skills/create-mpc-launcher/SKILL.md) | none |
| Make a MIDI controller drive MPC | [features/code/midi-controller-scripts](features/code/midi-controller-scripts/README.md) | [write-mpc-controller-script](features/code/midi-controller-scripts/skills/write-mpc-controller-script/SKILL.md) | `check_controller_script.py` in the skill folder |
| Drive the MPC's Live Control screens from other software | [features/protocols/ableton-live-control](features/protocols/ableton-live-control/README.md) | [implement-mpc-live-control-host](features/protocols/ableton-live-control/skills/implement-mpc-live-control-host/SKILL.md) | none (`examples/mpc_live_control.py` builds and parses messages; it does not validate) |
| Not sure which controller, MIDI control or screen feature fits | [docs/choosing-a-control-feature.md](docs/choosing-a-control-feature.md) | none | none |
| View, capture or control a standalone MPC's screen over the network | [features/protocols/screen-sharing](features/protocols/screen-sharing/README.md) | [build-screen-sharing-client](features/protocols/screen-sharing/skills/build-screen-sharing-client/SKILL.md) | none |
| Use MPC hardware as a controller and display for desktop software | [features/protocols/controller-mode](features/protocols/controller-mode/README.md), then [features/protocols/controller-mode-screen](features/protocols/controller-mode-screen/README.md) | none | none |
| Draw on an MPC's screen over USB from your own software, or implement the USB remote screen protocol | [features/protocols/controller-mode-screen](features/protocols/controller-mode-screen/README.md) and its [protocol](features/protocols/controller-mode-screen/docs/protocol.md); the [Remote Screen SDK](https://github.com/inmusic-software/mpc-remote-screen-sdk) has the examples, and [MPC Virtual Monitor](https://github.com/inmusic-software/mpc-virtual-monitor) is a demo application | none | none |
| Read an MPC or Force control surface's buttons, pads and knobs, or light its LEDs, pads and OLEDs, over MIDI (a standalone MPC or Force must be in Controller Mode) | [features/protocols/controller-mode-midi](features/protocols/controller-mode-midi/README.md); per-model maps in its `docs/maps/` and `data/` | none | `features/protocols/controller-mode-midi/tools/mapgen.py check` |
| Prepare WAV samples so MPC picks up their root note, loops, slices, tempo or key | [features/formats/wav-metadata](features/formats/wav-metadata/README.md) | [prepare-mpc-ready-wav-samples](features/formats/wav-metadata/skills/prepare-mpc-ready-wav-samples/SKILL.md) | `features/formats/wav-metadata/examples/dump_mpc_wav.py` |
| Map a MIDI keyboard or controller to MPC functions without scripting | [features/formats/midi-learn-maps](features/formats/midi-learn-maps/README.md) | [create-mpc-midi-learn-map](features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/SKILL.md) | `xmm_tool.py check` in the skill folder |
| Make the MPC's own pads and knobs send MIDI to other gear (MIDI Control mode) | [features/formats/midi-control-scenes](features/formats/midi-control-scenes/README.md) | [create-mpc-midi-control-scene](features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/SKILL.md) | `mcn_tool.py check` in the skill folder |
| Give a plugin a custom touch-screen UI or Q-Link mapping | [features/code/plugin-ui](features/code/plugin-ui/README.md), then the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk)'s `docs/ui-reference.md` | the MPC Plugin SDK's `mpc-plugin-ui` skill | the MPC Plugin SDK's `tools/validate.py` |
| Make a tile, icon, cover or other image for MPC, set a colour or choose a font, and need its size, format or encoding | [features/formats/ui-assets](features/formats/ui-assets/README.md) | none | none |
| Build or install a third-party plugin for MPC | [features/code/plugins](features/code/plugins/README.md) | none | none |
| Read or write a project or program file | [features/formats/projects](features/formats/projects/README.md), [features/formats/programs](features/formats/programs/README.md) | none | none |
| Find out what a model can do, or which version added something | [docs/mpc-models.md](docs/mpc-models.md), [docs/mpc-software-history.md](docs/mpc-software-history.md) | — | — |
| Identify a file type, or find where MPC keeps user content | [docs/project-structure-and-file-types.md](docs/project-structure-and-file-types.md) | — | — |

## Rules

- **The specification is the authority.** Do not rely on what you remember about MPC file formats;
  community descriptions of older formats are often wrong for current software.
- **A `> **TODO:**` note means unknown.** Do not fill the gap with a guess. Tell the user that the
  point is unconfirmed and, where it matters, suggest how they can test it on their own device.
- **MPC usually fails silently.** A malformed file is typically skipped with no error message, so
  validate before handing a file over, and say that you have not tested it in MPC.
- **Check availability before promising a feature.** Several features are standalone-only, some
  need an "Enhancements" preference switched on. Each README has an
  availability table.
- **Do not confuse the two screen features.** Both have "Remote Screen" in their product names,
  so describe them by which way the screen travels:
  - **Screen sharing** (`protocols/screen-sharing`): the MPC *sends* its screen. A standalone MPC runs its
    own software and shares its screen over the network with one viewer, which can operate it.
    On the MPC it is the **Remote Screen** preference; the computer app is the
    [Remote Screen Viewer](https://github.com/inmusic-software/mpc-remote-screen).
  - **Controller Mode remote screen** (`protocols/controller-mode-screen`): the MPC *receives* a
    screen. Software on a computer draws the MPC's screen over USB while the MPC is in Controller
    Mode, using the [Remote Screen SDK](https://github.com/inmusic-software/mpc-remote-screen-sdk). `protocols/controller-mode` describes the mode from the MPC's side.
- **Keep to public product names** in anything you write for the user.

## Contributing to this repository

New features follow [features/_template/](features/_template/) and go in the group that fits:
`formats/`, `protocols/` or `code/`. State only what has been
verified, mark the rest with `> **TODO:**`, and keep one topic per file in `docs/`. Follow
[CONTRIBUTING.md](CONTRIBUTING.md) as well.
