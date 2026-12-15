# Container, JSON conventions and versioning

This container is shared by all MPC 3 generation document files. Its header starts with the
fixed tag `ACVS`, which identifies the container; write it exactly as shown.

| Extension | Header line 3 (data type) |
| --- | --- |
| `.xpj` (project) | `SerialisableProjectData` |
| `.xpm` (program) | `SerialisableProgramData` |
| `.xtd` `.xty` `.xtp` `.xtc` `.xtm` `.xta` `.xtk` (track) | `SerialisableTrackData` |
| `.sxq` (sequence) | `SerialisableSequenceData` |
| `.xfx` (FX rack) | `SerialisableInsertStripData` |
| `.xid` (drum pad preset) | `SerialisableInstrumentData` |
| `.mcn` (MIDI control scene, current encoding) | `SerialisableSceneData` |
| `.mpcsample` (export for MPC Sample) | `SerialisableAC50ExportData` |

## Byte layout

```
+--------------------------------------------------------------+
| gzip stream (magic 1F 8B)                                    |
|   ACVS\n                 line 1: magic tag                   |
|   3.7.0.51\n             line 2: application version         |
|   SerialisableProjectData\n   line 3: data type              |
|   json\n                 line 4: encoding                    |
|   OSX\n                  line 5: platform                    |
|   { "data": { ... } }    JSON document                       |
+--------------------------------------------------------------+
```

### Header

| Line | Field | Values | Used on load |
| --- | --- | --- | --- |
| 1 | Tag | `ACVS` | Must match exactly |
| 2 | Application version | `major.minor.revision.build`, e.g. `3.7.0.51` | Parsed as a version number. Used to apply compatibility fix-ups for files written by particular older releases. |
| 3 | Data type | See table above | Must equal the type expected for the operation |
| 4 | Encoding | `json` | Written; not checked |
| 5 | Platform | `OSX`, `Windows`, `Linux` (`Linux` = standalone hardware) | Written; not checked |

Rules:

- Lines are separated by a single `\n`.
- The reader extracts the header as five whitespace-separated tokens. No field may be empty or contain
  whitespace.
- The JSON document follows immediately after the newline that ends line 5.

For projects (`.xpj`), line 2 selects these fix-ups:

| Version on line 2 | Fix-up |
| --- | --- |
| 3.0.0.0 to 3.0.4.44 | Every sequence's length is reset to the product default, its loop to bars 0–4, and its loop switch to the default. |
| Below 3.10.0.0 | Row-launch snapshot assignments that trigger the sequence tempo at its maximum (999 BPM) are given the current sequence's tempo instead. |
| Any | A sequence whose every member is at its empty default is replaced by the product's default sequence. |

Generated files should give the version of the MPC release whose output they imitate, 3.10.0.0 or later,
so that neither version-dependent fix-up runs.

### Compression

- MPC always writes a gzip stream.
- The reader auto-detects compression: content that does not start with a gzip (or zlib) header is read
  as plain text. An uncompressed file is therefore loadable, but is not what MPC produces.
- Before loading, MPC estimates memory use from the gzip trailer's uncompressed-size field (the last four
  bytes, little-endian, size modulo 2^32) and refuses to load if there is not enough memory. Writers should
  produce a standard gzip trailer. A trailer of zero (written by some older MPC versions) is tolerated.

### JSON document

- One root object with a single member named `data`, whose value is the object for the data type in
  header line 3.
- UTF-8.
- Current MPC writes `.xpj` and `.mpcsample` files unindented and the other file types indented with
  4 spaces. Some shipped factory projects are indented. The reader does not care.

## JSON encoding conventions

The JSON is produced by a C++ serialisation library, which leads to some regular but non-obvious shapes:

| C++-side shape | JSON shape | Example |
| --- | --- | --- |
| Variable-length list | Array | `"samples": [ {…}, {…} ]` |
| Fixed-length array | **Object** with members `value0`, `value1`, … | `"muteTargets": {"value0": 0, "value1": 0, "value2": 0, "value3": 0}` |
| Single observable property | Object with one member `value0` | `"Attack": {"value0": 0.0}` |
| Pair | Object with members `first`, `second` | `"assignablePhysicalPadsData": {"first": [], "second": 0}` |
| Map / dictionary | Array of `{"key": …, "value": …}` objects | `"sequences": [ {"key": 0, "value": {…}} ]` |
| Enumeration | Usually an integer; some are strings | `"triggerMode": 0`, `"qlinkMode": "Screen"` |
| Enumeration written by name | Member name is literally `EnumCerealisationWrapper(<name>)`, value is a string | `"EnumCerealisationWrapper(action)": "Arp"` |
| Colour | Integer | `0xRRGGBB` with no alpha: `"colour": 16711680` (`0xFF0000`) is red. See [colours](../../ui-assets/docs/colours.md). |
| Normalised parameter | Float, usually 0.0–1.0 | `"pan": 0.5` (centre) |

