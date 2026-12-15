#!/usr/bin/env python3
"""Build and check custom MPC arpeggiator pattern files.

Usage:
  python3 arp_pattern_tool.py build SPEC.json OUT.mid
  python3 arp_pattern_tool.py check [--strict] FILE [...]   (.mid, .midi or .mpcpattern)

SPEC.json for "build":
  {
    "ppq": 480,                      optional, ticks per quarter note, default 480
    "notes": [                       required
      {"start": 0.0, "length": 0.25, "pitch": 60, "velocity": 100},
      ...
    ]
  }
  "start" and "length" are in quarter notes. "pitch" 60 is the key the player holds.
  "velocity" (1-127) is optional and defaults to 100; MPC ignores it in Pattern mode.

"check" reports what MPC will read from each file, following
../../docs/pattern-interpretation.md: display name, notes at 960 pulses per quarter note,
and the loop length. Exit status 0 if every file is usable, 1 otherwise. With --strict,
warnings (for example a digit prefix that MPC strips from the name, velocities that vary
although MPC ignores them, or two files that produce the same pattern name) also give
exit status 1.
Standard library only.
"""
import argparse
import json
import os
import re
import struct
import sys

MPC_PPQN = 960
MAX_NOTES = 128
NO_LENGTH = 9223372036854775807


# ---------------------------------------------------------------------------
# Building a Standard MIDI File

def vlq(value):
    out = [value & 0x7F]
    value >>= 7
    while value:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(out))


def build(spec_path, out_path):
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    ppq = int(spec.get("ppq", 480))
    if not 1 <= ppq <= 0x7FFF:
        raise SystemExit("ppq must be 1-32767")
    events = []  # (tick, order, bytes); order 0 = note off first at equal ticks
    for n in spec["notes"]:
        pitch = int(n["pitch"])
        vel = int(n.get("velocity", 100))
        start = round(float(n["start"]) * ppq)
        end = round((float(n["start"]) + float(n["length"])) * ppq)
        if not 0 <= pitch <= 127 or not 1 <= vel <= 127 or start < 0 or end <= start:
            raise SystemExit(f"bad note: {n}")
        events.append((start, 1, bytes([0x90, pitch, vel])))
        events.append((end, 0, bytes([0x80, pitch, 0])))
    events.sort(key=lambda e: (e[0], e[1]))
    track = bytearray()
    now = 0
    for tick, _, data in events:
        track += vlq(tick - now) + data
        now = tick
    track += b"\x00\xff\x2f\x00"
    with open(out_path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, ppq))
        f.write(b"MTrk" + struct.pack(">I", len(track)) + bytes(track))
    print(f"wrote {out_path}")


# ---------------------------------------------------------------------------
# Reading files the way MPC does

def read_vlq(data, pos):
    value = 0
    while True:
        byte = data[pos]
        pos += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, pos


def read_midi(path):
    """Returns (notes, length, problems, velocities). notes are (time, pitch) in 960-PPQN
    pulses; velocities are the note-on velocities of the matched notes."""
    problems = []
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"MThd" or len(data) < 14:
        return [], 0, ["not a Standard MIDI File (no MThd header)"], []
    header_len = struct.unpack(">I", data[4:8])[0]
    _fmt, ntracks, division = struct.unpack(">HHH", data[8:14])
    if division & 0x8000:
        return [], 0, ["SMPTE time division is not supported; use ticks per quarter note"], []
    scale = MPC_PPQN / max(division, 1)
    pos = 8 + header_len
    notes = []
    velocities = []
    last_end = 0
    for _ in range(ntracks):
        if data[pos:pos + 4] != b"MTrk":
            problems.append("missing MTrk chunk")
            break
        size = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        pos += 8
        end = pos + size
        tick = 0
        status = 0
        open_notes = {}
        while pos < end:
            delta, pos = read_vlq(data, pos)
            tick += delta
            byte = data[pos]
            if byte == 0xFF:
                size, pos = read_vlq(data, pos + 2)
                pos += size
                continue
            if byte in (0xF0, 0xF7):
                size, pos = read_vlq(data, pos + 1)
                pos += size
                continue
            if byte & 0x80:
                status = byte
                pos += 1
            kind, channel = status & 0xF0, status & 0x0F
            nbytes = 1 if kind in (0xC0, 0xD0) else 2
            d = data[pos:pos + nbytes]
            pos += nbytes
            key = (channel, d[0])
            if kind == 0x90 and d[1] > 0:
                open_notes.setdefault(key, []).append((tick, d[1]))
            elif kind == 0x80 or kind == 0x90:
                if open_notes.get(key):
                    start, velocity = open_notes[key].pop(0)
                    t = int(start * scale)
                    length = int((tick - start) * scale)
                    notes.append((t, d[0]))
                    velocities.append(velocity)
                    last_end = max(last_end, t + length)
        unmatched = sum(len(v) for v in open_notes.values())
        if unmatched:
            problems.append(f"{unmatched} note-on(s) without a note-off are ignored")
        pos = end
    length = (last_end + MPC_PPQN - 1) // MPC_PPQN * MPC_PPQN
    return notes, length, problems, velocities


