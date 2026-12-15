# Scripting interface reference

> [!WARNING]
> This reference describes the scripting interface in MPC 3.11 (interface version **1.0**) and
> is the authority for that release. It is subject to change without notice, and members may be
> missing from, or behave differently in, other MPC releases.

This reference lists the objects, properties, signals and functions that a
[controller script](controller-scripting-guide.md) can reach. Read the guide first: it explains
how functions, properties and listeners are used.

## How to read this reference

- **Functions** are called with a dot: `mpc.sequencer.TogglePlay()`.
- **Properties** are objects. Read or write `Name.value`; listen with
  `Name:listen(function(newValue) ... end, id)`, `Name:listenOldNew(function(old, new) ... end, id)`
  and `Name:stopListening(id)`. Every property also has a `GetName()` function and, if it is
  read/write, a `SetName(value)` function. These are not repeated in the tables.
- **Accessor functions** (`GetX()` / `SetX(value)` listed in a property table with kind
  "accessor function") are an older style: plain functions only, with no `.value` and no listening.
- **Types** are Lua types: `boolean`, `integer`, `number`, `string`. Enumerations are exposed as
  integers or strings, as stated per member. `—` means the function returns nothing.
- Every object has a `Help()` function. It is omitted from the tables: in MPC 3.11 its output is
  discarded when it is called from a controller script.
