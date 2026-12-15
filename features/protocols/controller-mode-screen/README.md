# Controller Mode remote screen

✅ Standalone (in Controller Mode) · ➖ Desktop (host side) · ❌ Validator · ❌ Agent skill

In Controller Mode **the MPC receives a screen**: software on a computer draws it. The
**inMusic Remote Screen SDK** lets your own application on a computer draw on the touch screen
of an MPC or Force in [Controller Mode](../controller-mode/README.md) and receive its touches,
over USB. Your application renders the whole screen; the MPC shows what it is sent and sends
touches back. Pads, knobs and buttons arrive separately as ordinary USB MIDI, and audio as an
ordinary USB audio interface.

This is the same link the MPC desktop software uses with MPC hardware in Controller Mode.

```mermaid
flowchart LR
    subgraph Computer["Computer (host)"]
        App["Your application<br/>draws the screen"]
        SDK["Remote Screen SDK"]
        App --- SDK
    end
    subgraph MPC["MPC or Force in Controller Mode"]
        Screen["Touch screen"]
    end
    SDK -- "USB: screen pictures" --> Screen
    Screen -- "USB: touches" --> SDK
```

> [!IMPORTANT]
> **Controller Mode first.** The remote screen interface appears on USB only while the MPC is in
> Controller Mode. Until the user enters the mode on the device
> ([entering-and-leaving.md](../controller-mode/docs/entering-and-leaving.md)), your application
> finds nothing to connect to.

The SDK is published in its own repository,
[github.com/inmusic-software/mpc-remote-screen-sdk](https://github.com/inmusic-software/mpc-remote-screen-sdk), which holds the libraries, headers,
API reference and examples. This folder gives an overview and keeps a copy of the
[wire protocol specification](docs/protocol.md).

For a complete application built on the SDK, see
[MPC Virtual Monitor](https://github.com/inmusic-software/mpc-virtual-monitor): a demo that turns the MPC's screen into a virtual monitor for a
macOS or Windows computer.

Do not confuse this with [screen sharing](../screen-sharing/README.md), where the MPC *sends* its
screen: a standalone MPC keeps running its own software and shares its screen over the network.
Both have "Remote Screen" in their product names; the folder names say which way the screen
travels.

## Who this is for

- Developers of desktop or embedded applications that want to use an MPC or Force as a touch
  screen and control surface.
- Developers who want to implement the USB protocol themselves, for example on a platform the
  SDK does not support.

## Availability

| | Supported |
| --- | --- |
| Devices | Every MPC and Force model with a touch screen: MPC X, MPC X SE, MPC XL, MPC Live, MPC Live II, MPC Live III, MPC One, MPC One+, MPC Key 61, MPC Key 37, Force, and the second-generation MPC One and MPC Key 37. The SDK also supports some Denon DJ and Numark products. |
| Device mode | Controller Mode only. In standalone mode the remote screen interface is not on the USB bus. See [entering-and-leaving.md](../controller-mode/docs/entering-and-leaving.md). |
| macOS | 12 or later, Apple silicon and Intel (universal library) |
| Windows | 10 or later, x64 |
| Linux | x86_64 and aarch64 with glibc, including headless machines such as a Raspberry Pi |

The full device table, with USB vendor and product IDs, is in
[section 17 of the protocol](docs/protocol.md#17-device-table).

> [!IMPORTANT]
> Only one application at a time can open a device, so quit the MPC desktop software first.
Only one application at a time can open a device, so quit the MPC desktop software first.

SDK 2.0 works with MPC and Force firmware 3.11 or later.

## What the SDK provides

Version 2.0.0 is the current version.

| Part | What it is |
| --- | --- |
| C API (`include/inmusic/remote_screen.h`) | A stable C ABI, usable from any language with a C foreign-function interface |
| C++ wrapper (`include/inmusic/remote_screen.hpp`) | Header-only C++17 wrapper with RAII and exceptions |
| Libraries | A shared library for each platform, plus libusb as a separate shared library |
| API reference | Generated HTML |
| Examples | C (test pattern), C++ (finger painting) and Python (`ctypes`, no other dependencies), with a CMake project |
| Linux udev rule | Lets ordinary users open the device |
| Protocol specification | The document copied [here](docs/protocol.md) |

### How an application uses it

- Create one **context**. It finds every supported product as it is plugged in and unplugged.
  You do not choose a device type up front.
- The library runs USB and discovery on its own threads. Everything it reports reaches you as an
  **event** that you poll or wait for: device attached or detached, connected or disconnected,
  touch, power button, device details changed, gesture. Every function is thread-safe.
- **Open** a device when it is attached, then draw on it when it connects.
- **Draw** in one of two ways. You can pass the whole screen whenever it changes; the library sends
  only the 16 × 16 tiles that changed and never makes you wait. Or you can pass the rectangles
  that changed yourself. Pixels can be RGB24, BGR24, RGBA32 or BGRA32. After a reconnection the
  library sends your last frame again automatically.
- **Touches** arrive with a finger index and position. The library can also recognise gestures
  for you: tap, double tap, long press, drag, two-finger scroll and pinch.
- **Device control**: screen brightness, screensaver, and returning the device to standalone mode
  or powering it down.
- **Device details**: product, USB serial number, USB port path, firmware version and control
  protocol version. Use the serial number or port path to find the same unit's MIDI and audio
  ports through your platform's MIDI and audio APIs.

The [SDK's repository](https://github.com/inmusic-software/mpc-remote-screen-sdk) has the full API reference and working examples; start there. The
[MPC Virtual Monitor](https://github.com/inmusic-software/mpc-virtual-monitor) demo shows the SDK in a complete application.

### Version 1.x

Version 1.x was an older C++ static library supplied only under NDA. It found only MPC X and the
original MPC Live. Version 2.0 is not compatible with it and replaces it.

## Implementing the protocol yourself

The SDK is the supported way to drive the screen. If you need to implement the protocol
directly, [docs/protocol.md](docs/protocol.md) is the complete specification:

- USB descriptors, endpoints and Windows driver binding;
- message framing and service multiplexing;
- the session and keep-alive;
- control messages: handshake, brightness, screensaver, clock, battery, power key, mode
  changes;
- the image stream and its compression;
- touch input;
- the device table, known limitations and worked byte examples.

`docs/protocol.md` is a copy of `docs/protocol/protocol.md` from SDK 2.0.0, protocol
revision 1. If the two ever differ, the copy in the [SDK's repository](https://github.com/inmusic-software/mpc-remote-screen-sdk) is the authoritative one.

## Contents

| Path | What it is |
| --- | --- |
| [docs/protocol.md](docs/protocol.md) | The Remote Screen wire protocol specification, copied from the SDK |

There are no examples or skills here. The examples are in the [SDK's repository](https://github.com/inmusic-software/mpc-remote-screen-sdk), and
[MPC Virtual Monitor](https://github.com/inmusic-software/mpc-virtual-monitor) is a complete demo application.

## Next steps

- Start with the [SDK's repository](https://github.com/inmusic-software/mpc-remote-screen-sdk): API reference and examples.
- [Controller Mode](../controller-mode/README.md): how the MPC enters and leaves the mode, what it
  shows, and how its pads, knobs and buttons reach the computer.
- [Control-surface MIDI](../controller-mode-midi/README.md): read the same unit's pads, knobs and buttons.
- [Screen sharing](../screen-sharing/README.md): a standalone MPC sends its screen over the
  network (a different protocol).
