# Audio format: `fmt `, `data`, `fact`

## Supported WAV variants (reading)

MPC reads only the first 16 bytes of `fmt ` (`wFormatTag`, `nChannels`, `nSamplesPerSec`,
`nAvgBytesPerSec`, `nBlockAlign`, `wBitsPerSample`) and skips the rest of the chunk.

| `wFormatTag` | Bits per sample accepted | Decoded as |
| --- | --- | --- |
| `0x0001` PCM | 8, 16, 24, 32 | Integer PCM. 8-bit is unsigned (offset 128), the others signed |
| `0x0003` IEEE float | 32, 64 | Float |
| `0xFFFE` WAVE_FORMAT_EXTENSIBLE | 8, 16, 24, 32 | **Always integer PCM**: the SubFormat GUID, `wValidBitsPerSample` and `dwChannelMask` are not read |
| anything else (ADPCM, A-law, mu-law, MPEG...) | - | Rejected |

Other limits:

| Field | Accepted |
| --- | --- |
| `nChannels` | 1 or 2. Multichannel WAV files are rejected, not down-mixed |
| `nSamplesPerSec` | Any non-zero value |
| `wBitsPerSample` | As in the table above. 12-, 20-bit etc. must be stored in a 16/24-bit container with `wBitsPerSample` set to the container size |
| `nBlockAlign`, `nAvgBytesPerSec` | Not checked. MPC computes the frame size itself as channels × ceil(bits / 8) |
| `fmt ` size | At least 16 |

Consequences:

- **Do not write 32-bit float as `WAVE_FORMAT_EXTENSIBLE`.** It passes the format check and is then decoded
  as 32-bit integers, which plays as noise. Use format tag 3. 64-bit float is accepted only with tag 3.
- 24-bit audio in an extensible header with a PCM SubFormat works.
- RF64 / BW64 (64-bit sizes, `ds64` chunk) are **not supported**: the file does not start with `RIFF` and
  is rejected. Big-endian `RIFX` is rejected too.
- Compressed formats inside a WAV container are rejected.

## `data`

- The frame count is `data` size ÷ frame size (channels × ceil(bits / 8)), rounded down.
- The declared size must be accurate; MPC seeks past it without reading. A `data` size larger than the file
  is not detected at load time.
- MPC does not skip the pad byte after an odd-sized `data` chunk. Either put `data` last (as MPC does) or
  keep its size even. See [overview.md](overview.md#how-mpc-walks-the-file).
- If there are several `data` chunks, the last one wins.
- An empty `data` chunk, or none, makes the file fail to load.

## `fact`

Read (4-byte sample count, extra bytes skipped) and then ignored. Not needed for PCM or float.

## What MPC writes

| Field | Value |
| --- | --- |
| `fmt ` size | 16 (no `cbSize`) |
| `wFormatTag` | 1 (PCM) for 8, 16 and 24-bit; 3 (IEEE float) for 32-bit |
| `nBlockAlign` | channels × bytes per sample |
| `nAvgBytesPerSec` | `nBlockAlign` × sample rate |
| Channels | 1 or 2 |
| Bit depth when re-saving a sample | The bit depth of the source file. 32-bit integer sources are written as 32-bit float |

Integer output is saturated (clipped) to full scale; 8-bit output is unsigned.

**Do not ship 64-bit float WAV files.** MPC loads them, but when it re-saves such a sample it keeps
the 64-bit header while writing the audio as 16-bit data, so the saved file is broken. Use 32-bit
float (format tag 3) instead.

## Recommendations for sample-pack makers

- 16- or 24-bit PCM, or 32-bit float with format tag 3.
- 44.1 kHz or 48 kHz. (All factory WAVs examined are 44.1 kHz or 22.05 kHz.)
- Mono or stereo only.
- Plain `fmt ` (16 bytes) rather than extensible, unless your tool cannot avoid it.
- `data` last.
