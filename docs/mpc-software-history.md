# MPC software history

The MPC software has had three major generations. This document describes what changed between
them and lists the point releases that matter most to SDK users: file-format changes,
compatibility between generations, and the releases in which extension points first appeared.

For the hardware each generation runs on, see [mpc-models.md](mpc-models.md).

**How to read this document**

- Unmarked statements have been verified.
- Statements that end in `*` come from general product knowledge and have not yet been verified;
  check them against published release notes.
- Years are approximate and are not official release dates.

## Generations at a glance

| | MPC 1 | MPC 2 | MPC 3 |
| --- | --- | --- | --- |
| Era | 2012 to 2016* | 2017* to 2024 | 2023 onward (desktop left beta at 3.10.0) |
| Last release | 1.9* | 2.15.1 | Current |
| Runs on | Computer only* | Computer, and standalone hardware | Computer, and standalone hardware |
| Hardware | MPC Renaissance, Studio, Element, Studio Black, Touch* | All of the MPC 1 controllers, plus MPC X, Live, One, Live II, One+, Key 61, Key 37, Studio mk II | Current products only (see [mpc-models.md](mpc-models.md)) |
| Musical model | Sequences of tracks; each track plays a program | As MPC 1, plus audio tracks and clip programs* | One instrument per track; sequences, an optional Clip Matrix, and a linear arrangement |
| Project file | `.xpj`, XML | `.xpj`, XML | `.xpj`, JSON with a text header, usually gzip-compressed |
| Reads older projects | n/a | Reads MPC 1 projects | Imports MPC 2 projects (one-way) |

Force firmware runs the same software. Force used 3.x version numbers from 2019, long
before MPC did, so **MPC 3 for MPC hardware and desktop starts at 3.4**. Version numbers 3.0 to
3.2 are Force-only firmware releases.

## MPC 1.x: the controller era

MPC 1 was desktop software for macOS and Windows that paired with a USB control surface: first MPC
Renaissance and MPC Studio, later MPC Element, MPC Studio Black and MPC Touch*. There was no
standalone hardware*.

What current MPC software still carries from this generation:

- The XML project and program formats (`.xpj`, `.xpm`) date from MPC 1 and carry a `Version`
  element with `File_Version` and `Application_Version` children.
- Before 1.7, a program stored its own mute, volume and pan. From 1.7 this mixer state belongs to
  the track. The MPC 2 loader still converts older files.
- 1.8.1 extended the sequence file format.
- Through 1.8, MPC Renaissance pads used a fixed table of five colours. Later releases drive the
  pads with red and green levels.

General knowledge of notable releases*:

| Release | Notable changes |
| --- | --- |
| 1.0 (2012)* | First release, with MPC Renaissance and MPC Studio* |
| 1.5 (2013)* | Workflow update for the original controllers* |
| 1.7 (2014)* | MPC Element support; mixer state moved from programs to tracks (the second half is verified) |
| 1.8 (2015)* | MPC Studio Black support* |
| 1.9 (2015)* | MPC Touch support, with the first touchscreen interface* |

## MPC 2.x: standalone hardware

MPC 2.0 arrived with MPC X and MPC Live, the first units to run the software on their own embedded
computer*. The same application also ran on macOS and Windows, where a standalone unit could act
as its controller ("controller mode").

Headline changes from MPC 1*:

- Standalone operation on embedded Linux hardware.
- Audio tracks, with real-time time-stretch and pitch-shift.
- Clip programs for launching loops.
- A redesigned desktop interface alongside the touch interface.

MPC 2 kept the MPC 1 musical model: a project holds sequences, a sequence holds tracks, and a
track plays a program. Programs are files in their own right (`.xpm`), as are sequences (`.sxq`).

### Notable MPC 2 releases

| Release | Year | Notable changes |
| --- | --- | --- |
| 2.0 | 2017* | New generation; standalone MPC X and MPC Live; audio tracks; clip programs |
| 2.1 | 2018* | Envelope attack of 0 became a true 0 ms (was about 1 ms); older files are adjusted on load |
| 2.2 | 2018* | Automation parameter numbering for insert effects and plugins changed; files saved by earlier versions are converted on load |
| 2.3 | 2018* | First built-in synth instruments (TubeSynth, Bassline, Electric) on standalone hardware |
| 2.4 | 2019* | AIR effects suite on standalone hardware |
| 2.5 | 2019* | Splice integration on standalone hardware; warp and sync when auditioning |
| 2.6 | 2019 | Class-compliant USB audio interfaces on standalone hardware* |
| 2.7 | 2019 | Ableton Live Control mode: clip launch matrix, mixer and device control |
| 2.7.2 | 2020 | MPC One support |
| 2.8 | 2020 | Network MIDI and wired networking on standalone hardware; MIDI multi and retrospective record* |
| 2.9 | 2020 | DrumSynth instrument with eight drum engines |
| 2.10 | 2021 | FX Racks (`.xfx` insert-effect chains) and tuner; pad file format revised (`ProgramPads-v2.10`); track record-arm state saved in projects; base note of a key can be derived from an index; new AIR instruments and vocal effects* |
| 2.11 | 2022 to 2023 | In-app plugin activation and downloadable plugin instruments; MPC Key 61 support*; Sounds mode* |
| 2.12 | 2023 | MPC One+ support* |
| 2.13 | 2023 to 2024 | Last MPC Beats 2 release (2.13.0) |
| 2.14 | 2024 | Stem separation; MPC Key 37 support* |
| 2.15 | 2024 | Last MPC 2 feature release. 2.15.1 is the final MPC 2 desktop version |

