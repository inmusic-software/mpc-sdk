# Relationship to other features

## Controller scripts

[Controller scripts](../../../code/midi-controller-scripts/README.md) (`.ini` + `.lua` in a `Devices`
folder) and MIDI Learn maps are independent. A device can have both: neither disables the other,
and a script does not change a port's CONTROL setting.

Incoming MIDI passes through the **controller-script stage first** and MIDI Learn afterwards:

1. If a script is active for the port the message came from and the script has mapped that message
   (to itself or straight to an MPC control), the script consumes it. **MIDI Learn never sees it.**
2. Otherwise the message continues. If the port has **CONTROL** switched on, MIDI Learn matches it
   against the loaded map, and against any project MIDI Learn assignments.
3. Messages that neither consumes continue to MPC's normal MIDI input, for example to play the
   current track.

So **the script wins** for every message it maps, and the map can still drive anything the script
leaves unmapped. To avoid confusing double control, either switch CONTROL off for a scripted
device's ports, or load a map that does not use the messages the script handles.

Other differences that matter when choosing between them:

| | MIDI Learn map (`.xmm`) | Controller script |
| --- | --- | --- |
| Selected | Manually: one map at a time for all CONTROL ports | Automatically, per device, by port name |
| Port-name matching | Exact and case-sensitive; no handling of Windows "2- " prefixes | See the [`.ini` reference](../../../code/midi-controller-scripts/docs/ini-file-reference.md) |
| Feedback to the device (lights, displays) | None, apart from a one-off preamble | Full |
| Targets | The fixed list in [Target controls](target-controls.md) | The scripting interface |
| Standalone | No UI to choose a map in the current software ([details](loading-and-selection.md#standalone-hardware-and-the-plugin)) | Yes, with the Unverified Controller Scripts enhancement for third-party scripts |

## Project MIDI Learn

The MIDI Learn **Project** tab assigns MIDI to arbitrary parameters. Those assignments are saved
in the project (see the `midiLearnSettings` section in the
[project format](../../projects/docs/project-outline.md)), not in `.xmm` files. They are
matched at the same time as the loaded global map: a message that is assigned in both triggers
both.

## MIDI control scenes

MIDI control scenes (`.mcn`, MIDI Control mode) are a separate feature, documented in
[MIDI control scenes](../../midi-control-scenes/README.md). A map can open MIDI Control mode through target 103,
"Mode MIDI Control". In MPC's input processing, MIDI Learn runs before the stage that serves
MIDI Control mode, so a message consumed by MIDI Learn does not reach it.

A map and a scene can compete. In MIDI Control mode, MPC matches incoming MIDI against the scene to
light the controls' LEDs. MIDI Control mode does not switch MIDI Learn off, so a message that the
loaded map assigns (from a port enabled for MIDI Learn) never reaches the scene, and its LED
feedback does not follow it. Avoid assigning, in a global map, the messages a scene uses.
