# MPC plugins

⚠️ Standalone (beta enhancement, from 3.10.1) · ✅ Desktop (from 3.10.2) · ❌ Validator · ❌ Agent skill

An MPC plugin is a third-party instrument or effect, in VST2 format, built specifically to run
inside MPC. Once installed, it appears alongside the built-in instruments and insert effects and
can be played, automated, controlled from the Q-Links and saved with projects.

MPC plugins are built with a separate SDK, the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk).

This folder does not re-document that SDK. It covers the **host side**: what MPC expects to find
on disk, where, and how it treats a plugin once it is loaded. It is for plugin developers and
for anyone packaging a plugin for installation.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.10.1 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.10.2 or later |

> [!IMPORTANT]
> On standalone MPC the feature is an opt-in beta "enhancement", off by default, and plugins are
> not tested or supported by inMusic. Standalone MPCs run Linux on ARM, so a plugin must be built
> for that platform; an existing desktop VST2 binary will not load there.

MPC desktop reads the same plugin folders and `plugin.json`, with no preference to switch on.
There the plugin's binary is a normal desktop VST2 (a `.vst` bundle on macOS, a `.dll` on
Windows), named in `plugin.json` by platform-specific keys, so one plugin folder can carry the
standalone and desktop binaries together. See
[docs/installing-plugins.md](docs/installing-plugins.md#mpc-desktop-macos--windows).

## Quick start (standalone)

1. Build the plugin's VST2 library for the MPC's architecture with the MPC Plugin SDK.
2. Create a folder named `<manufacturer> - VST - <name>` containing the library and a
   `plugin.json`:

   ```json
   {
       "name": "Wobble",
       "manufacturer": "Acme",
       "uid": "AcWb",
       "kind": "instrument",
       "numInputs": 0,
       "numOutputs": 2,
       "file": "VST/wobble.so"
   }
   ```

   `name`, `manufacturer` and `uid` must match what the plugin itself reports.
3. Copy the folder into a folder named `VST2 Plugins` in the root of a drive:
   `<drive>/VST2 Plugins/Acme - VST - Wobble/`. See
   [where to put plugins](docs/installing-plugins.md#where-to-put-plugins) for every location.
4. On the MPC, open **Preferences > Enhancements** and switch on **Enable Enhancements** and
   **External Plugin Support**.
5. Connect the drive. The plugin appears in the **External Plugins** group of the instrument list
   (or the insert effect list, for an effect).

With no further work the plugin gets a generic touchscreen UI of its parameters, 16 per page,
mapped to the Q-Links. A custom UI can be added with a `Plugin Skins` folder.

## Quick start (desktop)

1. Build the plugin as a desktop VST2: a `.vst` bundle for macOS, a 64-bit `.dll` for Windows.
   On macOS the bundle must be signed; see
   [signing on macOS](docs/installing-plugins.md#signing-on-macos).
2. Put it in a folder named `<manufacturer> - VST - <name>` with a `plugin.json` that names it
   with the key for each platform you ship (`macOS-arm64`, `macOS-intel64`, `windows-intel64`):

   ```json
   {
       "name": "Wobble",
       "manufacturer": "Acme",
       "uid": "AcWb",
       "kind": "instrument",
       "numInputs": 0,
       "numOutputs": 2,
       "macOS-arm64": "VST/Wobble.vst",
       "macOS-intel64": "VST/Wobble.vst",
       "windows-intel64": "VST/Wobble.dll"
   }
   ```

3. Copy the folder into the `VST2 Plugins` folder in your `MPC 3` Documents folder; see
   [where to put plugins](docs/installing-plugins.md#where-to-put-plugins-1) for every desktop
   location.
4. Start MPC (or choose **Tools > Rescan 'External' Plugins**). The plugin appears in the
   **External Plugins** group of the instrument or insert effect list.

## Contents

| Path | What it is |
| --- | --- |
| [docs/plugin-folder.md](docs/plugin-folder.md) | The plugin folder layout and the `plugin.json` descriptor: every field, defaults, and when a folder is ignored |
| [docs/installing-plugins.md](docs/installing-plugins.md) | Install locations, how to switch the feature on, when folders are scanned |
| [docs/host-behaviour.md](docs/host-behaviour.md) | Discovery, trust and validation, loading, audio and MIDI I/O, parameters, UI (default and custom skins), state and presets, limits |
| [examples/](examples/) | Example `plugin.json` files |

## Next steps

- Build the plugin with the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk).
- Read [plugin-folder.md](docs/plugin-folder.md) for every `plugin.json` field.
- Give it a custom touch-screen UI and Q-Link map: [plugin-ui](../plugin-ui/README.md).