MPC Beats is the free desktop edition*. It has its own update feed, and its last MPC 2 based
release was 2.13.0. From MPC 3.10.0 it is an activation mode of the MPC 3 desktop software rather
than a separate application.

### MPC 2 file formats

| File | Extension | Format |
| --- | --- | --- |
| Project | `.xpj` | XML, with a data folder beside it |
| Program | `.xpm` | XML |
| Sequence | `.sxq` | MPC sequence file |
| All sequences and songs | `.xal` | XML |
| FX Rack (from 2.10) | `.xfx` | XML |
| MIDI Learn mapping | `.xmm` | XML |
| Project archive | `.xpa` | Archive that MPC unpacks to a folder you choose |
| Pattern | `.mpcpattern` | Not verified here; see the file-format specification |
| Chord progression | `.progression` | Not verified here; see the file-format specification |

MPC 2 writes `File_Version` `2.1` in its XML files. The loader does not rely on that number for
most decisions: it reads `Application_Version` and applies fixes according to the version of the
application that saved the file. An XML file therefore loads in any later MPC 2 release, but a file
saved by a newer release can lose settings when opened in an older one.

## MPC 3.x: the new workflow

MPC 3 is a redesign of the workflow and of the project format. The first MPC 3 builds for MPC
hardware are numbered 3.4. Standalone hardware moved first, with a public beta during 2024, and
the desktop software stayed in beta until 3.10.0.

### What changed from MPC 2

| Area | MPC 2 | MPC 3 |
| --- | --- | --- |
| Track model | A track plays a program; several tracks can share one program | Each track owns its instrument. Track types are drum, keygroup, plugin, MIDI, CV and audio |
| Saved instruments | Program files (`.xpm`) | Track files: `.xtd` drum, `.xty` keygroup, `.xtp` plugin, `.xtc` CV, `.xtm` MIDI, `.xta` audio. MPC 3 still loads `.xpm` |
| Instrument presets | Part of the program | Separate preset files: `.xid` drum, `.xik` keygroup |
| Arrangement | Song mode chains sequences | A linear arrangement with its own Arrange view, in addition to sequences |
| Clip launching | Clip programs | Clip Matrix with rows and follow actions, optional on MPC and always present on Force |
| Mixer | Programs, submixes, returns and outputs | Up to 128 tracks, 8 submixes, 4 returns and 16 stereo outputs on every platform |
| Project file | XML | JSON with a text header, usually gzip-compressed |
| Controllers | All MPC control surfaces | Current products only. MPC Renaissance, the original MPC Studio, MPC Studio Black, MPC Element and MPC Touch are not supported |
| Desktop plugin | "MPC 2"* | Named "MPC 3", with its own plugin and bundle identifiers, so both generations can be installed together |

### The MPC 3 project format

MPC 3 saves project, track, sequence and related data with one mechanism. A data file is a text
stream, usually gzip-compressed, that starts with five header lines and continues with a JSON
document:

| Line | Content | Example |
| --- | --- | --- |
| 1 | Tag | `ACVS` |
| 2 | Version of the application that saved the file | `3.10.1.12` |
| 3 | Data type held in the file | `SerialisableProjectData` |
| 4 | Encoding | `json` |
| 5 | Platform that saved the file | `Windows`, `OSX` or `Linux` |

MPC uses the version on line 2 to migrate older data when it loads a file. It applies these
version-gated migrations:

| Saved by | Migration on load |
| --- | --- |
| 3.0.0.0 to 3.0.4.44 (Force firmware) | Sequence length and loop settings are reset to defaults. These projects predate the arrangement |
| Earlier than 3.10.0.0 | Tempo targets of row-launch snapshot assignments are repaired |
| Earlier than 3.10.0.0 | Arrange zoom and scroll position are absent and take defaults |

The project extension is still `.xpj`. When MPC 3 opens an `.xpj` file it first tests for the MPC 3
header and otherwise treats the file as an MPC 2 XML project.

