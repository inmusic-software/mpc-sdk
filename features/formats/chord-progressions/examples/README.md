# Progressions — examples

| File | What it shows |
| --- | --- |
| [SDK-Minimal Triads.progression](SDK-Minimal%20Triads.progression) | The smallest useful file: four triads in C major (C, Amin, F, G), one `Root` chord and three `Normal` chords. Written at `recordingOctave` 2, so the first chord's root is MIDI 48 (`C2`). |
| [SDK-Minor Sixteen.progression](SDK-Minor%20Sixteen.progression) | A full 16-chord set in A natural minor, sized to fill a 16-pad bank. Chords 1–8 are the diatonic triads plus a slash chord; chords 9–16 are seventh and ninth versions. Uses all four roles, slash chords (`Amin/C`, `E7/G#`), a 6-character suffix (`min7b5`) and a `rootNote` other than C. |

Both files are hand-written for this SDK (they are not factory content), pass
[the validator](../skills/create-mpc-progression/validate_progression.py) and the
[schema](../docs/progression.schema.json), and load in MPC as-is. Their names start with `SDK-` so
they cannot replace a factory progression.

To try one, copy it to a location listed in
[../docs/locations-and-loading.md](../docs/locations-and-loading.md).