- All indices and MIDI channels are **zero-based**, except the pad numbers taken by the
  [`mpc.controlSurface.pads`](#mpccontrolsurfacepads) simulation functions, which count from 1.
- Descriptions are MPC's own built-in help text, lightly edited.

Argument and return types have not each been exercised from a script.

## Coverage

| Area | Status |
| --- | --- |
| Device namespace (`<deviceName>.…`) | Complete: every object and member. |
| `mpc` namespace: `sequencer` (with `quantiser`, `arpeggiator`, `recorderProperties`), `project`, `tracks` (with `currentTrack`, `normalTracks`, `masterTracks`), `engineMode`, `commandManager`, `ui`, `features`, `clipMatrixAperture`, `clipMatrix`, `masterClipMatrix`, `currentSequence`, `song`, `controlSurface`, `force` | Complete member lists. Value sets are given where MPC defines them. |
| `mpc.samples`, `mpc.exporter`, `mpc.filesystem`, `mpc.engine`, `mpc.tui` | Complete member lists. These are general application-automation objects rather than controller features. |
| `mpc.stepSequencerControl`, `mpc.modeMenu` | Present, but expose no members to controller scripts other than `Help()`. |
| Argument ranges, error behaviour and units for most `mpc` functions | Not documented beyond the built-in description. |

Members that MPC registers only for its internal test tooling are not reachable from controller
scripts and are deliberately not listed.

## Contents

- Device namespace
  - [`<deviceName>`](#devicename)
  - [`<deviceName>.mappings.script`](#devicenamemappingsscript)
  - [`<deviceName>.mappings.pads`](#devicenamemappingspads)
  - [`<deviceName>.mappings.controlSurface`](#devicenamemappingscontrolsurface)
  - [`<deviceName>.mappings.controlSurface.qlinks`](#devicenamemappingscontrolsurfaceqlinks)
  - [`<deviceName>.mappings.tracks.mutes`](#devicenamemappingstracksmutes)
  - [`<deviceName>.midiOut`](#devicenamemidiout)
  - [`<deviceName>.timer`](#devicenametimer)
  - [`<deviceName>.clipMatrixAperture`](#devicenameclipmatrixaperture)
  - [`<deviceName>.clipMatrixAperture.clipProperties[column][row]`](#devicenameclipmatrixapertureclippropertiescolumnrow)
  - [`<deviceName>.clipMatrixAperture.sceneProperties[row]`](#devicenameclipmatrixaperturescenepropertiesrow)
  - [`<deviceName>.clipMatrixAperture.trackProperties[column]`](#devicenameclipmatrixaperturetrackpropertiescolumn)
  - [Clip state values](#clip-state-values)
  - [Control names](#control-names)
- `mpc` namespace
  - [Outline](#mpc-namespace-outline)
  - [`mpc`](#mpc)
  - [`mpc.sequencer`](#mpcsequencer)
  - [`mpc.sequencer.quantiser`](#mpcsequencerquantiser)
  - [`mpc.sequencer.arpeggiator`](#mpcsequencerarpeggiator)
  - [`mpc.sequencer.recorderProperties`](#mpcsequencerrecorderproperties)
  - [`mpc.project`](#mpcproject)
  - [`mpc.tracks`](#mpctracks)
  - [`mpc.tracks.currentTrack`](#mpctrackscurrenttrack)
  - [`mpc.tracks.currentTrack.currentInstrument`](#mpctrackscurrenttrackcurrentinstrument)
  - [`mpc.tracks.normalTracks` / `mpc.tracks.masterTracks`](#mpctracksnormaltracks--mpctracksmastertracks)
  - [`mpc.engineMode`](#mpcenginemode)
  - [`mpc.commandManager`](#mpccommandmanager)
  - [`mpc.ui`](#mpcui)
  - [`mpc.ui.popups`](#mpcuipopups)
  - [`mpc.features`](#mpcfeatures)
  - [`mpc.clipMatrixAperture`](#mpcclipmatrixaperture)
  - [`mpc.clipMatrix` / `mpc.masterClipMatrix`](#mpcclipmatrix--mpcmasterclipmatrix)
  - [`mpc.clipMatrix.selectedClip.events` / `mpc.currentSequence.events`](#mpcclipmatrixselectedclipevents--mpccurrentsequenceevents)
  - [`mpc.currentSequence`](#mpccurrentsequence)
  - [`mpc.song`](#mpcsong)
  - [`mpc.controlSurface`](#mpccontrolsurface)
  - [`mpc.controlSurface.<button>` / `mpc.force.<button>`](#mpccontrolsurfacebutton--mpcforcebutton)
  - [`mpc.controlSurface.pads`](#mpccontrolsurfacepads)
  - [`mpc.controlSurface.pads[index]` / `mpc.controlSurface.pads.virtual[index]`](#mpccontrolsurfacepadsindex--mpccontrolsurfacepadsvirtualindex)
  - [`mpc.controlSurface.qlinks` / `mpc.force.qlinks`](#mpccontrolsurfaceqlinks--mpcforceqlinks)
  - [`mpc.controlSurface.qlinks[index]`](#mpccontrolsurfaceqlinksindex)
  - [`mpc.controlSurface.stepSequencer`](#mpccontrolsurfacestepsequencer)
  - [`mpc.controlSurface.touchStrip`](#mpccontrolsurfacetouchstrip)
  - [`mpc.controlSurface.dataDial` / `mpc.force.dataDial`](#mpccontrolsurfacedatadial--mpcforcedatadial)
  - [`mpc.force`](#mpcforce)
  - [`mpc.force.pads`](#mpcforcepads)
  - [`mpc.force.crossfader`](#mpcforcecrossfader)
- [Mode and popup names](#mode-and-popup-names)

---

# Device namespace

One per loaded script, named after the script file (`myController.lua` → `myController`).

[↑ Back to contents](#contents)

## `<deviceName>`

The device namespace. Its name is the script file name without extension.

Child objects: `mappings` (with `script`, `pads`, `controlSurface`, `controlSurface.qlinks`, `tracks.mutes`), `midiOut`, `timer`, `clipMatrixAperture`.

The script adds its [callback functions](script-lifecycle.md) (`OnLoad`, `OnUnload`, `HandleMIDINoteOn`, `HandleMIDINoteOff`, `HandleMIDICC`, `HandleMIDISysex`, `HandleTimer`) to this same table.

`ResetControls()` clears, in one call, every *direct* mapping made through `mappings.pads`, `mappings.controlSurface`, `mappings.controlSurface.qlinks` and `mappings.tracks.mutes`. It does **not** remove `mappings.script` mappings or change `SetHandleSysex`; remove those individually.

| Function | Returns | Description |
| --- | --- | --- |
| `ResetControls()` | — | Reset all control mappings |

[↑ Back to contents](#contents)

## `<deviceName>.mappings.script`

Routes MIDI to the script's handler functions.

`channel` is 0-15, `note`/`CC` is 0-127; calls with values outside those ranges are ignored.

> [!NOTE]
> The built-in description of `SetHandleSysex` says sysex is "consumed" when handled. In the current implementation sysex is passed to the script *and* continues through MPC's normal MIDI pipeline, as described in the [guide](controller-scripting-guide.md#unmapped-midi).

| Function | Returns | Description |
| --- | --- | --- |
| `AddNoteToScript(channel: integer, note: integer)` | — | Adds a mapping from the given note to a custom script. When the given note is received, the script's HandleMIDINoteOn or HandleMIDINoteOff function will be called as appropriate, passing the channel, note number and velocity as integers. |
| `AddCCToScript(channel: integer, CC: integer)` | — | Adds a mapping from the given CC to a custom script. When the given CC is received, the script's HandleMIDICC function will be called, passing the channel, CC number and value as integers. |
| `RemoveNoteToScript(channel: integer, note: integer)` | — | Removes any existing mapping from the given note to a script |
| `RemoveCCToScript(channel: integer, CC: integer)` | — | Removes any existing mapping from the given CC to a script |
| `SetHandleSysex(value: boolean)` | — | Sets whether this script wishes to handle incoming sysex. If true, sysex will be passed to the script and consumed. If false, sysex will pass through. |
| `IsNoteMappedToScript(channel: integer, note: integer)` | boolean | Returns whether this note is currently mapped to a script |
| `IsCCMappedToScript(channel: integer, cc: integer)` | boolean | Returns whether this cc is currently mapped to a script |

[↑ Back to contents](#contents)

## `<deviceName>.mappings.pads`

Routes MIDI notes directly to pads.

| Argument | Range |
| --- | --- |
| `channel` | 0-15 |
| `note` | 0-127 |
| `padIndex` for `…MpcPad` and `…MpcPadQuadrant` | 0-15: a physical MPC pad position. 0 is the bottom-left pad and 15 the top-right, counting left to right along each row from the bottom row up. The pad it plays follows the selected pad bank: index 0 plays A01 in bank A and B01 in bank B. |
| `quadrantIndex` | 0-3: bottom-left, bottom-right, top-left, top-right |
| `padIndex` for `…ForcePad` | 0-63: 0 is the bottom-left pad, 7 bottom-right, 56 top-left and 63 top-right |
| `padIndex` for `…VirtualPad` | 0-127 across all eight pad banks: 0 is A01, 16 is B01 and 127 is H16, whatever bank is selected |

Calls with out-of-range values are ignored. Note-on velocity is passed to the pad; note-off releases it.

| Function | Returns | Description |
| --- | --- | --- |
| `AddNoteToMpcPad(channel: integer, note: integer, padIndex: integer)` | — | Map a MIDI note to an MPC pad |
| `AddNoteToMpcPadQuadrant(channel: integer, note: integer, padIndex: integer, quadrantIndex: integer)` | — | Map a MIDI note to an MPC pad quadrant |
| `AddNoteToForcePad(channel: integer, note: integer, padIndex: integer)` | — | Map a MIDI note to a Force pad |
| `AddNoteToVirtualPad(channel: integer, note: integer, padIndex: integer)` | — | Map a MIDI note to a virtual pad |
| `RemoveNoteToMpcPad(channel: integer, note: integer)` | — | Remove mapping for this channel and note |
| `RemoveNoteToMpcPadQuadrant(channel: integer, note: integer)` | — | Remove mapping for this channel and note |
| `RemoveNoteToForcePad(channel: integer, note: integer)` | — | Remove mapping for this channel and note |
| `RemoveNoteToVirtualPad(channel: integer, note: integer)` | — | Remove mapping for this channel and note |
| `IsMpcPadMapped(padIndex: integer)` | boolean | Returns whether this MPC pad is mapped |
| `IsMpcPadQuadrantMapped(padIndex: integer, quadrantIndex: integer)` | boolean | Returns whether this MPC pad quadrant is mapped |
| `IsForcePadMapped(padIndex: integer)` | boolean | Returns whether this Force pad is mapped |
| `IsVirtualPadMapped(padIndex: integer)` | boolean | Returns whether this virtual pad is mapped |

[↑ Back to contents](#contents)

## `<deviceName>.mappings.controlSurface`

Routes MIDI directly to named control-surface controls.

`controlKey` is one of the [control names](#control-names) below, matched exactly (case-sensitive). `AddNoteToControl` / `AddCCToControl` with an unknown name do nothing, and `IsControlMapped` returns `false`.

For a note mapping, note-on presses the control (with the note's velocity) and note-off releases it. For a CC mapping to a button, the control receives `value / 127`.

| Function | Returns | Description |
| --- | --- | --- |
| `AddNoteToControl(channel: integer, note: integer, controlKey: string)` | — | Map a MIDI note to a control surface control |
| `AddCCToControl(channel: integer, cc: integer, controlKey: string)` | — | Map a MIDI CC to a control surface control |
| `RemoveNoteToControl(channel: integer, note: integer)` | — | Remove control surface mapping for this channel and note |
| `RemoveCCToControl(channel: integer, cc: integer)` | — | Remove control surface mapping for this channel and CC |
| `IsControlMapped(controlKey: string)` | boolean | Returns whether this control is mapped to a note or CC |

[↑ Back to contents](#contents)

## `<deviceName>.mappings.controlSurface.qlinks`

Routes MIDI CCs directly to Q-Links.

`qlinkIndex` is zero-based (0 is Q-Link 1). `AddInfiniteCCToQLink` expects relative ("two's complement") encoder values: 1-63 are clockwise steps, 64-127 are anti-clockwise steps (127 = one step back). `SetInfiniteCCMagnitude` (default `1.0`) and `SetQLinkFineAdjust` (default `false`) apply to every infinite-CC mapping of this device.

| Function | Returns | Description |
| --- | --- | --- |
| `AddAbsoluteCCToQLink(channel: integer, cc: integer, qlinkIndex: integer)` | — | Map a MIDI CC to a QLink. The QLink's value will be set directly to the normalised CC value. |
| `AddInfiniteCCToQLink(channel: integer, cc: integer, qlinkIndex: integer)` | — | Map an 'infinite' MIDI CC to a QLink, i.e. a CC using the 'twist' format wherein a value of 1-63 is a clockwise twist and a value of 64-127 is an anti-clockwise twist. |
| `RemoveAbsoluteCCToQLink(channel: integer, cc: integer)` | — | Remove mapping for this channel and absolute CC |
| `RemoveInfiniteCCToQLink(channel: integer, cc: integer)` | — | Remove mapping for this channel and infinite CC |
| `IsQLinkMappedAbsolute(qlinkIndex: integer)` | boolean | Returns whether this QLink is mapped to an absolute CC |
| `IsQLinkMappedInfinite(qlinkIndex: integer)` | boolean | Returns whether this QLink is mapped to an infinite CC |
| `SetInfiniteCCMagnitude(magnitude: number)` | — | Sets the factor by which infinite CC -> qlink mappings will be scaled. Higher values result in more drastic changes, lower values result in less drastic changes. |
| `SetQLinkFineAdjust(fineAdjust: boolean)` | — | Sets whether infinite CC -> qlink mappings should modify qlinks using fine adjust |

[↑ Back to contents](#contents)

## `<deviceName>.mappings.tracks.mutes`

Routes MIDI notes directly to track mute toggles.

`trackIndex` is a zero-based index into the normal tracks. Note-on toggles the mute; the matching note-off is consumed and ignored.

| Function | Returns | Description |
| --- | --- | --- |
| `AddNoteToTrackMute(channel: integer, note: integer, trackIndex: integer)` | — | Map a MIDI note to a track mute toggle |
| `RemoveNoteToTrackMute(channel: integer, note: integer)` | — | Remove mapping for this channel and note |
| `IsTrackMuteMappedFromNote(trackIndex: integer)` | boolean | Whether the track at the given index currently has a track mute mapping from a note event |

[↑ Back to contents](#contents)

## `<deviceName>.midiOut`

Sends MIDI to the device.

`channel` is zero-based (0-15). `outputIndex` is the zero-based position of the `output=` line in the `.ini` file ([details](ini-file-reference.md#input-and-output)). A message sent to an index with no connected port is silently dropped.

`SendMIDISysex` takes a Lua string of raw bytes **without** the leading `F0` and trailing `F7`.

| Function | Returns | Description |
| --- | --- | --- |
| `SendMIDINoteOn(channel: integer, note: integer, velocity: integer, outputIndex: integer)` | — | Sends a MIDI note message to the output at the given index, if it exists. Velocity is expected to be an integer between 0-127. Output indices are in the order provided in the associated .ini file. |
| `SendMIDINoteOff(channel: integer, note: integer, velocity: integer, outputIndex: integer)` | — | Sends a MIDI note message to the output at the given index, if it exists. Velocity is expected to be an integer between 0-127. Output indices are in the order provided in the associated .ini file. |
| `SendMIDICC(channel: integer, cc: integer, value: integer, outputIndex: integer)` | — | Sends a MIDI CC message to the output at the given index, if it exists. Value is expected to be an integer between 0-127. Output indices are in the order provided in the associated .ini file. |
| `SendMIDISysex(bytes: string, outputIndex: integer)` | — | Sends a MIDI sysex message to the output at the given index, if it exists. Each char in the provided string will be interpreted as a sysex byte. The 0xF0 and 0xF7 opening and closing bytes should not be provided. Output indices are in the order provided in the associated .ini file. |

[↑ Back to contents](#contents)

## `<deviceName>.timer`

The device's single repeating timer.

`Start(intervalMs)` calls the script's `HandleTimer` function repeatedly until `Stop()` is called.

> [!NOTE]
> `Now()` returns a millisecond clock value truncated to a 32-bit integer. Use it only to measure intervals (differences between two readings), not as an absolute time.

| Function | Returns | Description |
| --- | --- | --- |
| `Start(intervalMs: integer)` | — | Starts a timer that will go off after the given number of milliseconds. Each time it is triggered, deviceName.HandleTimer will be called. Will continue retriggering at the given interval until deviceName.timer.Stop is called. Calling this while a timer is already running will reset the interval, resulting in HandleTimer not being called until the new interval has elapsed from the point of call. |
| `Stop()` | — | Stops the currently running timer; deviceName.HandleTimer will not be called after the currently running timer's interval has elapsed. No-op if no timer is running. |
| `Now()` | integer | Returns the time since epoch in milliseconds |

[↑ Back to contents](#contents)

## `<deviceName>.clipMatrixAperture`

The device's own window onto the clip matrix.

An "aperture" is a rectangular window onto the global clip matrix (columns are tracks, rows are scenes). Each device has its own. By default it follows the aperture shown on MPC's own UI; call `SetFollowsTUI(false)` to move it independently. Its size is set with `SetColumns` / `SetRows` (maximum 16 x 16). All coordinates are zero-based; functions taking a local position are relative to the aperture's origin.

Child objects: `clipProperties[column][row]`, `sceneProperties[row]`, `trackProperties[column]` (each index 0-15).

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `OriginX` | property | integer | read-only | The current X origin of this aperture |
| `OriginY` | property | integer | read-only | The current Y origin of this aperture |
| `CanMoveLeft` | property | boolean | read-only | Whether this aperture can currently move left |
| `CanMoveRight` | property | boolean | read-only | Whether this aperture can currently move right |
| `CanMoveUp` | property | boolean | read-only | Whether this aperture can currently move up |
| `CanMoveDown` | property | boolean | read-only | Whether this aperture can currently move down |

| Function | Returns | Description |
| --- | --- | --- |
| `GetColumns()` | integer | Returns the number of local columns in the aperture. |
| `GetRows()` | integer | Returns the number of local rows in the aperture. |
| `GetGlobalColumns()` | integer | Returns the number of columns in the global matrix, i.e. the matrix into which this aperture is a window. |
| `GetGlobalRows()` | integer | Returns the number of rows in the global matrix, i.e. the matrix into which this aperture is a window. |
| `SetGlobalColumns(columns: integer)` | — | Set the number of columns in the global matrix, i.e. the matrix into which this aperture is a window. |
| `SetGlobalRows(rows: integer)` | — | Set the number of rows in the global matrix, i.e. the matrix into which this aperture is a window. |
| `SetMinX(minX: integer)` | — | Set the minimum X origin position, relative to the origin of the global matrix. |
| `SetMinY(minY: integer)` | — | Set the minimum Y origin position, relative to the origin of the global matrix. |
| `GetFollowOffsetX()` | integer | Get the horizontal offset at which this aperture should follow the followed aperture, if any exists. |
| `GetFollowOffsetY()` | integer | Get the vertical offset at which this aperture should follow the followed aperture, if any exists. |
| `SetFollowOffsetX(offsetX: integer)` | — | Set the horizontal offset at which this aperture should follow the followed aperture, if any exists. |
| `SetFollowOffsetY(offsetY: integer)` | — | Set the vertical offset at which this aperture should follow the followed aperture, if any exists. |
| `MoveTo(x: integer, y: integer)` | — | Move the aperture to the specified position, relative to the global matrix. |
| `MoveToColumn(column: integer)` | — | Move the aperture to the specified column, relative to the global matrix. |
| `MoveToRow(row: integer)` | — | Moves the aperture to the specified row, relative to the global matrix. |
| `MoveLeft(amount: integer)` | — | Moves the aperture left within the global matrix by the specified amount, if possible. |
| `MoveRight(amount: integer)` | — | Moves the aperture right within the global matrix by the specified amount, if possible. |
| `MoveUp(amount: integer)` | — | Moves the aperture up within the global matrix by the specified amount, if possible. |
| `MoveDown(amount: integer)` | — | Moves the aperture down within the global matrix by the specified amount, if possible. |
| `BankLeft(amount: integer)` | — | Banks the aperture left within the global matrix, i.e. moves the aperture left by its width. |
| `BankRight(amount: integer)` | — | Banks the aperture right within the global matrix, i.e. moves the aperture right by its width. |
| `BankUp(amount: integer)` | — | Banks the aperture up within the global matrix, i.e. moves the aperture up by its height) |
| `BankDown(amount: integer)` | — | Banks the aperture down within the global matrix, i.e. moves the aperture down by its height) |
| `IsVisibleColumn(index: integer)` | boolean | Rerturns true if the specified global column is visible in this aperture, false otherwise. |
| `IsVisibleRow(index: integer)` | boolean | Rerturns true if the specified global row is visible in this aperture, false otherwise. |
| `IsVisible(x: integer, y: integer)` | boolean | Rerturns true if the specified global position is visible in this aperture, false otherwise. |
| `ToLocalColumn(globalIndex: integer)` | integer | Converts a global column index to a local column index. Returns -1 if the column does not fall within this aperture. |
| `ToLocalRow(globalIndex: integer)` | integer | Converts a global row index to a local row index. Returns -1 if the row does not fall within this aperture. |
| `ToGlobalColumn(localIndex: integer)` | integer | Converts a local column index to a global column index. |
| `ToGlobalRow(localIndex: integer)` | integer | Converts a local row index to a global row index. |

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `ActiveMatrix` | property | string | read/write | The currently active clip matrix, being either 'Normal' or 'Master'. Can be set manually while not following TUI, otherwise is updated based on changes to TUI. |

| Function | Returns | Description |
| --- | --- | --- |
| `Show()` | — | Shows a visualisation of this aperture on the TUI clip matrix. This will hide any other device-specific clip matrix aperture. This aperture will only be visible while MPC is not displaying the clip matrix pad launch mode focus aperture. |
| `Hide()` | — | Hides the visualisation of this aperture on the TUI clip matrix. |
| `SetColumns(columns: integer)` | — | Sets the column width, in clips, of the aperture. Maximum width of 16 clips. |
| `SetRows(rows: integer)` | — | Sets the row height, in clips, of the aperture. Maximum height of 16 clips. |
| `SetFollowsTUI(follow: boolean)` | — | Sets whether this aperture follows the aperture shown on MPC's own UI. While following, its origin is locked to that aperture's origin, though its width and height can still be changed. Following is on by default. |
| `SetFollowsTUIActiveMatrix(follow: boolean)` | — | Sets whether this aperture follows the active matrix (normal tracks or master tracks) shown on MPC's own UI. If off, `ActiveMatrix` changes only when a script sets it. Cannot be set to `false` while the aperture follows the UI. On by default. |
| `SetLabel(label: string)` | — | Sets the label text shown when this aperture is being visualised on the TUI clip matrix. |
| `SetFollowsTUI(follow: boolean)` | — | Set whether this device-specific aperture should follow the TUI aperture. While following, the origin point of this aperture will be locked to the origin of the TUI clip matrix aperture, though width and height can still be changed. Following is on by default. |
| `SetFollowsTUIActiveMatrix(follow: boolean)` | — | Set whether this device-specific aperture should follow the TUI aperture's 'active matrix' (i.e. normal tracks or bus tracks). If on, when the TUI switches between displaying normal and bus tracks, the device-specific aperture will do the same. If off, the device-specific active matrix will only change if set manually from the scripts. Cannot be set to false while SetFollowsTUI is set to true. Defaults to true. |
| `TriggerClip(column: integer, row: integer)` | — | Triggers the clip at the given column and row in the device-specific aperture. |
| `TriggerRow(row: integer)` | — | Triggers the row at the given index in the device-specific aperture. |
| `StopClipsOnTrack(column: integer)` | — | Stops any playing clip on the track at the given column in the device-specific aperture. |
| `SelectClip(column: integer, row: integer)` | — | Selects the clip at the given column and row in the device-specific aperture. |
| `SelectTrack(column: integer)` | — | Selects the track at the given column in the device-specific aperture. |

[↑ Back to contents](#contents)

## `<deviceName>.clipMatrixAperture.clipProperties[column][row]`

Properties of the clip at a position within the device aperture.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Colour` | property | integer | read-only | The colour of the clip |
| `IsArrangement` | property | boolean | read-only | Whether the clip is an arrangement clip |
| `Name` | property | string | read-only | The name of the clip |
| `Selected` | property | boolean | read-only | The selection state of the clip |
| `State` | property | integer ([clip state](#clip-state-values)) | read-only | The state of the clip |

[↑ Back to contents](#contents)

## `<deviceName>.clipMatrixAperture.sceneProperties[row]`

Properties of the scene (row) at a position within the device aperture.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Colour` | property | integer | read-only | The colour of the scene |
| `IsArrangement` | property | boolean | read-only | Whether the scene is the arrangement |
| `Name` | property | string | read-only | The name of the scene |
| `Selected` | property | boolean | read-only | The selection state of the scene |
| `State` | property | integer ([clip state](#clip-state-values)) | read-only | The state of the scene |

[↑ Back to contents](#contents)

## `<deviceName>.clipMatrixAperture.trackProperties[column]`

Properties of the track (column) at a position within the device aperture.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Colour` | property | integer | read-only | The colour of the track |
| `Type` | property | string | read-only | The type of the track |
| `Name` | property | string | read-only | The name of the track |
| `Selected` | property | boolean | read-only | The selection state of the track |
| `State` | property | integer ([clip state](#clip-state-values)) | read-only | The playback state of the track |

### Clip state values

The `State` properties of `clipProperties`, `sceneProperties` and `trackProperties` are integers:

| Value | State |
| --- | --- |
| 0 | No slot |
| 1 | Empty |
| 2 | Ready |
| 3 | Will play |
| 4 | Playing |
| 5 | Will stop playing |
| 6 | Will record |
| 7 | Recording |
| 8 | Will stop recording |
| 9 | Will overdub |
| 10 | Overdubbing |
| 11 | Will stop overdubbing |

### Control names

Valid `controlKey` strings for `mappings.controlSurface.AddNoteToControl` / `AddCCToControl` /
`IsControlMapped`:

`Step Seq`, `Next Seq`, `Track Mute`, `Pad Assign`, `Track Edit`, `Track Mix`, `Seq Edit`, `Sample Edit`, `Song`, `Project`, `Sequence`, `Program`, `Sample`, `No Filter`, `Browser`, `Undo`, `Tap Tempo`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `-/+`, `0`, `Enter`, `Numeric Entry`, `Erase`, `Instance Prev`, `Instance Next`, `Instance Solo`, `Instance Mute`, `Q-Link 1`, `Q-Link 2`, `Q-Link 3`, `Q-Link 4`, `Q-Link 5`, `Q-Link 6`, `Q-Link 7`, `Q-Link 8`, `Q-Link 9`, `Q-Link 10`, `Q-Link 11`, `Q-Link 12`, `Q-Link 13`, `Q-Link 14`, `Q-Link 15`, `Q-Link 16`, `Pad 1`, `Pad 2`, `Pad 3`, `Pad 4`, `Pad 5`, `Pad 6`, `Pad 7`, `Pad 8`, `Pad 9`, `Pad 10`, `Pad 11`, `Pad 12`, `Pad 13`, `Pad 14`, `Pad 15`, `Pad 16`, `Copy`, `XYFX X-Axis`, `XYFX Y-Axis`, `Rec Arm`, `Read/Write`, `Mute`, `Solo`, `Pad Scene`, `Pad Parameter`, `Screen`, `Sampler`, `XYFX`, `Pad Perform`, `Pad Mixer`, `Track Mixer`, `TC`, `Mix`, `Tracks`, `Outputs`, `Returns`, `SubMixes`, `Track -`, `Track +`, `Q-Links`, `Track FX`, `USB Select`, `Pre/Post`, `Favorites`, `Matrix`, `Stem`, `Chop`, `Q-Link 17`, `Pad Mute`, `Touch Strip`, `Mode`, `Quantize`, `Zoom`, `Tune`, `Track Select`, `Program Select`, `Sample Select`, `Sample Start`, `Sample End`, `Strip`, `Sounds`, `Arrange`, `Loop On`, `Mic/Speaker`, `Rec to Arrange`, `Metronome`, `Touch FX`, `Grid`, `Arp`, `Arp Latch`, `Chord`, `Automation`, `Sixteen Level`, `Global Automation`, `Assignable Control`, `4x4 XY Pads`, `Save`, `Key Ranges`, `Crossfader`

Notes:

- Names are matched exactly, including case, spaces and punctuation.
- A few names (`Project`, `Program`, `Mute`, `TC`, `Strip`, `Sounds`, `Track Mixer`) are shared by
  more than one physical control across the MPC range; the name resolves to the first of them.
- Which controls do anything depends on the MPC model the script is running on.
- For the `Q-Link n` names a CC mapping is treated as a relative encoder (1 = one step clockwise,
  127 = one step anti-clockwise). Prefer `mappings.controlSurface.qlinks` for Q-Links.
- There are no transport controls (play, stop, record) in this list: drive the transport with
  `mpc.sequencer` functions from a script handler instead.

---

[↑ Back to contents](#contents)

# `mpc` namespace

Shared by all scripts.

[↑ Back to contents](#contents)

## `mpc` namespace outline

| Object | Purpose | Detail |
| --- | --- | --- |
| `mpc.sequencer` | Transport, recording, tempo, timeline; children `quantiser`, `arpeggiator`, `recorderProperties` | below |
| `mpc.project` | Project load/save, project tempo, global automation mode | below |
| `mpc.tracks` | Track management; children `currentTrack`, `normalTracks`, `masterTracks` | below |
| `mpc.engineMode` | Current mode and popup; requesting mode changes | below |
| `mpc.commandManager` | Undo / redo | below |
| `mpc.ui` | On-screen feedback messages; child `popups` | below |
| `mpc.features` | Feature availability flags | below |
| `mpc.clipMatrixAperture` | The clip-matrix window shown by MPC's own UI | below |
| `mpc.clipMatrix`, `mpc.masterClipMatrix` | Clip matrix editing and launching; child `selectedClip.events` | below |
| `mpc.currentSequence` | Current sequence; child `events` | below |
| `mpc.song` | Current song editing | below |
| `mpc.controlSurface` | MPC hardware control surface (state, and hardware simulation) | below |
| `mpc.force` | Force hardware control surface (hardware simulation) | below |
| `mpc.samples` | Adding, removing and listing samples in the project's sample pool | [below](#mpcsamples) |
| `mpc.exporter` | Audio export of clips, sequences and songs | [below](#mpcexporter) |
| `mpc.filesystem` | File access | [below](#mpcfilesystem) |
| `mpc.engine` | Application-level information and control (version, product name, settings) | [below](#mpcengine) |
| `mpc.tui` | Touch-UI pointer simulation. Only present on MPC builds that have the touch UI | [below](#mpctui) |
| `mpc.stepSequencerControl`, `mpc.modeMenu` | No members available to controller scripts | — |

[↑ Back to contents](#contents)

## `mpc`

Root namespace.

Child objects are listed in the [outline](#mpc-namespace-outline). Every object also has `Help()`.

> [!NOTE]
> `mpc.Wait(milliseconds)` exists in MPC's separate test-scripting environment but is **not** available to controller scripts.

| Function | Returns | Description |
| --- | --- | --- |
| `IsStandalone()` | boolean | Whether the connected MPC instance is running on a standalone device. |
| `IsDesktop()` | boolean | Whether the connected MPC instance is running on desktop. |

[↑ Back to contents](#contents)

## `mpc.sequencer`

Transport, recording and timeline.

Child objects: `quantiser`, `arpeggiator`, `recorderProperties`.

Positions are in sequencer pulses unless stated otherwise. There are 960 pulses per quarter note.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Playing` | property | boolean | read-only | Whether the sequencer is currently playing. Includes count-in period. Read-only. |
| `RecordState` | property | integer | read-only | The current recording state of the sequencer. 0: Off, 1: Record primed/pending, 2: Recording. Read-only. |
| `OverdubState` | property | integer | read-only | The current overdubbing state of the sequencer. 0: Off, 1: Overdub primed/pending, 2: Overdubbing. Read-only. |
| `Loop` | property | boolean | read/write | The loop state of the sequencer's current sequence |
| `MetronomeEnabled` | property | boolean | read/write | Whether the metronome is currently enabled. |
| `GetBPM()` | accessor function | number | read-only (use `SetBPM(bpm)` below to change it) | The tempo of the sequencer in beats per minute |

| Function | Returns | Description |
| --- | --- | --- |
| `PlayheadPosition()` | integer | Returns the playhead position in pulses |
| `SetCountInEnable(enable: boolean)` | — | Sets the recording count-in on/off |
| `GetCountInEnable()` | boolean | Returns the recording count-in on/off state |
| `GetLoopStart()` | integer | Returns start position of the loop in pulses |
| `GetEndOrLoop()` | integer | Returns end position of the loop or sequence in pulses |
| `GetTCPeriod()` | integer | Returns the number of pulses in the current TC |
| `JumpToPulse(pulse: integer)` | — | Sets the playhead to position in pulses |
| `JumpToSample(position: integer)` | — | Sets the playhead to position in samples |
| `JumpToBeginning()` | — | Sets the playhead to the start position |
| `JumpToEnd()` | — | Sets the playhead to the end position |
| `JumpByBar(deltaBars: integer)` | — | Move the playhead position by deltaBars |
| `JumpByBeat(deltaBeats: integer)` | — | Move the playhead position by deltaBeats |
| `JumpByPulse(deltaPulses: integer)` | — | Move the playhead position by deltaPulses |
| `JumpByEvent(deltaEvents: integer)` | — | Move the playhead position by deltaEvents |
| `IsPlaying()` | boolean | Returns true if the sequencer is playing |
| `IsRecording()` | boolean | Returns true if the sequencer is recording |
| `Play()` | — | Play the sequencer |
| `PlayStart()` | — | Play the sequencer from the start position |
| `TogglePlay()` | — | Toggles the sequencer play state |
| `TogglePlayStart()` | — | Toggles the sequencer play state, playing from the start position if toggled on |
| `Stop()` | — | Stop the sequencer |
| `Record()` | — | Start recording |
| `Overdub()` | — | Start overdubbing |
| `RecordOff()` | — | Turn off recording |
| `Locate()` | — | Open the locate window |
| `StepBack()` | — | Step playhead position back by TC amount |
| `StepForward()` | — | Step playhead position forward by TC amount |
| `BarBack()` | — | Move playhead position back by 1 bar |
| `BarForward()` | — | Move playhead position forward by 1 bar |
| `EventBack()` | — | Move playhead position back by 1 event |
| `EventForward()` | — | Move playhead position forward by 1 event |
| `SequenceStart()` | — | Set the playhead position to start position of current sequence |
| `SequenceEnd()` | — | Set the playhead position to end position of current sequence |
| `SetBPM(bpm: number)` | — | Set the BPM |

[↑ Back to contents](#contents)

## `mpc.sequencer.quantiser`

Global quantisation (time correct).

`Swing`, `Shift`, `Window` and `Strength` are plain accessor functions, not property objects: there is no `.value` and they cannot be listened to.

Valid time-division strings are `"4/4"`, `"1/4"`, `"1/4T"`, `"1/8"`, `"1/8T"`, `"1/16"`, `"1/16T"`,
`"1/32"`, `"1/32T"`, `"1/64"` and `"1/64T"`. The default is `"1/16"`. Setting any other string
raises a Lua error.
`GetTimeDivision` can also return `"4/4 T"`, `"1/2"` or `"1/2T"`, which cannot be set from a script.

`Swing` is a number: the fraction of half a grid step by which every second step is delayed.
`0` is no swing and `1` delays it by half a step, which the touch screen shows as 50% and 75%.
`Shift` is an integer offset in pulses (960 per quarter note), positive or negative. MPC does not
clamp either value.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Enabled` | property | boolean | read/write | Whether the Quantiser is enabled. |
| `GetSwing()`, `SetSwing(value)` | accessor functions | number | read/write | The swing level of the quantisation. |
| `GetShift()`, `SetShift(value)` | accessor functions | integer | read/write | The shift timing of the quantisation, in pulses. |
| `GetWindow()`, `SetWindow(value)` | accessor functions | number | read/write | The window of the quantisation. |
| `GetStrength()`, `SetStrength(value)` | accessor functions | number | read/write | The strength of the quantisation. |

| Function | Returns | Description |
| --- | --- | --- |
| `SetTimeDivision(timeDivision: string)` | — | Sets the time division. Raises an error if the string is not a valid time division. |
| `GetTimeDivision()` | string | Returns the time division as a string |

[↑ Back to contents](#contents)

## `mpc.sequencer.arpeggiator`

The global arpeggiator.

These are plain accessor functions, not property objects: there is no `.value` and they cannot be listened to.

Integer values:

| Member | Values | Default |
| --- | --- | --- |
| `Action` | 0 Arp, 1 Note repeat, 2 Rhythm, 3 Pattern | 0 |
| `Velocity` | 0 As played, 1 From first note, 2 Accented, 3 Full, 4 3/4, 5 Half, 6 1/4 | 0 |
| `AftertouchAction` | 0 aftertouch ignored (passed on to the sound), 1 aftertouch sets velocity | 1 |
| `LatchMode` | 0 Latch Reset, 1 Latch Add | 0 |

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `GetEnabled()`, `SetEnabled(value)` | accessor functions | boolean | read/write | Whether the Arpeggiator is enabled. |
| `GetAction()`, `SetAction(value)` | accessor functions | integer | read/write | The action type. |
| `GetLatch()`, `SetLatch(value)` | accessor functions | boolean | read/write | Whether the Arpeggiator is latched. |
| `GetArpIndex()`, `SetArpIndex(value)` | accessor functions | integer | read/write | Which Arp mode pattern to use. |
| `GetRhythmIndex()`, `SetRhythmIndex(value)` | accessor functions | integer | read/write | Which Rhythm pattern to use. |
| `GetPatternIndex()`, `SetPatternIndex(value)` | accessor functions | integer | read/write | Which Pattern mode pattern to use. |
| `GetVelocity()`, `SetVelocity(value)` | accessor functions | integer | read/write | The arpeggiator note velocity. |
| `GetAftertouchAction()`, `SetAftertouchAction(value)` | accessor functions | integer | read/write | What the arp should do with polyphonic aftertouch/channel pressure. |
| `GetNoteLength()`, `SetNoteLength(value)` | accessor functions | number | read/write | Between 0-1.f. Amount of StepSize for each note's length. |
| `GetAccentVelocity()`, `SetAccentVelocity(value)` | accessor functions | number | read/write | Between 0-1.f. Used when Velocity == Accent. |
| `GetNonAccentVelocity()`, `SetNonAccentVelocity(value)` | accessor functions | number | read/write | Between 0-1.f. Used when Velocity == Accent. |
| `GetSwing()`, `SetSwing(value)` | accessor functions | number | read/write | Ideally between 0.5f - 1.f to be useful. |
| `GetVariation()`, `SetVariation(value)` | accessor functions | integer | read/write | Pattern variation (0-8). |
| `GetOctaves()`, `SetOctaves(value)` | accessor functions | integer | read/write | Octave span of arpeggiation. |
| `GetAccentProbability()`, `SetAccentProbability(value)` | accessor functions | number | read/write | Between 0-1.f. |
| `GetNonAccentProbability()`, `SetNonAccentProbability(value)` | accessor functions | number | read/write | Between 0-1.f. |
| `GetSustainPedalLatches()`, `SetSustainPedalLatches(value)` | accessor functions | boolean | read/write | Whether the sustain pedal will latch the arpeggiator. |
| `GetLatchMode()`, `SetLatchMode(value)` | accessor functions | integer | read/write | How the latch works. |

[↑ Back to contents](#contents)

## `mpc.sequencer.recorderProperties`

Sequence recorder settings.

| Function | Returns | Description |
| --- | --- | --- |
| `EnablePunchIn(enable: boolean)` | — | Enables punch-in recording |
| `SetPunchInStartBBP(bar: integer, beat: integer, pulse: integer)` | — | Sets punch-in start BBP |
| `SetPunchInEndBBP(bar: integer, beat: integer, pulse: integer)` | — | Sets punch-in end BBP |

[↑ Back to contents](#contents)

## `mpc.project`

The current project.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `GlobalAutomationFilterType` | property | string | read/write | The global filter type affecting automation recording, being either 'Read', 'Write', or 'Off'. Can be modified directly or cycled with AdvanceGlobalAutomationFilterType. Setting this to an invalid value will result in it being set to 'Off'. |
| `BPM` | property | number | read/write | The current tempo, in beats per minute, of the sequencer. |

| Function | Returns | Description |
| --- | --- | --- |
| `New(createDefaultTracks: boolean)` | — | Creates a new project and any resources it requires |
| `Load(filepath: string)` | boolean | Loads a file at the given path |
| `LoadTrack(filepath: string, loadClips: boolean, loadArrange: boolean)` | boolean | Load xtk file at filepath, with clips and/or arrange data |
| `LoadSequence(filepath: string, loadProgram: boolean, replaceProject: boolean)` | boolean | Load a sxq file. Flags determine if this will load an associated program and whether the load will replace the existing project |
| `Save(filepath: string)` | boolean | Save the current project and any related resources to the target location |
| `ImportMpc2ProjectToClips(filepath: string)` | boolean | Import an Mpc2 project into the ClipMatrix, assumes all project conversion warnings are being resolved |
| `ImportMpc2ProjectToSequences(filepath: string)` | boolean | Import an Mpc2 project into Sequences, assumes all project conversion warnings are being resolved |
| `SaveTrack(trackName: string, savePath: string)` | boolean | Save the track with trackName at savePath |
| `SaveTrackFXRack(trackName: string, savePath: string)` | boolean | Save the FX Rack for the track with trackName at savePath |
| `AdvanceGlobalAutomationFilterType()` | — | Advance the global automation filter state to the next possible value. |

[↑ Back to contents](#contents)

## `mpc.tracks`

All tracks in the project.

Child objects: `currentTrack`, `normalTracks`, `masterTracks`.

The many `…(trackName, …)` functions below address a track by its **name**. For controller work the indexed property objects under [`normalTracks` / `masterTracks`](#mpctracksnormaltracks--mpctracksmastertracks) are usually more convenient, because they can be listened to.

`SetCurrentTrack` takes one string argument (the track name), although its built-in help lists none.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Count` | property | integer | read-only | The total number of tracks in the pool across normal and master tracks. |

| Function | Returns | Description |
| --- | --- | --- |
| `CreateTrack(programType: string)` | — | Create a track of type Drum, Keygroup, Clip, Plugin, MIDI, CV, Audio, Send, Submix, Output, or Input |
| `RemoveAll()` | — | Remove all user created tracks |
| `Remove(trackName: string)` | — | Remove user created track with trackName |
| `Size()` | integer | Returns the total number of tracks |
| `SizeNormalTracks()` | integer | Returns the number of normal tracks |
| `SizeMasterTracks()` | integer | Returns the number of master tracks |
| `SizeMidiTracks()` | integer | Returns the number of Midi tracks |
| `SizeNonMidiTracks()` | integer | Returns the number of non-Midi tracks |
| `SetCurrentTrack(trackName: string)` | — | Sets the Project's current Track by name |
| `GetCurrentTrackName()` | string | Returns the name of the current Track |
| `IsTrackAudio(trackName: string)` | boolean | Returns true if trackName is an Audio track |
| `IsTrackInstrument(trackName: string)` | boolean | Returns true if trackName is an Instrument type |
| `IsTrackMaster(trackName: string)` | boolean | Returns true if trackName is a Master type |
| `IsTrackPadBased(trackName: string)` | boolean | Returns true if trackName is Pad Based |
| `IsTrackMidiTriggered(trackName: string)` | boolean | Returns true if trackName is Midi Triggerable |
| `IsTrackMixable(trackName: string)` | boolean | Returns true if trackName is Mixable |
| `TrackSupportsSampleEditProgram(trackName: string)` | boolean | Returns true if trackName supports Sample Edit Program mode |
| `TrackSupportsLayers(trackName: string)` | boolean | Returns true if trackName supports layers |
| `TrackSupportsSixteenLevels(trackName: string)` | boolean | Returns true if trackName supports Sixteen Levels |
| `TrackAllNotesOff(trackName: string)` | — | Turn off all notes in trackName |
| `SetTrackMuteGroupIndex(trackName: string, index: integer)` | — | Set Mute Group index of trackName |
| `GetTrackMuteGroupIndex(trackName: string)` | integer | Get Mute Group index of trackName |
| `SetTrackCVPort(trackName: string, port: integer)` | — | Set CV Port of trackName |
| `GetTrackCVPort(trackName: string)` | integer | Get CV Port of trackName |
| `SetTrackGatePort(trackName: string, port: integer)` | — | Set Gate Port of trackName |
| `GetTrackGatePort(trackName: string)` | integer | Get Gate Port of trackName |
| `SetTrackVelocityScale(trackName: string, scale: number)` | — | Set Velocity Scale of trackName |
| `GetTrackVelocityScale(trackName: string)` | number | Get Velocity Scale of trackName |
| `SetTrackColour(trackName: string, colour: integer)` | — | Set Colour of trackName |
| `GetTrackColour(trackName: string)` | integer | Get Colour of trackName |
| `SetTrackPadsFollowTrackColour(trackName: string, followColour: boolean)` | — | Set Pads Follow Track Colour setting for trackName |
| `GetTrackPadsFollowTrackColour(trackName: string)` | boolean | Get Pads Follow Track Colour setting for trackName |
| `SetTrackSkipFromRowLaunch(trackName: string, skip: boolean)` | — | Set Skip From Row Launch setting for trackName |
| `GetTrackSkipFromRowLaunch(trackName: string)` | boolean | Get Skip From Row Launch setting for trackName |
| `SetTrackMidiBankEnable(trackName: string, enable: boolean)` | — | Set Midi Bank Enable for trackName |
| `GetTrackMidiBankEnable(trackName: string)` | boolean | Get Midi Bank Enable for trackName |
| `SetTrackMidiBankMsb(trackName: string, msb: integer)` | — | Set Midi Bank Most Significant Byte for trackName |
| `GetTrackMidiBankMsb(trackName: string)` | integer | Get Midi Bank Most Significant Byte for trackName |
| `SetTrackMidiBankLsb(trackName: string, lsb: integer)` | — | Set Midi Bank Least Significant Byte for trackName |
| `GetTrackMidiBankLsb(trackName: string)` | integer | Get Midi Bank Least Significant Byte for trackName |
| `SetTrackMidiProgramNumberEnable(trackName: string, enable: boolean)` | — | Set Midi Program Number Enable for trackName |
| `GetTrackMidiProgramNumberEnable(trackName: string)` | boolean | Get Midi Program Number Enable for trackName |
| `SetTrackMidiProgramNumber(trackName: string, number: integer)` | — | Set Midi Program Number for trackName |
| `GetTrackMidiProgramNumber(trackName: string)` | integer | Get Midi Program Number for trackName |
| `SetTrackVolume(trackName: string, volume: number)` | — | Set Volume for trackName |
| `GetTrackVolume(trackName: string)` | number | Get Volume for trackName |
| `SetTrackPan(trackName: string, pan: number)` | — | Set Pan for trackName |
| `GetTrackPan(trackName: string)` | number | Get Pan for trackName |
| `SetTrackInputPort(trackName: string, port: integer)` | — | Set Input Port for trackName |
| `GetTrackInputPort(trackName: string)` | integer | Get Input Port for trackName |
| `SetTrackInputChannel(trackName: string, channel: integer)` | — | Set Input Channel for trackName |
| `GetTrackInputChannel(trackName: string)` | integer | Get Input Channel for trackName |
| `SetTrackOutputPort(trackName: string, port: integer)` | — | Set Output Port for trackName |
| `GetTrackOutputPort(trackName: string)` | integer | Get Output Port for trackName |
| `SetTrackOutputChannel(trackName: string, channel: integer)` | — | Set Output Channel for trackName |
| `GetTrackOutputChannel(trackName: string)` | integer | Get Output Channel for trackName |
| `SetTrackMonitorState(trackName: string, state: integer)` | — | Set Monitor State for trackName |
| `GetTrackMonitorState(trackName: string)` | integer | Get Monitor State for trackName |
| `SetTrackRecordArmed(trackName: string, arm: boolean)` | — | Set Record Arm for trackName |
| `GetTrackRecordArmed(trackName: string)` | boolean | Get Record Arm for trackName |
| `SetTrackTransposition(trackName: string, transposition: integer)` | — | Set Transposition of trackName |
| `GetTrackTransposition(trackName: string)` | integer | Get Transposition of trackName |
| `SetSendLevel(trackName: string, send: integer, level: number)` | — | Set level of send of trackName |
| `GetSendLevel(trackName: string, send: integer)` | number | Get level of send of trackName |
| `SetMute(trackName: string, isMute: boolean)` | — | Set mute state of trackName |
| `GetMute(trackName: string)` | boolean | Get mute state of trackName |
| `SetSolo(trackName: string, isSolo: boolean)` | — | Set solo state of trackName |
| `GetSolo(trackName: string)` | boolean | Get solo state of trackName |
| `GetSoloMute(trackName: string)` | boolean | Get mute state of trackName because another track is soloed |
| `GetHasAutomation(trackName: string)` | boolean | Get whether or not the Track has automation |
| `SetAutomationFilterType(trackName: string, automationType: string)` | — | Set the automation type for trackName |
| `GetAutomationFilterType(trackName: string)` | string | Get the automation type of trackName |
| `GetTrackLengthType(trackName: string)` | string | Get the length type, being 'Independent' or 'Sequence', of trackName |
| `GetTrackIndependentLength(trackName: string)` | integer or nil | Get the independent length, i.e. independent from sequence, of trackName, or -1 if it does not have one |
| `SetTrackIndependentLength(trackName: string, length: integer)` | — | Set the independent length, i.e. independent from sequence, of trackName, and enable independent track length |
| `SetGlobalInsertEnabled(trackName: string, enabled: boolean)` | — | Set insert enable of trackName |
| `GetGlobalInsertEnabled(trackName: string)` | boolean | Get insert enable of trackName |
| `SetInsertEnabled(trackName: string, slot: integer, enabled: boolean)` | — | Set enable state of insert in slot of trackName |
| `GetInsertEnabled(trackName: string, slot: integer)` | boolean | Get enable state of insert in slot of trackName |
| `ResetTrackChannelStrip(trackName: string)` | — | Reset the tracks channel strip to it's default state |

[↑ Back to contents](#contents)

## `mpc.tracks.currentTrack`

The currently selected track.

Child object: `currentInstrument`. These properties always refer to whichever track is currently selected, so listeners do not need rebinding when the selection changes.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Name` | property | string | read/write | The name of the currently selected track. Writeable. |
| `Colour` | property | integer | read-only | The colour of the currently selected track. Read-only. |
| `Type` | property | string | read-only | The type of the currently selected track. Read-only. |
| `Volume` | property | number | read/write | The volume level of the currently selected track as a linear value from 0.0 - 1.0, corresponding to fader position. |
| `VolumeDB` | property | number | read-only | The volume level of the currently selected track in decibels, if applicable. Uses 'square with boost' fader law. -100 indicates -INF DB. For MIDI and CV tracks, this will always be 0. Read-only. |
| `PluginPresetName` | property | string | read-only | The name of the currently selected track's current plugin preset. If the current track is not a plugin track, this will be an empty string. Read-only. |
| `PluginPresetIndex` | property | integer | read/write | The index of the currently selected track's current plugin preset. If the current track is not a plugin track, this will always be 0. Writeable. Out-of-bounds writes will be clamped to the valid preset index range. |
| `Index` | property | integer | read-only | The index of the currently selected track in the pool of all tracks; if the current track is a non-master track, this will be the standard track index. If the current track is a master track this will be the total number of normal tracks + the index of the track in the master track pool. |

| Function | Returns | Description |
| --- | --- | --- |
| `Next()` | — | Sets the current track to the next track, if available. No-op if not. |
| `Previous()` | — | Sets the current track to the previous track, if available. No-op if not. |
| `NextPluginPreset()` | — | Sets the plugin preset for the current track to the next available preset, if the current track is a plugin track. |
| `PrevPluginPreset()` | — | Sets the plugin preset for the current track to the previous available preset, if the current track is a plugin track. |
| `GetPluginPresetNamePreview(presetIndex: integer)` | string | Returns the name of the plugin preset at the given index on the current track's current plugin. Preset index will be clamped to valid range. If the current track is not a plugin track, always returns an empty string. |

[↑ Back to contents](#contents)

## `mpc.tracks.currentTrack.currentInstrument`

The currently selected instrument of the current track, if applicable.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Volume` | property | number | read/write | The volume of the current track's current instrument, if applicable, as a float between 0.0 and 1.0 representing fader position. |
| `VolumeDB` | property | number | read-only | The volume of the current track's current instrument, if applicable, in DB. Uses 'square with boost' fader law. -100 indicates -INF DB. Read-only. |
| `Pan` | property | number | read/write | The pan state of the current track's current instrument, if applicable, as a float between 0.0 and 1.0. L = 0.0, R = 1.0, Centre = 0.5. |
| `Index` | property | integer | read-only | The index of the currently selected instrument |

[↑ Back to contents](#contents)

## `mpc.tracks.normalTracks` / `mpc.tracks.masterTracks`

Indexed collections of track property objects. `normalTracks` holds the ordinary tracks; `masterTracks` holds the master-section tracks (the official scripts test their `Type` against `"Output"`, `"Send"` and `"Submix"`).

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Count` | property | integer | read-only | The current number of tracks in the pool. |

`normalTracks[index]` / `masterTracks[index]` (zero-based) each have:

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Volume` | property | number | read/write | The volume level of the track as a linear value from 0.0 - 1.0, corresponding to fader position. |
| `VolumeDB` | property | number | read-only | The volume level of the track in decibels, if applicable. -100 indicates -INF dB. For MIDI and CV tracks, this will always be 0. |
| `Pan` | property | number | read/write | The pan value for the track. 0.0 - 0.5 corresponds to L and 0.5 - 1.0 corresponds to R, with 0.5 being centre. |
| `Colour` | property | integer | see note | The colour of the track as an int ARGB value. |
| `Mute` | property | boolean | read/write | The mute state of the track. |
| `Solo` | property | boolean | read/write | The solo state of the track. |
| `RecArm` | property | boolean | read/write | The rec-arm state of the track. |
| `Type` | property | string | read-only | The type of the track. |
| `Name` | property | string | read/write | The name of the track. |
| `Send1`, `Send2`, `Send3`, `Send4` | property | number | read/write | The level of the given send for the track, as a linear value from 0.0 - 1.0, corresponding to fader position. |

Notes:

- 128 slots (indices 0-127) exist in each collection at all times, whether or not a track currently occupies the slot. Indexing a slot at or beyond `Count.value` does not raise an error, but there is no track behind it, so always compare against `Count.value` first.
- `Colour` is described by MPC as read-only, although it is declared as a settable property. Treat it as read-only.

`Type` is one of `"Drum"`, `"Keygroup"`, `"Clip"`, `"Plugin"`, `"MIDI"`, `"CV"`, `"Audio"`,
`"Send"`, `"Submix"`, `"Output"` and `"Input"`. An empty slot reports `"Drum"`.

[↑ Back to contents](#contents)

## `mpc.engineMode`

Current mode and popup.

Mode and popup names are strings. All of them are listed in [Mode and popup names](#mode-and-popup-names). `RequestModeChange` accepts a popup name as well as a mode name, and opens the popup.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `CurrentMode` | property | string | read-only | The name of the current mode. |
| `CurrentPopup` | property | string | read-only | The name of the current popup, or `"No Popup"` if there is none. |

| Function | Returns | Description |
| --- | --- | --- |
| `RequestModeChange(modeName: string)` | — | Request a mode change to the specified mode. This may fail if the specified mode does not exist, or it is not permitted to enter said mode given the current state of the application |

[↑ Back to contents](#contents)

## `mpc.commandManager`

Undo history.

| Function | Returns | Description |
| --- | --- | --- |
| `Undo()` | *not specified* | Undoes the last undoable command |
| `Redo()` | *not specified* | Redoes the last undoable command |
| `CanUndo()` | boolean | Returns true if we can undo |
| `CanRedo()` | boolean | Returns true if we can redo |
| `UndoToIndex(index: integer)` | — | Set the undo history to the index |
| `NumCommands()` | integer | Return the number of undoable commands in the history |
| `Reset()` | — | Clears all commands from the history |

[↑ Back to contents](#contents)

## `mpc.ui`

User-interface feedback.

Child object: `popups`.

The official scripts call `ShowTUIFeedback` with a single string argument, e.g. `mpc.ui.ShowTUIFeedback("My Controller: Bank 2")`.

| Function | Returns | Description |
| --- | --- | --- |
| `ShowTUIFeedback(primary: string, secondary: string)` | — | Shows the given primary and secondary messages as TUI feedback. |

[↑ Back to contents](#contents)

## `mpc.ui.popups`

Popups.

| Function | Returns | Description |
| --- | --- | --- |
| `GetButtons()` | array of string | Returns the names of the available buttons to press |
| `PushButton(buttonName: string)` | boolean | Pushes the button; returns true on success |
| `ShowInfoPopup(title: string, content: string, url: string)` | — | Shows a simple popup with a title, some information, an optional link, and an 'OK' button. |
| `CloseCurrentPopup()` | — | Closes the currently displayed popup, if one is open. |

[↑ Back to contents](#contents)

## `mpc.features`

Feature availability flags.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `EnvelopeFollowersFeatureEnabled` | property | boolean | read-only | Whether the envelopeFollowersFeatureEnabledWrapper feature is available |
| `EnhancedKeygroupsFeatureEnabled` | property | boolean | read-only | Whether the enhancedKeygroupsFeatureEnabledWrapper feature is available |
| `CVModulationFeatureEnabled` | property | boolean | read-only | Whether the cvModulationFeatureEnabledWrapper feature is available |
| `SuperWarpFeatureEnabled` | property | boolean | read-only | Whether the superWarpFeatureEnabledWrapper feature is available |
| `UseClipWorkflow` | property | boolean | read-only | Whether the useClipWorkflowWrapper feature is available |

[↑ Back to contents](#contents)

## `mpc.clipMatrixAperture`

The main MPC view window onto the clip matrix (the one shown on the MPC's own UI). All positions are zero-based.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `OriginX` | property | integer | read-only | The current X origin of this aperture |
| `OriginY` | property | integer | read-only | The current Y origin of this aperture |
| `CanMoveLeft` | property | boolean | read-only | Whether this aperture can currently move left |
| `CanMoveRight` | property | boolean | read-only | Whether this aperture can currently move right |
| `CanMoveUp` | property | boolean | read-only | Whether this aperture can currently move up |
| `CanMoveDown` | property | boolean | read-only | Whether this aperture can currently move down |

| Function | Returns | Description |
| --- | --- | --- |
| `GetColumns()` | integer | Returns the number of local columns in the aperture. |
| `GetRows()` | integer | Returns the number of local rows in the aperture. |
| `GetGlobalColumns()` | integer | Returns the number of columns in the global matrix, i.e. the matrix into which this aperture is a window. |
| `GetGlobalRows()` | integer | Returns the number of rows in the global matrix, i.e. the matrix into which this aperture is a window. |
| `SetGlobalColumns(columns: integer)` | — | Set the number of columns in the global matrix, i.e. the matrix into which this aperture is a window. |
| `SetGlobalRows(rows: integer)` | — | Set the number of rows in the global matrix, i.e. the matrix into which this aperture is a window. |
| `SetMinX(minX: integer)` | — | Set the minimum X origin position, relative to the origin of the global matrix. |
| `SetMinY(minY: integer)` | — | Set the minimum Y origin position, relative to the origin of the global matrix. |
| `GetFollowOffsetX()` | integer | Get the horizontal offset at which this aperture should follow the followed aperture, if any exists. |
| `GetFollowOffsetY()` | integer | Get the vertical offset at which this aperture should follow the followed aperture, if any exists. |
| `SetFollowOffsetX(offsetX: integer)` | — | Set the horizontal offset at which this aperture should follow the followed aperture, if any exists. |
| `SetFollowOffsetY(offsetY: integer)` | — | Set the vertical offset at which this aperture should follow the followed aperture, if any exists. |
| `MoveTo(x: integer, y: integer)` | — | Move the aperture to the specified position, relative to the global matrix. |
| `MoveToColumn(column: integer)` | — | Move the aperture to the specified column, relative to the global matrix. |
| `MoveToRow(row: integer)` | — | Moves the aperture to the specified row, relative to the global matrix. |
| `MoveLeft(amount: integer)` | — | Moves the aperture left within the global matrix by the specified amount, if possible. |
| `MoveRight(amount: integer)` | — | Moves the aperture right within the global matrix by the specified amount, if possible. |
| `MoveUp(amount: integer)` | — | Moves the aperture up within the global matrix by the specified amount, if possible. |
| `MoveDown(amount: integer)` | — | Moves the aperture down within the global matrix by the specified amount, if possible. |
| `BankLeft(amount: integer)` | — | Banks the aperture left within the global matrix, i.e. moves the aperture left by its width. |
| `BankRight(amount: integer)` | — | Banks the aperture right within the global matrix, i.e. moves the aperture right by its width. |
| `BankUp(amount: integer)` | — | Banks the aperture up within the global matrix, i.e. moves the aperture up by its height) |
| `BankDown(amount: integer)` | — | Banks the aperture down within the global matrix, i.e. moves the aperture down by its height) |
| `IsVisibleColumn(index: integer)` | boolean | Rerturns true if the specified global column is visible in this aperture, false otherwise. |
| `IsVisibleRow(index: integer)` | boolean | Rerturns true if the specified global row is visible in this aperture, false otherwise. |
| `IsVisible(x: integer, y: integer)` | boolean | Rerturns true if the specified global position is visible in this aperture, false otherwise. |
| `ToLocalColumn(globalIndex: integer)` | integer | Converts a global column index to a local column index. Returns -1 if the column does not fall within this aperture. |
| `ToLocalRow(globalIndex: integer)` | integer | Converts a global row index to a local row index. Returns -1 if the row does not fall within this aperture. |
| `ToGlobalColumn(localIndex: integer)` | integer | Converts a local column index to a global column index. |
| `ToGlobalRow(localIndex: integer)` | integer | Converts a local row index to a global row index. |

[↑ Back to contents](#contents)

## `mpc.clipMatrix` / `mpc.masterClipMatrix`

The clip matrix for normal tracks (`clipMatrix`) and for master-section tracks (`masterClipMatrix`). Both objects have the same members. Tracks, rows and clips are zero-based.

Child object: `selectedClip`, which has a single child `events` (see below).

| Function | Returns | Description |
| --- | --- | --- |
| `CreateClip(column: integer, row: integer)` | — | Create a clip in an empty slot |
| `HasClip(column: integer, row: integer)` | boolean | Is there a clip at these coordinates? |
| `SelectClip(column: integer, row: integer)` | — | Select a clip slot |
| `DeleteClip(column: integer, row: integer)` | — | Delete a clip |
| `EditClip(column: integer, row: integer)` | — | Open the Edit Dialog for a clip |
| `CopyClip(fromColumn: integer, fromRow: integer, toColumn: integer, toRow: integer)` | — | Copy a clip into another slot |
| `TriggerClip(column: integer, row: integer)` | — | Trigger a clip |
| `FlattenClip(column: integer, row: integer)` | — | Flatten an Audio clips. The clip must to be selected first |
| `FlattenClipElastique(column: integer, row: integer)` | — | Flatten an audio clip, applying its time-stretch. The clip must be selected first |
| `GetClipColour(column: integer, row: integer)` | integer | Get the colour of a clip in argb |
| `GetClipName(column: integer, row: integer)` | string | Get the name of a clip |
| `SetClipName(column: integer, row: integer, name: string)` | — | Set the name of a clip |
| `SetClipStart(column: integer, row: integer, startPosition: integer)` | — | Set the clip's start position in pulses |
| `SetClipEnd(column: integer, row: integer, endPosition: integer)` | — | Set the clip's end position in pulses |
| `SetClipLoopStart(column: integer, row: integer, loopStartPosition: integer)` | — | Set the clip's loop start position in pulses |
| `SetClipLoopEnd(column: integer, row: integer, loopEndPosition: integer)` | — | Set the clip's loop end position in pulses |
| `ClipIsPlaying(column: integer, row: integer)` | boolean | Return if a clip is playing |
| `ClipIsRecording(column: integer, row: integer)` | boolean | Return if a clip is recording |
| `ClipIsStopped(column: integer, row: integer)` | boolean | Return if a clip is stopped |
| `AllClipsStopped()` | boolean | Return if all clips are stopped |
| `StopAllClips()` | — | Stop playback of all clips |
| `CreateDrumTrack()` | — | Create a Drum Track |
| `CreateAudioTrack()` | — | Create an Audio Track |
| `CreatePluginTrack()` | — | Create a Plugin Track |
| `CreateKeygroupTrack()` | — | Create a Keygroup Track |
| `CreateMidiTrack()` | — | Create a Midi Track |
| `CreateCVTrack()` | — | Create a CV Track |
| `SelectTrack(trackIndex: integer)` | — | Select a track |
| `DeleteTrack(trackIndex: integer)` | — | Delete a track |
| `EditTrack(trackIndex: integer)` | — | Open the Edit Dialog for a track |
| `CopyTrack(fromIndex: integer, toIndex: integer)` | — | Copy a track into another track slot |
| `StopTrackClips(trackIndex: integer)` | — | Stop playback of a track's clips |
| `GetTrackColour(trackIndex: integer)` | integer | Get the colour of a track in argb |
| `GetTrackName(trackIndex: integer)` | string | Get the name of a track |
| `SetTrackName(trackIndex: integer, name: string)` | — | Set the name of a track |
| `TrackIsPlaying(trackIndex: integer)` | boolean | Return if a track is playing |
| `TrackIsRecording(trackIndex: integer)` | boolean | Return if a track is recording |
| `TrackIsStopped(trackIndex: integer)` | boolean | Return if a track is stopped |
| `SelectRow(rowIndex: integer)` | — | Select a row |
| `ClearRow(rowIndex: integer)` | — | Clear the contents of a row |
| `DeleteRow(rowIndex: integer)` | — | Delete a row |
| `InsertRows(rowIndex: integer, numRows: integer)` | — | Insert a number of blank rows |
| `InsertRowAndCapture(rowIndex: integer)` | — | Inserts a row capturing the contents of the previous row |
| `CopyRow(fromIndex: integer, toIndex: integer)` | — | Copy a track into another slot |
| `TriggerRow(rowIndex: integer)` | — | Trigger a row of clips |
| `TriggerArrangeTrack(trackIndex: integer)` | — | Trigger the Arrangement of a track |
| `SetRowColour(rowIndex: integer, colour: integer)` | — | Assign an argb colour to a clip row |
| `SetRowTempoTrigger(rowIndex: integer, tempo: number)` | — | Set up a tempo trigger for a clip row |
| `GetSelectedClipColumn()` | integer | Get the column index of the current selected clip. |
| `GetSelectedClipRow()` | integer | Get the row index of the current selected clip. |
| `GetColumns()` | integer | Get the number of columns in the clip matrix. |
| `GetRows()` | integer | Get the number of rows in the clip matrix. |

[↑ Back to contents](#contents)

## `mpc.clipMatrix.selectedClip.events` / `mpc.currentSequence.events`

The event list of the selected clip, or of the current sequence. Both objects have the same members.

| Function | Returns | Description |
| --- | --- | --- |
| `CreateNoteEvent(note: integer, timeCode: integer, velocity: number, length: integer, probability: integer)` | string | Creates a note sequence event and encodes it into a string for later use |
| `CreateAudioEvent(samplePath: string, timeCode: integer)` | string | Creates an audio sequence event and encodes it into a string for later use |
| `CreateTrackAutomationEvent(paramIndex: integer, paramName: string, timeCode: integer, value: number)` | string | Creates a track automation event and encodes it into a string for later use |
| `CreateProgramAutomationEvent(paramIndex: integer, paramName: string, timeCode: integer, value: number)` | string | Creates a program automation event and encodes it into a string for later use |
| `CreateInstrumentAutomationEvent(instrumentIndex: integer, paramIndex: integer, paramName: string, timeCode: integer, value: number)` | string | Creates a program automation event and encodes it into a string for later use |
| `CreateSequenceTempoChangeEvent(timeCode: integer, bpm: number)` | string | Creates a sequence tempo change event and encodes it into a string for later use |
| `DeleteEvent(encodedEvent: string)` | — | Deletes a previously inserted sequence event |
| `GetSize()` | integer | Returns the size of the sequence's event list |
| `GetAudioEventAtTime(time: integer)` | string | Returns the encoded audio event at the given time or an empty string if none |
| `MoveEvent(encodedEvent: string, newPosition: integer)` | string | Moves the event without altering its length. newPosition param is the events new start point in pulses. Returns the moved event |
| `SetEventStart(encodedEvent: string, newStart: integer)` | string | Modifies the events start, altering its length. newStart param is the events new start point in pulses. Returns the modified event |
| `SetEventEnd(encodedEvent: string, newEnd: integer)` | string | Modifies the events end, altering its length. newEnd param is the events new end point in pulses. Returns the modified event |
| `SplitEvents(into: integer, onlySelectedEvents: boolean)` | — | Splits the desired events |
| `SetAudioMute(encodedEvent: string, mute: boolean)` | string | Toggle audio event mute on/off. mute param is a boolean. Returns the modified event |
| `SetAudioVolume(encodedEvent: string, volume: number)` | string | Set audio event volume. volume param is a normalised float. Returns the modified event |
| `SetAudioReverse(encodedEvent: string, reverse: boolean)` | string | Toggle audio event reverse. reverse param is a boolean. Returns the modified event |
| `SetAudioFadeIn(encodedEvent: string, fadeIn: integer)` | string | Set audio event Fade In. fadeIn param is specified in milliseconds. Returns the modified event |
| `SetAudioFadeOut(encodedEvent: string, fadeOut: integer)` | string | Set audio event Fade Out;. fadeOut param is specified in milliseconds. Returns the modified event |
| `SetAudioWarpEnabled(encodedEvent: string, warpEnabled: boolean)` | string | Toggle audio event warpEnabled. warpEnabled param is a boolean. Returns the modified event |
| `SetEventTempo(encodedEvent: string, tempo: number)` | string | Set an events tempo (valid for audio and sequence tempo events). tempo param is specified in BPM. Returns the modified event |
| `SetAudioCoarseTune(encodedEvent: string, coarseTune: integer)` | string | Set audio event Coarse Tune. coarseTune param is specified in Semitones. Returns the modified event |
| `SetAudioFineTune(encodedEvent: string, fineTune: integer)` | string | Set audio event fineTune. fineTune param is specified in Cents. Returns the modified event |
| `SetNote(encodedEvent: string, note: integer)` | string | Set the note events note. note param is the notes index. Returns the modifed event |
| `SetNoteVelocity(encodedEvent: string, velocity: number)` | string | Set the note events velocity. velocity param is a normalised float. Returns the modifed event |
| `SetNoteOnModifier(encodedEvent: string, modifier: string, value: number)` | string | Set the note on modifier for this event. modifier param is a string with the params name, value param is a normalised float. Returns the modifed event |
| `SetNoteRatchet(encodedEvent: string, ratchet: integer)` | string | Set the note events ratchet value. ratchet param is an int between 1 and 8. Returns the modifed event |
| `SetAutomationValue(encodedEvent: string, value: number)` | string | Set the automation events value. value is a normalised float. Returns the modifed event |

[↑ Back to contents](#contents)

## `mpc.currentSequence`

The current sequence.

Child object: `events` (see above).

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `GetBPM()` | accessor function | number | see `SetBPM(bpm)` below | The current sequence's tempo in beats per minute |

| Function | Returns | Description |
| --- | --- | --- |
| `SetBPM(bpm: number)` | — | Sets the current sequences BPM |
| `SetCurrentSequence(index: integer)` | — | Sets the current sequence by index |

[↑ Back to contents](#contents)

## `mpc.song`

The current song.

| Function | Returns | Description |
| --- | --- | --- |
| `SetCurrentSong(songIndex: integer)` | — | Set the current song by index |
| `SetName(name: string)` | — | Set the current songs name |
| `PushStep(sequenceIndex: integer, repeats: integer)` | — | Adds a new step to the end of the song |
| `InsertStep(stepIndex: integer, sequenceIndex: integer, repeats: integer)` | — | Adds a new step to the song at the given index |
| `DeleteStep(stepIndex: integer)` | — | Deletes the step at the given index from the current song |
| `ModifySequence(stepIndex: integer, sequenceIndex: integer)` | — | Change the sequence played by the given step |
| `ModifyRepeats(stepIndex: integer, repeats: integer)` | — | Change the number of repeats for the given step |
| `Clear()` | — | Clears all the steps from the current song |

[↑ Back to contents](#contents)

## `mpc.samples`

The project's sample pool.

| Function | Returns | Description |
| --- | --- | --- |
| `AddSample(filePath: string, name: string)` | — | Loads the file and adds it to the pool under the given name |
| `RemoveSample(name: string)` | boolean | Removes the named sample from the pool |
| `RemoveAll()` | — | Removes all samples from the pool |
| `GetSampleNames()` | table of strings | The names of all samples in the pool |
| `GetSampleMetadata(name: string)` | table | The metadata of the named sample |

[↑ Back to contents](#contents)

## `mpc.exporter`

Audio export.

| Function | Returns | Description |
| --- | --- | --- |
| `ExportClip(path: string, trackName: string, clipIndex: integer, exportSettings)` | — | Exports the clip at `clipIndex` on the named track. Raises an error if there is no track with that name. |
| `ExportSequence(path: string, sequenceIndex: integer, exportSettings)` | — | Exports the sequence at `sequenceIndex` |
| `ExportSong(path: string, songIndex: integer, exportSettings)` | — | Exports the song at `songIndex` |

In MPC 3.11 `exportSettings` is ignored: every export is 16-bit, 44.1 kHz, with no tail. Relative
paths are resolved against the scripting working directory; use absolute paths.

[↑ Back to contents](#contents)

## `mpc.filesystem`

File access. Relative paths are resolved against the scripting working directory; use absolute
paths.

| Function | Returns | Description |
| --- | --- | --- |
| `Delete(path: string)` | boolean | Permanently deletes a file, or a folder and everything in it |
| `Write(path: string, data: string, mode: string)` | boolean | Writes `data` to the file. A `mode` containing `a` appends; anything else replaces the file. |
| `Read(path: string)` | data | The file's contents. Raises an error if the file cannot be opened. Whitespace bytes (spaces, tabs, line breaks) are dropped, so do not use it for text whose layout matters. |
| `FileSizeMB(path: string)` | number | The file's size in megabytes, or 0 if it does not exist |

[↑ Back to contents](#contents)

## `mpc.engine`

Application-level information and control.

| Function | Returns | Description |
| --- | --- | --- |
| `Version()` | string | The full MPC version number |
| `GetProduct()` | string | An internal identifier for the software build. Do not rely on its value. |
| `GetHardwareProduct()` | string | An internal identifier for the hardware. Do not rely on its value. |
| `SetUserSetting(key: string, value: string)` | — | Writes a user setting and reloads MPC's settings |
| `SyncThreads()` | — | Waits until MPC has processed the commands sent so far |
| `Quit()` | — | Shuts MPC down without asking |

[↑ Back to contents](#contents)

## `mpc.tui`

Touch-UI pointer simulation, in screen coordinates.

| Function | Returns | Description |
| --- | --- | --- |
| `MouseDown(x: integer, y: integer)` | — | Presses at x, y |
| `MouseUp(x: integer, y: integer)` | — | Releases at x, y |
| `MouseDrag(x: integer, y: integer)` | — | Drags to x, y |
| `Open()` | — | Opens the touch-UI window. Desktop only. |

[↑ Back to contents](#contents)

## `mpc.controlSurface`

The MPC hardware control surface.

Child objects: `pads`, `qlinks`, `stepSequencer`, `touchStrip`, `dataDial`, and one object per [hardware button](#mpccontrolsurfacebutton--mpcforcebutton).

Most functions on these child objects *simulate* a user operating MPC's own hardware (they exist mainly for test automation). A controller script normally routes MIDI with `<deviceName>.mappings` instead, and uses this object for its readable state: `pads.CurrentBank`, `pads[index].Colour`, `qlinks[index]` properties and `qlinks.CurrentMode`.

| Function | Returns | Description |
| --- | --- | --- |
| `GetAttachedDevice()` | string | Returns the name of the device attached.  Blank if no device attached |

[↑ Back to contents](#contents)

## `mpc.controlSurface.<button>` / `mpc.force.<button>`

Every hardware button is an object with the functions below, which simulate the user operating that button.

`mpc.controlSurface` button names: `main`, `menu`, `sampler`, `programEdit`, `programMixer`, `seqEdit`, `sampleEdit`, `song`, `stepSeq`, `nextSeq`, `trackMute`, `padAssign`, `project`, `noFilter`, `sequence`, `program`, `sample`, `fullLevel`, `browser`, `save`, `undo`, `copy`, `noteRepeat`, `window`, `sixteenLevel`, `padMixer`, `trackMixer`, `xyfx`, `padPerform`, `shift`, `tapTempo`, `inc`, `dec`, `cursorLeft`, `cursorRight`, `cursorUp`, `cursorDown`, `cursorCentre`, `record`, `overdub`, `stop`, `play`, `playStart`, `stepBack`, `stepForward`, `locate`, `barBack`, `barForward`, `erase`, `emulation`, `plusMinus`, `enter`, `fKey1`, `fKey2`, `fKey3`, `fKey4`, `fKey5`, `fKey6`, `bank1`, `bank2`, `bank3`, `bank4`, `keypad1`, `keypad2`, `keypad3`, `keypad4`, `keypad5`, `keypad6`, `keypad7`, `keypad8`, `keypad9`, `keypad10`, `tc`, `mix`, `mute`, `tracks`, `outputs`, `returns`, `submixes`, `trackDec`, `trackInc`, `qlink`, `trackFx`, `usbSelect`, `prePost`, `favourites`, `matrix`, `stem`, `chop`, `stepSeqAudition`, `padMute`, `trackSelect`, `programSelect`, `sampleSelect`, `sampleStart`, `sampleEnd`, `tune`, `mode`, `quantizeApply`, `tcOnOff`, `zoom`, `acvfStrip`, `arrange`, `loopOn`, `micSpeaker`, `recordToArrange`, `metronome`, `arp`, `arpLatch`, `octDown`, `octUp`, `chord`, `acvmMute`, `acvmMix`, `strip`, `touchFX`, `sounds`, `grid`, `keyboardControl`, `stepSeqSet`, `stepSeqPrev`, `stepSeqNext`

`mpc.force` button names: `menu`, `play`, `stop`, `record`, `undo`, `load`, `save`, `matrix`, `clip`, `mixer`, `shift`, `navigate`, `inc`, `dec`, `assignA`, `assignB`, `master`, `stopAll`, `qlink`, `launch`, `note`, `stepSeq`, `select`, `edit`, `copy`, `delete`, `arp`, `tap`, `mute`, `solo`, `recArm`, `clipStop`, `cursorLeft`, `cursorRight`, `cursorUp`, `cursorDown`, `trackSelect1`, `trackSelect2`, `trackSelect3`, `trackSelect4`, `trackSelect5`, `trackSelect6`, `trackSelect7`, `trackSelect8`, `trackAssign1`, `trackAssign2`, `trackAssign3`, `trackAssign4`, `trackAssign5`, `trackAssign6`, `trackAssign7`, `trackAssign8`, `rowLaunch1`, `rowLaunch2`, `rowLaunch3`, `rowLaunch4`, `rowLaunch5`, `rowLaunch6`, `rowLaunch7`, `rowLaunch8`

Which of these have any effect depends on the MPC model.

| Function | Returns | Description |
| --- | --- | --- |
| `Hold()` | — | Keeps the button held down until release is called.  Make sure to call release! |
| `Release()` | — | Releases the held button |
| `Press()` | — | Single press and release of the button |
| `DoublePress()` | — | Double press and release of the button |

[↑ Back to contents](#contents)

## `mpc.controlSurface.pads`

The MPC pads.

Child objects: `pads[index]` and `pads.virtual[index]` (see below).

> [!NOTE]
> Unlike the rest of the interface, these functions number pads from **1**. The
> functions that work within the current bank take 1-16. The `…Virtual` functions,
> `IsPadVisible`, `EnsurePadVisible`, `LightRGBColor` and `LightBrightness` take 1-128 across all
> eight banks (MPC's built-in help says 1 - 64). `LastHitPad()` also returns a pad number counted
> from 1.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `CurrentBank` | property | integer | read/write | The currently selected MPC pad bank. Writeable. |

| Function | Returns | Description |
| --- | --- | --- |
| `Tap(pad: integer)` | — | Single tap of pad  1 - 16 within current bank |
| `Press(pad: integer, velocity: number)` | — | Press and hold pad with velocity within current bank |
| `Release(pad: integer)` | — | Release pad within current bank |
| `TapVirtual(pad: integer)` | — | Single tap of pad 1 - 128 |
| `PressVirtual(pad: integer, velocity: number)` | — | Press and hold pad with velocity |
| `ReleaseVirtual(pad: integer)` | — | Release pad |
| `ReleaseAll()` | — | Release all pads |
| `IsPadVisible(pad: integer)` | boolean | Return true if pad is visible on the control surface |
| `EnsurePadVisible(pad: integer)` | — | Change bank to make pad visible on the control surface |
| `IsPressed(pad: integer)` | boolean | Return true if pad 1 - 16 in current bank is pressed |
| `Velocity(pad: integer)` | number | Return float velocity of pad 1 - 16 in current bank |
| `LastHitPad()` | integer | Returns the int index of the last hit pad |
| `IsPressedVirtual(pad: integer)` | boolean | Return true if pad 1 - 128 is pressed |
| `VelocityVirtual(pad: integer)` | number | Return float velocity of pad 1 - 128 |
| `LightRGBColor(pad: integer)` | string | Return RGB colour hex string of pad 1 - 128 |
| `LightBrightness(pad: integer)` | number | Return float brightness (between 0 and 1) of pad 1 - 128 |

[↑ Back to contents](#contents)

## `mpc.controlSurface.pads[index]` / `mpc.controlSurface.pads.virtual[index]`

`pads[index]` describes the physical pad at zero-based position `index` (whatever bank is selected). `pads.virtual[index]` describes the pad at zero-based `index` across all pad banks.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `Colour` | property | integer | read-only | The current colour of the physical MPC pad at this index |

[↑ Back to contents](#contents)

## `mpc.controlSurface.qlinks` / `mpc.force.qlinks`

The Q-Link knobs.

Child objects: `qlinks[index]`. MPC 3.11 has no member for reading or setting the Q-Link mode.

| Function | Returns | Description |
| --- | --- | --- |
| `GetNumQLinks()` | integer | Returns the number of available qlinks |

[↑ Back to contents](#contents)

## `mpc.controlSurface.qlinks[index]`

One Q-Link. `index` is zero-based (`qlinks[0]` is Q-Link 1); the number of entries is `GetNumQLinks()`.

| Member | Kind | Type | Access | Description |
| --- | --- | --- | --- | --- |
| `TargetName` | property | string | read-only | The name of the target of the given qlink i.e. the value or macro that this qlink is currently controlling. Read-only. |
| `ValueString` | property | string | read-only | The current value of the qlink, formatted for UI display. Read-only. |

| Function | Returns | Description |
| --- | --- | --- |
| `Touch()` | — | A single, instantaneous, on/off touch of the knob |
| `Twist(delta: integer, fineAdjust: boolean)` | — | Rotate qlink position by a delta amount from -127 to 127, with optional fine adjust. |
| `SetPosition(position: integer)` | — | Between 0-127. Set the Q-Link to the given knob position. |
| `GetPosition()` | integer | Returns the knob position of qlink from 0-127 |
| `SetValue(value: number)` | — | Set target value using an un-normalised float. |
| `GetValue()` | number | Get target value as an un-normalised float |

[↑ Back to contents](#contents)

## `mpc.controlSurface.stepSequencer`

The MPC step sequencer buttons.

| Function | Returns | Description |
| --- | --- | --- |
| `GetCurrentMode()` | string | Get the current step sequencer mode name |
| `Tap(button: integer)` | — | Single tap of button 1 - 16 |
| `Press(button: integer)` | — | Press and hold a button |
| `Release(button: integer)` | — | Release and hold a button |
| `IsPressed(button: integer)` | boolean or nil | Check whether a button is pressed |
| `LightRGBColour(button: integer)` | string or nil | Return RGB colour hex string of button 1 - 16 |
| `LightBrightness(button: integer)` | number or nil | Return float brightness (between 0 and 1) of button 1 - 16 |

[↑ Back to contents](#contents)

## `mpc.controlSurface.touchStrip`

The touch strip.

| Function | Returns | Description |
| --- | --- | --- |
| `Hold(where: number)` | — | Keeps the strip held down indefinitely |
| `Move(where: number)` | — | Move the finger on the strip |
| `Release()` | — | Releases the strip |

[↑ Back to contents](#contents)

## `mpc.controlSurface.dataDial` / `mpc.force.dataDial`

The data dial.

| Function | Returns | Description |
| --- | --- | --- |
| `Hold()` | — | Keep the data dial held down indefinitely |
| `Release()` | — | Release the data dial press |
| `Press()` | — | Single press and release of the data dial |
| `DoublePress()` | — | Double press and release of the data dial |
| `Twist(delta: integer)` | — | Rotate data dial position by delta amount |

[↑ Back to contents](#contents)

## `mpc.force`

The Force hardware control surface.

Child objects: `pads`, `qlinks`, `dataDial`, `crossfader`, and one object per [hardware button](#mpccontrolsurfacebutton--mpcforcebutton). The same caveat as for `mpc.controlSurface` applies: these functions simulate the hardware.

[↑ Back to contents](#contents)

## `mpc.force.pads`

The Force pads.

| Function | Returns | Description |
| --- | --- | --- |
| `Tap(pad: integer)` | — | Single tap of pad |
| `Press(pad: integer, velocity: number)` | — | Press and hold pad with velocity |
| `Release(pad: integer)` | — | Release pad |
| `ReleaseAll()` | — | Release all pads |
| `IsPressed(pad: integer)` | boolean | Return true if pad if pressed |
| `Velocity(pad: integer)` | number | Return float velocity of pad |
| `LastHitPad()` | integer | Returns the int index of the last hit pad |

[↑ Back to contents](#contents)

## `mpc.force.crossfader`

The crossfader.

| Function | Returns | Description |
| --- | --- | --- |
| `Move(position: number)` | — | Move the crossfader to position |

[↑ Back to contents](#contents)

---

## Mode and popup names

These are the names `mpc.engineMode` reports in `CurrentMode` and `CurrentPopup`, and accepts in
`RequestModeChange`. Write them exactly as shown, including capitalisation and spelling.

Not every name exists in every product: a few modes and popups are only on standalone, only on
desktop, or need an enhancement switched on. `RequestModeChange` does nothing if the name is
unknown, if the running MPC does not have that mode, or if MPC's current state does not allow the
change.

**Modes:** `"Main Mode"`, `"Track Edit"`, `"Pad Mixer"`, `"Track Mixer"`, `"Track View"`, `"Next Sequence"`, `"Sampler"`, `"Sample Edit"`, `"Song"`, `"Arrange"`, `"Q-Link Edit"`, `"Fx Mode"`, `"Pad Mute"`, `"Track Mute"`, `"Step Sequencer"`, `"XYFX"`, `"Browser"`, `"Pad Color"`, `"List Edit"`, `"MIDI Control"`, `"MIDI Learn"`, `"Looper"`, `"Power On"`, `"New Project"`, `"Control"`, `"Startup Wizard"`, `"Activation"`, `"Clip Matrix"`, `"Navigate"`, `"Clip Editor"`, `"Grid View"`, `"Sounds"`, `"Key Ranges"`, `"Input"`, `"Developer"`.

**Popups:** `"MPC Dialogue"`, `"MPC Selection Popup"`, `"Sample Record Finish"`, `"Looper Export"`, `"Sample Record Slice Finish"`, `"Sample Assign"`, `"Load Sample To Audio Track"`, `"Sample Edit Select Function"`, `"Sample Edit Cue Play Mode"`, `"Sample Edit Chop Mode"`, `"Q-Links"`, `"TC"`, `"Click/Metro"`, `"Replace/Rename Program"`, `"Replace/Rename Sample"`, `"Progress"`, `"Erase"`, `"Mute TC"`, `"Sixteen Level"`, `"Sequence Edit Copy Bars"`, `"Sequence Edit Copy Events"`, `"Sequence Edit Copy Sequence"`, `"Sequence Edit Copy Track"`, `"Sequence Edit Delete Bars"`, `"Sequence Edit Insert Blank Bars"`, `"Sequence Edit Transpose"`, `"Convert To Sequence"`, `"Copy To Song"`, `"Locate"`, `"Convert Slices"`, `"Pad Copy"`, `"Sequence Window"`, `"Track Window"`, `"Plugin Select"`, `"Plugin Preset Select"`, `"Program Change"`, `"Fx Select"`, `"Loop"`, `"Plugin Track Warning"`, `"Set Browser Location"`, `"Insert Event"`, `"Paste Event"`, `"Custom Parameter"`, `"Edit Zones"`, `"Set Number Keygroups"`, `"Tune To BPM"`, `"Arpeggiator"`, `"New Plugin"`, `"Select Default Plugin"`, `"MIDI Grid Settings"`, `"List Edit Settings"`, `"Pad Delete"`, `"MPC Question"`, `"Edit MIDI Track"`, `"Edit Audio Track"`, `"Slice Split/Combine"`, `"Project"`, `"Follow Now"`, `"New Track"`, `"Row Settings"`, `"Bounce to Sample Selector"`, `"Bounce To Audio Selector"`, `"Detect Sample BPM"`, `"Resource Info"`, `"Slice Edit Properties"`, `"Flatten Pad"`, `"Pad Perform Settings"`, `"Tempo"`, `"Step Sequence Settings"`, `"Clip Launch Settings"`, `"Clip Defaults"`, `"Clip Settings"`, `"Track Settings"`, `"MPE Settings"`, `"Pitch to MIDI Settings"`, `"Sequence Settings"`, `"Mixer Settings"`, `"Audio Recorder"`, `"Crossfade Parameters"`, `"Macro Scenes"`, `"Insert Clip Row"`, `"Splice Settings"`, `"Sample Metadata Refresh"`, `"Merge Programs"`, `"Merge Tracks"`, `"Copy Pad"`, `"Undo History"`, `"Edit Pad Note Mapping"`, `"Audio Clip Export"`, `"MIDI Clip Export"`, `"All Clips Export"`, `"Ableton Control Settings"`, `"Ableton Live Set Export"`, `"Project Notes"`, `"Convert To Progression"`, `"Simplify Program"`, `"Keyboard Setup"`, `"Pad Perform"`, `"Track Select"`, `"Q-Link Select"`, `"Touch UI Screenshot"`, `"Note Roll"`, `"File Browse"`, `"Edit CV Drum Program Mapping"`, `"Sounds Page Settings"`, `"Track MIDI Events Filter"`, `"Touch Key Ranges Settings"`, `"Touch FX Settings"`, `"Touch Strip Notes Settings"`, `"Touch Strip Note Strum Settings"`, `"Touch Strip Project Mode Settings"`, `"Touch Strip Pitch Bend Settings"`, `"Track Mute Settings"`, `"Pad Mute Settings"`, `"Mode Selection"`, `"Tidy Events"`, `"Euclidean Event Generator"`, `"MIDI Monitor Filter"`, `"Add Track"`, `"Pad Dimensions"`, `"Save"`, `"Insert Effect Parameter Edit"`, `"Insert Effects List"`, `"Preferences"`, `"Audio Mixdown Export"`, `"Save Drum Pads as Stems"`, `"Credits"`, `"Mode Select"`, `"Midi Monitor"`, `"Help"`, `"Legal Info"`, `"Step Sequence Event Edit"`, `"Step Sequence Last Step"`, `"Step Sequence Step Edit"`, `"User Level"`, `"Track Edit"`, `"Clip Edit"`, `"Copy Arrangement To Clip"`, `"Copy Clip To Arrangment"`, `"Sequence Edit"`, `"Sequence Edit Time Signature"`.

With no popup open, `CurrentPopup` is `"No Popup"`.

A few names are used twice. `"Track Edit"` is both a mode and a popup, and `"Save"`,
`"Merge Tracks"` and `"Step Sequence Settings"` each name two different popups. Requesting one of
these opens the first match, which for `"Track Edit"` is the mode. `"Copy Clip To Arrangment"` is
spelt that way in MPC.

[↑ Back to contents](#contents)
