#!/usr/bin/env python3
"""Validate an MPC pattern file (.mpcpattern) against the rules in ../../docs/file-format.md.

Usage: python3 validate_mpcpattern.py [--strict] FILE.mpcpattern [...]

Exit status 0 if every file is valid, 1 otherwise. Warnings do not fail validation unless
--strict is given. Bar counts in the length checks assume a 4/4 clip (3840 pulses per bar),
because the pattern file does not store a time signature.
Standard library only.
"""
import argparse
import json
import sys

PPQN = 960
BAR_4_4 = 4 * PPQN
NO_LENGTH = 9223372036854775807
NUM_MODIFIERS = 16
MODIFIER_NAMES = {
    "Tuning (coarse)", "Tuning (fine)", "Cutoff", "Resonance", "Filter Env Amount", "Pan",
    "Level", "Env Attack", "Env Decay", "Env Release", "Sample Layer", "Sample Slice",
}
SELECTED_MODIFIER_KEY = "EnumCerealisationWrapper(selectedModifierType)"


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def check_note_values(r, where, note, velocity, length, probability=None, ratchet=None):
    if not is_int(note) or not 0 <= note <= 127:
        r.err(where, f"note number must be an integer 0-127, got {note!r}")
    if not is_num(velocity) or not 0.0 <= velocity <= 1.0:
        r.err(where, f"velocity must be a number 0.0-1.0, got {velocity!r}")
    elif velocity == 0:
        r.warn(where, "velocity is 0")
    if not is_int(length) or length < 0:
        r.err(where, f"note length must be a non-negative integer (pulses), got {length!r}")
    elif length == 0:
        r.warn(where, "note length is 0 pulses")
    if probability is not None and (not is_int(probability) or not 0 <= probability <= 100):
        r.err(where, f"probability must be an integer 0-100, got {probability!r}")
    if ratchet is not None and (not is_int(ratchet) or not 1 <= ratchet <= 8):
        r.err(where, f"ratchet must be an integer 1-8, got {ratchet!r}")


def check_compact_event(r, where, ev, kind):
    for key in ("len", "3", "mod", "1", "2"):
        if key not in ev:
            r.err(where, f'compact event is missing "{key}"')
            return None
    if not is_int(ev["len"]) or not is_int(ev["3"]) or not is_int(ev["mod"]):
        r.err(where, '"len", "3" and "mod" must be integers')
        return None
    mod = ev["mod"]
    if mod != 0:
        if not 1 <= mod <= 15:
            r.err(where, f'"mod" must be 0-15, got {mod}')
        if not is_num(ev.get("modVal")):
            r.err(where, '"modVal" (number) is required when "mod" is not 0')
    if kind == "note":
        check_note_values(r, where, ev["1"], ev["2"], ev["len"], ev.get("prob"), ev.get("ratchet"))
        return ev["len"]
    if not is_int(ev["1"]) or ev["1"] < 0:
        r.err(where, 'automation parameter id ("1") must be a non-negative integer')
    if not is_num(ev["2"]):
        r.err(where, 'automation value ("2") must be a number')
    return 0


def check_expanded_event(r, where, ev, kind):
    for key in ("selected", "muted", "invented"):
        if key in ev and not isinstance(ev[key], bool):
            r.err(where, f'"{key}" must be true or false')
        elif key not in ev:
            r.warn(where, f'"{key}" is missing (MPC assumes false)')
    if kind == "note":
        n = ev.get("note")
        if not isinstance(n, dict):
            r.err(where, 'note event needs a "note" object (or the compact keys "len", "1", "2", "3", "mod")')
            return None
        for key in ("note", "velocity", "length"):
            if key not in n:
                r.err(where, f'"note" object is missing "{key}"')
                return None
        check_note_values(r, where, n["note"], n["velocity"], n["length"],
                          n.get("probability"), n.get("ratchet"))
        nver = n.get("version", 0)
        if nver >= 1:
            for i in range(NUM_MODIFIERS):
                if not is_num(n.get(f"modifierValue{i}")):
                    r.warn(where, f'"modifierValue{i}" missing (MPC uses the default)')
                    break
                if not isinstance(n.get(f"modifierActiveState{i}"), bool):
                    r.warn(where, f'"modifierActiveState{i}" missing (MPC assumes false)')
                    break
            sel = n.get(SELECTED_MODIFIER_KEY)
            if sel is not None and sel not in MODIFIER_NAMES:
                r.warn(where, f"unknown selected modifier name {sel!r}")
        else:
            r.warn(where, '"note" object has no "version": 1; per-note modifiers will not be read')
        return n["length"] if is_int(n["length"]) else None
    a = ev.get("automation")
    if not isinstance(a, dict):
        r.err(where, 'automation event needs an "automation" object')
        return None
    for key in ("note", "value", "parameter"):
        if key not in a:
            r.err(where, f'"automation" object is missing "{key}"')
    return 0


