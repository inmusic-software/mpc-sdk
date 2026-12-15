# Locations, loading and selection

## Folders

MPC reads maps from two folders, each **non-recursively**: only files directly inside the folder
whose names end in `.xmm` are read. Sub-folders and other files, including `VERSION.xml`, are
ignored.

| Platform | User folder (install third-party maps here) | Factory folder |
| --- | --- | --- |
| macOS | `~/Library/Application Support/Akai/MPC 3/Midi Learn/` | `/Library/Application Support/Akai/MPC 3/Midi Learn/` |
| Windows | `C:\ProgramData\Akai\MPC 3\Midi Learn\` (the machine-wide `%ProgramData%`, not the per-user `AppData`) | `Midi Learn` inside the MPC installation folder, by default `C:\Program Files\Akai Pro\MPC 3\Midi Learn\` |
| Standalone | `Midi Learn` in the MPC documents folder on internal storage (see [base directories](../../../../docs/project-structure-and-file-types.md#31-base-directories)) | internal system storage, not user-accessible |

MPC creates the user folder at startup if it is missing. On Windows the factory folder is read from
the installation path recorded by the MPC installer, falling back to the folder that contains the
MPC executable.

On standalone the factory maps are in the read-only system folder `/usr/share/Akai/SME0/Midi Learn`,
the same on every standalone MPC and Force.

**Which folder decides nothing.** Whether a map is a factory or a user map depends only on its
`Manufacturer` attribute ([File format](file-format.md#root-element-midilearnmap_)), not on the
folder. A third-party map with `Manufacturer="Acme"` placed in the user folder is shown as a factory
map under **Factory › Acme**, and MPC never rewrites it. Install third-party maps in the user
folder: the factory folder belongs to the MPC installer, and on macOS it is not writable without
administrator rights.

## When MPC reads the folders

- **At startup.** MPC scans the user folder, then the factory folder, and parses every `.xmm` file
  it finds.
- **Refresh** in the MIDI Learn options menu (desktop) rescans both folders. It adds new files and
  drops entries whose file no longer exists. **It does not re-read files it already knows.**
- **Import**, and dropping an `.xmm` file onto the MPC desktop window, add a single file (see below).

Each file is parsed once, when it is first added. Loading a map later uses that parsed copy, so
**changes to an existing file take effect only after MPC restarts.** If the file is the user map
that is currently loaded, MPC overwrites it with its own copy the next time anything changes and
when it quits. Quit MPC before editing a user map by hand.

## Several maps, same name

There is no override or deduplication. Every file found is listed, so a map with the same name in
both folders appears twice. Names in the menus come from the file name without `.xmm`. Factory maps
are grouped by `Manufacturer`, and both the manufacturer list and the maps within each group are
sorted alphabetically.

## How a map is chosen for a device

**Exactly one map is loaded at a time, and it is chosen by the user, not by the connected
device.** MPC does not pick a map automatically when a controller is connected, and the
`<device>` port names do not select a map. The loaded map applies to MIDI from every input port
that has **CONTROL** switched on in MPC's MIDI preferences, so two controllers that both have
CONTROL switched on share the same map.

The port names only decide where the loaded map's preamble and clock sync go
([File format](file-format.md#device-port-names)).

MPC remembers the loaded map by its full path in its settings, and loads it again at the next
startup. If that file no longer exists, MPC starts with a new empty user map called
"New MIDI Mapping".

## The MIDI Learn UI (desktop)

In the MPC desktop application, MIDI Learn is a browser panel with two tabs:

- **GLOBAL** works with `.xmm` maps (this feature).
- **PROJECT** assigns MIDI to arbitrary parameters and saves the assignments in the project (not
  covered here).

On the GLOBAL tab:

- The **mapping menu** lists maps under **Factory › *Manufacturer* › *name*** and **User ›
  *name***. Choosing an entry loads it. A user map can be renamed here, which renames its file.
- The **target list** has the columns TARGET, TYPE, CH, DATA and FLIP. TYPE is `Mapping_control`
  and FLIP is `Mapping_reverse`; CH and DATA show the learnt channel and note or CC number.
- **LEARN**: while on, select a target, then move a control on the external device to assign it.
- **VIEW** filters the target list by the categories used in the [target table](target-controls.md).
- The options (**⋯**) menu offers:

| Item | Effect |
| --- | --- |
| New MIDI Map | Creates `New MIDI Mapping.xmm` (or `New MIDI Mapping N.xmm`) in the user folder and loads it. The file is written when the first assignment is made. |
| Duplicate | Copies the loaded map to `<name> Copy.xmm` in the user folder, as a user map, and loads the copy. |
| Clear | User maps only: unassigns every target. |
| Delete | User maps only: deletes the file after confirmation. |
| Export | Saves the loaded map's assignments as a user map at a location you choose. |
| Import | Adds a chosen `.xmm` file, and copies it to the user folder (user maps) or the factory folder (factory maps), unless a file with that name is already there. The imported file stays listed even if the copy fails. For a file with no `Manufacturer`, MPC shows an error and does not copy it. |
| List Follows Control | When on, the list scrolls to whichever target was last triggered. |
| Refresh | Rescans both folders (see above). |

A factory map cannot be edited, renamed, cleared or deleted. Learning while a factory map is loaded
duplicates it first ([Saving while learning](mapping-behaviour.md#saving-while-learning)).

## Standalone hardware and the plugin

- **Standalone:** the touchscreen MIDI Learn page in MPC 3.11 offers only the project tab. It has
  no way to choose, create or import a global map, and the standalone file browser does not load
  `.xmm` files. The engine still reads both folders and loads the remembered map at startup, if
  there is one.

- **Plugin (VST/AU inside a DAW):** maps apply to the MIDI the DAW sends to the plugin. The factory
  set includes "(Plugin)" variants of some maps, which have no `<device>` section.

  The plugin sends a preamble only in an unusual case. MPC sends it when one of the map's
  `<device>` input ports and one of its output ports are both connected; the plugin's only ports
  are named `DAW`. So a map that names hardware ports never sends its preamble from the plugin. A
  map that lists `DAW` as both its input and its output port sends the preamble to the DAW, which
  then decides where it goes.

## `VERSION.xml`

The factory folder also contains `VERSION.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<version>2.9.0.21</version>
<manufacturer>Akai Professional</manufacturer>
```

It records the version of the factory map set. MPC does not read it (it is not an `.xmm` file and
nothing in the application opens it). Do not add one to the user folder, and do not rely on it.
