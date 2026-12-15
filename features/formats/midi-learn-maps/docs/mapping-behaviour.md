# How MPC applies a map

This page describes what happens at run time when MIDI arrives while a map is loaded. The file
fields are defined in [File format](file-format.md).

## Which MIDI is considered

- **MPC desktop application and standalone hardware:** MIDI from every input port that has
  **CONTROL** switched on in MPC's MIDI preferences. The tooltip in the desktop preferences reads
  "Enable Control to send MIDI from this device to MIDI Learn". The port names in the map's
  `<device>` section play no part in this.
- **MPC as a plugin in a DAW:** only the MIDI that the DAW sends to the plugin.

MIDI that a [controller script](relationship-to-other-features.md#controller-scripts) has already
consumed never reaches MIDI Learn.

## Matching a message to targets

An incoming message is converted to `(type, channel, data1)` and compared with every **active**
pairing (type not `0`, channel not `-1`). `Mapping_control` and `Mapping_reverse` take no part in
the match.

| Incoming message | type | channel | data1 | value passed on |
| --- | --- | --- | --- | --- |
| Note on (velocity > 0) | 1 | 1–16 | note number | velocity / 127 |
| Note off, or note on with velocity 0 | 1 | 1–16 | note number | 0 |
| Polyphonic aftertouch | 1 | 1–16 | note number | pressure / 127 |
| Control change | 2 | 1–16 | CC number | value / 127 |
| Pitch bend | 3 | 1–16 | 0 | 14-bit value / 16383 |
| Anything else (program change, channel pressure, sysex, clock, …) | — | — | — | not matched |

Polyphonic aftertouch on a mapped note therefore also drives that note's target.

- **Several targets on one message:** every matching target is triggered. This is allowed. The factory maps use it, for example to drive both Play and Play Start from one
  button.
- **Matched messages are consumed:** they do not also play notes on the current track or reach
  later MIDI processing. Unmatched messages pass through unchanged.
- **Unsupported targets never match.** Targets that do not apply to the running product (see the
  "Desktop only" and "Not on Force" columns in the [target table](target-controls.md)) are skipped.
- While **Shift** is held on the MPC (or the Shift key on the computer), MIDI from CONTROL ports
  triggers nothing and is consumed. A mapped message selects its target in the MIDI Learn list
  instead, and repeated presses cycle through the targets when there are several.
- While **Learn** is switched on in the MIDI Learn UI, all MIDI from CONTROL ports is consumed by
  learning and triggers nothing.

## Control types (`Mapping_control`)

`Mapping_control` decides how the value is turned into button presses, absolute positions or
relative steps. Inside MPC each target listens for one or more of three signals:

- **button**: pressed or released;
- **absolute**: a position from 0.0 to 1.0;
- **step**: a signed relative increment.

| Value | Name in MPC | Intended for | Button | Absolute | Step |
| --- | --- | --- | --- | --- | --- |
| `1` | Toggle Button | a button that should latch | each press flips the state; releases are ignored | 1.0 / 0.0, follows the state | — |
| `2` | Momentary Button | a button held down | pressed while held | 1.0 while held, else 0.0 | +1 on press, −1 on release |
| `3` | Fixed Button | a button that fires an action | always "pressed" (fires on every press, even when already pressed); no release | 1.0 | +1 per press |
| `4` | Note | pads and keys | pressed while value > 0.5 | the value (velocity) | +1 if value > 0.5, else −1 |
| `5` | Abs CC | knobs, faders, pitch bend | pressed while value > 0.5 | the value | — |
| `6` | Rel CC Offset | endless encoders sending 64 ± n | true for a positive step | previous position ± n/128, clamped | n = CC value − 64 |
| `7` | Rel CC 2's Complement | endless encoders sending 1…63 up, 127…65 down | true for a positive step | previous position ± n/128, clamped | n = value if < 64, else value − 128 |

"Pressed" for types 1, 2, 4 and 5 means a normalised value **above 0.5**, which is a velocity or CC
value of **64 or more**. A button that sends a note with a low velocity counts as released under
type 1, 2 or 4. Use type `3` for action buttons: it fires on any note-on, or on a CC value of 64 or
more.

Types `6` and `7` only respond to CC messages. Any other `Mapping_control` value makes MPC
consume the message without doing anything.

`Mapping_reverse="1"` inverts the value before it is interpreted (`1 − value`, so a released button
reads as pressed). For types `6` and `7` it reverses the direction of the step.

### Which control types each target accepts

The [target table](target-controls.md) gives the signal each target uses. In short:

- **Action and switch targets** (transport, modes, pad banks, tabs, browser panels, undo/redo) use
  the **button** signal, which every control type produces. Most fire on press; their "Acts on"
  column says when a release matters too.
- **Continuous targets** (Main Volume, Swing, Sequence Tempo/Bars/Transpose/Loop Start/Loop End,
  Change Sequence, Change Track, Looper Bar Length, Looper Record To, Q-Link Mode, Step Sequencer
  Current Bar, Q-Links 1–16) accept **either** an absolute control type (`1`–`5`) **or** a relative
  one (`6`, `7`). MPC checks the pairing's `Mapping_control` and ignores the signal that does not
  match it.
- **Time Correct** reacts only to the relative types `6` and `7`. With an absolute type it does
  nothing.
- **Pads 1–16** use the absolute value as the strike velocity. A value of 0 releases the pad.

## Saving while learning

When the loaded map is a user map, every change made in the MIDI Learn UI is written to the file
straight away, and again when MPC quits. When the loaded map is a factory map, the first message
learnt makes MPC duplicate it as `<name> Copy.xmm` in the user folder, switch to the copy, and learn
into the copy. Factory files are never modified. See [What MPC writes](file-format.md#what-mpc-writes)
for what is lost in the copy.

When learning, MPC guesses the control type from the incoming messages: notes become `4`; for CCs it
compares consecutive values (repeated values of 61–69 → `6`, other repeated values → `7`, changing
values → `5`). The guess can be wrong, so check `Mapping_control` in hand-edited or
hardware-specific maps.
