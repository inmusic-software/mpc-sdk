# How a progression maps to the pads

This page describes what MPC does with a loaded progression: which chord lands on which pad, how
the chords are transposed, and how the pad labels are produced. The file fields referred to here
are defined in [file-format.md](file-format.md).

## Selecting a progression

Progressions are one of the pad note layouts ("Pad Perform" in the UI), alongside scales and
chords. With the layout type set to **Progressions**, the user picks one entry from the list of
loaded progressions.

When a progression becomes the current one, MPC:

- sets the pad **Scale** setting to the progression's `scale`;
- sets the pad **Start Octave** setting to the progression's `recordingOctave`;
- leaves the pad **Root Note** setting as it was.

The user can change all three afterwards. Changing the scale has no effect on the notes of a
progression; root note and start octave transpose it.

## Pad order

The chords are laid out in file order, then repeated one octave higher, and again, up to MPC's top
octave (octave 8):

```
pad index:  0 .. N-1      N .. 2N-1        2N .. 3N-1       ...
chord:      1 .. N        1 .. N           1 .. N
transpose:  +0            +12 semitones    +24 semitones
```

`N` is the number of chords. Pad index 0 is the first pad of the first bank; later pads continue
through the pad banks.

With 16 chords and a 16-pad bank, each bank holds the whole progression and each following bank is
the same progression an octave up. This is how nearly all factory progressions are built.

A bank has 16 pads on every MPC, and at most 128 pads (8 banks) are generated. On Force the bank
is as wide as the active pad area, so 8 pads on the 8 x 8 grid.

### Bank setting

The pad layout's **Banks** setting is applied after the chords are laid out:

- With banks set to start on the root note, each bank is arranged to begin with the first chord of
  the progression. The first chord of the `chords` array is always the one treated as the root for
  this purpose, regardless of its `role`.
- If the progression has more chords than there are pads in a bank, that setting cannot be
  honoured and the pads simply continue from one bank into the next.

## Transposition

Every note of every chord is shifted by the same number of semitones:

```
transpose = (startOctave - recordingOctave) * 12 + rootShift + 12 * repetition
```

- `startOctave` is the current Start Octave setting, `recordingOctave` comes from the file.
- `repetition` is 0 for the first pass through the chords, 1 for the second, and so on.
- `rootShift` depends on the Root Note setting and the file's `rootNote`:

```
index:  A=0  A#=1  B=2  C=3  C#=4  D=5  D#=6  E=7  F=8  F#=9  G=10  G#=11
rootShift = index(selected root) - index(rootNote)
```

The indices start at **A**, and the difference is not folded to the nearest direction, so
`rootShift` ranges from -11 to +11. For a progression written with `"rootNote": "C"`:

| Selected root | A | A# | B | C | C# | D | D# | E | F | F# | G | G# |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rootShift` | -3 | -2 | -1 | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 |

So a C progression played in A sounds a minor third lower, and played in G sounds a fifth higher.
A progression written with `"rootNote": "A"` only ever transposes upward (0 to +11).

After transposition, each note is brought into the MIDI range independently: a note of 128 or more
is lowered by octaves, a note below 0 is raised by octaves. At the extremes this changes the
voicing of a chord, so keep written notes away from the ends of the range if the progression is
meant to be transposed.

## Pad labels

The label for a pad is rebuilt from the parsed [chord name](file-format.md#chord-names):

```
<transposed note><suffix>            when the bass note equals the chord note
<transposed note><suffix>/<transposed bass note>   otherwise
```

Sharps or flats are chosen from the selected root note and the progression's scale, not from the
spelling in the file:

1. If the scale counts as minor (see the table in
   [file-format.md](file-format.md#scale-names)), the selected root is first replaced by its
   relative major.
2. Roots A, B, D, E, F# and G give sharp spellings (`A#`, `C#`, `D#`, `F#`, `G#`).
3. Roots A#/Bb, C, C#/Db, D#/Eb, F and G#/Ab give flat spellings (`Bb`, `Db`, `Eb`, `Gb`, `Ab`).

Example: a file in C major containing a chord named `A#maj9` is displayed as `Bbmaj9` while the
root is C, because C major is spelled with flats.

The label is the same in every octave repetition; it carries no octave number.

## Pad colours

The pad colour comes from each chord's `role`: `Root` uses the layout's primary colour, `Normal`
the secondary colour, `AboveRoot` and `BelowRoot` the tertiary colour.

The actual colours depend on the product and theme; do not rely on particular ones.
