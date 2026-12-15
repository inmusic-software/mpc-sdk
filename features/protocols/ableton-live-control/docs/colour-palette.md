# Colour palette

Indexed colours are used wherever a colour is sent as a CC value: track, clip and scene colours on
channel 1 ([message-reference.md](message-reference.md#channel-1--clip-grid)) and pad and button colours on
channel 13 ([hardware-surface-reference.md](hardware-surface-reference.md)). The same table applies to the
screen and to pad LEDs.

| Index | Meaning |
| --- | --- |
| 0 | Black / off |
| 1–7 | Fixed function colours |
| 8–77 | 70-entry clip colour palette (intended to mirror Ableton Live's clip colours) |
| 78–126 | Undefined – shown as black |
| 127 | White (on pads: steady white regardless of pad state, used for selection) |

A host should choose indices by the colours in this table, not by Ableton Live's own colour numbering.

If the colour you need is not in the table, track, clip and scene colours (screen only) can be sent as
RGB with a [`set colour` SysEx](message-reference.md#set-colour--0x11). Pads and buttons accept palette
indices only.

## Table

RGB values are 8-bit `RRGGBB`.

| Index | Hex | RGB | Note |
| --- | --- | --- | --- |
| 0 | `0x00` | `000000` | Black |
| 1 | `0x01` | `5F3300` | Orange – suggested for: Mute / crossfader A |
| 2 | `0x02` | `0000FF` | Blue – suggested for: Solo |
| 3 | `0x03` | `FF0000` | Red – suggested for: Record arm / crossfader B |
| 4 | `0x04` | `00FF00` | Green – suggested for: Clip stop |
| 5 | `0x05` | `FF7700` | Amber – suggested for: Quantise / length / double / clear |
| 6 | `0x06` | `00AA22` | Seaweed – suggested for: Metronome / TC |
| 7 | `0x07` | `FF00C6` | Mauve – suggested for: Octave up/down |
| 8 | `0x08` | `FE94A6` | First palette colour |
| 9 | `0x09` | `FEA428` |  |
| 10 | `0x0A` | `CC9826` |  |
| 11 | `0x0B` | `F6F47C` |  |
| 12 | `0x0C` | `BEFA00` |  |
| 13 | `0x0D` | `1AFE2E` |  |
| 14 | `0x0E` | `24FEA8` |  |
| 15 | `0x0F` | `5CFEE8` |  |
| 16 | `0x10` | `8AC4FE` |  |
| 17 | `0x11` | `5480E4` |  |
| 18 | `0x12` | `92A6FE` |  |
| 19 | `0x13` | `D86CE4` |  |
| 20 | `0x14` | `E452A0` |  |
| 21 | `0x15` | `FEFEFE` |  |
| 22 | `0x16` | `FE3636` |  |
| 23 | `0x17` | `F66C02` |  |
| 24 | `0x18` | `98724A` |  |
| 25 | `0x19` | `FEF034` |  |
| 26 | `0x1A` | `86FE66` |  |
| 27 | `0x1B` | `3CC200` |  |
| 28 | `0x1C` | `00BEAE` |  |
| 29 | `0x1D` | `18E8FE` |  |
| 30 | `0x1E` | `10A4EE` |  |
| 31 | `0x1F` | `007CC0` |  |
| 32 | `0x20` | `886CE4` |  |
| 33 | `0x21` | `B676C6` |  |
| 34 | `0x22` | `FE38D4` |  |
| 35 | `0x23` | `D0D0D0` |  |
| 36 | `0x24` | `E2665A` |  |
| 37 | `0x25` | `FEA274` |  |
| 38 | `0x26` | `D2AC70` |  |
| 39 | `0x27` | `ECFEAE` |  |
| 40 | `0x28` | `D2E498` |  |
| 41 | `0x29` | `BAD074` |  |
| 42 | `0x2A` | `9AC48C` |  |
| 43 | `0x2B` | `D4FCE0` |  |
| 44 | `0x2C` | `CCF0F8` |  |
| 45 | `0x2D` | `B8C0E2` |  |
| 46 | `0x2E` | `CCBAE4` |  |
| 47 | `0x2F` | `AE98E4` |  |
| 48 | `0x30` | `E4DCE0` |  |
| 49 | `0x31` | `A8A8A8` |  |
| 50 | `0x32` | `C6928A` |  |
| 51 | `0x33` | `B68256` |  |
| 52 | `0x34` | `98826A` |  |
| 53 | `0x35` | `BEBA68` |  |
| 54 | `0x36` | `A6BE00` |  |
| 55 | `0x37` | `7CB04C` |  |
| 56 | `0x38` | `88C2BA` |  |
| 57 | `0x39` | `9AB2C4` |  |
| 58 | `0x3A` | `84A4C2` |  |
| 59 | `0x3B` | `8292CC` |  |
| 60 | `0x3C` | `A494B4` |  |
| 61 | `0x3D` | `BE9EBE` |  |
| 62 | `0x3E` | `BC7096` |  |
| 63 | `0x3F` | `7A7A7A` |  |
| 64 | `0x40` | `AE3232` |  |
| 65 | `0x41` | `A85030` |  |
| 66 | `0x42` | `724E40` |  |
| 67 | `0x43` | `DAC200` |  |
| 68 | `0x44` | `84961E` |  |
| 69 | `0x45` | `529E30` |  |
| 70 | `0x46` | `0A9C8E` |  |
| 71 | `0x47` | `226284` |  |
| 72 | `0x48` | `1A2E96` |  |
| 73 | `0x49` | `2E52A2` |  |
| 74 | `0x4A` | `624AAC` |  |
| 75 | `0x4B` | `A24AAC` |  |
| 76 | `0x4C` | `CC2E6E` |  |
| 77 | `0x4D` | `3C3C3C` | Last palette colour |
| 127 | `0x7F` | `FFFFFF` | White |

The "suggested for" notes on indices 1–7 record the purpose each fixed colour was allocated for; MPC
does not enforce them.
