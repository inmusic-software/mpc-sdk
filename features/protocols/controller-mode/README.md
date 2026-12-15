# Controller Mode

✅ Standalone (as the device) · ➖ Desktop (host side) · ❌ Validator · ❌ Agent skill

In Controller Mode a standalone-capable MPC stops running its own MPC software and becomes a
USB peripheral of a computer: a control surface (pads, knobs, buttons), a touch display, and on
most models an audio interface, MIDI interface and card/drive reader.

The **computer** runs the application and draws every pixel shown on the MPC's screen. The MPC
decompresses the pictures it is sent, shows them, and sends touches back.

```mermaid
flowchart LR
    subgraph Computer["Computer (host)"]
        App["Your application<br/>or MPC desktop software"]
        SDK["Remote Screen SDK"]
        MIDI["Operating system<br/>MIDI API"]
        App --- SDK
        App --- MIDI
    end
    subgraph Device["MPC or Force in Controller Mode"]
        Screen["Touch screen"]
        Controls["Pads, Q-Links, buttons,<br/>LEDs, OLEDs"]
        Other["Audio interface, MIDI sockets,<br/>card or drive (most models)"]
    end
    SDK -- "USB: pictures to the MPC" --> Screen
    Screen -- "USB: touches to the computer" --> SDK
    MIDI <-->|"USB MIDI: notes, CCs, LED and pad colour messages"| Controls
    Computer <-.->|"ordinary USB audio, MIDI and storage"| Other
```

The screen and touches use the [remote screen protocol](../controller-mode-screen/docs/protocol.md);
the controls use ordinary USB MIDI ([control-surface.md](docs/control-surface.md)).

This is how the MPC desktop software uses the hardware. Third-party software uses the same link
through the Remote Screen SDK (see [Controller Mode remote screen](../controller-mode-screen/README.md)), a library for macOS,
Windows and Linux. Its wire protocol is specified in
[../controller-mode-screen/docs/protocol.md](../controller-mode-screen/docs/protocol.md).

This folder covers the MPC side: entering and leaving the mode, what the MPC shows, which models
take part, and how their pads, knobs and buttons reach the computer.

Do not confuse this with [screen sharing](../screen-sharing/README.md), where the MPC keeps
running standalone and *sends* its screen over the network to a viewer. Both have "Remote
Screen" in their product names, but they work in opposite directions and share nothing else.

## Who this is for

- Developers of desktop software who want to draw on an MPC's screen and receive its touches and
  controls.
- Developers who need to know what the hardware exposes over USB in this mode.

## Availability

| Environment | Role |
|---|---|
| MPC hardware with a built-in touch screen | The device. Enters Controller Mode from its own UI. |
| Computer | The host. Runs the MPC desktop software (macOS, Windows), or software built with the Remote Screen SDK (macOS, Windows, Linux). |

See [docs/models.md](docs/models.md) for the models and their USB identities.

The Remote Screen SDK works with MPC and Force firmware 3.11 or later.

## Quick start

1. Connect the MPC's USB device port to the computer.
2. On the MPC, press the Controller Mode button in the touch UI and confirm
   "Enter controller mode". The MPC restarts and shows **Looking for computer**.
3. On the computer, start the host application. When it connects, the MPC shows the picture the
   host sends.
4. To leave, the host asks the MPC to restart as standalone, or the user presses **STANDALONE**
   on the MPC while no host is connected.

To write a host, use the [Remote Screen SDK](../controller-mode-screen/README.md) for the screen and
touches, and the operating system's MIDI API for the controls
([docs/control-surface.md](docs/control-surface.md); the messages are in
[Control-surface MIDI](../controller-mode-midi/README.md)).

## Contents

| Path | What it is |
|---|---|
| [docs/models.md](docs/models.md) | Supported models, USB vendor and product IDs, what each model forwards to the host |
| [docs/entering-and-leaving.md](docs/entering-and-leaving.md) | How the device enters and leaves the mode, and what it shows |
| [docs/control-surface.md](docs/control-surface.md) | How pads, knobs and buttons reach the host |
| [../controller-mode-screen/](../controller-mode-screen/README.md) | The Remote Screen SDK and the USB wire protocol (screen, touch, keep-alive, control messages) |

Examples are in the [Remote Screen SDK's repository](https://github.com/inmusic-software/mpc-remote-screen-sdk). [MPC Virtual Monitor](https://github.com/inmusic-software/mpc-virtual-monitor) is a
complete demo application that uses the MPC as a virtual monitor for a macOS or Windows computer.

## Next steps

- Read [entering-and-leaving.md](docs/entering-and-leaving.md) for what the user and the MPC do.
- Draw the screen: [Controller Mode remote screen](../controller-mode-screen/README.md).
- Read the controls: [Control-surface MIDI](../controller-mode-midi/README.md).
