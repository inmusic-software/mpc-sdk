# WAV metadata: overview

MPC reads and writes a handful of RIFF chunks in `.wav` files to carry sampler metadata: root note, tune,
the sample's start/end/loop, slices, tempo and musical key. This page lists every chunk, says how MPC walks
the file, and gives the precedence rules when more than one chunk carries the same value. Each chunk family
has its own page:

| Page | Chunks |
| --- | --- |
| [audio-format.md](audio-format.md) | `fmt `, `data`, `fact`: which WAV variants load, and what MPC writes |
| [smpl-chunk.md](smpl-chunk.md) | `smpl` and the Akai extension inside it: root note, tune, start/end, loop |
| [atem-chunk.md](atem-chunk.md) | `atem`: JSON with the sample region, slices and key |
| [slic-and-phrs-chunks.md](slic-and-phrs-chunks.md) | `slic` (binary slices) and `phrs` (patched phrase: slices on a tempo grid) |
| [meta-chunk.md](meta-chunk.md) | `meta`: tempo |
| [chsh-chunk.md](chsh-chunk.md) | `chsh`: legacy Chop Shop slices, read only |
| [ignored-chunks.md](ignored-chunks.md) | `acid`, `inst`, `cue `, `LIST`, `bext`, `iXML`, `AKF1` and others MPC does not use |

All multi-byte values in every chunk are **little-endian**. All structures are packed (no alignment
padding between fields).

## Chunk inventory

| Chunk | MPC reads | MPC writes | Carries |
| --- | --- | --- | --- |
| `fmt ` | yes | always | Audio format |
| `fact` | yes (value unused) | no | - |
| `data` | yes | always | Audio |
| `smpl` | yes | always | Root note, tune, sample start/end, one loop, loop crossfade, tail |
| `atem` | yes | always | Version, sample start/end/loop, slices, bar count, key |
| `slic` | yes, unless `atem` was read | when the sample has slices | Slices (start, end, loop start, loop mode) |
| `phrs` | yes | when the sample is a patched phrase with slices | Bar count, tempo, slice positions in pulses |
| `meta` | yes | when the tempo is not 0 | Tempo |
| `chsh` | yes | no | Legacy slices and tempo |
| `AKF1` | no | no | Legacy file tag; see [ignored-chunks.md](ignored-chunks.md) |
| anything else | skipped | no | - |

MPC does not read `acid`, `inst`, `cue `, `LIST` (`INFO` or `adtl`), `bext`, `iXML`, `ID3 `/`id3 `, `JUNK`,
`PAD `, `ds64` or any other chunk. A tempo, key or root note stored only in those chunks is invisible to MPC.

## What a minimal MPC-ready file needs

| You want MPC to know | Write |
| --- | --- |
| Root note (keygroups) | `smpl` with `dwMIDIUnityNote`; with the Akai extension also `orig_pitch` |
| Fine/coarse tune | `smpl` Akai extension (`semitune`, `finetune`). There is no other way. |
| Start/end trim | `smpl` Akai extension (`playfrom`, `playto`), and/or `atem` `defaultSlice` |
| A loop | `smpl` with one loop record (and Akai extension `looptype` 2), and/or `atem` `defaultSlice` |
| Tempo | `meta` (`phrs` also sets it) |
| Key | `atem` (the only place) |
| Slices | `atem` (current), plus `slic` for older MPC software |
| Slices locked to the beat grid | `phrs` after the slices |

The scripts in [../examples/](../examples/) write and check all of these.

## How MPC walks the file

MPC reads the file front to back, one chunk header at a time, starting at byte 0. Rules that differ from a
generic RIFF reader:

