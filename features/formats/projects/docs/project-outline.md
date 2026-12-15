# Project JSON outline

An outline of the JSON inside a `.xpj` file, as far as it has been verified. It was checked
against a factory project file written at project version 30. Everything below sits
inside the root `{"data": { … }}` object described in
[container-and-versioning.md](container-and-versioning.md); read that first for the JSON conventions
(fixed arrays as `value0…`, maps as `key`/`value` arrays, and so on).

This is an **outline**, not yet a specification. Types are given where observed; ranges, units, defaults
and enumerations are mostly still `TODO`.

## Top-level members of `data`

Grouped by purpose. The order in the file is not significant.

### Identity and global state

| Member | Type | Notes |
| --- | --- | --- |
| `version` | int | Project object version (30 in MPC 3.11) |
| `originalCreatorProductIdentifier` | string | Identifier of the product that first created the project (since v27) |
| `lastSavedProductIdentifier` | string | Identifier of the product that last saved it (since v27) |
| `info` | object | Project notes: `title`, `artist`, `originalArtist`, `album`, `year`, `genre`, `copyright`, `notes` (all strings) |
| `key` | string | Project key, e.g. `"C Major"` |
| `masterTempoEnabled` | bool | |
| `masterTempo` | float | BPM |
| `emulation` | int | Vintage emulation mode: 0 none, 1 MPC3000, 2 MPC60, 3 SP1200, 4 SP1200 Ring |
| `engineMode` | string | Mode shown when the project was saved (since v7) |
| `currentSequence` | int | Index of the current sequence (since v18) |
| `currentTrackIndex` | int | (since v5) |
| `currentClipRow` | int | (since v9) |
| `savedRecordDestination` | int | (since v16) 0 Clip, 1 Arrangement |

### Content

