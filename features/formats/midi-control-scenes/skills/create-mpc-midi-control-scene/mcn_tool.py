#!/usr/bin/env python3
"""Build, check and dump MPC MIDI control scene files (.mcn).

    python3 mcn_tool.py build SPEC.json OUT.mcn [--app-version 3.7.0.51] [--platform OSX]
    python3 mcn_tool.py check [--strict] FILE.mcn [FILE.mcn ...]
    python3 mcn_tool.py dump FILE.mcn [--all]

`build` writes the current encoding (gzip + ACVS header + JSON) from a small spec file.
`check` validates either encoding and exits non-zero if MPC would reject or misread the file
(with --strict, also if there is any warning).
`dump` prints the mappings, one line per mapped control and bank.

See ../../docs/scene-file-format.md for the format and ../../docs/control-reference.md
for the control table. Standard library only.
"""
import argparse
import gzip
import json
import re
import sys
import xml.etree.ElementTree as ET

NUM_BANKS = 8
BANK_LETTERS = "ABCDEFGH"
DATA_TYPE = "SerialisableSceneData"

# (name, mapping type) for every control index, in file order. Empty name = reserved slot.
CONTROLS = [
    ('Step Seq', 'B'),
    ('Next Seq', 'B'),
    ('Track Mute', 'B'),
    ('Pad Assign', 'B'),
    ('Track Edit', 'B'),
    ('Track Mix', 'B'),
    ('Seq Edit', 'B'),
    ('Sample Edit', 'B'),
    ('Song', 'B'),
    ('Project', 'B'),
    ('Sequence', 'B'),
    ('Program', 'B'),
    ('Sample', 'B'),
    ('No Filter', 'B'),
    ('Browser', 'B'),
    ('Undo', 'B'),
    ('Tap Tempo', 'B'),
    ('Enter', 'B'),
    ('-/+', 'B'),
    ('Numeric Entry', 'B'),
    ('0', 'B'),
    ('1', 'B'),
    ('2', 'B'),
    ('3', 'B'),
    ('4', 'B'),
    ('5', 'B'),
    ('6', 'B'),
    ('7', 'B'),
    ('8', 'B'),
    ('9', 'B'),
    ('Erase', 'B'),
    ('Instance Prev', 'B'),
    ('Instance Next', 'B'),
    ('Instance Solo', 'B'),
    ('Instance Mute', 'B'),
    ('Q-Link 1', 'Q'),
    ('Q-Link 2', 'Q'),
    ('Q-Link 3', 'Q'),
    ('Q-Link 4', 'Q'),
    ('Q-Link 5', 'Q'),
    ('Q-Link 6', 'Q'),
    ('Q-Link 7', 'Q'),
    ('Q-Link 8', 'Q'),
    ('Q-Link 9', 'Q'),
    ('Q-Link 10', 'Q'),
    ('Q-Link 11', 'Q'),
    ('Q-Link 12', 'Q'),
    ('Q-Link 13', 'Q'),
    ('Q-Link 14', 'Q'),
    ('Q-Link 15', 'Q'),
    ('Q-Link 16', 'Q'),
    ('Pad 1', 'P'),
    ('Pad 2', 'P'),
    ('Pad 3', 'P'),
    ('Pad 4', 'P'),
    ('Pad 5', 'P'),
    ('Pad 6', 'P'),
    ('Pad 7', 'P'),
    ('Pad 8', 'P'),
    ('Pad 9', 'P'),
    ('Pad 10', 'P'),
    ('Pad 11', 'P'),
    ('Pad 12', 'P'),
    ('Pad 13', 'P'),
    ('Pad 14', 'P'),
    ('Pad 15', 'P'),
    ('Pad 16', 'P'),
    ('Copy', 'B'),
    ('XYFX X-Axis', 'XY'),
    ('XYFX Y-Axis', 'XY'),
    ('Rec Arm', 'B'),
    ('Read/Write', 'B'),
    ('Mute', 'B'),
    ('Solo', 'B'),
    ('Project', 'B'),
    ('Program', 'B'),
    ('Pad Scene', 'B'),
    ('Pad Parameter', 'B'),
    ('Screen', 'B'),
    ('', 'B'),
    ('Sampler', 'B'),
    ('XYFX', 'B'),
    ('Pad Perform', 'B'),
    ('Pad Mixer', 'B'),
    ('Track Mixer', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('TC', 'B'),
    ('Mix', 'B'),
    ('Mute', 'B'),
    ('', 'B'),
    ('Pad Mute', 'B'),
    ('Touch Strip', 'T'),
    ('TC', 'B'),
    ('Mode', 'B'),
    ('Quantize', 'B'),
    ('Zoom', 'B'),
    ('Tune', 'B'),
    ('Track Select', 'B'),
    ('Program Select', 'B'),
    ('Sample Select', 'B'),
    ('Sample Start', 'B'),
    ('Sample End', 'B'),
    ('Strip', 'B'),
    ('Metronome', 'B'),
    ('Touch FX', 'B'),
    ('Strip', 'B'),
    ('Grid', 'B'),
    ('', 'B'),
    ('Sounds', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('Arp', 'B'),
    ('Arp Latch', 'B'),
    ('Chord', 'B'),
    ('Mute', 'B'),
    ('Track Mixer', 'B'),
    ('Automation', 'B'),
    ('Save', 'B'),
    ('Key Ranges', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('Sixteen Level', 'B'),
    ('', 'B'),
    ('Global Automation', 'B'),
    ('Assignable Control', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('Sounds', 'B'),
    ('Arrange', 'B'),
    ('', 'B'),
    ('Loop On', 'B'),
    ('', 'B'),
    ('Mic/Speaker', 'B'),
    ('Rec to Arrange', 'B'),
    ('', 'B'),
    ('Tracks', 'B'),
    ('Outputs', 'B'),
    ('Returns', 'B'),
    ('SubMixes', 'B'),
    ('Track -', 'B'),
    ('Track +', 'B'),
    ('Q-Links', 'B'),
    ('Track FX', 'B'),
    ('USB Select', 'B'),
    ('Pre/Post', 'B'),
    ('Favorites', 'B'),
    ('Matrix', 'B'),
    ('Stem', 'B'),
    ('Chop', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('Q-Link 17', 'Q'),
    ('', 'B'),
    ('', 'B'),
    ('', 'B'),
    ('4x4 XY Pads', 'B'),
]
NUM_CONTROLS = len(CONTROLS)  # 265 in MPC 3.11

# Default CC for each button control in a new project's scene (all on file channel 0).
DEFAULT_BUTTON_CC = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 9, 7: 12, 8: 13, 9: 14, 10: 15, 11: 16, 12: 17, 13: 18, 14: 19, 15: 20, 16: 35, 17: 33, 18: 32, 19: 34, 20: 22, 21: 23, 22: 24, 23: 25, 24: 26, 25: 27, 26: 28, 27: 29, 28: 30, 29: 31, 30: 21, 31: 36, 32: 37, 33: 39, 34: 38, 67: 40, 70: 41, 71: 42, 72: 43, 73: 44, 74: 45, 75: 46, 76: 47, 77: 48, 78: 49, 80: 50, 81: 51, 82: 52, 83: 53, 84: 54, 93: 55, 94: 56, 95: 57, 97: 70, 99: 86, 101: 77, 102: 78, 103: 76, 104: 71, 105: 72, 106: 73, 107: 74, 108: 75, 109: 84, 110: 61, 111: 63, 112: 62, 113: 82, 115: 66, 118: 67, 119: 68, 120: 87, 121: 80, 122: 79, 123: 85, 124: 88, 125: 105, 137: 59, 139: 60, 229: 89, 231: 90, 236: 91, 237: 92, 238: 93, 239: 94, 240: 95, 241: 96, 242: 97, 243: 98, 244: 99, 245: 100, 246: 101, 247: 102, 248: 103, 249: 104}

QLINK1, PAD1, XAXIS, YAXIS, TOUCHSTRIP, QLINK17 = 35, 51, 68, 69, 98, 260

LED_NAMES = ("Never", "MidiInput", "Local")
MIN_TOKENS = {"B": 5, "P": 6, "Q": 9, "XY": 5, "T": 9}
TYPE_WORD = {"B": "button", "P": "pad", "Q": "qlink", "XY": "xy", "T": "touchstrip"}

# Legacy XML control names resolve to the first control with that name.
NAME_TO_INDEX = {}
for _i, (_n, _t) in enumerate(CONTROLS):
    if _n:
        NAME_TO_INDEX.setdefault(_n, [])
        NAME_TO_INDEX[_n].append(_i)
# Order in which MPC's name table lists duplicates (first wins on XML load).
XML_NAME_RESOLUTION = {"Project": 9, "Program": 11, "Mute": 72, "TC": 93,
                       "Track Mixer": 84, "Strip": 109, "Sounds": 228}
# Names written by older MPC versions that current MPC no longer recognises.
OLD_NAMES = {"Prog Edit": "Track Edit", "Prog Mix": "Track Mix"}
OLD_NAMES.update({"QLink %d" % i: "Q-Link %d" % i for i in range(1, 17)})


def default_scene():
    """The scene a new MPC project starts with."""
    mapping = [[""] * NUM_CONTROLS for _ in range(NUM_BANKS)]
    value = [[0] * NUM_CONTROLS for _ in range(NUM_BANKS)]
    for b in range(NUM_BANKS):
        for idx, cc in DEFAULT_BUTTON_CC.items():
            mapping[b][idx] = "B,0,%d,Local,no" % cc
        mapping[b][TOUCHSTRIP] = "T,0,69,Local,0,yes,0,0,127"
        for p in range(16):
            mapping[b][PAD1 + p] = "P,9,%d,Local,yes,2" % (16 * b + p)
        for q in range(16):
            mapping[b][QLINK1 + q] = "Q,0,%d,Local,0,yes,%d,0,127" % (110 + q, q)
            value[b][QLINK1 + q] = 63
        mapping[b][QLINK17] = "Q,0,126,Local,0,yes,16,0,127"
        mapping[b][XAXIS] = "XY,0,11,0,127"
        mapping[b][YAXIS] = "XY,0,1,0,127"
    return mapping, value


# ---------------------------------------------------------------------------
# Spec -> scene

def resolve_control(ref):
    if isinstance(ref, int):
        if not 0 <= ref < NUM_CONTROLS:
            raise ValueError("control index %d out of range 0-%d" % (ref, NUM_CONTROLS - 1))
        return ref
    idxs = NAME_TO_INDEX.get(ref)
    if not idxs:
        raise ValueError("unknown control name %r" % ref)
    if len(idxs) > 1:
        raise ValueError("control name %r is ambiguous (indices %s); use the index" % (ref, idxs))
    return idxs[0]


def _int(entry, key, lo, hi, default=None):
    v = entry.get(key, default)
    if not isinstance(v, int) or isinstance(v, bool) or not lo <= v <= hi:
        raise ValueError("%r must be an integer %d-%d (got %r)" % (key, lo, hi, v))
    return v


def _yn(v):
    return "yes" if v else "no"


def mapping_from_spec(entry, idx):
    kind = CONTROLS[idx][1]
    if entry.get("unmap"):
        return ""
    led = {"never": "Never", "midi": "MidiInput", "midiinput": "MidiInput",
           "local": "Local"}.get(str(entry.get("led", "local")).lower())
    if led is None:
        raise ValueError("led must be never, midi or local")
    ch = _int(entry, "channel", 1, 16) - 1
    if kind == "B":
        return "B,%d,%d,%s,%s" % (ch, _int(entry, "cc", 0, 127), led, _yn(entry.get("toggle", False)))
    if kind == "P":
        at = {"off": 0, "channel": 1, "poly": 2}.get(str(entry.get("aftertouch", "poly")).lower())
        if at is None:
            raise ValueError("aftertouch must be off, channel or poly")
        return "P,%d,%d,%s,%s,%d" % (ch, _int(entry, "note", 0, 127), led,
                                     _yn(entry.get("velocity", True)), at)
    lo = _int(entry, "low", 0, 127, 0)
    hi = _int(entry, "high", lo, 127, 127)
    if kind == "XY":
        return "XY,%d,%d,%d,%d" % (ch, _int(entry, "cc", 0, 127), lo, hi)
    mode = {"absolute": 0, "relative": 1}.get(str(entry.get("mode", "absolute")).lower())
    if mode is None:
        raise ValueError("mode must be absolute or relative")
    tn = entry.get("touch_note")
    sense = tn is not None
    tn = _int(entry, "touch_note", 0, 127) if sense else 0
    return "%s,%d,%d,%s,%d,%s,%d,%d,%d" % (kind, ch, _int(entry, "cc", 0, 127), led, mode,
                                          _yn(sense), tn, lo, hi)


def build(spec):
    base = spec.get("base", "defaults")
    if base == "defaults":
        mapping, value = default_scene()
    elif base == "empty":
        mapping = [[""] * NUM_CONTROLS for _ in range(NUM_BANKS)]
        value = [[0] * NUM_CONTROLS for _ in range(NUM_BANKS)]
    else:
        raise ValueError("base must be 'defaults' or 'empty'")
    for n, entry in enumerate(spec.get("mappings", [])):
        try:
            idx = resolve_control(entry["control"])
            banks = entry.get("banks", "all")
            if banks == "all":
                banks = list(range(NUM_BANKS))
            banks = [BANK_LETTERS.index(b) if isinstance(b, str) else b for b in banks]
            if any(not isinstance(b, int) or not 0 <= b < NUM_BANKS for b in banks):
                raise ValueError("banks must be 'all' or a list of 0-7 / 'A'-'H'")
            if not CONTROLS[idx][0]:
                raise ValueError("control %d is a reserved slot" % idx)
            s = mapping_from_spec(entry, idx)
            for b in banks:
                mapping[b][idx] = s
        except (KeyError, ValueError) as e:
            raise SystemExit("spec mappings[%d]: %s" % (n, e))
    return {"mapping": mapping, "value": value}


def write_container(path, data, app_version, platform):
    header = "ACVS\n%s\n%s\njson\n%s\n" % (app_version, DATA_TYPE, platform)
    body = json.dumps({"data": data}, indent=4)
    with gzip.open(path, "wb") as f:
        f.write((header + body).encode("utf-8"))


# ---------------------------------------------------------------------------
# Reading

def read_raw(path):
    raw = open(path, "rb").read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return raw


def parse_mapping_string(s):
    """Mirror MPC's parser. Returns (fields dict, problems list)."""
    problems = []
    tok = s.split(",")
    kind = tok[0]
    if kind not in MIN_TOKENS:
        return None, ["unknown type prefix %r: MPC turns this into a button mapping" % kind]
    if len(tok) < MIN_TOKENS[kind]:
        return None, ["%s mapping needs %d fields, has %d: MPC turns this into a button mapping"
                      % (kind, MIN_TOKENS[kind], len(tok))]
    if len(tok) > MIN_TOKENS[kind]:
        problems.append("extra fields after field %d are ignored" % MIN_TOKENS[kind])

    def num(i, lo, hi, what, clamped=True):
        t = tok[i]
        if not re.fullmatch(r"-?\d+", t):
            problems.append("%s %r is not an integer (MPC reads it as %s)"
                            % (what, t, "a leading number" if re.match(r"\s*-?\d", t) else "0"))
            return 0
        v = int(t)
        if not lo <= v <= hi:
            problems.append("%s %d outside %d-%d (%s)" % (
                what, v, lo, hi, "MPC clamps it" if clamped else "MPC does not check it; "
                "the control will misbehave"))
        return v

    def flag(i, what):
        t = tok[i]
        if t.lower() not in ("yes", "no", "true", "false"):
            problems.append("%s %r is not yes/no (MPC reads it as no)" % (what, t))
        return t.lower() in ("yes", "true")

    def led(i):
        if tok[i] not in LED_NAMES:
            problems.append("LED mode %r is not Never/MidiInput/Local (MPC reads Never)" % tok[i])
        return tok[i]

    f = {"type": kind, "channel": num(1, 0, 15, "channel"), "data1": num(2, 0, 127, "CC/note")}
    if kind == "B":
        f.update(led=led(3), toggle=flag(4, "toggle"))
    elif kind == "P":
        f.update(led=led(3), velocity=flag(4, "velocity"), aftertouch=num(5, 0, 2, "aftertouch", False))
    elif kind == "XY":
        f.update(low=num(3, 0, 127, "low"), high=num(4, 0, 127, "high"))
    else:
        f.update(led=led(3), mode=num(4, 0, 1, "mode", False), touch=flag(5, "touch sense"),
                 touch_note=num(6, 0, 127, "touch note"), low=num(7, 0, 127, "low"),
                 high=num(8, 0, 127, "high"))
    if "low" in f and f["high"] < f["low"]:
        problems.append("high %d below low %d (MPC raises high to low)" % (f["high"], f["low"]))
    return f, problems


def check_json(text, path, errors, warnings):
    lines = text.split("\n", 5)
    if len(lines) < 6:
        errors.append("file is shorter than the five-line header")
        return None
    tag, version, dtype, enc, platform, body = lines
    if tag != "ACVS":
        errors.append("header line 1 is %r, must be 'ACVS'" % tag)
    if dtype != DATA_TYPE:
        errors.append("header line 3 is %r, must be %r (otherwise MPC tries the legacy XML reader)"
                      % (dtype, DATA_TYPE))
    if not re.fullmatch(r"\d+(\.\d+){1,3}", version):
        errors.append("header line 2 %r is not a version number" % version)
    for n, v in ((4, enc), (5, platform)):
        if not v or re.search(r"\s", v):
            errors.append("header line %d must be one non-empty word" % n)
    try:
        doc = json.loads(body)
    except ValueError as e:
        errors.append("JSON does not parse: %s" % e)
        return None
    data = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(data, dict):
        errors.append("root object has no 'data' object")
        return None
    for key in ("mapping", "value"):
        arr = data.get(key)
        if arr is None:
            warnings.append("'%s' missing: MPC records an error and leaves that part of the scene "
                            "unchanged" % key)
            continue
        if not isinstance(arr, list) or not all(isinstance(b, list) for b in arr):
            errors.append("'%s' must be an array of arrays" % key)
            continue
        if len(arr) != NUM_BANKS:
            warnings.append("'%s' has %d banks, expected %d (missing banks keep their current "
                            "mappings, extra banks are ignored)" % (key, len(arr), NUM_BANKS))
        for b, bank in enumerate(arr[:NUM_BANKS]):
            if len(bank) != NUM_CONTROLS:
                warnings.append("%s bank %d has %d entries, expected %d (missing controls keep "
                                "their current mappings, extra entries are ignored)"
                                % (key, b, len(bank), NUM_CONTROLS))
            for i, item in enumerate(bank[:NUM_CONTROLS]):
                where = "bank %s, control %d (%s)" % (BANK_LETTERS[b], i, CONTROLS[i][0] or "reserved")
                if key == "value":
                    if not isinstance(item, int) or isinstance(item, bool) or not 0 <= item <= 255:
                        errors.append("value at %s must be an integer 0-255" % where)
                    continue
                if not isinstance(item, str):
                    errors.append("mapping at %s must be a string" % where)
                    continue
                if item == "":
                    continue
                f, probs = parse_mapping_string(item)
                for p in probs:
                    (errors if f is None else warnings).append("%s: %s" % (where, p))
                if f and f["type"] != CONTROLS[i][1]:
                    errors.append("%s: %s mapping on a %s control" % (
                        where, TYPE_WORD[f["type"]], TYPE_WORD[CONTROLS[i][1]]))
    return data


XML_FIELDS = ("type", "midiChannel", "Data1", "LightLED", "QLinkMode", "QLinkTouchSense",
              "QLinkTouchNote", "QLinkLow", "QLinkHigh", "ButtonToggle", "PadVelocity",
              "PadAftertouch")
XML_TYPE = {0: "B", 1: "P", 2: "Q", 3: "XY", 4: "T"}


def check_xml(raw, errors, warnings):
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        errors.append("XML does not parse: %s" % e)
        return None
    if root.tag != "MPCVObject":
        errors.append("root element is <%s>, must be <MPCVObject>" % root.tag)
        return None
    mc = root.find("MidiController")
    if mc is None:
        warnings.append("no <MidiController> element: the file loads but changes nothing")
        return None
    out = []
    for bank in mc.findall("Bank"):
        num = bank.get("number", "0")
        if not re.fullmatch(r"\d+", num) or not 0 <= int(num) < NUM_BANKS:
            errors.append("<Bank number=%r>: must be 0-7 (MPC does not check this)" % num)
            continue
        b = int(num)
        for m in bank.findall("Mapping"):
            name = m.get("control")
            idx = None
            if name is not None and name in NAME_TO_INDEX:
                idx = XML_NAME_RESOLUTION.get(name, NAME_TO_INDEX[name][0])
                if len(NAME_TO_INDEX[name]) > 1:
                    warnings.append("bank %d: name %r is shared by controls %s; MPC loads it into %d"
                                    % (b, name, NAME_TO_INDEX[name], idx))
            elif m.get("number") is not None and re.fullmatch(r"\d+", m.get("number")) \
                    and int(m.get("number")) < NUM_CONTROLS:
                idx = int(m.get("number"))
                if name is not None:
                    warnings.append("bank %d: unknown name %r, using legacy number=%d"
                                    % (b, name, idx))
            else:
                hint = (" (older name; current MPC calls it %r)" % OLD_NAMES[name]) \
                    if name in OLD_NAMES else ""
                warnings.append("bank %d: control %r not recognised%s: MPC skips this mapping"
                                % (b, name if name is not None else m.get("number"), hint))
                continue
            vals = {}
            for field in XML_FIELDS:
                el = m.find(field)
                if el is None:
                    errors.append("bank %d, control %d: <%s> missing (MPC leaves it undefined)"
                                  % (b, idx, field))
                    continue
                vals[field] = (el.text or "").strip()
            for field in ("QLinkTouchSense", "ButtonToggle", "PadVelocity"):
                v = vals.get(field)
                if v is not None and v.lower() not in ("true", "false", "yes", "no"):
                    warnings.append("bank %d, control %d: <%s>%s</%s> reads as false"
                                    % (b, idx, field, v, field))
            for field in ("type", "midiChannel", "Data1", "LightLED", "QLinkMode",
                          "QLinkTouchNote", "QLinkLow", "QLinkHigh", "PadAftertouch"):
                v = vals.get(field)
                if v is not None and not re.fullmatch(r"-?\d+", v):
                    errors.append("bank %d, control %d: <%s> %r is not an integer" % (b, idx, field, v))
            t = vals.get("type")
            if t and re.fullmatch(r"\d+", t):
                if int(t) not in XML_TYPE:
                    errors.append("bank %d, control %d: type %s not 0-4" % (b, idx, t))
                elif XML_TYPE[int(t)] != CONTROLS[idx][1]:
                    errors.append("bank %d, control %d: %s mapping on a %s control" % (
                        b, idx, TYPE_WORD[XML_TYPE[int(t)]], TYPE_WORD[CONTROLS[idx][1]]))
            out.append((b, idx, vals))
    return out


def check(path, strict=False):
    errors, warnings = [], []
    raw = read_raw(path)
    kind = None
    if raw.startswith(b"ACVS\n"):
        kind = "current (ACVS container, JSON)"
        check_json(raw.decode("utf-8", "replace"), path, errors, warnings)
    elif raw.lstrip(b"\xef\xbb\xbf \t\r\n").startswith(b"<"):
        kind = "legacy XML"
        check_xml(raw, errors, warnings)
    else:
        errors.append("neither an ACVS container nor XML")
    print("%s: %s" % (path, kind or "unknown"))
    for w in warnings[:200]:
        print("  warning: " + w)
    if len(warnings) > 200:
        print("  ... %d more warnings" % (len(warnings) - 200))
    for e in errors[:200]:
        print("  ERROR: " + e)
    strict_fail = strict and warnings and not errors
    print("  %s (%d errors, %d warnings)%s" % ("FAIL" if errors or strict_fail else "OK", len(errors),
                                             len(warnings),
                                             " - --strict: warnings count as errors" if strict_fail else ""))
    return not errors and not strict_fail


def dump(path, show_all):
    raw = read_raw(path)
    if raw.startswith(b"ACVS\n"):
        data = json.loads(raw.decode("utf-8").split("\n", 5)[5])["data"]
        base = default_scene()[0]
        for b, bank in enumerate(data.get("mapping", [])):
            for i, s in enumerate(bank):
                default = base[b][i] if b < len(base) and i < NUM_CONTROLS else None
                if (s and (show_all or s != default)) or (not s and default):
                    name = CONTROLS[i][0] if i < NUM_CONTROLS else "?"
                    print("bank %s  %3d %-16s %s" % (BANK_LETTERS[b], i, name, s or "(unmapped)"))
        if not show_all:
            print("(only mappings that differ from a new project's defaults; --all for every one)")
    else:
        errors, warnings = [], []
        for b, idx, vals in check_xml(raw, errors, warnings) or []:
            print("bank %s  %3d %-16s %s" % (BANK_LETTERS[b], idx, CONTROLS[idx][0],
                                             " ".join("%s=%s" % kv for kv in vals.items())))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("spec")
    b.add_argument("out")
    b.add_argument("--app-version", default="3.7.0.51")
    b.add_argument("--platform", default="OSX", choices=["OSX", "Windows", "Linux"])
    b.add_argument("--strict", action="store_true", help="treat warnings from the check as errors")
    c = sub.add_parser("check")
    c.add_argument("files", nargs="+")
    c.add_argument("--strict", action="store_true",
                   help="treat warnings as errors (exit 1 if any file has a warning)")
    d = sub.add_parser("dump")
    d.add_argument("file")
    d.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.cmd == "build":
        spec = json.load(open(a.spec, encoding="utf-8"))
        write_container(a.out, build(spec), a.app_version, a.platform)
        print("wrote " + a.out)
        return 0 if check(a.out, a.strict) else 1
    if a.cmd == "check":
        return 0 if all([check(f, a.strict) for f in a.files]) else 1
    dump(a.file, a.all)
    return 0


if __name__ == "__main__":
    sys.exit(main())
