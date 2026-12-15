# Skins on MPC desktop

MPC desktop (macOS and Windows) reads the same `Plugin Skins/` folder as standalone MPC, from
the locations in [skin-locations.md](skin-locations.md), and adds two window types of its own.
Standalone MPC ignores everything on this page except `TUI.json` and `Q-Links.json`.

## What each file does on desktop

| File | Desktop use |
| --- | --- |
| `TUI.json` | Always loaded: it supplies the tab (page) names used with the Q-Links. Also the fallback for both windows below. |
| `Q-Links.json` | Q-Link assignments for an attached MPC or controller, and the program's Program-mode Q-Link assignments. |
| `GUI-ProgramEdit.json`, else `GUI.json` | The plugin panel shown in the Program Edit view for a plugin program. |
| `GUI-Popout.json`, else `GUI.json` | The plugin window. |

All of these may have hardware variants ([hardware-variants.md](hardware-variants.md)); on
desktop the variant follows the connected MPC (Force is not used as a controller), and with none
connected only the plain names are used.

## The plugin window

When MPC opens a plugin's window it chooses, in order:

1. the plugin's own editor (VST/VST3/AU UI), if the plugin has one;
2. otherwise a skin, if one resolves for the plugin window (`GUI-Popout`, `GUI`, a legacy XML
   layout, or the plugin's `TUI` scaled to 0.57);
3. otherwise MPC's generic parameter editor.

So `GUI-Popout.json` only matters for a plugin without an editor of its own, such as an external
VST2 plugin built with the MPC Plugin SDK. A desktop plugin that has its own editor never shows
its skin in the plugin window, whatever files it ships.

## The Program Edit panel

For a plugin program, the Program Edit view shows the skin that resolves for the Program Edit
panel (`GUI-ProgramEdit`, `GUI`, a legacy XML layout, or the plugin's `TUI` scaled to 0.57). If
none resolves (there is no default `GUI` skin), MPC shows its built-in plugin panel instead.

## How a GUI skin is drawn

The `GUI*.json` files use the same schema as `TUI.json` (MPC Plugin SDK, `docs/ui-reference.md`),
but MPC desktop lays the tabs out differently from the touchscreen:

- **All tabs are shown at once, side by side**, left to right in tab order (by `fnKeyIndex`,
  then `fnKeySubIndex`; sub-tabs are shown too), in a strip that scrolls when the panel or window is smaller than the strip. There
  are no function-key pages.
- Each tab's size is its `initialSize`, multiplied by its `scale` (tab version 3) and by any
  overall scale (0.57 when a `TUI` file is used as the fallback; the window may apply its own
  zoom on top). Version 1 tabs are always `1280 × 628` before scaling.
- The strip is as wide as the sum of the tab widths and as tall as the tallest tab.
- The plugin window opens as wide as the **first** tab and as tall as the strip (plus a
  scrollbar when one is needed).

A `TUI.json` used as the fallback (1280 × 628 per tab, scale 0.57) therefore becomes a strip of
tabs about 730 × 358 each.

For reference, MPC's own factory skins typically use:

- for `GUI.json` (Program Edit): several tabs of different widths, each 359 pixels high, at
  scale 1.0;
- for `GUI-Popout.json`: a single tab with `initialSize` `0 0 2030 1300` at scale 0.5.

The user can make the plugin window narrower than the strip, down to 100 pixels, but never wider
than the strip or taller than the strip plus its scrollbar. The window is also limited to the
screen's usable area less a 16-pixel margin on each side.

The overlay actions used on the touchscreen (`Show Overlay` with a knob overlay, `Focus Lost`) are
not supported in the desktop windows: only the `menu overlay` is shown, as a pop-up menu.

## Practical advice

- To give a desktop plugin a sensible Program Edit panel with no extra work, ship `TUI.json`;
  desktop draws it at 0.57 scale.
- Ship `GUI-ProgramEdit.json` (or `GUI.json`) only if the scaled touchscreen layout does not
  work in the Program Edit panel.
- Ship `GUI-Popout.json` only for a plugin that has no editor of its own.
