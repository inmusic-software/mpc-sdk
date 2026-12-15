# MPC Controller Scripting Guide

> [!WARNING]
> All functionality described by this guide is correct at time of writing, but is subject to
> change without notice. Use of the MPC scripting interface to create unverified controller
> scripts is at the user's own risk.
>
> A controller script created by following this guide will only run on a standalone MPC or Force
> device if the **Unverified Controller Scripts** enhancement is enabled. Unverified scripts run
> freely on desktop without this enhancement.

This guide explains how to write a Lua controller script that lets a MIDI device control MPC. It
covers file layout, the functions a script must provide, and the patterns used to talk to the
scripting interface. It deliberately does **not** list every object, property and function the
interface exposes; see [Finding your way around the interface](#finding-your-way-around-the-interface)
for how to discover those.

---

## Contents

1. [Overview](#overview)
2. [Know your device](#know-your-device)
   - [Device specification documents](#device-specification-documents)
   - [Using a MIDI monitor](#using-a-midi-monitor)
3. [Initial setup](#initial-setup)
   - [Where scripts live](#where-scripts-live)
   - [The `.ini` file](#the-ini-file)
   - [The `.lua` file](#the-lua-file)
4. [Using the scripting interface](#using-the-scripting-interface)
   - [Namespaces](#namespaces)
   - [Functions](#functions)
   - [Properties](#properties)
   - [Signals](#signals)
   - [Collections and indexing](#collections-and-indexing)
   - [Reloading scripts](#reloading-scripts)
5. [Routing MIDI from the device](#routing-midi-from-the-device)
6. [Sending MIDI to the device](#sending-midi-to-the-device)
7. [Timers](#timers)
8. [Recommended script structure](#recommended-script-structure)
9. [Rules and pitfalls](#rules-and-pitfalls)
10. [Finding your way around the interface](#finding-your-way-around-the-interface)

---

## Overview

A controller script is made of two files that sit side by side:

| File   | Purpose |
| ------ | ------- |
| `.ini` | Identifies the device, lists the MIDI ports MPC should connect to, and names the script file. |
| `.lua` | The script itself: handles incoming MIDI, drives MPC, and sends feedback (lights, displays) back to the device. |

When MPC finds a connected device whose MIDI ports match those listed in an `.ini` file, it loads the
associated `.lua` script and calls its `OnLoad` function. When the device disconnects, it calls
`OnUnload`. In between, MPC calls the script's handler functions as MIDI arrives, and the script
reacts to changes in MPC's state by listening to properties.

---

[↑ Back to contents](#contents)

## Know your device

Before writing a script, find out exactly what MIDI your device sends and what it will accept.

### Device specification documents

Most MIDI controllers have a specification document, sometimes called a MIDI implementation
chart or protocol guide, that describes the device's MIDI communication protocol. It typically
covers:

- which note, CC or sysex message each control (pad, button, knob, fader) sends, and on which
  channel and port;
- how to set the device's lights, LEDs and screens, e.g. which velocity values give which colours,
  or the sysex format for writing text to a display;
- any special modes (such as a "DAW mode") and the messages that switch the device into and out
  of them.

Read this document before you start. It tells you which messages to map in `OnLoad` (see
[Routing MIDI from the device](#routing-midi-from-the-device)) and how to format the lighting,
screen and other messages you send back in response to changes in MPC's state (see
[Sending MIDI to the device](#sending-midi-to-the-device)). Manufacturers usually publish these
documents on the product's support or downloads page.

### Using a MIDI monitor

If there's no specification document, use a MIDI monitor to work out what the device can do. A
MIDI monitor is a utility that displays every MIDI message it receives. Connect the device, move
each control in turn, and note the message, channel and port it produces. Port names can be
checked the same way.

A monitor shows you what the device *sends*. Working out what it *accepts* (e.g. how to light a
button) is a matter of trial and error: send messages from the script and watch the device's
response. Start with the same note or CC the control sends, and try different values.

---

[↑ Back to contents](#contents)

## Initial setup

### Where scripts live

MPC looks for scripts in two `Devices` directories:

- The **user** directory, where you put your own scripts.
- The **system** directory, where MPC installs its official scripts. Treat this directory as
  read-only. (On standalone it is part of the read-only root filesystem.)

The paths of both directories on each platform are in
[Script locations](script-locations.md#the-two-devices-directories).

Place both files in the **user** `Devices` directory. Scripts may be grouped into further
sub-directories (the official scripts are grouped by manufacturer, e.g. `Devices/My Company/`).
MPC searches both `Devices` directories recursively for `.ini` files.

If two `.ini` files name a script file with the same name (for example, a user script that shares
its file name with one of the official scripts), MPC loads only one of them: the one with the
highest `scriptVersion` that this version of MPC supports. Scripts with an unsupported
`scriptVersion` are skipped entirely, even if their version is higher. If the versions are equal,
the script in the user directory wins.

### The `.ini` file

```ini
[info]
; Lines starting with ';' are comments.
device=My Controller
manufacturer=My Company
; Input/output ports. Repeat the key once per port.
input=My Controller,My Controller MIDI 1
input=My Controller Control,MIDIIN2 (My Controller)
output=My Controller,My Controller MIDI 1
output=My Controller Control,MIDIOUT2 (My Controller)
script=myController.lua
scriptVersion=1.0
```

| Key | Description |
| --- | ----------- |
| `device` | Human-readable device name, shown in MPC. |
| `manufacturer` | Human-readable manufacturer name. |
| `input` | One line per device **input port** (a port on which MPC *receives* messages from the device). Each line lists every name that port may have across platforms, comma-separated, with **no spaces around the commas**. Repeat the key for each port. |
| `output` | One line per device **output port** (a port on which MPC *sends* messages to the device). Same format as `input`. |
| `script` | File name of the Lua script. It must be a sibling of the `.ini` file. |
| `scriptVersion` | The scripting interface version the script was written against, as `major.minor`. The current interface version is shown in the version info panel in MPC preferences. A script loads only if its major version **equals** MPC's and its minor version is **less than or equal to** MPC's. |
| `checksum` | Used only to verify official scripts. Omit it from user scripts: it's never checked on desktop, and on standalone it's ignored when the Unverified Controller Scripts enhancement is enabled. |

#### Port names and port indices

MIDI port names often differ between macOS, Windows and Linux, and can be truncated by the OS. List
every variant you have seen on one line, for example:

```ini
input=My Controller MIDI Port,My Controller
input=My Controller DAW Port,MIDIIN2 (My Controller)
input=My Controller Software Control Port,My Controller Software Contro,MIDIIN3 (My Controller)
output=My Controller MIDI Port,My Controller
output=My Controller DAW Port,MIDIOUT2 (My Controller)
output=My Controller Software Control Port,My Controller Software Contro,MIDIOUT3 (My Controller)
```

The **order** of the `output` lines defines the zero-based port index used when sending MIDI from
the script. In the example above, the DAW port is output port `1`. Keep named constants for these
indices at the top of the script, with a comment tying them to the `.ini`:

```lua
local midiPortIndex = 0;   -- Port ordering must match ordering in .ini file
local dawPortIndex = 1;
```

To find a device's port names, connect it and look at the MIDI port list in MPC preferences (or
your OS's MIDI utility) on each platform you intend to support.

### The `.lua` file

The script must define the following functions on a table named after the script file (without the
extension). For `myController.lua` the table is `myController`. MPC creates this table before
running the script, so you add functions to it rather than creating it yourself.

All handlers must be defined, even if empty.

```lua
function myController.OnLoad()
    -- Called when the device connects. Reset script state, set up control mappings, start
    -- listening to properties, and send any initialisation messages to the device.
end

function myController.OnUnload()
    -- Called when the device disconnects. Stop listening to properties, remove every mapping made
    -- in OnLoad, and send any clean-up messages (e.g. turn lights off).
end

function myController.HandleMIDINoteOn(channel, note, velocity)
    -- Called for note-on messages on notes mapped with mappings.script.AddNoteToScript.
end

function myController.HandleMIDINoteOff(channel, note, velocity)
    -- Called for note-off messages on notes mapped with mappings.script.AddNoteToScript.
end

function myController.HandleMIDICC(channel, cc, value)
    -- Called for CC messages on CCs mapped with mappings.script.AddCCToScript.
end

function myController.HandleMIDISysex(sysexChars)
    -- Called for every sysex message from the device while sysex handling is enabled with
    -- mappings.script.SetHandleSysex(true).
end

function myController.HandleTimer()
    -- Called each time this device's timer fires (see deviceName.timer.Start).
end
```

MIDI channels are **zero-based** throughout the interface: channel `0` is MIDI channel 1, and channel
`9` is MIDI channel 10.

The script runs in a sandboxed Lua environment with only the `base`, `string`, `table`, `math`,
`package` and `debug` standard libraries available. There is no `io` or `os` library, so scripts
cannot read files or query the system clock directly; use `deviceName.timer.Now()` for timing.

---

[↑ Back to contents](#contents)

## Using the scripting interface

### Namespaces

A script talks to MPC through two namespaces:

| Namespace | Access pattern | Contains |
| --------- | -------------- | -------- |
| Device namespace | `deviceName.object.Function()` | Everything specific to *this* device: its MIDI mappings, MIDI output, timer, and its own clip matrix aperture. Shares its name with the `.lua` file. |
| `mpc` | `mpc.object.Function()` | Everything that affects the MPC application as a whole: tracks, sequencer, project, control surface, UI, modes, undo/redo, etc. |

Objects nest, so paths can be several levels deep, for example
`myController.mappings.controlSurface.qlinks` or `mpc.sequencer.quantiser`.

```lua
myController.midiOut.SendMIDINoteOn(0, 36, 127, 0);   -- device namespace
mpc.sequencer.TogglePlay();                           -- mpc namespace
```

### Functions

Functions perform an action and may return a value. They are called with a **dot**, not a colon:

```lua
mpc.sequencer.TogglePlay();
mpc.commandManager.Undo();
mpc.ui.ShowTUIFeedback("My Controller: Bank 2");
mpc.engineMode.RequestModeChange("Grid View");

if mpc.IsStandalone() then
    -- standalone-only behaviour
end
```

### Properties

Properties represent pieces of MPC state. Every property is an object with a `value` field, and
supports listening for changes. Properties are either **mutable** (readable and writable) or
**const** (read-only); attempting to set a const property is an error.

#### Reading and writing

```lua
local bpm = mpc.project.BPM.value;                    -- get

mpc.sequencer.MetronomeEnabled.value = true;          -- set
track.Mute.value = not track.Mute.value;              -- toggle
```

Every property also has generated getter and setter functions named `Get<Name>` and `Set<Name>`
(setter only for mutable properties). These are equivalent to using `.value`:

```lua
mpc.sequencer.SetMetronomeEnabled(true);
-- is the same as
mpc.sequencer.MetronomeEnabled.value = true;

local popup = mpc.engineMode.GetCurrentPopup();
-- is the same as
local popup = mpc.engineMode.CurrentPopup.value;
```

#### Value types

Property values are booleans, numbers or strings. Integer types are exposed as Lua integers, and
**enums are exposed as integers**. Continuous parameters such as volume, pan and sends are generally
normalised to the range `0.0`–`1.0`, so 7-bit MIDI values need scaling:

```lua
function myController.HandleMIDICC(channel, cc, value)
    if cc == volumeFaderCC then
        mpc.tracks.currentTrack.Volume.value = value / 127;
    end
end
```

#### Listening for changes

Use `listen` to be notified whenever a property changes. Note the **colon**: `listen`,
`listenOldNew` and `stopListening` are methods on the property object.

```lua
-- Callback receives the new value.
track.Mute:listen(function(isMuted) updateMuteLight(index, isMuted) end, deviceName);

-- Callback receives the old and new values (properties only, not signals).
mpc.engineMode.CurrentPopup:listenOldNew(function(oldPopup, newPopup)
    -- react to the transition
end, deviceName);

-- Remove the listener registered under this id.
track.Mute:stopListening(deviceName);
```

The second argument is a **listener id** string. It identifies your listener so that you can remove
it later with `stopListening(id)`. The official scripts use a `deviceName` constant (e.g.
`local deviceName = "myController";`) as the id for every listener.

Listeners are **not** called when they are first registered. To bring the device in sync with the
current state, read the value yourself straight after listening:

```lua
mpc.sequencer.Playing:listen(function(playing) updatePlayLight(playing) end, deviceName);
updatePlayLight(mpc.sequencer.Playing.value);
```

#### Rebinding listeners

When the thing a control refers to changes (the user banks to a different set of tracks, the
current track changes, a mode switches), a script will often want to stop listening to the old
properties and start listening to the new ones. A common pattern is a pair of `clear…Bindings` /
`refresh…Bindings` functions:

```lua
local function clearLightBindings()
    for i = 0, mpc.tracks.normalTracks.Count.value - 1 do
        mpc.tracks.normalTracks[i].Mute:stopListening(deviceName);
    end
end

local function refreshLightBindings()
    clearLightBindings();

    for i = 0, numTrackControls - 1 do
        local track = mpc.tracks.normalTracks[baseTrack + i];
        track.Mute:listen(function(isMuted) updateMuteLight(i, isMuted) end, deviceName);
        updateMuteLight(i, track.Mute.value);
    end
end

-- Rebind whenever the number of tracks changes.
mpc.tracks.Count:listen(function(count) refreshLightBindings() end, deviceName);
```

### Signals

Some objects expose **signals** rather than properties. A signal is listened to exactly like a
property (`listen` / `stopListening`), but has no `value`, cannot be set, and does not support
`listenOldNew`. Signals are generally used for events rather than state.

### Collections and indexing

Lists of objects such as tracks are indexed collections with a `Count` property. **Interface
collections are zero-based**, unlike ordinary Lua tables:

```lua
for i = 0, mpc.tracks.normalTracks.Count.value - 1 do
    local track = mpc.tracks.normalTracks[i];
    -- ...
end
```

Always bounds-check against `Count.value` before indexing, as the user can add and remove items at
any time. Two-dimensional collections are indexed `[column][row]`:

```lua
local clip = myController.clipMatrixAperture.clipProperties[col][row];
clip.Colour:listen(function(colour) updatePadColour(col, row, colour) end, deviceName);
```

Your *own* Lua tables remain one-based as usual, so take care when converting between the two
(`ipairs` index `n` usually corresponds to interface index `n - 1`).

### Reloading scripts

You can reload scripts while MPC is running, so you can try out changes without restarting:

| Platform | How to reload |
| -------- | ------------- |
| Desktop | Choose **Reload Controller Scripts** from the **Tools** menu. |
| Standalone | Turn the **UNVERIFIED CONTROLLER SCRIPTS** enhancement off and back on. |

---

[↑ Back to contents](#contents)

## Routing MIDI from the device

Incoming MIDI only reaches the script, or any mapped MPC controls, once it is explicitly mapped by the script.
Mappings are made through `deviceName.mappings`, normally in `OnLoad`, and every mapping must be removed again
(with the matching `Remove…` function) in `OnUnload` or when the script no longer wishes to receive that message.

There are two kinds of mapping:

### Mapping MIDI to the script

Send messages to the script's handler functions so that the script decides what they do:

```lua
myController.mappings.script.AddNoteToScript(channel, note);   -- -> HandleMIDINoteOn / HandleMIDINoteOff
myController.mappings.script.AddCCToScript(channel, cc);       -- -> HandleMIDICC
myController.mappings.script.SetHandleSysex(true);             -- -> HandleMIDISysex (all sysex)

myController.mappings.script.RemoveNoteToScript(channel, note);
myController.mappings.script.RemoveCCToScript(channel, cc);
myController.mappings.script.SetHandleSysex(false);
```

### Mapping MIDI directly to MPC controls

Route messages straight to an MPC control, so MPC handles them natively without passing through
the script. Prefer this where it fits: it is simpler and behaves identically to MPC's own hardware,
and in many cases is more performant.
Some examples:

```lua
-- Drum pads
myController.mappings.pads.AddNoteToMpcPad(9, note, padIndex);

-- Q-Link knobs (absolute or endless/relative encoders)
myController.mappings.controlSurface.qlinks.AddAbsoluteCCToQLink(0, cc, qlinkIndex);
myController.mappings.controlSurface.qlinks.AddInfiniteCCToQLink(0, cc, qlinkIndex);

-- Named hardware controls
myController.mappings.controlSurface.AddNoteToControl(0, note, "Tap Tempo");

-- Track mutes
myController.mappings.tracks.mutes.AddNoteToTrackMute(9, note, trackIndex);
```

A script can freely mix the two kinds, and can swap a control between them at runtime (e.g. pads
that launch clips in one mode and play drums in another).

### Unmapped MIDI

Any MIDI from a scripted device that is **not** mapped passes through to MPC's standard MIDI
pipeline, exactly as it would from a non-scripted MIDI device. For example, it can be recorded
to or played by a track whose MIDI input is set to that device.

Mapped notes and CCs are **consumed**: they go to the script or the mapped MPC control, and do not
reach the MIDI pipeline. This lets you, for example, use a keyboard's keys to play MPC tracks as
normal while its buttons and knobs drive the script.

Sysex is the exception. Sysex messages always pass through to the MIDI pipeline, even when
`SetHandleSysex(true)` is also sending them to `HandleMIDISysex`.

---

[↑ Back to contents](#contents)

## Sending MIDI to the device

Use `deviceName.midiOut` to send feedback such as button lights. The last argument is the
zero-based output port index (see [Port names and port indices](#port-names-and-port-indices)).

```lua
myController.midiOut.SendMIDINoteOn(channel, note, velocity, portIndex);
myController.midiOut.SendMIDICC(channel, cc, value, portIndex);
myController.midiOut.SendMIDISysex(sysexChars, portIndex);
```

Sysex messages are Lua strings of raw bytes, **without** the leading `F0` and trailing `F7`, which
are added for you. Incoming sysex in `HandleMIDISysex` uses the same format, so it can be compared
directly against constants:

```lua
-- Placeholder bytes: use the values from your device's MIDI implementation documentation.
local enterDawModeSysex = string.char(0x00, 0x01, 0x02, 0x03);

function myController.OnLoad()
    myController.midiOut.SendMIDISysex(enterDawModeSysex, controlPortIndex);
end

function myController.HandleMIDISysex(sysexChars)
    if sysexChars == someModeChangedSysex then
        -- ...
    end
end
```

---

[↑ Back to contents](#contents)

## Timers

Each device has one timer, used for hold-to-repeat buttons, long-press detection, deferred
updates and similar.

```lua
myController.timer.Start(400);       -- call HandleTimer every 400 ms until stopped
myController.timer.Stop();           -- stop; no-op if not running
local now = myController.timer.Now(); -- current time in milliseconds
```

- The timer **repeats** at the given interval until `Stop` is called.
- Calling `Start` while the timer is running restarts it with the new interval.
- Because there is only one timer, scripts that need several timed behaviours record timestamps
  with `timer.Now()` and check in `HandleTimer` which of them are due.

Long-press example:

```lua
function myController.HandleMIDINoteOn(channel, note, velocity)
    if note == bankButtonNote then
        bankButtonHeld = true;
        myController.timer.Start(holdThresholdMs);
    end
end

function myController.HandleMIDINoteOff(channel, note, velocity)
    if note == bankButtonNote then
        bankButtonHeld = false;
        myController.timer.Stop();
    end
end

function myController.HandleTimer()
    myController.timer.Stop();
    if bankButtonHeld then
        switchBankPool();
    end
end
```

---

[↑ Back to contents](#contents)

## Recommended script structure

The official scripts all follow the same layout. Following it makes scripts easier to read and
compare:

```lua
-----------------------------------------------------------------------------------------------
-- myController.lua
-----------------------------------------------------------------------------------------------

----------------------------------------- CONSTANTS -------------------------------------------
local deviceName = "myController";     -- also used as the listener id
local controlPortIndex = 0;            -- Port ordering must match ordering in .ini file

local playButtonNote = 91;
local faderCCs = { 48, 49, 50, 51, 52, 53, 54, 55 };

------------------------------------- SHARED VARIABLES ----------------------------------------
local shiftHeld = false;
local baseTrack = 0;

----------------------------------------- FUNCTIONS -------------------------------------------
-- Local helper functions, grouped by purpose, e.g.:
--   general utilities, control identification (isFader, isPad, ...),
--   control handlers (handleFader, handlePlay, ...),
--   lighting / feedback (updateLight, refreshLightBindings, clearLightBindings, ...)

local function resetState()
    shiftHeld = false;
    baseTrack = 0;
end

--------------------------- REQUIRED FUNCTIONS -------------------------
---------------------------- Called from C++ ---------------------------

function myController.HandleMIDINoteOn(channel, note, velocity) ... end
function myController.HandleMIDINoteOff(channel, note, velocity) ... end
function myController.HandleMIDICC(channel, cc, value) ... end
function myController.HandleMIDISysex(sysexChars) ... end
function myController.HandleTimer() ... end

function myController.OnLoad()
    resetState();
    -- send init sysex, add mappings, listen to properties, refresh lights
end

function myController.OnUnload()
    -- stop listening, turn lights off, remove mappings, send exit sysex
end
```

Keep helpers `local` so they do not leak into the global environment, and keep MIDI note/CC
numbers in named constants rather than inline.

---

[↑ Back to contents](#contents)

## Rules and pitfalls

- **Script state survives reconnection.** Top-level variables are *not* reset when a device is
  unplugged and plugged back in. Reset all mutable state at the start of `OnLoad` (a `resetState()`
  helper is the usual approach).
- **Clean up everything in `OnUnload`.** Every `Add…` mapping needs a matching `Remove…`, every
  `listen` needs a matching `stopListening`, `SetHandleSysex(true)` needs `SetHandleSysex(false)`,
  and the timer should be stopped. Turn the device's lights off and return it to its default mode if
  you changed it in `OnLoad`.
- **Listeners don't fire on registration.** Read `.value` yourself after `listen` to initialise
  device feedback.
- **Unmapped MIDI never reaches the script.** If a handler isn't being called, check that the
  note/CC is mapped on the right (zero-based) channel.
- **Interface collections are zero-based; Lua tables are one-based.**
- **Bounds-check collections against `Count.value`** before indexing; the user can add or delete
  tracks at any time.
- **Rebind when context changes.** If a control follows "the track in slot *n*" or "the current
  track", stop listening to the old object and listen to the new one whenever that mapping changes.
- **Don't flood the device.** Sending a large burst of MIDI (e.g. a full pad-matrix colour update)
  in one go can overwhelm some devices. Batch updates into fewer sysex messages where the device
  supports it, or queue them and drain the queue from `HandleTimer`.
- **Check `mpc.IsStandalone()`** where behaviour must differ between desktop and standalone hardware.
- **Use `mpc.ui.ShowTUIFeedback(...)`** to tell the user about state that isn't visible elsewhere,
  such as which bank of tracks the controller is currently on.

---

[↑ Back to contents](#contents)

## Finding your way around the interface

This guide intentionally shows patterns rather than listing the entire interface. To find the
objects, properties and functions you need:

1. **Read the [scripting interface reference](api-reference.md).** It lists every object,
   property, signal and function a controller script can reach in MPC 3.11.

2. **Read the installed controller scripts.** MPC installs its official scripts in the
   **system** `Devices` directory (see [Where scripts live](#where-scripts-live)). They cover most of the interface
   between them and are the best reference for real-world usage.

3. **Search across them.** `grep` for an object path such as `mpc.sequencer.` or
   `mappings.controlSurface.` to see every member the official scripts use and how they call it.

4. **Experiment.** Write a minimal script that maps a few notes to the script and calls functions
   from `HandleMIDINoteOn`, then observe the result in MPC. Show values with
   `mpc.ui.ShowTUIFeedback`, or write them with `print` (see
   [Output and debugging](lua-environment.md#output-and-debugging)). A virtual MIDI port (e.g. the
   IAC Driver on macOS) lets you do this without hardware.
