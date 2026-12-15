# The `.ini` file reference

Every controller script is described by one `.ini` file. MPC finds the `.ini` file first (see
[Script locations](script-locations.md)); the `.ini` file names the `.lua` script and the MIDI
ports that identify the device. For an introduction see the
[guide](controller-scripting-guide.md#the-ini-file).

This page describes exactly what MPC reads from the file. It describes MPC 3.11 and is
subject to change.

## File syntax

| Rule | Detail |
| --- | --- |
| File name | Any name ending `.ini`. The name itself is not significant. |
| Encoding | Plain text. Use ASCII or UTF-8 without a byte-order mark. |
| Lines | Read one at a time; leading and trailing whitespace on every line is ignored. `LF` and `CRLF` line endings both work. |
| Comments | A line whose first non-space character is `;` or `#`. Comments are **not** recognised at the end of a line: everything after `=` is part of the value. |
| Sections | `[name]`: a line starting with `[` and containing `]`. The section name is the text between `[` and the first `]`, and is case-sensitive. |
| Key/value | `key=value`, split at the **first** `=`. Whitespace around the key and around the value is trimmed. The value may be empty; the key may not. Keys are case-sensitive. |
| Quoting | None. Quote characters are kept as part of the value. |
| Anything else | Lines that are not a comment, section or `key=value` are silently ignored, as are unknown sections and unknown keys. |
| Repeated keys | For `input` and `output`, every occurrence adds a port. For all other keys the last occurrence wins. |

There is no error reporting: a file that fails any of the checks below is skipped without a
message.

## `[info]` section

| Key | Required | Type | Default | Description |
| --- | --- | --- | --- | --- |
| `device` | yes | string | — | Device name. If missing or empty the whole file is ignored. |
| `manufacturer` | no | string | empty | Manufacturer name. |
| `input` | see below | comma-separated list of strings | none | One line per MIDI port on which MPC *receives* from the device. Repeatable. |
| `output` | see below | comma-separated list of strings | none | One line per MIDI port on which MPC *sends* to the device. Repeatable. |
| `script` | yes, for a scripted device | file name | — | The Lua script. Resolved relative to the directory containing the `.ini` file. Must exist and must have the extension `.lua` (lower case). |
| `scriptVersion` | yes, when `script` is set | `major.minor` | — | The scripting interface version the script targets. |
| `checksum` | no (see below) | 64 lower-case hex characters | empty | Verification value for official scripts. Omit from your own scripts. |

### `device` and `manufacturer`

Free text. `device` is the only key that is always required.

### `input` and `output`

- Each line describes **one port**. The value is a comma-separated list of every name that port can
  have (names differ between operating systems, and may be truncated by the OS).
- The list is split on `,` only. Whitespace next to a comma is **not** removed, so
  `input=Foo, Bar` yields the names `Foo` and ` Bar` (with a leading space). Do not put spaces
  around the commas. A port name that itself contains a comma cannot be expressed.
- A connected MIDI port is matched to a line when its name is **exactly equal** (case-sensitive)
  to one of the names on that line.
- **Windows only:** a port also matches when its name is one of the listed names preceded by a
  numeric instance prefix of the form `2- ` (digits, hyphens and spaces ending in a hyphen), which
  Windows adds when it has seen more than one device of the same type. `2- My Controller` therefore
  matches `My Controller`.
- At most **8** `input` lines and **8** `output` lines are supported.

<a id="port-indices"></a>
**Port indices.** The first `output` line is output port `0`, the second is `1`, and so on. This is
the `outputIndex` argument of the `midiOut.Send…` functions. `input` lines are numbered the same
way, but the handler functions do not report which input port a message arrived on.

**When the script runs.** The script's `OnLoad` is called once every listed input port **and**
every listed output port is connected. `OnUnload` is called as soon as any one of them
disconnects. List only ports the device always presents. See
[Script lifecycle](script-lifecycle.md).

### `script`

- A file name (or relative path) resolved against the directory of the `.ini` file. Keeping the
  two files side by side with a plain file name is the supported layout.
- The script's base name (file name without `.lua`) becomes the name of the device's global Lua
  table, so it must be a valid Lua identifier. Follow the official scripts: start with a lower-case
  letter, use only letters, digits and underscores, and no spaces (for example `myController.lua`).
  Do not use a name that is already a global in the script environment, such as `mpc`, `console`,
  `JSON`, or a Lua standard library name (`string`, `table`, `math`, ...).
- The base name must be unique among all scripts; see
  [Duplicate script names](script-locations.md#duplicate-script-names).
- If the named file does not exist, or its extension is not exactly `.lua`, the `script` key is
  ignored and the file is treated as a
  [script-less mapping file](#script-less-mapping-files).

### `scriptVersion`

- Format: two non-negative decimal integers separated by a single `.`, e.g. `1.0`. Only the
  characters `0`-`9` and `.` are allowed. Anything else (`1`, `1.0.0`, `v1.0`, `1.0 beta`) is
  treated as missing.
- A script loads only if `major` **equals** MPC's scripting interface major version and `minor` is
  **less than or equal to** MPC's minor version. Otherwise the script is skipped.
- A missing or malformed `scriptVersion` means the script is skipped.

Interface versions in MPC 3.11:

| Version | Notes |
| --- | --- |
| 1.0 | Initial release of scripted controllers, in MPC 3.10.0. Still the current version in MPC 3.11. |

Declare `scriptVersion=1.0`. MPC 3.11 skips a script that declares any higher version, such as
`1.1`.

### `checksum`

Used by MPC to verify the scripts it ships. It cannot be generated for third-party scripts.

| Platform | Behaviour |
| --- | --- |
| Desktop (macOS, Windows) | Never checked. Omit it. |
| Standalone, **Unverified Controller Scripts** enhancement off | A script without a valid checksum is skipped. |
| Standalone, **Unverified Controller Scripts** enhancement on | Not checked. Omit it. |

The `scriptVersion` check applies in every case.

## Validation summary

MPC accepts a scripted device when all of these hold:

1. The `.ini` file is in a scanned directory and has an `[info]` section with a non-empty `device`.
2. `script` names an existing `.lua` file next to the `.ini` file.
3. `scriptVersion` is well-formed and supported.
4. On standalone only: the checksum is valid **or** the Unverified Controller Scripts enhancement
   is on.
5. No other accepted script with the same base name has an equal or higher `scriptVersion` earlier
   in the scan order ([details](script-locations.md#duplicate-script-names)).

MPC can hold at most **32** device definitions at once (official and user combined); further
files are ignored.

## Minimal example

```ini
[info]
device=My Controller
manufacturer=My Company
input=My Controller,My Controller MIDI 1
output=My Controller,My Controller MIDI 1
script=myController.lua
scriptVersion=1.0
```

See [examples/my-controller](../examples/my-controller/).

## Script-less mapping files

An `.ini` file with **no usable `script` key** is still loaded, as a static mapping table with no
Lua involved. The same parser then also reads the sections below. These sections are ignored when
the file names a script.

This section is informative: MPC 3.11 reads the static format, but the supported way for third
parties to add a device is a script.

All numbers are decimal and zero-based. Channels are 0-15, notes and CCs 0-127. A value must be
exactly two comma-separated integers, `channel,number`; other lines are ignored. Non-numeric text
parses as `0`.

| Section | Line format | Effect |
| --- | --- | --- |
| `[in:note:mpcPad]` | `<pad index>=<channel>,<note>` | Note plays MPC pad `pad index` (0-15). |
| `[in:note:forcePad]` | `<pad index>=<channel>,<note>` | Note plays Force pad `pad index` (0-63). |
| `[in:note:control]` | `<control name>=<channel>,<note>` | Note presses the named control. |
| `[in:cc:control]` | `<control name>=<channel>,<cc>` | CC drives the named control. |
| `[in:cc:qlink]` | `<qlink index>=<channel>,<cc>` | CC sets Q-Link `qlink index` (0-15) to the CC value as an absolute position. |
| `[in:note:trackMute]` | `<track index>=<channel>,<note>` | Note-on toggles the mute of track `track index`. |
| `[out:cc:qlink]` | `<qlink index>=<channel>,<cc>` | MPC sends this CC on output port `0` when the light value of Q-Link `qlink index` (0-15) changes. |

Control names are listed in the
[interface reference](api-reference.md#control-names); unknown names are ignored.

`scriptVersion` and `checksum` are not consulted for a script-less file.
