# Program object outline

The program object is the `data` of a `.xpm` file. The identical object appears as `program` in each track
of a project or track file, and as the entries of `mixer.sends`, `mixer.submixes` and `mixer.outputs` in a
project. Read
[container-and-versioning](../../projects/docs/container-and-versioning.md) first for the
container and the JSON conventions (fixed-length arrays are objects with members `value0`, `value1`, ...).

## Identifying the kind of program

`type` is an integer: 0 Drum, 1 Keygroup, 3 Plugin, 4 MIDI, 5 CV, 6 Audio, 7 Send, 8 Submix,
9 Output, 10 Input. 2 was the removed "Clip" kind and does not load.

- An unknown number is recorded as an error for the program.
- MPC also peeks at the kind without parsing the whole file (for the browser). That quick check looks for
  the text `"type":` within the **first 20 lines of the JSON**, so a writer should keep `type` near the
  top of the object and must not put the whole document on a single line together with other members
  named `type` ahead of it. MPC itself writes `.xpm` files indented, with `version`, `name`, `type` first.
- Shipped factory content contains programs at versions 4 and 6; both load.

## Members common to all kinds

Listed in the order MPC writes them. "Req" = required for the stated versions (a missing member is
recorded as an error and left at its default); "Opt" = silently defaulted when missing.

| Member | Type | Req/Opt | Notes |
| --- | --- | --- | --- |
| `version` | int | - | Program object version. Missing = 0. 6 in MPC 3.11. |
| `name` | string | Req | Program name. When a `.xpm` is saved, MPC sets this to the file name without extension. |
| `type` | int | Req | See above |
| `programPads` | object | Req | Pad colours: `Universal` (`{value0: bool}`), `Type` (`{value0: int}`), `universalPad` (int colour), `pads` (128 int colours as `value0`...`value127`), `UnusedPads` (`{value0: int}`), `PadsFollowTrackColour` (`{value0: bool}`). `Type`: 0 Off, 1 Classic Velocity, 2 Fixed, 3 Off→Velocity, 4 Dim→Velocity, 5 Bright→Velocity. `UnusedPads`: 0 Off, 1 Dim, 2 Normal. Colours are `0xRRGGBB`. |
| `customQLinks` | array | Req | Q-Link assignments (16 entries observed). TODO |
| `transpose` | int | Opt | |
| `midiKillGroup` | int | Opt | `-1` = none |
| `chainID` | int | Opt | |
| `midiEventsFilter` | object | Opt | `channelFilterData`, `velocityFilterData`, `noteFilterData`, `automationFilterData` |
| `mixable` | object | Opt | Mixer strip: `version`, `audioRoute` (`destination`, `audioRouteSubIndex`, `channelBitmap`), `volume` (float), `mute`, `solo`, `pan` (float, 0.5 centre), `automationFilter`, `sends` (array of float), `inserts` (`insertsEnabled`, `effects` array). TODO |
| `customisable` | object | Opt | `mapping` array. TODO |
| `renderable` | object | Opt | `sendToCueBus` (bool) |
| `xfaderRoute` | int | Opt | Crossfader assignment; only for kinds that support it. 0 = off |
| `padNoteMap` | object | Req for pad-based kinds | `noteForPad`: 128 ints `value0`...`value127`, the MIDI note for each pad. In factory drum kits pad 0 is note 36, pad 1 is 37, and so on. |
| *kind section* | object | Req | One or two members depending on `type`; see below |
| `fxRackQLinks` | array | Req from v1 | |
| `customMacroSceneData`, `fxRackMacroSceneData` | object | Req from v2 | 8 entries each |
| `base.customXFaders`, `base.fxRackXFaders`, `base.customXYPad1`...`4`, `base.fxRackXYPad1`...`4`, `base.customPadGrid`, `base.fxRackPadGrid`, `base.customEnvFollower`, `base.fxRackEnvFollower`, each with a matching `...MacroSceneData` | array / object | Req from v3 | The member names really do start with `base.` |
| `base.customPhysicalPadsAssignments`, `base.fxRackPhysicalPadsAssignments` | array | Req from v4 | |
| `samples` | array of sample reference | Req from v6 | The samples this program needs. See below. |

