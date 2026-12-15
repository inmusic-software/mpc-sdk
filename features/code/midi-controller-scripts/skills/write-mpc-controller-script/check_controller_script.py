#!/usr/bin/env python3
"""Static checks for an MPC controller script (.ini + .lua pair).

Usage: check_controller_script.py [--strict] path/to/device.ini

Mirrors the rules MPC applies when it scans a .ini file (see docs/ini-file-reference.md) and adds
some lint checks on the Lua script. It cannot run the script. Exit status is 1 if any ERROR is
reported, or with --strict if any WARNING is reported.

Uses `luac -p` for a Lua syntax check when a `luac` is on the PATH, and says whether the check
ran or was skipped.

Member names used after `mpc.` and after `<script name>.mappings` / `.midiOut` / `.timer` /
`.clipMatrixAperture` are compared with the names in ../../docs/api-reference.md, which is read
at run time. An unknown name is a WARNING (the reference describes one MPC release, so a name
may exist in another). Members of objects the reference lists only in outline (mpc.samples, mpc.exporter,
mpc.filesystem, mpc.engine, mpc.tui) are not checked. Argument counts and types are not checked.
"""

import argparse
import difflib
import re
import shutil
import subprocess
import sys
from pathlib import Path

INTERFACE_MAJOR, INTERFACE_MINOR = 1, 0  # scripting interface version in MPC 3.11
MAX_PORTS = 8
CALLBACKS = ["OnLoad", "OnUnload", "HandleMIDINoteOn", "HandleMIDINoteOff", "HandleMIDICC",
             "HandleMIDISysex", "HandleTimer"]
RESERVED_NAMES = {"mpc", "console", "JSON", "string", "table", "math", "package", "debug",
                  "GetScript", "default_error_handler", "_G"}
LUA_KEYWORDS = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "goto",
                "if", "in", "local", "nil", "not", "or", "repeat", "return", "then", "true",
                "until", "while"}

errors, warnings, notes = [], [], []
API_REFERENCE = Path(__file__).resolve().parent.parent.parent / "docs" / "api-reference.md"
DEVICE_CHILDREN = ("mappings", "midiOut", "timer", "clipMatrixAperture", "ResetControls")
GENERIC_MEMBERS = {"Help", "value"}


