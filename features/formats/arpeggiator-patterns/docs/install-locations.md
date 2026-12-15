# Install locations and scanning

MPC builds its arpeggiator pattern list from two folders, both named `Arp Patterns`: a factory
folder installed with MPC, and a user folder. Custom patterns go in the **user folder**.

## User folder (put custom patterns here)

| Platform | Path |
| --- | --- |
| MPC desktop, macOS | `~/Documents/MPC 3/Arp Patterns/` |
| MPC desktop, Windows | `<Documents>\MPC 3\Arp Patterns\` where `<Documents>` is the current user's Documents folder (normally `%USERPROFILE%\Documents`; follow the system setting if it has been redirected, e.g. to OneDrive) |
| MPC standalone | `MPC Documents/Arp Patterns/` at the root of the unit's internal user storage (`Force Documents/Arp Patterns/` on Force) |

MPC creates this folder at start-up if it does not exist, so on an installed system it is normally
already there (and empty).

In MPC's browser the internal storage is the drive **User**, and the documents folder also has a
shortcut, **MPC Documents** (**Force Documents** on Force). Copy files in from a USB drive or SD
card with the browser. On MPC Live III and MPC XL, and on models whose internal storage appears to
a computer as an "MPC User" or "Force User" drive, the internal storage is also visible to a
computer while the unit is in Controller Mode. On other models it is not.

With the **Network SMB File Share** enhancement (MPC 3.11), a computer on the same network can
also reach the internal storage and attached drives as a network file share.

Patterns on attached drives also work: put them in a folder named `Arp Patterns` at the root of an
SD card, USB drive or other attached drive. Arpeggiator patterns are not picked up from
expansions.

## Factory folder (read-only reference)

| Platform | Path |
| --- | --- |
| MPC desktop, macOS | `/Library/Application Support/Akai/MPC 3/Arp Patterns/` |
| MPC desktop, Windows | `Arp Patterns\` inside the MPC installation folder |
| MPC standalone | Part of the firmware; not user-accessible |

Do not add files to, or modify, the factory folder: installers and updates may replace it. To
change a factory pattern, put a file that produces the same pattern name in the user folder; it
replaces the factory one in the list (see
[file-format.md](file-format.md#file-name--pattern-name)).

## Scanning behaviour

- Both folders are scanned **once, when MPC starts**: factory folder first, then user folder.
  There is no rescan while MPC is running. **Restart MPC** (desktop: quit and relaunch;
  standalone: power cycle) after adding, changing, renaming or removing pattern files.
- Each folder is scanned **recursively**. Sub-folders are allowed but do not affect names.
- Every file with a supported extension (`.mid`, `.midi`, `.mpcpattern`) is read in full at
  start-up. Files that yield no events are skipped without any message.
- The resulting list is sorted by pattern name and is the same for every track and project.
- There is no per-pattern error reporting. If a pattern does not appear after a restart, the file
  is in the wrong folder, has the wrong extension, contains no usable notes, or its name collides
  with another file's.

## Selecting a pattern in MPC

Open the Arpeggiator window, set **Action** to **Pattern**, and choose the pattern by name from the
**Pattern** list.

- **Desktop:** **Tools > Arpeggiator...** (Cmd+Alt+A on macOS, Ctrl+Alt+A on Windows).
- **Standalone:** the **ARP** soft key in the Note Repeat / Arp footer, when the track's program
  supports the arpeggiator, or the hardware ARP button on models that have one.

## Distribution checklist

- Ship files with unique, stable names that start with a letter (see naming rules).
- Tell users to copy the files into the user `Arp Patterns` folder for their platform and restart
  MPC.
- Installers on desktop must write to the per-user Documents location, not the factory folder.