1. **The `RIFF` size is not trusted.** MPC only rejects it if it is 0; it then reads chunks until the end of
   the file. (Files written by MPC itself understate the `RIFF` size, so your reader must not trust it
   either; see [What MPC writes](#what-mpc-writes).)
2. **The form type is not checked.** Anything after `RIFF`+size is accepted as `WAVE`.
3. **Unknown chunks** are skipped by their size, rounded up to even (the standard pad byte is honoured).
4. **Known chunks are not followed by a pad skip.** For `fmt `, `fact`, `data`, `smpl`, `atem`, `meta`,
   `slic`, `phrs` and `chsh`, MPC consumes exactly the bytes it parses (or the declared size) and does
   **not** skip a pad byte. If one of these has an odd size and another chunk follows it, every following
   chunk is misread. In practice:
   - make every MPC chunk even-sized (all fixed layouts are even; pad `atem`'s JSON yourself, see
     [atem-chunk.md](atem-chunk.md));
   - put `data` last, or make sure its size is even (8-bit mono and 24-bit mono can be odd).
5. **Some chunks are read by their own structure, not their declared size.** `slic`, `phrs` and `chsh` are
   read as header + *n* records, using *n* from inside the chunk; the declared size is ignored. A size that
   disagrees with the contents desynchronises the walk.
6. **Order matters** for the metadata chunks; see [Precedence](#precedence).
7. Reading stops cleanly when there are not enough bytes left for another chunk header. The **whole file is
   rejected** if:
   - there is no `RIFF` header, its size is 0, or there is no `fmt ` chunk;
   - the format is unsupported (see [audio-format.md](audio-format.md));
   - the `data` chunk is missing or empty;
   - an `atem` chunk has size 0;
   - a `phrs` chunk disagrees with the slice count (see [slic-and-phrs-chunks.md](slic-and-phrs-chunks.md));
   - the file ends in the middle of a chunk MPC parses (for example a truncated `smpl` at the end).
8. A **malformed `atem`** (JSON that does not parse) is ignored without error. A binary chunk whose declared
   size is smaller than its structure makes MPC read on into the next chunk.

There is no checksum and no version gate on the file as a whole.

## Precedence

Each chunk overwrites what earlier chunks set, in file order, with these specifics:

| Value | Sources, in the order they are applied | Result |
| --- | --- | --- |
| Root note | default 60; `smpl` `dwMIDIUnityNote`; then `smpl` Akai `orig_pitch` (if the extension is valid) | Last one wins |
| Tune | default 0; `smpl` Akai `semitune` + `finetune`/100 | Akai extension only |
| Tempo | default none (0); `meta`, `phrs`, `chsh` | Last in file order wins. MPC's own order puts `meta` after `phrs` |
| Key | `atem` only | - |
| Slice list | `atem` replaces the list; `slic` is skipped if `atem` was already read; `chsh` clears and replaces it | `atem` wins over `slic` in either order |
| Sample start/end/loop (the "default slice") | `atem` `defaultSlice`; `chsh` end; `smpl` (loop, Akai extension) | Last in file order wins; see below |
| Patched phrase flag | set by `phrs` or `chsh` | Not stored in `atem` |

The default slice needs care, because `smpl` always touches it:

- A `smpl` with a loop record **replaces** the whole default slice with start 0, loop start = loop start,
  end = loop end, then (if the Akai extension is valid) sets start, crossfade and tail from the extension.
- A `smpl` **always sets the loop mode** of the default slice: off unless a loop is enabled by the `smpl`
  chunk (see [smpl-chunk.md](smpl-chunk.md)).
- MPC writes `atem` *before* `smpl`, so in files written by MPC the `smpl` values are what is used. Both
  carry the same values, so this does not matter for MPC's own files; it matters if you write only one of
  them correctly.

If after all chunks the default slice is still all zeros, MPC sets it to start 0, loop start 0, end = last
frame, loop off.

None of the values is range-checked on load: an end beyond the last frame, a root note above 127 or a tune
outside ±24 semitones is taken as is. Tempo is the exception: it is clamped to 20-999 BPM.

## Frames and units

| Quantity | Unit |
| --- | --- |
| Start, end, loop start, slice positions | Sample frames from the first frame of `data`, 0-based |
| End | **Exclusive**: playback runs from start up to, but not including, end. MPC's own full-length end is frames - 1, so it does not play the very last frame |
| Root note | MIDI note number. 60 is the default |
| Tune | Semitones; resolution 0.01 (1 cent) |
| Tempo | BPM; the encoding differs per chunk (×1000 in `meta`, ×100 in `phrs`, ×1 in `chsh`) |
| Pulse positions | 960 pulses per quarter note (`atem`, `phrs`); 96 in legacy `chsh` |
| Bars | 4/4 bars; 4 quarter notes per bar |

MPC's own slices are written "linked": each slice's end equals the next slice's start, and the last slice
ends at the sample end. Because the end is exclusive, linked slices do not overlap. Write frames - 1 as the
end of a full-length sample, as MPC does.

## What MPC writes

MPC writes a WAV whenever it creates or re-saves sample audio: saving a project or a sample (see below),
exporting audio to WAV, sample edits that produce new audio, stem separation output, and other operations
that create new samples. All of them use the same writer, which always produces this layout:

```
RIFF <size> WAVE
  'fmt '  16 bytes, PCM (8/16/24-bit) or IEEE float (32-bit)
  'atem'  JSON (always)
  'slic'  only if the sample has slices
  'phrs'  only if the sample is a patched phrase and has slices
  'smpl'  always: one loop record + 34-byte Akai extension (version 3)
  'meta'  only if the tempo is not 0
  'data'
```

Writer quirks to allow for when reading MPC-made files:

- **The `RIFF` size is too small** by the sizes of the `atem` and `meta` chunks (header included). Verified
  on factory content written by MPC. Walk to end of file instead.
- `atem`'s size includes its pad byte (a NUL), so it is always even.
- `smpl` always has `cSampleLoops` = 1 and loop type 0 (forward), even when looping is off; on/off is in the
  Akai extension's `looptype`. Non-MPC software will see a loop in every MPC-written file. `cbSamplerData` is
  0 although 34 bytes of extension follow.
- An exported mixdown has an all-zero default slice, so its `smpl` loop is 0..0 and start/end are 0. MPC
  treats an all-zero region as "whole file" on load.
- 32-bit output is always IEEE float; MPC never writes 32-bit integer PCM, `WAVE_FORMAT_EXTENSIBLE` or a
  `fact` chunk.
- `chsh` and `AKF1` are never written.

## Saving and unknown chunks

MPC does **not** preserve chunks it does not understand. When it writes a sample it builds a new file from
the audio and its in-memory metadata, so `acid`, `inst`, `cue `, `LIST`, `bext`, `iXML` and any custom
chunks are dropped, and `smpl`/`atem` are regenerated.

When a project or sample is saved, an unmodified sample that is already saved at the target path is left
untouched. A sample saved to a different path (for example into a project's folder) or one that has been
edited is re-written. 32-bit integer PCM is re-written as 32-bit float.

## Interaction with programs and projects

- A program layer's `rootNote` of 0 means "use the sample's root note" (the one from `smpl`); any other value
  *n* overrides it with MIDI note *n* - 1. Playback pitch = note played - root + the sample's tune.
- A layer's `sliceIndex` 128 plays the sample's default region (the start/end/loop described above); 0-127
  select slices from the slice list.
- Program and project files also store a per-sample `metadata` object (tempo, root note, tune, key). On load
  MPC uses it only when the WAV supplied no tempo (tempo 0); in that case it takes all four values from the
  program/project instead of the WAV.

See [../../programs/](../../programs/) for those files.

## Auditioning non-audio files: `[Previews]`

Browsers audition a non-audio file `X.ext` (a program, kit, sequence...) by playing
`[Previews]/X.ext.wav` (or another supported audio extension) next to it. A preview is an ordinary audio file;
the metadata on this page is not needed. The convention is specified in
[../../expansions/docs/content-types.md#previews](../../expansions/docs/content-types.md#previews).

## Protected `.xwt` files

MPC also reads `.xwt` files: WAV files whose sample data is obfuscated, used for factory single-cycle
oscillator waveforms. They exist; they are out of scope for this SDK and third parties cannot produce them.

## Availability

The same reader and writer are used on MPC standalone hardware and MPC desktop software.

Factory files exist with both older and newer forms of the Akai chunks (for example with and
without the `atem` `version` field, or the tail of the Akai extension). MPC 3.11 and later read
both.
