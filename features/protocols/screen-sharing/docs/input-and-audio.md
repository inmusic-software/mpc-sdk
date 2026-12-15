# Screen sharing: input and audio

Both are optional extensions of the [wire protocol](wire-protocol.md). Framing, byte order and
login are described there.

## Input

A client may send input only if `ServerInit.inputCaps` is non-zero. An MPC advertises touch,
mouse and keyboard (`inputCaps` = `0x07`) whenever **Remote Screen** is on.

The MPC's **Allow Remote Control** setting is checked when each event arrives. While it is off,
the MPC still advertises input but silently discards every event. A client cannot tell from the
protocol whether its events are being used.

### Input message (`0x0C`, client to server)

| Field | Size | Meaning |
|---|---|---|
| `count` | u8 | Number of events, 0–64 |
| events | 8 bytes each | `count` of the structure below |

Each event:

| Field | Size | Meaning |
|---|---|---|
| `kind` | u8 | See the table below |
| `id` | u8 | Finger or button number, depending on `kind` |
| `x` | i16 | Horizontal position, or key code |
| `y` | i16 | Vertical position |
| `delta` | i16 | Wheel movement |

| `kind` | Name | `id` | `x`, `y` | `delta` |
|---|---|---|---|---|
| 0 | TouchDown | finger, 0–9 | position | unused |
| 1 | TouchMove | finger, 0–9 | position | unused |
| 2 | TouchUp | finger, 0–9 | position | unused |
| 3 | MouseMove | unused | position | unused |
| 4 | MouseDown | button: 0 left, 1 right, 2 middle | position | unused |
| 5 | MouseUp | button | position | unused |
| 6 | MouseWheel | unused | unused | detents; positive = up, away from the user |
| 7 | ReleaseAll | unused | unused | unused |
| 8 | KeyDown | unused | `x` = key code, `y` unused | unused |
| 9 | KeyUp | unused | `x` = key code, `y` unused | unused |

Positions are pixels of the **upright** picture, with the origin at the top left: the picture as
the user sees it after applying `ServerInit.viewRotation`. An MPC sends rotation 0, so they are
simply pixels of the transmitted frame.

Rules the server applies:

| Situation | Result |
|---|---|
| Payload length is not exactly `1 + 8 * count`, `count` above 64, or `kind` above 9 | The client is disconnected |
| Position outside the picture | Clamped to the picture |
| TouchMove or TouchUp for a finger that is not down | Ignored |
| More than 2000 events in a second (after a burst allowance of 500) | Excess events are dropped |
| Client disconnects while holding fingers, buttons or keys | The server releases them |

`ReleaseAll` lifts every finger, button and key the client holds. Send it when the viewer
window loses focus.

### How an MPC applies the events

| Event | Effect on the MPC |
|---|---|
| Touch | Delivered as a touch on the screen, as if a finger were on the panel. Finger `id` *n* becomes touch number *n* + 1; up to 10 simultaneous touches. |
| Mouse move and buttons | Delivered as a mouse pointer with the corresponding button state |
| Mouse wheel | Scrolls at the last mouse position. One detent scrolls a quarter of one notch of a local mouse wheel. |
| KeyDown | Delivered as one key press. See the key list below. |
| KeyUp | Ignored. Keys are pressed, not held, so there is no key repeat and no modifier state. |

### Keys

Key codes are **Linux input key codes** (`KEY_*` from `linux/input-event-codes.h`), not
characters. An MPC acts on these and ignores all others:

| Key code | Key |
|---|---|
| 1 | Esc |
| 2–11 | `1` `2` `3` `4` `5` `6` `7` `8` `9` `0` |
| 14 | Backspace |
| 15 | Tab |
| 16–25 | `q` `w` `e` `r` `t` `y` `u` `i` `o` `p` |
| 28 | Enter |
| 30–38 | `a` `s` `d` `f` `g` `h` `j` `k` `l` |
| 44–50 | `z` `x` `c` `v` `b` `n` `m` |
| 57 | Space |
| 102 | Home |
| 103 | Up |
| 104 | Page Up |
| 105 | Left |
| 106 | Right |
| 107 | End |
| 108 | Down |
| 109 | Page Down |
| 111 | Delete |

There is no Shift: letters always arrive in lower case, and punctuation cannot be typed. To
enter other text, operate the MPC's on-screen keyboard with touch or mouse events.

