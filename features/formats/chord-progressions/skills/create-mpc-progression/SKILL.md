---
name: create-mpc-progression
description: Create, convert or validate a custom Akai MPC chord progression file (.progression) for the pad Progressions mode. Use when asked to write an MPC progression, turn a chord chart or MIDI chords into one, install one on MPC desktop or standalone, or work out why MPC does not show one.
---

# Create a custom MPC progression

A progression is one JSON file, `<name>.progression`, listing chords as MIDI notes. MPC puts one
chord on each pad. MPC gives no error for a bad file; it just does not appear. So validate before
handing anything over.

Read first:

- [../../docs/file-format.md](../../docs/file-format.md) for fields, chord-name rules and parser
  tolerance.
- [../../docs/pad-mapping.md](../../docs/pad-mapping.md) if the request involves transposition,
  pad order or labels.
- [../../docs/locations-and-loading.md](../../docs/locations-and-loading.md) for install paths and
  refresh behaviour.

Start from [../../examples/SDK-Minimal Triads.progression](../../examples/SDK-Minimal%20Triads.progression).

## Workflow

1. **Settle the inputs.** You need: a progression name, the key (root note and scale), and the
   chords in pad order with a voicing for each. If the user gives only chord symbols, choose the
   voicings yourself and say so. Ask only if the key or the chord list is ambiguous.
2. **Choose the octave.** Pick `recordingOctave` so the chord roots sit around it. MPC octave
   numbering: `octave = floor(midiNote / 12) - 2`, so 36 = `C1`, 48 = `C2`, 60 = `C3`. Factory
   files mostly use `2`, with a bass note an octave below and upper notes up to about MIDI 84.
3. **Write the chords.** For each chord:
   - `notes`: absolute MIDI numbers, ascending, integers 0–127, written in the file's own key and
     octave. Do not pre-transpose for other keys; MPC transposes at play time.
   - `name`: `<note><suffix>` or `<note><suffix>/<bass>`. Suffix is letters and digits only, at
     most 6 characters.
   - `role`: `Root` for the first chord (and any chord you want in the primary colour), `Normal`
     for the rest. `AboveRoot` and `BelowRoot` give a third colour. Role only sets the pad colour.
4. **Order and count.** Pads follow array order; the set repeats an octave up after the last
   chord. Use 16 chords when you want one full 16-pad bank per octave. Keep the order the user
   gave (a ii–V–I starts on ii). If the user has not specified an order, put the tonic chord
   first, as every factory progression does. MPC does not require that: the first chord is only
   where each bank starts when banks are set to start on the root
   ([pad-mapping.md](../../docs/pad-mapping.md#bank-setting)), and `rootNote` only sets the
   reference for transposition.
5. **Name the file** `<name>.progression`, matching the `name` field. Use a distinctive prefix
   (for example the pack or author name) so it does not replace a factory progression such as
   `Pop-Pop 01`.
6. **Validate** (below), then install or tell the user where to put it.

## Validation checklist

Run the script from the repository root. It needs only Python 3:

```sh
python3 features/formats/chord-progressions/skills/create-mpc-progression/validate_progression.py --strict "<name>.progression"
```

It must print `ok` with no `error:` lines. `--strict` also fails on warnings. If a warning is
intended, run without `--strict` and be able to say why it is intended. `note:` lines never fail:
they point out departures from factory conventions that MPC does not depend on, such as a first
chord that is not the tonic or not in `recordingOctave`. Check each one is what you meant.
For schema-based tooling use [../../docs/progression.schema.json](../../docs/progression.schema.json).

Then confirm by inspection:

- [ ] The file is strict JSON: no comments, no trailing commas, UTF-8.
- [ ] The root object has exactly one member, `progression`.
- [ ] All five fields are present: `name`, `rootNote`, `scale`, `recordingOctave`, `chords`.
- [ ] `name` is non-empty, equals the file name without extension, and does not collide with a
      factory name.
- [ ] `rootNote` is a string such as `"C"`, `"F#"` or `"Bb"`, not a number.
- [ ] `scale` is spelled exactly as in the scale table (`"Natural Minor"`, not `"Minor"`).
- [ ] `recordingOctave` is an integer from -2 to 8 and matches where the chord roots actually sit.
- [ ] Every chord has `name`, `role` and a non-empty `notes` array of integers 0–127.
- [ ] Every `role` is exactly `Root`, `Normal`, `AboveRoot` or `BelowRoot` (case-sensitive).
- [ ] Every chord name's note matches a pitch class present in its `notes`, and slash-chord bass
      notes match the lowest note.
- [ ] No chord suffix is longer than 6 characters, contains punctuation, or starts with `b`.
- [ ] The first chord has role `Root`, and is the tonic of `rootNote` unless the user asked for
      another order (for example a ii–V–I). Either way, `rootNote` names the key the chords are
      written in.

## Installing

Install locations for macOS, Windows and standalone are in
[locations-and-loading.md](../../docs/locations-and-loading.md#locations): the user folder on
desktop, or a `Progressions` folder at the root of a drive on desktop or standalone. Progressions
inside an expansion are not loaded automatically.

Tell the user to restart the MPC software after copying; it does not watch the folder. On
desktop and standalone, connecting a drive loads its `Progressions` folder. The new progression is added to the list but is
not selected automatically.

Do not write into the factory folder, and do not copy files onto a user's machine or drive
without being asked to.

## Pitfalls

- **Silent failure.** Invalid JSON or an empty `name` makes the file vanish from the list with no
  message. Unknown `scale` becomes `Major`, unknown `role` becomes `Root`, unknown note names
  become `C`, also with no message.
- **Same name replaces.** Two files with the same `name` are one progression; the later one
  loaded wins, even over factory content.
- **Chord names are labels.** MPC never derives notes from a name. A wrong name plays the right
  notes with the wrong label; a right name with wrong notes plays wrong.
- **Suffix mangling.** `C7#9` shows as `C79`, `Cm7(b5)` as `Cm7b5`, `Cmaj7sus4` as `Cmaj7su`.
  `Cb5` is read as C-flat with suffix `5`. Pick a suffix of plain letters and digits that still
  reads correctly after those rules.
- **Sharps vs flats in the file do not control the display.** MPC respells note names from the
  selected key. `"A#maj9"` in a C major progression is shown as `Bbmaj9`.
- **Transposition direction.** The shift is computed from note positions counted from A, without
  folding to the nearest octave. A progression with `rootNote` C played in A drops 3 semitones;
  played in G# it rises 8. Keep voicings clear of MIDI 0 and 127 so notes do not wrap by octaves.
- **`recordingOctave` is not cosmetic.** Selecting the progression sets the pad start octave to
  it, and at that setting the notes play exactly as written. If it does not match where the
  notes really sit, the start octave MPC displays will not describe what the user hears.
- **Integers only.** `60.0` or `"60"` in `notes` is not read correctly.
- **Renaming breaks projects.** Projects store the progression's name. Changing `name` in a file
  that users already rely on orphans that reference.
