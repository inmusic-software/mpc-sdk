# MPC SDK

![Akai Professional](docs/akaipro.png)

In this SDK you will find documentation, specifications, and examples for extending and
integrating with Akai Professional MPC: the standalone hardware, the MPC desktop software, Akai
Force and MPC Sample.

| SDK version | Describes |
| --- | --- |
| **1.0** | **MPC 3.11** |

Everything in this SDK is available in MPC 3.11 or later unless a page says otherwise. See the
[changelog](docs/changelog.md) for what changed in each version of the SDK.

> [!WARNING]
> All information in this SDK is correct at the time of writing and is provided in good faith,
> but without warranty of any kind. Features, file formats and protocols described here are
> subject to change without notice in future versions of MPC. Anything you build on this SDK is
> used at your own risk.

The SDK covers the places where MPC reads files you can author (expansions, patterns,
progressions, arpeggiator patterns, launchers, controller scripts), the protocols it speaks
(Ableton Live Control, screen sharing), and the binary SDKs that sit alongside it (MPC plugins,
the Controller Mode Remote Screen SDK).

## Getting started

**1. Get the big picture.** If you are new to how today's MPC works, read
[docs/mpc-ecosystem.md](docs/mpc-ecosystem.md) first. It explains the products, how they relate,
and where modern MPC differs from the classic hardware.

**2. Pick what you want to do.**

| You want to… | Start with |
| --- | --- |
| Make beats, bass lines or melodies as files MPC can load | [patterns](features/formats/patterns/) |
| Add your own chord progressions or arpeggiator patterns | [chord-progressions](features/formats/chord-progressions/), [arpeggiator-patterns](features/formats/arpeggiator-patterns/) |
| Package and share sounds as an expansion | [expansions](features/formats/expansions/), then [wav-metadata](features/formats/wav-metadata/) for root notes, loops and tempo |
| Make a MIDI keyboard or controller drive MPC | [midi-learn-maps](features/formats/midi-learn-maps/) (no code) or [midi-controller-scripts](features/code/midi-controller-scripts/) (Lua scripts) |
| Make the MPC's pads and knobs control other MIDI gear | [midi-control-scenes](features/formats/midi-control-scenes/) |
| Use MPC hardware as a controller and screen for your own computer software | [controller-mode](features/protocols/controller-mode/), then [controller-mode-midi](features/protocols/controller-mode-midi/) and [controller-mode-screen](features/protocols/controller-mode-screen/) |
| See and operate a standalone MPC's screen from a computer | [screen-sharing](features/protocols/screen-sharing/) |
| Build or install a plugin, or give it a touch-screen UI | [plugins](features/code/plugins/), [plugin-ui](features/code/plugin-ui/) |
| Add your own tiles to the mode menu, or make images and icons for MPC | [launchers](features/code/launchers/), [ui-assets](features/formats/ui-assets/) |
| Read or write project and program files | [projects](features/formats/projects/), [programs](features/formats/programs/) (🚧 in progress) |

Not sure which controller, MIDI control or screen feature you need? See
[docs/choosing-a-control-feature.md](docs/choosing-a-control-feature.md).

