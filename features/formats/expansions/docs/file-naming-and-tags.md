# File naming, grouping and tags

MPC desktop derives structure from **file names**, not from folders. The manifest's `<separator>` says which
character splits a file name into parts:

```
Kick-808-Deep Boom.wav
└┬─┘ └┬┘ └───┬───┘
 │    │      └ display name (always the last part)
 │    └ part 2
 └ part 1
```

This drives two things on desktop: the tree in the expansion browser, and the tag filters in the media
browser. Standalone shows the folder as-is and ignores the separator.

## The separator

| Manifest | Behaviour |
| --- | --- |
| `<separator>-</separator>` | Names are split on `-`. This is what the factory content uses. |
| `<separator>` absent or empty | No grouping, no tags. Lists are flat. |
| No `Expansion.xml` at all | `-` is assumed. |

Use a **single character**. With a longer value the tree treats the whole string as one delimiter while the
tag parser treats each of its characters as a delimiter, and the two disagree.

Parts are **not trimmed**. Write `Kick-808-Deep Boom`, not `Kick - 808 - Deep Boom`: the second form
produces the parts `"Kick "`, `" 808 "` and matches no known tag.

If your display names need to contain the separator character, choose a different separator (for example
`_`) and use it consistently across the whole expansion.

## Grouping in the expansion browser

Within each category (Programs, Samples, ...) the name without extension is split at the first separator: the
part before it becomes a folder node, and the rest is processed again inside that node.

| File | Appears as |
| --- | --- |
| `Kick-808-Deep Boom.wav` | Samples > Kick > 808 > Deep Boom |
| `Kick-808-Sub Drop.wav` | Samples > Kick > 808 > Sub Drop |
| `Kick-Punchy.wav` | Samples > Kick > Punchy |
| `Riser.wav` | Samples > Riser |

## Tags in the media browser

Every part except the last is a candidate tag.

1. A part is dropped unless it is at least 2 characters long and is not purely digits. `808` is the one
   all-digit part that is kept. (So numeric prefixes such as `001-` are ignored.)
2. The part is replaced by its canonical spelling if it is a known alias (table below).
3. The part is placed in a tag level if it matches that level's vocabulary, ignoring case. Parts that match
   nothing go to **Other** and are still usable as filters.
4. Family tags are inferred from instrument tags (a `Kick` is also a `Drum`).

The first accepted part of a name is its **main tag**. The Plugin level only ever looks at the main tag, so
a plugin preset's plugin name must come first.

### Levels and vocabulary

Order of the levels is the order the filters are offered in.

| Level | Recognised tags |
| --- | --- |
| Type | `Kit`, `Melodic`, `Inst`, `Multi`, `Stem`, `Loop`, `Clip` |
| Genre | `Chilled Trap`, `EDM`, `Hiphop`, `R&B`, `Urban`, `Future Bass`, `FutureHouse`, `FutureBeat`, `House`, `Dubstep`, `Drum&Bass`, `Trap`, `Acoustic`, `Vintage`, `Reggae`, `Deep House`, `Tech House`, `Progressive House`, `Lofi`, `Trance`, `Garage`, `BoomBap`, `2Step`, `Mainroom`, `Progressive`, `Breakbeat`, `Grime`, `Blues`, `Soul`, `Gospel`, `Rock`, `Metal`, `Jazz`, `Classical`, `Techno`, `Ambient`, `Electronica`, `Trip Hop`, `Pop`, `Funk`, `Disco`, `Folk`, `World`, `Latin`, `Ragga`, `Reggaeton`, `Moombahton`, `Ibiza House`, `UK House`, `Soulful House`, `Riddim`, `Bass House`, `Nu Trance`, `Classic House`, `Electro House`, `Dancehall`, `Drum Machine`, `80s`, `Trap Soul`, `Jazz House`, `Garage House`, `Future Garage`, `Future`, `Jersey`, `Synth Pop`, `90s` |
| Plugin | `Bassline`, `DrumSynth`, `Electric`, `Fabric`, `FabricElectricPiano`, `FabricXL`, `Hype`, `Mellotron`, `Odyssey`, `OPx4`, `Organ`, `Solina`, `StageEP`, `StagePiano`, `StudioStrings`, `TubeSynth`, plus the first accepted part of every preset file (`.xpl`, `.fxp`, `.xfx`) found in any expansion |
| Instrument family | `Drum`, `Brass`, `Percussion`, `String`, `Woodwinds`, `Guitar`, `Bass`, `Piano`, `Keys`, `Organ`, `Synth`, `Synth Bass`, `Lead`, `Pad`, `Vocal`, `FX`, `Pluck`, `Poly`, `Talkbox`, `BuildUps`, `Stab`, `Stabs`, `Hits`, `Breaks`, `Scratches`, `Transitions`, `Music`, `Layer`, `Full` |
| Instrument | General: `Acoustic`, `Electronic`, `Other`. Percussion: `Kick`, `Snare`, `Rim`, `Hat`, `Cymbal`, `Tom`, `Toms`, `Crash`, `Ride`, `Splash`, `Bongo`, `Conga`, `Djembe`, `Cowbell`, `Shaker`, `Tamborine`, `Tambourine`, `Orchestral`, `Clap`, `Snap`, `Bells`, `Chimes`, `Darabuka`, `Gong`, `Tabla`, `Timbale`, `Triangle`, `Block`, `Marimba`, `Xylophone`, `Glockenspiel`, `Vibraphone`, `Celesta`, `Kalimba`, `Marching`, `Rainstick`, `808`. Brass: `Trombone`, `Trumpet`, `Tuba`, `French Horn`. Strings: `Bass`, `Cello`, `Violin`, `Viola`, `Ensemble`. Woodwinds: `Recorder`, `Bassoon`, `Clarinet`, `Flute`, `Oboe`, `Saxophone`. Guitar: `Acoustic`, `Nylon`, `Electric`. Bass: `Fretless`, `Slap`, `Fingered`, `Picked`, `Upright`, `Plucked`. Piano: `Upright`, `Grand`, `Digital`, `FM`, `Synth`, `Toy Piano`. Keys: `Electric Piano`, `Clavinet`, `Rhodes`, `Celesta`, `FM Piano`, `Harpsichord`, `Pianet`. Organ: `Vintage Organ`, `Digital Organ`, `Pipe Organ`, `Analogue Organ`. Synth bass: `Analogue Bass`, `Digital Bass`, `FM Bass`, `Additive Bass`, `Sub Bass`. Synth lead: `Monophonic`, `Sine`, `Saw`. Synth pad: `Slow Attack`, `Synth Choir`, `Synth Strings`. Voice: `Female`, `Male`, `Child`, `Choir`. FX: `Falls`, `Rise`, `Fills`, `Impacts`, `Blip`, `Sub` |
| Other | anything else |

