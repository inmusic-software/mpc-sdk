# Custom arpeggiator patterns

✅ Standalone · ✅ Desktop · ✅ Validator · ✅ Agent skill

MPC's arpeggiator has a **Pattern** mode that plays a stored phrase transposed to the key you
hold. The list of patterns is built from files on disk, so third parties and users can add their
own: drop a Standard MIDI File (or an MPC pattern file) into the `Arp Patterns` folder and restart
MPC. No manifest or registration is needed; the file name is the pattern name.

> [!IMPORTANT]
> **Velocity and accents do not come from the file.** Pattern mode ignores the velocity of every
> note in the file. All generated notes get one velocity from the arpeggiator's velocity setting;
> its **Accented** setting places accents at a fixed interval (every 4 quarter notes, or every 2
> when the step size is a quarter note or longer), not where the file has loud notes, so writing
> louder notes into the file does not make accents. See
> [Velocity](docs/pattern-interpretation.md#velocity).

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.11 or later |

## Quick start

1. Write a short phrase as a MIDI file, treating **middle C (note 60) as the key the player will
   hold** and writing the rhythm so it sounds right when a sixteenth note is one arpeggiator step.
   Or build one from a JSON note list, then check it. Run from the repository root:

   ```sh
   python3 features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/arp_pattern_tool.py build \
       features/formats/arpeggiator-patterns/examples/octave-bounce.spec.json "MyBrand-Octave Bounce.mid"
   python3 features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/arp_pattern_tool.py check \
       --strict "MyBrand-Octave Bounce.mid"
   ```

2. Copy the file to the user `Arp Patterns` folder in your MPC Documents folder; see
   [install locations](docs/install-locations.md#user-folder-put-custom-patterns-here) for every
   platform.
3. Restart MPC (patterns are scanned only at start-up).
4. In the arpeggiator settings choose mode **Pattern** and select `MyBrand-Octave Bounce`. Hold a
   key: the phrase plays from that key.

## Contents

| Path | What it is |
| --- | --- |
| [docs/file-format.md](docs/file-format.md) | Accepted file types, the exact MIDI subset MPC reads, file naming → pattern name, limits |
| [docs/pattern-interpretation.md](docs/pattern-interpretation.md) | How pitch, rhythm, note length, velocity, swing and loop length are derived when a pattern plays |
| [docs/install-locations.md](docs/install-locations.md) | Factory and user folders per platform, scan and refresh behaviour, troubleshooting |
| [examples/](examples/) | Ready-to-install example patterns and the note lists they were built from |
| [skills/create-mpc-arp-pattern/](skills/create-mpc-arp-pattern/) | Instructions for AI coding agents, plus `arp_pattern_tool.py` (build and check) |

## Next steps

- Read [pattern-interpretation.md](docs/pattern-interpretation.md) to see how pitch, rhythm and note length are derived when a pattern plays.
- [patterns](../patterns/README.md): the `.mpcpattern` format, which Pattern mode also accepts.
- [chord-progressions](../chord-progressions/README.md): chord sets for the pads, another way to ship playable musical content.
