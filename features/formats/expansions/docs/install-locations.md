# Install locations and discovery

MPC keeps a list of **expansions locations**. Each location is a directory whose immediate sub-folders are
expansions:

```
<expansions location>/
├── com.example.mypack/Expansion.xml
├── com.example.otherpack/Expansion.xml
└── ...
```

## Discovery rules

For every expansions location MPC looks at the **immediate sub-directories only** (no recursion):

1. If the sub-directory contains `Expansion.xml`, the manifest is parsed.
   - Parsed successfully: the expansion is listed.
   - Not parseable / wrong root element: the sub-directory is skipped.
2. If there is no `Expansion.xml`, the sub-directory is listed anyway, with metadata invented from the
   folder name (see [folder-layout.md](folder-layout.md#folders-without-expansionxml)).

Files directly inside a location are not expansions (a `.xpn` lying in the folder is not unpacked).
An expansion nested one level too deep (`Expansions/Vendor/Pack/Expansion.xml`) is not found as `Pack`;
instead `Vendor` is listed as an anonymous expansion.

Other facts:

- Scanning runs in the background at start-up; the browser shows a "Looking for Expansions" message
  on standalone while it runs.
- Locations are scanned when MPC starts and when a location is added. There is no file watching inside a
  location: adding or removing an expansion folder in a location that is already known takes effect at the
  next start (desktop: or after **Rebuild Media Browser Database**).
- Listing order is by `<priority>`, then title. It does not depend on location.
- The same expansion present in two locations is listed twice.

## MPC standalone

| Location | Path | Notes |
| --- | --- | --- |
| Attached drive | `<drive root>/Expansions/` | Any removable or user storage MPC mounts, such as an SD card or USB drive |
| Internal storage | an `Expansions` folder on the unit's internal content storage | Holds the factory expansions |

Drive behaviour:

- When a drive is mounted (at boot, or hot-plugged) MPC checks for a directory named `Expansions` at its
  root. If present it becomes a location and is scanned immediately.
- When the drive is ejected or pulled, its expansions disappear from the list.
- The folder is only looked for at mount time. If you create `Expansions` on a drive that is already
  mounted, eject and re-insert it (or restart).
- The name is `Expansions`. Use exactly that capitalisation; drives may be formatted with case-sensitive
  filesystems.

Standalone does **not** install `.xpn` files. To use a `.xpn` on standalone, unpack it (it is a zip) into
`<drive>/Expansions/<folder>/`, or install it on MPC desktop and use the desktop's expansion export to
copy it to the drive.

The internal `Expansions` folder is scanned like a drive's: each sub-folder is an expansion, so a pack
copied there is listed. It is on the unit's separate content storage where it has one (an NVMe drive or
a content partition), otherwise on the internal storage. Units with an NVMe drive also scan an
`Expansions` folder in the MPC documents folder.

MPC treats every pack in the internal `Expansions` folder as factory content: it sorts with Akai's packs
and, without an `Expansion.xml`, is labelled as made by Akai Professional. Put your own packs in
`<drive>/Expansions/` instead.

> **TODO:** how the internal `Expansions` folder appears to the user on each model, in the Browser and
> over USB or network file transfer.

## MPC desktop

MPC 3 scans four locations. The first two are the current ones; the "MPC 2" pair is still scanned so that
expansions installed for the previous generation keep appearing.

### macOS

| Location | Path |
| --- | --- |
| User (install here) | `~/Library/Application Support/Akai/MPC 3/Expansions/` |
| User, MPC 2 | `~/Library/Application Support/Akai/MPC/Expansions/` |
| Factory | `/Library/Application Support/Akai/MPC 3/Expansions/` |
| Factory, MPC 2 | `/Library/Application Support/Akai/MPC/Expansions/` |

### Windows

| Location | Path |
| --- | --- |
| User (install here) and factory | `C:\ProgramData\Akai\MPC 3\Expansions\` |
| User and factory, MPC 2 | `C:\ProgramData\Akai\MPC\Expansions\` |

On Windows the user and factory locations are the same directory.

### How the two kinds differ

| | User location | Factory location |
| --- | --- | --- |
| What is scanned | sub-folders, each a self-contained expansion as described in this SDK | `*.xml` files lying directly in the directory |
| Where the content is | in the expansion folder | in a separate content directory named by the manifest's `<directory>` |
| Who writes it | the user, MPC's `.xpn` installer, third parties | Akai installers |
| Can be uninstalled from MPC | yes | no |

Third parties should only ever create **sub-folders**. Do not add loose `.xml` files to these directories.

### Attached drives on desktop

MPC desktop applies the same `<drive root>/Expansions/` rule to the drives it tracks, which is how a drive
prepared for a standalone unit can be browsed from the desktop application.

On macOS MPC desktop tracks every volume listed in `/Volumes`; on Windows, every drive letter, fixed or
removable. The list is updated as volumes are mounted and unmounted, and a volume's expansions disappear
when it goes away.

### Ways to install on desktop

| Method | Result |
| --- | --- |
| Drag a `.xpn` onto the MPC window, or open it from MPC's file browser | Unpacked to `<user location>/<identifier>/`; list refreshes immediately. See [xpn-package.md](xpn-package.md) |
| Copy an expansion folder into the user location by hand | Appears after restarting MPC |

### Managing installed expansions on desktop

The **Expansion Manager** (in the MPC menu) lists every expansion and lets the user:

- enable or disable an expansion (disabled ones are hidden from the browsers; the setting is stored by
  expansion identifier),
- uninstall an expansion in a user location - this deletes the expansion folder and everything in it,
- export expansions to a drive for standalone use.

### Export to a drive

Export copies the whole expansion folder to `<drive>/Expansions/<title>/`, creating `Expansions` if needed.

| Condition | Result |
| --- | --- |
| `<drive>/Expansions/<title>` already exists | That expansion is not exported ("already exists on this drive") |
| Not enough free space for the folder's total file size | Not exported |
| Cancelled or a copy fails | The partial copy is deleted |

Because the destination folder is named after the **title**, give each of your expansions a distinct title
that is a legal folder name on FAT/exFAT.
