# Examples

| Path | What it is |
| --- | --- |
| [desktop-vst3-instrument/](desktop-vst3-instrument/) | A minimal skin for a **desktop VST3 instrument**, "Wobble" by "Acme", laid out as it goes inside a `Synths` content folder. |

For complete skins (several pages, knobs, faders, images, overlays) see the worked example and
the generator in the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). The examples here show
only what the SDK does not: where a skin goes for plugins other than external VST2.

## desktop-vst3-instrument

```
Instruments/
  Acme - VST3 - Wobble/
    version.xml
    Plugin Skins/
      TUI.json
      Q-Links.json
```

- `TUI.json`: one page, `MAIN`, with sliders for parameters 0 to 3 in the left column.
- `Q-Links.json`: the left column of Q-Links (13, 9, 5, 1, top to bottom) controls parameters
  0 to 3; Program-mode Q-Links 1 to 4 control parameters 0 to 3; all other knobs unassigned.
- `version.xml`: declares `uiversion` 0.1.0.0.

To try it, rename `Acme` and `Wobble` to the vendor and plugin name your VST3 reports (see
[../docs/skin-locations.md](../docs/skin-locations.md#the-folder-name)), then copy the
`Instruments` folder into the recommended `Synths` folder for your platform (see
[../docs/skin-locations.md](../docs/skin-locations.md#mpc-desktop)), creating `Synths` if it does
not exist, and restart MPC. For an effect plugin use
`Insert Effects` instead of `Instruments`.

What to expect on MPC desktop:

- The Program Edit view shows the `MAIN` page drawn at 0.57 scale (there is no
  `GUI-ProgramEdit.json`, so the `TUI.json` is used).
- With an MPC connected as a controller, its Q-Links follow `Q-Links.json`.
- The plugin window still shows the plugin's own VST3 editor; skins are used there only for
  plugins without an editor.

To use the same skin for the plugin's VST2 and Audio Unit builds as well, name the folder
`Acme - VST - Wobble` instead: VST3 and Audio Unit plugins fall back to the `VST` folder.

The JSON files were checked with the MPC Plugin SDK's `tools/validate.py` (skin checks only).
