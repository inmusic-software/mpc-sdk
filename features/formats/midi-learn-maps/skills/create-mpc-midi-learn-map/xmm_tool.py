#!/usr/bin/env python3
"""Check, inspect and build MPC MIDI Learn map files (.xmm).

Usage:
  xmm_tool.py new OUT.xmm [options]           write a complete map: all 121 targets, unused
                                              unless assigned (see `xmm_tool.py new --help`)
  xmm_tool.py check [--strict] FILE.xmm [...] validate files the way MPC reads them
  xmm_tool.py dump FILE.xmm                   list active pairings, ports and preamble
  xmm_tool.py encode HEX                      encode one MIDI message for <midiPreamble>
  xmm_tool.py decode PAYLOAD                  decode a base64:payload value to hex
  xmm_tool.py targets                         print the Target_control table

Run from the repository root, for example:
  python3 features/formats/midi-learn-maps/skills/create-mpc-midi-learn-map/xmm_tool.py \\
      check --strict "My Controller.xmm"

`check` exits with status 1 if any file has an error. Warnings do not fail the check unless
--strict is given, which treats every warning as an error.
Only the Python standard library is used. The specification is in ../../docs/.
"""

import argparse
import json
import os
import sys
import xml.parsers.expat

# Target_control index -> name shown in MPC's MIDI Learn list. Index order is fixed:
# MPC only ever appends new targets. See ../../docs/target-controls.md.
TARGETS = (
    [f"Pad {i}" for i in range(1, 17)]
    + [f"Pad Bank {c}" for c in "ABCDEFGH"]
    + [f"Q-Link {i}" for i in range(1, 17)]
    + [
        "Q-Link Mode", "Play", "Stop", "Play Start", "Step Back", "Step Forward",
        "Event Back", "Event Forward", "Record", "Record From Sequence Start", "Overdub",
        "Punch In", "Tap Tempo", "Global Automation", "Tempo Source", "Main Volume",
        "Metronome Enable", "Time Correct", "Swing", "Undo", "Redo", "Change Sequence",
        "Change Track", "Sequence Bars", "Sequence Tempo", "Sequence Transpose",
        "Sequence Loop Enable", "Sequence Loop Start", "Sequence Loop End", "Note Repeat",
        "Full Level", "User Level", "16 Level", "Erase", "Looper Record Overdub",
        "Looper Play", "Looper Replace", "Looper Reverse", "Looper Clear", "Looper Seq Sync",
        "Looper Bar Length", "Looper Output Gain", "Looper Record To",
        "Step Sequencer Current Bar", "Step Sequencer Select Pad", "MIDI Tab", "Audio Tab",
        "Grid Tab", "Wave Tab", "List Edit Tab", "Mode Main", "Mode Track View",
        "Mode Program Edit", "Mode Sample Edit", "Mode Pad Mixer", "Mode Track Mixer",
        "Mode Step Sequencer", "Mode Sampler", "Mode Looper", "Mode Pad Mute",
        "Mode Track Mute", "Mode Next Sequence", "Mode Song", "Mode MIDI Control",
        "Show/Hide Inspector", "Show/Hide Pad Channel", "Show/Hide Track Channel",
        "Show/Hide MIDI Track Channel", "Show/Hide Bottom Panel", "Show/Hide MIDI Keyboard",
        "Browser Project Info", "Browser ProjectNotes", "Browser History", "Browser MidiLearn",
        "Browser Media", "Browser Expansions", "Browser File", "Retrospective Record",
        "Browser Help", "Browser MIDI Monitor", "User Level Velocity",
    ]
)
assert len(TARGETS) == 121

MAPPING_TYPES = {0: "none", 1: "note", 2: "CC", 3: "pitch bend"}
CONTROL_TYPES = {
    1: "Toggle Button", 2: "Momentary Button", 3: "Fixed Button", 4: "Note",
    5: "Abs CC", 6: "Rel CC Offset", 7: "Rel CC 2's Complement",
}
RELATIVE_ONLY = {57}  # Time Correct responds only to relative CC types (6, 7)
KNOWN_TOP_LEVEL = {"device", "midiPreamble", "shouldSyncMidi", "pairing"}

# MPC's base64 variant (not RFC 4648): "<byteCount>." + 6-bit groups, LSB first.
_ENC = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"
_DEC = [63, 0, 0, 0, 0, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 0, 0, 0, 0, 0, 0, 0,
        1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24,
        25, 26, 0, 0, 0, 0, 0, 0, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41,
        42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52]