A tag that exists in more than one level (`Acoustic`, `Bass`, `Organ`, `Electric`, `Synth` ...) is filed in
each non-Plugin level that lists it.

The vocabulary grows between MPC releases. A tag unknown to the user's version is not lost; it lands in
Other.

### Aliases

These spellings (case-insensitive) are rewritten before matching:

| Written | Becomes | | Written | Becomes |
| --- | --- | --- | --- | --- |
| `Loops` | `Loop` | | `Clips` | `Clip` |
| `Stems` | `Stem` | | `Drums` | `Drum` |
| `Perc` | `Percussion` | | `Strings`, `Synth Strings` | `String` |
| `Guit` | `Guitar` | | `RnB` | `R&B` |
| `Voice`, `Vox`, `Vocals` | `Vocal` | | `SFX` | `FX` |
| `Synth Lead` | `Lead` | | `Synth Pad` | `Pad` |
| `Synth Choir` | `Choir` | | `Riser`, `Risers` | `Rise` |
| `ClassicHouse`, `OrganicHouse` | `House` | | `NeoSoul` | `Soul` |
| `ChilledTrap`, `ChillTrap`, `Chill Trap` | `Chilled Trap` | | `Drill`, `Phonk` | `HipHop` |
| `FutureBass` | `Future Bass` | | `DeepHouse` | `Deep House` |
| `TechHouse` | `Tech House` | | `ProgressiveHouse` | `Progressive House` |
| `DnB`, `Drum & Bass` | `Drum&Bass` | | `ProgTechno` | `Techno` |
| `ClassicGarage` | `Garage` | | `Electro` | `Electronica` |
| `TripHop` | `Trip Hop` | | `High Hat`, `HighHat`, `HiHat` | `Hat` |
| `Orch` | `Orchestral` | | `Timbales` | `Timbale` |
| `Dance Hall` | `Dancehall` | | `DrumMachine` | `Drum Machine` |
| `BassHouse` | `Bass House` | | `IbizaHouse` | `Ibiza House` |
| `NUTrance` | `NU Trance` | | `SoulfulHouse` | `Soulful House` |
| `SynthPop` | `Synth Pop` | | `TrapSoul` | `Trap Soul` |
| `UKHouse` | `UK House` | | `ElectroHouse` | `Electro House` |

### Inferred family tags

An Instrument-level tag from one of these groups adds an Instrument-family tag:

| Instrument group | Adds |
| --- | --- |
| Percussion | `Drum` |
| Brass | `Brass` |
| Strings | `String` |
| Woodwinds | `Woodwind` |
| Guitar | `Guitar` |
| Bass, Synth bass | `Bass` |
| Piano | `Piano` |
| Keys | `Keys` |
| Organ | `Organ` |
| Synth lead | `Lead` |
| Synth pad | `Pad` |
| Voice | `Voice` |
| FX | `FX` |

## Recommended patterns

| Content | Pattern | Example |
| --- | --- | --- |
| Kit / program | `Kit-<Genre>-<Name>` | `Kit-Trap-Night Drive.xpm` |
| One-shot | `<Instrument>-<Qualifier>-<Name>` | `Snare-Acoustic-Tight Crack.wav` |
| Loop | `Loop-<Genre>-<Instrument family>-<Name>` | `Loop-House-Bass-Roller 124.wav` |
| Plugin preset | `<Plugin>-<Family>-<Name>` | `TubeSynth-Pad-Warm Sky.xpl` |

Factory plugin presets use the form `Number-Group-Folder-Preset.xpl`; the leading number is skipped by rule 1
above.

When tags change (you renamed files in an installed expansion), the desktop cache must be rebuilt - see
[folder-layout.md](folder-layout.md#files-mpc-writes-into-the-folder).