## Audio

Audio is off unless **both** sides opt in:

1. The MPC's **Share Audio** setting is on. The server then appends `audioCaps` to `ServerInit`.
2. The client sends `AudioControl` with `enable` = 1.

A client must not send `AudioControl` if `ServerInit` had no `audioCaps` byte.

### AudioControl (`0x0D`, client to server)

| Field | Size | Meaning |
|---|---|---|
| `enable` | u8 | 1 = start sending audio, 0 = stop |
| `codecMask` | u8 | Bit *n* set = the client can decode [audio codec](#audio-codecs) *n* |

The payload must be exactly 2 bytes.

The server picks the lossless codec if the client's mask includes it, otherwise PCM16, otherwise
ADPCM. If the mask has no codec the server offers, the client gets no audio and no error.

### AudioFormat (`0x0E`, server to client)

Sent before the first `Audio` message, and again whenever any field changes.

| Field | Size | Meaning |
|---|---|---|
| `sampleRate` | u32 | In Hz, 8000–384000. The MPC's own rate; nothing is resampled. |
| `channels` | u8 | 1–8. An MPC sends its main output. |
| `codec` | u8 | [Audio codec](#audio-codecs) of the `Audio` messages that follow |

### Audio (`0x0F`, server to client)

| Field | Size | Meaning |
|---|---|---|
| `position` | u64 | Number of frames since this stream began on the server, counting frames that were dropped |
| `frames` | u16 | Frames in this block, 1–8192 |
| `data` | rest of payload | Coded audio |

A frame is one sample for every channel. Samples are 16-bit signed. Every block can be decoded
on its own, so a client can skip a block and carry on.

If `position` is greater than the previous block's `position + frames`, the difference is the
number of frames the server dropped. A client should fade out and in across a gap rather than
cut, and should buffer a little (about 80 ms works) to absorb network jitter.

Audio shares the TCP connection with the picture. On a slow link the server drops audio blocks
rather than queueing them: once more than 128 KiB is waiting to be sent to a client, further
blocks for that client are discarded.

### Audio codecs

| Value | Name | `data` |
|---|---|---|
| 0 | PCM16 | `frames * channels` little-endian i16 samples, interleaved by channel |
| 1 | IMA ADPCM | Lossy, always 4:1. See below. |
| 2 | Lossless | Bit-exact, typically 1.3:1 to 2:1. See below. |

A client that wants the simplest implementation sends `codecMask` = `0x01` and receives PCM16
(about 1.5 Mbit/s for 48 kHz stereo).

**IMA ADPCM.** For each channel in turn, a 4-byte header: `i16` first sample, `u8` step index,
`u8` zero. Then 4-bit IMA ADPCM codes for the remaining `frames - 1` frames, interleaved by
channel, two codes per byte with the low nibble first.

**Lossless.** For each channel in turn:

| Field | Size | Meaning |
|---|---|---|
| `header` | u8 | See below |
| `length` | u16 | Size in bytes of this channel's data that follows |
| data | `length` | |

- If `header` is `0x80`: the data is `frames` raw little-endian i16 samples, and `length` is
  `frames * 2`. Any other value with bit 7 set is an error.
- Otherwise bits 4–5 are the predictor `order` (0–3) and bits 0–3 are the Rice parameter `k`.
  The data is `order` raw little-endian i16 warm-up samples, then one code per remaining sample.

The codes are a bit stream read from the **least significant bit** of each byte first:

1. Count 1-bits up to a 0-bit, to a maximum of 24. Call the count `q`.
2. If `q` is 24 (no terminating 0-bit is read): read 21 bits, least significant first, as `u`.
3. Otherwise: read `k` bits, least significant first, as `low`; `u = (q << k) | low`.
4. Residual `r = (u >> 1) ^ -(u & 1)`.
5. Sample = prediction + `r`, where the prediction from the previous samples `s1`, `s2`, `s3`
   (most recent first) is:

| `order` | Prediction |
|---|---|
| 0 | 0 |
| 1 | `s1` |
| 2 | `2*s1 - s2` |
| 3 | `3*s1 - 3*s2 + s3` |

A decoded sample outside −32768…32767, or a bit stream that does not end in the last byte of
`length`, means the block is corrupt.