def read_mpcpattern(path):
    problems = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            pattern = json.load(f)["pattern"]
        events = pattern["events"]
        length = pattern["length"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        return [], 0, [f"not a readable pattern file: {e}"], []
    notes = []
    velocities = []
    for ev in events:
        version = ev.get("version", 0)
        note_type = 2 if version == 0 else 3
        ev_type = ev.get("type", -1) & 0xFF if version == 0 else ev.get("type", -1)
        if ev_type != note_type:
            continue
        pitch = ev["1"] if "len" in ev else ev.get("note", {}).get("note")
        velocity = ev.get("2") if "len" in ev else ev.get("note", {}).get("velocity")
        if isinstance(pitch, int) and isinstance(ev.get("time"), int):
            notes.append((ev["time"], pitch))
            velocities.append(velocity)
    if not isinstance(length, int) or length <= 0 or length == NO_LENGTH:
        problems.append('"length" must be set to the loop length in pulses (a positive integer, '
                        "not the 'unset' maximum value) for arpeggiator use")
        length = 0
    return notes, length, problems, velocities


def display_name(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r"^[0-9]+-?", "", stem)


def check(path, strict=False, seen_names=None):
    """Print the report for one file. Returns True if the file passes (with strict,
    a warning also fails it). seen_names maps display names to the first file that
    produced them, to catch collisions between the files checked in one run."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".mid", ".midi"):
        notes, length, problems, velocities = read_midi(path)
    elif ext == ".mpcpattern":
        notes, length, problems, velocities = read_mpcpattern(path)
    else:
        print(f"INVALID: {path}\n  error: extension must be .mid, .midi or .mpcpattern")
        return False
    errors = list(problems) if not notes or length <= 0 else []
    warnings = [] if errors else list(problems)
    name = display_name(path)
    if not notes:
        errors.append("no notes found; MPC skips files with no events")
    if not name.strip():
        errors.append("display name is empty after removing the numeric prefix")
    elif name != name.strip():
        warnings.append(f"display name {name!r} has leading or trailing spaces")
    stem = os.path.splitext(os.path.basename(path))[0]
    if name != stem:
        prefix = stem[:len(stem) - len(name)]
        warnings.append(f"file name starts with {prefix!r}, which MPC strips from the pattern name "
                        f"(shown as {name!r}); it does not affect the sort order. Start the name "
                        "with a letter")
    if seen_names is not None and name.strip():
        if name in seen_names:
            warnings.append(f"pattern name {name!r} is also produced by {seen_names[name]}; "
                            "MPC keeps only one of them")
        else:
            seen_names[name] = path
    distinct_velocities = {v for v in velocities if v is not None}
    if len(distinct_velocities) > 1:
        warnings.append(f"note velocities vary ({len(distinct_velocities)} different values); MPC "
                        "ignores them in Pattern mode - every note gets the arpeggiator's "
                        "velocity setting")
    unique = sorted(set(notes))
    if len(unique) != len(notes):
        warnings.append("notes with the same start time and pitch are merged into one")
    if len(unique) > MAX_NOTES:
        warnings.append(f"{len(unique)} notes; only {MAX_NOTES} fit in the arpeggiator's sequence")
    if notes and length and max(t for t, _ in notes) >= length:
        warnings.append("some notes start at or after the loop length")
    if notes and 60 not in {p for _, p in notes}:
        warnings.append("no note at pitch 60: the held key itself is never played")
    if notes and min(t for t, _ in notes) != 0:
        warnings.append("first note does not start at time 0: the pattern begins with a rest")

    status = "INVALID" if errors else "FAILED (--strict: warnings)" if strict and warnings else "OK"
    print(f"{status}: {path}")
    print(f"  shown in MPC as: {name!r}")
    if notes:
        print(f"  {len(unique)} notes, loop length {length} pulses = {length / MPC_PPQN:g} quarter notes"
              " at step size 1/16")
        offsets = sorted({p - 60 for _, p in notes})
        print(f"  semitone offsets from the held key: {offsets}")
        steps = ", ".join(f"{t / 240:g}" for t, _ in unique[:16])
        print(f"  first note starts (in 1/16 steps): {steps}{' ...' if len(unique) > 16 else ''}")
    for e in errors:
        print(f"  error: {e}")
    for w in warnings:
        print(f"  warning: {w}")
    return not errors and not (strict and warnings)


def main(argv):
    parser = argparse.ArgumentParser(
        prog="arp_pattern_tool.py",
        description=__doc__.split("\n\n", 1)[0],
        epilog=__doc__.split("\n\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", metavar="{build,check}")
    b = sub.add_parser("build", help="write a MIDI file from SPEC.json, then check it")
    b.add_argument("spec", metavar="SPEC.json")
    b.add_argument("out", metavar="OUT.mid")
    b.add_argument("--strict", action="store_true",
                   help="treat warnings from the check as errors")
    c = sub.add_parser("check", help="report what MPC will read from each file")
    c.add_argument("files", nargs="+", metavar="FILE")
    c.add_argument("--strict", action="store_true",
                   help="treat warnings as errors (exit 1 if any file has a warning)")
    args = parser.parse_args(argv[1:])
    if args.cmd == "build":
        build(args.spec, args.out)
        return 0 if check(args.out, args.strict) else 1
    if args.cmd == "check":
        seen = {}
        results = [check(p, args.strict, seen) for p in args.files]
        return 0 if all(results) else 1
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
