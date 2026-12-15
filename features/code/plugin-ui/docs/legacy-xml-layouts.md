# Legacy XML layouts (`PluginLayouts/Layout-*.xml`)

> [!WARNING]
> **Deprecated.** This format is deprecated. Use JSON skins for all new work. It is documented
> here only so that an existing file can be recognised.

Before the JSON skin format, MPC desktop described plugin edit panels with XML files. Current
MPC desktop still reads them, as a fallback for the two desktop windows only.

## Where and when it is used

| | |
| --- | --- |
| Platforms | MPC desktop only. Standalone MPC never reads these files. |
| File types | Only for the Program Edit panel and the plugin window (the `GUI-ProgramEdit` and `GUI-Popout` lookups). Never for the touchscreen or the Q-Links. |
| Folder | `PluginLayouts/` inside MPC's installed data folder: `/Library/Application Support/Akai/MPC 3/PluginLayouts/` on macOS, `<MPC install folder>\PluginLayouts\` on Windows. Not inside the plugin's `Plugin Skins/`. |
| File names, in order | `Layout-<folder name>.xml`, where `<folder name>` is `<manufacturer> - <format> - <name>` built as in [skin-locations.md](skin-locations.md); then `Layout-<plugin name>.xml`. |
| Priority | After every `GUI-ProgramEdit` / `GUI-Popout` / `GUI` candidate in the plugin's own `Plugin Skins/`, and before the fallback to the plugin's `TUI` file. See [skin-files.md](skin-files.md). |
| Hardware variants | None. |

The folder is in MPC's own installed data, which a third-party installer should not modify.

## What the format contains

The loader converts the XML into the same page model as a JSON skin. It reads the `Panels`
child of the root element, with a `BackgroundColor` and a list of `Panel` elements (attributes `number`,
`subnumber` (at most 4 sub-panels), `name`; children `XOffset`, `YOffset`, `Background`,
`BackgroundSelected`). Each panel holds controls: `Knob` (`Image`, `NumFrames`, `Tooltip`),
`Button` (`Image`, `ImageSelected`), `RadioGroup` (`Image`, `ImageSelected`, `NumItems`,
`ItemDistance`), `ComboBox` (`Width`, `Height`, `Item` children, optional `Dynamic`) and
`Slider` (`Width`, `Height`). Controls share `XPos`, `YPos`, `Parameter`, `QLink`,
`TextColor`, `TextSize`, `TextStyle` and `TextJustify`. Text is drawn in Roboto; an unknown or
`Medium` text style is treated as `SemiBold`. A setting such as `XPos` is read from the first
attribute of the first child element of the `XPos` element. A panel whose `Background` image
cannot be loaded is skipped. A file without a `Panels` element, or that is not well-formed XML,
fails to load.

This element list is enough to recognise a legacy file, not to write one. As the format is
deprecated, it is not documented further.
