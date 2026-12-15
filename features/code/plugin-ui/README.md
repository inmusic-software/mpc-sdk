# Plugin Skins

✅ Standalone · ✅ Desktop · ↗️ Validator (MPC Plugin SDK) · ↗️ Agent skill (MPC Plugin SDK)

A plugin skin is a set of declarative JSON files that tell MPC how to present a plugin: the
pages and controls on the MPC touchscreen (`TUI.json`), which parameter each Q-Link knob
controls (`Q-Links.json`) and, on MPC desktop, the plugin's Program Edit panel and window
(`GUI-ProgramEdit.json`, `GUI-Popout.json`, `GUI.json`). They live in a folder named
`Plugin Skins` that MPC finds by the plugin's manufacturer, format and name. A plugin with no
skin still works, with a default page of 16 sliders per 16 parameters.

**The skin file format is specified in the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk)**, in [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md),
with a tutorial in [`docs/ui-guide.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-guide.md), the plugin folder
layout in [`docs/plugin-folder-format.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/plugin-folder-format.md) and a JSON schema in
[`schemas/ui.schema.json`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/schemas/ui.schema.json). That SDK
is written for third-party VST2 plugins on standalone MPC. This folder does not repeat it; it
covers what MPC does around the format, for every kind of plugin MPC hosts:

- where MPC looks for a plugin's skins on desktop and standalone, and in what order;
- every skin file name MPC looks for, and the hardware-variant names;
- the desktop-only window skins;
- the default skins and the legacy XML layouts;
- where MPC's behaviour differs from the Plugin SDK's description.

## Who needs this

- Developers of **external VST2 plugins for standalone MPC** (MPC Plugin SDK users): the SDK is
  enough for a basic skin; read [docs/hardware-variants.md](docs/hardware-variants.md) and
  [docs/notes-on-the-plugin-sdk-reference.md](docs/notes-on-the-plugin-sdk-reference.md) before
  shipping variants.
- Developers of **desktop VST2, VST3 or Audio Unit plugins** who want their plugin to work well
  with MPC hardware connected to MPC desktop: Q-Link mapping, page names and a Program Edit
  panel.
- Anyone writing an **installer** that places skins for a plugin.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes (touchscreen and Q-Links; external VST2 plugins only for third parties) | 3.10.1 or later (external VST2 plugins) |
| MPC desktop (macOS / Windows) | ✅ Yes (Q-Links, page names, Program Edit panel, plugin window for plugins without an editor) | 3.10.2 or later (external VST2 plugins) |
| MPC Sample | ❌ No (it does not use skins) | |

Third-party skins apply to external plugins, which MPC loads from 3.10.1 on standalone and
3.10.2 on desktop (see [../plugins/README.md](../plugins/README.md)).

## Quick start

For a desktop VST3 instrument "Wobble" whose vendor string is "Acme", on macOS:

1. Write `TUI.json` and `Q-Links.json` as described in the MPC Plugin SDK's
   `docs/ui-reference.md` (or start from [examples/](examples/)).
2. Put them in `Instruments/Acme - VST3 - Wobble/Plugin Skins/` inside one of MPC's `Synths`
   folders (effects use `Insert Effects` instead of `Instruments`). The recommended path for macOS
   and Windows is under [content locations](docs/skin-locations.md#mpc-desktop).
3. Restart MPC and load the plugin as a plugin program. The Program Edit view shows the skin's
   pages (scaled), and the Q-Links of a connected MPC follow `Q-Links.json`.

For an external VST2 plugin on standalone MPC, the skin goes inside the plugin's own folder:
`<drive>/VST2 Plugins/<Manufacturer> - VST - <Name>/Plugin Skins/`.

## Contents

| Path | What it is |
| --- | --- |
| [docs/skin-locations.md](docs/skin-locations.md) | How the folder name is built, every location searched on desktop and standalone, the VST3/AU fallback to the VST folder, precedence, caching |
| [docs/skin-files.md](docs/skin-files.md) | Every file name MPC looks for, what each is for, and the full resolution order including fallbacks |
| [docs/hardware-variants.md](docs/hardware-variants.md) | `<base> - <suffix>.json` variants: product names, product families, Q-Link layouts, search order |
| [docs/browser-images.md](docs/browser-images.md) | An instrument's Sounds mode tile and Track Edit icon: file names, sizes, how MPC draws them |
| [docs/desktop-skins.md](docs/desktop-skins.md) | `GUI-ProgramEdit.json`, `GUI-Popout.json`, `GUI.json`: when MPC desktop uses them and how it draws them |
| [docs/default-skins.md](docs/default-skins.md) | What MPC shows when a plugin supplies no skin, or only part of one |
| [docs/legacy-xml-layouts.md](docs/legacy-xml-layouts.md) | The deprecated `PluginLayouts/Layout-*.xml` fallback on desktop |
| [docs/notes-on-the-plugin-sdk-reference.md](docs/notes-on-the-plugin-sdk-reference.md) | Where MPC's behaviour differs from the MPC Plugin SDK's skin reference |
| [examples/](examples/) | A minimal skin placed for a desktop VST3 instrument |

There is no AI-agent skill in this folder: authoring skins is covered by the MPC Plugin SDK's
`mpc-plugin-ui` skill, and placing them is a lookup in
[docs/skin-locations.md](docs/skin-locations.md).

## Next steps

- Write the skin from the MPC Plugin SDK's [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md).
- Place it using [skin-locations.md](docs/skin-locations.md).
- Pick fonts and colours from [ui-assets](../../formats/ui-assets/README.md); install the plugin itself with [plugins](../plugins/README.md).
