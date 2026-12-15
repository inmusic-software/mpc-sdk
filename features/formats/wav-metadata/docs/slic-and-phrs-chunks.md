# `slic` and `phrs`: slices and patched phrases

## `slic`: slices (binary)

MPC writes `slic` whenever the sample has at least one slice, alongside the same slices in
[`atem`](atem-chunk.md). MPC reads `slic` only if no `atem` chunk has been read before it, so in practice it
is the fallback for files without `atem` (or with an `atem` that does not parse). Write both: `atem` for
current MPC software, `slic` for older software.

| Offset | Size | Type | Field | Meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | char[4] | `slic` | |
| 4 | 4 | u32 | chunk size | 6 + 14 × n. **Not used by MPC when reading** |
| 8 | 2 | u16 | version | MPC writes 1; not checked |
| 10 | 4 | u32 | n | Number of slice records |
| 14 | 14 × n | | slice records | |

Slice record (14 bytes):

| Offset | Size | Type | Field | Meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | u32 | start | First frame |
| 4 | 4 | u32 | end | End frame |
| 8 | 4 | u32 | loopStart | Loop start frame |
| 12 | 2 | u16 | loopMode | 0 off, 1 forward, 2 ping-pong, 3 reverse (16-bit only to keep the record even) |

Reading:

- MPC reads 6 + 14 × n bytes, whatever the chunk size says. Make the size exactly 6 + 14 × n.
- All n records are read; slices beyond 128 are discarded.
- The existing slice list is cleared first. The default slice (the sample's own region) is not in this chunk
  and is not changed.
- `slic` has no pulse positions: slices read from it have pulse position 0 unless a later `phrs` sets them.

Factory example (one slice, frames 0-7896, loop off):

```
73 6C 69 63 14 00 00 00   'slic', size 20
01 00 01 00 00 00         version 1, 1 slice
00 00 00 00 D8 1E 00 00   start 0, end 7896
00 00 00 00 00 00         loop start 0, loop mode 0
```

## `phrs`: patched phrase

Marks the sample as a *patched phrase*: a loop whose slices sit at fixed positions on a beat grid of
`numBars` bars at `tempo`. MPC writes it only for patched-phrase samples that have slices, directly after
`slic`.

| Offset | Size | Type | Field | Meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | char[4] | `phrs` | |
| 4 | 4 | u32 | chunk size | 10 + 4 × n. **Not used by MPC when reading** |
| 8 | 2 | u16 | version | MPC writes 1; not checked |
| 10 | 2 | u16 | numBars | Length in 4/4 bars |
| 12 | 2 | u16 | n | Number of slices. **Must equal the number of slices already read** |
| 14 | 4 | u32 | tempo | BPM × 100 (12000 = 120.00 BPM) |
| 18 | 4 × n | u32 | pulse positions | Position of each slice's start, 960 pulses per quarter note (1 bar = 3840) |

Reading:

- `phrs` must come **after** the chunk that supplies the slices (`atem` or `slic`). If n differs from the
  number of slices read so far, **the whole file fails to load**. An `phrs` before the slices therefore
  breaks the file unless n is 0.
- Sets the tempo (BPM = value / 100, clamped to 20-999), the bar count and each slice's pulse position, and
  flags the sample as a patched phrase.
- MPC reads 10 + 4 × n bytes, whatever the chunk size says.
- A later `meta` chunk overrides the tempo (MPC writes `meta` after `phrs`); write the same tempo in both.

The patched-phrase flag exists only through this chunk (or legacy [`chsh`](chsh-chunk.md)); it is not in
`atem`. Pulse positions are also stored in `atem` (`PulsePosition`), but only `phrs` makes MPC treat the
sample as a patched phrase.

Example: four equal slices over one bar at 160 BPM:

```
70 68 72 73 1A 00 00 00   'phrs', size 26
01 00 01 00 04 00         version 1, 1 bar, 4 slices
80 3E 00 00               tempo 16000 = 160.00 BPM
00 00 00 00 C0 03 00 00   pulses 0, 960
80 07 00 00 40 0B 00 00   pulses 1920, 2880
```

### Playback

A patched phrase plays slice by slice instead of as one stretch of audio:

- Each slice starts at its pulse position, timed to the sequence tempo, so the phrase follows tempo changes
  without time-stretching. When the layer plays in raw mode, the sample's own tempo is used instead.
- When the tempo is slower than the phrase, the gap after a slice is filled with a short reversed tail.
- The bar count sets where the phrase ends. If it is 0, MPC works it out from the last slice's pulse
  position, rounded up to a whole bar.
- Warp is switched off for a patched phrase, and the sample is always loaded into memory rather than
  streamed from disk. Assigning one as the first layer's sample switches the program's Warp off and
  resets the layer to the default slice.
