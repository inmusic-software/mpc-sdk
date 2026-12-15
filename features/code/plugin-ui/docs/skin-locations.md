# Where MPC looks for a plugin's skins

MPC finds a plugin's skin files by building a folder name from the plugin's manufacturer,
format and name, then probing a fixed set of content locations for
`<that folder>/Plugin Skins/`. The same lookup is used for every kind of plugin MPC hosts:
external VST2 plugins on standalone MPC, and VST2, VST3 and Audio Unit plugins on MPC desktop.

The first `Plugin Skins` folder found is **the** skin folder for that plugin. Files are never
merged from two locations: if the folder found lacks a file, MPC goes straight to its built-in
default for that file (see [skin-files.md](skin-files.md)), it does not keep searching other
locations.

## The folder name

```
<manufacturer> - <format> - <name>
```

If the manufacturer is empty the name is `<format> - <name>`.

The result is then made into a legal file name:

- these characters are removed: `" # @ , ; : < > * ^ | ? \ /`
- other characters, including spaces and non-ASCII UTF-8, are kept;
- a result longer than 128 characters is truncated to 128 (if the last `.` is within the last
  12 characters, the text from that dot onward is kept and the part before it is shortened).

The three parts come from the plugin as MPC knows it:

| Plugin | `<format>` | `<manufacturer>` | `<name>` |
| --- | --- | --- | --- |
| External VST2 on standalone MPC (folder with `plugin.json`) | `VST` | `manufacturer` from `plugin.json`, which must equal the vendor string the binary reports | `name` from `plugin.json`, which must equal the effect name the binary reports. See [../../plugins/docs/plugin-folder.md](../../plugins/docs/plugin-folder.md). |
| VST2 on desktop | `VST` | The plugin's vendor string (VST2 `effGetVendorString`) | The plugin's effect name (VST2 `effGetEffectName`); if that is empty, the plugin's own name |
| VST3 on desktop | `VST3` | The vendor in the plugin factory's info (or, if that is empty, the vendor in the class info) | The name of the plugin's audio-processor class |
| Audio Unit on macOS desktop | `AudioUnit` | The part of the Audio Unit's component name before the first `:` | The part after the first `:` (the whole name if there is no `:`) |

Examples:

| Plugin | Folder name |
| --- | --- |
| VST2 effect "Wobble" by "Acme" | `Acme - VST - Wobble` |
| VST3 instrument "Wobble" by "Acme" | `Acme - VST3 - Wobble` |
| Audio Unit named `Acme: Wobble` | `Acme - AudioUnit - Wobble` |
| VST3 "Bass: Deluxe" by "Acme, Inc." | `Acme Inc. - VST3 - Bass Deluxe` |

### VST3 and Audio Unit fall back to the VST folder

If no `Plugin Skins` folder is found for a plugin whose format is `VST3` or `AudioUnit`, the
whole search is repeated with the format replaced by `VST`. A single
`Acme - VST - Wobble/Plugin Skins/` folder therefore serves the VST2, VST3 and Audio Unit
builds of the same plugin, provided all three report the same manufacturer and name. A
format-specific folder, if one exists in any location, wins over the `VST` folder.

The fallback applies to skins only. `version.xml` (the `uiversion` check described in the MPC
Plugin SDK) is read from the folder found for the plugin's own format; a VST3 or Audio Unit
plugin that relies on the `VST` skin folder has its `version.xml` ignored.

## The probes within one location

For each content location `<L>`, three paths are tried, in this order:

1. `<L>/<type folder>/<folder name>/Plugin Skins/`
2. `<L>/<folder name>/Plugin Skins/`
3. `<L>/<name>/Plugin Skins/` (the bare plugin name, unmodified)

`<type folder>` is `Instruments` for an instrument plugin and `Insert Effects` for an effect.
Only the folder matching the plugin's type is tried.

The first of these that exists as a directory is used. All three probes are made in one location
before the next location is tried.