| Member | Type | Notes |
| --- | --- | --- |
| `samples` | array of [sample reference](#sample-reference) | The project's sample pool |
| `tracks` | array of [track](#track) | All tracks, **including** the mixer's submix, send/return and output tracks |
| `sequences` | map (array of `{key, value}`) from sequence index (int) to [sequence](#sequence) | Only sequences that are in use |
| `songs` | array of song | 32 entries in the observed file. Each: `name` (string), `ignoreTempo` (bool), `items` (array; each item is `version`, `item.sequenceIndex` (int) and `item.repeats` (int); the dots are part of the names) |
| `sharedClipMatrixData` | array | Clip rows shared across sequences (since v8, reshaped in v13). From v13, one entry per row: `version`, `name`, `optionalColour` (0 = none), `optionalTempo` (0.0 = none), `clips` (map from track name to clip), and `optionalWhen` / `optionalAction` (follow action; -1 = none) |
| `clipPlayerData` | object | `version`, `trackClipTransportMap` (map from track name to per-row transport state). TODO |
| `locators` | object | `version`, `positions`, `names`, `colours` arrays. Since v19 locators live in each sequence; this member remains for older files |
| `midiChordRecorderData` | object | `chord` array (since v30) |

### Mixer

| Member | Type | Notes |
| --- | --- | --- |
| `mixer` | object | `volume` (float, master), `input` (object), `sends` (array of program objects), `submixes` (array of program objects), `outputs` (array of program objects), `xFaderBreakpoint` (float), `xFaderCurve` (int) |
| `midiSendDestinations` | map | String-to-string map, written as an array of `{"key": …, "value": …}` |

The entries of `mixer.sends`, `mixer.submixes` and `mixer.outputs` are full
[program objects](../../programs/docs/program-outline.md) of type send / submix / output.

### Performance and sequencing settings

| Member | Type | Notes |
| --- | --- | --- |
| `quantiser` | object | `enabled` (bool), `timeDivision` (int), `swingLevel` (float) (since v5) |
| `value0` | string | Global clip quantisation, e.g. `"1 Bar"` (since v14). The member really is named `value0`. |
| `arpeggiatorProperties` | object | Arpeggiator state (since v10); has its own `version`. See [arpeggiator-patterns](../../arpeggiator-patterns/) for pattern files |
| `padPerformSettings` | object | Pad perform (scales/chords/progressions) settings; has its own `version`. See [chord-progressions](../../chord-progressions/) |
| `midiNoteFilterPipe` | object | (since v11) |
| `stepSequencerBehaviour` | object | `state` (since v17) |
| `modifierPlaybackProperties` | object | Per-modifier playback type, member per modifier name, value `"Absolute"` or `"Relative"` (since v22) |
| `trackMutePerSequence` | bool | (since v20) |
| `currentMIDITriggeredTrackMuteType` | int | (since v21) |
| `padQuadrantEnablement` | bool | (since v28) |
| `xyfxResponder` | object | `index` |

### Control assignments

All of these share one shape: `version`, `controlGroupData` (array), `macroSceneData` (object), unless
noted. TODO: document the assignment record.

| Member | Notes |
| --- | --- |
| `qlinkMode` | string, e.g. `"Screen"` (string since v1) |
| `qlinkProjectModeAssignments`, `qlinkProjectModeAssignments2` | Project-mode Q-Links |
| `qlinkPadSceneModeAssignments`, `qlinkPadParamModeAssignments` | Pad scene / pad parameter Q-Link modes |
| `assignableXFaderAssignments` | Crossfader |
| `assignableXYPadAssignments1` … `assignableXYPadAssignments4` | XY pads |
| `assignablePadGridAssignments` | Pad grid |
| `assignableEnvelopeFollowerAssignments` | Different shape: `currentControlIndex`, `sourceData`, `controlGroupData` |
| `assignablePhysicalPadsData`, `assignablePhysicalPadsMode` | Physical pad macros (since v25) |
| `rowLaunchSnapshotAssignments` | (since v6) |
| `parameterSnapshotterData` | `snapshotGroupData`, `morphingGroupData`, `ignoreTracksMap`, `ignoreInsertsMap` (since v6) |
| `currentAssignableXFader`, `currentAssignablePadBank`, `currentAssignableEnvelopeFollower` | ints (since v2) |
| `currentXFaderMode`, `currentPadGridMode`, `currentEnvFollowerMode`, `currentXYPad1Mode` … `currentXYPad4Mode` | ints (since v24) |
| `midiLearnSettings` | `controls` array: project-specific MIDI Learn (since v4) |
| `scene` | MIDI control scene: `mapping` and `value`, each an 8-entry array. Same content as a `.mcn` file |
| `mpcControlSurfaceBehaviour` | Hardware control-surface state (since v11); has its own `version` |

### UI state

These only restore what the user was looking at and can be left at defaults by generators:
`tuiMainModeMixerLayout`, `tuiMainModeLayout`, `mpcClipMatrixView`, `horizontalClipMatrixView`,
`guiNormalTracksMemento`, `guiBusesTracksMemento`, `tuiNormalTracksMemento`, `tuiBusesTracksMemento`.

## Nested objects

### Sample reference

| Member | Type | Notes |
| --- | --- | --- |
| `version` | int | 1 |
| `name` | string | Name of the sample in the project's pool, as shown in MPC. Layers find their sample by file path, not by this name. |
| `path` | string | Bare file name relative to the `_[ProjectData]` folder, e.g. `"Kick.wav"` |
| `loadImpl` | int | Load method: 0 load into memory, 1 stream from disk, `-1` or absent = no preference (MPC chooses) |
| `metadata` | object | `tempo` (float BPM, 0 = unknown), `rootNote` (int MIDI note), `tune` (float), `key` (string, e.g. `"D# Major"`). Required from version 1. |

### Track

Observed members (track version 5–6):

| Member | Type | Notes |
| --- | --- | --- |
| `version` | int | 6 current |
| `name` | string | Unique within the project; clips and transport maps refer to tracks **by name** |
| `colour` | int | |
| `volume`, `pan`, `mute`, `velocityScale`, `transposition`, `muteGroup` | float / float / bool / float / int / int | Track playback settings. `pan` 0.5 = centre |
| `volumeKnown`, `panKnown` | bool | True once the track's volume (or mute) or pan has been set. While false on a MIDI or plugin track, MPC does not send that track's volume or pan when playback starts |
| `cvPort`, `gatePort` | int | For CV tracks |
| `program` | [program object](../../programs/docs/program-outline.md) | The track's program — identical in structure to the `data` of a `.xpm` file |
| `samples` | array of sample reference | Read only from track versions below 6. From version 6 the samples are in the program's `samples` |
| `length`, `lengthFollowsSequenceLength` | int, bool | |
| `arrangementClipMap`, `sharedClipMap` | map | Clips owned by the track, as integer-keyed maps: `arrangementClipMap` by sequence index, `sharedClipMap` by clip-row index |
| `midiEventsFilter` | object | `channelFilterData`, `velocityFilterData`, `noteFilterData`, `automationFilterData` |
| `midiInputRoute`, `midiOutputRoute` | object | e.g. `inputPort` (`type`, `deviceName`, `deviceId`, `os`), `inputChannel` |
| `midiBankAndProgramNumber` | object | `midiBankEnable`, `midiBankMsb`, `midiBankLsb`, `midiProgramNumberEnable`, `midiProgramNumber` |
| `midiMonitorable` | object | Monitor state |
| `recordArm`, `skipFromRowLaunch`, `padsFollowTrackColour` | bool | |

The kind of track (drum, keygroup, plugin, MIDI, CV, audio, submix, send, output) is determined by
`program.type`.

A stand-alone track file (`.xtd`, `.xty`, …) contains exactly one track object as its `data`, with sample
paths relative to the `<name>_[TrackData]` folder.

### Sequence

Observed members (sequence version 5):

| Member | Type | Notes |
| --- | --- | --- |
| `version` | int | |
| `name` | string | |
| `bpm`, `tempoEnable` | float, bool | Sequence tempo |
| `lengthBars`, `loopStartBar`, `loopEndBar`, `loop` | int, int, int, bool | |
| `lengthPulses`, `loopStartPulses`, `loopEndPulses` | int | Same positions in pulses |
| `transposition` | int | |
| `smpteStart` | object | `hours`, `mins`, `secs`, `frames`, `subframes` (small integers) |
| `timeSignatureTrack` | object | `timeSignatures`: array of `{beatsPerBar, beatLength, barStart}` |
| `trackClipMaps` | array (one per clip row) of maps from **track name** to clip | |
| `seqEventList` | event list | Sequence-level events (e.g. tempo). TODO |
| `locators` | object | |
| `autoSelectTrackIndex` | int | `-1` = none |

Timing resolution: in the observed project a 2-bar 4/4 sequence has `lengthPulses` 7680 and a
time-signature `beatLength` of 960, i.e. **960 pulses per quarter note**.

### Clip

Members (clip version 3 in MPC 3.11): `version`, `name`, `colour`, `startPulses`, `endPulses`,
`loopStartPulses`, `loopEndPulses`, `loop`, `legato`, `launch`, `launchQuantisation`, `eventList`,
`perClipParameterValues`, `timeSignatureList`.

### Event list

Observed members: `version` (2), `length` (int, pulses; `9223372036854775807` = unbounded), `events`
(array), `quantisation` (`version`, `pulses`, `swing`, `strength`), `numFilterTypes`.

Each entry in `events` is an event record in the expanded form described in the
[patterns spec](../../patterns/docs/file-format.md#expanded-form): the header (`version` 2, `time`, `type`,
`channel`, `selected`, `muted`, `invented`), then a `note` object for notes or an `automation` object for
sequence, track and program automation. The `type` values are the same.

Audio events (`type` 4), which occur only in projects, carry an `audio` object instead:

| Member | Type | Req/Opt | Notes |
| --- | --- | --- | --- |
| `version` | int | | 1 current; `length` is read only from version 1 |
| `sample` | object | Req | A sample entry, as in the project's `samples` array |
| `name` | string | Req | |
| `tempo` | float | Req | Default 120.0 |
| `volume` | float | Req | Default 0.0 |
| `mute`, `reverse` | bool | Req | |
| `fadeIn`, `fadeOut` | int | Req | Default 0 |
| `repeats` | int | Req | Default 0 |
| `sliceStart`, `sliceEnd` | uint | Req | Sample frames |
| `length` | int | Req from version 1 | Pulses |
| `warpEnable` | bool | Opt | |
| `userSelectableWarpPoolIndex` | int | Opt | Warp algorithm |
| `warpMarkers` | map | Opt | |
| `coarseTune`, `fineTune` | int | Req | |

> **TODO:** the units of the audio event's `volume`, `fadeIn`, `fadeOut` and tuning members, and the
> format of `warpMarkers`.

## Product identifiers

`originalCreatorProductIdentifier` and `lastSavedProductIdentifier` let each product decide whether to
open a project normally or open it but forget its path, so that it cannot be overwritten in place.
MPC 3.11 never refuses a project because of these identifiers.

- MPC opens projects from MPC hardware and from MPC desktop normally.
- A project from MPC Beats or MPC Sample opens in MPC with its path forgotten.
- MPC Beats is a functional subset of MPC, limited mainly in track count, available plugins and some
  features. It opens its own projects normally, and MPC and MPC Sample projects with the path
  forgotten.

Write the identifiers exactly as MPC wrote them in a file you started from.

## To do

- Every `TODO` above.
- Which members are required for a project to load without recorded errors.
- A minimal hand-written project validated in MPC.
