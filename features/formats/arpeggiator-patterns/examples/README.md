# Arpeggiator pattern examples

Copy any of the pattern files into your user `Arp Patterns` folder
(see [../docs/install-locations.md](../docs/install-locations.md)) and restart MPC. They appear in
the arpeggiator's Pattern list under the names shown.

| File | Name in MPC | What it shows |
| --- | --- | --- |
| [Custom-Octave Bounce.mid](Custom-Octave%20Bounce.mid) | `Custom-Octave Bounce` | Minimal type 0 MIDI file (90 bytes): eight sixteenth notes alternating between the held key (60) and the octave above (72). Loop length 2 quarter notes. |
| [Custom-Minor Riff.mid](Custom-Minor%20Riff.mid) | `Custom-Minor Riff` | Sixteen sixteenth notes outlining a minor seventh chord over one bar, using semitone offsets 0, 3, 7, 10, 12 and 15 from the held key. Loop length 4 quarter notes. |
| [Custom-Stab And Rest.mpcpattern](Custom-Stab%20And%20Rest.mpcpattern) | `Custom-Stab And Rest` | Three notes in the first three sixteenths followed by silence. Uses the `.mpcpattern` format because its explicit `length` (1920 = 2 quarter notes) keeps the trailing rest, which a MIDI file cannot express. |
| [octave-bounce.spec.json](octave-bounce.spec.json) | — | Note list the first MIDI file was built from (input to `arp_pattern_tool.py build`). Not a pattern file; do not install it. |
| [minor-riff.spec.json](minor-riff.spec.json) | — | Note list the second MIDI file was built from. |

Rebuild and check (run from the repository root):

```sh
T=features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/arp_pattern_tool.py
E=features/formats/arpeggiator-patterns/examples
python3 $T build $E/octave-bounce.spec.json "$E/Custom-Octave Bounce.mid"
python3 $T build $E/minor-riff.spec.json "$E/Custom-Minor Riff.mid"
python3 $T check $E/*.mid $E/*.mpcpattern
```

All examples were written for this SDK; none is copied from MPC factory content.
