---
name: build-screen-sharing-client
description: Use when writing or debugging a program that connects to a standalone MPC's screen sharing server (the MPC's Remote Screen preference) over the network, to view or capture its touch screen, send it touch, mouse or key input, or receive its audio. Not for the Controller Mode remote screen (USB, Remote Screen SDK), where the computer draws the MPC's screen.
---

# Build a screen sharing client

Screen sharing (the MPC's **Remote Screen** preference) is a TCP server inside a standalone MPC. Your program is the client.

Read first:

- [../../docs/wire-protocol.md](../../docs/wire-protocol.md): framing, login, frames, codecs, flow control.
- [../../docs/input-and-audio.md](../../docs/input-and-audio.md): only if the client sends input or plays audio.
- [../../docs/enabling-and-settings.md](../../docs/enabling-and-settings.md): what the user must switch on, and what the MPC sends.
- [../../examples/screenshot.py](../../examples/screenshot.py): a working login and first-frame decode to start from.

## Workflow

1. Get the address and password from the user. There is no discovery. The port is 7447.
2. Implement the message reader: 1-byte type, 4-byte little-endian length, payload. Buffer partial
   reads; TCP does not preserve message boundaries.
3. Implement login: read `Hello`, send `Auth`, read `AuthResult`, verify `serverProof`.
4. Parse `ServerInit` and allocate the picture. Handle it arriving again later.
5. Decode `FrameUpdate` rectangles into the picture, then send `FrameAck`.
6. Answer every `Ping` with `Pong`.
7. Add codecs. Start with mask `0x09` (Raw, Solid) to get a picture, then add LZ4 (bit 1),
   Zstandard (bit 2) and JPEG (bit 4) and widen the mask to match what you can decode.
8. Optional: input, then audio.

## Validation checklist

- [ ] All integers are read and written little-endian.
- [ ] `Hello.magic` is checked against `0x52435352` and `version` against 2.
- [ ] The key is PBKDF2-HMAC-SHA256 with salt `remote-screen/v1`, 10000 rounds, 32 bytes.
- [ ] Both proofs hash `label || serverNonce || clientNonce`, server nonce first.
- [ ] `Auth` is sent within 5 seconds of connecting.
- [ ] `Bye` is handled wherever a message is read, including in place of `AuthResult` (`server full`).
- [ ] The codec mask sent in `Auth` lists only codecs the client really decodes.
- [ ] Each decoded rectangle is exactly `w * h * bitsPerPixel / 8` bytes.
- [ ] `quantBits` is applied after decoding codecs 0–3.
- [ ] The pixel format comes from `ServerInit`, not a constant.
- [ ] Every `FrameUpdate` is acknowledged, after decoding, with its own `sequence`.
- [ ] Something is sent to the server at least every 15 seconds (acks and pongs do this).
- [ ] `Input` is sent only if `inputCaps` is non-zero; `AudioControl` only if `audioCaps` was present.
- [ ] `ReleaseAll` is sent when the viewer loses focus.

## Pitfalls

- LZ4 rectangles are raw LZ4 **blocks**. A decoder that expects the LZ4 frame format fails.
  Pass the known decoded size (`w * h * bytesPerPixel`).
- JPEG rectangles decode to RGB, not to the server's pixel layout, and have no `quantBits`.
- Not acknowledging frames looks like a frozen picture: the server stops after two unacknowledged
  updates.
- An MPC serves one client. A second connection is refused while the first is open, so close
  sockets properly in tests.
- Changing **Password** or **Share Audio** on the MPC drops the connection. Reconnect.
- Input can be silently ignored (the MPC's **Allow Remote Control** is off). The protocol gives
  no feedback, so tell the user to check that setting.
- Key events carry Linux key codes, and the MPC accepts only a small set with no Shift. To enter
  arbitrary text, drive the on-screen keyboard with touches.
- The stream is unencrypted. Do not suggest using it across an untrusted network.
- Do not state a firmware version or model list for this feature: the docs mark both as unknown.