def mpc_b64_encode(data: bytes) -> str:
    bits = int.from_bytes(data, "little")
    n_chars = (len(data) * 8 + 5) // 6
    return f"{len(data)}." + "".join(_ENC[(bits >> (6 * i)) & 63] for i in range(n_chars))


def mpc_b64_decode(text: str) -> bytes:
    if "." not in text:
        raise ValueError("no '.' separator")
    size_str, chars = text.split(".", 1)
    size = int(size_str) if size_str.strip().lstrip("-").isdigit() else 0
    if size < 0:
        raise ValueError("negative size")
    bits, pos = 0, 0
    for ch in chars:
        c = ord(ch) - 43
        if 0 <= c < len(_DEC):
            bits |= _DEC[c] << pos
            pos += 6
    return (bits & ((1 << (size * 8)) - 1)).to_bytes(size, "little") if size else b""


def midi_problem(msg: bytes):
    """Return a description of why msg is not one complete MIDI message, or None."""
    if not msg:
        return "empty message"
    s = msg[0]
    if s == 0xF0:
        if msg[-1] != 0xF7:
            return "sysex does not end with F7"
        if any(b & 0x80 for b in msg[1:-1]):
            return "sysex contains a status byte before F7"
        return None
    if s < 0x80:
        return "first byte is not a status byte"
    expected = {0x8: 3, 0x9: 3, 0xA: 3, 0xB: 3, 0xC: 2, 0xD: 2, 0xE: 3}.get(s >> 4)
    if expected is None:
        expected = {0xF1: 2, 0xF2: 3, 0xF3: 2}.get(s, 1)
    if len(msg) != expected:
        return f"status {s:02X} expects {expected} bytes, got {len(msg)}"
    return None


class Node:
    def __init__(self, name, attrs, line):
        self.name, self.attrs, self.line, self.children = name, attrs, line, []


def parse(path):
    """Parse without namespace processing, so 'base64:payload' is a plain attribute (as MPC does)."""
    root, stack = None, []
    p = xml.parsers.expat.ParserCreate()

    def start(name, attrs):
        nonlocal root
        node = Node(name, attrs, p.CurrentLineNumber)
        if stack:
            stack[-1].children.append(node)
        else:
            root = node
        stack.append(node)

    p.StartElementHandler = start
    p.EndElementHandler = lambda name: stack.pop()
    with open(path, "rb") as f:
        p.ParseFile(f)
    return root


def to_int(value):
    try:
        return int(value.strip())
    except (ValueError, AttributeError):
        return None


def parse_version(v):
    parts = (v or "0.0").split(".")
    major = to_int(parts[0]) or 0
    minor = to_int(parts[1]) if len(parts) > 1 else 0
    return major, minor or 0


