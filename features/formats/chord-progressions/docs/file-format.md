# Progression file format

A progression is one JSON text file with the extension `.progression`. It holds an ordered list of
chords; each chord is a display name, a pad-colour role and a list of absolute MIDI note numbers.

A machine-readable version of this page is [progression.schema.json](progression.schema.json). The
schema is stricter than MPC's parser on purpose: a file that passes the schema always loads as
written. What the parser does with files that break the schema is described under
[Parser tolerance](#parser-tolerance).

## File

| Property | Value |
| --- | --- |
| Extension | `.progression` (lower case in every factory file) |
| Encoding | JSON text, UTF-8. Keep content ASCII where possible. |
| File name | Free. Convention: `<name>.progression`, where `<name>` equals the `name` field. MPC identifies a progression by the `name` field, never by the file name. |
| One file | Holds exactly one progression. |

## Structure

```json
{
    "progression": {
        "name": "SDK-Minimal Triads",
        "rootNote": "C",
        "scale": "Major",
        "recordingOctave": 2,
        "chords": [
            { "name": "C",    "role": "Root",   "notes": [48, 52, 55] },
            { "name": "Amin", "role": "Normal", "notes": [45, 48, 52] }
        ]
    }
}
```

The root value is an object with a single member, `progression`, whose value is the progression
object.

### Progression object

Write all five fields. None of them has a dependable default (see
[Parser tolerance](#parser-tolerance)).

| Field | JSON type | Allowed values | Meaning |
| --- | --- | --- | --- |
| `name` | string | Non-empty | The name shown in the progression list, and the progression's unique identity. A file whose name is empty is ignored. See [Name](#name). |
| `rootNote` | string | A note name: `A`–`G`, optionally followed by `#` or `b` | The key the chords are written in. Used only to work out how far to transpose when the user picks a different root note. See [Root note](#root-note). |
| `scale` | string | One of the [scale names](#scale-names) | The scale that goes with the progression. MPC switches the pad scale setting to this value when the progression is selected, and uses it to choose sharp or flat spelling for the chord names. It does not alter the notes. |
| `recordingOctave` | integer | `-2` to `8` | The octave the chords are written in, using MPC's octave numbering (MIDI note 60 is `C3`). See [Recording octave](#recording-octave). |
| `chords` | array of chord objects | At least one chord | The chords, in pad order. See [Chord object](#chord-object). |

### Chord object

| Field | JSON type | Allowed values | Meaning |
| --- | --- | --- | --- |
| `name` | string | A [chord name](#chord-names) | Label shown on the pad. It is a label only: MPC never derives notes from it and never checks it against `notes`. |
| `role` | string | `Root`, `Normal`, `AboveRoot`, `BelowRoot` | Selects the pad colour. See [Roles](#roles). |
| `notes` | array of integers | Each `0`–`127` | The MIDI notes sounded when the pad is played, at the progression's own `rootNote` and `recordingOctave`. |

## Name

- The name is displayed as written. Factory names follow the pattern `<Genre>-<Genre> <NN>` (for
  example `Jazz-Jazz 07`), but that is only a convention; the hyphen has no meaning to the loader.
- The list of progressions is sorted by name using natural ordering (case-insensitive, with digit
  runs compared as numbers, so `Pop 2` sorts before `Pop 10`). Names that differ only by letter
  case are separate entries.
- Names are unique. Loading a progression whose name is already in the list **replaces** the
  existing entry. A user file can therefore override a factory progression by reusing its name. Use
  a distinctive prefix to avoid doing that by accident.
- Projects remember the selected progression by name, not by content. Renaming a progression
  breaks that reference in existing projects.

## Root note

`rootNote` is a string, not a number.

| Written | Meaning |
| --- | --- |
| `A` `B` `C` `D` `E` `F` `G` | Natural notes |
| `A#` `C#` `D#` `F#` `G#` | Sharps (the spelling MPC itself writes) |
| `Bb` `Db` `Eb` `Gb` `Ab` | Flats, accepted as the enharmonic sharp |
| `B#` `E#` `Cb` `Fb` | Accepted as `C`, `F`, `B`, `E` |

The comparison ignores case and surrounding whitespace, and only looks at the first one or two
characters. Anything that does not start with a note letter is read as `C`.

## Scale names

Write the name exactly as below. Matching ignores case but nothing else: no extra spaces, no
abbreviations. An unrecognised name is read as `Major`.

| `scale` value | Treated as minor for chord-name spelling |
| --- | --- |
| `Chromatic` | no |
| `Major` | no |
| `Natural Minor` | yes |
| `Harmonic Minor` | yes |
| `Pentatonic Major` | no |
| `Pentatonic Minor` | yes |
| `Dorian` | yes |
| `Phrygian` | yes |
| `Lydian` | no |
| `Mixolydian` | no |
| `Aeolian` | yes |
| `Locrian` | yes |
| `Blues` | yes |
| `Flamenco` | no |
| `Gypsy` | yes |
| `Hungarian Gypsy` | yes |
| `Persian` | no |
| `Major Bebop` | no |
| `Whole Tone` | no |

The factory files use only `Major`, `Natural Minor` and `Pentatonic Minor`.

## Recording octave

MPC numbers octaves so that `octave = floor(midiNote / 12) - 2`: MIDI note 0 is `C-2`, 36 is `C1`,
48 is `C2`, 60 is `C3`, 127 is `G8`.

`recordingOctave` is the octave, in that numbering, that the chord data is considered to sit in. It
has two effects:

1. When the user selects the progression, MPC sets the pad **Start Octave** setting to
   `recordingOctave`.
2. The pads are transposed by `(Start Octave - recordingOctave) * 12` semitones (plus the root-note
   shift). Immediately after selection the two are equal, so the first set of pads plays the notes
   exactly as written.

Choose the octave that contains the chords' main root notes. The factory files use `1` to `4`,
most often `2`, with bass notes from MIDI 24 and top notes up to MIDI 84.

MPC does not check the range. Above `8`, the generated pads start beyond the top octave and no
chord pads are produced; below `-2`, the result is undefined. Stay inside the range.

## Chord names

A chord name is `<note><suffix>` or `<note><suffix>/<bass note>`.

| Part | Rule |
| --- | --- |
| `<note>` | The first character, plus the second character if it is `#`, `b` or `B`. Read with the same rules as [Root note](#root-note). |
| `<suffix>` | Everything after the note, up to the first `/`. Only ASCII letters and digits are kept; every other character is removed. The result is cut to **6 characters**. May be empty. |
| `<bass note>` | Optional. The text after the last `/`, read as a note name. If absent or empty it equals `<note>`. |

MPC parses the name into those three parts on load and rebuilds it for display. When the user
transposes the progression, `<note>` and `<bass note>` are transposed and respelled; the suffix is
shown unchanged. The `/<bass note>` part is shown only when it differs from `<note>`.

Consequences:

- The suffix is free text. `min`, `m`, `maj7`, `sus4`, `add9`, `dim`, `aug`, `7b9` are all fine.
  There is no vocabulary to match.
- Punctuation in a suffix is dropped: `7#9` is displayed as `79`, `m7(b5)` as `m7b5`, `6/9` is
  read as suffix `6` with bass note `9` (which is not a note, so it becomes `C`).
- Suffixes longer than 6 characters are truncated: `maj7sus4` is displayed as `maj7su`.
- A suffix cannot start with `b`, `B` or `#`, because that character is taken as part of the note:
  `Cb5` is read as the note C-flat (B) with suffix `5`.
- An empty or unparseable name is read as `C`.

Suffixes found in the factory files: (none), `m`, `min`, `maj7`, `maj9`, `min6`, `min7`, `min9`,
`min11`, `m6`, `m7`, `m7b5`, `min7b5`, `6`, `7`, `9`, `13`, `7b9`, `7b13`, `9b13`, `7sus2`,
`7sus4`, `9sus4`, `sus2`, `sus4`, `add9`, `add11`, `dim`, `dim7`, `aug`, `aug7`.

## Roles

| `role` | Pad colour |
| --- | --- |
| `Root` | Primary pad colour (the same colour MPC uses for root-note pads in the other pad note modes) |
| `Normal` | Secondary pad colour |
| `AboveRoot` | Tertiary pad colour |
| `BelowRoot` | Tertiary pad colour |

The value is case-sensitive; surrounding whitespace is ignored. Any other string is read as `Root`.

`role` only affects pad colour. Which pad counts as the start of the progression for bank layout is
always the **first chord in the array**, whatever its role (see [pad-mapping.md](pad-mapping.md)).

Every factory file marks the first chord `Root` and all others `Normal`. `AboveRoot` and
`BelowRoot` are accepted but unused by the factory content.

## Notes

- Notes are absolute MIDI note numbers, 0–127, with 60 = `C3`.
- Order within the array is not significant to the loader. Factory files list notes ascending.
- Factory chords contain 2 to 12 notes; most have 4 to 7.
- All notes of a chord are sent together when the pad is played.
- Duplicate note numbers within a chord are not removed by the loader (one factory chord has
  one); avoid them.

## Limits

| Item | Limit |
| --- | --- |
| Chords per progression | No limit in the loader. Factory files have 16 (one has 8). MPC's own "convert track to progression" command stops at 32. |
| Notes per chord | No limit in the loader. |
| `name` length | No limit in the loader. |
| Chord suffix length | 6 characters after filtering; longer suffixes are truncated. |
| File size | No explicit limit. |

MPC has 8 banks of 16 pads, so up to 128 chords can be reached; Force has 8 banks of 8, so 64.
With more than 16 chords, "banks start on root" behaves like continuous layout.

> **TODO:** how long a name fits in each product's UI.

## Parser tolerance

The file is read with a strict JSON parser and then mapped onto the fields above by name.

| Input | Result |
| --- | --- |
| Not valid JSON (including comments, trailing commas, an empty file) | File is ignored. |
| Root value is not an object | File is ignored. |
| `name` missing or empty | File is ignored. |
| Root member is not called `progression` | Still loads: MPC reads the **first** member of the root object, whatever its name. Always write `progression`. |
| More than one root member | Only the first is read. |
| Fields in a different order | Loads normally; fields are found by name. |
| Unknown extra fields | Ignored. |
| A progression field other than `name` is missing | No error; the file still loads. A missing `scale` is read as `Major` and missing `chords` as an empty list, but the value used for a missing `rootNote` or `recordingOctave` is **not defined**. Treat every field as required. |
| A chord field is missing | No error. A missing `name` is read as `C` and missing `notes` as an empty list; the value used for a missing `role` is **not defined**. |
| A field has the wrong JSON type (for example a number for `rootNote`, or a string for `recordingOctave`) | Not supported. The field is not read and the rest of the file may not load as written. |
| `notes` contains a non-integer such as `60.0` or `"60"` | Not supported; the chord's notes are not loaded reliably. Use plain integers. |
| Note outside 0–127 | Not rejected. After transposition each note is moved by whole octaves until it lies in 0–127. |
| Unknown `scale` | Read as `Major`. |
| Unknown `role` | Read as `Root`. |
| Unknown note name in `rootNote` or a chord name | Read as `C`. |
| `chords` empty | The progression loads and appears in the list but produces no playable pads. |

MPC reports none of these problems to the user. A file that is ignored simply does not appear in
the list, so validate files before installing them (see the checklist in the
[skill](../skills/create-mpc-progression/SKILL.md)).

## What MPC writes

MPC's **Convert To Progression** command (see
[locations-and-loading.md](locations-and-loading.md#creating-progressions-inside-mpc)) writes files
in exactly this layout, pretty-printed with one array element per line, sharps rather than flats,
and the file name `<name>.progression`.
