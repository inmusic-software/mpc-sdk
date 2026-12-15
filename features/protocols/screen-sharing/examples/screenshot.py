#!/usr/bin/env python3
"""Minimal screen sharing client: log in, receive the first full frame, save it as a PPM.

Standard library only. It asks the server for the Raw and Solid codecs only (codec mask
0x09), so no LZ4, Zstandard or JPEG decoder is needed. That costs bandwidth: a real viewer
should accept all codecs.

    python3 screenshot.py 192.168.1.50 --password ABCD2345 --out screen.ppm

See ../docs/wire-protocol.md for the format this implements.
"""

import argparse
import hashlib
import hmac
import os
import socket
import struct
import sys

MAGIC = 0x52435352  # "RSCR"
PROTOCOL_VERSION = 2

HELLO, AUTH, AUTH_RESULT, SERVER_INIT, FRAME_UPDATE, FRAME_ACK = 0x01, 0x02, 0x03, 0x04, 0x05, 0x06
PING, PONG, BYE = 0x09, 0x0A, 0x0B

CODEC_RAW, CODEC_SOLID = 0, 3
CODEC_MASK = (1 << CODEC_RAW) | (1 << CODEC_SOLID)


def recv_exact(sock, n):
    chunks = []
    while n:
        chunk = sock.recv(n)
        if not chunk:
            raise ConnectionError("server closed the connection")
        chunks.append(chunk)
        n -= len(chunk)
    return b"".join(chunks)


def recv_message(sock):
    msg_type, length = struct.unpack("<BI", recv_exact(sock, 5))
    return msg_type, recv_exact(sock, length)


def send_message(sock, msg_type, payload=b""):
    sock.sendall(struct.pack("<BI", msg_type, len(payload)) + payload)


def login(sock, password):
    msg_type, payload = recv_message(sock)
    if msg_type != HELLO:
        raise RuntimeError(f"expected Hello, got message type {msg_type:#x}")
    magic, version, _flags = struct.unpack_from("<IHH", payload)
    server_nonce = payload[8:24]
    if magic != MAGIC or version != PROTOCOL_VERSION or len(server_nonce) != 16:
        raise RuntimeError("not a screen sharing server, or an unsupported protocol version")

    key = hashlib.pbkdf2_hmac("sha256", password.encode(), b"remote-screen/v1", 10000)
    client_nonce = os.urandom(16)
    nonces = server_nonce + client_nonce
    proof = hmac.new(key, b"RSCR-client" + nonces, hashlib.sha256).digest()
    send_message(sock, AUTH, client_nonce + proof + bytes([CODEC_MASK]))

    msg_type, payload = recv_message(sock)
    if msg_type == BYE:  # for example "server full": an MPC serves one client at a time
        raise ConnectionError("server said goodbye: " + payload[1 : 1 + payload[0]].decode(errors="replace"))
    if msg_type != AUTH_RESULT:
        raise RuntimeError(f"expected AuthResult, got message type {msg_type:#x}")
    if payload[0] == 0:
        raise PermissionError("login refused: " + payload[2 : 2 + payload[1]].decode(errors="replace"))
    expected = hmac.new(key, b"RSCR-server" + nonces, hashlib.sha256).digest()
    if not hmac.compare_digest(payload[1:33], expected):
        raise PermissionError("the server does not know the password")


def parse_server_init(payload):
    width, height, bpp = struct.unpack_from("<HHB", payload)
    channels = [struct.unpack_from("<BB", payload, 5 + 2 * i) for i in range(3)]  # (shift, bits) of R, G, B
    name_length = payload[11]
    name = payload[12 : 12 + name_length].decode(errors="replace")
    rotation, input_caps = payload[12 + name_length], payload[13 + name_length]
    return width, height, bpp, channels, name, rotation, input_caps


def to_rgb(pixel_bytes, bpp, channels, quant_bits):
    """Convert pixels in the server's layout to 8-bit R, G, B."""
    step = bpp // 8
    out = bytearray()
    for i in range(0, len(pixel_bytes), step):
        word = int.from_bytes(pixel_bytes[i : i + step], "little")
        for shift, bits in channels:
            value = (word >> shift) & ((1 << bits) - 1)
            if quant_bits:  # refill the discarded low bits from the top bits
                value = (value & ~((1 << quant_bits) - 1)) | (value >> (bits - quant_bits))
            value <<= 8 - bits  # expand to 8 bits by replication
            filled = bits
            while filled < 8:
                value |= value >> filled
                filled *= 2
            out.append(value & 0xFF)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("host")
    parser.add_argument("--port", type=int, default=7447)
    parser.add_argument("--password", default="")
    parser.add_argument("--out", default="screen.ppm")
    args = parser.parse_args()

    with socket.create_connection((args.host, args.port), timeout=10) as sock:
        login(sock, args.password)

        frame = None
        while True:
            msg_type, payload = recv_message(sock)
            if msg_type == SERVER_INIT:
                width, height, bpp, channels, name, rotation, input_caps = parse_server_init(payload)
                print(f"{name}: {width}x{height}, {bpp} bpp, rotate {rotation * 90} degrees clockwise to view, "
                      f"input caps {input_caps:#x}")
                frame = bytearray(width * height * 3)
            elif msg_type == PING:
                send_message(sock, PONG, payload)
            elif msg_type == BYE:
                raise ConnectionError("server said goodbye: " + payload[1 : 1 + payload[0]].decode(errors="replace"))
            elif msg_type == FRAME_UPDATE and frame is not None:
                sequence, _level, rect_count = struct.unpack_from("<IBH", payload)
                offset = 7
                for _ in range(rect_count):
                    x, y, w, h, codec, quant_bits, size = struct.unpack_from("<HHHHBBI", payload, offset)
                    data = payload[offset + 14 : offset + 14 + size]
                    offset += 14 + size
                    if codec == CODEC_SOLID:
                        data = data * (w * h)
                    elif codec != CODEC_RAW:
                        raise RuntimeError(f"server used codec {codec}, which was not offered")
                    rgb = to_rgb(data, bpp, channels, quant_bits)
                    for row in range(h):
                        start = ((y + row) * width + x) * 3
                        frame[start : start + w * 3] = rgb[row * w * 3 : (row + 1) * w * 3]
                send_message(sock, FRAME_ACK, struct.pack("<I", sequence))
                break  # the first update after ServerInit is the whole screen

        send_message(sock, BYE, bytes([4]) + b"done")

    with open(args.out, "wb") as f:
        f.write(b"P6\n%d %d\n255\n" % (width, height))
        f.write(frame)
    print(f"wrote {args.out} (not rotated)")


if __name__ == "__main__":
    sys.exit(main())
