# Launchers — examples

Each sub-folder is one complete launcher. To install one, copy the whole folder into a `Launchers`
folder (see [../docs/install-locations.md](../docs/install-locations.md)), for example
`<USB drive>/Launchers/hello-launcher/`.

| Folder | What it shows |
| --- | --- |
| [`hello-launcher/`](hello-launcher/) | The minimal launcher for a standalone MPC: a `launcher.json` with `name` and `file`, a POSIX shell script, and a 70 × 70 `button.png`. Pressing its tile appends a few lines (date, folder, user, machine) to `hello.log` in the launcher's folder, or to `/tmp/hello-launcher.log` if that folder cannot be written. |
| [`multi-platform/`](multi-platform/) | One launcher with a different file for each build of MPC (`file32`, `file64`), files in a sub-folder, and no `button.png` (so MPC draws a tile with the letter "P"). Each script appends a line to `report.log` in the launcher's folder saying which one ran. |
| [`shutdown/`](shutdown/) | A system action: a **SHUTDOWN** tile that flushes pending writes with `sync`, then powers the unit off with `poweroff`. |
| [`updater/`](updater/) | A system action: an **UPDATER** tile that flushes pending writes, then restarts the unit in its updater (`reboot update`), ready to be given new firmware. This is the same command the MPC application uses to restart into the updater. |

| File | Purpose |
| --- | --- |
| `hello-launcher/launcher.json` | Manifest. `"file"` is used on every standalone MPC, 32- or 64-bit. |
| `hello-launcher/launch.sh` | The script run by `/bin/sh`. |
| `hello-launcher/button.png` | 70 × 70 RGBA tile, white glyph on a transparent background. |
| `multi-platform/launcher.json` | Manifest with `file32` and `file64` keys. |
| `multi-platform/bin/report-32.sh`, `report-64.sh` | Run on 32-bit / 64-bit standalone builds. |
| `shutdown/launcher.json`, `shutdown/shutdown.sh`, `shutdown/button.png` | Manifest, script and 70 × 70 tile for the shutdown launcher. |
| `updater/launcher.json`, `updater/updater.sh`, `updater/button.png` | Manifest, script and 70 × 70 tile for the updater launcher. |

Notes:

- `hello-launcher` is written to load and run on a standalone MPC as-is. It has been checked
  against the documented parsing rules and run under `sh` on a computer, but not yet on a device.
- `multi-platform` is primarily an illustration of key selection. Its scripts follow the same rules as
  `hello-launcher`.
- `shutdown` and `updater` come from the MPC developers. They show the pattern for a launcher
  that ends the session: run `sync` first so nothing waiting to be written to a drive is lost,
  then `exec` the command. Because MPC runs a launcher outside the MPC application, the script
  keeps running while the application is stopped. They need permission to power off and reboot
  the unit (see the runtime note in [../docs/launching.md](../docs/launching.md)).
- `reboot update` is specific to the standalone MPC firmware; it is not a standard Linux command
  form. Don't use it anywhere else.
- The `.sh` files must keep Unix (LF) line endings. If your Git client converts line endings on
  checkout, re-save them with LF before copying to a drive.
- The scripts do not need execute permission, because their names end in `.sh`.
