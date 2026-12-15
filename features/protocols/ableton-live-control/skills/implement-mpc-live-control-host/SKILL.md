---
name: implement-mpc-live-control-host
description: Use when writing or debugging software that acts as the host for an Akai MPC or Force in "Ableton Live Control" mode - i.e. a DAW integration, control-surface script, bridge or test tool that sends MIDI to drive the MPC's clip matrix, mixer and device screens and its pads, LEDs and Q-Links, and interprets the MIDI the MPC sends back.
---

# Implement a host for MPC's Ableton Live Control mode

You are writing the *host* side of a MIDI protocol. The MPC is a dumb terminal: you push state, it draws;
it sends gestures, you decide what they mean and push the new state back.

## Read first

- [../../docs/protocol-overview.md](../../docs/protocol-overview.md) – transport, model IDs, handshake,
  ordering, timing, value conventions. Read all of it.
- [../../docs/message-reference.md](../../docs/message-reference.md) – screen messages and SysEx.
- [../../docs/hardware-surface-reference.md](../../docs/hardware-surface-reference.md) – pads, buttons,
  Q-Links. Only needed if the host uses the physical controls.
- [../../docs/colour-palette.md](../../docs/colour-palette.md) – indexed colours.
- [../../examples/](../../examples/) – annotated byte sequences and `mpc_live_control.py`, a reference
  encoder/decoder you may port.

Do not invent message numbers, item IDs or behaviours. If the docs mark something `TODO`, treat it as
unknown: make it configurable or ask the user, and say so.

## Workflow

1. **Establish the MIDI link.** Ask the user which port reaches the unit (Remote MIDI or the USB Live
   Control port). Port naming and the network transport are not specified in these docs; do not guess.
2. **Build the codec layer first** and unit-test it without hardware: Note/CC builders per channel, the
   SysEx envelope, `set text`, `set colour`, multi-command batching, ping, and a parser for pong and
   `set text` (tempo) coming back. Check your output byte-for-byte against the examples.
3. **Handshake.** Ping with model `7F`; take the model ID from the pong; use it for all later SysEx.
   Treat a pong you did not solicit as "unit (re)entered the mode" and schedule a full state dump.
   Run a keep-alive ping every 1–2 s; treat no pong for ~5 s as disconnected.
4. **Model the 8 × 8 window.** Keep a host-side cache of everything the unit should show (64 slots,
   8 tracks, 8 scenes, 8 strips, device page, extra controls, and if used 64 pads + LEDs + 16 Q-Links).
   Implement a `full_dump()` and a diffing `update()` that sends only changes.
5. **Send in the required order:** scene count → track types → names/colours → clip states → scene
   states → selection → mixer (send count on channel 2 first) → device → extra controls → hardware.
6. **Handle gestures.** Dispatch inbound Note/CC by channel. Accept both Note Off and Note On
   velocity 0 as release. Decode relative CCs as 7-bit two's complement. After acting on a gesture,
   send the resulting state; never assume the unit updated itself.
7. **Scrolling.** The unit never knows about tracks or scenes beyond the window. On cursor/bank
   gestures, move the host's window and send a dump or diff for the new content.
8. **Branch on surface family** (model `3A`/`3B` = MPC, `40` = Force) only for channels 13/14.

## Validation checklist

- [ ] Ping uses header `F0 47 <dev> <model|7F> 00`; pong parsed as `F0 47 00 <model> 01 …`.
- [ ] No `set text`/`set colour` is sent before the model ID is known, and none uses `7F`.
- [ ] `set text` layout is `10 hi lo lenHi lenLo bytes`, item = `hi×256+lo`, length = `lenHi×128+lenLo`.
- [ ] All text is reduced to 7-bit ASCII; every SysEx data byte is ≤ `7F`.
- [ ] RGB components are sent as 7-bit values (8-bit value shifted right by one).
- [ ] Scene count (ch 1 CC `08`) is sent before any clip or scene state, on every full dump and whenever
      it changes, and all clip states are re-sent after it.
- [ ] Clip index is `column + row×8`; clip notes/CCs start at `0x18`, clip SysEx items at `0x0010`.
- [ ] Mixer strip channel is `2 + column`; send count goes to channel 2 only.
- [ ] Position/loop texts have exactly three `:`-separated fields; tempo text is within 20–999.
- [ ] Each batch contains only supported item IDs (an unsupported one silently drops the rest).
- [ ] Hardware pads are given a state ≥ 2 as well as a colour, or use colour 127 for white.
- [ ] Release handling accepts `8n kk 00` and `9n kk 00`.
- [ ] Keep-alive runs even when nothing else is changing.
- [ ] Round-trip tests reproduce the byte strings in `examples/` exactly.

## Pitfalls

- **Scene count wipes clip states.** Sending it late blanks the grid.
- **Selection is not exclusive.** Clear the old track/scene select note when setting a new one.
- **Solo/mute/cue/arm gestures are presses, not states**; device on/off and the channel 11 toggles are
  requested states; quantise and view selectors are requested values with velocity = value (0 is a
  valid value and arrives as Note On velocity 0, not as a release).
- **Shared numbers, different meaning by direction.** e.g. ch 14 CC `q` is a relative turn outbound and
  an absolute value inbound; ch 13 pad notes are hits outbound and states inbound.
- **The page on screen and the MPC pad-window position are not reported.** Keep every page and all 64
  pad positions current.
- **MPC-family cursor notes only arrive at the window edge or with Shift held.**
- **Unknown is unknown.** Button-to-function assignments in Ableton Live, the Remote MIDI network
  protocol, port names, per-model button availability and firmware versions are not documented here.
  Surface these to the user instead of filling them in.
- **The docs have not been checked against captured traffic.** When hardware is available, log all traffic and
  report any discrepancy rather than silently working around it.
