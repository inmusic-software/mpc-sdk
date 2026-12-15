#!/usr/bin/env python3
"""Minimal message builders for the MPC "Ableton Live Control" MIDI protocol.

Pure Python, no dependencies. Every function returns raw MIDI bytes that a host
sends to the MPC (or, for parse_sysex, decodes bytes received from it).
See ../docs/message-reference.md for the specification.

Run this file to print the two annotated examples in this folder:

    python3 mpc_live_control.py
"""

MANUFACTURER = 0x47
BROADCAST_MODEL = 0x7F
MODEL_MPC_X, MODEL_MPC_LIVE, MODEL_FORCE = 0x3A, 0x3B, 0x40

CH_GRID, CH_MIXER_BASE, CH_DEVICE, CH_EXTRA = 1, 2, 10, 11
CH_SURFACE, CH_KNOBS = 13, 14

# Clip states (velocity of a clip note)
NO_SLOT, EMPTY, READY, WILL_PLAY, PLAYING, WILL_STOP, WILL_REC, RECORDING, WILL_STOP_REC = range(9)


def note_on(channel, note, velocity):
    return bytes([0x90 | (channel - 1), note & 0x7F, velocity & 0x7F])


def cc(channel, controller, value):
    return bytes([0xB0 | (channel - 1), controller & 0x7F, value & 0x7F])


def ping(model=BROADCAST_MODEL, payload=b""):
    return bytes([0xF0, MANUFACTURER, 0x00, model, 0x00]) + bytes(payload) + b"\xF7"


def set_text(item, text):
    data = text.encode("ascii")  # data bytes must be 7-bit
    return bytes([0x10, item >> 8, item & 0x7F, len(data) >> 7, len(data) & 0x7F]) + data


def set_colour(item, r, g, b):
    """r, g, b are 8-bit; the wire carries 7 bits per component."""
    return bytes([0x11, item >> 8, item & 0x7F, r >> 1, g >> 1, b >> 1])


def sysex(model, *commands):
    """Wrap one or more set_text()/set_colour() commands in a single SysEx message."""
    return bytes([0xF0, MANUFACTURER, 0x00, model]) + b"".join(commands) + b"\xF7"


def clip_index(column, row):
    return column + row * 8


def clip_state(column, row, state):
    return note_on(CH_GRID, 0x18 + clip_index(column, row), state)


def clip_colour(column, row, palette_index):
    return cc(CH_GRID, 0x18 + clip_index(column, row), palette_index)


def parse_sysex(message):
    """Decode a SysEx received from the MPC into ('pong', model, payload) or
    ('commands', model, [(kind, item, value), ...]). Returns None if not ours."""
    if len(message) < 6 or message[0] != 0xF0 or message[-1] != 0xF7 or message[1] != MANUFACTURER:
        return None
    model, body = message[3], message[4:-1]
    if body[0] == 0x01:
        return ("pong", model, bytes(body[1:]))
    commands, i = [], 0
    while len(body) - i >= 3:
        kind, item = body[i], body[i + 1] * 256 + body[i + 2]
        i += 3
        if kind == 0x10 and len(body) - i >= 2:
            n = body[i] * 128 + body[i + 1]
            commands.append(("text", item, bytes(body[i + 2:i + 2 + n]).decode("ascii", "replace")))
            i += 2 + n
        elif kind == 0x11 and len(body) - i >= 3:
            commands.append(("colour", item, tuple(body[i:i + 3])))
            i += 3
        else:
            break
    return ("commands", model, commands)


def _hex(b):
    return " ".join(f"{x:02X}" for x in b)


if __name__ == "__main__":
    import sys
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        sys.exit(0)
    m = MODEL_MPC_LIVE
    print("handshake")
    print(" MPC->host", _hex(bytes([0xF0, MANUFACTURER, 0x00, m, 0x01, 0xF7])))
    print(" host->MPC", _hex(ping(payload=b"\x12\x34")))
    print(" MPC->host", _hex(bytes([0xF0, MANUFACTURER, 0x00, m, 0x01, 0x12, 0x34, 0xF7])))
    print("clip grid update")
    for msg in (
        cc(CH_GRID, 0x08, 2),
        note_on(CH_GRID, 0x08, 4),
        sysex(m, set_text(0x0000, "Drums"), set_colour(0x0000, 0xFE, 0x36, 0x36)),
        clip_state(0, 0, READY),
        clip_colour(0, 0, 22),
        sysex(m, set_text(0x0010, "Beat A")),
        clip_state(0, 1, PLAYING),
        clip_colour(0, 1, 13),
        cc(CH_GRID, 0x00, 64),
        note_on(CH_GRID, 0x00, 127),
        note_on(CH_GRID, 0x60, 127),
        sysex(m, set_text(0x0300, "120.00"), set_text(0x0310, "1:1:1")),
    ):
        print(" host->MPC", _hex(msg))
    print("round trip", parse_sysex(sysex(m, set_text(0x0300, "134.25"))))