def error(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def parse_ini(path):
    """Parse the way MPC does: returns a list of (section, key, value)."""
    out, section = [], ""
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        error("file starts with a UTF-8 byte-order mark; the first line will not be recognised")
    for lineno, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
        line = line.strip()
        if not line or line[0] in "#;":
            continue
        if line.startswith("[") and "]" in line:
            section = line[1:line.index("]")]
        elif line.find("=") > 0:
            key, value = line.split("=", 1)
            out.append((section, key.strip(), value.strip(), lineno))
        else:
            warn(f"line {lineno}: not a comment, section or key=value; MPC ignores it: {line!r}")
    return out


def check_ini(ini_path):
    entries = parse_ini(ini_path)
    info = [(k, v, n) for (s, k, v, n) in entries if s == "info"]
    if not info:
        error("no [info] section (section names are case-sensitive)")
    known = {"device", "manufacturer", "input", "output", "script", "scriptVersion", "checksum"}
    for k, v, n in info:
        if k not in known:
            warn(f"line {n}: unknown key {k!r} in [info] is ignored (keys are case-sensitive)")
        if ";" in v or "#" in v:
            warn(f"line {n}: value contains ';' or '#'; end-of-line comments are not supported")

    def last(key):
        vals = [v for k, v, _ in info if k == key]
        return vals[-1] if vals else None

    if not last("device"):
        error("'device' is missing or empty; MPC ignores the whole file")
    if last("manufacturer") is None:
        warn("'manufacturer' is not set")

    for key in ("input", "output"):
        ports = [(v, n) for k, v, n in info if k == key]
        if not ports:
            warn(f"no '{key}' lines")
        if len(ports) > MAX_PORTS:
            error(f"{len(ports)} '{key}' lines; at most {MAX_PORTS} are supported")
        for v, n in ports:
            names = v.split(",")
            for name in names:
                if name == "":
                    error(f"line {n}: empty port name in {key!r} list")
                elif name != name.strip():
                    error(f"line {n}: port name {name!r} has a space next to a comma; "
                          "MPC does not trim it, so it will never match")

    if last("checksum") is not None:
        warn("'checksum' is set; omit it from your own scripts")

    script = last("script")
    if not script:
        warn("no 'script' key: MPC treats this as a script-less mapping file")
        return None
    lua_path = ini_path.parent / script
    if not lua_path.is_file():
        error(f"script file not found next to the .ini file: {script}")
        return None
    if lua_path.suffix != ".lua":
        error(f"script extension must be exactly '.lua' (got {lua_path.suffix!r})")
    if "/" in script or "\\" in script:
        warn("'script' contains a path separator; keep the .lua file beside the .ini file")

    version = last("scriptVersion")
    if version is None:
        error("'scriptVersion' is missing; the script will not load")
    elif not re.fullmatch(r"\d+\.\d+", version):
        error(f"'scriptVersion' must be major.minor using digits only (got {version!r})")
    else:
        major, minor = (int(x) for x in version.split("."))
        if major != INTERFACE_MAJOR or minor > INTERFACE_MINOR:
            error(f"scriptVersion {version} is not supported by interface "
                  f"{INTERFACE_MAJOR}.{INTERFACE_MINOR}, so MPC 3.11 skips the script "
                  "(major must be equal, minor not higher)")
    return lua_path


def blank_lua_comments_and_strings(src):
    """Remove comments and replace string literals with "", keeping line breaks so that line
    numbers still match the source."""
    pattern = re.compile(r"""--\[(=*)\[.*?\]\1\]|--[^\n]*|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\[(=*)\[.*?\]\2\]""",
                         re.S)

    def keep_lines(m):
        text = m.group(0)
        filler = "" if text.startswith("--") else '""'
        return filler + "\n" * text.count("\n")

    return pattern.sub(keep_lines, src)


def load_api_names(path):
    """Read the API reference. Returns (device_names, mpc_names, unchecked_mpc_children), or
    None if the file cannot be read. Names are collected per namespace from every backticked
    term (headings, member tables, child-object lists, button-name lists); each property also
    gets its implied GetName/SetName functions."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    device, mpc, unchecked = set(), set(), set()
    names = None
    in_outline = False
    for line in text.splitlines():
        if line.startswith("# "):
            names = mpc if "mpc" in line else device if "Device" in line else None
            continue
        if line.startswith("## "):
            in_outline = "outline" in line
        if names is None:
            continue
        if in_outline and line.startswith("| `mpc.") and "outline only" in line:
            unchecked.update(re.findall(r"`mpc\.(\w+)`", line))
        for term in re.findall(r"`([^`]+)`", line):
            term = re.sub(r"\([^)]*\)", "", term)  # drop argument lists
            names.update(w for w in re.findall(r"[A-Za-z_]\w*", term))
        row = re.match(r"\|\s*(`[^|]+)\|\s*property\s*\|", line)
        if row:
            for prop in re.findall(r"`([A-Za-z_]\w*)`", row.group(1)):
                names.update({"Get" + prop, "Set" + prop})
    if not mpc or not device:
        return None
    return device, mpc, unchecked


def check_api_names(src, script_name):
    """Warn about member names that do not appear in the API reference."""
    api = load_api_names(API_REFERENCE)
    if api is None:
        notes.append(f"API member names not checked: could not read {API_REFERENCE}")
        return
    device_names, mpc_names, unchecked = api
    code = blank_lua_comments_and_strings(src)
    chain = r"((?:\s*\.\s*[A-Za-z_]\w*|\s*\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\])+)"
    roots = [("mpc", "mpc", mpc_names)]
    if script_name:
        roots.append((re.escape(script_name), script_name, device_names))
    reported = set()
    for root_re, root, known in roots:
        for m in re.finditer(rf"(?<![\w.:]){root_re}{chain}", code):
            path = re.sub(r"\[(?:[^\[\]]|\[[^\[\]]*\])*\]", "[]", m.group(1))
            members = re.findall(r"\.\s*([A-Za-z_]\w*)", path)
            if not members:
                continue
            if root == "mpc" and members[0] in unchecked:
                continue
            if root != "mpc" and members[0] not in DEVICE_CHILDREN:
                continue  # the script's own callbacks and helper functions
            for member in members:
                if member in known or member in GENERIC_MEMBERS:
                    continue
                key = (root, member)
                if key in reported:
                    break
                reported.add(key)
                line = code.count("\n", 0, m.start()) + 1
                shown = root + re.sub(r"\s+", "", path)
                hint = difflib.get_close_matches(member, known, n=1)
                warn(f"line {line}: {shown}: '{member}' is not in the API reference"
                     + (f" (did you mean '{hint[0]}'?)" if hint else ""))
                break


def strip_lua_comments(src):
    src = re.sub(r"--\[(=*)\[.*?\]\1\]", "", src, flags=re.S)
    return re.sub(r"--[^\n]*", "", src)


def check_lua(lua_path, num_outputs):
    name = lua_path.stem
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or name in LUA_KEYWORDS:
        error(f"script base name {name!r} is not a valid Lua identifier")
    elif not name[0].islower():
        warn(f"script base name {name!r} should start with a lower-case letter")
    if name in RESERVED_NAMES:
        error(f"script base name {name!r} clashes with an existing global")

    luac = shutil.which("luac5.4") or shutil.which("luac")
    if luac:
        version = subprocess.run([luac, "-v"], capture_output=True, text=True)
        version = (version.stdout or version.stderr).strip().split("  ")[0] or "unknown version"
        result = subprocess.run([luac, "-p", str(lua_path)], capture_output=True, text=True)
        if result.returncode != 0:
            error("Lua syntax error: " + result.stderr.strip())
        notes.append(f"Lua syntax check ran ({luac}, {version}): "
                     + ("passed" if result.returncode == 0 else "FAILED"))
        if "5.4" not in version:
            warn(f"{luac} is {version}, not Lua 5.4; its syntax check may not match MPC")
    else:
        notes.append("Lua syntax check skipped: no luac5.4 or luac on PATH (install Lua 5.4 "
                     "to enable it)")

    raw_src = lua_path.read_text(encoding="utf-8", errors="replace")
    check_api_names(raw_src, name)
    src = strip_lua_comments(raw_src)

    for cb in CALLBACKS:
        if not re.search(rf"\b{re.escape(name)}\s*\.\s*{cb}\s*=|function\s+{re.escape(name)}\s*\.\s*{cb}\s*\(", src):
            needed = {"HandleMIDISysex": r"SetHandleSysex\s*\(\s*true", "HandleTimer": r"timer\s*\.\s*Start"}
            if cb in needed and not re.search(needed[cb], src):
                warn(f"callback {name}.{cb} is not defined (define all seven, even if empty)")
            else:
                error(f"callback {name}.{cb} is not defined")
    if re.search(rf"^\s*(local\s+)?{re.escape(name)}\s*=\s*\{{", src, flags=re.M):
        error(f"the script assigns a new table to {name!r}; MPC creates it, only add functions to it")
    if re.search(rf"function\s+{re.escape(name)}\s*:", src):
        warn("callbacks should be defined with a dot (function name.OnLoad()), not a colon")

    for lib in ("io", "os", "coroutine", "utf8"):
        if re.search(rf"(?<![\w.]){lib}\s*\.\s*\w+", src):
            error(f"uses the '{lib}' library, which is not available")
    if re.search(r"\brequire\b|\bdofile\b|\bloadfile\b", src):
        warn("uses require/dofile/loadfile; keep a controller script in a single file")
    if re.search(r"\bmpc\s*\.\s*Wait\b", src):
        error("mpc.Wait is not available to controller scripts; use the timer")

    # Global leaks: top-level 'function foo(' or column-0 assignments to a bare name.
    for m in re.finditer(r"^function\s+([A-Za-z_]\w*)\s*\(", src, flags=re.M):
        error(f"global function {m.group(1)!r}; declare it 'local function'")
    for m in re.finditer(r"^([A-Za-z_]\w*)\s*=[^=]", src, flags=re.M):
        if m.group(1) != name:
            warn(f"top-level assignment to global {m.group(1)!r}; declare it 'local'")

    # Add/Remove pairing by function name.
    for add in sorted(set(re.findall(r"\.\s*(Add\w+To\w+)\s*\(", src))):
        remove = "Remove" + re.sub(r"^Add(Absolute|Infinite)?", r"\1", add)
        if not re.search(rf"\.\s*{remove}\s*\(", src):
            warn(f"{add} is used but {remove} is not; remove every mapping in OnUnload")
    if re.search(r"SetHandleSysex\s*\(\s*true", src) and not re.search(r"SetHandleSysex\s*\(\s*false", src):
        warn("SetHandleSysex(true) without SetHandleSysex(false)")
    if len(re.findall(r":\s*listen(OldNew)?\s*\(", src)) and not re.search(r":\s*stopListening\s*\(", src):
        warn("listen is used but stopListening is not")
    if re.search(r"\.\s*timer\s*\.\s*Start\s*\(", src) and not re.search(r"\.\s*timer\s*\.\s*Stop\s*\(", src):
        warn("timer.Start is used but timer.Stop is not")
    if re.search(r"\.\s*(listen|listenOldNew|stopListening)\s*\(", src):
        error("listen/listenOldNew/stopListening must be called with a colon (prop:listen(...))")
    if re.search(rf"\b(mpc|{re.escape(name)})\b[\w.\[\]]*:\s*(?!listen\b|listenOldNew\b|stopListening\b)[A-Z]\w*\s*\(", src):
        warn("an interface function appears to be called with a colon; use a dot")
    if num_outputs == 0 and re.search(r"midiOut\s*\.\s*Send", src):
        warn("the script sends MIDI but the .ini file lists no 'output' port")


def main():
    parser = argparse.ArgumentParser(
        prog="check_controller_script.py",
        description=__doc__.split("\n\n", 1)[0],
        epilog=__doc__.split("\n\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ini", metavar="device.ini",
                        help="the controller's .ini file; the .lua it names is checked too")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as errors (exit 1 if there are any)")
    args = parser.parse_args()
    ini_path = Path(args.ini)
    if not ini_path.is_file() or ini_path.suffix != ".ini":
        print("ERROR: expected the path of an existing .ini file")
        return 2
    lua_path = check_ini(ini_path)
    if lua_path is not None:
        outputs = sum(1 for s, k, _, _ in parse_ini_quiet(ini_path) if s == "info" and k == "output")
        check_lua(lua_path, outputs)
    for n in notes:
        print("NOTE:", n)
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:", e)
    strict_fail = args.strict and warnings and not errors
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)"
          + (" - FAILED (--strict: warnings count as errors)" if strict_fail else ""))
    return 1 if errors or strict_fail else 0


def parse_ini_quiet(path):
    saved_e, saved_w = list(errors), list(warnings)
    out = parse_ini(path)
    errors[:], warnings[:] = saved_e, saved_w
    return out


if __name__ == "__main__":
    sys.exit(main())
