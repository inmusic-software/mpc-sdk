# `atem`: JSON sample region, slices and key

An MPC-specific chunk holding UTF-8 JSON. It is the only place MPC stores a sample's **key**, and the
preferred place for its **slices**. MPC writes it into every WAV it saves.

## Chunk

| Offset | Size | Content |
| --- | --- | --- |
| 0 | 4 | `atem` |
| 4 | 4 | u32 size of the JSON text **including** one trailing NUL pad byte if the text length is odd |
| 8 | size | JSON text, then `00` if needed to make the size even |

Unlike standard RIFF, the pad byte is counted in the size. **The size must be even**: MPC reads exactly
`size` bytes and does not skip a pad byte, so an odd size misaligns every later chunk. A size of 0 makes the
whole file fail to load.

MPC writes the JSON indented with 4 spaces and `\n` line breaks. Whitespace is not significant. Text after the
JSON value must be whitespace or NUL.

## Schema (version 1, current)

```json
{
    "version": 1,
    "value0": {
        "defaultSlice": {
            "Start": 0,
            "End": 241048,
            "LoopStart": 0,
            "LoopMode": 1,
            "PulsePosition": 0,
            "LoopCrossfadeLength": -1,
            "LoopCrossfadeType": 0,
            "TailLength": 0.0,
            "TailLoopPosition": 0.5,
            "NumLoopRepeats": 0
        },
        "numBars": 2,
        "Num slices": 0
    },
    "value1": {
        "version": 1,
        "note": "A#",
        "scale": "Natural Minor"
    }
}
```

(From a factory file; `NumLoopRepeats` is written by current MPC software.)

### Top level

The top-level object has up to three members, read **by position**, not by name:

| Position | Name MPC writes | Content | Required |
| --- | --- | --- | --- |
| 1 | `version` | Integer. Read by name; MPC writes 1 | Yes for the current key format |
| 2 | `value0` | Slices object | Yes |
| 3 | `value1` | Key object | No: omit it when the sample has no key |

MPC locates `version` by name and then reads the next member as the slices object and the one after it as
the key, whatever they are called. Keep this order and these names.

If `version` is absent the file is treated as version 0 (legacy, see below). A `version` greater than 1 is
not rejected; it is treated like 1.

### Slices object (`value0`)

| Member | Type | Meaning |
| --- | --- | --- |
| `defaultSlice` | slice object | The sample's own region and loop (what a program layer with slice index 128 plays) |
| `numBars` | unsigned integer | Length in 4/4 bars, used to place slices on the beat grid. Default 2 |
| `Num slices` | unsigned integer | Number of slices that follow (note the space). 0-128; extra slices are dropped |
| `Slice 0` ... `Slice n-1` | slice object | Slices, looked up by these exact names |

### Slice object

| Member | JSON type | Meaning | Required |
| --- | --- | --- | --- |
| `Start` | integer | First frame | Yes |
| `End` | integer | End frame; playback stops before it (see [overview.md](overview.md#frames-and-units)) | Yes |
| `LoopStart` | integer | Loop start frame | Yes |
| `LoopMode` | integer | 0 off, 1 forward, 2 ping-pong, 3 reverse | Yes |
| `PulsePosition` | integer | Slice position on the beat grid, 960 pulses per quarter note. 0 for the default slice | Yes |
| `LoopCrossfadeLength` | integer | Loop crossfade in frames. MPC writes -1 when the loop leaves no room for one | Write it |
| `LoopCrossfadeType` | integer | 0 equal power, 1 linear | Write it |
| `TailLength` | number | Tail length, 0.0–1.0; 0 = no tail. See [Tail values](#tail-values) | Write it |
| `TailLoopPosition` | number | Tail loop position, 0.0–1.0; MPC default 0.5. See [Tail values](#tail-values) | Write it |
| `NumLoopRepeats` | integer | Loop repeats: 0 = loop for as long as the note plays; N = play the loop N times, then on to the end. Defaults to 0 if absent | Optional |

Members are looked up by name, so their order does not matter. Integer fields must be JSON integers (no
decimal point): a value such as `0.0` in an integer field fails that field. A missing or failed field is
not an error, but **the value MPC uses for it is then unspecified** (there is no default for fields other
than `NumLoopRepeats`), so always write every field. Values are not range-checked on load.

#### Tail values

A tail applies when the slice has no loop. MPC then ping-pongs over the last part of the slice and fades
it out. Both values are 0.0–1.0 and map to milliseconds on a square-law curve, which gives finer control
at low values:

| Field | Milliseconds |
| --- | --- |
| `TailLength` (fade-out time) | 4 + value² × 4996, so 4 ms to 5 s. 0 switches the tail off |
| `TailLoopPosition` (length of the ping-pong region at the end of the slice) | 4 + value² × 996, so 4 ms to 1 s. The default 0.5 gives about 253 ms |

MPC's own controls offer `NumLoopRepeats` from 0 to 1000 on desktop and 0 to 999 on the touch screen. A non-zero value lets the loop play even when the
pad is in one-shot mode, and switches the tail off.

### Key object (`value1`)

| Member | Type | Values |
| --- | --- | --- |
| `version` | integer | 1. **Required**: without it the note and scale are read as legacy integers |
| `note` | string | Exactly one of `A` `A#` `B` `C` `C#` `D` `D#` `E` `F` `F#` `G` `G#` (sharps only, case-sensitive) |
| `scale` | string | Exactly one of `Chromatic`, `Major`, `Natural Minor`, `Harmonic Minor`, `Pentatonic Major`, `Pentatonic Minor`, `Dorian`, `Phrygian`, `Lydian`, `Mixolydian`, `Aeolian`, `Locrian` |

An unrecognised note string is read as `A`; an unrecognised scale as `Chromatic`. Flats (`Bb`) are not
accepted here.

MPC knows further scales (Blues, Flamenco, Gypsy, Hungarian Gypsy, Persian, Major Bebop, Whole Tone) but cannot
store them in this chunk: it writes them as `Chromatic`. All factory content examined uses `Major` or
`Natural Minor`; prefer those.

## Version 0 (legacy, read only)

Files written by older MPC software have no `version` member and store the key as integers inside an extra
`value0` wrapper:

```json
{
    "value0": { "defaultSlice": { ... }, "numBars": 2, "Num slices": 0 },
    "value1": { "value0": { "note": 3, "scale": 1 } }
}
```

`note` is an index into `A, A#, B, C, C#, D, D#, E, F, F#, G, G#` (3 = C). `scale` is an index into this older
list: 0 Major, 1 Natural Minor, 2 Pentatonic Major, 3 Pentatonic Minor, 4 Blues, 5 Flamenco, 6 Persian,
7 Major Bebop, 8 Whole Tone, 9 Chromatic, 10 Dorian, 11 Phrygian, 12 Lydian, 13 Mixolydian, 14 Aeolian,
15 Locrian. Do not write this form.

## Error handling

| Problem | Result |
| --- | --- |
| JSON does not parse | Chunk ignored silently; a later `slic` is then used |
| Slices object malformed | Slices not taken (the chunk still counts as read, so `slic` is skipped) |
| Key object missing or malformed | No key; nothing else affected |
| Size 0 | File fails to load |
| Size odd | Following chunks misread |

## Precedence

- `atem` replaces the whole slice list **and** the default slice. A later `smpl` then overwrites the default
  slice again (MPC writes `atem` before `smpl`). See [overview.md](overview.md#precedence).
- Once `atem` has been read, any later `slic` is skipped. A `slic` before `atem` is overridden by it.
- `atem` does not carry tempo, root note, tune or the patched-phrase flag.