def check(path, out):
    errors, warnings = [], []
    err = lambda line, msg: errors.append(f"{path}:{line}: error: {msg}")
    warn = lambda line, msg: warnings.append(f"{path}:{line}: warning: {msg}")

    if not path.endswith(".xmm"):
        err(0, "file name must end in '.xmm' (lower case); MPC ignores other files")
    try:
        root = parse(path)
    except (xml.parsers.expat.ExpatError, OSError) as e:
        err(0, f"not well-formed XML ({e}); MPC skips the file")
        return errors, warnings, None

    if root.name != "MidiLearnMap_":
        err(root.line, f"root element is <{root.name}>, must be <MidiLearnMap_>; MPC skips the file")
        return errors, warnings, None
    if not root.children:
        err(root.line, "root element has no child elements; MPC skips the file")

    manufacturer = root.attrs.get("Manufacturer", "")
    if not manufacturer:
        warn(root.line, "no Manufacturer attribute: the map is neither factory nor user and does "
                        "not appear in MPC's Factory or User map menus")
    major, minor = parse_version(root.attrs.get("Version"))

    devices = [c for c in root.children if c.name == "device"]
    preambles = [c for c in root.children if c.name == "midiPreamble"]
    syncs = [c for c in root.children if c.name == "shouldSyncMidi"]
    inputs, outputs = [], []
    for d in devices:
        if minor < 1:
            warn(d.line, "<device> is ignored unless Version is 0.1 or later")
        for port in d.children:
            if port.name not in ("Input", "Output"):
                warn(port.line, f"<{port.name}> inside <device> is ignored")
                continue
            for attr in ("UnixPortName", "WindowsPortName"):
                if not port.attrs.get(attr):
                    warn(port.line, f"<{port.name}> has no {attr}: no port matches on that platform")
            (inputs if port.name == "Input" else outputs).append(port.attrs)

    for pre in preambles:
        if minor < 2:
            warn(pre.line, "<midiPreamble> is ignored unless Version is 0.2 or later")
        if not (inputs and outputs):
            warn(pre.line, "<midiPreamble> is never sent: <device> needs at least one Input "
                           "and one Output")
        for msg in pre.children:
            if msg.name != "message":
                continue
            payload = msg.attrs.get("base64:payload")
            if payload is None:
                warn(msg.line, "<message> without a base64:payload attribute is ignored")
                continue
            try:
                data = mpc_b64_decode(payload)
            except ValueError as e:
                err(msg.line, f"payload is not MPC base64 ({e})")
                continue
            if mpc_b64_encode(data) != payload:
                warn(msg.line, "payload does not round-trip; check the byte count before the '.'")
            problem = midi_problem(data)
            if problem:
                err(msg.line, f"payload is not one complete MIDI message: {problem}")
    for s in syncs:
        if minor < 3:
            warn(s.line, "<shouldSyncMidi/> is ignored unless Version is 0.3 or later")
        if not (inputs and outputs):
            warn(s.line, "<shouldSyncMidi/> has no effect: <device> needs an Input and an Output")

    seen_targets, seen_msgs, unknown_targets = {}, {}, []
    for child in root.children:
        if child.name not in KNOWN_TOP_LEVEL:
            warn(child.line, f"unknown element <{child.name}> is ignored")
        if child.name != "pairing":
            continue
        tgt = next((c for c in child.children if c.name == "Target_"), None)
        mp = next((c for c in child.children if c.name == "Mapping_"), None)
        if tgt is None:
            warn(child.line, "<pairing> without <Target_> is ignored")
            continue
        t = to_int(tgt.attrs.get("Target_control"))
        if t is None:
            err(tgt.line, "Target_control must be an integer")
            continue
        if t < 0:
            err(tgt.line, f"Target_control {t} is negative")
            continue
        if t >= len(TARGETS):
            unknown_targets.append(t)
            continue
        if t in seen_targets:
            warn(tgt.line, f"target {t} ({TARGETS[t]}) also listed at line {seen_targets[t]}; "
                           "the last one wins")
        seen_targets[t] = tgt.line
        if mp is None:
            warn(child.line, f"<pairing> for target {t} has no <Mapping_>: the target is cleared")
            continue
        a = mp.attrs
        vals = {k: to_int(a.get(f"Mapping_{k}", d)) for k, d in
                (("type", "0"), ("channel", "0"), ("data1", "0"), ("control", "4"), ("reverse", "0"))}
        for k, v in vals.items():
            if v is None:
                err(mp.line, f"Mapping_{k} must be an integer")
        if None in vals.values():
            continue
        mtype, ch, d1, ctl, rev = (vals[k] for k in ("type", "channel", "data1", "control", "reverse"))
        if mtype not in MAPPING_TYPES:
            err(mp.line, f"Mapping_type {mtype} is not 0-3")
            continue
        if rev not in (0, 1):
            warn(mp.line, f"Mapping_reverse should be 0 or 1 (non-zero means reversed)")
        if mtype == 0 or ch == -1:
            continue  # unassigned
        if not 1 <= ch <= 16:
            err(mp.line, f"Mapping_channel {ch} must be 1-16 for an assigned mapping (it never matches)")
        if not 0 <= d1 <= 127:
            err(mp.line, f"Mapping_data1 {d1} must be 0-127")
        if mtype == 3 and d1 != 0:
            err(mp.line, "pitch bend mappings must have Mapping_data1=\"0\" (otherwise they never match)")
        if ctl not in CONTROL_TYPES:
            err(mp.line, f"Mapping_control {ctl} is not 1-7; MPC does nothing for this mapping")
        if ctl in (6, 7) and mtype != 2:
            warn(mp.line, "relative control types (6, 7) only respond to CC messages")
        if t in RELATIVE_ONLY and ctl not in (6, 7):
            warn(mp.line, f"{TARGETS[t]} only responds to relative CC control types (6 or 7)")
        key = (mtype, ch, d1)
        seen_msgs.setdefault(key, []).append(t)

    for (mtype, ch, d1), ts in seen_msgs.items():
        if len(ts) > 1:
            names = ", ".join(f"{t} ({TARGETS[t]})" for t in ts)
            warn(0, f"{MAPPING_TYPES[mtype]} ch{ch} {d1} drives several targets at once: {names}")

    if unknown_targets:
        shown = ", ".join(str(t) for t in unknown_targets[:5])
        more = f" and {len(unknown_targets) - 5} more" if len(unknown_targets) > 5 else ""
        warn(0, f"{len(unknown_targets)} pairing(s) use Target_control values above "
                f"{len(TARGETS) - 1} ({shown}{more}); current MPC ignores them")

    missing = [t for t in range(len(TARGETS)) if t not in seen_targets]
    if missing:
        warn(0, f"{len(missing)} of {len(TARGETS)} targets are not listed; when this map is loaded "
                "they keep the previous map's assignments. List every target, with "
                "Mapping_type=\"0\" for unused ones")

    summary = dict(manufacturer=manufacturer, version=f"{major}.{minor}", active=sum(
        len(v) for v in seen_msgs.values()), inputs=len(inputs), outputs=len(outputs))
    return errors, warnings, summary


