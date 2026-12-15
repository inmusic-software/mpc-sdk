#!/usr/bin/env python3
"""Print every MPC-relevant chunk of a WAV file, and what MPC will make of it.

Usage:
    python3 dump_mpc_wav.py FILE.wav [FILE.wav ...]
    python3 dump_mpc_wav.py --summary FILE.wav      # only the "MPC view" and warnings
    python3 dump_mpc_wav.py --json FILE.wav         # machine-readable MPC view
    python3 dump_mpc_wav.py --strict FILE.wav       # exit 1 on any warning, too

For each file it prints:
  1. every RIFF chunk (id, offset, size) and, for chunks MPC reads, the decoded fields;
     for well-known chunks MPC ignores (acid, inst, cue , LIST, bext, iXML, ...) a short decode
     so you can see what will NOT reach MPC;
  2. warnings where MPC's parser would behave differently from a generic RIFF reader;
  3. the "MPC view": the root note, tune, tempo, key, default region/loop and slices MPC
     derives from the file, following the chunk-precedence rules in ../docs/.

Python 3.8+, standard library only. Exit status is 1 if any file is one MPC would refuse to load,
or, with --strict, if any file has a warning.
See ../docs/overview.md for the rules this script implements.
"""

import argparse
import json
import struct
import sys

AKAI_SMPL_MANUFACTURER = 0x01000047
AKAI_MIDI_ID = 0x47
AKAI_SMPL_PRODUCT = 0x5E

LOOP_MODES = {0: "Off", 1: "Forwards", 2: "Ping-Pong", 3: "Reverse"}
XFADE_TYPES = {0: "Equal power", 1: "Linear"}
SMPL_LOOP_TYPE_TO_MODE = {0: 1, 1: 2, 2: 3}  # smpl loop type -> MPC loop mode

# Strings MPC accepts in the 'atem' key object (exact, case-sensitive)
KEY_NOTES = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]
KEY_SCALES = ["Chromatic", "Major", "Natural Minor", "Harmonic Minor", "Pentatonic Major",
              "Pentatonic Minor", "Dorian", "Phrygian", "Lydian", "Mixolydian", "Aeolian", "Locrian"]
# Legacy (version 0) integer scale index -> name
LEGACY_SCALES = ["Major", "Natural Minor", "Pentatonic Major", "Pentatonic Minor", "Blues",
                 "Flamenco", "Persian", "Major Bebop", "Whole Tone", "Chromatic", "Dorian",
                 "Phrygian", "Lydian", "Mixolydian", "Aeolian", "Locrian"]

MPC_READS = {"fmt ", "fact", "data", "smpl", "atem", "slic", "phrs", "chsh", "meta"}

TEMPO_MIN, TEMPO_MAX = 20.0, 999.0
MAX_SLICES = 128


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def new_slice(start=0, loop_start=0, end=0, mode=0, pulse=0):
    return {"Start": start, "End": end, "LoopStart": loop_start, "LoopMode": mode,
            "PulsePosition": pulse, "LoopCrossfadeLength": 0, "LoopCrossfadeType": 0,
            "TailLength": 0.0, "TailLoopPosition": 0.5, "NumLoopRepeats": 0}


def clamp_tempo(t):
    return min(max(t, TEMPO_MIN), TEMPO_MAX)


