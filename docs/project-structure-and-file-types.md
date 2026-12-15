# MPC project structure and file types

A general reference to what MPC writes to disk and what it can read: the layout of a saved project, every
file type MPC saves or loads, and the directories MPC uses for user content.

Terminology used here:

- **MPC 3 generation** — the current software generation (MPC 3.x desktop and standalone firmware). Its
  native document files are gzip-compressed JSON (see [The "ACVS" container](#the-acvs-container)).
- **MPC 2 generation** — the previous generation. Its native document files are plain XML. MPC 3 can still
  read them, but never writes them.

First release versions of each format are not recorded here, except where noted inline.

## Contents

- [1. On-disk structure of a saved project](#1-on-disk-structure-of-a-saved-project)
  - [1.1 Layout](#11-layout)
  - [1.2 How samples are referenced](#12-how-samples-are-referenced)
  - [1.3 Other sidecar data folders](#13-other-sidecar-data-folders)
  - [1.4 Auto-save](#14-auto-save)
  - [1.5 Save safety](#15-save-safety)
  - [1.6 MPC 2 generation project layout](#16-mpc-2-generation-project-layout)
  - [1.7 Project archives](#17-project-archives)
  - [1.8 Temporary and template projects](#18-temporary-and-template-projects)
- [2. File types](#2-file-types)
  - [The "ACVS" container](#the-acvs-container)
  - [2.1 Native MPC files](#21-native-mpc-files)
  - [2.2 Audio formats](#22-audio-formats)
  - [2.3 Legacy formats (import only)](#23-legacy-formats-import-only)
- [3. User-content directories](#3-user-content-directories)
  - [3.1 Base directories](#31-base-directories)
  - [3.2 Where MPC looks for each kind of content](#32-where-mpc-looks-for-each-kind-of-content)
  - [3.3 Attached drives on standalone](#33-attached-drives-on-standalone)

---

## 1. On-disk structure of a saved project

### 1.1 Layout

A saved project is **one project file plus one sibling data folder**:

```
My Song.xpj                      project file (all settings, tracks, programs, sequences, songs)
My Song_[ProjectData]/           project data folder
    Kick.wav                     one WAV per sample in the project's sample pool
    Snare.wav
    Project Preview.wav          optional audio preview shown by the browser (any supported sample type)
    Oscillators/                 optional, user oscillator assets used by the project
        SingleCycles/<folder>/<name>.wav
        Wavetables/...
```

| Item | Rule |
| --- | --- |
| Project file | `<name>.xpj` |
| Data folder | Same parent directory, named `<name>_[ProjectData]` where `<name>` is the project file name without its extension. The suffix is exactly `_[ProjectData]`. |
| Preview audio | A file named `Project Preview.<ext>` inside the data folder, where `<ext>` is any loadable sample extension (lower-case, or fully upper-case such as `.WAV`). If present, the browser can audition the project. |

In the MPC 3 generation the `.xpj` file holds **everything except audio**: tracks, each track's program
(drum, keygroup, plugin, MIDI, CV, audio), sequences, clips and their events, songs, mixer state, Q-Link and
other control assignments. There are no separate `.xpm` / `.sxq` files inside the data folder; those
extensions are only used when the user saves a program or sequence on its own (see [File types](#2-file-types)).

In the MPC 2 generation the `.xpj` was a small XML manifest and the data folder held one file per item
(see [1.6](#16-mpc-2-generation-project-layout)).

### 1.2 How samples are referenced

- The project file has a top-level `samples` array. Each entry has a `name` (the sample's name in the
  project's sample pool) and a `path`.
- On save, `path` is written as a **bare file name** (for example `"Kick.wav"`). On load, MPC resolves it
  as a child of the project data folder: `<name>_[ProjectData]/<path>`.
- Layers inside drum / keygroup programs reference their sample twice: `sampleName` (the pool name) and
  `sampleFile` (a bare file name, resolved against the data folder in the same way).
- Audio events in clips reference a sample `path` that is resolved the same way.
- Saved paths are never absolute. A relative path containing sub-directories is resolved relative to the
  data folder. An absolute path in a saved file is not expected; MPC leaves it unmodified rather than
  rejecting it.
- When MPC saves a project it writes every sample in the pool into the data folder as
  `<sample name>.wav`, regardless of the format the sample was originally imported from. Samples that are
  unchanged since the last save are not rewritten.
- If a sample file is missing when a project loads, MPC shows a "Sample not found" warning listing up
  to three of the missing files. **ABORT** cancels the load; **RESOLVE** removes every reference to those
  samples and continues. There is no step that asks the user to locate a missing sample.
- A pool entry's `path` may name any audio format MPC can load: MPC detects the format from the file, so
  a non-WAV file placed in the data folder by hand loads when `path` names it.
- Sample entries carry a `metadata` object (`tempo`, `rootNote`, `tune`, `key`) for formats from which MPC
  does not read embedded metadata (for example FLAC). MPC uses it only when the file itself gives no
  tempo; it then takes the tempo, tune, root note and key from `metadata`.

> **TODO:** whether a non-WAV file is honoured where a layer's `sampleFile` or an audio event's `path`
> names it directly.

### 1.3 Other sidecar data folders

The same "file + sibling folder" convention is used for stand-alone program and track files:

| File | Sibling data folder | Contents |
| --- | --- | --- |
| `<name>.xpj` | `<name>_[ProjectData]` | samples, preview, oscillator assets |
| `<name>.xpm` | `<name>_[ProgramData]` | the program's samples (WAV), oscillator assets |
| `<name>.xtd` / `.xty` / `.xtp` / `.xtc` / `.xtm` / `.xta` / `.xtk` | `<name>_[TrackData]` | the track's samples (WAV), oscillator assets |
| `<name>.xpj` (auto-save) | `<name>_[AutoSave]` | see below |

Other special directory names MPC recognises: `[Previews]` (audio previews for browser content) and
`.MPC_tmp_backups` (see [1.5](#15-save-safety)).

### 1.4 Auto-save

When auto-save is enabled (off by default; interval options are 1, 2, 5 or 10 minutes), MPC periodically
saves a complete copy of the project next to the original:

```
My Song.xpj
My Song_[ProjectData]/
My Song_[AutoSave]/
    My Song.xpj
    My Song_[ProjectData]/
```

- The auto-save folder is `<name>_[AutoSave]` in the project's parent directory; inside it is a normal
  project with the same name.
- A successful normal save deletes the auto-save folder.
- Recovering an auto-save copies the contents of the auto-save folder over the original project and then
  deletes the auto-save folder.

### 1.5 Save safety

While saving, MPC moves the existing project file and data folder into a hidden sibling directory named
`.MPC_tmp_backups`, writes the new version, and then either discards the backup (success) or restores it
(failure or cancel). Sample files that did not need re-saving are moved back from the backup. The
directory is removed afterwards if empty. Tools that watch a projects folder may briefly see this directory.

MPC refuses to save over a project path that is currently open in another MPC instance.

### 1.6 MPC 2 generation project layout

An MPC 2 project uses the same `<name>.xpj` + `<name>_[ProjectData]` naming, but:

- `<name>.xpj` is plain XML with root element `<Project>`. It contains a `<FileList>` of `<File>` entries
  naming the files that make up the project, plus mixer and global settings.
- The data folder contains one `.xpm` (XML) per program, one `.sxq` per sequence (a Standard MIDI File
  despite the extension), one `.xal` (XML, "all sequences and songs"), optionally a `.mcn` (MIDI control
  scene), a `Project Settings.xml`, and the sample files.

MPC 3 detects the generation from the file content (not the extension) and converts MPC 2 projects on
load. When the project has more than one sequence (or the clip workflow is active) MPC asks how to import
the sequences. The original files are not modified.

### 1.7 Project archives

A project archive (`.xpa`) is a ZIP file containing a project saved at the archive root:

```
My Song.xpj
My Song_[ProjectData]/...
```

Entry paths always use forward slashes. On load MPC asks for a directory to extract into, extracts
everything, and opens the first entry whose name contains `.xpj`.

### 1.8 Temporary and template projects

- Projects located inside MPC's factory content, demo content or expansion directories load normally but
  MPC then forgets the file path, so a plain "Save" cannot overwrite them (it behaves as "Save As").
- The same happens for the project configured as the auto-load / template project.
- The template is a single project file named by a preference; MPC does not search for templates.
  "Save as template" saves the project as usual and makes it the template.
- By default there is no template, except on MPC Key 37 and MPC Key 37 (Gen 2). Their default is a
  factory project, `Templates/Template.xpj`: on the internal storage on MPC Key 37, and in the factory
  demo content on MPC Key 37 (Gen 2).

---

[↑ Back to contents](#contents)

## 2. File types

### The "ACVS" container

Most MPC 3 generation document files share one container. `ACVS` is the fixed tag that starts
its header and identifies the container; it is not an abbreviation you need to expand. Write it
exactly as shown, in capitals.

1. The whole file is a **gzip** stream (magic bytes `1F 8B`).
2. The decompressed content starts with a **five-line text header**, each line terminated by `\n`:

   | Line | Content | Example |
   | --- | --- | --- |
   | 1 | Magic tag, always `ACVS` | `ACVS` |
   | 2 | Version of the application that wrote the file | `3.7.0.51` |
   | 3 | Data type name | `SerialisableProjectData` |
   | 4 | Encoding, always `json` | `json` |
   | 5 | Platform that wrote the file: `OSX`, `Windows` or `Linux` | `OSX` |

3. The rest is one **JSON** document: an object with a single member `"data"` holding the payload.

The header is read as five whitespace-delimited tokens, so none of the five values may contain spaces. A
file is accepted as a given type only if line 1 is `ACVS` and line 3 equals the expected data type name.
The reader auto-detects gzip, so the same content stored uncompressed is also accepted; MPC itself always writes it compressed. Details, versioning and tolerance rules
are in [features/formats/projects](../features/formats/projects/README.md).

### 2.1 Native MPC files

"S" = MPC saves/exports it, "L" = MPC loads/imports it.

| Extension | What it is | Container / encoding | S/L | Generation notes | Spec |
| --- | --- | --- | --- | --- | --- |
| `.xpj` | Project | ACVS container, data type `SerialisableProjectData` | S, L | MPC 2 generation: plain XML, root `<Project>` — load only (converted on load) | [projects](../features/formats/projects/README.md) |
| `.xpa` | Project archive | ZIP (deflate) of a `.xpj` and its `_[ProjectData]` folder | S, L | | [§1.7](#17-project-archives) |
| `.xpm` | Program (drum, keygroup, plugin, MIDI, CV, audio) | ACVS container, data type `SerialisableProgramData`; samples in `<name>_[ProgramData]` | S, L | MPC 2 generation: plain XML, root `<MPCVObject>` with a `<Program type="…">` child — load only. "Clip" programs from MPC 2 are loaded as drum programs. | [programs](../features/formats/programs/README.md) |
| `.xtd` `.xty` `.xtp` `.xtc` `.xtm` `.xta` | Track file: drum, keygroup, plugin, CV, MIDI, audio track respectively (track settings + its program + its clips) | ACVS container, data type `SerialisableTrackData`; samples in `<name>_[TrackData]` | S, L | MPC 3 generation only | [programs](../features/formats/programs/README.md) (the embedded program) |
| `.xtk` | Track file of unspecified type (fallback extension) | as above | S, L | | |
| `.sxq` | Sequence | ACVS container, data type `SerialisableSequenceData` | S, L | MPC 2 generation `.sxq` files are Standard MIDI Files; still loadable | TODO |
| `.xal` | MPC 2 "all sequences and songs" | Plain XML, root `<MPCVObject>` with an `<AllSeqSamps>` child (`<Sequences>`, `<Songs>`, `<Locators>`) | L (as part of an MPC 2 project) | Loading a `.xal` on its own is disabled in current desktop and standalone builds | |
| `.mpcpattern` | Pattern (note events for one clip / track) | Plain JSON text (no gzip, no ACVS header) | S, L | | [patterns](../features/formats/patterns/) |
| `.mid` `.midi` | Standard MIDI File | SMF | S (`.mid`), L | Also the format of arpeggiator patterns | [arpeggiator-patterns](../features/formats/arpeggiator-patterns/) |
| `.progression` | Chord progression for pad perform mode | Plain JSON text | S, L | | [chord-progressions](../features/formats/chord-progressions/) |
| `.xfx` | FX rack (a chain of insert effects and its Q-Link assignments) | ACVS container, data type `SerialisableInsertStripData` | S, L | | TODO |
| `.xpl` | Plugin preset (state of one plugin) | Plain XML, root `<pluginstate>`: `<version file="1" date="…"/>`, the plugin description, `<preset>` (name) and `<state64>` (base64 plugin state; `<state>` for some older plugins) | S, L | A preset only loads into the plugin it was saved from | TODO |
| `.fxp` | VST2 plugin preset | VST2 FXP | L | | |
| `.xid` | Drum pad (instrument) preset — one pad's sound-shaping settings | ACVS container, data type `SerialisableInstrumentData` | S, L | | [programs](../features/formats/programs/docs/drum-and-keygroup-programs.md#instrument) |
| `.xik` | Keygroup instrument preset | (reserved) | — | Extension is defined but the feature is disabled in current builds | |
| `.xmm` | MIDI Learn map | Plain XML, root `<MidiLearnMap_>` | S, L | | [midi-learn-maps](../features/formats/midi-learn-maps/) |
| `.mcn` | MIDI control scene (MIDI Control mode mapping) | Saved as ACVS container, data type `SerialisableSceneData`. Legacy files are plain XML, root `<MPCVObject>` with a `<MidiController>` child | S, L (both encodings) | Factory scenes ship in the XML encoding | [midi-control-scenes](../features/formats/midi-control-scenes/) |
| `.articulation` | Drum articulation (flam / roll / rudiment definition) | Plain JSON text, root object `articulation` | L (factory folder) | No user save path was found | TODO |
| `.xpn` | Expansion pack | ZIP containing `Expansion.xml` and content | S, L | | [expansions](../features/formats/expansions/) |
| `.als` | Ableton Live Set | gzip-compressed XML | S (clip/project export), L (import as project) | Import and export on MPC desktop and every standalone MPC; export is not available when MPC runs as a plugin | TODO |
| `.mpcsample` | Project export for MPC Sample hardware | ACVS container, data type `SerialisableAC50ExportData` | S | | TODO |
| `.xwt` | Protected WAV used by some factory content | WAV with obfuscated sample data | L | | |
| `Project Settings.xml` | Per-project settings in an MPC 2 project data folder | Plain XML, root `<settings>` | L (MPC 2 import) | | |

Other third-party extension points have their own specs and are not "documents" in the above sense:
[launchers](../features/code/launchers/) and
[MIDI controller scripting](../features/code/midi-controller-scripts/).

### 2.2 Audio formats

| Use | Formats |
| --- | --- |
| Sample import | `.wav`, `.aif`, `.aiff`, `.aifc`, `.mp3`, `.flac`, `.ogg` (Ogg Vorbis), `.snd` (legacy MPC), `.s1s` / `.s3s` (legacy S1000 / S3000 samples), `.cda` |
| Sample import, desktop only | `.rex`, `.rx2`, `.rcy` (REX loops). Not available on standalone or on Apple-silicon macOS builds. |
| Audio mixdown / export | WAV, AIFF, MP3, FLAC, Ogg Vorbis |
| Samples written by project / program / track save | Always WAV, at the sample's source bit depth |

MPC tries to open any sample file as WAV first, regardless of its extension, before falling back to the
decoder chosen by extension (so a mislabelled WAV still loads).

The WAV variants MPC reads, and the chunks it reads and writes for root note, tuning, loops,
slices, tempo and key, are specified in [WAV file metadata](../features/formats/wav-metadata/README.md).

### 2.3 Legacy formats (import only)

The actual hardware generation of `.pgm`, `.seq`, `.all` and `.aps` files is detected from file content,
not from the extension.

| Extension | What it is | Notes |
| --- | --- | --- |
| `.prj` | MPC5000 project | Loaded as a project |
| `.pgm` | Program from MPC60, MPC1000-family or MPC2000-family | |
| `.50s` `.50k` `.50v` `.prg` | MPC5000 program (sample, keygroup, virtual-analogue) | |
| `.akp` | MPC4000 / Akai sampler program | |
| `.aps` | MPC2000 / MPC3000 "all programs and samples" | Replaces all tracks and samples in the current project |
| `.seq` | MPC1000-family or MPC3000 sequence | |
| `.all` | "All sequences and songs" from MPC60, MPC1000, MPC2000, MPC2000XL, MPC3000, MPC4000 or MPC5000 | Recognised and shown in the browser, but the loader is disabled in current desktop and standalone builds |
| `.snd` `.s1s` `.s3s` | Legacy sample formats | See [2.2](#22-audio-formats) |
| `.s1p` `.s3p` `.set` | Legacy S1000/S3000 programs, MPC effect sets | Shown by the browser's file filter; MPC 3.11 does not load them |

---

[↑ Back to contents](#contents)

## 3. User-content directories

### 3.1 Base directories

| Name used below | macOS | Windows | Standalone |
| --- | --- | --- | --- |
| **Documents** | `~/Documents/MPC 3` | `<user Documents>\MPC 3` | `MPC Documents` (`Force Documents` on Force) at the root of the internal user storage |
| **User data** | `~/Library/Application Support/Akai/MPC 3` | `%PROGRAMDATA%\Akai\MPC 3` | same as **Documents** |
| **System data** (factory content, read-only) | `/Library/Application Support/Akai/MPC 3` | the application install directory | not user-accessible |

All of these are created on demand. On Windows the "user data" directory is the machine-wide
`ProgramData` location, not the per-user `AppData`.

In MPC's browser the internal storage is the drive **User**, and the documents folder also has a
shortcut, **MPC Documents** (**Force Documents** on Force). Copy files in from a USB drive or SD
card with the browser. On MPC Live III and MPC XL, and on models whose internal storage appears to
a computer as an "MPC User" or "Force User" drive, the internal storage is also visible to a
computer while the unit is in Controller Mode. On other models it is not.

With the **Network SMB File Share** enhancement (MPC 3.11), a computer on the same network can
also reach the internal storage and attached drives as a network file share.

### 3.2 Where MPC looks for each kind of content

`D` = **Documents**, `U` = **User data**.

| Content | Desktop (macOS / Windows) | Standalone |
| --- | --- | --- |
| Projects (default save location) | `D` | `D/Projects` |
| Sequences | `D` | `D/Sequences` |
| Tracks | `D` | `D/Tracks` |
| Programs | `D` | `D/Programs` |
| Samples | `D` | `D/Samples` |
| MIDI files | `D` | `D/Midi` |
| MIDI control scenes | `D` | `D/MidiControl` |
| Audio / clip exports | `D/[Exports]` | `D/Exports` |
| Live recordings | `D/Live Recordings` | `D/Live Recordings` |
| Screenshots | `D/Screenshots` | `D/Screenshots` |
| Plugin presets (`.xpl`) | `D/Plugin Presets/<type>/<plugin>` | same |
| FX racks (`.xfx`) | `D/FX Racks` | same |
| Drum pad presets (`.xid`) | `D/InstrumentPresets/Drums` | same |
| Keygroup presets (reserved) | `D/InstrumentPresets/Keygroups` | same |
| Arpeggiator patterns | `D/Arp Patterns` | same |
| Launchers | `D/Launchers` | same, plus `Launchers` at the root of each attached drive |
| User oscillators | `D/Oscillators/SingleCycles`, `D/Oscillators/Wavetables` | same (not on all products) |
| MIDI Learn maps (`.xmm`) | `U/Midi Learn` | `D/Midi Learn` |
| Progressions | `U/Progressions` | `U/Progressions`, plus `Progressions` at the root of each attached drive |
| Expansions | `U/Expansions` | `Expansions` at the root of internal storage and of each attached drive |
| Settings | `U/Settings` | internal, not user-accessible |

Factory equivalents live under **System data** in folders named `Progressions`, `Arp Patterns`,
`Midi Learn`, `FX Racks`, `InstrumentPresets/Drums`, `InstrumentPresets/Keygroups`, `Articulations`,
`Factory Tracks`, `Plugin Presets` and `Scripts`. Progressions and arpeggiator patterns are listed from
both the factory and the user folder.

### 3.3 Attached drives on standalone

For every mounted drive, standalone MPC looks for these directories at the drive root:

| Directory | Content |
| --- | --- |
| `Expansions` | Expansion packs |
| `Progressions` | Chord progressions |
| `Launchers` | Launchers |
| `Synths` | Plugin instrument content |
| `Plugin Expansions` | Plugin preset expansions |
| `VST2 Plugins` | Externally supplied plugins (developer feature) |

The desktop application also looks for `Expansions` and `Progressions` at the root of every volume, and
for `VST2 Plugins` on volumes the operating system reports as removable. `Synths`, `Plugin Expansions` and
`Launchers` are standalone only.

The desktop application still scans the MPC 2 system expansion folder:
`/Library/Application Support/Akai/MPC/Expansions` on macOS and `C:\ProgramData\Akai\MPC\Expansions`
on Windows.

Per-feature install locations are specified in each feature's own documentation, which takes precedence
over this summary.
