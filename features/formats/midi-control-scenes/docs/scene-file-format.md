# Scene file format (`.mcn`)

A MIDI control scene file has the extension `.mcn` (case-insensitive). It exists in two encodings:

| Encoding | Written by current MPC | Read by current MPC | Identified by |
| --- | --- | --- | --- |
| **Current**: gzip, ACVS text header, JSON | Yes | Yes | Header line 1 `ACVS` and line 3 `SerialisableSceneData` |
| **Legacy**: XML `<MPCVObject>` | No | Yes | Anything else; read as XML |

## How MPC tells them apart

On load, MPC opens the file, decompresses it if it starts with a gzip or zlib header (otherwise it
reads it as plain text), and reads the five-line header described in the
[container specification](../../projects/docs/container-and-versioning.md). If line 1 is
`ACVS` and line 3 is `SerialisableSceneData`, the file is read as the current encoding. Otherwise
MPC reads it as legacy XML.

Neither path resets the scene first. Whatever the file does not set **keeps its current
mapping**. See [Partial files](#partial-files).

## Current encoding

The container is described in
[container-and-versioning.md](../../projects/docs/container-and-versioning.md): gzip
stream, five header lines, then a JSON document. For a scene:

```
ACVS
3.7.0.51
SerialisableSceneData
json
OSX
{
    "data": {
        "mapping": [ [ "B,0,2,Local,no", "B,0,3,Local,no", ... 265 strings ... ], ... 8 banks ... ],
        "value":   [ [ 0, 0, ... 265 integers ... ], ... 8 banks ... ]
    }
}
```

- Line 2 is the version of the MPC software that wrote the file. The scene reader does not use
  it. `3.7.0.51` is the value from a shipped MPC 3 factory file. Use the version of the release you
  tested with.
- MPC writes the JSON indented with 4 spaces. Indentation and member order do not matter.
- There is no `version` member.

### `data` members

| Member | Type | Meaning |
| --- | --- | --- |
| `mapping` | array of 8 arrays of strings | `mapping[bank][control]` is the mapping string for that control in that bank. Banks 0–7 are A–H. The control index is the row number in [control-reference.md](control-reference.md) (265 entries, 0–264). `""` means unmapped: the control sends nothing. |
| `value` | array of 8 arrays of integers 0–255 | `value[bank][control]` is MPC's stored position for that control. It matters only for absolute-mode Q-Links, where it is where the next turn starts from. For pads and buttons it holds the last state. A new project has 63 for Q-Links 1–16 (indices 35–50) and 0 everywhere else. |

**Controls are identified by array position, not by name.** The position is the control index in
[control-reference.md](control-reference.md). Writing the wrong number of entries shifts nothing:
entry *n* is always control *n*. Entries past the end of a short array keep their current mapping.

### Mapping strings

A mapping string is a comma-separated list of fields with no spaces. The first field gives the
type:

| Type | Format | Used for |
| --- | --- | --- |
| Button | `B,<ch>,<cc>,<led>,<toggle>` | Buttons |
| Pad | `P,<ch>,<note>,<led>,<velocity>,<aftertouch>` | Pads 1–16 |
| Q-Link | `Q,<ch>,<cc>,<led>,<mode>,<touch>,<touchNote>,<low>,<high>` | Q-Links 1–17 |
| Touch strip | `T,<ch>,<cc>,<led>,<mode>,<touch>,<touchNote>,<low>,<high>` | Touch strip |
| XY axis | `XY,<ch>,<cc>,<low>,<high>` | `XYFX X-Axis`, `XYFX Y-Axis` |

| Field | Values | Meaning |
| --- | --- | --- |
| `ch` | integer 0–15 | MIDI channel minus one (0 = channel 1) |
| `cc` / `note` | integer 0–127 | CC number or note number |
| `led` | `Never`, `MidiInput`, `Local` (case-sensitive) | LED behaviour, see [midi-control-mode.md](midi-control-mode.md#led-feedback-from-incoming-midi). Any other text reads as `Never`. |
| `toggle` | `yes` / `no` | Button toggles: each press alternates 127 and 0 |
| `velocity` | `yes` / `no` | Pad sends its velocity (`yes`) or always 127 (`no`) |
| `aftertouch` | `0` off, `1` channel pressure, `2` poly pressure | Pad pressure messages |
| `mode` | `0` absolute, `1` relative | Q-Link turn behaviour. The touch strip has the field, but the page does not offer it. Use `0`. |
| `touch` | `yes` / `no` | Touch sense. Touching the control sends Note On/Off on `touchNote`. |
| `touchNote` | integer 0–127 | Note for touch sense |
| `low`, `high` | integers 0–127, `low` ≤ `high` | Range for absolute mode, touch strip and XY. In relative mode they are the values sent for anticlockwise and clockwise turns. |

MPC writes booleans as `yes`/`no`. It reads `yes` and `true` (any case) as true and anything else
as false.

Examples (these are the defaults in a new project):

```
B,0,2,Local,no                 Step Seq: CC 2 on channel 1, momentary
P,9,36,Local,yes,2             Pad 5 in bank C: note 36 on channel 10, velocity, poly aftertouch
Q,0,110,Local,0,yes,0,0,127    Q-Link 1: CC 110, absolute 0-127, touch sends note 0
T,0,69,Local,0,yes,0,0,127     Touch strip: CC 69, touch sends note 0
XY,0,11,0,127                  XYFX X-Axis: CC 11, 0-127
```

### Parser tolerance (current encoding)

| Situation | Result |
| --- | --- |
| Header tag or data type wrong | The file is read as legacy XML. That fails, and nothing changes. |
| Malformed JSON, or `data` missing | Load fails and nothing changes |
| `mapping` or `value` missing or of the wrong type | That part is left unchanged. The error is not shown. |
| Fewer than 8 banks, or fewer than 265 entries in a bank | The entries present are applied. The rest keep their current mappings and values. |
| More than 8 banks or more than 265 entries | The extra entries are ignored |
| Unknown first field, or too few fields for the type | The mapping becomes a **button** mapping with LED `Never`, toggle off, and channel and CC taken from fields 2 and 3 if there are at least four fields (otherwise 0) |
| Extra fields | Ignored |
| Non-numeric number field | Read as its leading integer, or 0 |
| `ch`, `cc`/`note`, `touchNote`, `low` out of range | Clamped to 0–15 / 0–127 |
| `high` < `low` or > 127 | Clamped to `low`–127 |
| `mode` or `aftertouch` out of range | **Not checked.** An invalid `aftertouch` sends no pressure. An invalid `mode` behaves as relative. |
| Mapping type does not match the control (for example `P,…` on a button) | Not checked. The control misbehaves. Always use the type in [control-reference.md](control-reference.md). |
| XY string | Has no `led` field. After loading, its LED setting is `Never` (XY has no light). |
| `value` entry outside 0–255 | Not checked |

MPC shows the message "Loaded <file name>" even when the load failed.

## Legacy XML encoding

Earlier MPC versions wrote scenes as XML. Current MPC still loads them. The factory scenes are in
this encoding.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<MPCVObject>
  <Version>
    <File_Version>1.4</File_Version>
    <Application>MPC-V</Application>
    <Application_Version>1.5.1.1</Application_Version>
    <Platform>OSX</Platform>
  </Version>
  <MidiController>
    <Bank number="0">
      <Mapping control="Step Seq">
        <type>0</type>
        <midiChannel>0</midiChannel>
        <Data1>2</Data1>
        <LightLED>2</LightLED>
        <QLinkMode>0</QLinkMode>
        <QLinkTouchSense>False</QLinkTouchSense>
        <QLinkTouchNote>0</QLinkTouchNote>
        <QLinkLow>0</QLinkLow>
        <QLinkHigh>0</QLinkHigh>
        <ButtonToggle>False</ButtonToggle>
        <PadVelocity>False</PadVelocity>
        <PadAftertouch>0</PadAftertouch>
      </Mapping>
      <!-- more Mapping elements -->
    </Bank>
    <!-- Bank number="1" … "7" -->
  </MidiController>
</MPCVObject>
```

| Element / attribute | Type | Meaning |
| --- | --- | --- |
| `<MPCVObject>` | root | Required. Any other root element makes the load fail. |
| `<Version>` | element | Written by MPC, ignored by the scene reader |
| `<MidiController>` | element | Contains the banks. If it is missing, the file loads and changes nothing. |
| `<Bank number="n">` | `n` = 0–7 | Bank A–H. A missing attribute reads as 0. **Values outside 0–7 are not checked. Never write them.** |
| `<Mapping control="name">` | string | Control name from [control-reference.md](control-reference.md), matched exactly (case-sensitive) |
| `<Mapping number="n">` | integer | Legacy alternative used only when `control` is absent or not a known name: the control index |
| `type` | `0` button, `1` pad, `2` Q-Link, `3` XY axis, `4` touch strip | Mapping type. It must match the control's type. |
| `midiChannel` | 0–15 | MIDI channel minus one |
| `Data1` | 0–127 | CC or note number |
| `LightLED` | `0` Never, `1` MidiInput, `2` Local | LED behaviour (an integer here, unlike the current encoding) |
| `QLinkMode` | `0` absolute, `1` relative | Q-Link and touch strip mode |
| `QLinkTouchSense` | `True` / `False` | Touch sense |
| `QLinkTouchNote` | 0–127 | Touch note |
| `QLinkLow`, `QLinkHigh` | 0–127 | Range. These also apply to the touch strip and XY. |
| `ButtonToggle` | `True` / `False` | Button toggle |
| `PadVelocity` | `True` / `False` | Pad velocity |
| `PadAftertouch` | `0` off, `1` channel, `2` poly | Pad pressure |

Booleans are read as true only for `True`/`true`/`yes` in any case. Note that `1` reads as
**false**.

### Parser tolerance (legacy XML)

| Situation | Result |
| --- | --- |
| Not well-formed XML, or root is not `<MPCVObject>` | Load fails and nothing changes |
| A `<Mapping>` whose name is unknown and that has no valid `number` | Skipped, the control keeps its current mapping. A diagnostic is printed to the developer log only. |
| A child element of `<Mapping>` is missing | **That field's value is undefined, not defaulted.** Always write all 12 elements. |
| Unknown child elements | Ignored |
| Numbers out of range | Clamped as in the current encoding (channel, Data1, touch note, low, high). `type`, `LightLED`, `QLinkMode` and `PadAftertouch` are not checked. |
| A control listed twice in one bank | The later one wins |

### Name pitfalls in legacy XML

- **Old names are not recognised.** Files written by early MPC versions, including the factory
  `Classic MPC.mcn`, use `QLink 1` … `QLink 16`, `Prog Edit` and `Prog Mix`. Current MPC calls
  these `Q-Link 1` … `Q-Link 16`, `Track Edit` and `Track Mix`, and **skips** mappings with the old
  names.
- **Some names are shared by two or three controls.** On load, a name always resolves to the
  first control listed below, so the other controls cannot be set by name in XML. They can be set
  by index in the current encoding.

  | Name | Loads into index | Other controls with this name |
  | --- | --- | --- |
  | `Project` | 9 | 74 |
  | `Program` | 11 | 75 |
  | `Mute` | 72 | 95, 121 |
  | `TC` | 93 | 99 |
  | `Track Mixer` | 84 | 122 |
  | `Strip` | 109 | 112 |
  | `Sounds` | 228 | 115 |

## Partial files

A load overwrites only what the file contains:

- Current encoding: every `mapping` and `value` entry present is applied, `""` included, so a full
  8 × 265 file replaces the whole scene.
- Legacy XML: only the listed `<Mapping>` elements are applied. The factory chromatic-scale scenes,
  for example, list 4 banks, so banks E–H keep whatever was there before.

To get a predictable result, write a complete current-encoding file. Start from the defaults in
[control-reference.md](control-reference.md) (or with `mcn_tool.py build`, which does this), and
change only what you need.

## The scene inside a project

The scene is also saved in every project. In the current project format it is the `scene` member
of the project data, with the same `mapping` / `value` shape as above (see
[projects](../../projects/README.md)). Opening a project replaces the scene.
Creating a new project resets it to the defaults in [control-reference.md](control-reference.md).
Projects in the older folder-based format kept the scene as a `.mcn` file in the project's data
folder, which MPC loads with the project.
