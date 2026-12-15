# The MPC ecosystem

A high-level introduction to MPC for developers: what the products are, how they relate to each
other, how they got here, and what that means for anything you build. Start here, then go to the
detailed references:

- [mpc-models.md](mpc-models.md): every model, its hardware, and a capability matrix.
- [mpc-software-history.md](mpc-software-history.md): the MPC 1, MPC 2 and MPC 3 software
  generations, release by release.
- [project-structure-and-file-types.md](project-structure-and-file-types.md): what MPC saves and
  loads, and where user content lives.

**How to read this document**

- Statements that end in `*` come from general product knowledge and have not been checked against
  the MPC software. Confirm them against published Akai Professional material before relying on
  them.
- Everything else summarises the linked references.

## What MPC is

MPC is Akai Professional's family of music production instruments built around a 4 x 4 grid of
velocity-sensitive pads. You play samples and instruments from the pads, record them into a
sequencer, and arrange the result into a track. The name originally stood for MIDI Production
Center*.

Today "MPC" means two things at once:

- **The MPC software**: one application that runs on macOS and Windows, inside a DAW as a plugin,
  and on the embedded Linux computer inside standalone MPC hardware.
- **The MPC hardware**: standalone units that run that software on their own, and controllers that
  drive it on a computer.

The same software also runs Akai Force, a clip-launching
instrument with an 8 x 8 pad grid.

## Two eras: classic and modern

MPC history divides into two eras, and the line between them is the most important fact about
compatibility.

### The classic hardware MPCs (1988 to about 2012*)

The first MPC, the MPC60, appeared in 1988*. It was followed by a line of self-contained hardware
samplers and sequencers, including the MPC3000, MPC2000 and MPC2000XL, MPC1000, MPC2500, MPC4000,
MPC500 and MPC5000*.

Each classic MPC ran its own dedicated operating system and saved its own file formats. These
machines do not run the modern software, and nothing in this SDK applies to them directly.

### The modern MPC software (2012 onwards)

In 2012 Akai Professional replaced the dedicated operating systems with a single computer
application paired with a USB control surface*. From then on, every MPC has run the same software,
which has gone through three generations:

| Generation | Years | What defined it |
| --- | --- | --- |
| MPC 1 | 2012 to 2016* | Desktop software only, paired with USB controllers such as MPC Renaissance and MPC Studio |
| MPC 2 | 2017* to 2024 | The same software running standalone, on embedded Linux inside MPC X and MPC Live, as well as on the desktop |
| MPC 3 | 2023 onwards | A redesigned workflow and a new project format, on current standalone hardware and the desktop |

See [mpc-software-history.md](mpc-software-history.md) for the release-by-release detail.

## Where the modern ecosystem breaks from the past

There are three breaks. Each is one-way: newer software reads older files, but not the reverse.

### Break 1: classic hardware to modern software

This is the largest break. The modern software is a new application, not a continuation of the
classic operating systems.

- **Different file formats.** Modern MPC saves XML (MPC 1 and 2) or compressed JSON (MPC 3). The
  classic formats (`.pgm`, `.seq`, `.all`, `.aps`, `.snd`, `.prj` and others) are binary formats
  from individual machines.
