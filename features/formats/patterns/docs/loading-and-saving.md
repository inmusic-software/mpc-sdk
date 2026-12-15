# Loading and saving pattern files in MPC

## Where MPC finds pattern files

There is no dedicated install folder for pattern files. MPC treats `.mpcpattern` as a loadable
file type wherever it browses files:

| Place | Behaviour |
| --- | --- |
| File browser | `.mpcpattern` files are listed together with the other sequence file types (`.mid`, `.midi`, `.seq`, `.sxq`) and have their own file icon. Loading one loads it into the current clip. |
| Expansions | Every `.mpcpattern` file anywhere inside an expansion's folder (searched recursively) is listed as a pattern of that expansion. See [expansions](../../expansions/). |
| Drag and drop (desktop) | Dropping a `.mpcpattern` file onto the MPC window loads it into the current clip. |
| Arpeggiator | Files placed in the `Arp Patterns` folder are offered in the arpeggiator's Pattern mode. See [arpeggiator-patterns](../../arpeggiator-patterns/). |

## What loading does

Loading a pattern file targets the **current clip of the current track** in the current sequence:

1. If the project has no current track, a new drum track is created.
2. The current track must be a track that plays note events (drum, keygroup, plugin, MIDI and
   similar). On an audio track MPC shows
   `Unable to load .mpcpattern file into this track type.` and nothing is loaded.
3. If the current clip slot is empty, a clip is created and named after the file (file name
   without extension).
4. **All existing events in the clip are removed** and replaced by the events from the file.
5. The clip length is set to the end time of the last note, rounded up to a whole bar using the
   clip's time signature. The file's `length` value is not used.
6. MPC shows the message `Loaded <file name without extension>`.

The whole operation is a single undo step.

Things to be aware of:

- Notes are placed at the times in the file; nothing is quantised or transposed.
- Note numbers are interpreted by whatever program the track plays. A drum pattern only sounds
  right if the target drum program has pads assigned to the note numbers the pattern uses.
- The pattern carries no tempo; it plays at the project tempo.
- If the file is unreadable or not valid JSON, the clip is still created (step 3) and the
  `Loaded …` message is still shown, but no events are added and no error is reported.
- If MPC is low on memory the load is skipped without a message.

The current clip does not depend on which view is open. It is either the current track's clip in the
current sequence, or a clip-matrix row that the user has selected. After a project is reset it is the
sequence's clip. Changing sequence moves a sequence-clip selection to the new sequence's clip; a selected
clip row stays selected until the user chooses another.

## Saving pattern files from MPC

MPC writes a `.mpcpattern` file with the events of one track or clip:

| Command | What is written | Default folder | Default file name |
| --- | --- | --- | --- |
| Desktop menu item **File > Export > As Pattern...** ("Export as MPC Pattern"); not available in demo mode | Events of the current track in the current sequence | Desktop: the MPC documents folder. Standalone: the `Exports` folder. | Track name |
| Clip export with **Export MIDI as** set to **Pattern** | One file per exported MIDI clip | Last used export folder, initially the MPC documents folder | Clip name or track name; when exporting all clips, `<track name>/<name>_<clip row>.mpcpattern` |

The file is written as indented JSON in the [expanded form](file-format.md#expanded-form), with
`length` set to the length of the exported event list. If writing fails MPC shows
`Error exporting Pattern`.

## Round-tripping

A file exported by MPC can be loaded back by MPC and by any tool following
[file-format.md](file-format.md). Tools that only understand the compact form need to handle the
expanded form too when reading files exported from current MPC versions.
