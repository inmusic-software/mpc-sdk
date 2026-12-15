# Pattern files (`.mpcpattern`)

✅ Standalone · ✅ Desktop · ✅ Validator · ✅ Agent skill

An MPC pattern file is a small JSON file containing a list of note (and optionally automation)
events with no tempo, track or program attached. MPC loads a pattern into the current clip, lists
patterns found inside expansions, and can use them as custom arpeggiator patterns. Third parties
can generate pattern files to ship drum grooves, bass lines and melodic phrases, or to move note
data between their own tools and MPC.

## Limits

- **No tempo, swing or time signature.** A pattern plays at the project's tempo. To get swing,
  write it into the note times. See [file-format.md](docs/file-format.md).
- **Loading replaces the clip.** Loading a pattern removes every event in the current clip, and
  sets the clip length from the last note, not from the file's `length` value. See
  [What loading does](docs/loading-and-saving.md#what-loading-does).

If a request asks for a tempo ("a groove at 90 BPM"), make the pattern and tell the user to set
the tempo in the project.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.11 or later |

## Quick start

1. Create `my-pattern.mpcpattern` containing:

   ```json
   {
       "pattern": {
           "length": 3840,
           "events": [
               {"type": 2, "time": 0,    "len": 480, "1": 60, "2": 0.8, "3": 0, "mod": 0, "modVal": 0.5},
               {"type": 2, "time": 960,  "len": 480, "1": 64, "2": 0.8, "3": 0, "mod": 0, "modVal": 0.5},
               {"type": 2, "time": 1920, "len": 480, "1": 67, "2": 0.8, "3": 0, "mod": 0, "modVal": 0.5}
           ]
       }
   }
   ```

   Times and lengths are in pulses at 960 per quarter note; `"1"` is the MIDI note number and
   `"2"` the velocity from 0.0 to 1.0.
2. Check it, running from the repository root:
   `python3 features/formats/patterns/skills/create-mpc-pattern-file/validate_mpcpattern.py --strict my-pattern.mpcpattern`
3. Put the file anywhere MPC's browser can reach (or inside an expansion folder).
4. In MPC select a drum, keygroup, plugin or MIDI track, browse to the file and load it. The
   current clip's events are replaced by the pattern.

## Contents

| Path | What it is |
| --- | --- |
| [docs/file-format.md](docs/file-format.md) | Field-by-field specification of the file, both event encodings, timing units, parser tolerance |
| [docs/loading-and-saving.md](docs/loading-and-saving.md) | Where MPC finds pattern files, exactly what loading does, how MPC exports them |
| [examples/](examples/) | Valid example files in both encodings |
| [skills/create-mpc-pattern-file/](skills/create-mpc-pattern-file/) | Instructions for AI coding agents, plus `validate_mpcpattern.py` |

## Next steps

- Read [file-format.md](docs/file-format.md) for both event encodings and the timing units.
- Ship patterns to users inside an [expansion](../expansions/README.md).
- Use a pattern as a custom arpeggiator phrase: [arpeggiator-patterns](../arpeggiator-patterns/README.md).
