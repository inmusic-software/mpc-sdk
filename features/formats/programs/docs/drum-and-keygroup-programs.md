# Drum and keygroup programs

Both kinds are sample-playback programs built from the same three levels:

```
program
  drum                     kit / program-level settings
    instruments[]          one per pad (drum) or one per keygroup (keygroup)
      layersv[]            one per sample layer
  keygroup                 keygroup programs only: keygroup-specific settings
```

An **instrument** is what the MPC user interface calls a *pad* in a drum program and a *keygroup* in a
keygroup program.

Member names, version numbers and required/optional status below come from the serialisation code;
example values come from factory content. Units and ranges are given only where verified - everything
else is marked TODO. JSON conventions (fixed arrays as `value0`...) are in
[container-and-versioning](../../projects/docs/container-and-versioning.md).

## The `drum` section (both kinds)

Object version: 11 current (8 in factory content). A second member `drumVersion` (12 current) versions the
drum-specific data and is written by drum programs.

| Member | Type | Since | Notes |
| --- | --- | --- | --- |
| `version` | int | | |
| `pitch` | float | | Program tuning in semitones: `coarseTune` + `fineTune` / 100. Keep the three consistent |
| `coarseTune` | int | | Semitones, -36 to +36 |
| `fineTune` | int | | Cents, -99 to +99 |
| `monophonic` | bool | | |
| `poliphony` | int | | Voice limit. The misspelling is the real member name. |
| `portamentoTime` | float | | |
| `portamentoLegato` | bool | | |
| `padGroup` | 128 ints (`value0`...`value127`) | | Per-pad group number |
| `instruments` | array of [instrument](#instrument) | | See below |
| `driftSpeed` | float | v2 | |
| `portamentoQuantised` | bool | | Before v3 the name `portamentoQuantized` is also accepted |
| `monoRetrigger` | bool | v7 | |
| `freeRunningLfoData` | 2 objects (`value0`, `value1`) | v8 | TODO |
| `legatoThreshold` | int | v9 | Default 127 |
| `pressureGlide`, `sameVoiceLegato` | bool | v10 | |
| `editSelection` | enum | v11 | 0 current, 1 all, 2 multiple |
| `drumVersion` | int | drum only | Required when `version` is 9 or later |

### Drum programs

- `instruments` has **128 entries**, one per pad, in pad order (index 0 = the first pad). All 128 are
  written even when unused; an unused pad has layers with an empty `sampleName`.
- Which MIDI note plays which pad is set by the program's `padNoteMap.noteForPad` (see
  [program-outline.md](program-outline.md)), not by the instrument.
- Each instrument's `lowNote` / `highNote` are 0 / 127 in factory kits.

### Keygroup programs

- `instruments` has one entry per keygroup. `keygroup.numKeygroups` gives the count (the factory default
  keygroup track has 1 instrument and `numKeygroups` 1).
- Each instrument's `lowNote` and `highNote` give the key range of that keygroup as MIDI note numbers
  (defaults 0 and 127).
- Each layer's `rootNote` and `keyTrackEnable` control how the layer's sample is pitched across the range.
- A layer's `rootNote` is stored one higher than the MIDI note: `0` means "use the root note stored in
  the sample itself" (see [WAV file metadata](../../wav-metadata/README.md)), and any other value
  `n` means MIDI note `n - 1`. Factory drum layers use `0`.

- A program has at most 128 keygroups; entries beyond 128 are ignored.
- Key ranges may overlap. `lowNote` and `highNote` are both included, and a note plays every keygroup
  whose range contains it.
- The sample is pitched by note − root note (the layer's `rootNote` − 1, or the sample's own root note
  when `rootNote` is 0), plus the layer's tuning. With the instrument's `ignoreBaseNote` set to true, the
  played note is not used: `rootNote` has no effect and the sample plays at its own pitch plus tuning.

## The `keygroup` section (keygroup programs only)

A second version member `keygroupVersion` (13 current, 9 in factory content) versions this section.

| Member | Type | Notes |
| --- | --- | --- |
| `transpose` | int | |
| `numKeygroups` | int | Number of keygroups |
| `pitchBendRange` | float | Superseded by the two members below |
| `pitchBendPositiveRange`, `pitchBendNegativeRange` | int | Default 2 |
| `keygroupVersion`, `version` | int | |
| `legacyMode` | bool | `true` = classic keygroup engine; `false` = enhanced engine |
| `wheelToLfo` | 2 floats | Default 1.0 |
| `afterTouchToFilter`, `channelPressureToFilter` | 2 floats | Default 0.0 |
| `modlinksData` | 32 objects | Modulation links. TODO |
| `noteCounters` | 2 ints | Default 2 |
| `timbreShift` | int | |
| `synthSection` | object | Program-level synth section for the enhanced engine. TODO |
| `filterEnvelopeGlobal`, `ampEnvelopeGlobal`, `pitchEnvelopeGlobal`, `auxEnvelopeGlobal` | bool | Use the program-level envelope instead of each keygroup's |
| `CurrentStackProcessor` | int | |
| `unisonProcessor` | object | `mode`, `voices`, `detuneAmount`, `stereoSpread` |
| `harmoniserProcessor` | object | `voicesData`, `harmonizerMix` |
| `stepper` | object | `values` (16), `smooth` (16), `numSteps`, `sync`, `speed` |
| `mpeEnabled`, `mpeZone`, `mpeNumChannels`, `mpeBendRange`, `mpeSettingsLocked`, `mpeModulationLocked`, `mpeModlinksData` | | MPE settings (keygroup version 10 and later; `mpeModlinksData` from version 12) |
| `useProgramModLinksInLegacyMode` | bool | Keygroup version 11 and later |
| `mpcePadBehaviour` | object | Keygroup version 13 and later |

