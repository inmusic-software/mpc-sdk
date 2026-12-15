# Where scenes are saved and loaded

## The current scene

MPC has one active scene at a time. It belongs to the project:

- It is saved inside the project file, so every project carries its own scene.
- Opening a project loads that project's scene.
- A new project starts from the default scene listed in [control-reference.md](control-reference.md).
- Edits on the MIDI Control page change the current scene immediately. They are kept when the
  project is saved.

A `.mcn` file is a way to move a scene between projects or machines.

## Loading a `.mcn` file

| Environment | How |
| --- | --- |
| Standalone and desktop | Load the file from the MPC browser like any other loadable file. MPC loads the scene, switches to MIDI Control Mode and shows "Loaded <name>". |
| Older folder-based projects | A `.mcn` file in the project's data folder is loaded with the project |

The file is read once, when it is loaded. MPC does not watch the file afterwards; to apply changes,
load it again. Loading does not reset the scene first (see
[Partial files](scene-file-format.md#partial-files)). Both encodings load on every platform.

## Saving a `.mcn` file

| Environment | How | Default location | Default name |
| --- | --- | --- | --- |
| Desktop (macOS, Windows) | Menu bar: **Save MIDI Control Scene…** | The current project's data folder, or `Documents/MPC 3` in the user's home if the project has never been saved | `MidiScene.mcn` |
| Standalone | None: a standalone MPC cannot export a scene to a `.mcn` file. The scene is saved with the project. | — | — |

Saved files always use the current encoding (gzip + ACVS header + JSON).

## Factory scenes

The desktop installers put the factory scenes in a `Midi Control Scenes` folder inside the MPC
content folder:

| Platform | Folder |
| --- | --- |
| macOS | `/Library/Application Support/Akai/MPC 3/Content/Midi Control Scenes/` |
| Windows | `%ProgramData%\Akai\MPC\Content\Midi Control Scenes\`, normally `C:\ProgramData\Akai\MPC\Content\Midi Control Scenes\`. If an earlier MPC install recorded a different content folder, the scenes go there instead. |

On Windows this folder is not inside MPC 3's own content folder (`%ProgramData%\Akai\MPC 3\Content`).
Standalone firmware does not include the factory scenes.

Contents:

| File | Encoding | Contents |
| --- | --- | --- |
| `Classic MPC.mcn` | Legacy XML, control names | 8 banks, 67 mappings each: the 35 classic MPC buttons (indices 0–34), Q-Links 1–16 and pads 1–16 |
| `Chromatic Scales/<Key>-Major.mcn`, `<Key>-Minor (Natural).mcn`, `<Key>-Minor (Harmonic).mcn` | Legacy XML, `number` attributes | 36 files, one per key and scale. Each has 4 banks (A–D), and each bank maps controls 0–66 (the classic buttons, Q-Links 1–16, pads 1–16). The pads play the scale on MIDI channel 1, rising through banks A–D (in `C-Major.mcn`, pad 1 in bank A is note 0 and pad 16 in bank D is note 108). |

Known problems with the factory files in current MPC:

- `Classic MPC.mcn` names the Q-Links `QLink 1`…`QLink 16` and two buttons `Prog Edit` and
  `Prog Mix`. Current MPC does not recognise these names, so in every bank those 18 mappings are
  skipped and the controls keep their current mappings.
- The chromatic-scale files have no `<LightLED>` element, so the LED setting of every mapping
  they load is undefined.

The MPC Sound Select page hides the `Midi Control Scenes` folder. The browser shows it.
