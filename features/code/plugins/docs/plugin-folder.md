# The plugin folder and `plugin.json`

On standalone MPC and on MPC desktop, each MPC plugin is installed as one folder inside a
`VST2 Plugins` folder (see [installing-plugins.md](installing-plugins.md) for where those are).
The host does **not** load a plugin to find out what it is. It reads a `plugin.json` descriptor
from the folder instead, and only loads the library when the user adds the plugin to a project.
The format is the same on both; only the keys that choose the library differ.

## Layout

```
VST2 Plugins/
  Acme - VST - Wobble/          one folder per plugin
    plugin.json                 required: describes the plugin
    VST/
      wobble.so                 the VST2 library (path given by plugin.json)
    Plugin Skins/               optional: custom touchscreen / Q-Link layouts
      TUI.json
      Q-Links.json
    version.xml                 optional: minimum UI layout version
    ...                         any other assets the plugin needs
```

| Item | Required | Notes |
| --- | --- | --- |
| Plugin folder | yes | A direct child of `VST2 Plugins`. Sub-folders are not searched for further plugins. |
| `plugin.json` | yes | Exact, case-sensitive file name. |
| Library | yes | Anywhere inside the plugin folder; `plugin.json` gives its relative path. Putting it in a `VST` sub-folder is a convention only. Standalone MPC does not check the file extension. On macOS desktop the library is normally a `.vst` bundle (a folder), which is accepted only if its name ends in `.vst`; everywhere else it must be a file. |
| `Plugin Skins/` | no | See [host-behaviour.md](host-behaviour.md#user-interface). |
| `version.xml` | no | See [host-behaviour.md](host-behaviour.md#versionxml). |

### Folder name

The folder should be named:

```
<manufacturer> - VST - <name>
```

or, if the plugin has no manufacturer, `VST - <name>`. `<manufacturer>` and `<name>` are the
values in `plugin.json`, with any characters that are not legal in file names removed. Avoid
`" # @ , ; : < > * ^ | ? \ /` in both values so that the folder name matches exactly.

The host still lists a plugin whose folder name does not match (it is not an error), but the name
matters:

- Custom skins are looked up using the manufacturer and name **that the loaded plugin itself
  reports** (the VST2 vendor string and effect name), in a folder named as above. If the folder
  name, the `plugin.json` values and the strings the plugin reports are not all the same, the
  plugin's `Plugin Skins` will not be found and the default UI is used.
- `version.xml` is looked up using the `plugin.json` manufacturer and name.

## `plugin.json`

A JSON object. Unknown keys are ignored.

| Key | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | yes | | The plugin's name, as shown in the plugin list. Must be a non-empty string. Should equal the effect name the plugin reports. |
| `file` | string | a library key is required, see [Choosing the library](#choosing-the-library) | | Path of the library, relative to the plugin folder, for when no platform-specific key applies. See below. |
| `file32` | string | | | Standalone MPC only. Path of the library for MPCs running a 32-bit OS, relative to the plugin folder. |
| `file64` | string | | | Standalone MPC only. Path of the library for MPCs running a 64-bit OS, relative to the plugin folder. |
| `macOS-arm64` | string | | | MPC desktop only. Path of the library (normally a `.vst` bundle) for MPC desktop running natively on Apple silicon. |
| `macOS-intel64` | string | | | MPC desktop only. Path of the library (normally a `.vst` bundle) for MPC desktop running on an Intel Mac, or under Rosetta. |
| `windows-intel64` | string | | | MPC desktop only. Path of the `.dll` for 64-bit MPC desktop on x64 Windows. |
| `windows-arm64` | string | | | MPC desktop only. Path of the `.dll` for an ARM64 build of MPC desktop on Windows. |
| `manufacturer` | string | no | `""` | Should equal the vendor string the plugin reports. |
| `version` | string | no | `""` | Informational. |
| `category` | string | no | `""` | Informational. |
| `uid` | number or string | no (strongly recommended) | derived from the library path | The plugin's VST2 unique ID. See below. |
| `isInstrument` | boolean | no | see `kind` | `true` for an instrument, `false` for an effect. Takes priority over `kind`. |
| `kind` | string | no | instrument | `"effect"` (case-insensitive) makes the plugin an effect. Any other value, including `"instrument"`, makes it an instrument. Only consulted if `isInstrument` is absent. |
| `numInputs` | number | no | `0` | Number of audio input channels. Negative values are treated as 0. |
| `numOutputs` | number | no | `2` | Number of audio output channels. Negative values are treated as 0. A plugin with 0 outputs is not listed. |

A plugin is an **instrument unless it says otherwise**.

### Choosing the library

Key names are case-sensitive. The two kinds of host read different keys, so one `plugin.json`
can describe libraries for standalone MPC and for each desktop platform at once.

**Standalone MPC** (ignores the `macOS-*` and `windows-*` keys entirely):

- If `file32` or `file64` is present, the host uses the one matching its own build and ignores
  `file`. If the matching key is missing, empty or not a string, the plugin is ignored on that
  device (it is taken to be unavailable for that architecture).
- Otherwise `file` is used.

**MPC desktop** (ignores `file32` and `file64` as libraries):

- If the key for the running build (`macOS-arm64`, `macOS-intel64`, `windows-intel64` or
  `windows-arm64`) is present, that is used. If its value is empty or not a string, the plugin is
  ignored.
- Otherwise, if **any** of `file32`, `file64` or the other desktop keys is present, the plugin is
  ignored on this computer: it is taken to have libraries only for other platforms, and `file` is
  not used.
- Otherwise `file` is used, unless its value ends in `.so` (case-insensitive), which is taken to
  be a standalone Linux library; then the plugin is ignored.

The key MPC desktop uses depends on the build of MPC that is running, not on the computer:

| MPC desktop running as | Key |
| --- | --- |
| macOS, Apple silicon (native) | `macOS-arm64` |
| macOS, Intel, or Apple silicon under Rosetta | `macOS-intel64` |
| Windows x64 | `windows-intel64` |
| Windows ARM64 build | `windows-arm64` |

On macOS, a universal `.vst` bundle can be named by both `macOS-arm64` and `macOS-intel64`.
A `plugin.json` with only `file` (not ending `.so`) is tried by every desktop platform and by
standalone MPC, so `file` on its own suits only a folder meant for one platform. Use the
platform keys for anything else.

Standalone MPCs run Linux on ARM, as 32-bit ARM or 64-bit ARM (AArch64) depending on the model;
the `file32`/`file64` library must match. See
[installing-plugins.md](installing-plugins.md#architecture) for the models.

An ARM64 build of MPC desktop for Windows is not currently distributed, so `windows-arm64` is
never used at present. Windows on ARM runs the x64 build, which uses `windows-intel64`.

For the ABI and library requirements of each architecture, see
[The binaries](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/plugin-folder-format.md#the-binaries)
in the MPC Plugin SDK. Its [building guide](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/building.md) covers toolchains and flags.

### `uid`

The `uid` must be the unique ID the plugin reports once loaded. The host uses it, together with
the format, to identify the plugin (for example to find the plugin again when a saved project
refers to it at a path that no longer exists). Accepted forms:

| Form | Example | Interpretation |
| --- | --- | --- |
| JSON number | `1097033570` | The low 32 bits are used. |
| Hex string | `"0x41635762"` | `0x` prefix (case-insensitive) followed by 1 to 8 hex digits. |
| Decimal string | `"1097033570"` | 1 to 10 digits; the low 32 bits are used. |
| Four-character code | `"AcWb"` | Exactly 4 characters; the first is the most significant byte (as the VST2 `CCONST` macro). Letters, digits, space and common ASCII punctuation are allowed; `"` and `\` are not. |

Strings are trimmed of surrounding whitespace first. A four-digit string such as `"1234"` is read
as a decimal number, not as a four-character code.

If `uid` is missing, or is in none of these forms, or evaluates to 0, the host substitutes an ID
derived from the full path of the library. That keeps plugins distinct but will not match the ID
the loaded plugin reports, so always provide a `uid`.

## When a folder is ignored

A plugin folder is silently skipped (there is no error message on the device) if any of these
is true:

- `plugin.json` is missing, is not valid JSON, or is not a JSON object.
- `name` is missing, not a string, or empty.
- No library path can be chosen (see [Choosing the library](#choosing-the-library)).
- The library file does not exist (on macOS desktop: is neither a file nor a folder whose name
  ends in `.vst`).
- The library path resolves to somewhere outside the plugin folder (for example `../lib.so`).
- The plugin folder, the library, or any folder between them is a symbolic link. Links are never
  followed.

Two entries with the same library path and the same `uid` are treated as the same plugin and
listed once.

## Example

```json
{
    "name": "Wobble",
    "manufacturer": "Acme",
    "version": "1.2.3",
    "category": "Synth",
    "uid": "AcWb",
    "kind": "instrument",
    "numInputs": 0,
    "numOutputs": 2,
    "file32": "VST/wobble-armv7.so",
    "file64": "VST/wobble-aarch64.so",
    "macOS-arm64": "VST/Wobble.vst",
    "macOS-intel64": "VST/Wobble.vst",
    "windows-intel64": "VST/Wobble.dll"
}
```

installed as `VST2 Plugins/Acme - VST - Wobble/plugin.json`. The same folder then works on
32-bit and 64-bit standalone MPCs, on MPC desktop on either kind of Mac (with a universal
bundle), and on MPC desktop for x64 Windows. See [../examples/](../examples/).
