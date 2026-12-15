# Host behaviour

What MPC does with an MPC plugin, from the plugin's point of view. Discovery, validation and
loading are the same on standalone MPC and MPC desktop except where a difference is stated. For
desktop install locations, scanning and listing see
[installing-plugins.md](installing-plugins.md#mpc-desktop-macos--windows). Sections on audio,
MIDI, UI and limits describe **standalone MPC** unless stated otherwise.

The plugin itself is a VST2-format library built with the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). This document does not
describe the plugin API.

## Discovery

- Plugins are found by reading `plugin.json` in each plugin folder; see
  [plugin-folder.md](plugin-folder.md). The library is not opened during discovery.
- Because nothing is loaded, the host **trusts the descriptor**: the list the user sees (name,
  instrument or effect, channel counts) comes from `plugin.json`, not from the plugin. Keep the
  two consistent.
- A plugin is listed only if its `numOutputs` is greater than 0.
- Instruments and effects are shown in a group named **External Plugins** (on desktop, separate
  from the **VST** group of plugins found by the normal plugin scan).
- Plugins on a removable drive are removed from the lists when the drive is removed.

## Validation, licensing and trust

- There is no signing, allow-list, approval or licence check applied to MPC plugins by the host.
  Any folder that passes the checks in
  [plugin-folder.md](plugin-folder.md#when-a-folder-is-ignored) is listed.
- On standalone MPC the only gate is the user opting in through **Preferences > Enhancements >
  External Plugin Support** (with **Enable Enhancements** on). It is off by default. MPC desktop
  has no such gate: plugins in its `VST2 Plugins` folders are always listed.
- Symbolic links are never followed when locating the library, and the library must be inside the
  plugin's own folder.
- Plugins run **inside the MPC process**, with no sandbox. A plugin that crashes, blocks or
  overruns the audio deadline takes the whole device (or the MPC desktop application) with it.
  The feature is labelled beta and unsupported on standalone devices.
- Any copy protection is the plugin's own responsibility.

## Loading

When the user chooses the plugin (or opens a project that uses it):

1. Standalone only: if External Plugin Support is off, the plugin is not loaded (see
   [below](#when-the-feature-is-switched-off)).
2. If a `version.xml` in the plugin folder asks for a newer UI layout version than the host has,
   loading is refused (see [`version.xml`](#versionxml)).
3. The host checks that it has enough free memory for general operation; if not, loading is
   refused and the user is told the plugin failed to load.
4. Standalone only: if the drive is mounted `noexec`, it is remounted with execution allowed.
5. The library is opened and the plugin instantiated **on the UI (message) thread**, never on the
   audio thread, with the current sample rate and audio block size.
6. If the project or preset stored a state for the plugin, it is restored (see
   [State and presets](#state-and-presets)); a stored program number, if any, is selected first.
7. The host gives the plugin its transport/tempo information source and calls prepare-to-play
   with the current sample rate and block size.

If instantiation fails or throws, the plugin is simply not loaded and the failure is reported to
the user as a missing / failed plugin.

On standalone MPC a plugin must handle:

- **Sample rate:** 44.1 kHz while playing. When the user exports audio, MPC re-prepares plugins at
  the export sample rate: 44.1, 48, 88.2 or 96 kHz (44.1 or 48 kHz for MP3).
- **Block size:** 128 frames by default. With the **Advanced audio settings** enhancement the user can
  choose 32, 64, 96, 128, 192, 256 or 512.

### When the feature is switched off

Standalone MPC only (MPC desktop cannot switch it off):

- No `VST2 Plugins` folder is read and no external plugin is listed.
- A project that was saved with an MPC plugin still opens, but the plugin is not loaded; that
  track or insert is left without its plugin.
- Switching the feature on rescans all locations and connected drives immediately.

## Audio I/O

- **Instruments** are hosted as the sound source of a plugin program (plugin track). The host
  sizes the plugin's buffers from the larger of its input and output channel counts, grouped into
  stereo pairs. The first stereo pair is the program's main output and goes to the track's mixer
  channel. Audio inputs of an instrument are fed silence.
- **Effects** are hosted in insert slots, of which there are 4 per mixer channel.
- Processing is 32-bit float, in blocks of the host's current block size.
- **Extra instrument outputs:** an instrument's output pairs beyond the first are rendered but not
  routed anywhere. Only the first pair reaches the mixer.
- **Insert effects** always get a stereo buffer. A mono effect (1 input, 1 output) processes the
  left channel, and its output is copied to both channels.
- An insert effect with **more than two inputs** is not processed at all: the audio passes
  through it unchanged.
- **Sidechain inputs** are not supported. Because a sidechain adds inputs, an effect that
  requires one is not processed (see above).

## MIDI

- An instrument receives the MIDI of its track: notes played from the pads/keys and recorded
  sequence data, delivered with each audio block.
- The plugin is given a play head, so tempo, time signature and transport position are available
  through the usual VST2 time-info request.

- An instrument receives note on and note off (note-off velocity 64), all notes off, all sound
  off, CC, pitch bend, polyphonic aftertouch, channel pressure and program change. Each event
  is placed at its sample position within the block.
- Insert effects receive no MIDI.
- MIDI that a plugin outputs is discarded.

## Parameters and automation

The plugin's VST2 parameters are what the host exposes for editing, Q-Link control and
automation. They are addressed by parameter index, so keep parameter indices stable between
versions of a plugin: layouts, Q-Link assignments and saved automation refer to them by index.

- Up to 4096 parameters per plugin can be automated.
- On playback, automation sets the parameter once per audio block, not at the event's exact
  sample position. The host does no smoothing; smooth the value inside the plugin if needed.
- A change the plugin makes itself is recorded as automation only between the plugin's
  begin-edit and end-edit calls. Outside such a gesture it is shown but not recorded.

## User interface

On standalone MPC the touchscreen UI for a plugin is drawn by the host from **skin** layout
files, and the Q-Link knobs are mapped by a companion file.

Standalone MPC has no plugin window, so a plugin's own editor is never shown there.

### Default (generic) UI

If the plugin supplies no skin, the host uses a built-in default layout (one for instruments, one
for effects):

- the plugin's parameters are shown in index order, one generic slider per parameter, in pages
  of 16, the page being repeated for as many parameters as the plugin has;
- the Q-Links are mapped to the 16 parameters of the page on screen; in program mode Q-Link *n*
  controls the *n*th parameter of the current bank of 16.

So a plugin with sensible parameter names, ordering and value display strings is usable with no
extra work. Put the most important parameters first.

### Custom UI: `Plugin Skins`

A plugin can replace the default with its own layouts by shipping a `Plugin Skins` folder inside
its plugin folder:

| File | Purpose |
| --- | --- |
| `Plugin Skins/TUI.json` | Touchscreen layout: tabs, controls, images, and which parameter each control is bound to. |
| `Plugin Skins/Q-Links.json` | Q-Link knob assignments for each tab and for program mode. |
| `Plugin Skins/browser_images/` | An instrument's Sounds mode tile and Track Edit icon. See [browser-images.md](../../plugin-ui/docs/browser-images.md). |

Each file is optional and falls back to the default independently. Hardware-specific variants
named `TUI - <variant>.json` / `Q-Links - <variant>.json` are preferred over the plain file when
they match the MPC model.

The skin is found by name, using the manufacturer and effect name **reported by the loaded
plugin**: the host looks for a `<manufacturer> - VST - <name>/Plugin Skins` folder, which for an
MPC plugin is normally the one inside its own plugin folder in `VST2 Plugins`. The plugin folder
therefore must be named exactly that way; see [plugin-folder.md](plugin-folder.md#folder-name).
Other content locations are searched too, and take priority; see
[skin-locations.md](../../plugin-ui/docs/skin-locations.md).

The skin file names, the hardware `<variant>` names and how skins are used are documented in
[Plugin Skins](../../plugin-ui/README.md); the skin file format itself is specified in the MPC
Plugin SDK.

### `version.xml`

An optional `version.xml` in the plugin folder can declare the minimum UI layout version the
plugin's skins need:

```xml
<content>
    <uiversion>1</uiversion>
</content>
```

The root element name is not checked; only the `uiversion` child is read. If it is greater than
the host's UI layout version, the host refuses to load the plugin and shows "Please update MPC
Software ... This version of MPC is not compatible with <plugin name>". A missing or unparseable
file means "compatible". The host's UI layout version at the time of writing is `1`.

### Desktop

MPC desktop finds the same `Plugin Skins` folder. Its plugin window shows the plugin's own VST2
editor if the plugin has one, and otherwise a skin (`GUI-Popout.json`, `GUI.json`, or the
plugin's `TUI.json` scaled) or MPC's generic parameter editor. The Program Edit view and the
Q-Links of a connected MPC or controller use the skin. See
[desktop-skins.md](../../plugin-ui/docs/desktop-skins.md) for the details.

## State and presets

- **Projects.** The host saves the plugin's complete state with the project by asking the plugin
  for its state, and restores it by handing the same data back after instantiating the plugin.
  For a VST2 plugin this is its chunk if it supports chunks, otherwise its parameter values.
  State must therefore be self-contained and must restore correctly on a freshly created
  instance.
- **Presets.** The user can save a plugin's state as an MPC plugin preset file (`.xpl`), which
  stores the plugin's description, the current program name and the same state data. The host
  can also load VST2 `.fxp` preset files.
- **User preset location** on standalone: `<MPC documents folder>/Plugin Presets/Instruments/`
  or `.../Insert Effects/`, in a folder named `<manufacturer> - VST - <name>`.
- A stored program number, where the project has one, is applied with the plugin's
  set-program call before the state is restored.

- **Factory presets** (standalone and desktop). If MPC finds a `Presets` folder for the plugin
  (looked up by the `plugin.json` manufacturer and name, in the same locations and the same way
  as `Plugin Skins`; normally `<plugin folder>/Presets/`) and it holds MPC preset files, those
  presets are offered as the plugin's programs instead of the plugin's own VST2 programs, and the
  first is loaded when the plugin is instantiated. Choosing one sets the plugin's state from the
  file. With no such files the plugin keeps its own VST2 programs.

Only `.xpl` files are picked up from `Presets`, including from its subfolders. Hidden files are
skipped, and the presets are listed in name order. The file name gives the group and folder shown
to the user:

| File name | Group | Folder | Preset name |
| --- | --- | --- | --- |
| `001-Bass-Deep-Sub Boom.xpl` | `Bass` | `Deep` | `Sub Boom` |
| `001-Deep-Sub Boom.xpl` | — | `Deep` | `Sub Boom` |
| `001-Sub Boom.xpl` | — | — | `Sub Boom` |
| `Sub Boom.xpl` (does not start with digits) | — | — | `Sub Boom` |

The parts are separated by `-`. The scheme applies only when the first part is all digits, so
do not use `-` inside a group, folder or preset name.

**Moving a plugin.** A `.xpl` stores the plugin's library path and unique ID, and a preset file the
user loads must match both. If the plugin is moved to another drive or folder, the user's own
`.xpl` presets for it no longer load. Factory presets in the plugin's own `Presets` folder are
not checked this way, so they keep working after a move.

## Limits

| Limit | Value |
| --- | --- |
| Insert slots per mixer channel | 4 |
| Instances of one external plugin | No host-imposed cap specific to external plugins. |
| Number of plugin tracks | The MPC's normal per-project track limits apply. |
| Memory | Loading is refused when the device is low on memory. |
| CPU | No per-plugin budget or protection. A plugin that overruns causes audio dropouts for the whole device. |

Standalone MPCs have far less CPU and RAM than a desktop computer. Avoid memory allocation,
locks and file access on the audio thread.

The **Unlimited tracks** enhancement lifts the limits on each kind of track (an overall limit
remains), and **Unlimited plugin instances** lifts the limit on instances of one plugin.

## Related preferences

Standalone MPC only. MPC desktop has no preference for this feature.

| Preference (Preferences > Enhancements) | Default | Effect |
| --- | --- | --- |
| Enable Enhancements | off | Master switch. No enhancement is active unless this is on. |
| External Plugin Support | off | Enables discovery, listing and loading of MPC plugins. |
