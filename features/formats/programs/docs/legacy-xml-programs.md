# Legacy XML programs (MPC 2 generation)

MPC 2 generation `.xpm` files are plain XML. MPC 3 **loads** them (converting to its own model) but never
writes them: saving a program from MPC 3 always produces the gzip/JSON form described in
[program-outline.md](program-outline.md).

This document gives the top-level structure and the parser constraints that matter to anyone generating
such files. The full element list is not yet specified.

## Detection

MPC decides between the two encodings by content: a file whose first byte is `<` is treated as XML. Do not
put a byte-order mark or leading whitespace before the XML declaration.

## Structure

```xml
<?xml version="1.0" encoding="UTF-8"?>

<MPCVObject>
  <Version>
    <File_Version>...</File_Version>
    <Application>...</Application>
    <Application_Version>...</Application_Version>
    <Platform>...</Platform>
  </Version>
  <Program type="Drum">
    <ProgramName>My Kit</ProgramName>
    ...program-level elements...
    <Instruments>
      <Instrument number="1">
        ...instrument elements...
        <Layers>
          <Layer number="1">
            ...layer elements...
          </Layer>
        </Layers>
      </Instrument>
    </Instruments>
  </Program>
</MPCVObject>
```

| Element / attribute | Rule |
| --- | --- |
| Root | Must be `<MPCVObject>` |
| `<Version>` | Optional for parsing. `<File_Version>` and `<Application_Version>` are read and used to apply compatibility fix-ups for old files. TODO: values and their effects |
| `<Program type="...">` | The `type` attribute selects the kind, matched case-insensitively: `Drum`, `Keygroup`, `Plugin`, `MIDI`, `CV`, `Audio`. `Clip` is accepted and loaded as a drum program, with a warning. Any other value fails the load. |
| `<ProgramName>` | Program name |
| `<Instruments>` / `<Instrument number="N">` | `N` is 1-based, 1..128. Instruments outside that range are ignored. Unlisted instruments keep defaults. |
| `<Layers>` / `<Layer number="N">` | `N` is 1-based. Layers outside the instrument's layer count are ignored. |

Unknown elements are ignored and missing elements keep their defaults, so a sparse file is acceptable to
the parser.

### Line-based constraints

Two fast paths read the file as text instead of parsing XML. Generated files must satisfy both:

1. **Program kind**: MPC searches line by line for the exact text `<Program type="` and reads up to the
   next `"`. Use double quotes and put `type` first in the tag.
2. **Program name**: MPC looks for a line that starts with exactly four spaces followed by
   `<ProgramName>` and ends with `</ProgramName>`. If your indentation differs the name is not found by
   this fast path and MPC falls back to the file name.

### Program-level elements

Names only; TODO types and ranges.

- Drum / keygroup common: `Pitch`, `TuneCoarse`, `TuneFine`, `Mono`, `Program_Polyphony`,
  `PortamentoTime`, `PortamentoLegato`, `PortamentoQuantized`, `MonoRetrigger`, `GlobalDriftSpeed`,
  `LegatoThreshold`, `PressureGlide`, `SameVoiceLegato`, `Instruments`, `PadNoteMap`, `PadGroupMap`,
  `ProgramPads`, `QLinkAssignments`.
- Keygroup: `KeygroupMasterTranspose`, `KeygroupNumKeygroups`, `KeygroupLegacyMode`,
  `KeygroupPitchBendRange`, `KeygroupPitchBendPositiveRange`, `KeygroupPitchBendNegativeRange`,
  `KeygroupWheelToLfo`, `KeygroupAftertouchToFilter`, `KeygroupPressureToFilter`, `KeygroupTimbreShift`.
  A keygroup program with no `KeygroupLegacyMode` element loads in legacy (classic) mode.

### Instrument elements

`TuneCoarse`, `TuneFine`, `LowNote`, `HighNote`, `IgnoreBaseNote`, `Mono`, `Polyphony`, `ZonePlay`,
`MuteGroup`, `MuteTarget1`...`4`, `SimultTarget1`...`4`, `TriggerMode` (older files: `OneShot`), `Layers`,
`WarpTempo`, `BpmLock`, `WarpEnable`, `StretchPercentage`, `EditAllLayers`, `VelocityScale`, and others.

### Layer elements

`Active`, `Volume`, `Pan`, `Pitch`, `VelStart`, `VelEnd`, `SampleStart`, `SampleEnd`, `LoopStart`,
`LoopEnd`, `LoopCrossfadeLength`, `LoopTune`, `RootNote`, `KeyTrack`, `SampleName`, `SampleFile`,
`LoadMethod`, `Direction`, `Offset`, `SliceIndex`, `SliceStart`, `SliceEnd`, `SliceLoopStart`, `SliceLoop`,
`PitchRandom`, `VolumeRandom`, `PanRandom`, `OffsetRandom`, and others.

## Sample references

- `<SampleName>` is the sample's name **without extension**.
- The sample is resolved when the parser reaches the `<SampleFile>` element of the same layer, using the
  name read so far. **`<SampleName>` must therefore come before `<SampleFile>`**, and a `<SampleFile>`
  element must be present (it may be empty) for the sample to be loaded at all.
- The search starts in the directory that contains the `.xpm` file, looking for `<SampleName>.wav`.
  Unlike the JSON form there is no `_[ProgramData]` folder: MPC 2 kept a program's samples beside it.
- The search order is: a sample already loaded for this program under the same name; a sample in the
  project's pool from `<xpm folder>/<SampleName>.wav`; then that file on disk, also accepting a different
  case of the extension (`.WAV`). No other extensions or folders are tried.
- The text of `<SampleFile>` is ignored; only the element's presence matters.
- A sample that cannot be found is skipped without an error. The layer keeps the name but has no audio,
  and later layers that name the same sample are skipped too. Loading carries on. MPC shows the name with
  a leading `?`.
- A `<LoadMethod>` element only takes effect if it comes after `<SampleFile>`.
