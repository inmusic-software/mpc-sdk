# MIDI controller scripting

⚠️ Standalone (enhancement, from 3.11) · ✅ Desktop (from 3.10.0) · ✅ Validator · ✅ Agent skill

A controller script lets a third-party MIDI controller drive MPC as if it were built for it: its
buttons, knobs, faders and pads control MPC's transport, mixer, pads, Q-Links and clip matrix, and
MPC's state is sent back to the controller's lights and displays. A script is a pair of text
files: an `.ini` file that identifies the device by its MIDI port names, and a Lua (`.lua`) file
containing the logic. MPC loads the script automatically when the device is connected. This is the
same mechanism MPC uses for the controllers it supports out of the box.

It is for controller manufacturers and for users who want deeper integration than MIDI Learn
provides.

> [!WARNING]
> The scripting interface is subject to change without notice, and unverified controller scripts
> are used at the user's own risk. On standalone hardware a script you write only runs if the
> **Unverified Controller Scripts** enhancement is enabled. See the
> [guide](docs/controller-scripting-guide.md).

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC desktop (macOS / Windows) | ✅ Yes; user scripts load without any extra setting | 3.10.0 or later |
| MPC standalone | ✅ Yes; user scripts require the **Unverified Controller Scripts** enhancement | 3.11 or later |

The scripting interface has its own version number, declared by each script as `scriptVersion`.
The interface described here is **1.0**, which was introduced with scripted controllers in
MPC 3.10.0 and is still the version in MPC 3.11. Scripts declare `scriptVersion=1.0`.

On standalone, third-party scripts need the **Unverified Controller Scripts** enhancement, which
every standalone MPC and Force running MPC 3.11 offers in **Preferences > Enhancements**, together
with **Enable Enhancements**.

## Quick start

1. Copy [`myController.ini`](examples/my-controller/myController.ini) and
   [`myController.lua`](examples/my-controller/myController.lua) into the user `Devices`
   directory, creating it if necessary. See
   [Script locations](docs/script-locations.md#the-two-devices-directories) for the path on every
   platform.
2. Rename both files after your device (lower-case first letter, no spaces, e.g.
   `acmeKeys.ini` / `acmeKeys.lua`), update `script=` in the `.ini`, and replace every
   `myController` in the `.lua` with the new base name.
3. In the `.ini`, set `device`, `manufacturer` and the `input` / `output` port names to the names
   your device's MIDI ports show in MPC's MIDI preferences.
4. In the `.lua`, change the note and CC numbers in the CONSTANTS block to those your device
   sends.
5. Check the pair, running from the repository root:
   `python3 features/code/midi-controller-scripts/skills/write-mpc-controller-script/check_controller_script.py --strict path/to/acmeKeys.ini`
6. On standalone, enable the **Unverified Controller Scripts** enhancement. Then restart MPC or
   [reload scripts](docs/controller-scripting-guide.md#reloading-scripts), and connect the device.

Then read the [guide](docs/controller-scripting-guide.md) to go further.

## Contents

| Path | What it is |
| --- | --- |
| [docs/controller-scripting-guide.md](docs/controller-scripting-guide.md) | **Start here.** The authoritative guide: file layout, required functions, and the patterns for using the interface. |
| [docs/ini-file-reference.md](docs/ini-file-reference.md) | Every key MPC reads from the `.ini` file, parser rules, validation and port matching. |
| [docs/script-locations.md](docs/script-locations.md) | Per-platform script directories, scan order, and what happens with duplicate script names. |
| [docs/script-lifecycle.md](docs/script-lifecycle.md) | The callbacks MPC calls, their arguments, when `OnLoad` / `OnUnload` happen, threading and error behaviour. |
| [docs/lua-environment.md](docs/lua-environment.md) | Lua version, available standard libraries, globals, the shared interpreter, and debugging output. |
| [docs/api-reference.md](docs/api-reference.md) | Reference snapshot of the scripting interface: objects, properties and functions, with control names. |
| [examples/](examples/) | A minimal, hand-written `.ini` + `.lua` pair. |
| [skills/write-mpc-controller-script/](skills/write-mpc-controller-script/SKILL.md) | Instructions for AI coding agents, and `check_controller_script.py`, a static checker for a script pair. |

## Next steps

- Read the [guide](docs/controller-scripting-guide.md), then keep the [API reference](docs/api-reference.md) to hand.
- No lights or displays needed? A [MIDI Learn map](../../formats/midi-learn-maps/README.md) needs no code.
- Not sure this is the right feature? See [Which controller or screen feature do I need?](../../../docs/choosing-a-control-feature.md)
