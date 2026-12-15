# MPC pattern file format (`.mpcpattern`)

An MPC pattern file holds one list of sequencer events (notes, and optionally automation) with no
tempo, time signature, track or program information. It is a UTF-8 JSON text file.

| Property | Value |
| --- | --- |
| Extension | `.mpcpattern` (matched case-insensitively) |
| Encoding | JSON, UTF-8, no byte order mark |
| Time unit | pulses, **960 pulses per quarter note** (fixed; not stored in the file) |
| Velocity | floating point `0.0`–`1.0` (MIDI velocity ÷ 127) |
| Pitch | MIDI note number `0`–`127` |

## Top level

```json
{
    "pattern": {
        "length": 3840,
        "events": [ ... ]
    }
}
```

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `pattern` | object | yes | The event list. |
| `pattern.length` | integer | yes | Nominal length of the pattern in pulses. `9223372036854775807` (the maximum signed 64-bit value) means "no length set". See [How `length` is used](#how-length-is-used). |
| `pattern.events` | array of event objects | yes | The events. MPC sorts them by time on load; write them in ascending `time` order anyway. |
| `pattern.version` | integer | no | Version of the list object. MPC currently writes `2`. Absent means `0`. |
| `pattern.quantisation` | object | no | Only read when `pattern.version` ≥ 1. Written by MPC as `{"version": 1, "pulses": 0, "swing": 0.0, "strength": 1.0}`. Omit when authoring. |
| `pattern.numFilterTypes` | integer | no | Only read when `pattern.version` ≥ 2. Written by MPC; used only to rescale filter-type automation values between MPC versions. Omit when authoring. |

Keys are looked up by name, so their order inside an object does not matter. Unknown keys are
ignored.

## Event objects

Each event has a common header, then a body in one of two encodings. MPC accepts both on load:

- **Compact form** — short numeric keys (`"len"`, `"1"`, `"2"`, `"3"`, `"mod"`). This is the form
  written by earlier MPC versions and is the easiest to write by hand or generate.
- **Expanded form** — nested `note` / `automation` objects carrying every per-note setting. This is
  the form current MPC writes.

MPC decides per event: if the keys `"len"`, `"3"` and `"mod"` are all present and well-typed the
event is read as compact; otherwise it is read as expanded.

### Common header

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `version` | integer | no | Event object version. Absent means `0`. Current MPC writes `2`. **Changes the meaning of `type`** (below). |
| `type` | integer | yes | Event type, see table below. |
| `time` | integer | yes | Start time in pulses from the start of the pattern (≥ 0). Must be a JSON integer, not `960.0`. |
| `channel` | integer `0`–`15` | no | MIDI channel of the event. Only read when `version` ≥ 2. Default `0`. |

Event `type` values:

| Event | `type` when `version` is absent or `0` | `type` when `version` ≥ 1 |
| --- | --- | --- |
| Sequence automation | — | `0` |
| Track automation (includes MIDI CC, pitch bend, pressure) | `1` | `1` |
| Program automation | `0` | `2` |
| **Note** | **`2`** | **`3`** |
| Audio | `3` | `4` |

Audio events are not valid in a pattern file; MPC skips them. Events with any other `type` are
dropped. When `version` is absent or `0`, only the low 8 bits of `type` are used.

### Compact form

A note:

```json
{"type": 2, "time": 960, "len": 240, "1": 38, "2": 0.85, "3": 0, "mod": 0, "modVal": 0.5}
```

| Key | Type | Required | Note event | Automation event |
| --- | --- | --- | --- | --- |
| `len` | integer | yes | Note length in pulses | `0` |
| `1` | integer | yes | MIDI note number `0`–`127` | Automation parameter id |
| `2` | number | yes | Velocity `0.0`–`1.0` | Parameter value, normalised `0.0`–`1.0` |
| `3` | integer | yes | `0` | Note/pad the automation applies to; `256` when it is not tied to a note |
| `mod` | integer | yes | Per-note modifier selector, `0` = none. See below. | `0` |
| `modVal` | number | only if `mod` ≠ 0 | Modifier value `0.0`–`1.0`. Ignored when `mod` is `0`. | ignored |
| `prob` | integer | no | Probability the note plays, `0`–`100`. Default `100`. | ignored |
| `ratchet` | integer | no | Ratchet (retrigger) count `1`–`8`. Default `1`. Out-of-range values are clamped. | ignored |
| `articulation` | integer | no | Articulation index. Default `197` = "use the articulation assigned to the pad". | ignored |

`mod` values (compact form only): `1` Tuning (fine), `2` Cutoff, `3` Resonance, `4` Filter Env
Amount, `5` Pan, `6` Level, `7` Env Attack, `8` Env Decay, `9` Env Release, `14` Sample Layer,
`15` Sample Slice. The modifier named by `mod` is switched on for the note and set to `modVal`.
Use `0` unless you need a modifier.

Automation parameter ids usable for MIDI data on a track-automation event (`type` `1`):

| `"1"` | Meaning | `"2"` value |
| --- | --- | --- |
| `0`–`127` | MIDI continuous controller with that CC number | CC value ÷ 127 |
| `128` | Pitch bend | `0.0`–`1.0` |
| `129` | Channel pressure | pressure ÷ 127 |
| `130` | Program change | program ÷ 127 |
| `131` | Polyphonic aftertouch; the note number goes in `"3"` | pressure ÷ 127 |

Other ids refer to MPC's own track, program and sequence parameters. They are not part of this
specification: in files you generate, use only the ids above.

### Expanded form

```json
{
    "version": 2,
    "time": 960,
    "type": 3,
    "channel": 0,
    "selected": false,
    "muted": false,
    "invented": false,
    "note": {
        "version": 1,
        "note": 67,
        "velocity": 0.75,
        "length": 480,
        "probability": 50,
        "ratchet": 1,
        "articulation": 197,
        "modifierValue0": 0.5,  "modifierActiveState0": false,
        "...": "modifierValue1..15 and modifierActiveState1..15",
        "EnumCerealisationWrapper(selectedModifierType)": "Tuning (coarse)"
    }
}
```

Additional header keys:

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `selected` | boolean | yes | Written by MPC; not applied when a pattern is loaded. Use `false`. |
| `muted` | boolean | yes | Event is muted. |
| `invented` | boolean | yes | Internal flag. Use `false`. |

`note` object (when the event is a note):

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `version` | integer | yes, `1` | Without `"version": 1` the modifier keys below are not read. |
| `note` | integer `0`–`127` | yes | MIDI note number. |
| `velocity` | number `0.0`–`1.0` | yes | Velocity. |
| `length` | integer | yes | Note length in pulses. |
| `probability` | integer `0`–`100` | no | Default `100`. |
| `ratchet` | integer `1`–`8` | no | Default `1`. |
| `articulation` | integer | no | Default `197` (use pad-assigned articulation). |
| `modifierValue0` … `modifierValue15` | number `0.0`–`1.0` | yes | Normalised value of each per-note modifier. |
| `modifierActiveState0` … `modifierActiveState15` | boolean | yes | Whether each modifier is applied. |
| `EnumCerealisationWrapper(selectedModifierType)` | string | yes | Modifier shown as selected for the note. The key is literally this text. |

Modifier indices and their neutral values:

| Index | Name (string used for the selected modifier) | Neutral value |
| --- | --- | --- |
| 0 | `Tuning (coarse)` | 0.5 |
| 1 | `Tuning (fine)` | 0.5 |
| 2 | `Cutoff` | 0.0 |
| 3 | `Resonance` | 0.0 |
| 4 | `Filter Env Amount` | 0.0 |
| 5 | `Pan` | 0.5 |
| 6 | `Level` | 1.0 |
| 7 | `Env Attack` | 0.0 |
| 8 | `Env Decay` | 0.0 |
| 9 | `Env Release` | 0.0 |
| 10–13 | unused | 0.0 |
| 14 | `Sample Layer` | 0.0 |
| 15 | `Sample Slice` | 0.0 |

`automation` object (when the event is an automation event):

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `version` | integer | no | MPC writes `0`. |
| `note` | integer | yes | Same as compact `"3"`. |
| `value` | number | yes | Same as compact `"2"`. |
| `parameter` | integer | yes | Same as compact `"1"`. |

Key order and number formatting do not matter when MPC loads the file.

## How `length` is used

| Consumer | Use of `pattern.length` |
| --- | --- |
| Loading into a clip (browser, drag and drop) | **Ignored.** The clip length becomes the end of the last note, rounded up to a whole bar of the clip's time signature. |
| Arpeggiator Pattern mode (see [arpeggiator-patterns](../../arpeggiator-patterns/)) | Used as the loop length. Must be a real value, not the "no length" maximum. |

Always write the musically intended length (a whole number of bars, e.g. `3840` for one bar of 4/4)
so the file works in both places.

## Timing reference

| Duration | Pulses |
| --- | --- |
| Whole note / one 4/4 bar | 3840 |
| Half note | 1920 |
| Quarter note | 960 |
| Eighth note | 480 |
| Eighth-note triplet | 320 |
| Sixteenth note | 240 |
| Sixteenth-note triplet | 160 |
| Thirty-second note | 120 |

## Parser tolerance and errors

- The file must be syntactically valid JSON. If it is not, or it cannot be opened, **nothing is
  loaded and no error is shown** to the user.
- A missing or wrongly typed key does not abort the load: that field keeps its default
  (`time` 0, note 0, velocity 0.0, length 0, …) and reading continues. A malformed event therefore
  usually turns into a silent note at pitch 0 rather than an error. Validate before shipping.
- Integer fields must be JSON integers; `"time": 960.0` is treated as a wrong type. Number fields
  (`velocity`, values) accept integers or decimals.
- Note events with a pitch outside `0`–`127` must not be written; the pattern loader does not
  range-check them.
- `NaN` and `Infinity` are accepted by the JSON reader but have no defined meaning; do not use them.

## Minimal valid file

```json
{
    "pattern": {
        "length": 3840,
        "events": [
            {"type": 2, "time": 0, "len": 480, "1": 60, "2": 0.8, "3": 0, "mod": 0, "modVal": 0.5}
        ]
    }
}
```
