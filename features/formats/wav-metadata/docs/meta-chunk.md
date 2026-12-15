# `meta`: tempo

An MPC-specific chunk holding the sample's tempo. MPC writes it whenever the sample has a tempo (including
audio exports that embed the tempo); it is absent when the tempo is 0 ("no tempo").

| Offset | Size | Type | Field | Meaning |
| --- | --- | --- | --- | --- |
| 0 | 4 | char[4] | `meta` | |
| 4 | 4 | u32 | chunk size | 4 |
| 8 | 4 | u32 | tempo | BPM × 1000 (90000 = 90.000 BPM) |

Reading:

- BPM = value / 1000, then clamped to 20-999. **Do not write 0**: it is read as 20 BPM. Omit the chunk for
  "no tempo".
- Extra bytes after the first 4 are skipped (no pad-byte skip; keep the size even).
- Sets the tempo; a later `phrs` or `chsh` would override it, and it overrides an earlier one. MPC writes
  `meta` after `phrs`.
- Only the tempo is stored. Despite the name there are no other fields.

Example (90 BPM, from a factory file):

```
6D 65 74 61 04 00 00 00 90 5F 01 00   'meta', size 4, 90000
```

Tempo is not stored in `smpl` (the Akai extension's `tempo` field is ignored and written as 0) or in
`atem`. Tempo in `acid` chunks or in `LIST`/`cue ` labels is ignored; see
[ignored-chunks.md](ignored-chunks.md).

## How MPC uses the tempo

- **Pads and keygroups.** When the sample is assigned to layer 1, its tempo becomes the instrument's warp
  tempo (`tempo` in the program). With BPM lock on, MPC stretches the sample by warp tempo ÷ sequence tempo,
  so the loop follows the sequence.
- **Audio tracks.** A clip made from the sample takes the sample's tempo. With no tempo it takes the
  sequence tempo.
- **Previewing in the browser.** The preview is warped to the sequence tempo only when the file has a tempo.
- **No tempo (0 or no chunk).** MPC may detect one itself: for samples at least 1.3 seconds long, outside
  the factory content, when automatic BPM detection is on or the sample was made in MPC.
- **Patched phrases.** See [slic-and-phrs-chunks.md](slic-and-phrs-chunks.md#playback).
