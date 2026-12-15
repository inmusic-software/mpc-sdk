---
name: create-mpc-launcher
description: Create, review or debug an Akai MPC "launcher" - a folder with a launcher.json, a script or executable and an optional button.png that adds a tile to the MPC mode menu and runs when pressed. Use when asked to write a launcher, package a script to run from the MPC mode menu, or work out why a launcher does not appear or does not start.
---

# Create an MPC launcher

Launchers are a beta enhancement of standalone MPC, available in MPC 3.11 or later. Read these before writing anything:

- [../../docs/launcher-format.md](../../docs/launcher-format.md) - folder layout, `launcher.json` keys, tile
- [../../docs/launching.md](../../docs/launching.md) - how the file is run, and what it can rely on
- [../../docs/install-locations.md](../../docs/install-locations.md) - where the folder goes
- [../../docs/enabling.md](../../docs/enabling.md) - the preference the user must switch on

Start from [../../examples/hello-launcher/](../../examples/hello-launcher/). For a launcher that
ends the session (shut down, reboot, restart into the updater), start from
[../../examples/shutdown/](../../examples/shutdown/) or [../../examples/updater/](../../examples/updater/):
`sync`, then `exec` the command.

## Workflow

1. **Clarify the job.** What should happen when the tile is pressed, on which product(s), and
   does it need anything not already on the device? A launcher runs with the same rights as MPC
   itself and without confirmation, so state plainly to the user anything destructive it does.
2. **Create the folder** `<Short Name>/`. The folder name only affects ordering.
3. **Write the entry point** as a POSIX `sh` script named `*.sh` (default: `launch.sh`):
   - find its own files with `dir="${AZ0X_SCRIPT_SRCDIR:-$(pwd)}"`;
   - take no arguments and read nothing from standard input;
   - write a log file (try `$dir`, fall back to `/tmp`), since no output is shown anywhere;
   - tolerate being started twice at once, and the drive being read-only;
   - exit promptly or deliberately run on; MPC neither waits nor reports completion.
4. **Write `launcher.json`**: `"name"` plus the file key(s).
   - Script-only launcher for standalone MPC: `{"name": "...", "file": "launch.sh"}`.
   - Native binaries: provide `file32` and/or `file64`. Do not add `file` as a "fallback" beside
     only one of them; it will not be used for the other.
5. **Add `button.png`** (optional): 70 x 70, PNG with transparency. Without it MPC draws the
   name's first letter in a box. Do not invent artwork paths in the JSON; the file name is fixed.
6. **Validate** with the checklist below.
7. **Tell the user how to install and enable it**: copy the folder into a `Launchers` folder (see
   the [locations table](../../docs/install-locations.md#standalone-mpc)), enable Preferences >
   Enhancements > Enable Enhancements (Launchers is ticked by default), open the mode menu and go
   past the last page of modes.

## Validation checklist

- [ ] `launcher.json` is in the launcher folder's top level and parses as strict JSON
      (`python3 -m json.tool launcher.json`), top level an object.
- [ ] `name` is a non-empty string, short enough for two lines under a tile.
- [ ] There is a file key for every target build (32-bit, 64-bit), chosen per the "Which key is used" table.
- [ ] Every file key's value is a string, a relative path with `/` separators, with no `..` that
      leaves the folder.
- [ ] Each named file exists inside the launcher folder and is a regular file.
- [ ] No symbolic links: not the file, not any folder on the way to it, not the launcher folder.
- [ ] Shell scripts end in `.sh`, pass `sh -n`, use only POSIX `sh`, and have LF line endings
      (`grep -c $'\r' launch.sh` prints 0).
- [ ] Any non-`.sh` entry point is built for the target device and has execute permission.
- [ ] `button.png`, if present, is a real PNG, 70 x 70.
- [ ] The folder is a direct child of a folder named exactly `Launchers`.

## Pitfalls

- **Silent failure.** An invalid launcher is ignored with no message. If the tile is missing,
  walk the checklist; if no launcher page exists at all, the enhancement is off or no launcher
  is valid.
- **"Could not be started"** on press means the file vanished, is behind a symlink, or is a
  non-`.sh` file without execute permission. A script that starts and then fails shows nothing.
- **Most specific key wins even when broken.** A bad `file64` hides the launcher on 64-bit builds
  even if `file` is fine.
- **`file` is ignored** when `file32` or `file64` is present.
- **The `#!` line is not honoured for `.sh` files**; they are always run by `/bin/sh`. Do not
  rely on bash features. To use another interpreter, `exec` it from the script.
- **No arguments, no MPC environment.** Only `AZ0X_SCRIPT_SRCDIR` is provided.
- **Working directory is the launcher folder**, not the folder of a nested entry point.
- **Do not assume a UI.** MPC keeps the screen; a launcher has no way to show progress.
- **The system is minimal.** No Python, `bash` or `curl`; ship anything else the launcher needs
  in its folder. Do not promise things the docs mark TODO; say they are unverified and test on
  the device. For which models are 32-bit and which
  64-bit, use the table in `docs/launcher-format.md`.
- Launchers need MPC 3.11 or later on standalone hardware, with the enhancement switched on.
