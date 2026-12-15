# Chunks MPC ignores

MPC skips every chunk not listed in [overview.md](overview.md#chunk-inventory). The skip honours the RIFF
pad byte, so these chunks are harmless wherever they appear. They are also **dropped** whenever MPC re-writes
the file (see [overview.md](overview.md#saving-and-unknown-chunks)).

If you produce files for MPC *and* other software, keep writing these chunks for the other software, but put
the same information into the MPC chunks too.

| Chunk | Typical content | MPC equivalent |
| --- | --- | --- |
| `acid` | ACID loop info: one-shot/loop flags, root note, beat count, meter, tempo | Root note: [`smpl`](smpl-chunk.md). Tempo: [`meta`](meta-chunk.md). Beats/bars: `numBars` in [`atem`](atem-chunk.md) / [`phrs`](slic-and-phrs-chunks.md) |
| `inst` | Unshifted note, fine tune (cents), gain, key and velocity range | Root note and tune: [`smpl`](smpl-chunk.md) and its Akai extension. Key/velocity ranges belong in the program, not the sample |
| `cue ` + `LIST`/`adtl` (`labl`, `note`, `ltxt`) | Markers and regions, often used as slice points by other software | Slices: [`atem`](atem-chunk.md) and [`slic`](slic-and-phrs-chunks.md). Cue points are not turned into slices |
| `LIST`/`INFO` | Title, artist, comment, genre... | None. Use the file name; see [../../expansions/docs/file-naming-and-tags.md](../../expansions/docs/file-naming-and-tags.md) |
| `bext` | Broadcast WAV description, originator, time reference | None |
| `iXML` | Production metadata (XML) | None |
| `ID3 ` / `id3 ` | ID3 tags | None |
| `JUNK`, `junk`, `PAD `, `FLLR` | Padding | - |
| `ds64` | RF64 sizes | RF64 is not supported; see [audio-format.md](audio-format.md) |
| `AKF1` | Legacy Akai "file tag" (see below) | None |

The test material shipped with MPC includes a file whose tempo appears only as a `LIST`/`adtl` label
("Tempo: 120.0"); MPC loads it with no tempo.

## `AKF1`

`AKF1` is an Akai file-tag chunk from older products. The current MPC software contains the list of tag names
it used (a single byte index into: Off, Kick, Snare, Hat, Tom, Crash, Ride, Guitar, Piano, E piano, Horn, Sax,
Flute, LatinPerc, OrchPerc, WorldPerc, ElectBass, DigBass, AnalogBass, AcBass, SlapBass, SynthPad, SynthLead,
SynthFx, SoundFX, Dark, Bright, Low pass, Band pass, High pass, Nasal, Distorted, Clean, Bit crunched, Noise,
Pure, Short, Long, Hard, Soft, Sustained, Loop, One shot, Arpeggio), but **does not read or write the chunk**:
an `AKF1` chunk is skipped like any unknown chunk.

Do not write `AKF1`: MPC ignores it.

Sample tags in the MPC browser come from file names, not from chunks; see
[../../expansions/docs/file-naming-and-tags.md](../../expansions/docs/file-naming-and-tags.md).
