# Frequently asked questions

Answers to the problems people most often meet when they start extending MPC. Each answer is
short and links to the part of the SDK that has the detail. Version numbers are MPC software
versions; "standalone" means MPC running on the hardware itself, and "desktop" means the MPC
application on macOS or Windows.

- [My file doesn't show up](#my-file-doesnt-show-up)
  - [My expansion doesn't show up in MPC](#my-expansion-doesnt-show-up-in-mpc)
  - [My pattern plays at the wrong tempo, or replaced my clip](#my-pattern-plays-at-the-wrong-tempo-or-replaced-my-clip)
  - [My arpeggiator pattern or chord progression doesn't appear](#my-arpeggiator-pattern-or-chord-progression-doesnt-appear)
  - [My arpeggiator pattern ignores the velocities and accents I wrote](#my-arpeggiator-pattern-ignores-the-velocities-and-accents-i-wrote)
  - [My MIDI Learn map doesn't appear, or does nothing](#my-midi-learn-map-doesnt-appear-or-does-nothing)
  - [My controller script doesn't load](#my-controller-script-doesnt-load)
- [Choosing a feature](#choosing-a-feature)
  - [Should I use a MIDI Learn map or a controller script?](#should-i-use-a-midi-learn-map-or-a-controller-script)
  - [Which screen feature do I need?](#which-screen-feature-do-i-need)
- [Standalone versus desktop](#standalone-versus-desktop)
  - [Can my plugin run on a standalone MPC?](#can-my-plugin-run-on-a-standalone-mpc)
  - [Why does a feature work on desktop but not standalone, or the other way round?](#why-does-a-feature-work-on-desktop-but-not-standalone-or-the-other-way-round)
- [Tools and validation](#tools-and-validation)
  - [MPC gave no error, but my file isn't used](#mpc-gave-no-error-but-my-file-isnt-used)
  - [Something in the SDK is marked TODO, or seems wrong](#something-in-the-sdk-is-marked-todo-or-seems-wrong)

## My file doesn't show up

### My expansion doesn't show up in MPC

Check, in this order:

- **Location.** Each expansion must be an immediate sub-folder of an expansions location. A folder
  nested one level too deep is not found; its parent is listed instead. On standalone, use
  `<drive>/Expansions/<folder>/` with exactly that capitalisation, and re-insert the drive if you
  created `Expansions` while it was mounted. On desktop, a folder copied in by hand appears only
  after MPC restarts.
- **`.xpn` on standalone.** Standalone does not install `.xpn` files. Unzip it into
  `<drive>/Expansions/<folder>/`, or install it on desktop and export it to a drive.
- **`Expansion.xml`.** It must sit at the top level of the folder with exactly that name, be
  well-formed XML, and have the root element `<expansion>`. If it cannot be parsed, the
  expansion is skipped with no message.
- **Identifier and folder name.** The `<identifier>` needs at least two dots, no leading or
  trailing dot and no `..`; a `.xpn` with an invalid identifier is rejected. Name the folder after
  the identifier so that a later `.xpn` install replaces it rather than adding a duplicate.
- **Artwork.** A missing or undecodable image does not hide the expansion; it is listed with a
  blank badge. The format is chosen by extension, so PNG data in a `.jpg` file will not load, and
  inside a `.xpn` the `<img>` name must match the file's case exactly.
- **Junk and caches.** Remove `.DS_Store`, `__MACOSX`, `._*` and similar files, and MPC's own
  `.cache-mpc3.json` and `.tagsCache-mpc3.json`: a stale cache hides files you added later.

Then validate the folder from the repository root:

```sh
python3 features/formats/expansions/examples/tools/make_xpn.py --check --strict <folder>
```

See [Install locations and discovery](../features/formats/expansions/docs/install-locations.md#discovery-rules),
[Folder layout](../features/formats/expansions/docs/folder-layout.md#folder-name) and the
[expansion skill's troubleshooting table](../features/formats/expansions/skills/build-mpc-expansion/SKILL.md#troubleshooting).

### My pattern plays at the wrong tempo, or replaced my clip

A `.mpcpattern` file stores no tempo, swing or time signature, so it always plays at the
project's tempo; set the tempo in the project. Loading a pattern targets the current clip of the
current track and removes every event already in that clip. The clip length is set from the end
of the last note, rounded up to a whole bar, not from the file's `length` value. The whole load is
a single undo step.

See [What loading does](../features/formats/patterns/docs/loading-and-saving.md#what-loading-does).

### My arpeggiator pattern or chord progression doesn't appear

**Arpeggiator patterns:**

- Put the file in the user `Arp Patterns` folder, or in an `Arp Patterns` folder at the root of an
  attached drive. Expansions are not scanned for arpeggiator patterns.
- Use a `.mid`, `.midi` or `.mpcpattern` extension.
- Restart MPC. Both folders are scanned only at start-up.
- The pattern name is the file name without its extension and without any leading digits, so a
  file whose name starts with digits shows up under a shorter name. Two files that produce the
  same name collide, and one replaces the other.
- A file that yields no usable notes is skipped with no message.

**Chord progressions:**

- Put the file in the user `Progressions` folder, or on standalone in a `Progressions` folder at
  the root of a drive.
- Restart MPC, or on standalone re-insert the drive. There is no live refresh.
- The name shown comes from the file's `name` field, not the file name. A file with an empty
  `name`, or one that cannot be parsed, is skipped silently; one with the same `name` as another
  replaces it.
- Loading a single file from the browser needs the `.progression` extension, and adds it for the
  current session only.

A `Progressions` folder at the root of a drive is also loaded, on desktop and standalone.
Progressions inside an expansion are not loaded automatically.

See [arpeggiator scanning behaviour](../features/formats/arpeggiator-patterns/docs/install-locations.md#scanning-behaviour),
[file name to pattern name](../features/formats/arpeggiator-patterns/docs/file-format.md#file-name--pattern-name)
and [when progression files are loaded](../features/formats/chord-progressions/docs/locations-and-loading.md#when-files-are-loaded).

### My arpeggiator pattern ignores the velocities and accents I wrote

This is expected. Pattern mode does not use the velocities in the file: every generated note gets
the same velocity from the arpeggiator's velocity setting. The **Accented** setting places accents
at a fixed interval (every 4 quarter notes, or every 2 when the step size is a quarter note or
longer), not where the file has louder notes, so writing louder notes does not create accents.

See [Velocity](../features/formats/arpeggiator-patterns/docs/pattern-interpretation.md#velocity).

### My MIDI Learn map doesn't appear, or does nothing

- **On standalone,** the current touchscreen software has no way to choose, create or import a
  global map, and its file browser does not load `.xmm` files. Whether any released standalone
  software can select one is not yet confirmed. Use a controller script there instead.
- **Location and name.** On desktop, put the file directly in the user `Midi Learn` folder (the
  scan is not recursive), with the extension `.xmm` in lower case.
- **`Manufacturer`.** A map without a `Manufacturer` attribute is loaded but never shown in the
  menus.
- **Restart after editing.** **Refresh** adds new files but does not re-read files MPC already
  knows; changes to an existing file take effect after a restart. Quit MPC before editing a user
  map by hand.
- **CONTROL.** The map only receives MIDI from input ports with **CONTROL** switched on in MPC's
  MIDI preferences.
- **One map at a time.** The user chooses one map, and it applies to every CONTROL port; MPC does
  not pick a map when a device is connected.
- **Controller scripts.** If a controller script maps the same message, the script consumes it and
  the map never sees it.

Check the file from the repository root:

```sh
python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py check --strict "My Controller.xmm"
```

See [Locations, loading and selection](../features/formats/midi-learn-maps/docs/loading-and-selection.md#how-a-map-is-chosen-for-a-device)
and [Parser tolerance and failure behaviour](../features/formats/midi-learn-maps/docs/parser-and-errors.md).

### My controller script doesn't load

Controller scripts run on desktop from MPC 3.10.0 and on standalone from MPC 3.11.

- **Standalone only: the enhancement.** Switch on the **Unverified Controller Scripts**
  enhancement in **Preferences > Enhancements**, together with the **Enable Enhancements** master
  switch. Every standalone MPC and Force running MPC 3.11 offers it.
- **Location.** Put the `.ini` and `.lua` in the user `Devices` folder for your platform. On
  standalone that is `Devices` inside `MPC Documents` (`Force Documents` on Force) on the **User**
  drive.
- **Rescan.** Scripts are scanned at start-up and when scripts are reloaded, not when a device is
  connected. On desktop, choose **Reload Controller Scripts** from the **Tools** menu; on
  standalone, switch the enhancement off and on again.
- **Ports.** Port names in the `.ini` must match exactly, including case, and the script starts
  only when every listed input and output port is connected.
- **Silent failures.** An `.ini` that fails validation is skipped silently, and Lua errors go only
  to the MPC process's standard output. On standalone, read them in the journal view of the
  **Developer Panel** enhancement's Developer Mode
  ([details](../features/code/midi-controller-scripts/docs/lua-environment.md#output-and-debugging)).

Check the pair from the repository root:

```sh
python3 features/code/midi-controller-scripts/skills/write-mpc-controller-script/check_controller_script.py --strict path/to/acmeKeys.ini
```

See [Script locations](../features/code/midi-controller-scripts/docs/script-locations.md#the-two-devices-directories),
[Reloading scripts](../features/code/midi-controller-scripts/docs/controller-scripting-guide.md#reloading-scripts)
and the [`.ini` validation summary](../features/code/midi-controller-scripts/docs/ini-file-reference.md#validation-summary).

## Choosing a feature

### Should I use a MIDI Learn map or a controller script?

Use a **MIDI Learn map** (`.xmm`, no code) when a keyboard or controller only needs to drive MPC's
fixed list of targets and you are on desktop. Use a **controller script** (`.ini` plus Lua) when
you need lights or displays that follow MPC, logic specific to the device, automatic selection when
the device is connected, or support on standalone. The two can run on the same device: the script
sees incoming MIDI first and wins for every message it maps, and the map can still drive anything
the script leaves unmapped.

See [Which controller or screen feature do I need?](choosing-a-control-feature.md) and
[Relationship to other features](../features/formats/midi-learn-maps/docs/relationship-to-other-features.md#controller-scripts).

### Which screen feature do I need?

Two features have "Remote Screen" in their product names, but the screen travels in opposite
directions:

- **Screen sharing: the MPC sends its screen.** A standalone MPC keeps running its own software
  and shares its screen over the network with a viewer on a computer, which can also operate it.
  On the MPC it is the preference named **Remote Screen**, an opt-in beta enhancement; the
  computer application is the [Remote Screen Viewer](https://github.com/inmusic-software/mpc-remote-screen).
  It is not in the desktop software.
- **Controller Mode remote screen: the MPC receives a screen.** Your software on a computer draws
  the MPC's screen over USB while the MPC is in Controller Mode, and receives its touches, using
  the [Remote Screen SDK](https://github.com/inmusic-software/mpc-remote-screen-sdk). Nothing
  appears on USB until the user puts the MPC into Controller Mode.

See [The two screen features](choosing-a-control-feature.md#the-two-screen-features).

## Standalone versus desktop

### Can my plugin run on a standalone MPC?

Yes, from MPC 3.10.1, if it is a VST2 plugin built for the MPC with the
[MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). Standalone MPCs run
Linux on ARM (32-bit or 64-bit depending on the model), so an existing desktop VST2 binary will
not load. Put the plugin folder, with its `plugin.json`, in a `VST2 Plugins` folder at the root of
the internal drive or an attached drive. The user must switch on **Enable Enhancements** and
**External Plugin Support** in **Preferences > Enhancements**; it is off by default, and plugins
are not tested or supported by inMusic. Which drive filesystems work for plugins is not yet
confirmed.

See [Switching the feature on](../features/code/plugins/docs/installing-plugins.md#switching-the-feature-on),
[Architecture](../features/code/plugins/docs/installing-plugins.md#architecture) and the
[plugins overview](../features/code/plugins/README.md).

### Why does a feature work on desktop but not standalone, or the other way round?

The desktop and standalone software do not offer the same features. Some are standalone only
(launchers, screen sharing, Ableton Live Control), some cannot be used on standalone (choosing a
MIDI Learn map, installing a `.xpn`), and several standalone extension points are opt-in beta
**Enhancements** that are off until the user switches them on in **Preferences > Enhancements**.
Desktop has no such switches. Features also differ between models. Check the **Availability**
table in the feature's README before you start, and the capability matrix for model differences.

See the [capability matrix](mpc-models.md#capability-matrix-for-developers) and
[Opt-in "enhancement" preferences](mpc-models.md#opt-in-enhancement-preferences).

## Tools and validation

### MPC gave no error, but my file isn't used

MPC usually fails silently: a malformed file is skipped, or loaded with parts ignored, without any
message. A broken pattern file, for example, still shows `Loaded …` but adds no events. Run the
feature's validator with `--strict`, so that warnings also fail, before you copy a file to MPC.
From the repository root:

| Feature | Command |
| --- | --- |
| Expansions | `python3 features/formats/expansions/examples/tools/make_xpn.py --check --strict <folder>` |
| Patterns | `python3 features/formats/patterns/skills/create-mpc-pattern-file/validate_mpcpattern.py --strict <file>.mpcpattern` |
| Arpeggiator patterns | `python3 features/formats/arpeggiator-patterns/skills/create-mpc-arp-pattern/arp_pattern_tool.py check --strict <file>.mid` |
| Chord progressions | `python3 features/formats/chord-progressions/skills/create-mpc-progression/validate_progression.py --strict <file>.progression` |
| MIDI Learn maps | `python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py check --strict <file>.xmm` |
| MIDI control scenes | `python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py check --strict <file>.mcn` |
| WAV metadata | `python3 features/formats/wav-metadata/examples/dump_mpc_wav.py --strict <file>.wav` |
| Controller scripts | `python3 features/code/midi-controller-scripts/skills/write-mpc-controller-script/check_controller_script.py --strict <file>.ini` |

Launchers and the protocol features have no validator. Passing a validator does not prove that
MPC will use the file, so try it on your own device. If it passes but is still ignored, check the install
location and when MPC scans it, in the feature's docs.

See the task routing table in [AGENTS.md](../AGENTS.md#task-routing).

### Something in the SDK is marked TODO, or seems wrong

A `> **TODO:**` note means the point has not been confirmed. Treat it as unknown and do not fill
the gap with a guess; where it matters, test it on your own device. If you have tested a TODO item, or found something that seems wrong, email
[developerrelations@inmusicbrands.com](mailto:developerrelations@inmusicbrands.com) or open an
issue or pull request. Give the file and section, what you expected, what you saw, and your MPC
model and software version.

See [CONTRIBUTING.md](../CONTRIBUTING.md#how-to-contribute).
