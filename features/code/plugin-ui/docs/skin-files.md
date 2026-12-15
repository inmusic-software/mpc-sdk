# Skin files and how each is resolved

Everything below lives in the plugin's `Plugin Skins/` folder, found as described in
[skin-locations.md](skin-locations.md). The formats of `TUI.json` and `Q-Links.json` (and of the
`GUI*.json` files, which use the same schema as `TUI.json`) are specified in the MPC Plugin SDK's
[`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md).

## The files

| File (base name) | Used on | What it is for |
| --- | --- | --- |
| `TUI.json` | Standalone and desktop | The touchscreen pages: tabs on the function keys, and the controls on each tab. On desktop it is always loaded too, because it supplies the tab names, and it is the fallback for the desktop windows below. |
| `Q-Links.json` | Standalone and desktop | Which parameter each Q-Link knob controls on each tab, and the Program-mode Q-Link assignments. On desktop it is used with an attached MPC or controller and for the program's Q-Link assignments. |
| `GUI-ProgramEdit.json`, else `GUI.json` | Desktop only | The plugin panel in the desktop Program Edit view. See [desktop-skins.md](desktop-skins.md). |
| `GUI-Popout.json`, else `GUI.json` | Desktop only | The plugin window, used only when the plugin has no editor of its own. See [desktop-skins.md](desktop-skins.md). |
| `browser_images/soundsmode.png` or `.jpg` | Standalone, and desktop on a connected MPC's screen | An instrument's tile in the Plugins view of Sounds mode, 270 × 110. PNG is tried first. See [browser-images.md](browser-images.md). |
| `browser_images/trackedit.png` or `.jpg` | Standalone, and desktop on a connected MPC's screen | An instrument's icon on the TRACK EDIT button of the Main mode panel, 64 × 64. PNG is tried first. If absent, a generic plugin icon is shown. See [browser-images.md](browser-images.md). |
| any image | | Images referenced by a skin JSON file, by a path relative to that JSON file. |

Standalone MPC never reads the `GUI*.json` files.

`version.xml` is not in `Plugin Skins/`; it sits beside it, in the plugin's own folder
(`<folder name>/version.xml`). Its format and the `uiversion` rule are in the MPC Plugin SDK.

## Search order for one file

For each skin file type MPC builds a list of candidate file names from the base name(s) and the
hardware-variant suffixes, then tries each in turn. The order is:

```
for each suffix in [ " - <ProductName>", " - <SimpleName>", " - <Q-Link layout>", "" ]:
    for each base name of this type, in order:
        try  "<base name><suffix>.json"
```

| Type | Base names, in order |
| --- | --- |
| Touchscreen | `TUI` |
| Q-Links | `Q-Links` |
| Desktop Program Edit panel | `GUI-ProgramEdit`, `GUI` |
| Desktop plugin window | `GUI-Popout`, `GUI` |

The suffix loop is the outer one, so a more specific `GUI - <ProductName>.json` beats a plain
`GUI-ProgramEdit.json`. The suffix values for each product, and the case where no hardware is
attached, are in [hardware-variants.md](hardware-variants.md).

## What happens when no candidate exists in the plugin's folder

Each file type is resolved on its own: a plugin can supply `Q-Links.json` and rely on the
default `TUI.json`, or the other way round. If none of the candidate names exists in the
plugin's `Plugin Skins/` folder (or there is no such folder), MPC continues:

| Step | `TUI` | `Q-Links` | `GUI-ProgramEdit` / `GUI-Popout` |
| --- | --- | --- | --- |
| 1. Plugin's `Plugin Skins/`, candidates in the order above | yes | yes | yes |
| 2. Legacy XML layout (see [legacy-xml-layouts.md](legacy-xml-layouts.md)) | | | yes |
| 3. The plugin's own `TUI` file (same candidate order), drawn at 0.57 scale | | | yes (desktop) |
| 4. MPC's built-in default skin, same candidate order (see [default-skins.md](default-skins.md)) | yes | yes | yes, but the defaults contain no `GUI*` files, so this finds nothing |
| 5. Nothing found | does not happen (a default always exists) | does not happen | Program Edit shows MPC's built-in plugin panel; the plugin window shows MPC's generic parameter editor (it would have shown the plugin's own editor, had there been one, before looking for a skin at all) |

A file that is found but fails to parse is **not** skipped in favour of the next candidate; the
failure behaviour for `TUI.json` and `Q-Links.json` is described in the MPC Plugin SDK's
`docs/ui-reference.md`, with the correction noted in
[notes-on-the-plugin-sdk-reference.md](notes-on-the-plugin-sdk-reference.md).