- **Import only.** Current MPC can import many classic programs, sequences and samples from MPC60
  through MPC5000, but it never writes them. A few classic formats are recognised but no longer
  loaded. The exact list is in
  [project-structure-and-file-types.md](project-structure-and-file-types.md#23-legacy-formats-import-only).
- **Different musical model.** Classic machines had fixed track counts, banks of 64 pads and
  hardware-specific sample memory*. The modern software is a general-purpose production
  environment with audio tracks, plugins, effects racks and, from MPC 3, an arrangement.

### Break 2: one application everywhere (MPC 1 to MPC 2)

MPC 2 kept the MPC 1 file formats and musical model, so MPC 1 projects load. What changed was where
the software runs. From MPC 2 onwards the same application and the same files work on a computer
and on standalone hardware. A project saved on an MPC Live opens in the desktop software, and the
reverse. This is still true today, and it is why most of this SDK applies to both desktop and
standalone.

### Break 3: the MPC 3 redesign (MPC 2 to MPC 3)

MPC 3 is the break that matters most for anyone writing files today.

| Area | MPC 2 and earlier | MPC 3 |
| --- | --- | --- |
| Tracks and instruments | A track plays a program, and several tracks can share one program | Each track owns its instrument |
| Saved instruments | Program files (`.xpm`) | Track files (`.xtd`, `.xty` and others); `.xpm` still loads |
| Song structure | Song mode chains sequences | A linear arrangement, plus an optional Clip Matrix |
| Project format | `.xpj`, XML | `.xpj`, compressed JSON with a text header |
| Compatibility | — | MPC 2 projects are imported; MPC 3 projects cannot be opened in MPC 2 |
| Controllers | Every MPC controller | Current products only. MPC Renaissance, the original MPC Studio, MPC Studio Black, MPC Element and MPC Touch are not supported |

The project extension did not change, so an `.xpj` file can be in either format. MPC 3 checks the
content to tell them apart.

## The current product ecosystem

| Product | What it is | Runs the MPC software? |
| --- | --- | --- |
| MPC desktop software | The application for macOS and Windows, also available as a VST2, VST3, AAX and Audio Unit plugin for use inside a DAW | Yes, on the computer |
| MPC Beats | The free edition of the desktop software, an activation mode of MPC 3 since 3.10.0 | Yes, on the computer |
| Standalone MPCs, generation 1 platform | MPC X, MPC X SE, MPC Live, MPC Live II, MPC One, MPC One+, MPC Key 61, MPC Key 37 | Yes, on the unit |
| Standalone MPCs, generation 2 platform | MPC Live III, MPC XL | Yes, on the unit, with more processing power, pads that sense position, and USB audio to a computer |
| Controller | MPC Studio mk II | No; it controls the desktop software |
| Akai Force | Clip-launching instrument with 64 pads | Yes, the same software with its own firmware |

How the pieces connect:

- **Standalone.** A standalone MPC is a complete instrument, with no computer needed.
- **Controller mode.** Any standalone MPC can instead act as a USB controller and touchscreen for
  the desktop software, or for your own software through the Remote Screen SDK. See
  [Controller Mode](../features/protocols/controller-mode/README.md) and
  [Controller Mode remote screen](../features/protocols/controller-mode-screen/README.md).
- **In a DAW.** The desktop software runs as a plugin inside another DAW.
- **With Ableton Live.** Most standalone units can control Ableton Live through a dedicated mode.
  See [Ableton control mode](../features/protocols/ableton-live-control/README.md).
- **Shared files.** Projects, tracks, expansions and other content move freely between desktop and
  standalone.

MPC Sample, a separate compact sampler, runs a cut-down version of the MPC software and exchanges
files with it: MPC 3.8 and later load MPC Sample projects and can export a drum track for MPC
Sample.

## Where you can extend MPC

The modern ecosystem has several extension points, and each has a folder in [features/](../features/):

| You want to… | Extension point |
| --- | --- |
| Distribute sounds, kits, presets and projects | [Expansions](../features/formats/expansions/README.md) |
| Write MIDI, chords or rhythms that MPC loads | [Pattern files](../features/formats/patterns/README.md), [arpeggiator patterns](../features/formats/arpeggiator-patterns/README.md), [chord-progressions](../features/formats/chord-progressions/README.md) |
| Make a MIDI controller drive MPC | [MIDI controller scripting](../features/code/midi-controller-scripts/README.md), [MIDI Learn maps](../features/formats/midi-learn-maps/README.md) |
| Use the MPC's own controls to send MIDI to other gear | [MIDI control scenes](../features/formats/midi-control-scenes/README.md) |
| Produce samples that load with root note, loops, slices and tempo set | [WAV file metadata](../features/formats/wav-metadata/README.md) |
| Give a plugin a custom MPC screen and Q-Link layout | [Plugin skins](../features/code/plugin-ui/README.md) |
| Bring your own instruments and effects to standalone hardware | [MPC plugins](../features/code/plugins/README.md) |
| Run your own software from the MPC mode menu | [Launchers](../features/code/launchers/README.md) |
| Drive MPC's screens and pads from other software | [Ableton control mode](../features/protocols/ableton-live-control/README.md), [Controller Mode](../features/protocols/controller-mode/README.md), [Controller Mode remote screen](../features/protocols/controller-mode-screen/README.md), [Control-surface MIDI](../features/protocols/controller-mode-midi/README.md) |
| See and control a standalone MPC's screen remotely | [Screen sharing](../features/protocols/screen-sharing/README.md) |
| Read or generate projects and programs | [Project file format](../features/formats/projects/README.md), [program file format](../features/formats/programs/README.md) |

## What this means for developers

- **Target MPC 3.** Write MPC 3 formats, and test on a current release. Treat MPC 2 formats as
  input you may need to read, not output to produce.
- **Do not reuse classic MPC knowledge.** Descriptions of classic MPC file formats, pad banks or
  sequencer behaviour do not describe the modern software.
- **Desktop and standalone are close, but not identical.** Most file formats are shared. The
  differences are in processing limits, plugin hosting, folder locations and a few
  standalone-only features. Check each feature's availability table, and the capability matrix in
  [mpc-models.md](mpc-models.md#capability-matrix-for-developers).
- **Some standalone extension points are opt-in.** MPC plugins, launchers and unverified controller
  scripts need the user to switch on "Enhancements" in Preferences, and they are unsupported beta
  features.
- **Generation 1 and generation 2 hardware differ in power.** Generation 2 units allow more voices
  and more audio and plugin tracks (see
  [engine limits](mpc-models.md#engine-limits-by-platform)). Design for generation 1 if you need
  to reach every standalone MPC.

## Glossary

| Term | Meaning |
| --- | --- |
| Pad | One of the velocity-sensitive pads, usually in a 4 x 4 grid. Force has 8 x 8 |
| Q-Link | An assignable knob that controls a parameter |
| Program | In MPC 2 and earlier, the instrument a track plays: a drum kit, keygroup instrument, plugin, or MIDI or CV output |
| Track | In MPC 3, one instrument with its notes and mixer channel. Types are drum, keygroup, plugin, MIDI, CV and audio |
| Drum track / program | Plays a different sound on each pad |
| Keygroup track / program | Plays samples chromatically across a key range |
| Sequence | A section of music, a number of bars long, containing a pattern for each track |
| Clip Matrix | A grid of clips for launching loops live; optional on MPC, central on Force |
| Arrange | The MPC 3 linear timeline that places sequences and clips in song order |
| Expansion | A packaged collection of content that appears in the MPC browser |
| Standalone | MPC running on the hardware itself, without a computer |
| Desktop | The MPC application on macOS or Windows |
| Controller mode | A standalone MPC acting as a controller and screen for the desktop software |
| Enhancements | Opt-in, unsupported beta preferences on standalone hardware that enable several extension points |
| Generation 1 / generation 2 | The two standalone hardware platforms. Each has its own firmware image |
