#!/usr/bin/env python3
"""Check the control-surface map data and generate the per-map Markdown pages.

Usage:
    python3 mapgen.py check      # validate every data/*.json file
    python3 mapgen.py generate   # validate, then rewrite docs/maps/*.md and docs/maps/README.md

The JSON files in data/ are the source of truth. Do not edit the generated pages by hand.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PAGES = ROOT / "docs" / "maps"

REQUIRED = ["map", "models", "family", "pads", "qlinks", "qlink_layout", "controls", "lights"]


def hx(n):
    return f"`0x{n:02X}`"


def load():
    return [json.loads(p.read_text()) for p in sorted(DATA.glob("*.json"))]


def check(maps):
    errors = []
    for m in maps:
        name = m.get("map", "?")
        for key in REQUIRED:
            if key not in m:
                errors.append(f"{name}: missing '{key}'")
        seen_notes = {}
        ids = set()
        for c in m.get("controls", []):
            if c["control"] in ids:
                errors.append(f"{name}: control '{c['control']}' listed twice")
            ids.add(c["control"])
            if not c["notes"]:
                errors.append(f"{name}: control '{c['control']}' has no note")
            for n in c["notes"]:
                if not 0 <= n <= 127:
                    errors.append(f"{name}: note {n} out of range")
                if n in seen_notes:
                    errors.append(f"{name}: note {n} used by '{seen_notes[n]}' and '{c['control']}'")
                seen_notes[n] = c["control"]
            led = c.get("led")
            if led and not (0 <= led["cc"] <= 127 and 1 <= led["channel"] <= 16):
                errors.append(f"{name}: bad LED for '{c['control']}'")
        for l in m.get("lights", []):
            if not (0 <= l["cc"] <= 127 and 1 <= l["channel"] <= 16):
                errors.append(f"{name}: bad light '{l['control']}'")
        pads = m.get("pads", {})
        if len(pads.get("notes", [])) != pads.get("count"):
            errors.append(f"{name}: pad note count does not match pad count")
        if len(set(pads.get("notes", []))) != len(pads.get("notes", [])):
            errors.append(f"{name}: duplicate pad notes")
    return errors


def led_cell(led):
    if not led:
        return "—"
    return f"CC {hx(led['cc'])}" + (f", ch {led['channel']}" if led["channel"] != 1 else "")


def control_table(rows):
    out = ["| Control ID | Function in MPC software | Note (ch 1) | LED |", "| --- | --- | --- | --- |"]
    for c in rows:
        notes = ", ".join(hx(n) for n in c["notes"])
        out.append(f"| `{c['control']}` | {c['function']} | {notes} | {led_cell(c.get('led'))} |")
    return out


def light_table(rows):
    out = ["| Control ID | Function in MPC software | LED |", "| --- | --- | --- |"]
    for l in rows:
        out.append(f"| `{l['control']}` | {l['function']} | {led_cell(l)} |")
    return out


def pad_section(m):
    p = m["pads"]
    out = ["## Pads", ""]
    if m["family"] == "force":
        out += [
            "64 pads in an 8 × 8 grid, notes on channel 10. Rows are listed top to bottom, columns left",
            "to right. The RGB ID addresses the pad in the [pad colour SysEx](../pads.md#pad-colour).",
            "",
            "| Row (top = 1) | Notes | RGB IDs |",
            "| --- | --- | --- |",
        ]
        for r in range(8):
            notes = p["notes"][r * 8:(r + 1) * 8]
            ids = p["rgb_ids"][r * 8:(r + 1) * 8]
            out.append(f"| {r + 1} | {hx(notes[0])}–{hx(notes[-1])} | {ids[0]}–{ids[-1]} |")
        return out
    grid = [p["notes"][i:i + 4] for i in range(0, 16, 4)]
    out += [
        "16 pads, notes on channel 10. The table shows pad numbers 1–16 as the MPC software numbers",
        "them, with the note each one sends. The pad's RGB ID for the",
        "[pad colour SysEx](../pads.md#pad-colour) is its number minus 1"
        + (" (four-zone pads: see [pads.md](../pads.md#four-zone-pads))." if m.get("four_zone_pads") else "."),
        "",
        "| | Column 1 | Column 2 | Column 3 | Column 4 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in reversed(range(4)):
        cells = " | ".join(f"Pad {r * 4 + c + 1}: {hx(grid[r][c])}" for c in range(4))
        out.append(f"| Row {r + 1} | {cells} |")
    out += ["", "Row 1 is the bottom row; see [pad numbering](../pads.md#pad-numbering)."]
    return out


QLINK_TEXT = {
    "grid_4x4": "16 Q-Link knobs: CC `0x10`–`0x1F` turn, notes `0x54`–`0x63` touch.",
    "column_4": ("4 Q-Link knobs in a column: CC `0x10`–`0x13` turn, notes `0x54`–`0x57` touch. The MPC "
                 "software numbers this column in reverse: it treats CC `0x10` and note `0x54` as its Q-Link 4, "
                 "and CC `0x13` and note `0x57` as its Q-Link 1. See "
                 "[knobs-and-strips.md](../knobs-and-strips.md#q-link-touch)."),
    "row_16_plus_1": ("16 Q-Link knobs in a row: CC `0x10`–`0x1F` turn, notes `0x54`–`0x63` touch. Q-Link 17: "
                      "CC `0x65` turns; see the table below for its touch note."),
    "single": "1 Q-Link knob.\n\n> **TODO:** the CC and touch note of the single knob.",
    "row_8": "8 knobs in a row: CC `0x10`–`0x17` turn. Their touch notes are in the button table below.",
}


def page(m):
    names = ", ".join(x["name"] for x in m["models"])
    ids = ", ".join(f"{x['name']} {hx(x['model_id'])}" for x in m["models"])
    out = [f"# {names}", "", "<!-- Generated by tools/mapgen.py from data/" + m["map"] + ".json. Do not edit. -->", ""]
    out += [
        f"Control-surface MIDI map for: **{names}**. Model ID in SysEx: {ids}.",
        "",
        "Read [the protocol overview](../protocol.md) first: it explains channels, how buttons and LEDs",
        "work and the SysEx header. Channels here are numbered 1–16.",
        "",
    ]
    if m.get("legacy_models_sharing_this_map"):
        legacy = ", ".join(f"{x['name']} ({hx(x['model_id'])})" for x in m["legacy_models_sharing_this_map"])
        out += [f"The legacy models {legacy} use the same note and CC tables.", ""]
    out += ["## At a glance", "", "| Feature | This model |", "| --- | --- |"]
    out.append(f"| Pads | {m['pads']['count']} ({m['pads']['layout']}) |")
    if m.get("four_zone_pads"):
        out.append(f"| Four-zone pads (4 lights per pad) | {m['four_zone_pads']} |")
    out.append(f"| Q-Link knobs | {m['qlinks']} |")
    if m.get("touch_strip_lights"):
        out.append(f"| Touch strip | yes, {m['touch_strip_lights']} lights |")
    if m.get("crossfader"):
        out.append("| Crossfader | yes, CC `0x20` |")
    if m.get("oled_displays"):
        out.append(f"| OLED displays | {m['oled_displays']} |")
    out += ["", "## Knobs and strips", "", QLINK_TEXT[m["qlink_layout"]], ""]
    out += [
        "The data wheel is CC `0x64`. All knobs and the wheel send relative values; see",
        "[knobs-and-strips.md](../knobs-and-strips.md).",
        "",
    ]
    out += pad_section(m) + [""]

    specific = [c for c in m["controls"] if c.get("model_specific")]
    shared = [c for c in m["controls"] if not c.get("model_specific")]
    out += ["## Buttons", ""]
    out += [
        "Each button sends a note on channel 1 and has its LED, if it has one, on the CC given.",
        "**Function** is what the MPC software uses the button for. It is not always the printed label.",
        "",
    ]
    if specific:
        out += ["### Assignments specific to this model", "",
                "These come from this model's own table in the MPC software, so the control exists.", ""]
        out += control_table(specific) + [""]
        out += ["### Shared MPC assignments", "",
                "These come from the table the MPC software shares across models. It includes buttons this",
                "model does not have; a missing button simply never sends its note.", ""]
    out += control_table(shared) + [""]

    if m["lights"]:
        lspec = [l for l in m["lights"] if l.get("model_specific")]
        lshared = [l for l in m["lights"] if not l.get("model_specific")]
        out += ["## Other lights", "", "Lights with no button of their own.", ""]
        if lspec:
            out += ["### Specific to this model", ""] + light_table(lspec) + [""]
            out += ["### Shared MPC assignments", "",
                    "May include lights this model does not have. Where a shared entry uses the same CC as",
                    "an entry specific to this model, the specific entry is the one that applies.", ""]
        if lshared:
            out += light_table(lshared) + [""]
    return "\n".join(out).rstrip() + "\n"


def index(maps):
    out = ["# Control-surface maps by model", "",
           "<!-- Generated by tools/mapgen.py. Do not edit. -->", "",
           "| Model | Model ID | Map page | Data |", "| --- | --- | --- | --- |"]
    rows = []
    for m in maps:
        for x in m["models"]:
            rows.append((x["name"], x["model_id"], m["map"]))
        for x in m.get("legacy_models_sharing_this_map", []):
            rows.append((x["name"] + " (legacy)", x["model_id"], m["map"]))
    for name, mid, slug in sorted(rows):
        out.append(f"| {name} | {hx(mid)} | [{slug}.md]({slug}.md) | [data/{slug}.json](../../data/{slug}.json) |")
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) == 2 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if len(sys.argv) != 2 or sys.argv[1] not in ("check", "generate"):
        print(__doc__)
        return 2
    maps = load()
    errors = check(maps)
    for e in errors:
        print("ERROR:", e)
    if errors:
        return 1
    print(f"{len(maps)} maps OK")
    if sys.argv[1] == "generate":
        PAGES.mkdir(parents=True, exist_ok=True)
        for m in maps:
            (PAGES / f"{m['map']}.md").write_text(page(m))
        (PAGES / "README.md").write_text(index(maps))
        print(f"wrote {len(maps)} pages to {PAGES.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
