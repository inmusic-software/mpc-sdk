# Where progression files live and when MPC loads them

## Locations

### MPC desktop software

| Platform | Factory progressions | User progressions |
| --- | --- | --- |
| macOS | `/Library/Application Support/Akai/MPC 3/Progressions` | `~/Library/Application Support/Akai/MPC 3/Progressions` |
| Windows | `<MPC install folder>\Progressions`, by default `C:\Program Files\Akai Pro\MPC 3\Progressions` | `%ProgramData%\Akai\MPC 3\Progressions`, normally `C:\ProgramData\Akai\MPC 3\Progressions` |

- MPC creates the user folder at start-up if it does not exist, so it is there after the
  application has been run once.
- Put third-party files in the **user** folder. The factory folder belongs to the installer and is
  replaced on update.
- On Windows the user folder is machine-wide (under `ProgramData`), not per Windows account.
- MPC desktop also loads a folder named `Progressions` at the root of any drive: on macOS, any
  volume in `/Volumes`, including the startup disk; on Windows, any drive root such as
  `D:\Progressions`. Drives connected while MPC is running are scanned when they appear.

### MPC standalone hardware

| Source | Location |
| --- | --- |
| Factory progressions | Inside the firmware image. Not user-editable. |
| Removable or attached drives | A folder named `Progressions` at the **root** of any drive MPC mounts (for example an SD card or USB drive). |
| User folder on internal storage | `MPC Documents/Progressions` on the device's internal storage (`Force Documents/Progressions` on Force). |

The portable way to install on standalone is the first user row: create `Progressions` at the top
level of a drive, copy the `.progression` files into it, and insert the drive.

In MPC's browser the internal storage is the drive **User**, and the documents folder also has a
shortcut, **MPC Documents** (**Force Documents** on Force). Copy files in from a USB drive or SD
card with the browser. On MPC Live III and MPC XL, and on models whose internal storage appears to
a computer as an "MPC User" or "Force User" drive, the internal storage is also visible to a
computer while the unit is in Controller Mode. On other models it is not.

With the **Network SMB File Share** enhancement (MPC 3.11), a computer on the same network can
also reach the internal storage and attached drives as a network file share.

## When files are loaded

| Event | What is scanned | Notes |
| --- | --- | --- |
| Application or device start-up | Factory folder, then user folder | Recursive. Done once, during start-up. |
| A drive is mounted (including drives already present at start-up) | `<drive root>/Progressions` | Recursive. Runs in the background; the list updates when the scan finishes. |
| A `.progression` file is loaded from MPC's file browser | That one file | Adds or replaces one entry. |
| A `.progression` file is dragged onto the desktop application window | That one file | Desktop only. Adds or replaces one entry. |

Details:

- **Folder scans are recursive** and try to load **every file** they find, whatever its extension.
  Files that are not valid progressions are skipped silently. Sub-folders are for your own
  organisation only; they do not create categories in the UI.
- **Loading a single file** (browser or drag and drop) requires the `.progression` extension. The
  extension check is what makes MPC treat the file as a progression.
- **Order and overriding.** Entries are keyed by the `name` field. Whatever loads later replaces an
  earlier entry of the same name: user folder over factory, drive folder over both, a hand-loaded
  file over everything.
- **No live refresh.** MPC does not watch the folders. A file copied into the user folder while MPC
  is running is not seen until the next start, unless it is loaded directly from the browser or by
  drag and drop. Re-connecting a drive triggers a new scan of its `Progressions` folder.
- **Nothing is unloaded.** Removing a drive, or deleting a file, does not remove its progressions
  from the list for the rest of the session.
- **Loading does not install.** A file loaded from the browser or by drag and drop is added to the
  list in memory only. It is not copied into the user folder, so it is gone after a restart unless
  the file itself is in one of the scanned locations.
- **Selection is unchanged.** Loading a progression adds it to the list but leaves the currently
  selected progression as it is; the user still has to pick the new entry.
- **Errors are silent.** A file that cannot be parsed, or has an empty `name`, is skipped without
  any message. See [parser tolerance](file-format.md#parser-tolerance).

## Projects

A project stores the name of the selected progression, not its chords. Opening the project on a
system where that progression is not installed will not restore it. Ship the `.progression` file
alongside any project or expansion that depends on it.

`.progression` files inside an installed expansion are **not** added to the progression list.
The user can open them from the expansion in the browser, which adds them for the current session
only. To make them permanent, install them in one of the locations above.

## Creating progressions inside MPC

MPC can build a progression from the note events of the current track:

- on desktop, with **Tools > Convert To Progression...** or **Convert to Progression** in the clip
  panel's menu;
- on standalone, with **Convert to progression** in the clip edit tools, on drum, keygroup, plugin
  and MIDI tracks.

The command works like this:

- notes are grouped into chords; a new chord starts when a note begins an eighth note or more
  after the first note of the chord being collected;
- at most 32 chords are taken;
- chord names are detected from the notes and can be edited, as can each chord's role, the root
  note and the scale;
- the result is saved as `<name>.progression` in the user progressions folder (MPC asks before
  overwriting a file) and added to the list immediately.

The files it writes follow [file-format.md](file-format.md) exactly, which makes the command a
convenient way to produce a starting point for hand editing.