def cmd_check(paths, strict=False):
    failed = False
    for path in paths:
        errors, warnings, summary = check(path, sys.stdout)
        for line in errors + warnings:
            print(line)
        if summary:
            kind = ("user" if summary["manufacturer"] == "User"
                    else "factory" if summary["manufacturer"] else "unlisted")
            status = ("FAIL" if errors else "FAIL (--strict: warnings)" if strict and warnings
                      else "OK")
            print(f"{path}: {status} ({kind} map, version {summary['version']}, "
                  f"{summary['active']} active pairings, {summary['inputs']} input / "
                  f"{summary['outputs']} output port entries)")
        else:
            print(f"{path}: FAIL")
        failed |= bool(errors) or (strict and bool(warnings))
    return 1 if failed else 0


def cmd_dump(path):
    root = parse(path)
    print(f"root <{root.name}> {root.attrs}")
    for c in root.children:
        if c.name == "device":
            for p in c.children:
                print(f"  {p.name}: {p.attrs}")
        elif c.name == "midiPreamble":
            for m in c.children:
                data = mpc_b64_decode(m.attrs.get("base64:payload", ""))
                print(f"  preamble message ({len(data)} bytes): {data.hex(' ').upper()}")
        elif c.name == "shouldSyncMidi":
            print("  shouldSyncMidi")
        elif c.name == "pairing":
            t = next((x for x in c.children if x.name == "Target_"), None)
            m = next((x for x in c.children if x.name == "Mapping_"), None)
            if t is None or m is None:
                continue
            ti = to_int(t.attrs.get("Target_control"))
            a = m.attrs
            if a.get("Mapping_type", "0") == "0" or a.get("Mapping_channel") == "-1":
                continue
            name = TARGETS[ti] if ti is not None and 0 <= ti < len(TARGETS) else "(ignored)"
            print(f"  {ti:>3} {name:<28} {MAPPING_TYPES.get(to_int(a.get('Mapping_type')), '?'):<10} "
                  f"ch {a.get('Mapping_channel')} data1 {a.get('Mapping_data1')} "
                  f"{CONTROL_TYPES.get(to_int(a.get('Mapping_control')), '?')}"
                  f"{' reversed' if a.get('Mapping_reverse', '0') not in ('0', '') else ''}")
    return 0


# ---------------------------------------------------------------------------------------------
# `new`: write a complete starting map