Use form 1 in a `Synths` folder (it matches how MPC's own content is laid out) and form 2 in a
`VST2 Plugins` folder (where the plugin folder sits directly under `VST2 Plugins`). Avoid form 3:
it does not include the manufacturer or format, so it can match an unrelated plugin with the
same name.

## Content locations

### MPC desktop

All locations below are `Synths` folders. Only those that exist when MPC starts are searched.

| Platform | Location | Notes |
| --- | --- | --- |
| macOS | `/Library/Application Support/Akai/MPC 3/Synths/` | System-wide. MPC's installer writes its own content here. |
| macOS | `~/Library/Application Support/Akai/MPC 3/Synths/` | Per user. |
| macOS | `~/Documents/MPC 3/Synths/` | Per user. |
| macOS | `/Library/Application Support/Akai/MPC/Synths/` | Legacy (MPC 2) system location. |
| macOS | `~/Library/Application Support/Akai/MPC/Synths/` | Legacy (MPC 2) user location. |
| Windows | `<MPC install folder>\Synths\` | The install folder is the one recorded by the MPC installer (the installer's default is `C:\Program Files\Akai Pro\MPC 3`). |
| Windows | `C:\ProgramData\Akai\MPC 3\Synths\` | All users (`%PROGRAMDATA%`). |
| Windows | `%USERPROFILE%\Documents\MPC 3\Synths\` | Per user. |
| Windows | `<MPC 2 install folder>\Synths\` | Legacy (MPC 2) system location, from the MPC 2 installer's record; when MPC 2 is not installed this is the same folder as the first Windows row. |
| Windows | `C:\ProgramData\Akai\MPC\Synths\` | Legacy (MPC 2) location. |

In addition, every `VST2 Plugins` folder that MPC watches for external VST2 plugins is searched,
after all the `Synths` folders. See
[../../plugins/docs/installing-plugins.md](../../plugins/docs/installing-plugins.md).

**Recommended for a third-party desktop plugin:**
`~/Library/Application Support/Akai/MPC 3/Synths/<Instruments|Insert Effects>/<folder name>/Plugin Skins/`
on macOS, and
`C:\ProgramData\Akai\MPC 3\Synths\<Instruments|Insert Effects>\<folder name>\Plugin Skins\`
on Windows. A plugin installer can write these without touching MPC's own install.

### Standalone MPC

| Location | Notes |
| --- | --- |
| `<drive root>/VST2 Plugins/` | Every `VST2 Plugins` folder that MPC is watching (internal drive and attached drives). This is where an external VST2 plugin's own folder, and therefore its `Plugin Skins`, normally is. Searched while the drive is connected. |
| `<drive root>/Synths/` | On each attached drive that has a `Synths` folder at its root when it is connected. Searched until the drive is removed. |
| `MPC Documents/Synths/` on the internal user storage (`Force Documents/Synths/` on Force) | Searched if it exists when MPC starts. |
| Built-in content locations in the MPC OS image | Read-only; hold MPC's own instruments. |

The internal user drive counts as a drive for both rules: a `Synths` folder at its root is
searched, as is its `VST2 Plugins` folder.

## Precedence when several exist

1. The `Synths`-style locations (everything except `VST2 Plugins` folders), in ascending order
   of their full path. The comparison is case-insensitive on macOS and Windows and
   case-sensitive on standalone MPC.
2. The `VST2 Plugins` folders, in the same order.
3. A read-only `Plugin Skins` folder inside MPC's own installed data, used only for skins MPC
   ships for some plugins.
4. For `VST3` and `AudioUnit` plugins only: steps 1 to 3 again with the format `VST`.

Within each location the three probes above are made in order. The first hit wins.

On a typical macOS install the path order of the `Synths` folders is: `/Library/.../MPC 3/Synths`,
`/Library/.../MPC/Synths`, `~/Documents/MPC 3/Synths`, `~/Library/.../MPC 3/Synths`,
`~/Library/.../MPC/Synths`. The path order is a side effect, not a designed priority: ship
exactly one copy of a plugin's skins. In particular, on standalone MPC a stale copy in
`<drive>/Synths/` beats the copy inside the plugin's folder in `VST2 Plugins/`.

## When changes are picked up

- Which folder holds a plugin's skins is remembered once found, until the location it was in is
  removed (for example the drive is ejected).
- Whether each candidate skin file exists is remembered and only re-checked when the list of
  connected drives changes.
- The skin is reloaded when the attached hardware changes (so that the right hardware variant
  is used).

After adding, renaming or removing skin files, restart MPC (or, on standalone, eject and
reconnect the drive that holds them) before judging the result.
