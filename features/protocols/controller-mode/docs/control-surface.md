# The control surface in Controller Mode

Pads, Q-Link knobs, buttons, the data wheel and LEDs do **not** travel over the screen
interface. They use USB MIDI, as they do for every MPC controller. Only touches use the screen
interface (see the protocol's
[touch input service](../../controller-mode-screen/docs/protocol.md#13-touch-input-service)).

How the MIDI device appears depends on the model (see [models.md](models.md)):

| Kind of model | What the host sees |
|---|---|
| Control surface is a separate USB device | A USB MIDI device with vendor ID `0x09E8` and product ID equal to the model ID (for example `0x003A` for MPC X), attached through the MPC's internal hub alongside the screen device |
| Control surface is forwarded | The MIDI function of the Controller Mode device itself (product ID `0x1000` + model ID). The MPC relays MIDI between its internal control surface and the host. |

## MIDI without the screen connection

The control surface's MIDI ports work as soon as the MPC is in Controller Mode and the computer
has enumerated it. They do not depend on the screen connection: an application can use MIDI
alone, without the Remote Screen SDK, and the MPC keeps passing pad, knob and button messages and
accepting LED and pad colour messages while it shows **Looking for computer** or **Waiting**.

- On models whose control surface is a separate USB device, MIDI goes straight from the control
  surface to the computer.
- On forwarded models the MPC relays it. If the computer disconnects or unconfigures the MPC's
  USB device, the MPC resets its control surface, so send LED and pad colours again after
  reconnecting. Pad and button messages that the computer does not read within a fraction of a
  second are discarded, not queued.

## Port names

**Separate USB device.** The computer sees the control surface's own USB MIDI device:

| Model | Device name | Ports |
|---|---|---|
| MPC X, MPC X SE | `MPC X Controller` | `MPC Public`, `MPC Private`, `MPC MIDI Port A` onwards |
| MPC Live | `MPC Live Controller` | as MPC X |
| MPC Live II | `MPC Live II` | as MPC X |
| Force | `Akai Pro Force` | `Akai Pro Force Public`, `Akai Pro Force Private`, `Akai Pro Force MIDI Port` |

Use the **Public** port for the messages in [Control-surface MIDI](../../controller-mode-midi/README.md).
The **Private** port is reserved for MPC. A model may not have every lettered port listed.

**Forwarded.** The MIDI interface is named `<product string> MIDI`, for example `MPC XL MIDI`. It
has the same ports as the control surface, in the same order. The port labels the computer shows
can differ between operating systems, so identify the ports by order, not by name.

> **TODO:** the ports of MPC Studio mk II.

The messages themselves (note and controller numbers for pads, Q-Links and buttons, pad
pressure, LEDs, pad colours and OLED displays) are specified per model in
[Control-surface MIDI](../../controller-mode-midi/README.md).

The [Remote Screen SDK](../../controller-mode-screen/README.md) does not deliver control-surface events:
the host opens the MIDI ports with its usual MIDI API. On models where the control surface is a
function of the Controller Mode device, the MIDI interface is named `<product string> MIDI` (see
[models.md](models.md) for the product strings). To pick out the ports of one unit when several
are connected, match the USB serial number or port path, which the SDK reports for each device.