NEW_HELP_EPILOG = """\
The map's display name in MPC is the file name without .xmm, so name OUT.xmm after the
controller. Every target 0-120 is written; targets without an assignment get
Mapping_type="0" Mapping_channel="0" Mapping_data1="0" Mapping_control="4" Mapping_reverse="0",
which is what MPC itself writes. Version is set to the lowest value that enables what you asked
for: none without ports, 0.1 with ports, 0.2 with a preamble, 0.3 with --sync.

PORT is the name exactly as MPC's MIDI preferences show it. Write "NAME" to use the same name on
macOS/standalone and on Windows, or "MACOS NAME::WINDOWS NAME" when they differ. Repeat the option
for each variant (for example a second Windows port "MIDIIN2 (...)").

ASSIGN is TARGET=TYPE:CHANNEL:DATA1:CONTROL[:r]
  TARGET   index 0-120, or the target's name as `xmm_tool.py targets` prints it ("Play", "Pad 1")
  TYPE     note | cc | pb (pitch bend), or 1 | 2 | 3
  CHANNEL  1-16 (1-based, as the controller documentation numbers them)
  DATA1    note or CC number 0-127; 0 for pitch bend
  CONTROL  1 toggle | 2 momentary | 3 fixed | 4 note | 5 abs | 6 rel-offset | 7 rel-2c
  r        optional: reverse (Mapping_reverse="1")
  e.g. --assign "Pad 1=note:10:36:4" --assign Play=cc:1:118:3 --assign 24=cc:1:70:5

--spec FILE.json gives the same information as JSON; command-line options are applied after it
(scalars replace, lists append):
  {
    "manufacturer": "Acme",
    "ports":   ["Acme Keys 25"],
    "inputs":  ["Acme Keys 25::MIDIIN2 (Acme Keys 25)"],
    "outputs": [{"mac": "Acme Keys 25", "windows": "Acme Keys 25"}],
    "preamble": ["F0 7E 7F 06 01 F7"],
    "syncMidi": false,
    "pairings": [
      {"target": "Play", "type": "cc", "channel": 1, "data1": 118, "control": 3},
      {"target": 0, "type": "note", "channel": 10, "data1": 36, "control": 4, "reverse": false}
    ]
  }

The written file is then run through `check`; `new` exits 1 if it has errors, or warnings with
--strict.
"""

TYPE_NAMES = {"none": 0, "note": 1, "cc": 2, "pb": 3, "pitchbend": 3, "pitch-bend": 3}
CONTROL_NAMES = {"toggle": 1, "momentary": 2, "fixed": 3, "note": 4, "abs": 5,
                 "rel-offset": 6, "rel-2c": 7}
UNUSED_MAPPING = dict(type=0, channel=0, data1=0, control=4, reverse=0)


class SpecError(ValueError):
    pass


def _lookup(value, names, what, low, high):
    if isinstance(value, bool):
        raise SpecError(f"{what} {value!r} is not valid")
    if isinstance(value, int):
        number = value
    else:
        text = str(value).strip().lower()
        if text in names:
            return names[text]
        number = to_int(text)
        if number is None or str(number) != text:
            choices = f"one of {', '.join(names)} or " if names else ""
            raise SpecError(f"{what} {value!r} is not {choices}{low}-{high}")
    if not low <= number <= high:
        raise SpecError(f"{what} {value!r} is not in {low}-{high}")
    return number


def resolve_target(value):
    if isinstance(value, int) and not isinstance(value, bool):
        index = value
    else:
        text = str(value).strip()
        index = to_int(text) if text.lstrip("-").isdigit() else None
        if index is None:
            matches = [i for i, n in enumerate(TARGETS) if n.lower() == text.lower()]
            if not matches:
                raise SpecError(f"unknown target {value!r}; run `xmm_tool.py targets` for the names")
            index = matches[0]
    if not 0 <= index < len(TARGETS):
        raise SpecError(f"target {value!r} is not in 0-{len(TARGETS) - 1}")
    return index


def make_mapping(target, mtype, channel, data1, control, reverse=False):
    """Validate one assignment against the rules `check` enforces; return (index, mapping)."""
    t = resolve_target(target)
    m = dict(UNUSED_MAPPING)
    m["type"] = _lookup(mtype, TYPE_NAMES, "type", 0, 3)
    if m["type"] == 0:
        return t, m
    m["channel"] = _lookup(channel, {}, "channel", 1, 16)
    m["data1"] = _lookup(data1, {}, "data1", 0, 127)
    m["control"] = _lookup(control, CONTROL_NAMES, "control", 1, 7)
    if not isinstance(reverse, bool):
        if str(reverse).strip().lower() in ("0", "1", "r", "true", "false", ""):
            reverse = str(reverse).strip().lower() in ("1", "r", "true")
        else:
            raise SpecError(f"reverse {reverse!r} must be true or false")
    m["reverse"] = 1 if reverse else 0
    where = f"target {t} ({TARGETS[t]})"
    if m["type"] == 3 and m["data1"] != 0:
        raise SpecError(f"{where}: pitch bend needs data1 0")
    if m["control"] in (6, 7) and m["type"] != 2:
        raise SpecError(f"{where}: relative control types 6 and 7 only respond to CC")
    if t in RELATIVE_ONLY and m["control"] not in (6, 7):
        raise SpecError(f"{where} only responds to relative CC control types (6 or 7)")
    return t, m


