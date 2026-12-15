# Entering and leaving Controller Mode

Controller Mode is a separate start-up state of the MPC's firmware, not a screen inside the
standalone software. Switching in either direction **restarts** the MPC's software. The choice
is stored on the device, so a unit powered off in Controller Mode powers on in Controller Mode.

## Entering

| Step | What happens |
|---|---|
| 1 | The user presses the Controller Mode button in the standalone touch UI. |
| 2 | The MPC asks for confirmation ("Enter controller mode"). |
| 3 | The MPC ejects its drives, records that it should start in Controller Mode, and restarts its software. |
| 4 | The MPC switches its USB device port to the Controller Mode device (see [the protocol's USB transport](../../controller-mode-screen/docs/protocol.md#5-usb-transport)) and shows **Looking for computer**. |

A host cannot put a standalone MPC into Controller Mode. The MPC software enters it only from its
own Controller Mode button, and has no MIDI, USB or network command for it.

## Connection states shown on the MPC

| State | Screen | Cause |
|---|---|---|
| Looking for computer | Connecting animation, with **STANDALONE** and shut-down options | No host has completed the [keep-alive handshake](../../controller-mode-screen/docs/protocol.md#10-ping-pong-service-keepalive) |
| Connected (Computer Mode) | The picture sent by the host | Handshake complete |
| Waiting | The last picture, dimmed, with a connecting animation | No keep-alive from the host for 4 seconds, or no sign that the host's UI is running for 4 seconds |
| Looking for computer | as above | No keep-alive for a further 8 seconds, or the host said goodbye |

Models with a battery (MPC Live, MPC Live II and MPC Live III), when running on battery, power
down about 60 seconds after starting in Controller Mode if no computer has connected over USB.
For the last 50 seconds they show "Your <product> will power down shortly. Tap here to prevent
this." Touching the screen, or a computer connecting over USB, cancels the power-down. The
computer counts as connected once it has enumerated the MPC over USB, even if it only uses MIDI.

## Leaving

| Who | How | Result |
|---|---|---|
| Host | Sends the control message `smex.restart.standalone` | The MPC restarts as a standalone MPC |
| Host | Sends `smex.restart.powerdown` | The MPC powers down |
| User | Presses **STANDALONE** on the MPC while it is looking for a computer, and confirms that drives have been ejected on the computer | The MPC restarts as a standalone MPC |
| User | Presses the MPC's power button while connected | The MPC sends `smex.powerkey` to the host. The host decides what to do. The MPC software asks the user, then sends `smex.restart.powerdown`. |
| User | Presses the power button while not connected | The MPC offers to shut down |

Before asking the MPC to restart or power down, a host should have the user eject any of the
MPC's drives that are mounted on the computer. Removing them without ejecting can damage the
file system.

Closing the host application does not return the MPC to standalone: it goes back to
**Looking for computer**.
