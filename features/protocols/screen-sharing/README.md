# Screen sharing

⚠️ Standalone (beta enhancement) · ❌ Desktop · ❌ Validator · ✅ Agent skill

In screen sharing **the MPC sends its screen**. It shares the touch screen of a
**standalone MPC** over the network. A viewer on a
computer connects to the MPC, shows what is on its screen, and can optionally operate it with
mouse, touch and keyboard and listen to its main output.

The MPC is the server and draws its own screen. The computer only watches (and optionally
controls). This is the opposite of [Controller Mode remote screen](../controller-mode-screen/README.md),
where the MPC *receives* a screen: the computer draws it and the MPC hardware is its display and
control surface.

```mermaid
flowchart LR
    subgraph MPC["Standalone MPC (server)"]
        Soft["MPC software<br/>draws its own screen"]
    end
    subgraph Computer["Computer (client)"]
        Viewer["Remote Screen Viewer<br/>or your own client"]
    end
    Soft -- "screen pictures, audio (optional)" --> Viewer
    Viewer -- "mouse, touch, keyboard (optional)" --> Soft
```

One TCP connection to port 7447 on the MPC carries everything
([wire-protocol.md](docs/wire-protocol.md)). This SDK describes protocol version 2.

On the MPC the feature is the **Remote Screen** preference, and the computer application is the
**Remote Screen Viewer**. These docs call the feature "screen sharing" to keep it apart from the
Controller Mode remote screen.

| | Screen sharing | Controller Mode remote screen |
|---|---|---|
| Who runs the MPC software | The MPC hardware (standalone) | The computer |
| Who renders the screen picture | The MPC hardware | The computer |
| Link | TCP/IP network (Wi-Fi, Ethernet) | USB cable |
| Direction of pixels | MPC to computer | Computer to MPC |
| Direction of touch input | Computer to MPC (optional) | MPC to computer |
| Typical use | Screen capture, teaching, support, remote operation, test automation | Using the hardware as a controller for desktop software |

## Who this is for

- Developers building their own viewer, a screen recorder, or test automation that drives a
  standalone MPC over the network.
- Anyone who needs to know exactly what the feature exposes on the network.

The Remote Screen Viewer application, for macOS, Windows and Linux, is available from
[github.com/inmusic-software/mpc-remote-screen](https://github.com/inmusic-software/mpc-remote-screen).

## Availability

| Environment | Available | Available in |
|---|---|---|
| Standalone MPC hardware | ✅ Yes, as an opt-in beta "Enhancement" in Preferences | 3.10.1 or later |
| MPC desktop software (macOS, Windows) | ❌ No | – |

The firmware of every standalone MPC and Force model includes it; see
[MPC models](../../../docs/mpc-models.md).

> [!IMPORTANT]
> Screen sharing is an *Enhancement*: an unsupported beta feature that the user must switch on, and
> that is off by default.

## Quick start

1. On the MPC, open **Preferences**, go to the **Enhancements** tab, and switch on
   **Enable Enhancements**, then **Remote Screen**.
2. The MPC shows its network address(es) and a password. Note them. (The password is also shown,
   and can be changed, in the **Remote Screen (Beta)** section that appears on the same tab.)
3. Connect a viewer to that address on TCP port **7447** and give it the password.

To check the connection without a viewer, run the example client, which saves one frame. Run from
the repository root:

```sh
python3 features/protocols/screen-sharing/examples/screenshot.py <mpc-address> --password <password> --out screen.ppm
```

## Contents

| Path | What it is |
|---|---|
| [docs/enabling-and-settings.md](docs/enabling-and-settings.md) | The user-facing settings, the password, what the MPC shares, security notes |
| [docs/wire-protocol.md](docs/wire-protocol.md) | The network protocol: framing, login, screen updates, pixel formats, codecs, flow control |
| [docs/input-and-audio.md](docs/input-and-audio.md) | Sending touch, mouse and key events to the MPC; receiving its audio |
| [examples/](examples/README.md) | A minimal working client in Python |
| [skills/build-screen-sharing-client/SKILL.md](skills/build-screen-sharing-client/SKILL.md) | Instructions for an AI agent writing a client |

## Next steps

- Read [wire-protocol.md](docs/wire-protocol.md), then [input-and-audio.md](docs/input-and-audio.md).
- Start from the minimal Python client in [examples/](examples/README.md).
- Want to draw the MPC's screen from a computer instead? See [Controller Mode remote screen](../controller-mode-screen/README.md).