def parse_assign(text):
    if "=" not in text:
        raise SpecError(f"--assign {text!r}: expected TARGET=TYPE:CHANNEL:DATA1:CONTROL[:r]")
    target, rest = text.rsplit("=", 1)
    parts = rest.split(":")
    if parts and parts[0].strip().lower() in ("0", "none") and len(parts) == 1:
        return make_mapping(target, 0, 0, 0, 4)
    if len(parts) not in (4, 5) or (len(parts) == 5 and parts[4].strip().lower() != "r"):
        raise SpecError(f"--assign {text!r}: expected TARGET=TYPE:CHANNEL:DATA1:CONTROL[:r]")
    return make_mapping(target, parts[0], parts[1], parts[2], parts[3], len(parts) == 5)


def parse_port(value, what):
    if isinstance(value, dict):
        mac, win = value.get("mac", ""), value.get("windows", "")
    elif isinstance(value, str):
        mac, sep, win = value.partition("::")
        if not sep:
            win = mac
    else:
        raise SpecError(f"{what} {value!r} must be a string or an object with mac and windows")
    if not isinstance(mac, str) or not isinstance(win, str) or not mac.strip() or not win.strip():
        raise SpecError(f"{what} {value!r} needs a non-empty name for macOS and for Windows")
    return mac, win


def parse_message(text):
    try:
        data = bytes.fromhex(text.replace(",", " "))
    except ValueError:
        raise SpecError(f"preamble message {text!r} is not hex bytes")
    problem = midi_problem(data)
    if problem:
        raise SpecError(f"preamble message {text!r} is not one complete MIDI message: {problem}")
    return data


def _xml_attr(value):
    return (value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def render_map(manufacturer, inputs, outputs, preamble, sync, mappings):
    if preamble or sync:
        if not (inputs and outputs):
            raise SpecError("a preamble or --sync needs at least one input and one output port")
    version = "0.3" if sync else "0.2" if preamble else "0.1" if (inputs or outputs) else None
    root = f'<MidiLearnMap_ Manufacturer="{_xml_attr(manufacturer)}"'
    root += f' Version="{version}">' if version else ">"
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "", root]
    if inputs or outputs:
        lines.append("  <device>")
        for tag, ports in (("Input", inputs), ("Output", outputs)):
            for mac, win in ports:
                lines.append(f'    <{tag} UnixPortName="{_xml_attr(mac)}" '
                             f'WindowsPortName="{_xml_attr(win)}"/>')
        lines.append("  </device>")
    if preamble:
        lines.append("  <midiPreamble>")
        for data in preamble:
            lines.append(f'    <message base64:payload="{mpc_b64_encode(data)}"/>')
        lines.append("  </midiPreamble>")
    if sync:
        lines.append("  <shouldSyncMidi/>")
    for t in range(len(TARGETS)):
        m = mappings.get(t, UNUSED_MAPPING)
        lines += [
            "  <pairing>",
            f'    <Target_ Target_control="{t}"/>',
            f'    <Mapping_ Mapping_type="{m["type"]}" Mapping_channel="{m["channel"]}" '
            f'Mapping_data1="{m["data1"]}" Mapping_control="{m["control"]}" '
            f'Mapping_reverse="{m["reverse"]}"/>',
            "  </pairing>",
        ]
    lines.append("</MidiLearnMap_>")
    return "\n".join(lines) + "\n"


