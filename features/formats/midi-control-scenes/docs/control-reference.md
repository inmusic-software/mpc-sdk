# Control reference

Every control a scene can map, with its index, the name used in legacy XML files and in
controller scripts, its mapping type, and its mapping in a new project.

- **Index** is the position in each bank's `mapping` and `value` arrays in the current encoding
  (see [scene-file-format.md](scene-file-format.md)). There are 265 positions, 0–264. A file should
  contain all of them.
- **Name** is the `control` attribute in legacy XML. Names are case-sensitive. Several names are
  shared by more than one control; see
  [Name pitfalls](scene-file-format.md#name-pitfalls-in-legacy-xml).
- **Sends MIDI** says whether a physical control is connected to this entry in MIDI Control Mode.
  "No" entries can still hold a mapping, but nothing sends it. **Reserved** rows have no name. Write
  `""` for them.
- **Default** is the mapping string in a new project, the same in all 8 banks except for pads.
  Pad *k* in bank *b* (A = 0 … H = 7) defaults to note 16 × *b* + *k* − 1 on channel 10, so the 128
  pad positions cover notes 0–127. The button defaults skip CC 10, 11, 64 and 65, which are left
  free for pedals.
- **Introduced for** is the hardware the control was added for. A control has an effect only on
  models that have that physical control. Controls in the **Core** group are the classic MPC
  control set. Many current models have only some of them.

On models with four Q-Link knobs in a column (MPC Live, MPC Live II, MPC Live III, MPC One, MPC One+,
MPC Key 61 and MPC Key 37), the four knobs always drive scene Q-Links 1–4, whichever Q-Link column is
selected. MPC XL's sixteen knobs drive Q-Links 1–16.

> **TODO:** a per-model list of which of these controls exist. Which controls a given model has
> depends on its hardware, and is not yet listed.

## Same names in controller scripting

The names in this table are the control names used by MIDI controller scripts, so
`AddNoteToControl("Pad 1", …)` in a script and `<Mapping control="Pad 1">` in a scene refer to the
same control. See the
[controller scripting control names](../../../code/midi-controller-scripts/docs/api-reference.md#control-names).

## Controls

| Index | Name | Type | Default | Sends MIDI | Introduced for |
| --- | --- | --- | --- | --- | --- |
| 0 | `Step Seq` | Button | `B,0,2,Local,no` | ✅ Yes | Core |
| 1 | `Next Seq` | Button | `B,0,3,Local,no` | ✅ Yes | Core |
| 2 | `Track Mute` | Button | `B,0,4,Local,no` | ✅ Yes | Core |
| 3 | `Pad Assign` | Button | `B,0,5,Local,no` | ✅ Yes | Core |
| 4 | `Track Edit` | Button | `B,0,6,Local,no` | ✅ Yes | Core |
| 5 | `Track Mix` | Button | `B,0,8,Local,no` | ✅ Yes | Core |
| 6 | `Seq Edit` | Button | `B,0,9,Local,no` | ✅ Yes | Core |
| 7 | `Sample Edit` | Button | `B,0,12,Local,no` | ✅ Yes | Core |
| 8 | `Song` | Button | `B,0,13,Local,no` | ✅ Yes | Core |
| 9 | `Project` | Button | `B,0,14,Local,no` | ✅ Yes | Core |
| 10 | `Sequence` | Button | `B,0,15,Local,no` | ✅ Yes | Core |
| 11 | `Program` | Button | `B,0,16,Local,no` | ✅ Yes | Core |
| 12 | `Sample` | Button | `B,0,17,Local,no` | ✅ Yes | Core |
| 13 | `No Filter` | Button | `B,0,18,Local,no` | ✅ Yes | Core |
| 14 | `Browser` | Button | `B,0,19,Local,no` | ✅ Yes | Core |
| 15 | `Undo` | Button | `B,0,20,Local,no` | ✅ Yes | Core |
| 16 | `Tap Tempo` | Button | `B,0,35,Local,no` | ✅ Yes | Core |
| 17 | `Enter` | Button | `B,0,33,Local,no` | ✅ Yes | Core |
| 18 | `-/+` | Button | `B,0,32,Local,no` | ✅ Yes | Core |
| 19 | `Numeric Entry` | Button | `B,0,34,Local,no` | ✅ Yes | Core |
| 20 | `0` | Button | `B,0,22,Local,no` | ✅ Yes | Core |
| 21 | `1` | Button | `B,0,23,Local,no` | ✅ Yes | Core |
| 22 | `2` | Button | `B,0,24,Local,no` | ✅ Yes | Core |
| 23 | `3` | Button | `B,0,25,Local,no` | ✅ Yes | Core |
| 24 | `4` | Button | `B,0,26,Local,no` | ✅ Yes | Core |
| 25 | `5` | Button | `B,0,27,Local,no` | ✅ Yes | Core |
| 26 | `6` | Button | `B,0,28,Local,no` | ✅ Yes | Core |
| 27 | `7` | Button | `B,0,29,Local,no` | ✅ Yes | Core |
| 28 | `8` | Button | `B,0,30,Local,no` | ✅ Yes | Core |
| 29 | `9` | Button | `B,0,31,Local,no` | ✅ Yes | Core |
| 30 | `Erase` | Button | `B,0,21,Local,no` | ✅ Yes | Core |
| 31 | `Instance Prev` | Button | `B,0,36,Local,no` | ✅ Yes | Core |
| 32 | `Instance Next` | Button | `B,0,37,Local,no` | ✅ Yes | Core |
| 33 | `Instance Solo` | Button | `B,0,39,Local,no` | ✅ Yes | Core |
| 34 | `Instance Mute` | Button | `B,0,38,Local,no` | ✅ Yes | Core |
| 35 | `Q-Link 1` | Q-Link | `Q,0,110,Local,0,yes,0,0,127` | ✅ Yes | Core |
| 36 | `Q-Link 2` | Q-Link | `Q,0,111,Local,0,yes,1,0,127` | ✅ Yes | Core |
| 37 | `Q-Link 3` | Q-Link | `Q,0,112,Local,0,yes,2,0,127` | ✅ Yes | Core |
| 38 | `Q-Link 4` | Q-Link | `Q,0,113,Local,0,yes,3,0,127` | ✅ Yes | Core |
| 39 | `Q-Link 5` | Q-Link | `Q,0,114,Local,0,yes,4,0,127` | ✅ Yes | Core |
| 40 | `Q-Link 6` | Q-Link | `Q,0,115,Local,0,yes,5,0,127` | ✅ Yes | Core |
| 41 | `Q-Link 7` | Q-Link | `Q,0,116,Local,0,yes,6,0,127` | ✅ Yes | Core |
| 42 | `Q-Link 8` | Q-Link | `Q,0,117,Local,0,yes,7,0,127` | ✅ Yes | Core |
| 43 | `Q-Link 9` | Q-Link | `Q,0,118,Local,0,yes,8,0,127` | ✅ Yes | Core |
| 44 | `Q-Link 10` | Q-Link | `Q,0,119,Local,0,yes,9,0,127` | ✅ Yes | Core |
| 45 | `Q-Link 11` | Q-Link | `Q,0,120,Local,0,yes,10,0,127` | ✅ Yes | Core |
| 46 | `Q-Link 12` | Q-Link | `Q,0,121,Local,0,yes,11,0,127` | ✅ Yes | Core |
| 47 | `Q-Link 13` | Q-Link | `Q,0,122,Local,0,yes,12,0,127` | ✅ Yes | Core |
| 48 | `Q-Link 14` | Q-Link | `Q,0,123,Local,0,yes,13,0,127` | ✅ Yes | Core |
| 49 | `Q-Link 15` | Q-Link | `Q,0,124,Local,0,yes,14,0,127` | ✅ Yes | Core |
| 50 | `Q-Link 16` | Q-Link | `Q,0,125,Local,0,yes,15,0,127` | ✅ Yes | Core |
| 51 | `Pad 1` | Pad | `P,9,{16*bank+0},Local,yes,2` | ✅ Yes | Core |
| 52 | `Pad 2` | Pad | `P,9,{16*bank+1},Local,yes,2` | ✅ Yes | Core |
| 53 | `Pad 3` | Pad | `P,9,{16*bank+2},Local,yes,2` | ✅ Yes | Core |
| 54 | `Pad 4` | Pad | `P,9,{16*bank+3},Local,yes,2` | ✅ Yes | Core |
| 55 | `Pad 5` | Pad | `P,9,{16*bank+4},Local,yes,2` | ✅ Yes | Core |
| 56 | `Pad 6` | Pad | `P,9,{16*bank+5},Local,yes,2` | ✅ Yes | Core |
| 57 | `Pad 7` | Pad | `P,9,{16*bank+6},Local,yes,2` | ✅ Yes | Core |
| 58 | `Pad 8` | Pad | `P,9,{16*bank+7},Local,yes,2` | ✅ Yes | Core |
| 59 | `Pad 9` | Pad | `P,9,{16*bank+8},Local,yes,2` | ✅ Yes | Core |
| 60 | `Pad 10` | Pad | `P,9,{16*bank+9},Local,yes,2` | ✅ Yes | Core |
| 61 | `Pad 11` | Pad | `P,9,{16*bank+10},Local,yes,2` | ✅ Yes | Core |
| 62 | `Pad 12` | Pad | `P,9,{16*bank+11},Local,yes,2` | ✅ Yes | Core |
| 63 | `Pad 13` | Pad | `P,9,{16*bank+12},Local,yes,2` | ✅ Yes | Core |
| 64 | `Pad 14` | Pad | `P,9,{16*bank+13},Local,yes,2` | ✅ Yes | Core |
| 65 | `Pad 15` | Pad | `P,9,{16*bank+14},Local,yes,2` | ✅ Yes | Core |
| 66 | `Pad 16` | Pad | `P,9,{16*bank+15},Local,yes,2` | ✅ Yes | Core |
| 67 | `Copy` | Button | `B,0,40,Local,no` | ✅ Yes | MPC Touch |
| 68 | `XYFX X-Axis` | XY | `XY,0,11,0,127` | Touchscreen only | Touchscreen XY |
| 69 | `XYFX Y-Axis` | XY | `XY,0,1,0,127` | Touchscreen only | Touchscreen XY |
| 70 | `Rec Arm` | Button | `B,0,41,Local,no` | ✅ Yes | MPC X |
| 71 | `Read/Write` | Button | `B,0,42,Local,no` | ✅ Yes | MPC X |
| 72 | `Mute` | Button | `B,0,43,Local,no` | ✅ Yes | MPC X |
| 73 | `Solo` | Button | `B,0,44,Local,no` | ✅ Yes | MPC X |
| 74 | `Project` | Button | `B,0,45,Local,no` | ✅ Yes | MPC X |
| 75 | `Program` | Button | `B,0,46,Local,no` | ✅ Yes | MPC X |
| 76 | `Pad Scene` | Button | `B,0,47,Local,no` | ✅ Yes | MPC X |
| 77 | `Pad Parameter` | Button | `B,0,48,Local,no` | ✅ Yes | MPC X |
| 78 | `Screen` | Button | `B,0,49,Local,no` | ✅ Yes | MPC X |
| 79 | — | — | (none) | ❌ No | Reserved |
| 80 | `Sampler` | Button | `B,0,50,Local,no` | ✅ Yes | MPC X |
| 81 | `XYFX` | Button | `B,0,51,Local,no` | ✅ Yes | MPC X |
| 82 | `Pad Perform` | Button | `B,0,52,Local,no` | ✅ Yes | MPC X |
| 83 | `Pad Mixer` | Button | `B,0,53,Local,no` | ✅ Yes | MPC X |
| 84 | `Track Mixer` | Button | `B,0,54,Local,no` | ✅ Yes | MPC X |
| 85–92 | — | — | (none) | No | Reserved |
| 93 | `TC` | Button | `B,0,55,Local,no` | ✅ Yes | MPC Live II |
| 94 | `Mix` | Button | `B,0,56,Local,no` | ✅ Yes | MPC Live II |
| 95 | `Mute` | Button | `B,0,57,Local,no` | ✅ Yes | MPC Live II |
| 96 | — | — | (none) | ❌ No | Reserved |
| 97 | `Pad Mute` | Button | `B,0,70,Local,no` | ✅ Yes | MPC Studio mk II |
| 98 | `Touch Strip` | Touch strip | `T,0,69,Local,0,yes,0,0,127` | ✅ Yes | MPC Studio mk II |
| 99 | `TC` | Button | `B,0,86,Local,no` | ✅ Yes | MPC Studio mk II |
| 100 | `Mode` | Button | (none) | ✅ Yes | MPC Studio mk II |
| 101 | `Quantize` | Button | `B,0,77,Local,no` | ✅ Yes | MPC Studio mk II |
| 102 | `Zoom` | Button | `B,0,78,Local,no` | ✅ Yes | MPC Studio mk II |
| 103 | `Tune` | Button | `B,0,76,Local,no` | ✅ Yes | MPC Studio mk II |
| 104 | `Track Select` | Button | `B,0,71,Local,no` | ✅ Yes | MPC Studio mk II |
| 105 | `Program Select` | Button | `B,0,72,Local,no` | ✅ Yes | MPC Studio mk II |
| 106 | `Sample Select` | Button | `B,0,73,Local,no` | ✅ Yes | MPC Studio mk II |
| 107 | `Sample Start` | Button | `B,0,74,Local,no` | ✅ Yes | MPC Studio mk II |
| 108 | `Sample End` | Button | `B,0,75,Local,no` | ✅ Yes | MPC Studio mk II |
| 109 | `Strip` | Button | `B,0,84,Local,no` | ✅ Yes | MPC Studio mk II |
| 110 | `Metronome` | Button | `B,0,61,Local,no` | ✅ Yes | MPC Key 61 |
| 111 | `Touch FX` | Button | `B,0,63,Local,no` | ✅ Yes | MPC Key 61 |
| 112 | `Strip` | Button | `B,0,62,Local,no` | ✅ Yes | MPC Key 61 |
| 113 | `Grid` | Button | `B,0,82,Local,no` | ✅ Yes | MPC Key 61 |
| 114 | — | — | (none) | ❌ No | Reserved |
| 115 | `Sounds` | Button | `B,0,66,Local,no` | ✅ Yes | MPC Key 61 |
| 116–117 | — | — | (none) | No | Reserved |
| 118 | `Arp` | Button | `B,0,67,Local,no` | ✅ Yes | MPC Key 61 |
| 119 | `Arp Latch` | Button | `B,0,68,Local,no` | ✅ Yes | MPC Key 61 |
| 120 | `Chord` | Button | `B,0,87,Local,no` | ❌ No | MPC Key 61 |
| 121 | `Mute` | Button | `B,0,80,Local,no` | ✅ Yes | MPC Key 61 |
| 122 | `Track Mixer` | Button | `B,0,79,Local,no` | ✅ Yes | MPC Key 61 |
| 123 | `Automation` | Button | `B,0,85,Local,no` | ✅ Yes | MPC Key 61 |
| 124 | `Save` | Button | `B,0,88,Local,no` | ✅ Yes | MPC Key 37 |
| 125 | `Key Ranges` | Button | `B,0,105,Local,no` | ✅ Yes | MPC Key 37 (2nd gen) |
| 126–136 | — | — | (none) | No | Reserved |
| 137 | `Sixteen Level` | Button | `B,0,59,Local,no` | ✅ Yes | General |
| 138 | — | — | (none) | ❌ No | Reserved |
| 139 | `Global Automation` | Button | `B,0,60,Local,no` | ❌ No | General |
| 140 | `Assignable Control` | Button | (none) | ❌ No | General |
| 141–227 | — | — | (none) | No | Reserved |
| 228 | `Sounds` | Button | (none) | ✅ Yes | MPC Live III |
| 229 | `Arrange` | Button | `B,0,89,Local,no` | ✅ Yes | MPC Live III |
| 230 | — | — | (none) | ❌ No | Reserved |
| 231 | `Loop On` | Button | `B,0,90,Local,no` | ✅ Yes | MPC Live III |
| 232 | — | — | (none) | ❌ No | Reserved |
| 233 | `Mic/Speaker` | Button | (none) | ❌ No | MPC Live III |
| 234 | `Rec to Arrange` | Button | (none) | ❌ No | MPC Live III |
| 235 | — | — | (none) | ❌ No | Reserved |
| 236 | `Tracks` | Button | `B,0,91,Local,no` | ✅ Yes | MPC XL |
| 237 | `Outputs` | Button | `B,0,92,Local,no` | ✅ Yes | MPC XL |
| 238 | `Returns` | Button | `B,0,93,Local,no` | ✅ Yes | MPC XL |
| 239 | `SubMixes` | Button | `B,0,94,Local,no` | ✅ Yes | MPC XL |
| 240 | `Track -` | Button | `B,0,95,Local,no` | ✅ Yes | MPC XL |
| 241 | `Track +` | Button | `B,0,96,Local,no` | ✅ Yes | MPC XL |
| 242 | `Q-Links` | Button | `B,0,97,Local,no` | ✅ Yes | MPC XL |
| 243 | `Track FX` | Button | `B,0,98,Local,no` | ✅ Yes | MPC XL |
| 244 | `USB Select` | Button | `B,0,99,Local,no` | ✅ Yes | MPC XL |
| 245 | `Pre/Post` | Button | `B,0,100,Local,no` | ✅ Yes | MPC XL |
| 246 | `Favorites` | Button | `B,0,101,Local,no` | ✅ Yes | MPC XL |
| 247 | `Matrix` | Button | `B,0,102,Local,no` | ✅ Yes | MPC XL |
| 248 | `Stem` | Button | `B,0,103,Local,no` | ✅ Yes | MPC XL |
| 249 | `Chop` | Button | `B,0,104,Local,no` | ✅ Yes | MPC XL |
| 250–259 | — | — | (none) | No | Reserved |
| 260 | `Q-Link 17` | Q-Link | `Q,0,126,Local,0,yes,16,0,127` | ✅ Yes | MPC XL |
| 261–263 | — | — | (none) | No | Reserved |
| 264 | `4x4 XY Pads` | Button | (none) | ❌ No | XY-sensing pads |

Notes:

- `XYFX X-Axis` and `XYFX Y-Axis` are sent only by the on-screen XY pad on the MIDI Control page.
- `Mode` (index 100) and `Sounds` (index 228) send MIDI but have no default mapping. They are
  silent until a scene maps them.
- The pad bank buttons, Shift and Full Level cannot be mapped. In MIDI Control Mode they select the
  bank and pad level.
- These controls keep their normal MPC functions in MIDI Control Mode and cannot be mapped: Menu,
  Main, Window, Shift, the screen function keys, the data wheel and its −/+ buttons, the cursor
  keys, the transport buttons (Record, Overdub, Play, Play Start, Stop, the locate and step buttons),
  Note Repeat, footswitches, the step-sequencer buttons, Octave −/+, Chord, Mic/Speaker and Rec to
  Arrange. This is why `Chord`, `Mic/Speaker` and `Rec to Arrange` are listed as not sending MIDI.
