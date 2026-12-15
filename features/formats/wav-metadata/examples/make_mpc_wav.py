#!/usr/bin/env python3
"""Write an "MPC-ready" WAV: audio plus the metadata chunks MPC reads.

Writes the chunks in the same order MPC itself does:

    RIFF/WAVE  'fmt '  'atem'  ['slic']  ['phrs']  'smpl'  ['meta']  'data'

- 'smpl' (with the Akai extension) carries root note, tune and the sample's start/end/loop.
- 'atem' (JSON) carries the same region plus slices and the musical key.
- 'slic' carries the slices again in binary, for older MPC software.
- 'phrs' marks the file as a "patched phrase" (slices locked to a tempo grid) - optional.
- 'meta' carries the tempo.

Audio comes either from an existing WAV (--input; PCM 8/16/24-bit or 32-bit float, mono or
stereo) whose sample data is copied unchanged, or is synthesised (a short tone, or clicks on each
slice for a loop). Python 3.8+, standard library only.

Examples:
    # keygroup tone, root note MIDI 57 (220 Hz), forward loop from frame 11025 to the end
    python3 make_mpc_wav.py -o tone.wav --root 57 --loop-start 11025

    # 1-bar loop at 160 BPM in A minor, chopped into 4 equal slices, as a patched phrase
    python3 make_mpc_wav.py -o loop.wav --tempo 160 --bars 1 --slices 4 --key A "Natural Minor" \
        --patched-phrase

    # tag an existing file
    python3 make_mpc_wav.py --input kick.wav -o kick-mpc.wav --root 36

Check the result with dump_mpc_wav.py. Specification: ../docs/.
"""

import argparse
import json
import math
import struct
import sys

AKAI_SMPL_MANUFACTURER = 0x01000047
AKAI_SMPL_PRODUCT = 0x5E
PPQN = 960
LOOP_MODES = {"off": 0, "forward": 1, "pingpong": 2, "reverse": 3}
SMPL_LOOP_TYPE = {1: 0, 2: 1, 3: 2}  # MPC loop mode -> standard smpl loop type
KEY_NOTES = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]
KEY_SCALES = ["Chromatic", "Major", "Natural Minor", "Harmonic Minor", "Pentatonic Major",
              "Pentatonic Minor", "Dorian", "Phrygian", "Lydian", "Mixolydian", "Aeolian", "Locrian"]
FLAT_TO_SHARP = {"BB": "A#", "DB": "C#", "EB": "D#", "GB": "F#", "AB": "G#"}


def chunk(cid, payload):
    """RIFF chunk. Every chunk MPC reads must have an even size (MPC does not skip pad bytes
    after the chunks it understands), so callers make payloads even; we still pad defensively."""
    out = cid + struct.pack("<I", len(payload)) + payload
    return out + (b"\0" if len(payload) & 1 else b"")