def cmd_new(argv):
    ap = argparse.ArgumentParser(
        prog="xmm_tool.py new",
        description="Write a complete MIDI Learn map (.xmm) listing all 121 targets.",
        epilog=NEW_HELP_EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", metavar="OUT.xmm", help="file to write; its name is the map's name")
    ap.add_argument("--manufacturer", "-m", metavar="NAME",
                    help='vendor name (factory-style map, listed under Factory > NAME and never '
                         'rewritten by MPC), or "User" for an editable user map (default: User)')
    ap.add_argument("--port", action="append", default=[], metavar="PORT",
                    help="add PORT as both an <Input> and an <Output>")
    ap.add_argument("--input", action="append", default=[], metavar="PORT", help="add an <Input>")
    ap.add_argument("--output", action="append", default=[], metavar="PORT",
                    help="add an <Output>")
    ap.add_argument("--preamble", action="append", default=[], metavar="HEX",
                    help='add one complete MIDI message to <midiPreamble>, e.g. "F0 7E 7F 06 01 F7"')
    ap.add_argument("--sync", action="store_true",
                    help="add <shouldSyncMidi/> (MPC switches on MIDI clock out to the port)")
    ap.add_argument("--assign", "-a", action="append", default=[], metavar="ASSIGN",
                    help="assign one target (format below); later assignments replace earlier ones")
    ap.add_argument("--spec", metavar="FILE.json", help="read settings and assignments from JSON")
    ap.add_argument("--force", "-f", action="store_true", help="overwrite OUT.xmm if it exists")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 if the written file has any check warning")
    args = ap.parse_args(argv)

    try:
        spec = {}
        if args.spec:
            with open(args.spec, encoding="utf-8") as f:
                spec = json.load(f)
            if not isinstance(spec, dict):
                raise SpecError("the JSON spec must be an object")
            unknown = set(spec) - {"manufacturer", "inputs", "outputs", "ports", "preamble",
                                   "syncMidi", "pairings"}
            if unknown:
                raise SpecError(f"unknown keys in {args.spec}: {', '.join(sorted(unknown))}")
        manufacturer = args.manufacturer or spec.get("manufacturer") or "User"
        if not isinstance(manufacturer, str) or not manufacturer.strip():
            raise SpecError("manufacturer must be a non-empty string")
        inputs, outputs = [], []
        for value in list(spec.get("ports", [])) + args.port:
            port = parse_port(value, "port")
            inputs.append(port)
            outputs.append(port)
        inputs += [parse_port(v, "input") for v in list(spec.get("inputs", [])) + args.input]
        outputs += [parse_port(v, "output") for v in list(spec.get("outputs", [])) + args.output]
        preamble = [parse_message(m) for m in list(spec.get("preamble", [])) + args.preamble]
        sync = bool(spec.get("syncMidi", False)) or args.sync
        mappings = {}
        for i, p in enumerate(spec.get("pairings", [])):
            if not isinstance(p, dict) or "target" not in p or "type" not in p:
                raise SpecError(f"pairings[{i}] needs at least target and type")
            t, m = make_mapping(p["target"], p["type"], p.get("channel"), p.get("data1"),
                                p.get("control"), p.get("reverse", False))
            mappings[t] = m
        for text in args.assign:
            t, m = parse_assign(text)
            mappings[t] = m
        if not args.out.endswith(".xmm"):
            raise SpecError("OUT must end in '.xmm' (lower case); MPC ignores other files")
        text = render_map(manufacturer.strip(), inputs, outputs, preamble, sync, mappings)
    except (SpecError, OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if os.path.exists(args.out) and not args.force:
        print(f"error: {args.out} exists; use --force to overwrite", file=sys.stderr)
        return 2
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if manufacturer.strip() == "User" and (inputs or outputs):
        print('note: Manufacturer "User" maps lose Version, the preamble and sync (and so the '
              "port names) the first time MPC saves them; use a vendor name to keep them",
              file=sys.stderr)
    print(f"wrote {args.out} ({len(mappings)} of {len(TARGETS)} targets assigned)")
    return cmd_check([args.out], args.strict)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "new":
        return cmd_new(argv[2:])
    if argv[1] in ("-h", "--help") or (len(argv) > 2 and argv[2] in ("-h", "--help")):
        print(__doc__)
        return 0
    cmd, args = argv[1], argv[2:]
    if cmd == "check":
        strict = "--strict" in args
        files = [a for a in args if a != "--strict"]
        if files:
            return cmd_check(files, strict)
    if cmd == "dump" and len(args) == 1:
        return cmd_dump(args[0])
    if cmd == "encode" and args:
        data = bytes.fromhex("".join(args))
        problem = midi_problem(data)
        if problem:
            print(f"warning: {problem}", file=sys.stderr)
        print(f'<message base64:payload="{mpc_b64_encode(data)}"/>')
        return 0
    if cmd == "decode" and len(args) == 1:
        print(mpc_b64_decode(args[0]).hex(" ").upper())
        return 0
    if cmd == "targets":
        for i, n in enumerate(TARGETS):
            print(f"{i:>3}  {n}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