## Kind sections

| `type` | Members | Content |
| --- | --- | --- |
| `Drum` | `drum` | Pads ("instruments"), layers, kit-level tuning and voice settings. See [drum-and-keygroup-programs.md](drum-and-keygroup-programs.md). |
| `Keygroup` | `drum` **and** `keygroup` | `drum` holds the same structure as a drum program (the keygroups are its `instruments`); `keygroup` holds the keygroup-specific settings. Both are required. |
| `Plugin` | `plugin` | `plugin` (object: `is64Bits`, `description`, `state`, `programNumber`, `presetName`, `presetEdited`), `mpe`, `mpcePadBehaviour` (optional). `description` is an object with `name`, `descriptiveName`, `pluginFormatName`, `category`, `manufacturerName`, `fileOrIdentifier`, `uid`, `isInstrument`, `numInputChannels` and `numOutputChannels`. `state` is the plugin's own saved state, encoded in the same base64 variant as [MIDI Learn preambles](../../midi-learn-maps/docs/file-format.md#midipreamble-initialisation-messages). |
| `MIDI` | `midi` | `mpe`, `mpcePadBehaviour` (optional). Read only when program version is 5 or later. |
| `CV` | `cv` | `isDrumProgram`, `modulationPort`, `velocityPort`, `noteTracking`, `parameters`, `drumMappingData` |
| `Audio` | `audio` | `inputSource`, `monitorState` |
| `Send`, `Submix`, `Output`, `Input` | none | Only the common members |

## Sample references

A program refers to audio in two places.

### `samples` (program version 6 and later)

An array listing every sample the program needs, so that MPC can load them into the project's sample pool
before the program is built:

| Member | Type | Notes |
| --- | --- | --- |
| `version` | int | 1 |
| `name` | string | The sample's name in the pool, as shown in MPC. Layers find their sample by file path, not by this name. |
| `path` | string | File name relative to the data folder |
| `loadImpl` | int | Load method: 0 load into memory, 1 stream from disk, `-1` or absent = no preference (MPC chooses) |
| `metadata` | object | `tempo` (float), `rootNote` (int), `tune` (float), `key` (string) |

### Layers

Each layer of a drum or keygroup program has `sampleName` (pool name) and `sampleFile` (file name relative
to the data folder). See [drum-and-keygroup-programs.md](drum-and-keygroup-programs.md#layer).

### Path resolution

| Program stored in | Data folder that relative paths are resolved against |
| --- | --- |
| `<name>.xpm` | `<name>_[ProgramData]` beside the file |
| a track file `<name>.xt?` | `<name>_[TrackData]` beside the file |
| a project `<name>.xpj` | `<name>_[ProjectData]` beside the file |

- On save MPC writes only the file name (no directories) and copies each sample into the data folder as
  `<sample name>.wav`.
- On load a relative path is joined to the data folder, so a relative path with sub-directories is
  resolved beneath it.
- Absolute paths are not expected in saved files. MPC does not rewrite them.
- If a sample is already in the project's pool under the same name and from the same file it is reused;
  if the name is taken by a different file the incoming sample is renamed to a unique name.

- **Missing files.** A `samples` entry whose file does not exist is skipped and loading carries on. MPC
  then warns that some files were not loaded because they are missing, listing the first three. Layers
  that use the sample have no audio. If the program is then saved again, those layers lose their
  reference to the sample, so fix missing samples before re-saving.
- **Audio is loaded only from `samples`.** A layer's `sampleFile` is only looked up among the samples
  already loaded. A program with an empty `samples` array loads no audio from its layers' `sampleFile`
  members, unless those files are already in the project. Always list every sample in `samples`.
