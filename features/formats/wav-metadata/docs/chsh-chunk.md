# `chsh`: legacy Chop Shop slices (read only)

A chunk from older Akai software ("Chop Shop") that stores slice points on a beat grid. Current MPC software
still **reads** it but never writes it. Use [`atem`](atem-chunk.md) + [`slic`](slic-and-phrs-chunks.md) +
[`phrs`](slic-and-phrs-chunks.md) for new files.

| Offset | Size | Type | Field | Meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | char[4] | `chsh` | |
| 4 | 4 | u32 | chunk size | 12 + 8 × (n + 1). **Not used by MPC when reading** |
| 8 | 4 | u32 | version | Not checked |
| 12 | 4 | u32 | n | Number of beats (slices) |
| 16 | 4 | u32 | tempo | Whole BPM; 999 = no tempo |
| 20 | 8 × (n + 1) | | beat records | n slice beats, then one end-of-phrase record |

Beat record (8 bytes):

| Offset | Size | Type | Field | Meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | u32 | beat_clock | Position at **96** pulses per quarter note |
| 4 | 4 | u32 | sample_position | Frame |

Reading:

1. The slice list is cleared.
2. Unless tempo is 999, the tempo is set to it (clamped to 20-999).
3. For each of the n beats: a new slice starts at `sample_position`, with pulse position `beat_clock` × 10
   (converting 96 to 960 PPQN). If a beat has the same `beat_clock` as the previous one, it moves the
   previous slice's start instead of adding a slice. Slices beyond 128 are discarded.
4. The extra final record gives the end of the phrase: its `sample_position` becomes the sample end, and its
   `beat_clock` × 10 / 3840 (rounded down) becomes the bar count.
5. Each slice's end is set to the next slice's start; the last slice ends at the phrase end.
6. The sample is flagged as a patched phrase.

MPC reads 12 + 8 × (n + 1) bytes, whatever the chunk size says.

MPC ignores `version` when reading.

> **TODO:** No `chsh` file from an older Akai product was available to check this layout against, and the
> meaning of `version` values in those products is unknown.
