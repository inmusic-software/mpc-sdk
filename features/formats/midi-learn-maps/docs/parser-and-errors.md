# Parser tolerance and failure behaviour

MPC reports nothing for a bad map file found in a folder scan. The file is simply missing from the
menus, or individual pairings do nothing. Validate files with `xmm_tool.py check` from the
[skill folder](../skills/create-mpc-midi-learn-map/) before shipping them.

## Whole file skipped (not listed)

| Condition | Result |
| --- | --- |
| Extension is not exactly `.xmm` (for example `.XMM`) | Not scanned. |
| File is in a sub-folder of a map folder | Not scanned (the scan is not recursive). |
| Not well-formed XML | Skipped. |
| Root element is not `<MidiLearnMap_>` | Skipped. |
| Root element has no child elements | Skipped. |

MPC's XML parser does no namespace processing, so the undeclared `base64:` prefix
in `base64:payload` is accepted. The `<?xml … ?>` declaration is optional.

## File loaded but not selectable

| Condition | Result |
| --- | --- |
| `Manufacturer` missing or empty | Loaded, but not shown under Factory or User, so it cannot be chosen. Import shows an error. |

## Tolerated without any message

| Condition | Result |
| --- | --- |
| Unknown child element of the root, `<device>` or `<midiPreamble>` | Ignored. |
| `<device>`, `<midiPreamble>` or `<shouldSyncMidi/>` with too low a `Version` | Ignored ([version table](file-format.md#root-element-midilearnmap_)). |
| `Version` with a non-zero major number (for example `1.0`) | Treated by its minor number only. |
| Port element without the attribute for this platform | Read as an empty name, which matches no port. |
| `<message>` without `base64:payload`, or with a value that has no `.` | Ignored. |
| Payload that is not a complete MIDI message | Undefined. The bytes are handed to the MIDI output as one message. Do not do this. |
| `<pairing>` without `<Target_>`, or `Target_control` missing | Pairing ignored. |
| `Target_control` at or above the number of known targets (121 today) | Pairing ignored, so maps from newer versions load. |
| `Target_control` negative | Not rejected, and not meaningful. Never write one. |
| `<pairing>` without `<Mapping_>` | Target set to unassigned. |
| Missing `Mapping_*` attribute | Defaults: type `0`, channel `0`, data1 `0`, control `4`, reverse off. |
| Non-numeric value in a numeric attribute | Read as the leading integer, or `0` if there is none. |
| `Mapping_data1` outside 0–255 | Truncated to 8 bits (for example 300 becomes 44). Values 128–255 never match. |
| `Mapping_channel` outside 1–16 on an active pairing | Never matches. |
| `Mapping_type` other than 0–3 | Treated as assigned, never matches. |
| `Mapping_control` other than 1–7 | The pairing matches, consuming the message, but does nothing. |
| Same `Target_control` twice | Last one wins. |
| Same MIDI message on several targets | All of them fire. |
| Targets not listed | Keep the previous map's assignments when this map is loaded ([details](file-format.md#pairing)). |

## Errors MPC does show

These come from the desktop MIDI Learn UI, not from scanning:

| Action | Message title |
| --- | --- |
| Loading a map fails | "Load" |
| Import of a file with no `Manufacturer`, or whose copy fails | "Import" |
| Export fails | "Export MIDI Mapping" |
| Rename to an empty or existing name | "Rename file" / "File already exists" |
| Duplicate or create fails | "Duplicate file" / "Create new file" |
| Deleting the file fails | "Delete file" |
