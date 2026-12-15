---
name: create-mpc-pattern-file
description: Create or convert note data into an Akai MPC pattern file (.mpcpattern) - a JSON list of note events that MPC loads into a clip. Use when asked to generate a drum groove, bass line, melody or other MIDI phrase for MPC as a pattern file, to convert MIDI or other note data to .mpcpattern, or to inspect or repair an existing .mpcpattern file.
---

# Create an MPC pattern file

Specification: [../../docs/file-format.md](../../docs/file-format.md).
Load behaviour: [../../docs/loading-and-saving.md](../../docs/loading-and-saving.md).
Reference files: [../../examples/](../../examples/).

**Limits to tell the user:** a pattern stores no tempo, swing or time signature, and loading it
replaces the current clip's events. See [Limits](../../README.md#limits).

## Workflow

1. Pin down the musical content: length in bars, time signature, and for each note its start,
   duration, MIDI note number and velocity. For drums, ask which note numbers the target drum
   program's pads use; if unknown, say which mapping you assumed (for example General MIDI:
   36 kick, 38 snare, 42 closed hat).
2. Convert to file units:
   - time and length in pulses, 960 per quarter note (sixteenth = 240, 4/4 bar = 3840), as JSON
     integers;
   - velocity = MIDI velocity / 127, as a number from 0.0 to 1.0.
3. Write the file in the compact form unless per-note modifiers or MIDI channels are needed:

   ```json
   {
       "pattern": {
           "length": 3840,
           "events": [
               {"type": 2, "time": 0, "len": 240, "1": 36, "2": 1.0, "3": 0, "mod": 0, "modVal": 0.5}
           ]
       }
   }
   ```

   `"1"` = note number, `"2"` = velocity, `"len"` = note length, `"3"` = 0, `"mod"` = 0. Do not
   add a `"version"` key to compact events: with no version, a note is `"type": 2`.
4. Set `pattern.length` to the intended loop length in pulses, a whole number of bars.
5. Sort events by `time`. Name the file `<name>.mpcpattern`; the name (without extension) becomes
   the clip name in MPC.
6. Validate (below) and fix every error.

Generate the JSON with a script when there are more than a handful of notes; do not hand-type long
event lists.

## Validate

Run from the repository root:

```sh
python3 features/formats/patterns/skills/create-mpc-pattern-file/validate_mpcpattern.py --strict path/to/file.mpcpattern
```

The script (in this skill's folder, standard library only) exits 0 when the file is valid and prints the
event count, the end of the last note and any warnings. `--strict` makes warnings fail too; use
it. It warns when the last note ends after `length`, or in an earlier bar than `length`, because
either way the clip MPC makes is a different number of bars from `length` (bar counts assume 4/4).
Then check by eye:

- [ ] `OK` from the validator with `--strict`, no errors or warnings.
- [ ] Note count matches what you intended.
- [ ] "last note ends at" is not beyond `length`, and rounds up to the intended number of bars
      (MPC sets the clip length from the last note end, rounded up to a bar).
- [ ] Every `time` and `len` is an integer; every velocity is between 0 and 1 and above 0.
- [ ] The file is UTF-8 without a byte order mark.

MPC itself gives no feedback on a bad file, so this validation is the only check there is.

## Pitfalls

- **Event type depends on the event's `version`.** No `version` (compact form): note = `2`.
  `"version": 1` or higher (expanded form): note = `3`. Mixing these up turns notes into
  automation events.
- **Velocity is 0.0–1.0, not 0–127.** A velocity of `100` is out of range.
- **Pulses, not beats or ticks at another resolution.** Convert from a MIDI file with
  `pulses = ticks * 960 / file_ppq`.
- **Malformed files fail silently.** Invalid JSON loads nothing; a missing key leaves that field at
  its default (often a silent note at pitch 0). MPC still reports `Loaded <name>`.
- **Loading replaces the clip's contents** and sets its length from the last note end; the file's
  `length` is ignored for clips but is used by the arpeggiator, so always set it.
- **`"modVal"` is required when `"mod"` is not 0.** Keep `"mod": 0` unless a modifier is wanted.
- **No tempo, swing or time signature is stored.** Bake swing into note times if needed.
- For a pattern intended for the arpeggiator's Pattern mode, follow
  [arpeggiator-patterns](../../../arpeggiator-patterns/) instead: pitch 60 is the held key and
  note lengths and velocities are ignored there.