def bars(pulses):
    """Whole 4/4 bars needed to hold the given number of pulses (at least 1)."""
    return max(1, -(-pulses // BAR_4_4))


def validate(path):
    r = Report()
    try:
        with open(path, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8")
        doc = json.loads(text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        r.err("file", f"cannot be read as UTF-8 JSON: {e}")
        return r, None
    if raw.startswith(b"\xef\xbb\xbf"):
        r.err("file", "must not start with a UTF-8 byte order mark")
    if not path.lower().endswith(".mpcpattern"):
        r.warn("file", "extension is not .mpcpattern")
    if not isinstance(doc, dict) or not isinstance(doc.get("pattern"), dict):
        r.err("file", 'top level must be an object with a "pattern" object')
        return r, None
    pat = doc["pattern"]
    length = pat.get("length")
    if not is_int(length) or length < 0:
        r.err("pattern.length", f"must be a non-negative integer (pulses), got {length!r}")
    events = pat.get("events")
    if not isinstance(events, list):
        r.err("pattern.events", "must be an array")
        return r, None

    notes = 0
    last_end = 0
    prev_time = -1
    seen = set()
    for i, ev in enumerate(events):
        where = f"events[{i}]"
        if not isinstance(ev, dict):
            r.err(where, "must be an object")
            continue
        version = ev.get("version", 0)
        if not is_int(version) or version < 0:
            r.err(where, '"version" must be a non-negative integer')
            continue
        t, time = ev.get("type"), ev.get("time")
        if not is_int(t):
            r.err(where, '"type" must be an integer')
            continue
        if not is_int(time) or time < 0:
            r.err(where, f'"time" must be a non-negative integer (pulses), got {time!r}')
            continue
        if version == 0:
            kind = {0: "automation", 1: "automation", 2: "note"}.get(t & 0xFF)
        else:
            kind = {0: "automation", 1: "automation", 2: "automation", 3: "note"}.get(t)
        if kind is None:
            r.err(where, f'"type" {t} is not a note or automation event for event version {version} '
                         "(audio events are not allowed in pattern files)")
            continue
        if "channel" in ev:
            if not is_int(ev["channel"]) or not 0 <= ev["channel"] <= 15:
                r.err(where, '"channel" must be an integer 0-15')
            elif version < 2:
                r.warn(where, '"channel" is ignored unless the event has "version": 2')
        compact = all(k in ev for k in ("len", "3", "mod"))
        if compact:
            note_len = check_compact_event(r, where, ev, kind)
        else:
            note_len = check_expanded_event(r, where, ev, kind)
        if time < prev_time:
            r.warn(where, "events are not sorted by time (MPC sorts them on load)")
        prev_time = max(prev_time, time)
        if kind == "note" and note_len is not None:
            notes += 1
            last_end = max(last_end, time + note_len)
            key = (time, ev.get("1") if compact else ev["note"].get("note"))
            if key in seen:
                r.warn(where, "another note with the same time and pitch precedes this one")
            seen.add(key)

    if is_int(length) and length != NO_LENGTH:
        if length == 0:
            r.warn("pattern.length", "is 0")
        elif last_end > length:
            r.warn("pattern.length",
                   f"the last note ends at pulse {last_end}, after the pattern length {length}. "
                   "Loading into a clip ignores \"length\" and sets the clip length from the last "
                   f"note end rounded up to a whole bar, so in 4/4 the clip becomes {bars(last_end)} "
                   f"bar(s) instead of {bars(length)}. Shorten the last note(s) or raise \"length\"")
        elif notes and bars(last_end) < bars(length):
            r.warn("pattern.length",
                   f"is {bars(length)} bar(s) in 4/4, but the last note ends in bar {bars(last_end)}. "
                   "Loading into a clip ignores \"length\", so the clip will be "
                   f"{bars(last_end)} bar(s) and the trailing rest is lost")
    if notes == 0:
        r.warn("pattern.events", "contains no note events")
    summary = (f"{len(events)} events, {notes} notes, last note ends at pulse {last_end} "
               f"({last_end / PPQN:.3f} quarter notes), length field "
               f"{'unset (max value)' if length == NO_LENGTH else length}")
    return r, summary


def main(argv):
    parser = argparse.ArgumentParser(
        prog="validate_mpcpattern.py",
        description=__doc__.split("\n\n", 1)[0],
        epilog=__doc__.split("\n\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", metavar="FILE.mpcpattern")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as errors (exit 1 if any file has a warning)")
    args = parser.parse_args(argv[1:])
    failed = False
    for path in args.files:
        r, summary = validate(path)
        bad = r.errors or (args.strict and r.warnings)
        status = "INVALID" if r.errors else "FAILED (--strict: warnings)" if bad else "OK"
        print(f"{status}: {path}")
        if summary:
            print(f"  {summary}")
        for e in r.errors:
            print(f"  error: {e}")
        for w in r.warnings:
            print(f"  warning: {w}")
        failed = failed or bool(bad)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
