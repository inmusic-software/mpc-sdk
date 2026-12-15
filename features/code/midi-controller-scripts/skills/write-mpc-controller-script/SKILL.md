---
name: write-mpc-controller-script
description: Write an MPC controller script (an .ini + .lua pair) that lets a MIDI controller drive Akai MPC and receive light/display feedback. Use when asked to add MPC support for a MIDI controller, to turn a device's MIDI implementation chart into a script, or to review or debug an existing MPC controller script.
---

# Write an MPC controller script

The output is two files that sit side by side: `<name>.ini` and `<name>.lua`.

## 1. Read first

Read these before writing anything. Do not write interface calls from memory.

1. [`../../docs/controller-scripting-guide.md`](../../docs/controller-scripting-guide.md) — the
   authoritative guide and the source of the required structure.
2. [`../../docs/ini-file-reference.md`](../../docs/ini-file-reference.md) — exact `.ini` rules.
3. [`../../docs/script-lifecycle.md`](../../docs/script-lifecycle.md) — callbacks and when they
   run.
4. [`../../docs/api-reference.md`](../../docs/api-reference.md) — look up **every** object,
   property and function you use. If a member is not listed there, do not use it.
5. [`../../examples/my-controller/`](../../examples/my-controller/) — copy the structure from
   here.

Consult [`../../docs/lua-environment.md`](../../docs/lua-environment.md) for what Lua offers and
[`../../docs/script-locations.md`](../../docs/script-locations.md) for install paths.

## 2. Collect the device facts

You need all of these. Ask the user for anything missing; do not invent MIDI numbers or port
names.

| Fact | Where it comes from |
| --- | --- |
| MIDI port names, on every OS the user cares about | MPC's MIDI preferences, or the OS MIDI utility. Windows names usually differ (`MIDIIN2 (Device)` / `MIDIOUT2 (Device)`). |
| What each control sends: message type, channel, number, value range | The MIDI implementation chart, or a MIDI monitor. |
| Encoder mode: absolute (0-127) or relative, and which relative encoding | Implementation chart. |
| How to set each LED / colour / display | Implementation chart (often note or CC with velocity = colour, or sysex). |
| Mode-switch messages (e.g. "DAW mode" enter/exit sysex) and on which port | Implementation chart. |

Convert MIDI channels from the chart (1-16) to zero-based (0-15) once, in named constants.

## 3. Decide the mapping

For each control choose one of:

| Use | When | How |
| --- | --- | --- |
| Direct mapping | The control should behave like an MPC control: drum pads, Q-Links, a named button, track mutes. Lowest latency. | `mappings.pads`, `mappings.controlSurface`, `mappings.controlSurface.qlinks`, `mappings.tracks.mutes` |
| Script mapping | Anything else: transport, mixer, banking, modes, shift layers, clip launching. | `mappings.script.AddNoteToScript` / `AddCCToScript`, then act in the `HandleMIDI…` function |
| No mapping | Keys, pitch bend, mod wheel and anything the user should be able to play or record as normal MIDI. | Leave unmapped; it passes through to MPC's MIDI pipeline |

Only notes, CCs and sysex can be mapped. For each LED, find the property in the API reference that
represents the state it should show and plan a listener for it.

## 4. Write the `.ini`

- Section `[info]`; keys `device`, `manufacturer`, one `input=` line per port, one `output=` line
  per port, `script`, `scriptVersion=1.0`. No `checksum`.
- Each port line lists every OS variant of that port's name, comma-separated, **no spaces around
  commas**.
- List only ports the device always presents: the script does not load until all of them are
  connected.
- The order of the `output` lines is the port index used by `midiOut.Send…`.
- Script base name: starts with a lower-case letter, letters/digits/underscores only, unique, not
  the name of an existing global.

## 5. Write the `.lua`

Follow the layout in the guide's "Recommended script structure":

1. Header comment.
2. CONSTANTS: `local deviceName = "<base name>"` (also the listener id), port indices with the
   comment tying them to the `.ini`, every note/CC number, colour values, sysex strings.
3. SHARED VARIABLES: all mutable state, `local`.
4. FUNCTIONS: `local` helpers — `resetState`, control identification, control handlers, light
   updates, `refresh…Bindings` / `clear…Bindings`.
5. REQUIRED FUNCTIONS: all seven callbacks on the device table, even if empty.
6. `OnLoad`: `resetState()` → device init messages → add mappings → `listen` to properties →
   push current state to the device.
7. `OnUnload`: the exact reverse of `OnLoad`.

## 6. Validate

Run the checker from the repository root and fix every ERROR; review every WARNING:

```sh
python3 features/code/midi-controller-scripts/skills/write-mpc-controller-script/check_controller_script.py --strict path/to/<name>.ini
```

