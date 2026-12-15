# Screen sharing examples

| File | What it is |
|---|---|
| [screenshot.py](screenshot.py) | A minimal client: logs in, reads `ServerInit`, receives the first full frame, acknowledges it, and writes it as a binary PPM image. Python 3 standard library only. |

```sh
python3 screenshot.py <mpc-address> --password <password> --out screen.ppm
```

Options: `--port` (default 7447), `--password` (default empty, for an MPC whose password has been
cleared), `--out` (default `screen.ppm`).

What it demonstrates:

- Message framing, the challenge-response login, and checking the server's proof.
- Parsing `ServerInit` and the pixel format.
- Declaring a codec mask (`0x09`, Raw and Solid only) so that no decompression library is needed.
- Decoding rectangles, including reduced colour precision (`quantBits`).
- Answering `Ping` and sending `FrameAck` and `Bye`.

What it leaves out: the LZ4, Zstandard and JPEG codecs, updates after the first frame, rotation,
input and audio. Raw frames are large (about 4 MB for 1280 × 800), so do not use this codec mask
for a live viewer.

The script was run against the screen-sharing library's own test server (a 1280 × 800 test
pattern) for a correct password and a wrong one. It has not been run against MPC hardware.
