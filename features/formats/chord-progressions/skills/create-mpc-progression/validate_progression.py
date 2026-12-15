#!/usr/bin/env python3
"""Validate MPC .progression files against the rules in ../../docs/file-format.md.

Usage: python3 validate_progression.py [--strict] FILE [FILE ...]

Run from the repository root:
  python3 features/formats/chord-progressions/skills/create-mpc-progression/validate_progression.py --strict FILE

Standard library only. Exit status is 0 when every file passes with no errors.
Errors are things MPC would ignore or misread; warnings are legal but risky.
With --strict, warnings also make a file fail. Notes point out departures from
the factory conventions that MPC does not depend on (for example a progression
that does not start on the tonic); they never make a file fail.
"""

import argparse
import json
import re
import sys
from pathlib import Path

SCALES = [
    "Chromatic", "Major", "Natural Minor", "Harmonic Minor", "Pentatonic Major",
    "Pentatonic Minor", "Dorian", "Phrygian", "Lydian", "Mixolydian", "Aeolian",
    "Locrian", "Blues", "Flamenco", "Gypsy", "Hungarian Gypsy", "Persian",
    "Major Bebop", "Whole Tone",
]
ROLES = ["Root", "Normal", "AboveRoot", "BelowRoot"]
NOTE = re.compile(r"^[A-G][#b]?$")
CHORD = re.compile(r"^([A-G][#b]?)([^/]*)(?:/(.*))?$")
PITCH = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def pitch_class(note):
    value = PITCH[note[0]]
    if note[1:] == "#":
        value += 1
    elif note[1:] == "b":
        value -= 1
    return value % 12


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def check(path):
    """Return (errors, warnings, notes) for one file."""
    errors, warnings, notes = [], [], []

    if path.suffix != ".progression":
        errors.append("file extension must be .progression")

    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"not readable as JSON: {exc}"], warnings, notes

    if not isinstance(doc, dict) or list(doc.keys()) != ["progression"]:
        return ['root must be an object with the single member "progression"'], warnings, notes

    prog = doc["progression"]
    if not isinstance(prog, dict):
        return ['"progression" must be an object'], warnings, notes

    expected = ["name", "rootNote", "scale", "recordingOctave", "chords"]
    for key in expected:
        if key not in prog:
            errors.append(f'missing field "{key}"')
    for key in prog:
        if key not in expected:
            warnings.append(f'unknown field "{key}" is ignored by MPC')
    if errors:
        return errors, warnings, notes

    name = prog["name"]
    if not isinstance(name, str) or not name:
        errors.append('"name" must be a non-empty string')
    elif name != path.stem:
        warnings.append(f'"name" ({name!r}) differs from the file name ({path.stem!r})')

    root = prog["rootNote"]
    if not isinstance(root, str) or not NOTE.match(root):
        errors.append('"rootNote" must be a note name such as "C", "F#" or "Bb"')
        root = None

    if prog["scale"] not in SCALES:
        errors.append(f'"scale" must be one of: {", ".join(SCALES)}')

    octave = prog["recordingOctave"]
    if not is_int(octave) or not -2 <= octave <= 8:
        errors.append('"recordingOctave" must be an integer from -2 to 8')
        octave = None

    chords = prog["chords"]
    if not isinstance(chords, list) or not chords:
        errors.append('"chords" must be a non-empty array')
        return errors, warnings, notes

    if len(chords) > 32:
        warnings.append(f"{len(chords)} chords; MPC's own converter never writes more than 32")

    for index, chord in enumerate(chords):
        where = f"chords[{index}]"
        if not isinstance(chord, dict):
            errors.append(f"{where} must be an object")
            continue
        for key in ("name", "role", "notes"):
            if key not in chord:
                errors.append(f'{where} is missing "{key}"')
        if not all(key in chord for key in ("name", "role", "notes")):
            continue

        chord_root = None
        chord_name = chord["name"]
        match = CHORD.match(chord_name) if isinstance(chord_name, str) else None
        if not match:
            errors.append(f'{where}.name {chord_name!r} must start with a note name A-G')
        else:
            chord_root, suffix, bass = match.groups()
            if not re.fullmatch(r"[A-Za-z0-9]*", suffix):
                errors.append(f"{where}.name {chord_name!r}: suffix may only contain letters and digits")
            elif len(suffix) > 6:
                errors.append(f"{where}.name {chord_name!r}: suffix is cut to 6 characters ({suffix[:6]!r})")
            if suffix[:1] in ("b", "B") and len(chord_root) == 1:
                errors.append(f"{where}.name {chord_name!r}: suffix starting with 'b' is read as a flat")
            if bass is not None and not NOTE.match(bass):
                errors.append(f"{where}.name {chord_name!r}: text after '/' must be a note name")
            elif bass is not None and pitch_class(bass) == pitch_class(chord_root):
                warnings.append(f"{where}.name {chord_name!r}: bass note equals chord note, so it is not shown")

        if chord["role"] not in ROLES:
            errors.append(f'{where}.role must be one of: {", ".join(ROLES)}')

        chord_notes = chord["notes"]
        if not isinstance(chord_notes, list) or not chord_notes:
            errors.append(f"{where}.notes must be a non-empty array")
            continue
        if not all(is_int(n) and 0 <= n <= 127 for n in chord_notes):
            errors.append(f"{where}.notes must contain only integers from 0 to 127")
            continue
        if len(set(chord_notes)) != len(chord_notes):
            warnings.append(f"{where}.notes contains duplicate notes")
        if chord_root and pitch_class(chord_root) not in {n % 12 for n in chord_notes}:
            warnings.append(f"{where}: named {chord_name!r} but no note has that pitch class")

    # MPC does not need the first chord to be the tonic, to have role Root, or to sit in
    # recordingOctave: the first chord is only where bank layout starts (pad-mapping.md),
    # rootNote only sets the transposition reference, and role only picks a colour
    # (file-format.md). These are factory conventions, so they are reported as notes.
    first = chords[0]
    if isinstance(first, dict):
        if first.get("role") != "Root":
            notes.append('chords[0].role is not "Root"; MPC does not require it (role only sets '
                         'the pad colour), but every factory progression starts on a Root chord')
        first_name = first.get("name")
        first_match = CHORD.match(first_name) if isinstance(first_name, str) else None
        if root and first_match and pitch_class(first_match.group(1)) != pitch_class(root):
            notes.append(
                f'first chord {first_name!r} is not on the key\'s root ({root}); fine if intended '
                "(for example a ii-V-I). MPC uses \"rootNote\" only to work out transposition, "
                "so make sure it names the key the chords are written in"
            )
        first_notes = first.get("notes")
        if (root and octave is not None and isinstance(first_notes, list)
                and all(is_int(n) for n in first_notes)):
            in_octave = [n for n in first_notes
                         if n % 12 == pitch_class(root) and n // 12 - 2 == octave]
            if not in_octave:
                notes.append(
                    f"first chord has no {root} in octave {octave} "
                    f"(MIDI {pitch_class(root) + (octave + 2) * 12}); fine if \"recordingOctave\" "
                    "is still the octave holding the chords' main roots"
                )

    return errors, warnings, notes


def main(argv):
    parser = argparse.ArgumentParser(
        prog="validate_progression.py",
        description=__doc__.split("\n\n", 1)[0],
        epilog=__doc__.split("\n\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", metavar="FILE")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as errors (exit 1 if any file has a warning); "
                             "notes never fail")
    args = parser.parse_args(argv[1:])
    failed = False
    for arg in args.files:
        errors, warnings, notes = check(Path(arg))
        bad = errors or (args.strict and warnings)
        status = "FAIL" if errors else "FAIL (--strict: warnings)" if bad else "ok"
        print(f"{status}: {arg}")
        for message in errors:
            print(f"  error: {message}")
        for message in warnings:
            print(f"  warning: {message}")
        for message in notes:
            print(f"  note: {message}")
        failed = failed or bool(bad)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
