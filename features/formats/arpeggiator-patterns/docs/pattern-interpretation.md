# How the arpeggiator plays a pattern

Custom patterns are used when the arpeggiator's mode is set to **Pattern** (the other modes —
Arp, Note Repeat and Rhythm — use built-in shapes and cannot be extended with files). The pattern
is selected by name from the list built from the `Arp Patterns` folders.

While at least one key is held (or latched), the arpeggiator turns the selected pattern into a
looping note sequence as described below. The sequence is rebuilt whenever a key is pressed or
released or an arpeggiator setting changes.

## Pitch

- The **reference key** is the most recently pressed key that is still held.
- A pattern note of pitch `p` plays at `reference key + (p − 60)`.
  Pattern pitch **60 (middle C) is the held key**; 72 is an octave above it, 55 a fourth below.
- If the result is above 127 it is lowered by octaves until it fits; if below 0 it is raised by
  octaves.
- The pattern is **not** adapted to the chord being held. Holding several keys does not add
  voices or change intervals; only the reference key matters. Chord tones must be written into the
  pattern as fixed semitone offsets (the factory `Chord-` patterns are written this way).
- The arpeggiator's Octaves setting does not affect Pattern mode.

## Rhythm and tempo

Pattern times are scaled by the arpeggiator's step size:

```
played time (pulses) = pattern time (pulses at 960 PPQN) × step size in pulses ÷ 240
```

| Step size | Scale | A note written on a sixteenth-note grid plays every… |
| --- | --- | --- |
| 1/32 (120 pulses) | × 0.5 | thirty-second note |
| 1/16 (240 pulses) | × 1 | sixteenth note — the file plays as written |
| 1/8 (480 pulses) | × 2 | eighth note |
| 1/4 (960 pulses) | × 4 | quarter note |
| any other size | proportionally | e.g. a 160-pulse (sixteenth-triplet) step scales by × 0.667 |

Write patterns so that they sound right at step size 1/16. The file's own tempo is ignored;
playback follows the project tempo.

The pattern does not have to be quantised: note starts are used as written, so off-grid
(swung or played-in) timing is preserved and scaled.

### Swing

When the arpeggiator's swing is above 50 %, every **second note of the pattern in time order**
(the 2nd, 4th, 6th, …) is delayed by `step size × (swing − 0.5) × 2`. This is by note count, not
by grid position, so swing only behaves conventionally for monophonic patterns with a note on
every step. For patterns with rests or chords, leave arpeggiator swing at 50 % and write the swing
into the pattern.

## Note length

The lengths of the notes in the file are not used for playback. Every generated note lasts
`step size × note length setting`, limited to between 30 pulses and one pulse less than the step
size.

## Velocity

Velocities in the file are not used. Every generated note gets the same velocity, chosen by the
arpeggiator's velocity setting:

| Velocity setting | Velocity of pattern notes |
| --- | --- |
| As played, From first note | Velocity of the first key pressed (the key that started the current hold) |
| Full, 3/4, Half, 1/4 | That fixed level |
| Accented | Notes that start exactly on an accent boundary get the accent velocity, all others the non-accent velocity. The boundary is every 4 quarter notes (played time) when the step size is shorter than a quarter note, otherwise every 2 quarter notes. |

Accent and non-accent probability settings are applied to pattern notes on the same boundaries.

## Loop length

The sequence repeats after `loop length × step size ÷ 240`, where the loop length is:

- for MIDI files, the end of the latest-ending note rounded up to a whole quarter note;
- for `.mpcpattern` files, the `pattern.length` value.

Keep every note start below the loop length; notes at or beyond it are outside the loop.

## Summary: what in the file matters

| In the file | Effect in Pattern mode |
| --- | --- |
| Note start times | Rhythm (scaled by step size) |
| Note pitches relative to 60 | Transposition relative to the held key |
| End of last note (MIDI) / `length` (`.mpcpattern`) | Loop length |
| File name | Pattern name |
| Note lengths, velocities, channels, tempo, controllers | Nothing |
