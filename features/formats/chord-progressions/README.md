# Progressions

✅ Standalone · ✅ Desktop · ✅ Validator · ✅ Agent skill

A progression is a set of ready-made chords that MPC lays out across the pads, one chord per pad,
when the pad note layout ("Pad Perform") is set to **Progressions**. MPC ships with 82 factory
progressions. A third party can add more by supplying `.progression` files: small JSON documents
that list each chord's label, pad colour and MIDI notes. No code is involved.

This is for sound designers, content creators and tool authors who want to ship chord sets with
their packs, or generate them from other formats (MIDI files, chord charts).

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.11 or later |

## Quick start

1. Copy [examples/SDK-Minimal Triads.progression](examples/SDK-Minimal%20Triads.progression) and
   edit it. Give it a new `name`; that is what appears in MPC.

   ```json
   {
       "progression": {
           "name": "SDK-Minimal Triads",
           "rootNote": "C",
           "scale": "Major",
           "recordingOctave": 2,
           "chords": [
               { "name": "C",    "role": "Root",   "notes": [48, 52, 55] },
               { "name": "Amin", "role": "Normal", "notes": [45, 48, 52] },
               { "name": "F",    "role": "Normal", "notes": [41, 45, 48] },
               { "name": "G",    "role": "Normal", "notes": [43, 47, 50] }
           ]
       }
   }
   ```

2. Check it. Run from the repository root:

   ```sh
   python3 features/formats/chord-progressions/skills/create-mpc-progression/validate_progression.py --strict "My Progression.progression"
   ```

   `error:` and (with `--strict`) `warning:` lines fail. `note:` lines never fail; they flag
   choices MPC does not depend on, such as a first chord that is not the tonic.

3. Install it in the user `Progressions` folder for your platform, or in a `Progressions` folder
   at the root of an SD card or USB drive. The paths are in
   [docs/locations-and-loading.md](docs/locations-and-loading.md#locations).

4. Restart the MPC software (or, on standalone, insert the drive). Open the pad note layout
   settings, choose **Progressions**, and pick the new name from the list.

Notes are plain MIDI note numbers with 60 = `C3`. MPC transposes the whole set when the user
changes root note or octave, and repeats it an octave higher on each following run of pads.

The chords can be in any order. Factory progressions start on the tonic, and that is a sensible
default, but MPC does not require it: the first chord is only where each pad bank starts when
banks are set to start on the root, and `rootNote` only sets the reference for transposition.

## Contents

| Path | What it is |
| --- | --- |
| [docs/file-format.md](docs/file-format.md) | The `.progression` file: every field, allowed values, chord-name rules, limits, parser tolerance |
| [docs/pad-mapping.md](docs/pad-mapping.md) | How chords are assigned to pads, transposed, labelled and coloured |
| [docs/locations-and-loading.md](docs/locations-and-loading.md) | Factory and user folders per platform, when MPC scans them, overriding and refresh behaviour |
| [docs/progression.schema.json](docs/progression.schema.json) | JSON Schema (draft 2020-12) for strict validation |
| [examples/](examples/) | Two hand-written progressions that load as-is |
| [skills/create-mpc-progression/](skills/create-mpc-progression/SKILL.md) | Instructions and a validator script for AI coding agents creating progressions |

## Next steps

- Read [pad-mapping.md](docs/pad-mapping.md) to see how chords are laid out on the pads, transposed and coloured.
- Read [file-format.md](docs/file-format.md) for every field and the chord-name rules.
- [arpeggiator-patterns](../arpeggiator-patterns/README.md): custom phrases for the arpeggiator.
