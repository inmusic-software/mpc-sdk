# Models

Controller Mode applies to MPC hardware that has a built-in touch screen and can also run
standalone. All MPC and Force models continue to support it.

In Controller Mode the MPC enumerates as a USB device with:

| Field | Value |
|---|---|
| Vendor ID | `0x09E8` (Akai Professional) |
| Product ID | `0x1000` + the model's ID from the table below |
| Manufacturer string | `Akai Professional` |
| Product string | The model's name, from the table below |
| Serial number string | The unit's serial number, or `<None Stored>` |
| Device release (`bcdDevice`) | `0x0101` on current firmware |

The Remote Screen protocol's [device table](../../controller-mode-screen/docs/protocol.md#17-device-table)
is the reference for these identities. The table here adds how the rest of the hardware reaches
the computer.

| Model | Model ID | Product ID in Controller Mode | Product string | Control surface reaches the host as | Drives shown to the host |
|---|---|---|---|---|---|
| MPC X | `0x3A` | `0x103A` | `MPC X` | Separate USB device, product ID `0x003A` | see note |
| MPC X SE | `0x3A` | `0x103A` | `MPC X SE` | Separate USB device, product ID `0x003A` | see note |
| MPC Live | `0x3B` | `0x103B` | `MPC Live` | Separate USB device, product ID `0x003B` | see note |
| MPC Live II | `0x47` | `0x1047` | `MPC Live Mk II` | Separate USB device, product ID `0x0047` | see note |
| MPC One | `0x46` | `0x1046` | `MPC One` | MIDI function of the same USB device | SD card |
| MPC One+ | `0x56` | `0x1056` | `MPC One+` | MIDI function of the same USB device | SD card |
| MPC One (Gen 2) | `0x00` | `0x1000` | `MPC One` | MIDI function of the same USB device | SD card |
| MPC Key 61 | `0x4B` | `0x104B` | `MPC Key 61` | MIDI function of the same USB device | see note |
| MPC Key 37 | `0x57` | `0x1057` | `MPC Key 37` | MIDI function of the same USB device | SD card |
| MPC Key 37 (Gen 2) | `0x01` | `0x1001` | `MPC Key 37` | MIDI function of the same USB device | SD card |
| MPC Live III | `0x58` | `0x1058` | `MPC Live III` | MIDI function of the same USB device | Internal drive, SATA drive |
| MPC XL | `0x5A` | `0x105A` | `MPC XL` | MIDI function of the same USB device | Internal drive, SATA drive |
| Force | `0x40` | `0x1040` | `Force` | Separate USB device, product ID `0x0040` | see note |

MPC X and MPC X SE share a product ID. Tell them apart by the product string. MPC One and MPC One
(Gen 2), and MPC Key 37 and MPC Key 37 (Gen 2), have the same product string but different
product IDs.

Notes:

- "Separate USB device" models contain a USB hub. Plugging one in attaches several devices (the
  screen device, the control surface, and others such as the audio interface) in no fixed order.
  A host should allow about half a second after seeing the control surface before it looks for
  the screen device.
- "Drives shown to the host" lists drives the screen device itself presents as USB mass storage.
  On the models marked "see note", drives reach the host by another route (the internal hub).

> **TODO:** confirm how the drives of the "see note" models reach the host.

The MPC desktop software does not support Force as a controller in Controller Mode. The
[Remote Screen SDK](../../controller-mode-screen/README.md) supports it.

## Display

Every model uses a 1280 × 800 screen in Controller Mode, with up to 10 simultaneous touches. The
screen size is not negotiated: the device sizes its picture from the host's first full-screen
update (see [Known limitations](../../controller-mode-screen/docs/protocol.md#18-known-limitations)).
