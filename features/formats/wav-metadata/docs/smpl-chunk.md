# `smpl`: root note, tune, region and loop

The standard RIFF sampler chunk, plus an Akai extension appended after the loop records. MPC reads it from
any software and writes it into every WAV it saves.

## Layout

| Offset | Size | Type | Field | MPC reads | MPC writes |
| --- | --- | --- | --- | --- | --- |
| 0 | 4 | char[4] | `smpl` | | |
| 4 | 4 | u32 | chunk size | see below | 36 + 24 × loops + 34 |
| 8 | 4 | i32 | `dwManufacturer` | selects the Akai extension | `0x01000047` |
| 12 | 4 | i32 | `dwProduct` | no | `0x0000005E` |
| 16 | 4 | i32 | `dwSamplePeriod` | no | 1 000 000 000 / sample rate (ns, integer division) |
| 20 | 4 | u32 | `dwMIDIUnityNote` | **root note** | root note |
| 24 | 4 | i32 | `dwMIDIPitchFraction` | no | 0 |
| 28 | 4 | u32 | `dwSMPTEFormat` | no | 25 |
| 32 | 4 | i32 | `dwSMPTEOffset` | no | 0 |
| 36 | 4 | i32 | `cSampleLoops` | yes | 1 |
| 40 | 4 | i32 | `cbSamplerData` | no | 0 (even though the extension follows) |
| 44 | 24 × n | | loop records | first one only | one |
| 44 + 24n | 18-34 | | Akai extension | if manufacturer matches | 34 bytes, version 3 |

### Loop record (24 bytes)

