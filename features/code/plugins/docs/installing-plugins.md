# Installing MPC plugins

- [Standalone MPC](#standalone-mpc)
- [MPC desktop (macOS / Windows)](#mpc-desktop-macos--windows)

## Standalone MPC

### Where to put plugins

Plugins go in a folder named exactly `VST2 Plugins` (case-sensitive, with the space) in the
**root** of a drive. Each plugin is a folder inside it; see [plugin-folder.md](plugin-folder.md).

| Location | Path | Notes |
| --- | --- | --- |
| Internal drive | `<internal drive>/VST2 Plugins/` | The drive the MPC shows as its internal storage. |
| Attached drive (USB, SD, added SATA/NVMe) | `<drive root>/VST2 Plugins/` | Scanned when the drive is connected; its plugins disappear from the list when the drive is removed. |
| System | A `VST2 Plugins` folder inside the MPC OS image | Read-only system location. Not a location for third-party installs; listed for completeness. |

```
<drive root>/
  VST2 Plugins/
    Acme - VST - Wobble/
      plugin.json
      VST/wobble.so
```

There is no installer step, registration or manifest outside the plugin's own folder: copying the
folder onto a drive is the whole install.

### Switching the feature on

Hosting MPC plugins is an opt-in beta "enhancement" and is **off by default**. On the MPC:

1. Open **Preferences** and go to the **Enhancements** tab.
2. Switch on **Enable Enhancements** (the master switch for all enhancements).
3. Switch on **External Plugin Support**.

Both switches must be on. The setting is remembered across restarts. While it is off, the host
does not look in any `VST2 Plugins` folder, lists no external plugins, and will not load one
(see [host-behaviour.md](host-behaviour.md#when-the-feature-is-switched-off)).

The preference's own description, as shown on the device:

> Allows third-party plugins to be loaded from the "VST2 Plugins" folder on the internal drive or
> an attached drive. These plugins must be created specifically to be compatible with MPC OS.
> These plugins are not tested or supported by inMusic. A faulty plugin can freeze or crash this
> product, use more processing power than it has available, or cause audio glitches. Save your
> work often.

### When the folders are scanned

- When External Plugin Support is switched on: the system folder and every connected drive.
- When a drive is connected while the feature is on.
- At startup, once the drives present at boot are mounted (if the feature is on).

A drive is only picked up if `VST2 Plugins` already exists on it when the drive is connected (or
when the feature is switched on). The folders are not watched for changes: after copying a plugin
onto a drive that is already connected, reconnect the drive, switch External Plugin Support off
and on again, or restart the MPC.

Scanning only reads each `plugin.json`; it never loads a plugin, so a broken plugin cannot stop
the MPC from starting or from listing other plugins.

### Finding the plugin on the MPC

Installed plugins appear in a group named **External Plugins**:

- instruments, in the list of instruments offered for a plugin track/program;
- effects, in the list of insert effects.

Which list a plugin appears in is decided by `isInstrument` / `kind` in its `plugin.json`.

### Drives mounted `noexec`

Removable drives are normally mounted so that code cannot be executed from them. When the user
loads a plugin whose library is on such a drive, the host remounts that drive with execution
allowed. This lasts until the drive is unmounted. Nothing needs to be done by the plugin or the
user.

MPC does not check a drive's filesystem, and the library does not need execute permission. Plugin
folders must not use symbolic links (see [plugin-folder.md](plugin-folder.md)).

### Architecture

Standalone MPCs are ARM Linux devices. Depending on the model the OS is 32-bit ARM or 64-bit ARM
(AArch64), and a plugin's library must match. One plugin folder can serve both by providing
`file32` and `file64` in `plugin.json`.

| OS | `plugin.json` key | Models |
| --- | --- | --- |
| 32-bit ARM | `file32` | MPC X, MPC X SE, MPC Live, MPC Live II, MPC One, MPC One+, MPC Key 61, the original MPC Key 37, and Force |
| 64-bit ARM (AArch64) | `file64` | MPC Live III, MPC XL, and the second-generation MPC One and MPC Key 37 |

The second-generation MPC One and MPC Key 37 show the same product name as the originals
but run the 64-bit OS. The MPC Plugin SDK's
[`docs/supported-devices.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/supported-devices.md)
lists the supported devices.

For build and toolchain requirements, see the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk).

## MPC desktop (macOS / Windows)

MPC desktop reads `VST2 Plugins` folders and `plugin.json` exactly as standalone MPC does, with
the differences below. It is supported from MPC desktop 3.10.2.

The plugin's binary must be a desktop VST2 plugin for the computer's OS and processor; the
Linux `.so` libraries used on standalone MPC cannot be loaded. One plugin folder can hold the
libraries for standalone MPC and for each desktop platform side by side; see
[plugin-folder.md](plugin-folder.md#choosing-the-library).

### Where to put plugins

Each location is a `VST2 Plugins` folder holding one folder per plugin, laid out as on
standalone ([plugin-folder.md](plugin-folder.md)).

| Platform | Location | Notes |
| --- | --- | --- |
| macOS | `~/Documents/MPC 3/VST2 Plugins/` | Per user. The easiest place for a user to drop a plugin by hand. Created by MPC at startup. |
| macOS | `~/Library/Application Support/Akai/MPC 3/VST2 Plugins/` | Per user. Created by MPC at startup. |
| macOS | `/Library/Application Support/Akai/MPC 3/VST2 Plugins/` | All users. Intended for installers. Not created by MPC. |
| Windows | `%USERPROFILE%\Documents\MPC 3\VST2 Plugins\` | Per user. The user's Documents folder, wherever Windows has it (it may be redirected, for example to OneDrive). Created by MPC at startup. |
| Windows | `C:\ProgramData\Akai\MPC 3\VST2 Plugins\` | All users (`%PROGRAMDATA%`). Created by MPC at startup. |
| Windows | `<MPC install folder>\VST2 Plugins\` | The install folder recorded by the MPC installer (if there is no record, the folder holding the MPC executable). Intended for MPC's own installer. Not created by MPC. |
| Both | `<drive root>/VST2 Plugins/` on a removable drive | See [Drives](#drives) below. |

All of these are read; a plugin may be in any of them. For a third-party installer, use one of
the per-user or all-users folders rather than the MPC install folder.

### Drives

As on standalone, a folder named `VST2 Plugins` in the root of a drive is read, but on desktop
**only on drives that the operating system reports as removable** (for example USB flash drives
and SD cards). The computer's own internal drives are never searched this way. On Windows,
network drives also count as removable here.

The same rules as on standalone apply: the `VST2 Plugins` folder must exist when the drive is
connected, and the drive's plugins are removed from the list when it is disconnected.

"Removable" is the operating system's own classification. On Windows it means a drive of type
removable, network (remote), CD-ROM or RAM disk; a drive Windows reports as a fixed disk is not
searched. On macOS it is whatever the system reports as removable media.

### No preference needed

There is no switch to turn the feature on in MPC desktop: the **Preferences > Enhancements >
External Plugin Support** opt-in exists only on standalone MPC. The `VST2 Plugins` folders are
always read.

The folders do **not** need to be added to the VST plugin folders in MPC desktop's Plugins
preferences. Plugins there are found by MPC desktop's normal plugin scan, which loads each
plugin; the `VST2 Plugins` folders are read separately, from `plugin.json`, without loading
anything.

### When the folders are scanned

- At startup.
- When a removable drive that has a `VST2 Plugins` folder is connected.
- When the user chooses **Tools > Rescan 'External' Plugins** from the menu.
- When the user runs **Scan New** or **Rescan All** in the Plugins preferences (this rescans the
  `VST2 Plugins` folders as well as running the normal plugin scan).

A rescan picks up plugins that were added, removed or whose `plugin.json` or library changed.
The folders are not otherwise watched for changes.

### Finding the plugin in MPC desktop

The plugins appear in the plugin lists (instruments, or insert effects, according to
`isInstrument` / `kind`) in their own group, **External Plugins**, listed after the **VST**
group of plugins found by the normal scan and before the VST3 and Audio Unit groups.

A plugin is counted as an "external plugin" if its library is anywhere inside a folder named
`VST2 Plugins`. Consequences:

- The same plugin can be listed twice: once under **VST** if a copy is also installed in a
  normal VST2 folder that MPC desktop scans, and once under **External Plugins** from its
  `VST2 Plugins` folder. They are separate entries, with separate library paths; a project
  refers to whichever was used.
- Two copies in different `VST2 Plugins` locations (for example `~/Documents/MPC 3/VST2 Plugins`
  and `~/Library/Application Support/Akai/MPC 3/VST2 Plugins`) are also listed twice, because
  their library paths differ. Only an entry with the same library path and `uid` is merged.
- A plugin found by the normal scan in a folder that is itself named `VST2 Plugins` (or is
  inside one) is shown under **External Plugins**, not **VST**, and is not kept in MPC desktop's
  saved scan results between runs. Do not point MPC desktop's VST scan folders at a
  `VST2 Plugins` folder.

### Skins and presets

`Plugin Skins` (and a `Presets` folder) inside the plugin's folder are found on desktop as on
standalone. On desktop the `VST2 Plugins` folders are searched after the `Synths` content
folders, so a skin for the same plugin in a `Synths` folder takes priority. See
[../../plugin-ui/docs/skin-locations.md](../../plugin-ui/docs/skin-locations.md) for the
full search order, and
[../../plugin-ui/docs/desktop-skins.md](../../plugin-ui/docs/desktop-skins.md) for how
skins are used on desktop.

### Signing on macOS

On macOS, a plugin's `.vst` bundle must be signed before MPC desktop can load it. MPC does not
sign plugins; the user (or the plugin's developer, before distributing it) must sign the bundle.

The [desktop build](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/building.md#desktop-vst2---target-desktop)
in the MPC Plugin SDK produces an ad-hoc signed bundle.
