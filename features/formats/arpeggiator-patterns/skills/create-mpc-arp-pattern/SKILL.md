---
name: create-mpc-arp-pattern
description: Create a custom pattern for the Akai MPC arpeggiator's Pattern mode - a small MIDI file (or .mpcpattern file) installed in the "Arp Patterns" folder. Use when asked to make, convert, name, install or troubleshoot custom MPC arpeggiator patterns, or to turn a riff, bass line or chord rhythm into an MPC arp pattern.
---

# Create a custom MPC arp pattern

Specification:
[file-format](../../docs/file-format.md) ·
[pattern-interpretation](../../docs/pattern-interpretation.md) ·
[install-locations](../../docs/install-locations.md).
Reference files: [../../examples/](../../examples/).

## What MPC takes from the file

Only three things: **note start times** (rhythm), **note pitches relative to 60** (transposition
from the held key), and the **loop length**. Note lengths, velocities, channels, tempo and
controllers are ignored. The **file name** is the pattern name.

**Accents cannot be written into a pattern.** Per-note velocity in the file is ignored; every note
gets the velocity chosen by the arpeggiator's velocity setting. Its **Accented** setting puts the
accent on notes that start exactly on a fixed boundary (every 4 quarter notes of played time when
the step size is shorter than a quarter note, otherwise every 2), not on the file's loud notes. If
asked for "a pattern with accents", say so, and point the user at the Accented setting. See
[Velocity](../../docs/pattern-interpretation.md#velocity).

## Workflow

1. Design the phrase as a list of notes with a start (in quarter notes) and a pitch.
   - Pitch 60 = the key the player holds. Use 60 + n for n semitones above, 60 − n below.
   - Write the rhythm for an arpeggiator step size of 1/16: one step = 0.25 quarter notes.
   - The pattern is not fitted to held chords. For chordal patterns pick fixed intervals (for
     example 0, 3, 7 for minor; 0, 4, 7 for major) and say so in the name.
   - Start the first note at 0. Keep the total to a whole number of beats, normally 4, 8 or 16.
   - Stay at or under 128 notes.
2. Choose the container:
   - **MIDI file** (default). Loop length = end of the last note rounded up to a whole quarter
     note. Make the final note end within the last beat of the loop.
   - **`.mpcpattern`** when the loop must end with a rest longer than a beat, or needs an exact
     length. Set `pattern.length` to the loop length in pulses (960 per quarter note). See
     [patterns](../../../patterns/docs/file-format.md).
3. Produce the file. For MIDI, write a spec and build it, running the tool from the repository
   root:

   ```json
   {"ppq": 480, "notes": [
       {"start": 0.0,  "length": 0.2, "pitch": 60},
       {"start": 0.25, "length": 0.2, "pitch": 72}
   ]}
   ```

   ```sh
   python3 features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/arp_pattern_tool.py \
       build spec.json "MyBrand-Octave Bounce.mid"
   ```

   Any other way of writing a type 0 or type 1 Standard MIDI File with a ticks-per-quarter-note
   division is equally valid (DAW export, a MIDI library).
4. Name the file `<Group>-<Name>.mid`:
   - start with a letter — leading digits and one following hyphen are stripped from the name;
   - make the resulting name unique, including against the factory names, which look like
     `Chord-…`, `Melodic-…` and `Bass-…` followed by a style and number;
   - the list is flat and sorted by name, so a shared prefix keeps a set together;
   - do not rename after release: projects reference patterns by name.
5. Check the file (below).
6. Install: copy into the user `Arp Patterns` folder for the platform (see the
   [user folder table](../../docs/install-locations.md#user-folder-put-custom-patterns-here)) and
   **restart MPC**.

## Validate

Run from the repository root:

```sh
python3 features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/arp_pattern_tool.py \
    check --strict "MyBrand-Octave Bounce.mid"
```

The tool (in this folder, standard library only) reads the file the way MPC does and prints the
display name, note count, semitone offsets, the first note starts in sixteenth steps and the loop
length. Exit status 0 means MPC will list the pattern; with `--strict`, any warning also fails.
Pass every file of a set in one run so that name collisions are caught. Confirm:

- [ ] `OK`, and the "shown in MPC as" name is the one intended, with no leading space.
- [ ] Loop length in quarter notes is the intended one (not one beat short or long).
- [ ] Semitone offsets include 0 (otherwise the held key is never played) and match the design.
- [ ] Note starts in sixteenth steps match the intended rhythm.
- [ ] No warnings about unmatched note-ons, more than 128 notes, notes at or after the loop
      length, a leading digit prefix, two files with the same pattern name, or varying
      velocities (MPC ignores them, so varying values suggest a wrong expectation).

MPC shows no error for a bad pattern file — it is just missing from the list — so run the check
before installing. A final test on MPC needs a restart after every file change.

## Pitfalls

- **Forgetting the restart.** Folders are scanned only at start-up.
- **Wrong folder.** Use the user `Arp Patterns` folder or an `Arp Patterns` folder at the root of
  an attached drive, not the factory folder; expansions are not scanned.
- **Writing in the song's key instead of around 60.** A pattern written around C2 (36) plays two
  octaves below the held key.
- **Expecting note lengths or velocities to carry over.** Gate comes from the arpeggiator's note
  length setting, velocity from its velocity setting.
- **Trailing silence in a MIDI file is lost** beyond the beat containing the last note end. Use
  `.mpcpattern` with an explicit `length`, or extend the last note.
- **`.mpcpattern` without a real `length`.** The "no length" value
  (`9223372036854775807`) is not usable here.
- **SMPTE-division MIDI files** are not supported; export with ticks per quarter note.
- **Names starting with digits** (`808 Bass.mid` becomes ` Bass`), and two files that reduce to the
  same name (one silently replaces the other).
- **Relying on arpeggiator swing** with patterns that have rests or chords: swing delays every
  second note by count. Bake swing into the note times instead.