| Offset | Size | Type | Field | MPC meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | i32 | `dwIdentifier` | Ignored. MPC writes 0 |
| 4 | 4 | i32 | `dwType` | 0 = forward, 1 = alternating (ping-pong), 2 = reverse; other values = loop off |
| 8 | 4 | i32 | `dwStart` | Loop start, frames |
| 12 | 4 | i32 | `dwEnd` | **Loop end, which MPC also uses as the sample end**; playback stops before this frame (see [overview.md](overview.md#frames-and-units)) |
| 16 | 4 | i32 | `dwFraction` | Ignored. MPC writes 0 |
| 20 | 4 | i32 | `dwPlayCount` | Number of loop repeats, the same value as `atem` `NumLoopRepeats`: 0 = loop for as long as the note plays (as in standard RIFF); N = play the loop N times, then on to the end. MPC writes the sample's loop-repeat setting |

### Loop repeats

The loop-repeat setting is ignored when the loop mode is off. Otherwise:

- **0** means no limit: the loop repeats for as long as the note plays, as in the RIFF standard. In a
  one-shot program a count of 0 means the loop is not used at all; a one-shot sample loops only if the
  count is not 0.
- **A positive count** limits the repeats. When they are used up, playback continues past the loop to
  the end of the sample.

The value is not range-checked on load. MPC's own control ranges from 0 to 1000 on desktop and 0 to 999
on the touch screen.

### Akai extension (34 bytes)

Present when `dwManufacturer` is `0x01000047` (also accepted: `0x00000047`) and at least 18 bytes remain after
the loop records MPC read. MPC reads up to 34 bytes; missing trailing fields are treated as 0.

| Offset | Size | Type | Field | Meaning | MPC writes |
| --- | --- | --- | --- | --- | --- |
| 0 | 1 | u8 | `version` | 1-9 valid; outside that range the extension is ignored. 2 adds crossfade, 3 adds tail | 3 |
| 1 | 1 | u8 | `sampletype` | Ignored | 0 |
| 2 | 1 | u8 | `orig_pitch` | Root note (MIDI). **Overrides `dwMIDIUnityNote`** | root note |
| 3 | 1 | i8 | `semitune` | Tune, whole semitones | integer part of tune |
| 4 | 1 | i8 | `finetune` | Tune, cents (-99..99) | fractional part × 100, truncated |
| 5 | 1 | i8 | `looptune` | Ignored | 0 |
| 6 | 2 | u16 | `looptype` | 0 = no loop, 1 = one shot, 2 = loop in release, 3 = loop until release. MPC: **≥ 2 = loop on**, 0-1 = loop off | 2 if looping, else 0 |
| 8 | 2 | u16 | `splitN` | Ignored | 0 |
| 10 | 2 | u16 | `playfrom_wL` | Sample start, low 16 bits | start & 0xFFFF |
| 12 | 2 | u16 | `playfrom_wH` | Sample start, high 16 bits | start >> 16 |
| 14 | 2 | u16 | `playto_wL` | Sample end, low 16 bits (frame index) | end & 0xFFFF |
| 16 | 2 | u16 | `playto_wH` | Sample end, high 16 bits | end >> 16 |
| 18 | 2 | i16 | `tempo` | Ignored | 0 |
| 20 | 4 | u32 | `loopCrossfadeLength` | Loop crossfade, frames (version ≥ 2) | crossfade length (0xFFFFFFFF when MPC holds -1) |
| 24 | 2 | u16 | `loopCrossfadeCurve` | 0 = equal power, 1 = linear (version ≥ 2) | curve |
| 26 | 4 | f32 | `tailLength` | Tail length (version ≥ 3) | tail length |
| 30 | 4 | f32 | `tailPosition` | Tail loop position (version ≥ 3) | tail position; default 0.5 |

The 18-byte minimum is the size up to (not including) `tempo`; older Akai products wrote that shorter form.
Factory files written by MPC contain both version 2 (32 bytes, no tail) and version 3 (34 bytes).

`tailLength` and `tailPosition` are the same values as `atem` `TailLength` and `TailLoopPosition`: 0.0–1.0,
mapped to milliseconds as described in [Tail values](atem-chunk.md#tail-values). MPC's defaults are 0.0 (no
tail) and 0.5. The crossfade length is in frames.

## How MPC applies it

In this order:

1. Root note = `dwMIDIUnityNote`.
2. If `cSampleLoops` > 0 and at least 24 bytes follow the header: read the **first** loop record and
   **replace** the sample's default region with start 0, loop start = `dwStart`, end = `dwEnd`; loop repeats =
   `dwPlayCount`. Loop is enabled.
3. If the Akai extension is present and `version` is 1-9:
   - start = `playfrom` (the loop start is moved up to the start if it was before it);
   - end = `playto` **only if `cSampleLoops` is 0** (with a loop, the end stays at the loop end);
   - loop enabled = `looptype` ≥ 2 (this replaces step 2's decision);
   - version ≥ 2: crossfade length (clamped to fit between the loop and the sample edges) and curve;
   - version ≥ 3: tail length and position;
   - tune = `semitune` + `finetune` / 100;
   - root note = `orig_pitch`.
4. Loop mode of the default region = forward / ping-pong / reverse from the first loop record's `dwType` if
   loop is enabled, otherwise **off**. This happens whenever an `smpl` chunk is present, so `smpl` always
   decides the loop on/off state of the default region.
5. Remaining bytes are skipped (no pad-byte skip; keep the chunk size even).

Not used: `dwProduct`, `dwSamplePeriod`, `dwMIDIPitchFraction`, SMPTE fields, `cbSamplerData`, the loop
`dwIdentifier` and `dwFraction`, every loop record after the first, and the extension's `tempo`.

## Consequences for files from other software

- A standard (non-Akai) `smpl` gives MPC the root note and the first loop. **The loop end becomes the sample
  end**, so audio after the loop (a release tail) is outside the sample's region when MPC loads it. Add the
  Akai extension with `cSampleLoops` > 0 if you need a different start; the end cannot be set past the loop end
  this way. Use `atem` for that only if `atem` comes after `smpl` (see [overview.md](overview.md#precedence)).
- `dwMIDIPitchFraction` is ignored, so fine tuning from other software is lost. Use the Akai extension.
- `cSampleLoops` > 1 with the Akai manufacturer ID: MPC reads the second loop record as the Akai extension.
  Write at most one loop when you include the extension.
- A `smpl` shorter than 36 bytes: MPC reads 36 bytes anyway and misreads the next chunk.
- Loop records are signed 32-bit; the Akai start/end are two unsigned 16-bit halves (max 4 294 967 295).

## Recommended form for third-party writers

To get exactly what you intend in MPC, and stay readable by other samplers:

| Case | `cSampleLoops` | Loop record | Akai extension |
| --- | --- | --- | --- |
| No loop | 0 | none | version 3, `looptype` 0, `playfrom` = start, `playto` = end |
| Looping | 1 | type 0/1/2, start = loop start, end = **sample end** | version 3, `looptype` 2, `playfrom` = start, `playto` = end |

Set `dwManufacturer` = `0x01000047` and `dwProduct` = `0x5E`: MPC itself does not check the product, but
older Akai samplers and MPCs require both values to accept the extension. Chunk size with one loop is 94
bytes, without a loop 70 bytes (both even).

Note that MPC's own files differ from the table in the "no loop" case: MPC always writes one loop record of
type 0 and signals "off" only through `looptype` 0.

## Example (from a factory file)

A 241 049-frame stereo sample, root note 60, no tune, no loop, full length:

```
73 6D 70 6C 5E 00 00 00   'smpl', size 94
47 00 00 01 5E 00 00 00   manufacturer 0x01000047, product 0x5E
93 58 00 00 3C 00 00 00   period 22675 ns, unity note 60
00 00 00 00 19 00 00 00   pitch fraction 0, SMPTE format 25
00 00 00 00 01 00 00 00   SMPTE offset 0, 1 loop
00 00 00 00               sampler data 0
00 00 00 00 00 00 00 00   loop: id 0, type 0
00 00 00 00 98 AD 03 00   start 0, end 241048
00 00 00 00 00 00 00 00   fraction 0, play count 0
03 00 3C 00 00 00         Akai: version 3, type 0, orig pitch 60, semi 0, fine 0, loop tune 0
02 00 00 00               looptype 2, splitN 0
00 00 00 00 98 AD 03 00   playfrom 0, playto 241048
00 00                     tempo 0
FF FF FF FF 00 00         crossfade length -1, curve 0
00 00 00 00 00 00 00 3F   tail length 0.0, tail position 0.5
```

(`looptype` 2 here with loop type 0 means a forward loop from 0 to the end is on.)