## Instrument

One pad or one keygroup. Object version: 29 in MPC 3.11; 25 and 27 in factory content. The same object is the
`data` of a drum pad preset file (`.xid`, header type `SerialisableInstrumentData`) - see
[examples](../examples/).

| Member | Type | Req/Opt | Notes |
| --- | --- | --- | --- |
| `version` | int | | |
| `coarseTune` | int | Req | Pad / keygroup tuning in semitones, -36 to +36 |
| `fineTune` | int | Req | Cents, -99 to +99 |
| `monophonic` | bool | Req | |
| `polyphony` | int | Opt | 0 in factory presets |
| `lowNote` | int | Req | Lowest MIDI note of the key range. Default 0 |
| `highNote` | int | Req | Highest MIDI note of the key range. Default 127 |
| `ignoreBaseNote` | bool | Req | |
| `zonePlayTime` | int | Req | How layers are chosen: 0 cycle, 1 velocity, 2 random, 3 crossfade. The name is a historical typo for "zone play type". |
| `whichMuteGroup` | int | Req | 0 = none |
| `muteTargets` | 4 ints | Req | |
| `simultPlayTargets` | 4 ints | Req | |
| `tempo`, `bpmLock`, `warpEnable`, `stretchPercentage` | float, bool, bool, int | Opt | Warp settings |
| `mixable` | object | Req | The pad's mixer strip (same shape as the program's `mixable`) |
| `triggerMode` | int | Req from v3 | 0 one-shot, 1 note-off, 2 note-on, 3 toggle. Before v3: `oneShot` (bool) |
| `synthSection` | object | Req from v6 | Filters, envelopes, LFOs, velocity routing. TODO |
| `padEffects` | object | Req from v9 | TODO |
| `layersv` | array of [layer](#layer) | Req from v12 | Before v12: `layers`, a fixed array of 4 |
| `editAllLayers` | bool | Req from v13 | |
| `chopProperties` | object | Opt from v19 | |
| `noteCounters` | 2 ints | Req from v22 | |
| `modLinks` | array | Req from v22 | 32 entries for drum pads; empty for other kinds |
| `midiOutChannel`, `midiOutNote` | int | Req from v24 | |
| `articulationUseXY`, `articulations` | bool, fixed array | Req from v24 | |
| `midiOutBehaviour` | int | Req from v25 | |
| `loopLock` | bool | Req from v28 | |
| `velocityScale` | float | Req from v29 | Default 1.0 |
| `userSelectableWarpPoolIndex` | int | Req from v29 | |
| `layerCrossfade`, `layerCrossfadeX`, `layerCrossfadeY` | int, float, float | Req from v29 | |
| `randomPlaySeed` | int | Req from v29 | 0 = pick a random seed on load |
| `emulationProfile` | int | Req from v29 | |
| `partialPresetName` | string | Req from v29 | Name of the pad preset applied, `"<none>"` if none |

Members marked "Req from v29" are optional in the earlier versions that introduced them.

## Layer

One sample layer of an instrument. Object version: 18 current; 11 in factory content. Note that `version`
is written after `sliceInfo`, not first. Factory drum kits have 8 entries in `layersv` per pad; files
older than instrument version 12 have exactly 4.

| Member | Type | Default | Req/Opt | Notes |
| --- | --- | --- | --- | --- |
| `active` | bool | true | Req | |
| `volume` | object | | Req | `gainCoefficient` (float), `controlValue` (float), `law` (int). 1.0 / 1.0 / 0 in factory content. TODO |
| `pan` | float | 0.5 | Req | 0.5 = centre |
| `pitch` | float | 0.0 | Req | Semitones: `coarseTune` + `fineTune` / 100 |
| `coarseTune` | int | 0 | Req | Layer tuning in semitones, -36 to +36 |
| `fineTune` | int | 0 | Req | Cents, -99 to +99 |
| `velocityStart` | int | 0 | Req | Lowest MIDI velocity that plays this layer |
| `velocityEnd` | int | 127 | Req | Highest MIDI velocity that plays this layer |
| `sampleStart` | int | 0 | Req | Sample frames |
| `sampleEnd` | int | 0 | Req | Sample frames |
| `loop` | bool | false | Req | |
| `loopStart`, `loopEnd` | uint | 0 | Req | |
| `loopCrossfadeLength` | uint | 0 | Opt | |
| `loopFineTune` | int (-128..127) | 0 | Req | |
| `mute` | bool | false | Req | |
| `rootNote` | int | 0 | Req | `0` = use the sample's own root note; `n` = MIDI note `n - 1` |
| `keyTrackEnable` | bool | | Req | `false` in factory drum layers |
| `sampleName` | string | `""` | Req | Name of the sample in the pool. Empty = layer has no sample |
| `sampleFile` | string | `""` | Req | File name relative to the data folder, e.g. `"Trap-Kick-Kick.wav"` |
| `sliceIndex` | uint | | Req | Which slice of the sample plays: `0`–`127` a slice stored in the sample, `128` the sample's whole region (factory one-shot layers use this), `129` take the slice parameters from the pad |
| `direction` | int | 0 | Req | 0 forward, 1 reverse |
| `offset` | int | 0 | Req | |
| `sliceInfo` | object | | Req | `Start`, `End`, `LoopStart`, `LoopMode`, `PulsePosition`, `LoopCrossfadeLength`, `LoopCrossfadeType`, `TailLength`, `TailLoopPosition`, `NumLoopRepeats` |
| `version` | int | | | Missing = 0 |
| `pitchRandom`, `VolumeRandom`, `PanRandom`, `OffsetRandom` | float | 0.0 | Req from v1 | Capitalisation as shown |
| `layerLoopModeOverridesSliceLoopMode`, `loopMode` | bool, int | false, 0 | Req from v9 | |
| `oscillatorMode`, `oscillatorSubTypeName`, `oscillatorParams` | bool, string, array of float | | Opt from v12 | Layer plays a generated oscillator instead of a sample |
| `OscillatorType` | string | | Req from v18 | Before v18: `oscillatorType` (int), plus `oscillatorDecay` and `oscillatorStartPhase` before v17 |
| `interpolationMode` | int | | Opt from v13 | |
| `quadrantEnabled` | 4 bools | all true | Req from v14, Opt v11-13 | |
| `sliceIncrement`, `sliceCycleLength`, `sliceIncrementRngSeed` | int, uint, uint | 0, 128, 0 | Req from v15, Opt from v2 | Seed 0 = pick a random seed on load |
| `playbackOffset` | float | 0.0 | Req from v15, Opt from v8 | |

### A real layer

From a factory drum kit (layer version 11):

```json
{
  "active": true,
  "volume": { "gainCoefficient": 1.0, "controlValue": 1.0, "law": 0 },
  "pan": 0.5,
  "pitch": 0.0,
  "coarseTune": 0,
  "fineTune": 0,
  "velocityStart": 0,
  "velocityEnd": 127,
  "sampleStart": 0,
  "sampleEnd": 0,
  "loop": false,
  "loopStart": 0,
  "loopEnd": 0,
  "loopCrossfadeLength": 0,
  "loopFineTune": 0,
  "mute": false,
  "rootNote": 0,
  "keyTrackEnable": false,
  "sampleName": "Trap-Kick-Kick",
  "sampleFile": "Trap-Kick-Kick.wav",
  "sliceIndex": 128,
  "direction": 0,
  "offset": 0,
  "sliceInfo": {
    "Start": 0, "End": 13095, "LoopStart": 0, "LoopMode": 0, "PulsePosition": 0,
    "LoopCrossfadeLength": 0, "LoopCrossfadeType": 0,
    "TailLength": 0.0, "TailLoopPosition": 0.5, "NumLoopRepeats": 0
  },
  "version": 11,
  "pitchRandom": 0.0, "VolumeRandom": 0.0, "PanRandom": 0.0, "OffsetRandom": 0.0,
  "sliceIncrement": 0, "sliceCycleLength": 1, "sliceIncrementRngSeed": 860775,
  "oscillatorMode": false, "oscillatorType": 0, "oscillatorDecay": 1.0,
  "oscillatorStartPhase": 0.0, "oscillatorParams": [0.0, 0.0, 0.0, 0.0, 0.0],
  "oscillatorSubTypeName": "",
  "playbackOffset": 0.0,
  "layerLoopModeOverridesSliceLoopMode": false, "loopMode": 0,
  "interpolationMode": 2,
  "quadrantEnabled": { "value0": true, "value1": true, "value2": true, "value3": true }
}
```

The matching entry in the file's `samples` array:

```json
{ "version": 1, "name": "Trap-Kick-Kick", "path": "Trap-Kick-Kick.wav", "loadImpl": 0,
  "metadata": { "tempo": 0.0, "rootNote": 60, "tune": 0.0, "key": "D# Major" } }
```

## Velocity layers

With `zonePlayTime` 1 (velocity), a layer plays when the incoming velocity is within
`velocityStart`..`velocityEnd`. The other values of `zonePlayTime` select layers by cycling, at random, or
by crossfading.

Both bounds are included. Velocity ranges may overlap: every layer whose range contains the velocity
plays.

`sampleStart` and `sampleEnd` are stored and kept on re-save, but MPC does not use them for playback. The
part of the sample a layer plays comes from `sliceInfo` (factory layers have `sampleEnd` 0 with
`sliceInfo.End` set to the sample length).
