# Script lifecycle and callbacks

When a controller script is loaded, which functions MPC calls on it, and with what arguments.
Describes MPC 3.11; subject to change.

## Callbacks

All callbacks are functions on the device table (named after the script file). Define all seven,
even if empty.

| Function | Arguments | Called when |
| --- | --- | --- |
| `OnLoad()` | none | All the device's ports have connected (see below). |
| `OnUnload()` | none | A port has disconnected, the script is being removed or reloaded, or MPC is shutting down. |
| `HandleMIDINoteOn(channel, note, velocity)` | integers | A note-on arrives for a note mapped with `mappings.script.AddNoteToScript`. |
| `HandleMIDINoteOff(channel, note, velocity)` | integers | A note-off arrives for a note mapped with `mappings.script.AddNoteToScript`. |
| `HandleMIDICC(channel, cc, value)` | integers | A control change arrives for a CC mapped with `mappings.script.AddCCToScript`. |
| `HandleMIDISysex(sysexChars)` | string | Any sysex message arrives while `mappings.script.SetHandleSysex(true)` is in effect. |
| `HandleTimer()` | none | The device timer started with `timer.Start(intervalMs)` fires. |

Argument details:

| Argument | Range | Notes |
| --- | --- | --- |
| `channel` | 0-15 | Zero-based: 0 is MIDI channel 1. |
| `note`, `cc` | 0-127 | |
| `velocity`, `value` | 0-127 | |
| `sysexChars` | Lua string | The message's bytes **without** the leading `F0` and trailing `F7`. Read bytes with `string.byte`. |

Behaviour worth knowing:

- A note-on with velocity 0 is delivered as a **note-off** (`HandleMIDINoteOff`), following the
  usual MIDI convention.
- Only note-on, note-off, control change and sysex can reach the script. Pitch bend, aftertouch,
  program change and other message types cannot be mapped to the script; they pass through to
  MPC's normal MIDI pipeline.
- The handlers are not told which of the device's input ports a message arrived on. Mappings apply
  to all of the device's input ports.
- Return values are ignored.
- Sysex messages shorter than one data byte (i.e. `F0 F7`) are not delivered.

> [!NOTE]
> **sysex bytes:** In the current implementation, incoming sysex is handed to the script
> as Lua source text in a single-quoted string. A message whose data contains the byte `0x27`
> (`'`), `0x5C` (`\`), `0x0A` or `0x0D` may therefore fail to be delivered, or be delivered with
> altered content. Device replies made up of other 7-bit values are unaffected.

## Sequence of events

1. **Scan.** MPC finds and validates the `.ini` file
   ([Script locations](script-locations.md)).
2. **Namespace creation.** MPC creates a global Lua table named after the script file and fills it
   with the device objects (`mappings`, `midiOut`, `timer`, `clipMatrixAperture`).
3. **Script execution.** The `.lua` file is run once, top to bottom. This is where the script
   defines its callbacks and its `local` state. The device does not have to be connected.
   Do not send MIDI, add mappings or touch `mpc` at file scope: the device's ports may not be
   connected and the `mpc` namespace may not be available yet. Do that work in `OnLoad`.
4. **`OnLoad`.** Called when the `mpc` namespace is available and every `input` and every `output`
   port listed in the `.ini` file is connected.
   (During MPC start-up, when the `mpc` namespace first becomes available, the check is looser:
   `OnLoad` is called if all the inputs *or* all the outputs are already connected.)
5. **Running.** Handlers are called as mapped MIDI arrives; listener functions registered with
   `listen` are called when properties change; `HandleTimer` is called while the timer runs.
6. **`OnUnload`.** Called when any one of the listed ports disconnects. The script itself stays
   loaded: its table, its top-level `local` variables and any listeners or mappings it did not
   remove all remain.
7. **Reconnection.** When all ports are connected again, `OnLoad` is called again. The file is
   **not** re-run, which is why state must be reset in `OnLoad` (or `OnUnload`).

`OnUnload` is also called (if the script is currently loaded) when the script is removed by a
rescan, for example when the Unverified Controller Scripts enhancement is switched off, and when
MPC shuts down. `OnLoad` and `OnUnload` always alternate; neither is called twice in a row.

## Threading and timing

- Everything in a controller script runs on MPC's main (user-interface) thread: the top-level
  code, every callback and every listener function. Scripts never run concurrently with each
  other, and no locking is needed.
- Because of this, a slow callback stalls MPC's user interface. Keep handlers short; never
  busy-wait. Use the timer for anything delayed or repeated.
- Mapped notes and CCs are queued from the audio thread to the main thread, so script-handled
  MIDI has more latency and jitter than MIDI mapped directly to an MPC control with
  `mappings.pads`, `mappings.controlSurface` or `mappings.tracks`. Use direct mappings for
  anything performance-critical, such as drum pads.
- MIDI sent with `midiOut` is queued to the audio thread and sent from there; the `Send…` call
  returns immediately.
- A mapped note or CC is consumed even if the script's handler does nothing with it.
- Outgoing sysex is queued; if more than 1024 sysex messages are waiting to be sent, further ones
  are dropped.

## Errors

| Situation | What happens |
| --- | --- |
| Syntax or runtime error while the file is first run | The error is written to MPC's standard output. Callbacks defined before the error exist; later ones do not. |
| A callback is not defined | The call fails; the error is written to standard error. Nothing else is affected. |
| A runtime error inside a callback | That call is abandoned and the error (with a Lua traceback) is written to standard error. The script stays loaded and later callbacks are still called. |
| A runtime error inside a listener function | Not yet verified; assume the call is abandoned in the same way. |
| `OnLoad` fails part-way | The script is still considered loaded: `OnUnload` will be called on disconnect, and must cope with partially completed setup. |
| Setting a read-only property | A Lua error in the calling function. |

There is no on-screen error report. See
[Lua environment](lua-environment.md#output-and-debugging) for ways to see what a script is doing.

## The timer

Each device has exactly one timer.

| Call | Effect |
| --- | --- |
| `timer.Start(intervalMs)` | `HandleTimer` is called every `intervalMs` milliseconds until stopped. Calling `Start` again restarts the interval from the moment of the call. |
| `timer.Stop()` | Stops the timer. No effect if it is not running. |
| `timer.Now()` | A millisecond counter for measuring elapsed time between two calls. |

The timer is not stopped automatically when the device disconnects: call `timer.Stop()` in
`OnUnload`.

## Clean-up checklist for `OnUnload`

- `stopListening(id)` on every property the script listened to.
- The matching `Remove…` for every `Add…` mapping; `SetHandleSysex(false)`.
- `timer.Stop()`.
- `clipMatrixAperture.Hide()` if the script called `Show()`.
- Turn off the device's lights and return it to its default mode. MIDI sent from `OnUnload` after
  an unplug goes nowhere and is harmless; it matters when the script is unloaded while the device
  is still connected.