**3. Try a quick win.** The [patterns quick start](features/formats/patterns/README.md#quick-start)
takes about five minutes: write a short JSON file, check it with the validator, and load it onto
a track in MPC.

**4. Or hand the task to an AI agent.** Open this folder in Claude Code, Codex or a similar coding
agent and describe what you want. The agent finds the right specification through
[AGENTS.md](AGENTS.md) and checks its output with the feature's validator.

> [!IMPORTANT]
> Every feature README has an **Availability** table. Check it before you start: some features are
> standalone only, and some need an *Enhancements* preference switched on.

> [!CAUTION]
> MPC usually fails silently: a malformed file is skipped with no error message. Run the
> feature's validator, where it has one, before you copy a file to MPC.

## Who this is for

**People.** Every feature folder starts with a README you can read top to bottom, followed by a
precise specification and working examples.

**AI coding agents.** The repository is laid out so that you can point an agent (Claude Code,
Codex, or similar) at this folder and ask it to build something: "make me an MPC expansion from
this sample folder", "write a controller script for this keyboard", "convert this MIDI file to an
arp pattern". [AGENTS.md](AGENTS.md) tells an agent how to find the right specification, and most
features ship a `skills/` folder with task instructions and a validator script.

## What is in the repository

| Path | Contents |
| --- | --- |
| [README.md](README.md) | This file |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to suggest corrections and additions |
| [LICENSE](LICENSE) | MIT, unless a file or folder states otherwise |
| [AGENTS.md](AGENTS.md) | Entry point for AI agents: task-to-document routing and the rules for using these specs |
| [docs/](docs/) | General reference that applies across features |
| [features/](features/) | One folder per MPC feature, grouped into `formats/`, `protocols/` and `code/` |
| [features/_template/](features/_template/) | The layout every feature folder follows |

### 📚 General reference: `docs/`

| Document | Contents |
| --- | --- |
| [mpc-ecosystem.md](docs/mpc-ecosystem.md) | Start here: the products, how they relate, the history in brief, and where today's MPC breaks from the classic hardware |
| [mpc-models.md](docs/mpc-models.md) | Every MPC model: hardware, I/O, and a capability matrix |
| [mpc-software-history.md](docs/mpc-software-history.md) | The MPC 1, MPC 2 and MPC 3 software generations and what changed between them |
| [choosing-a-control-feature.md](docs/choosing-a-control-feature.md) | Which controller, MIDI control or screen feature fits your task: who controls whom, over which link, on which platform |
| [project-structure-and-file-types.md](docs/project-structure-and-file-types.md) | How a saved project is laid out on disk, every file type MPC reads or writes, and where user content lives |
| [faq.md](docs/faq.md) | Answers to common problems: files that don't show up, choosing a feature, standalone versus desktop, validation |
| [changelog.md](docs/changelog.md) | What changed in each version of the SDK |

### Features: `features/`

Features are grouped by what you work with: a file you write, a protocol you speak, or code
that runs on MPC.

#### 📄 File formats: `features/formats/`

Files you write that MPC loads.

| Folder | What it documents | Standalone | Desktop | Agent tools |
| --- | --- | --- | --- | --- |
| [patterns](features/formats/patterns/) | The `.mpcpattern` file format | ✅ Yes | ✅ Yes | Skill, validator |
| [arpeggiator-patterns](features/formats/arpeggiator-patterns/) | Custom patterns for the arpeggiator's Pattern mode | ✅ Yes | ✅ Yes | Skill, validator |
| [chord-progressions](features/formats/chord-progressions/) | Custom `.progression` chord files for the pad Progressions mode | ✅ Yes | ✅ Yes | Skill, validator |
| [expansions](features/formats/expansions/) | The expansion folder format, `Expansion.xml`, artwork, and `.xpn` packages | ✅ Yes | ✅ Yes | Skill, validator |
| [wav-metadata](features/formats/wav-metadata/) | The WAV chunks MPC reads and writes: root note, loops, slices, tempo, key | ✅ Yes | ✅ Yes | Skill, validator |
| [midi-learn-maps](features/formats/midi-learn-maps/) | `.xmm` maps that let a MIDI keyboard or controller drive MPC functions | Engine only; no way to choose a map | ✅ Yes | Skill, validator |
| [midi-control-scenes](features/formats/midi-control-scenes/) | `.mcn` scenes for MIDI Control mode, where the MPC's own controls send MIDI | ✅ Yes | ✅ Yes, through a connected MPC | Skill, validator |
| [ui-assets](features/formats/ui-assets/) | Every image, colour and font you can put into the MPC interface: tile and icon sizes, formats, colour encodings, the indexed palette, skin fonts | ✅ Yes | ✅ Yes | – |
| [projects](features/formats/projects/) | 🚧 The `.xpj` project container and its outline (detail to follow) | ✅ Yes | ✅ Yes | – |
| [programs](features/formats/programs/) | 🚧 Program and instrument files (detail to follow) | ✅ Yes | ✅ Yes | – |

#### 🔌 Protocols: `features/protocols/`

How software on another device talks to MPC over MIDI, USB or the network.

| Folder | What it documents | Standalone | Desktop | Agent tools |
| --- | --- | --- | --- | --- |
| [controller-mode](features/protocols/controller-mode/) | MPC hardware as a controller and display for software on a computer | ✅ Yes | Host side | – |
| [controller-mode-midi](features/protocols/controller-mode-midi/) | The MIDI messages of each MPC and Force control surface: buttons, pads, knobs, LEDs, pad colours and OLED displays, model by model | ✅ Yes (Controller Mode) | Host side | Validator |
| [controller-mode-screen](features/protocols/controller-mode-screen/) | **The MPC receives a screen.** Your software on a computer draws the MPC's screen over USB while the MPC is in Controller Mode, and receives its touches (the Remote Screen SDK and its wire protocol) | ✅ Yes (Controller Mode) | Host side | – |
| [screen-sharing](features/protocols/screen-sharing/) | **The MPC sends its screen.** A standalone MPC shares its screen over the network with a viewer on a computer, which can also operate it (the MPC's **Remote Screen** preference; the Remote Screen Viewer app) | ✅ Yes | ❌ No (the viewer is a program on a computer) | Skill |
| [ableton-live-control](features/protocols/ableton-live-control/) | The MIDI protocol behind the Ableton Live Control screens, for use by other hosts | ✅ Yes | ❌ No | Skill |

#### 🧩 Code: `features/code/`

Your own code running on or in MPC, and the files that go with it.

| Folder | What it documents | Standalone | Desktop | Agent tools |
| --- | --- | --- | --- | --- |
| [launchers](features/code/launchers/) | Tiles in the mode menu that run your script or executable | ✅ Yes, from 3.11 | ❌ No | Skill |
| [midi-controller-scripts](features/code/midi-controller-scripts/) | Lua scripts that let a MIDI controller drive MPC | ✅ Yes | ✅ Yes | Skill, validator |
| [plugins](features/code/plugins/) | Third-party VST2 plugins built for MPC; overview and pointer to the MPC Plugin SDK | ✅ Yes, from 3.10.1 | ✅ Yes, from 3.10.2 | – |
| [plugin-ui](features/code/plugin-ui/) | Touch-screen pages, Q-Link maps and desktop layouts for plugins; points to the MPC Plugin SDK for the format | ✅ Yes | ✅ Yes | In the MPC Plugin SDK |

### Inside a feature folder

```
features/<group>/<feature>/
  README.md     overview, availability and quick start
  docs/         the specification, one topic per file
  examples/     files that load in MPC as they are
  skills/       task instructions and validator scripts for AI agents
  sdk/, source/ binaries or source code, where a feature has them
```

## Reading the specifications

- A `> **TODO:**` note marks something that has not yet been confirmed. Treat it as unknown; do
  not infer a value.
- In the general reference, a trailing `*` marks a fact that comes from published product
  information and has not been checked against the software.
- Each feature README opens with a status line: ✅ yes, ❌ no, ⚠️ yes with the condition in
  brackets, ➖ not applicable, ↗️ provided by another SDK, 🚧 documentation in progress. The
  *Agent tools* column above says whether a feature has a skill for AI agents and a validator
  script.
- Version numbers in the specifications are MPC software versions, not SDK versions. "Standalone" means MPC running on the hardware
  itself; "desktop" means the MPC application on macOS or Windows.

## Licence

Unless a file or folder states otherwise, the contents of this repository are available under the
MIT License. See [LICENSE](LICENSE).

## Feedback

Comments, corrections and questions about this SDK are welcome. Send them to
[developerrelations@inmusicbrands.com](mailto:developerrelations@inmusicbrands.com).
