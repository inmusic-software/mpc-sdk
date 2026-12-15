# Which controller or screen feature do I need?

Several MPC features involve "controllers", "MIDI control" or a "remote screen", and their names
are easy to mix up. They differ in **which way control flows** (something else drives MPC, or MPC
drives something else) and **over which link** (MIDI, USB or the network). Use this page to find
the right one, then read that feature's README and check its Availability table.

## At a glance

```mermaid
flowchart LR
    Ctrl["External MIDI keyboard<br/>or controller"]
    MPC(["MPC"])
    Gear["External synth,<br/>sound module or DAW"]
    Host["Software on<br/>a computer"]
    Ctrl -->|"MIDI Learn map"| MPC
    Ctrl <-->|"MIDI controller script<br/>(with lights and displays)"| MPC
    MPC -->|"MIDI control scene"| Gear
    Host <-->|"Ableton Live Control<br/>(MIDI)"| MPC
    Host <-->|"Controller Mode<br/>(USB: screen and MIDI controls)"| MPC
    MPC -->|"Screen sharing<br/>(network: screen out, input back)"| Host
```

The arrows show which way control flows. An external controller drives MPC through a MIDI Learn
map, or through a controller script that also lights its LEDs and displays. A MIDI control scene
makes the MPC's own controls drive other gear. Software on a computer can drive the MPC's Live
Control screens, or use the whole MPC as its control surface and display in Controller Mode. In
screen sharing the MPC sends its screen to a viewer, which can send input back.

| Feature | Who controls whom | Link | Standalone / desktop | What you write |
| --- | --- | --- | --- | --- |
| [Controller Mode](../features/protocols/controller-mode/README.md) | Software on a computer uses the MPC hardware as its control surface and touch display | USB | The MPC enters the mode from its own UI; the computer runs the MPC desktop software or your own host | A host application (screen through the Remote Screen SDK, controls through the OS MIDI API) |
| [Control-surface MIDI](../features/protocols/controller-mode-midi/README.md) | Your software reads an MPC or Force's buttons, pads and knobs, and lights its LEDs, pads and OLEDs | USB MIDI | Any MPC or Force hardware, not the MPC software. A standalone MPC or Force must be in Controller Mode; MPC Studio mk II needs nothing switched on | Code that sends and receives the per-model MIDI messages |
| [Controller Mode remote screen](../features/protocols/controller-mode-screen/README.md) | Your software draws the MPC's screen and receives its touches | USB | Controller Mode only; the SDK runs on macOS, Windows and Linux | An application using the Remote Screen SDK, or your own implementation of its USB protocol |
| [Screen sharing](../features/protocols/screen-sharing/README.md) | A viewer on a computer shows a standalone MPC's screen and can operate it | Network (TCP/IP over Wi-Fi or Ethernet) | Standalone only, as an opt-in beta Enhancement; not in the desktop software | A viewer or client for the network protocol (or use the Remote Screen Viewer) |
| [Ableton Live Control](../features/protocols/ableton-live-control/README.md) | Other software drives the MPC's Live Control screens, pads and buttons | MIDI, over the Remote MIDI network service or, on newer models, a USB MIDI port | Standalone only; the mode does not exist in the desktop software | A host that implements the MIDI protocol |
| [MIDI Learn maps](../features/formats/midi-learn-maps/README.md) | An external MIDI keyboard or controller drives MPC functions | MIDI, over any connection | Desktop (application and plugin); the standalone UI cannot currently choose a map | An `.xmm` XML file; no code |
| [MIDI controller scripts](../features/code/midi-controller-scripts/README.md) | An external MIDI controller drives MPC, with feedback to its lights and displays | MIDI, over any connection | Desktop from 3.10.0; standalone from 3.11 with the Unverified Controller Scripts enhancement | An `.ini` file and a Lua script |
| [MIDI control scenes](../features/formats/midi-control-scenes/README.md) | The MPC's own pads, Q-Links and buttons send MIDI to other gear or a DAW | MIDI out | Standalone, and desktop through a connected MPC | An `.mcn` scene file |

## If you want to…

- **Use your keyboard's knobs and pads to drive MPC functions, without code** →
  [MIDI Learn maps](../features/formats/midi-learn-maps/README.md).
- **Give a MIDI controller deep integration, with lights and displays that follow MPC** →
  [MIDI controller scripts](../features/code/midi-controller-scripts/README.md).
- **Make the MPC's pads and knobs control a synth or a DAW** →
  [MIDI control scenes](../features/formats/midi-control-scenes/README.md).
- **Use MPC hardware as the controller and screen for your own computer software** →
  [Controller Mode](../features/protocols/controller-mode/README.md), then
  [Control-surface MIDI](../features/protocols/controller-mode-midi/README.md) for the controls and
  [Controller Mode remote screen](../features/protocols/controller-mode-screen/README.md) for the
  screen.
- **Light an MPC or Force's pads and LEDs, or draw on its OLEDs, from your code** →
  [Control-surface MIDI](../features/protocols/controller-mode-midi/README.md).
- **See, record or operate a standalone MPC's screen from a computer** →
  [Screen sharing](../features/protocols/screen-sharing/README.md).
- **Drive the MPC's clip matrix, mixer and device screens from a DAW or tool other than Ableton
  Live** → [Ableton Live Control](../features/protocols/ableton-live-control/README.md).

## The two screen features

Both have "Remote Screen" in their product names, but the screen travels in opposite directions
and they share nothing else.

- **Screen sharing: the MPC sends its screen.** A standalone MPC keeps running its own software,
  draws its own screen and sends it over the network to a viewer on a computer, which can
  optionally send touch, mouse and key input back. On the MPC it is the **Remote Screen**
  preference; the computer application is the
  [Remote Screen Viewer](https://github.com/inmusic-software/mpc-remote-screen).
- **Controller Mode remote screen: the MPC receives a screen.** In Controller Mode, software on a
  computer draws every pixel and sends it over USB; the MPC shows it and sends touches back. Your
  software uses the
  [Remote Screen SDK](https://github.com/inmusic-software/mpc-remote-screen-sdk), the same link the
  MPC desktop software uses with MPC hardware.

## Combinations

- **Controller Mode, control-surface MIDI and Controller Mode remote screen work together.** A
  host for an MPC in Controller Mode draws the screen through the Remote Screen SDK and reads the
  pads, knobs and buttons as ordinary USB MIDI, using the messages in control-surface MIDI. The
  remote screen interface is only on the USB bus in Controller Mode. Use the SDK's device details
  (USB serial number or port path) to find the same unit's MIDI ports.
- **Only one application at a time can open a device** in Controller Mode, so quit the MPC desktop
  software before running your own host.
- **MIDI Learn maps and controller scripts can be used on the same device.** Neither disables the
  other. The script sees incoming MIDI first and wins for every message it maps; the map can
  still drive anything the script leaves unmapped. See
  [Relationship to other features](../features/formats/midi-learn-maps/docs/relationship-to-other-features.md).
- **A MIDI Learn map can open MIDI Control mode** (target 103), and MIDI Learn handles incoming
  MIDI before the stage that serves MIDI Control mode. Whether a map and a scene can compete for
  the same message is not yet confirmed.
- Controller scripts and MIDI control scenes share control names, but work in opposite
  directions: a script lets an external controller drive MPC, a scene makes the MPC's controls
  send MIDI out.