class Dump:
    def __init__(self, path, out):
        self.path = path
        self.out = out
        self.warnings = []
        self.fatal = []
        self.data = open(path, "rb").read()
        # MPC view state, initialised as MPC does
        self.view = {"rootNote": 60, "tune": 0.0, "tempo": 0.0, "key": None,
                     "patchedPhrase": False, "numBars": 2,
                     "defaultSlice": new_slice(), "slices": []}
        self.fmt = None
        self.data_size = None
        self.atem_read = False

    def p(self, *a):
        if self.out:
            print(*a)

    def warn(self, msg):
        self.warnings.append(msg)

    # ------------------------------------------------------------------ chunk decoders
    def do_fmt(self, d):
        if len(d) < 16:
            self.fatal.append("'fmt ' chunk shorter than 16 bytes")
            return
        tag, ch, sr, abps, align, bits = struct.unpack_from("<HHIIHH", d, 0)
        self.fmt = (tag, ch, sr, bits)
        names = {1: "PCM", 3: "IEEE float", 0xFFFE: "WAVE_FORMAT_EXTENSIBLE"}
        self.p(f"    format tag 0x{tag:04X} ({names.get(tag, 'unsupported')}), {ch} ch, {sr} Hz, "
               f"{bits} bits, blockAlign {align}, avgBytesPerSec {abps}")
        sub = None
        if tag == 0xFFFE and len(d) >= 40:
            cb, valid, mask = struct.unpack_from("<HHI", d, 16)
            guid = d[24:40]
            sub = struct.unpack_from("<H", guid, 0)[0]
            self.p(f"    extensible: cbSize {cb}, validBits {valid}, channelMask 0x{mask:X}, "
                   f"subformat 0x{sub:04X} ({names.get(sub, '?')})")
        ok = 1 <= ch <= 2 and sr != 0 and (
            (tag in (1, 0xFFFE) and bits in (8, 16, 24, 32)) or (tag == 3 and bits in (32, 64)))
        if not ok:
            self.fatal.append(f"MPC rejects this format (tag 0x{tag:04X}, {ch} ch, {bits} bits, "
                              f"{sr} Hz): it supports 1-2 channels, PCM 8/16/24/32, float 32/64, "
                              "extensible 8/16/24/32")
        if tag == 0xFFFE and bits == 32 and sub == 3:
            self.warn("WAVE_FORMAT_EXTENSIBLE with float subformat at 32 bits: MPC ignores the "
                      "subformat and decodes the data as 32-bit integer PCM (noise). Write format tag 3.")
        if tag == 0xFFFE and sub not in (None, 1, 3):
            self.warn(f"extensible subformat 0x{sub:04X} is not PCM/float; MPC does not check it")

    def do_smpl(self, d):
        if len(d) < 36:
            self.warn("'smpl' shorter than 36 bytes: MPC reads 36 bytes regardless and desynchronises")
            d = d + bytes(36 - len(d))
        (manuf, prod, period, unity, pfrac, sfmt, soff, nloops, sdata) = struct.unpack_from(
            "<iiiIiIiii", d, 0)
        self.p(f"    manufacturer 0x{manuf & 0xFFFFFFFF:08X}, product 0x{prod & 0xFFFFFFFF:X}, "
               f"samplePeriod {period} ns, unityNote {unity}, pitchFraction 0x{pfrac & 0xFFFFFFFF:08X}")
        self.p(f"    smpteFormat {sfmt}, smpteOffset {soff}, numLoops {nloops}, samplerData {sdata}")
        v = self.view
        v["rootNote"] = unity
        remaining = max(len(d) - 36, 0)
        pos = 36
        loop_enable = nloops > 0
        loop = (0, 0, 0, 0, 0, 0)
        for i in range(max(nloops, 0)):
            if pos + 24 > len(d):
                break
            lp = struct.unpack_from("<iiiiii", d, pos)
            self.p(f"    loop[{i}]: cueId {lp[0]}, type {lp[1]}, start {lp[2]}, end {lp[3]}, "
                   f"fraction {lp[4]}, playCount {lp[5]}" + ("" if i == 0 else "   (ignored by MPC)"))
            if i == 0:
                loop = lp
            pos += 24
        if remaining >= 24 and loop_enable:
            ds = new_slice(0, loop[2], loop[3])
            ds["NumLoopRepeats"] = loop[5]
            v["defaultSlice"] = ds
            remaining -= 24
            mpc_pos = 60
        else:
            mpc_pos = 36
        if nloops > 1 and manuf in (AKAI_SMPL_MANUFACTURER, AKAI_MIDI_ID):
            self.warn("smpl has more than one loop and an Akai manufacturer id: MPC reads the 2nd "
                      "loop record as the Akai extension")
        if manuf in (AKAI_SMPL_MANUFACTURER, AKAI_MIDI_ID) and remaining >= 18:
            ext = d[mpc_pos:mpc_pos + min(remaining, 34)]
            ext = ext + bytes(34 - len(ext))
            (ver, stype, orig, semi, fine, ltune, ltype, split, pfl, pfh, ptl, pth, tempo,
             xlen, xcurve, tlen, tpos) = struct.unpack("<BBBbbbHHHHHHhIHff", ext)
            start = (pfh << 16) + pfl
            end = (pth << 16) + ptl
            self.p(f"    Akai extension ({min(remaining, 34)} bytes): version {ver}, sampleType {stype}, "
                   f"origPitch {orig}, semiTune {semi}, fineTune {fine}, loopTune {ltune}")
            self.p(f"      loopType {ltype}, splitN {split}, playFrom {start}, playTo {end}, "
                   f"tempo {tempo} (ignored)")
            if ver >= 2:
                self.p(f"      loopCrossfadeLength {xlen if xlen != 0xFFFFFFFF else -1}, "
                       f"loopCrossfadeCurve {xcurve} ({XFADE_TYPES.get(xcurve, '?')})")
            if ver >= 3:
                self.p(f"      tailLength {tlen}, tailPosition {tpos}")
            if 1 <= ver <= 9:
                ds = dict(v["defaultSlice"])
                ds["Start"] = start
                if ds["LoopStart"] < start:
                    ds["LoopStart"] = start
                if nloops == 0:
                    ds["End"] = end
                    if end < ds["LoopStart"]:
                        ds["LoopStart"] = end
                loop_enable = ltype >= 2
                if ver >= 2:
                    # MPC constrains the (unsigned) length to [0, min(End-LoopStart, LoopStart)-1]
                    mx = min(ds["End"] - ds["LoopStart"], ds["LoopStart"]) - 1
                    ds["LoopCrossfadeLength"] = 0 if xlen < 0 else (mx if xlen > mx else xlen)
                    ds["LoopCrossfadeType"] = xcurve
                if ver >= 3:
                    ds["TailLength"] = tlen
                    ds["TailLoopPosition"] = tpos
                v["defaultSlice"] = ds
                v["tune"] = semi + fine / 100.0
                v["rootNote"] = orig
            else:
                self.warn(f"Akai extension version {ver} is outside 1..9: MPC ignores the extension")
        elif manuf in (AKAI_SMPL_MANUFACTURER, AKAI_MIDI_ID):
            self.p(f"    (no Akai extension: {remaining} bytes left, MPC needs >= 18)")
        mode = 0
        if loop_enable:
            mode = SMPL_LOOP_TYPE_TO_MODE.get(loop[1], 0)
        v["defaultSlice"]["LoopMode"] = mode
        if manuf not in (AKAI_SMPL_MANUFACTURER, AKAI_MIDI_ID) and nloops > 0:
            self.p("    (non-Akai smpl: MPC takes root note and first loop only; loop end becomes "
                   "the sample end)")

    def do_atem(self, d, size):
        text = d.split(b"\0", 1)[0].decode("utf-8", "replace")
        self.p("    JSON:")
        for line in text.splitlines():
            self.p("      " + line)
        try:
            obj = json.loads(text, object_pairs_hook=list)
        except ValueError as e:
            self.warn(f"'atem' JSON does not parse ({e}); MPC ignores the chunk")
            return
        if not isinstance(obj, list):
            self.warn("'atem' JSON is not an object; MPC ignores the chunk")
            return
        names = [k for k, _ in obj]
        version, idx = 0, 0
        if "version" in names:
            idx = names.index("version")
            version = obj[idx][1]
            idx += 1
        v = self.view
        if idx < len(obj):
            sl = dict(obj[idx][1]) if isinstance(obj[idx][1], list) else None
            if sl is None:
                self.warn("'atem' slices value is not an object")
            else:
                for f in ("defaultSlice", "numBars", "Num slices"):
                    if f not in sl:
                        self.warn(f"'atem' slices object lacks '{f}': MPC leaves it undefined")
                ds = new_slice()
                if "defaultSlice" in sl:
                    ds.update(self.atem_slice(dict(sl["defaultSlice"]), "defaultSlice"))
                n = sl.get("Num slices", 0)
                slices = []
                for i in range(n):
                    key = f"Slice {i}"
                    if key not in sl:
                        self.warn(f"'atem' lacks '{key}'")
                        continue
                    s = new_slice()
                    s.update(self.atem_slice(dict(sl[key]), key))
                    if len(slices) < MAX_SLICES:
                        slices.append(s)
                v["defaultSlice"] = ds
                v["slices"] = slices
                v["numBars"] = sl.get("numBars", v["numBars"])
        if idx + 1 < len(obj):
            kobj = obj[idx + 1][1]
            k = dict(kobj) if isinstance(kobj, list) else {}
            if version == 0 and "value0" in k:
                k = dict(k["value0"])
            if "version" in k:
                note, scale = k.get("note"), k.get("scale")
                if note not in KEY_NOTES:
                    self.warn(f"key note {note!r} is not one of {KEY_NOTES}: MPC uses 'A'")
                    note = "A"
                if scale not in KEY_SCALES:
                    self.warn(f"key scale {scale!r} is not one of {KEY_SCALES}: MPC uses 'Chromatic'")
                    scale = "Chromatic"
                v["key"] = f"{note} {scale}"
            elif "note" in k and "scale" in k:
                try:
                    note = KEY_NOTES[int(k["note"])]
                    scale = LEGACY_SCALES[int(k["scale"])]
                    v["key"] = f"{note} {scale} (legacy integer form)"
                except (ValueError, IndexError, TypeError):
                    self.warn("legacy key indices out of range")
        self.atem_read = True

    def atem_slice(self, s, name):
        out = {}
        for f in ("Start", "End", "LoopStart", "LoopMode", "PulsePosition"):
            if f not in s:
                self.warn(f"atem {name}: required field '{f}' missing (value unspecified in MPC)")
            elif not isinstance(s[f], int):
                self.warn(f"atem {name}: '{f}' must be a JSON integer (no decimal point)")
            else:
                out[f] = s[f]
        for f in ("LoopCrossfadeLength", "LoopCrossfadeType", "TailLength", "TailLoopPosition"):
            if f in s:
                out[f] = s[f]
            else:
                self.warn(f"atem {name}: '{f}' missing (MPC has no default for it, so the value is "
                          "unspecified; always write it)")
        out["NumLoopRepeats"] = s.get("NumLoopRepeats", 0)  # defaults to 0 when absent
        return out

    def do_slic(self, d):
        if len(d) < 6:
            self.warn("'slic' shorter than 6 bytes")
            return
        ver, n = struct.unpack_from("<HI", d, 0)
        self.p(f"    version {ver}, numSlices {n}")
        if len(d) != 6 + 14 * n:
            self.warn(f"'slic' size {len(d)} != 6 + 14 * numSlices ({6 + 14 * n}): MPC reads "
                      "6 + 14*n bytes and ignores the chunk size")
        slices = []
        for i in range(n):
            if 6 + 14 * (i + 1) > len(d):
                break
            st, en, ls, lm = struct.unpack_from("<IIIH", d, 6 + 14 * i)
            self.p(f"    slice {i}: start {st}, end {en}, loopStart {ls}, loopMode {lm} "
                   f"({LOOP_MODES.get(lm, '?')})")
            if len(slices) < MAX_SLICES:
                slices.append(new_slice(st, ls, en, lm))
        if self.atem_read:
            self.p("    (ignored by MPC: an 'atem' chunk was already read)")
        else:
            self.view["slices"] = slices

    def do_phrs(self, d):
        if len(d) < 10:
            self.warn("'phrs' shorter than 10 bytes")
            return
        ver, bars, n, tempo = struct.unpack_from("<HHHI", d, 0)
        self.p(f"    version {ver}, numBars {bars}, numSlices {n}, tempo {tempo} (= {tempo / 100:g} BPM)")
        pulses = [u32(d, 10 + 4 * i) for i in range(n) if 10 + 4 * (i + 1) <= len(d)]
        self.p(f"    slice pulse positions (960 PPQN): {pulses}")
        if n != len(self.view["slices"]):
            self.fatal.append(f"'phrs' numSlices {n} != {len(self.view['slices'])} slices read so far: "
                              "MPC refuses to load the file ('phrs' must follow 'slic'/'atem')")
            return
        self.view["tempo"] = clamp_tempo(tempo / 100.0)
        self.view["numBars"] = bars
        for i, pp in enumerate(pulses):
            self.view["slices"][i]["PulsePosition"] = pp
        self.view["patchedPhrase"] = True

    def do_chsh(self, d):
        if len(d) < 12:
            self.warn("'chsh' shorter than 12 bytes")
            return
        ver, n, tempo = struct.unpack_from("<III", d, 0)
        self.p(f"    version {ver}, numBeats {n}, tempo {tempo}{' (none)' if tempo == 999 else ' BPM'}")
        beats = [struct.unpack_from("<II", d, 12 + 8 * i) for i in range(n + 1) if 12 + 8 * (i + 1) <= len(d)]
        for i, (bc, sp) in enumerate(beats):
            self.p(f"    beat {i}: beatClock {bc} (96 PPQN), samplePosition {sp}"
                   + ("   <- end of phrase" if i == n else ""))
        if tempo != 999:
            self.view["tempo"] = clamp_tempo(float(tempo))
        slices = []
        prev = None
        for bc, sp in beats[:n]:
            if bc == prev and slices:
                slices[-1]["Start"] = sp
                continue
            prev = bc
            if len(slices) < MAX_SLICES:
                slices.append(new_slice(sp, sp, 0, 0, bc * 10))
        if len(beats) == n + 1:
            bc, sp = beats[n]
            self.view["defaultSlice"]["End"] = max(sp, self.view["defaultSlice"]["Start"])
            self.view["numBars"] = (bc * 10) // (960 * 4)
            for i, s in enumerate(slices):
                s["End"] = slices[i + 1]["Start"] - 1 if i + 1 < len(slices) else sp
        self.view["slices"] = slices
        self.view["patchedPhrase"] = True

    def do_meta(self, d):
        t = u32(d, 0) if len(d) >= 4 else 0
        self.p(f"    tempo {t} (= {t / 1000:g} BPM)")
        if t == 0:
            self.warn("'meta' tempo 0 is read as 20 BPM (MPC clamps to 20..999). Omit the chunk instead.")
        self.view["tempo"] = clamp_tempo(t / 1000.0)

    # --- chunks MPC ignores: decoded only so you can see what MPC will not use
    def do_ignored(self, cid, d):
        if cid == "acid" and len(d) >= 24:
            flags, root, _, _, beats, meter_d, meter_n, tempo = struct.unpack_from("<IHHfIHHf", d, 0)
            self.p(f"    ACID: flags 0x{flags:X}, rootNote {root}, beats {beats}, meter {meter_n}/{meter_d}, "
                   f"tempo {tempo:g}")
        elif cid == "inst" and len(d) >= 7:
            un, ft, gain, ln, hn, lv, hv = struct.unpack_from("<BbbBBBB", d, 0)
            self.p(f"    inst: unshiftedNote {un}, fineTune {ft}, gain {gain}, notes {ln}-{hn}, vel {lv}-{hv}")
        elif cid == "cue " and len(d) >= 4:
            n = u32(d, 0)
            for i in range(n):
                if 4 + 24 * (i + 1) <= len(d):
                    cid_, pos, fcc, cs, bs, so = struct.unpack_from("<II4sIII", d, 4 + 24 * i)
                    self.p(f"    cue {cid_}: position {pos}, sampleOffset {so}")
        elif cid == "LIST" and len(d) >= 4:
            self.p(f"    list type {d[:4].decode('latin1')!r}")
            o = 4
            while o + 8 <= len(d):
                sid, ssz = d[o:o + 4].decode("latin1"), u32(d, o + 4)
                body = d[o + 8:o + 8 + ssz]
                if sid in ("labl", "note"):
                    text = body[4:].split(b"\0")[0].decode("latin1")
                    self.p(f"      {sid}: cue {u32(body, 0)} {text!r}")
                elif sid == "ltxt":
                    self.p(f"      ltxt: cue {u32(body, 0)} length {u32(body, 4)}")
                else:
                    text = body.split(b"\0")[0][:60].decode("latin1", "replace")
                    self.p(f"      {sid}: {text!r}")
                o += 8 + ssz + (ssz & 1)
        elif cid == "bext" and len(d) >= 256:
            text = d[:256].split(b"\0")[0][:60].decode("latin1", "replace")
            self.p(f"    description {text!r}")
        elif cid == "iXML":
            self.p(f"    {d[:80].decode('utf-8', 'replace')!r}...")
        elif cid == "AKF1":
            self.p(f"    {d[:32].hex()}")

    # ------------------------------------------------------------------ main walk
    def run(self):
        b = self.data
        self.p(f"== {self.path} ({len(b)} bytes)")
        if len(b) < 12 or b[:4] != b"RIFF":
            self.fatal.append(f"not a RIFF file (starts {b[:4]!r}); MPC supports neither RIFX nor RF64/BW64")
            return self.finish()
        riff_size = u32(b, 4)
        self.p(f"RIFF size {riff_size} (file - 8 = {len(b) - 8}), form type {b[8:12]!r}")
        if riff_size == 0:
            self.fatal.append("RIFF size is 0: MPC refuses the file")
        if riff_size != len(b) - 8:
            self.p("  note: RIFF size does not match the file length (MPC ignores it except for 0; "
                   "files written by MPC understate it)")
        if b[8:12] != b"WAVE":
            self.warn("form type is not WAVE (MPC does not check it)")
        pos = 12
        desync = False
        while pos + 8 <= len(b):
            cid = b[pos:pos + 4].decode("latin1")
            size = u32(b, pos + 4)
            d = b[pos + 8:pos + 8 + size]
            tag = "MPC reads" if cid in MPC_READS else "ignored by MPC"
            self.p(f"[{cid}] offset {pos}, size {size}{' (odd, +1 pad)' if size & 1 else ''}  - {tag}")
            if len(d) < size:
                self.warn(f"chunk '{cid}' runs past end of file")
            if desync and cid in MPC_READS:
                self.warn(f"'{cid}' at offset {pos} is not seen by MPC: its parser lost "
                          "alignment earlier (see the previous warning)")
                pos += 8 + size + (size & 1)
                continue
            if cid == "fmt ":
                self.do_fmt(d)
            elif cid == "fact" and len(d) >= 4:
                self.p(f"    sampleLength {u32(d, 0)}")
            elif cid == "data":
                self.data_size = size
            elif cid == "smpl":
                self.do_smpl(d)
            elif cid == "atem":
                self.do_atem(d, size)
            elif cid == "slic":
                self.do_slic(d)
            elif cid == "phrs":
                self.do_phrs(d)
            elif cid == "chsh":
                self.do_chsh(d)
            elif cid == "meta":
                self.do_meta(d)
            else:
                self.do_ignored(cid, d)
            if cid in MPC_READS and size & 1 and pos + 8 + size + 1 < len(b) - 7:
                self.warn(f"'{cid}' has an odd size and is not the last chunk: MPC does not skip "
                          "the pad byte after it, so it misreads every following chunk")
                desync = True
            pos += 8 + size + (size & 1)
        if self.fmt is None:
            self.fatal.append("no 'fmt ' chunk")
        if not self.data_size:
            self.fatal.append("no 'data' chunk, or it is empty: MPC refuses the file")
        return self.finish()

    def frames(self):
        if not self.fmt or not self.data_size:
            return 0
        tag, ch, sr, bits = self.fmt
        bpf = ch * ((bits + 7) // 8)
        return self.data_size // bpf if bpf else 0

    def finish(self):
        v = self.view
        n = self.frames()
        if v["defaultSlice"] == new_slice() and n:
            v["defaultSlice"] = new_slice(0, 0, n - 1)  # MPC's repair step
        v["frames"] = n
        v["loadable"] = not self.fatal
        v["warnings"] = self.warnings
        v["errors"] = self.fatal
        return v


def print_view(v):
    print("MPC view:")
    if not v["loadable"]:
        for e in v["errors"]:
            print(f"  ERROR: {e}")
        print("  -> MPC will not load this file")
    print(f"  frames {v['frames']}, root note {v['rootNote']}, tune {v['tune']:+g} semitones, "
          f"tempo {v['tempo']:g}" + (" (none)" if v["tempo"] == 0 else " BPM"))
    print(f"  key {v['key'] or '(none)'}, patched phrase {v['patchedPhrase']}, bars {v['numBars']}")
    ds = v["defaultSlice"]
    print(f"  sample region: start {ds['Start']}, end {ds['End']}, loop start {ds['LoopStart']}, "
          f"loop {LOOP_MODES.get(ds['LoopMode'], ds['LoopMode'])}, crossfade {ds['LoopCrossfadeLength']} "
          f"({XFADE_TYPES.get(ds['LoopCrossfadeType'], '?')}), tail {ds['TailLength']}/{ds['TailLoopPosition']}, "
          f"loop repeats {ds['NumLoopRepeats']}")
    for i, s in enumerate(v["slices"]):
        print(f"  slice {i}: start {s['Start']}, end {s['End']}, loop start {s['LoopStart']}, "
              f"loop {LOOP_MODES.get(s['LoopMode'], s['LoopMode'])}, pulse {s['PulsePosition']}")
    for w in v["warnings"]:
        print(f"  WARNING: {w}")


def main(argv):
    parser = argparse.ArgumentParser(
        prog="dump_mpc_wav.py",
        description=__doc__.split("\n\n", 1)[0],
        epilog=__doc__.split("\n\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", metavar="FILE.wav")
    parser.add_argument("--summary", action="store_true",
                        help='print only the "MPC view" and warnings')
    parser.add_argument("--json", action="store_true", help="print the MPC view as JSON")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as errors (exit 1 if any file has a warning)")
    args = parser.parse_args(argv)
    summary, as_json, files = args.summary, args.json, args.files
    status = 0
    for f in files:
        v = Dump(f, out=not (summary or as_json)).run()
        if as_json:
            print(json.dumps({"file": f, **v}, indent=2))
        else:
            if summary:
                print(f"== {f}")
            print_view(v)
            print()
        if not v["loadable"]:
            status = 1
        elif args.strict and v["warnings"]:
            if not as_json:
                print(f"FAILED (--strict): {f} has {len(v['warnings'])} warning(s)")
                print()
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