It applies MPC's `.ini` acceptance rules, runs `luac -p` if Lua 5.4 is installed (a `NOTE:` line
says whether the syntax check ran or was skipped), and lints the script. It warns about member
names after `mpc.` and `<name>.mappings` / `.midiOut` / `.timer` / `.clipMatrixAperture` that are
not in the API reference. `--strict` makes warnings fail too; use it. It cannot verify arguments,
so also check by hand:

- [ ] Every `mpc.…` / `<name>.…` member used appears in the API reference with matching arguments.
- [ ] Functions are called with `.`; `listen` / `listenOldNew` / `stopListening` with `:`.
- [ ] Properties are read and written through `.value`.
- [ ] Every `listen` has a listener id, a matching `stopListening`, and is followed by an initial
      read of `.value`.
- [ ] Every `Add…` has the matching `Remove…` in `OnUnload`, with the same channel and number.
- [ ] `SetHandleSysex(true)` ↔ `SetHandleSysex(false)`; `timer.Start` ↔ `timer.Stop`;
      `clipMatrixAperture.Show` ↔ `Hide`.
- [ ] All channels are zero-based; all interface indices are zero-based; Lua tables one-based.
- [ ] Every index into `normalTracks` / `masterTracks` is checked against `Count.value`.
- [ ] 7-bit values are scaled to 0.0-1.0 (`value / 127`) where the interface expects a normalised
      number, and integers are passed where it expects integers.
- [ ] Nothing at file scope touches `mpc`, sends MIDI or adds mappings.
- [ ] No globals other than the device table.
- [ ] The `.lua` base name equals `deviceName`, the table name used throughout, and `script=`.

## 7. Hand over

Tell the user:

- where to put both files (user `Devices` directory for their platform, from the
  [table in script-locations.md](../../docs/script-locations.md#the-two-devices-directories));
- that on standalone the **Unverified Controller Scripts** enhancement must be enabled;
- how to reload (guide, "Reloading scripts");
- that the script has not been run in MPC, and which facts you assumed;
- that MPC shows no error if the script is rejected or fails. If nothing happens, check in order:
  port names exactly match, all listed ports are connected, `scriptVersion`, the enhancement
  (standalone), then Lua errors on MPC's standard output (desktop, launched from a terminal).
  `mpc.ui.ShowTUIFeedback("reached X")` is the practical trace tool.

## Pitfalls

From the guide's "Rules and pitfalls", plus loader behaviour:

- **State survives reconnection.** Top-level variables are not reset when the device is replugged;
  the file is not re-run. Reset everything in `OnLoad`.
- **Clean up everything in `OnUnload`.** Mappings, listeners, sysex handling, timer, lights, device
  mode.
- **Listeners do not fire on registration.** Read `.value` after `listen`.
- **Unmapped MIDI never reaches the script.** A silent handler usually means a missing mapping or
  a one-based channel.
- **Zero-based interface, one-based Lua tables.** `ipairs` index `n` ↔ interface index `n - 1`.
- **Bounds-check collections.** Tracks come and go; slots beyond `Count.value` exist but are empty.
- **Rebind when context changes.** Banking, current-track or mode changes mean `stopListening` on
  the old objects and `listen` on the new ones. Also re-run on `mpc.tracks.Count` changes.
- **Do not flood the device.** Batch large LED updates or drain a queue from `HandleTimer`.
- **One timer per device.** Multiplex with timestamps from `timer.Now()` (differences only).
- **Use `mpc.IsStandalone()`** where desktop and standalone must differ.
- **Tell the user about hidden state** (current bank, mode) with `mpc.ui.ShowTUIFeedback`.
- **Sysex strings exclude `F0` / `F7`**, incoming and outgoing. Incoming sysex also still reaches
  MPC's MIDI pipeline.
- **Note-on with velocity 0 arrives as `HandleMIDINoteOff`.**
- **`ResetControls()` does not remove script mappings** or sysex handling.
- **One shared Lua interpreter.** Any non-`local` name can collide with another script.
- **No `io`, `os`, `coroutine`, `utf8`; no `mpc.Wait`; no multi-file scripts.**
- **`.ini` traps:** a space after a comma in a port list, an end-of-line comment, a `scriptVersion`
  that is not exactly `major.minor`, a missing port, or a script file name that differs from
  `script=` each make MPC skip the script silently.
- **`console.log` and `Help()` show nothing from a controller script.** Do not use them for
  tracing.
- **A `> **TODO:**` in the docs means unknown.** Say so to the user rather than guessing; suggest
  reading the property's `.value` in MPC (shown with `ShowTUIFeedback`) to discover real values.
