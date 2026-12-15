# Colours

Every place a third party can set a colour that MPC shows, and how the colour is encoded there.
The encodings differ from place to place, so check the row before converting a colour. The linked
page is the authority.

## Where you can set a colour

| Place | What it colours | Encoding | Spec |
| --- | --- | --- | --- |
| Plugin skin JSON (`TUI.json`, `GUI*.json`) | Backgrounds, text, slider tracks and fills, outlines, and other controls on a plugin's pages | String of 8 hex digits `AARRGGBB`, alpha first. `"0"` or `""` is fully transparent. Example: `"ffe81f40"`. | The MPC Plugin SDK's [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md) |
| Controller script, `mpc.tracks` | Track colour: `SetTrackColour(trackName, colour)`; `SetTrackPadsFollowTrackColour(trackName, bool)` makes the track's pads take its colour | Integer, ARGB | [api-reference.md](../../../code/midi-controller-scripts/docs/api-reference.md) |
| Controller script, `mpc.clipMatrix` | Clip row colour: `SetRowColour(rowIndex, colour)` | Integer, ARGB | [api-reference.md](../../../code/midi-controller-scripts/docs/api-reference.md) |
| Live Control host, MIDI CC | Track, clip and scene colours on the screen; pad and button LEDs | Palette index 0–127 as the CC value; see [The indexed palette](#the-indexed-palette) | [message-reference.md](../../../protocols/ableton-live-control/docs/message-reference.md), [hardware-surface-reference.md](../../../protocols/ableton-live-control/docs/hardware-surface-reference.md) |
| Live Control host, `set colour` SysEx | Track, clip and scene colours on the screen only | Three bytes red, green, blue, each 0–127. MPC doubles each to 8 bits, so the brightest is 254. | [message-reference.md](../../../protocols/ableton-live-control/docs/message-reference.md#set-colour--0x11) |
| Project file (`.xpj`) | Track, clip and locator colours; `padsFollowTrackColour` per track | Integer `0xRRGGBB`, for example `16711680` (`0xFF0000`, red). No alpha: MPC discards the top byte of track and clip colours on save and load. The default track colour is `26367` (`0x0066FF`) | [project-outline.md](../../projects/docs/project-outline.md), [container-and-versioning.md](../../projects/docs/container-and-versioning.md) |
| Program file (`.xpm`) | Pad colours: one colour for all pads (`universalPad`, used when `Universal` is true) or one per pad (`pads`, 128 entries) | Integer `0xRRGGBB`; the top byte is ignored | [program-outline.md](../../programs/docs/program-outline.md) |
| Progression file (`.progression`) | The pad of each chord | Not a colour: the chord's `role` picks MPC's primary, secondary or tertiary pad colour | [file-format.md](../../chord-progressions/docs/file-format.md#roles) |

The colours MPC uses for the progression roles depend on the product and theme; do not rely on
particular ones.

Notes:

- Controller scripts can read colours elsewhere too (clips, scenes, the selected track, and the
  physical pads, as an integer or an RGB hex string), but those are read-only. The `Colour`
  property of a track object is declared settable but MPC describes it as read-only; use
  `SetTrackColour` instead.
- Colours set in a project or program file are the user's colours. MPC shows them, and the user
  can change them on the MPC.

## The indexed palette

Where a colour travels as a 7-bit MIDI value it is an index into a fixed table rather than an RGB
value:

| Index | Meaning |
| --- | --- |
| 0 | Black, off |
| 1–7 | Fixed function colours |
| 8–77 | 70-entry clip colour palette |
| 78–126 | Undefined, shown as black |
| 127 | White (on pads: steady white whatever the pad's state, used for selection) |

The full table, with the RGB value of every index, is in
[colour-palette.md](../../../protocols/ableton-live-control/docs/colour-palette.md). The same table applies to the
screen and to pad LEDs.

The table is used only by Live Control. Elsewhere MPC sends full RGB values: Controller Mode pad and
button colours, for example, use the
[pad colour SysEx](../../../protocols/controller-mode-midi/docs/pads.md#pad-colour).

## Converting

A skin colour `"ffRRGGBB"` and a controller-script ARGB integer `0xffRRGGBB` hold the same bytes. For a
project or program file, drop the alpha byte: `0xRRGGBB`.
A `set colour` SysEx component is the 8-bit value divided by two.