# ---------------------------------------------------------------------------------- audio
def read_input_wav(path):
    """Return (format_tag, channels, rate, bits, raw_data_bytes) from a WAV MPC can read."""
    b = open(path, "rb").read()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        sys.exit(f"{path}: not a RIFF/WAVE file")
    pos, fmt, data = 12, None, None
    while pos + 8 <= len(b):
        cid, size = b[pos:pos + 4], struct.unpack_from("<I", b, pos + 4)[0]
        body = b[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            tag, ch, rate, _, _, bits = struct.unpack_from("<HHIIHH", body, 0)
            if tag == 0xFFFE and len(body) >= 40:
                tag = struct.unpack_from("<H", body, 24)[0]  # first 2 bytes of the subformat GUID
            fmt = (tag, ch, rate, bits)
        elif cid == b"data":
            data = body
        pos += 8 + size + (size & 1)
    if not fmt or data is None:
        sys.exit(f"{path}: missing 'fmt ' or 'data'")
    tag, ch, rate, bits = fmt
    if ch not in (1, 2):
        sys.exit(f"{path}: {ch} channels - MPC loads only mono or stereo WAV")
    if not ((tag == 1 and bits in (8, 16, 24, 32)) or (tag == 3 and bits in (32, 64))):
        sys.exit(f"{path}: format tag {tag} / {bits} bits not supported by MPC")
    frame = ch * bits // 8
    data = data[:len(data) - len(data) % frame]
    return tag, ch, rate, bits, data


def synth(frames, rate, onsets, tone_hz):
    """16-bit mono PCM: either a sustained tone, or a decaying click at each onset frame."""
    out = bytearray()
    if onsets:
        env_len = int(0.08 * rate)
        for i in range(frames):
            since = min((i - o for o in onsets if o <= i), default=frames)
            v = 0.0
            if since < env_len:
                v = math.sin(2 * math.pi * 180 * since / rate) * (1 - since / env_len) ** 2
            out += struct.pack("<h", int(v * 0.8 * 32767))
    else:
        for i in range(frames):
            fade = min(1.0, i / 64)
            out += struct.pack("<h", int(math.sin(2 * math.pi * tone_hz * i / rate) * 0.5 * fade * 32767))
    return bytes(out)


# ---------------------------------------------------------------------------------- chunks
def make_slice(start, end, loop_start, loop_mode=0, pulse=0, xfade=0, xfade_type=0,
               tail_len=0.0, tail_pos=0.5, repeats=0):
    # Field order and names exactly as MPC writes them. Every field is written: MPC leaves any
    # missing field undefined. Integers must be JSON integers (no decimal point).
    return {"Start": start, "End": end, "LoopStart": loop_start, "LoopMode": loop_mode,
            "PulsePosition": pulse, "LoopCrossfadeLength": xfade,
            "LoopCrossfadeType": xfade_type, "TailLength": float(tail_len),
            "TailLoopPosition": float(tail_pos), "NumLoopRepeats": repeats}


def atem_chunk(default, slices, num_bars, key):
    slices_obj = {"defaultSlice": default, "numBars": num_bars, "Num slices": len(slices)}
    for i, s in enumerate(slices):
        slices_obj[f"Slice {i}"] = s
    top = {"version": 1, "value0": slices_obj}  # order matters: version, slices, key
    if key:
        top["value1"] = {"version": 1, "note": key[0], "scale": key[1]}
    text = json.dumps(top, indent=4).encode("utf-8")
    if len(text) & 1:
        text += b"\0"  # MPC pads with one NUL and counts it in the chunk size
    return chunk(b"atem", text)


def slic_chunk(slices):
    body = struct.pack("<HI", 1, len(slices))
    for s in slices:
        body += struct.pack("<IIIH", s["Start"], s["End"], s["LoopStart"], s["LoopMode"])
    return chunk(b"slic", body)


def phrs_chunk(slices, num_bars, tempo):
    body = struct.pack("<HHHI", 1, num_bars, len(slices), int(tempo * 100))
    for s in slices:
        body += struct.pack("<I", s["PulsePosition"])
    return chunk(b"phrs", body)


def smpl_chunk(rate, root, tune, default):
    semi = int(tune)  # truncates toward zero, as MPC does
    fine = int(round((tune - semi) * 100))
    looping = default["LoopMode"] != 0
    hdr = struct.pack("<iiiIiIiii",
                      AKAI_SMPL_MANUFACTURER, AKAI_SMPL_PRODUCT,
                      1000000000 // rate,  # sample period, ns
                      root, 0,  # MIDI unity note, pitch fraction (MPC ignores it)
                      0, 0,  # SMPTE format, offset (MPC writes 25, 0; it ignores them)
                      1 if looping else 0,  # number of loops
                      0)  # sampler data (MPC writes 0)
    loops = b""
    if looping:
        loops = struct.pack("<iiiiii", 0, SMPL_LOOP_TYPE[default["LoopMode"]],
                            default["LoopStart"], default["End"], 0, default["NumLoopRepeats"])
    start, end = default["Start"], default["End"]
    akai = struct.pack("<BBBbbbHHHHHHhIHff",
                       3, 0, root & 0xFF, semi, fine, 0,
                       2 if looping else 0,  # loop type: 2 = loop on, 0 = off
                       0,
                       start & 0xFFFF, start >> 16, end & 0xFFFF, end >> 16,
                       0,  # tempo (MPC ignores it)
                       default["LoopCrossfadeLength"] & 0xFFFFFFFF, default["LoopCrossfadeType"],
                       default["TailLength"], default["TailLoopPosition"])
    return chunk(b"smpl", hdr + loops + akai)


def meta_chunk(tempo):
    return chunk(b"meta", struct.pack("<I", int(round(tempo * 1000))))


def parse_key(note, scale):
    n = note.strip().upper()
    n = FLAT_TO_SHARP.get(n, n)
    if n not in KEY_NOTES:
        sys.exit(f"key note must be one of {KEY_NOTES} (or a flat equivalent)")
    if scale not in KEY_SCALES:
        sys.exit(f"key scale must be one of {KEY_SCALES}")
    return n, scale


# ---------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--input", help="existing WAV whose audio to copy (otherwise synthesised)")
    ap.add_argument("--rate", type=int, default=44100, help="sample rate when synthesising")
    ap.add_argument("--seconds", type=float, default=0.5, help="length of a synthesised tone")
    ap.add_argument("--root", type=int, default=60, help="MIDI root note 0-127 (default 60)")
    ap.add_argument("--tune", type=float, default=0.0, help="tune in semitones, 2 decimals (e.g. -0.25)")
    ap.add_argument("--start", type=int, default=0, help="sample start frame")
    ap.add_argument("--end", type=int, help="sample end frame; playback stops before it (default frames - 1, as MPC writes)")
    ap.add_argument("--loop-start", type=int, help="turn the loop on, starting at this frame")
    ap.add_argument("--loop-mode", choices=["forward", "pingpong", "reverse"], default="forward")
    ap.add_argument("--tempo", type=float, help="tempo in BPM (20-999)")
    ap.add_argument("--bars", type=int, default=2, help="length in 4/4 bars (slices / phrase)")
    ap.add_argument("--slices", type=int, default=0, help="chop into N equal slices (max 128)")
    ap.add_argument("--key", nargs=2, metavar=("NOTE", "SCALE"), help='e.g. --key A "Natural Minor"')
    ap.add_argument("--patched-phrase", action="store_true", help="write 'phrs' (needs --tempo, --slices)")
    a = ap.parse_args()

    if a.tempo is not None and not 20 <= a.tempo <= 999:
        sys.exit("--tempo must be 20..999")
    if not 0 <= a.root <= 127:
        sys.exit("--root must be 0..127")
    if not 0 <= a.slices <= 128:
        sys.exit("--slices must be 0..128")
    if a.patched_phrase and (a.tempo is None or a.slices == 0):
        sys.exit("--patched-phrase needs --tempo and --slices")

    if a.input:
        tag, ch, rate, bits, data = read_input_wav(a.input)
    else:
        tag, ch, rate, bits = 1, 1, a.rate, 16
        if a.slices and a.tempo:
            frames = int(round(rate * 60.0 / a.tempo * 4 * a.bars))
            onsets = [frames * i // a.slices for i in range(a.slices)]
            data = synth(frames, rate, onsets, 0)
        else:
            data = synth(int(a.rate * a.seconds), rate, None, 440.0 * 2 ** ((a.root - 69) / 12))
    frames = len(data) // (ch * bits // 8)
    end = frames - 1 if a.end is None else a.end
    if not 0 <= a.start < end <= frames - 1:
        sys.exit(f"need 0 <= start < end <= {frames - 1}")

    loop_mode = LOOP_MODES[a.loop_mode] if a.loop_start is not None else 0
    loop_start = a.start if a.loop_start is None else a.loop_start
    if not a.start <= loop_start < end:
        sys.exit("--loop-start must be within start..end")
    default = make_slice(a.start, end, loop_start, loop_mode)

    slices = []
    total_pulses = a.bars * 4 * PPQN
    for i in range(a.slices):
        s0 = a.start + (end + 1 - a.start) * i // a.slices
        # MPC's own linked slices end where the next one starts; the last ends at 'end'
        s1 = a.start + (end + 1 - a.start) * (i + 1) // a.slices if i + 1 < a.slices else end
        slices.append(make_slice(s0, s1, s0, 0, total_pulses * i // a.slices))

    key = parse_key(*a.key) if a.key else None
    # 'data' is written last, so an odd size (8/24-bit mono) is harmless.
    fmt = struct.pack("<HHIIHH", tag, ch, rate, rate * ch * bits // 8, ch * bits // 8, bits)
    body = b"WAVE" + chunk(b"fmt ", fmt) + atem_chunk(default, slices, a.bars, key)
    if slices:
        body += slic_chunk(slices)
        if a.patched_phrase:
            body += phrs_chunk(slices, a.bars, a.tempo)
    body += smpl_chunk(rate, a.root, a.tune, default)
    if a.tempo:
        body += meta_chunk(a.tempo)
    body += chunk(b"data", data)
    with open(a.output, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", len(body)) + body)
    print(f"wrote {a.output}: {frames} frames, {ch} ch, {rate} Hz, {bits}-bit")


if __name__ == "__main__":
    main()
