# Target controls (`Target_control`)

`Target_control` is the index of an MPC function. **The numbering is append-only:** new targets
are only ever added at the end, so existing numbers keep their meaning across software versions.
MPC ignores pairings whose index is at or above the number of targets it knows (121 in the current
software, indices 0–120), so maps written for a later version still load.

Columns:

- **Name in MPC**: the label shown in MPC's MIDI Learn list.
- **View**: the MIDI Learn list's VIEW filter that shows the target.
- **Signal**: what the target reacts to (see [Control types](mapping-behaviour.md#control-types-mapping_control)).
  **B** = button (pressed/released), **A** = absolute value 0–1 (control types 1–5),
  **S** = relative step (control types 6 and 7).
- **Desktop only**: the target is ignored on standalone hardware, because it controls part of the
  desktop window.
- **Not on Force**: the target is ignored when the software runs as Force.

"On press" means the action runs when the button signal turns on. "Follows the button" means the
setting is on while the button signal is on, so use control type `1` (Toggle Button) to latch it or
`2` (Momentary Button) to hold it.

## Pads, pad banks and Q-Links

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 0–15 | Pad 1 … Pad 16 | Pads | A | Strikes pad *n* of the current pad bank. The value is the velocity; 0 releases the pad. Index = pad number − 1. | | yes |
| 16–23 | Pad Bank A … Pad Bank H | Pad Banks | B | On press, selects pad bank A–H. Index 16 = A … 23 = H. | | yes |
| 24–39 | Q-Link 1 … Q-Link 16 | Q-Links | A or S | Moves Q-Link *n* (index − 23). Types 1–5 set its position; types 6–7 step it by the Q-Link's own increment. Touches the Q-Link, so its parameter is shown, for a short time after each message. | | |
| 40 | Q-Link Mode | Q-Links | A or S | Selects the Q-Link mode. Types 6–7 step through the modes; an absolute value selects a mode across the whole range (see note 1). | | |

## Transport and recording

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 41 | Play | Transport | B | On press: Play. | | |
| 42 | Stop | Transport | B | On press: Stop. | | |
| 43 | Play Start | Transport | B | On press: Play Start (play from the start). | | |
| 44 | Step Back | Transport | B | On press: step back. | | |
| 45 | Step Forward | Transport | B | On press: step forward. | | |
| 46 | Event Back | Transport | B | On press: move to the previous event. | | |
| 47 | Event Forward | Transport | B | On press: move to the next event. | | |
| 48 | Record | Transport | B | Follows the button: record-arms (Record) on, or off. The factory maps use type 1. | | |
| 49 | Record From Sequence Start | Transport | B | Follows the button: the "record from sequence start" option. | | |
| 50 | Overdub | Transport | B | Follows the button: overdub mode on or off. | | |
| 51 | Punch In | Transport | B | Follows the button: punch-in on or off. | | |
| 52 | Tap Tempo | Transport | B | On press: one tempo tap. | | |
| 53 | Global Automation | Transport | B | On press: steps the global automation state to the next setting. With the computer's Shift key held, the step can include Off. | | |
| 54 | Tempo Source | Transport | B | Unless the tempo is following external MIDI clock or a plugin host: follows the button, switching Master Tempo on (master tempo) or off (sequence tempo). | | |
| 55 | Main Volume | Transport | A or S | Sets the main output volume (absolute types), or steps it (types 6–7). | | |
| 56 | Metronome Enable | Transport | B | Follows the button: metronome on or off. | | |
| 57 | Time Correct | Transport | S only | Steps the Time Correct note value up or down, between 1 bar and 1/64T. Absolute types have no effect. | | |
| 58 | Swing | Transport | A or S | Sets the swing amount (absolute), or steps it by 5% (types 6–7). | | |
| 117 | Retrospective Record | Transport | B | Captures recently played notes into the sequence (Retrospective Record). Runs on **every** change of the button signal, so a momentary button (type 2 or 4) triggers it on press and again on release; use type 1 or 3. | | |

## Undo and sequence parameters

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 59 | Undo | Undo/Redo | B | On press: Undo. | | |
| 60 | Redo | Undo/Redo | B | On press: Redo. | | |
| 61 | Change Sequence | Sequence Parameters | A or S | Selects the current sequence: absolute values span all sequences; types 6–7 step to the previous or next one. | | yes |
| 62 | Change Track | Sequence Parameters | A or S | Selects the current track, as above, across all tracks. | | |
| 63 | Sequence Bars | Sequence Parameters | A or S | Sets the length of the current sequence in bars. Absolute values span 1–12600 bars, so a relative encoder (6–7, ±1 bar per step) is more practical. | | |
| 64 | Sequence Tempo | Sequence Parameters | A or S | Sets the current sequence's tempo: absolute values span 20–999 BPM; types 6–7 step it by 1 BPM. | | |
| 65 | Sequence Transpose | Sequence Parameters | A or S | Sets the current sequence's transposition: absolute values span −24 to +24 semitones; types 6–7 step it by 1. | | |
| 66 | Sequence Loop Enable | Sequence Parameters | B | Follows the button: loop on or off for the current sequence. | | |
| 67 | Sequence Loop Start | Sequence Parameters | A or S | Sets the loop start bar (kept before the loop end). | | |
| 68 | Sequence Loop End | Sequence Parameters | A or S | Sets the loop end bar (kept between the loop start and the sequence length). | | |

## Pad panel

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 69 | Note Repeat | Pad Panel | B | Acts as the Note Repeat button, held while the button signal is on. | | |
| 70 | Full Level | Pad Panel | B | Follows the button: Full Level on, or off. | | |
| 71 | User Level | Pad Panel | B | Follows the button: User Level on, or off. | | |
| 72 | 16 Level | Pad Panel | B | Follows the button: 16 Levels on, opening its window; off closes the window. | | |
| 73 | Erase | Pad Panel | B | Acts as the Erase button, held while the button signal is on. | | |
| 120 | User Level Velocity | Pad Panel | S | No useful effect in MPC 3.11. It responds only to relative CCs and to button or note mappings, and sets the User Level velocity to the size of the step (1 for a button) rather than to the control's position. Use the Learn button in MPC's User Level window instead. | | |

## Looper

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 74 | Looper Record Overdub | Looper | B | Sets the looper to overdub; on press starts recording. On release, stops recording if the looper was already in overdub mode when the message arrived. | | |
| 75 | Looper Play | Looper | B | If the looper holds audio: follows the button, starting or stopping playback. | | |
| 76 | Looper Replace | Looper | B | Follows the button: Replace on or off. | | |
| 77 | Looper Reverse | Looper | B | Follows the button: Reverse on or off. | | |
| 78 | Looper Clear | Looper | B | On press, if the looper holds audio: Clear. | | |
| 79 | Looper Seq Sync | Looper | B | Follows the button: sync to the sequencer on or off. | | |
| 80 | Looper Bar Length | Looper | A, S and B | Absolute types set the loop length across 1–16 bars; types 6–7 step it; in addition, each press of the button signal adds one bar, wrapping from 16 back to 1. | | |
| 81 | Looper Output Gain | Looper | A | Sets the looper output gain. | | |
| 82 | Looper Record To | Looper | A or S | Chooses whether recording continues into overdub: absolute value above 0.5, or a positive step, switches it on. | | |

## Step sequencer

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 83 | Step Sequencer Current Bar | Step Sequencer | A or S | Selects the bar being edited in the step sequencer. | | |
| 84 | Step Sequencer Select Pad | Step Sequencer | B | Follows the button: the step sequencer's pad-select mode. | | |

## Modes and editor views

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 85 | MIDI Tab | Modes | — | Has no effect in MPC 3.11; do not map it. | yes | |
| 86 | Audio Tab | Modes | — | Has no effect in MPC 3.11; do not map it. | yes | |
| 87 | Grid Tab | Modes | B | On press: shows the Grid view in the editor. | yes | |
| 88 | Wave Tab | Modes | B | On press: shows the Wave (waveform) view. | yes | |
| 89 | List Edit Tab | Modes | B | On press: shows the List Edit view. | yes | |
| 90 | Mode Main | Modes | B | On press: opens Main mode. | | yes |
| 91 | Mode Track View | Modes | B | On press: opens Track View. | | |
| 92 | Mode Program Edit | Modes | B | On press: opens Program Edit. | | |
| 93 | Mode Sample Edit | Modes | B | On press: opens Sample Edit. | | |
| 94 | Mode Pad Mixer | Modes | B | On press: opens Pad Mixer. | | |
| 95 | Mode Track Mixer | Modes | B | On press: opens Track Mixer (Channel Mixer). | | |
| 96 | Mode Step Sequencer | Modes | B | On press: opens Step Sequencer. | | |
| 97 | Mode Sampler | Modes | B | On press: opens Sampler. | | |
| 98 | Mode Looper | Modes | B | On press: opens Looper. | | |
| 99 | Mode Pad Mute | Modes | B | On press: opens Pad Mute. | | |
| 100 | Mode Track Mute | Modes | B | On press: opens Track Mute. | | |
| 101 | Mode Next Sequence | Modes | B | On press: opens Next Sequence. | | |
| 102 | Mode Song | Modes | B | On press: opens Song mode. | | |
| 103 | Mode MIDI Control | Modes | B | On press: opens MIDI Control mode. | | |

A mode target does nothing if the mode does not exist on the running product.

## Desktop window panels and browser

These targets show or hide parts of the MPC desktop window. They are ignored on standalone
hardware.

| Index | Name in MPC | View | Signal | What it does | Desktop only | Not on Force |
| --- | --- | --- | --- | --- | --- | --- |
| 104 | Show/Hide Inspector | Panels | B | Follows the button: Inspector shown or hidden. | yes | |
| 105 | Show/Hide Pad Channel | Panels | B | Toggles the pad channel strip (note 2). | yes | |
| 106 | Show/Hide Track Channel | Panels | B | Toggles the track (program) channel strip (note 2). | yes | |
| 107 | Show/Hide MIDI Track Channel | Panels | — | Has no effect in MPC 3.11; do not map it. | yes | |
| 108 | Show/Hide Bottom Panel | Panels | B | Follows the button: bottom panel shown or hidden. | yes | |
| 109 | Show/Hide MIDI Keyboard | Panels | B | Follows the button: on-screen MIDI keyboard shown or hidden. | yes | |
| 110 | Browser Project Info | Views | B | Toggles the Project Info browser panel (note 2). | yes | |
| 111 | Browser ProjectNotes | Views | B | Toggles the Project Notes browser panel (note 2). | yes | |
| 112 | Browser History | Views | B | Toggles the History browser panel (note 2). | yes | |
| 113 | Browser MidiLearn | Views | B | Toggles the MIDI Learn browser panel (note 2). | yes | |
| 114 | Browser Media | Views | B | Toggles the Media browser panel (note 2). | yes | |
| 115 | Browser Expansions | Views | B | Toggles the Expansions browser panel (note 2). | yes | |
| 116 | Browser File | Views | B | Toggles the File browser panel (note 2). | yes | |
| 118 | Browser Help | Views | B | Toggles the Help browser panel (note 2). | yes | |
| 119 | *(no label)* | Views | B | Toggles the MIDI Monitor browser panel (note 2). MPC shows no name for this target in its list. On standalone a message mapped to it is accepted but does nothing. | yes | |

Indices 117 (Retrospective Record) and 120 (User Level Velocity) are listed under
[Transport](#transport-and-recording) and [Pad panel](#pad-panel).

## Notes

1. **Q-Link Mode with absolute types:** MPC checks the control type of the **Step Sequencer Select
   Pad** pairing (index 84), not of this pairing, before applying an absolute value. It works while
   index 84 has a `Mapping_control` of 1–5; an unassigned pairing written with
   `Mapping_control="4"` qualifies.
2. **Toggle targets:** these flip their panel on **every** change of the button signal, ignoring
   whether it is a press or a release. Under control type 2 (Momentary Button) or 4 (Note), a press
   and release flips twice, which cancels out. Type 5 (Abs CC) flips on every CC message. Use type
   `3` (Fixed Button) or `1` (Toggle Button).

## Not in this table

- **Assignable (project) controls.** The MIDI Learn **Project** tab assigns MIDI to arbitrary
  parameters. Those assignments are saved in the project file, not in `.xmm` maps. See
  [Relationship to other features](relationship-to-other-features.md#project-midi-learn).