The data type on line 3 for each file type is listed in
[Project structure and file types](project-structure-and-file-types.md#21-native-mpc-files).

> **TODO:** document the JSON schema of each data type in the file-format specification.

### Compatibility between generations

| From | To | Result |
| --- | --- | --- |
| MPC 1 project | MPC 2 | Loads; older data is converted on load |
| MPC 2 project (`.xpj`, XML) | MPC 3 | Imported through an "MPC 2 Project Import" dialogue. You choose all or selected sequences, and whether they become sequences or Clip Matrix clips. The original file is not overwritten |
| MPC 2 program (`.xpm`) | MPC 3 | Imported as a track (import code exists; behaviour not exercised for this document) |
| MPC 3 project | MPC 2 | Not possible. Projects from 3.4 to 3.10 cannot be opened by MPC 2.15 |
| MPC 3 project | Older MPC 3 | Not guaranteed. Newer releases add data that older releases do not know |
| Force project | MPC 3 | Loads; same format |
| MPC Sample project | MPC 3 | Loads from 3.8 |
| MPC 3 drum track | MPC Sample | Export as an MPC Sample file (`.mpcsample`) from 3.8 |
| Ableton Live Set (`.als`) | MPC 3 | Import |
| MPC 2 or MPC 3 project | Ableton Live Set | Export. Not available when MPC runs as a plugin |
| MPC 2 pattern files | MPC 3 | Load (restored in 3.6) |

Known gaps recorded in the bundled release notes: importing an MPC 2 project and then exporting
MIDI did not export every note (3.7.1), and Ableton Live Set import produced wrong clip lengths
(3.7.1 and 3.8).

### Notable MPC 3 releases

| Release | Year | Notable changes |
| --- | --- | --- |
| Force 3.0 | 2019 | First 3.x firmware, for Force only: Clip Matrix workflow. The arrangement was added during the 3.0.4 cycle |
| Force 3.1, 3.2 | 2021 to 2023 | Force-only firmware releases |
| 3.4 | 2023 to 2025 | First MPC 3 for MPC hardware: one instrument per track, Arrange, optional Clip Matrix, JSON project format, MPC 2 project import, Ableton Live Set import. Public beta in 2024 |
| 3.5 | 2025 | Not summarised here; see the published release notes |
| 3.6 | 2025 | MPC Live III support and the MPC Pro Pack; desktop software in beta with Arrange, Matrix and Q-Link Edit available only on the hardware touchscreen |
| 3.7 | 2025 to 2026 | Pad X/Y position ("MPCe") on keygroup, MIDI and plugin tracks; MPC XL support*. 3.7.1 is a bug-fix release |
| 3.8 | 2026 | Five effects from MPC Sample (Color Compressor, Trigger FX, Vintage, Vinyl Emulation, Tape Emulation); export a drum track as an MPC Sample file; load MPC Sample projects; advanced CV routing became per track |
| 3.9 | 2026 | USB audio to a computer in standalone mode on the generation 2 platform; expansions discovered on attached drives; MPC provided as a VST3 plugin |
| 3.10.0 | 2026 | Desktop software out of beta. Arrange editing modes (marquee, track, arrangement); AAX plugin on macOS and Windows; MPC Beats mode; scripted controller support, first for Akai MPK Mini IV and MPK Mini Plus II; 8 x 8 pad mode on MPC Live III and MPC XL; all 16 CV ports listed on every device; desktop scans removable drives for expansions; Arrange zoom and scroll saved in the project |
| 3.10.1 | 2026 | Opt-in "enhancement" preferences on standalone hardware, including VST2 plugin support, developer panel, remote screen, mouse pointer, screenshots, advanced audio settings, unlimited tracks and unlimited plugin instances. Desktop now checks for updates on launch |
| 3.10.2 | 2026 | VST2 plugin support on desktop |

## Extension points and when they appeared

| Extension point | First available | Platforms |
| --- | --- | --- |
| Expansions (content packs) | MPC 1* | Desktop and standalone |
| [MIDI Learn maps](../features/formats/midi-learn-maps/README.md) (`.xmm`) | MPC 2* | Desktop. Standalone has no way to choose a global map |
| FX Racks (`.xfx`) | 2.10 | Desktop and standalone |
| Track, preset and project files in the MPC 3 JSON format | 3.4 | Desktop and standalone |
| Expansions discovered on attached or removable drives | 3.9 standalone, 3.10.0 desktop | Desktop and standalone |
| Scripted MIDI controller support (a script plus a settings file per device) | 3.10.0 | Desktop and standalone |
| Enhancement preferences | 3.10.1 | Standalone |
| MPC plugins: external VST2 plugins, each in its own folder with a `plugin.json` description, found in a "VST2 Plugins" folder | 3.10.1 standalone, 3.10.2 desktop | Standalone and desktop |
| Developer panel (shell and kernel log on the touchscreen) | 3.10.1 | Standalone |
| Remote screen | 3.10.1 | Standalone, where the firmware includes it |
| Launchers (run a script or program from the mode menu) | 3.11 | Standalone |
| Allow unverified controller scripts | 3.11 | Standalone |

Notes for SDK users:

- On standalone hardware, controller scripts are verified before they load. The desktop software
  does not verify them, so develop scripts on desktop first.
- The desktop software has always hosted third-party plugins (VST2, VST3, and Audio Unit on
  macOS). Standalone hardware hosts none except through the opt-in VST2 enhancement.
- The scripting interface used by controller scripts is version 1.0, in both 3.10 and 3.11.
