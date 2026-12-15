# Script locations and discovery

Where MPC looks for controller scripts, in what order, and what it does when two scripts collide.
Describes MPC 3.11; subject to change.

## The two `Devices` directories

| | User directory (put your scripts here) | System directory (official scripts; read-only) |
| --- | --- | --- |
| macOS | `~/Library/Application Support/Akai/MPC 3/Devices` | `/Library/Application Support/Akai/MPC 3/Devices` |
| Windows | `%ProgramData%\Akai\MPC 3\Devices` (normally `C:\ProgramData\Akai\MPC 3\Devices`) | `Devices` inside the MPC installation directory, by default `C:\Program Files\Akai Pro\MPC 3\Devices` |
| Standalone | `Devices` inside `MPC Documents` (`Force Documents` on Force) on internal storage, the drive MPC's browser calls **User**. Where internal storage is mounted depends on the model and its storage type (often `/data`) | `/usr/share/Akai/SME0/Devices`, the same on every standalone MPC and Force |

Notes:

- On Windows the user directory is under the machine-wide `ProgramData` folder, not the user
  profile, so it is shared by all Windows users of the machine.
- The user directory is not created for you by the script loader. If it does not exist, create it.
- On standalone the system directory is on the read-only root filesystem.

## Discovery

1. MPC scans the **user** directory first, then the **system** directory.
2. Each directory is searched **recursively** for files matching `*.ini`. Sub-directory names are
   not significant (the official scripts are grouped by manufacturer).
3. Each `.ini` file is parsed and validated as described in the
   [`.ini` file reference](ini-file-reference.md#validation-summary). Files that fail are skipped
   silently.
4. A directory that does not exist is skipped.

The scan runs when MPC starts and whenever scripts are reloaded
(see [Reloading scripts](controller-scripting-guide.md#reloading-scripts)). Connecting or
disconnecting a MIDI device does **not** trigger a scan: a script must already be known to MPC
when its device is plugged in.

## Duplicate script names

Scripts are identified by the base name of the `.lua` file (which is also the name of the script's
Lua table). When a scan finds a second accepted script with the same base name:

| Situation | Result |
| --- | --- |
| The later one has a **higher** `scriptVersion` | It replaces the earlier one. |
| The later one has an **equal or lower** `scriptVersion` | It is ignored. |

Versions are compared as (major, minor) pairs, after unsupported versions have already been
discarded. Because the user directory is scanned first, a user script wins a tie against an
official script of the same name and version. This lets you override an official script by copying
both of its files into the user directory under the same names and editing them (on standalone
this needs the Unverified Controller Scripts enhancement, because the edited script no longer
matches its checksum).

The order in which files *within* one directory tree are visited is not defined, so do not rely on
it: give each of your own scripts a unique base name.

## What a scan changes

After a scan MPC compares the accepted list with the scripts it is already running:

- A running script whose `.lua` file is no longer in the accepted list has its `OnUnload` called
  and is removed.
- A newly accepted script is loaded and, if its device is already connected, its `OnLoad` is
  called.
- Up to 32 device definitions can be active at once.

## Device matching

A script is tied to hardware only through the port names in its `.ini` file; see
[`input` and `output`](ini-file-reference.md#input-and-output). USB vendor/product IDs are not
used. Only one connected device per script is supported: if two identical controllers are
connected, they are not handled as two independent instances.
