# Arpeggiator pattern files

A custom arpeggiator pattern is an ordinary note-sequence file placed in an `Arp Patterns` folder
(see [install-locations.md](install-locations.md)). There is no arpeggiator-specific container or
metadata: the file name supplies the name, and the notes supply the pattern.

## Accepted file types

| Extension (case-insensitive) | Format | Notes |
| --- | --- | --- |
| `.mid`, `.midi` | Standard MIDI File | The format used by all factory patterns. Only a subset is read, see below. |
| `.mpcpattern` | MPC pattern file (JSON) | See [patterns](../../patterns/docs/file-format.md). Lets you set the loop length explicitly. |

Files with any other extension are ignored. A file from which no events can be read (empty,
corrupt, wrong format) is skipped silently; it simply does not appear in the list.

## File name → pattern name

The name shown in MPC is derived from the file name only:

1. Remove the extension.
2. Remove a leading run of ASCII digits and, if present, one hyphen directly after it
   (regular expression `^[0-9]+-?`).

| File name | Name shown |
| --- | --- |
| `000-Chord-Chill Out 01.mid` | `Chord-Chill Out 01` |
| `Bass-Rhythm 01.mid` | `Bass-Rhythm 01` |
| `Custom-Octave Bounce.mpcpattern` | `Custom-Octave Bounce` |
| `808 Stabs.mid` | ` Stabs` (the leading `808` is stripped — avoid names that start with digits) |
| `2-Step.mid` | `Step` |

Rules and conventions:

- **The list is flat and sorted by name** (plain character-code order, so upper case sorts before
  lower case). The numeric prefix does *not* control ordering; it is discarded before sorting.
- **Categories are a naming convention only.** Factory patterns are named
  `<Category>-<Style> <NN>` with the categories `Chord`, `Melodic` and `Bass`, which makes each
  category sort together. MPC does not parse the category. Use your own prefix (for example
  `MyBrand-Arp 01`) to keep your patterns grouped.
- **Names must be unique.** Patterns are keyed by the displayed name. If two files produce the
  same name, the one read later replaces the earlier one. The user folder is read after the
  factory folder, so a user file can replace a factory pattern by using its name. Within one
  folder the read order is not defined, so never ship two files that map to the same name
  (`01-Foo.mid` and `Foo.mpcpattern` collide).
- Sub-folders are scanned too, but folder names are not part of the pattern name.
- Projects store the selected pattern **by name**. If a project refers to a name that is not
  installed, MPC falls back to the first pattern in the list. Renaming a published pattern file
  therefore breaks projects that use it.

## Standard MIDI File subset

MPC reads a MIDI file as follows. Anything not listed is ignored.

| Aspect | What MPC does |
| --- | --- |
| File format | Type 0 and type 1 are both accepted. |
| Time division | Must be **ticks per quarter note** (header division with the top bit clear). Any resolution is accepted and rescaled to 960 pulses per quarter note: `pulse = floor(tick × 960 / division)`. SMPTE division is not supported. |
| Tracks | Notes from **all tracks are merged** into one pattern. |
| Channels | Ignored. Notes on every channel are used. |
| Notes | A note-on (velocity > 0) is used only if a matching note-off (or note-on with velocity 0) for the same channel and key follows it in the same track. Unmatched note-ons are dropped. |
| Note start | Used (rescaled as above). |
| Note pitch | Used; see [pattern-interpretation.md](pattern-interpretation.md). |
| Note length | Used **only** to work out the loop length. |
| Note velocity | Read, but not used by the arpeggiator. |
| Tempo, time signature, key signature, track names, markers | Ignored. The pattern follows the arpeggiator's step size and the project tempo. |
| Control change, pitch bend, program change, aftertouch, SysEx | Ignored. |
| Loop length | End of the latest-ending note, rounded **up to a whole quarter note** (960 pulses). The end-of-track position is not used. |

Consequences of the loop-length rule:

- A MIDI pattern cannot end with more than (just under) one quarter note of silence. To loop a
  phrase with a longer trailing rest, either hold the final note to the end of the bar (note
  lengths are not used for playback) or use a `.mpcpattern` file with an explicit `length`.
- A pattern whose last note ends at beat 3.4 loops after 4 beats; one whose last note ends exactly
  at beat 4 also loops after 4 beats.

Minimum useful MIDI file: a type 0 file with one track containing note-on/note-off pairs and an
end-of-track meta event. Tempo and time-signature events are optional.

### Factory file conventions

The 80 factory patterns are type 1 files at 480 ticks per quarter note, 4, 8 or 16 quarter notes
long, with the notes written relative to middle C (note 60). Many are not strictly quantised
(played-in feel). None of this is required.

## `.mpcpattern` subset

When a pattern file is used as an arpeggiator pattern:

| Field | Use |
| --- | --- |
| `pattern.length` | **Loop length** in pulses at step size 1/16. Must be a positive real value (a whole number of quarter notes is recommended). Do not leave it at the "no length" value `9223372036854775807`. |
| Note events: `time` | Used. |
| Note events: pitch | Used. |
| Note events: length, velocity, probability, ratchet, modifiers, channel | Ignored. |
| Automation events | Ignored. A file with only automation events loads as a pattern that plays nothing. |

## Limits

- At most **128 notes** per pattern are played; further notes are dropped.
- Two notes with the same start time and the same pitch count as one.