Some member names contain dots (for example `base.customXFaders`) or mixed capitalisation
(`VolumeRandom` next to `pitchRandom`). Member names are case-sensitive and must be reproduced exactly.

## Versioning

- There is no single file-format version number. **Each object is versioned independently** with an
  integer member named `version`. Not every object has one.
- The `version` member is not always the first member of its object.
- A missing `version` member is read as version 0.
- When MPC adds members to an object it raises that object's version; on load, each object reads the set
  of members appropriate to the version found in the file and leaves everything else at its default.
- Some objects have a second, more specific version member (for example `drumVersion` in drum program
  data and `keygroupVersion` in keygroup program data).

Versions in MPC 3.11 and as seen in shipped factory files:

| Object | Current | Seen in factory content |
| --- | --- | --- |
| Project (`.xpj` root) | 30 | 30 |
| Track | 6 | 5, 6 |
| Program | 6 | 4, 6 |
| Sequence | 5 | 5 |
| Clip | 3 | not recorded |
| Sample reference | 1 | 1 |

MPC always writes the current version. Files with older versions keep loading.

## Reader tolerance

Members are looked up **by name**, so member order within an object does not matter.

| Situation | Behaviour |
| --- | --- |
| Unknown member | Ignored |
| `version` higher than the reader knows | Not rejected. The reader behaves as for its own latest version and ignores members it does not know. There is no "created by a newer version" warning. |
| Missing member that is optional for that object version | Silently left at its default |
| Missing or wrongly-typed member that is required for that object version | That member is left at its default, an error is recorded against the object, and loading continues with the next member. MPC does not show these errors to the user. |
| Header tag or data type mismatch | File is not recognised as that type; the load fails (or, for `.xpj` / `.xpm` / `.mcn` / `.sxq`, MPC falls back to trying the MPC 2 generation reader) |
| Corrupt gzip stream or malformed JSON | Load fails |
| Project fails content validation (for example more tracks than the product allows) | The user is asked how to resolve it, or the load is abandoned and the project reset |

Because missing required members only produce silent, per-member errors, a generated file that omits
members will usually load — with defaults that may not be what you intended. **Generate complete objects
by starting from a file saved by MPC and changing only what you need.**

### Checks when a project loads

After reading the JSON, MPC checks the project for problems it can repair:

- samples listed in the project that are missing on disk;
- track names that already exist (when importing a track);
- more audio tracks, plugin tracks or normal tracks than the product allows;
- mixer routes to submixes or outputs that do not exist;
- audio-track inputs and CV ports out of range.

For each kind of problem MPC shows a warning listing up to three of the items, with **ABORT** and
**RESOLVE**. ABORT cancels the load. RESOLVE removes, renames or reassigns the items (for example to
the next available output, or the nearest CV port) and continues. Importing a single track that would
exceed the audio- or plugin-track limit shows only **OK**, and the track is not loaded.

Clips in rows beyond the product's number of clip rows are dropped on load.

> **TODO:** enumerate which members are required and which are optional for each object.

## Writing files

A file MPC accepts can be produced with:

1. Build the JSON document `{"data": …}`.
2. Prefix the five header lines.
3. gzip the result.

```python
import gzip, json

def write_mpc_file(path, data_type, data, app_version="3.7.0.51", platform="OSX"):
    header = f"ACVS\n{app_version}\n{data_type}\njson\n{platform}\n"
    body = json.dumps({"data": data})
    with gzip.open(path, "wb") as f:
        f.write((header + body).encode("utf-8"))

def read_mpc_file(path):
    with gzip.open(path, "rb") as f:
        text = f.read().decode("utf-8")
    tag, app_version, data_type, encoding, platform, body = text.split("\n", 5)
    assert tag == "ACVS"
    return data_type, app_version, json.loads(body)["data"]
```

The `app_version` shown is the one found in a shipped factory file; substitute the version of the MPC
release you tested against.
