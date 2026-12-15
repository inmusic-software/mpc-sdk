# Content types and how the browser shows them

An expansion can hold any files. This page lists which ones MPC recognises as expansion content, and how
standalone and desktop present them - the two differ.

## Standalone: a folder view

On standalone the Browser has an Expansions view showing one badge per expansion (cover image and title).
Selecting a badge points the file list at the expansion's folder. From there it behaves like any other
folder in the browser:

- The user sees **your sub-folder structure and file names as they are on disk**.
- Any file type the standalone browser can load is usable; there is no expansion-specific type filter.
- No index or tag files are read or written.

So for standalone users, organise content into clearly named sub-folders (`Kits`, `Loops`, `One Shots` ...).

## Desktop: a scanned index

MPC desktop scans the whole expansion folder recursively and sorts files into categories by extension. The
scan result is cached in the folder (see [folder-layout.md](folder-layout.md#files-mpc-writes-into-the-folder)).

| Category shown | Extensions | Notes |
| --- | --- | --- |
| Programs | `.xtd`, `.xty` if the expansion has any; otherwise `.xpm`, `.pgm` | See "Programs" below |
| Samples | `.wav`, `.flac`, `.aiff`, `.aif`, `.snd`, `.s1s`, `.mp3`, `.s3s` | |
| Patterns | `.mpcpattern` | |
| Presets | `.xpl`, `.fxp`, `.xfx` | Plugin presets and insert-effect chains |
| Sequences | `.sxq`, `.mid`, `.midi` | |
| Projects | `.xpj` | |
| (not shown) | `.progression` | Indexed, but not listed in the expansion view and not installed as pad-perform progressions |

Rules applied by the scan:

- Sub-folders are searched to any depth. Folder names do not affect the category.
- Files inside a project data folder - any path containing `_[ProjectData]` (case-insensitive) - are
  **excluded** from Programs, Samples, Sequences, Presets and Projects. A demo project's private samples
  therefore do not flood the Samples list.
- Samples inside a `[Previews]` folder are excluded.
- Within each category files are sorted by file name using natural ordering, ignoring the folder they are
  in.
- Categories with no files are not shown. Empty expansions show nothing.
- If `<showTypes>projects</showTypes>` is set in the manifest, only Projects is shown.
- Use lower-case extensions.

Other file types (documents, images, licence text) are ignored by the scan and are harmless.

### Programs

MPC 3 saves drum and keygroup tracks as `.xtd` and `.xty`; earlier versions saved programs as `.xpm`
(and legacy `.pgm`).

If an expansion contains **at least one** `.xtd` or `.xty` file, the desktop Programs list contains only
`.xtd`/`.xty` files and every `.xpm`/`.pgm` in the expansion is left out. This lets a pack ship both
generations side by side: MPC 3 shows the new files, older software sees only the ones it understands.

Do not mix the two generations unless every legacy program has an MPC 3 equivalent.

### How the desktop lists are presented

- **Expansion browser:** a tree per expansion with the category nodes above. Inside each category, items are
  grouped using the manifest's `<separator>` (see [file-naming-and-tags.md](file-naming-and-tags.md)). With
  no separator the list is flat, and split into `A`...`Z`, `0-9`, `#` buckets once a category has more than
  30 items.
- **Media browser:** all enabled expansions feed one library, filtered by expansion and by tags derived
  from file names.
- Users can disable an expansion in the expansion manager; a disabled expansion is hidden from both.

## Previews

When the user highlights a file that is not itself audio (a program, a project, a sequence), MPC can audition
a preview. For a file `X.ext` it looks for an audio file named `X.ext.<audio extension>` in a `[Previews]`
folder **next to the file**:

```
Kits/Kit-Trap-Night Drive.xpm
Kits/[Previews]/Kit-Trap-Night Drive.xpm.wav
```

- The folder name is exactly `[Previews]`.
- The preview name is the complete original file name, including its extension, plus the audio extension.
- Audio extensions are tried in this order, each in lower case then upper case: `wav`, `snd`, `aifc`, `aiff`,
  `aif`, `cda`, `mp3`, `s1s`, `s3s`, `flac`, `ogg`.
- Sample files need no preview; they audition themselves.

Keep previews short.

## Demo sequences for programs

A sequence file with the same base name as a program, in the same folder, is that program's demo sequence:

```
Kits/Kit-Trap-Night Drive.xpm
Kits/Kit-Trap-Night Drive.sxq
```

MPC's packaging tool warns when a `.xpm` outside a project data folder has no sibling `.sxq`. It also warns
about programs still carrying a default name (`Program 001`, `Plugin 001`, `Midi 001`): rename or remove
them before shipping.

## Keeping content self-contained

Programs, tracks and projects refer to their samples by file name only, never by an absolute path. Where
MPC looks for those files depends on the format:

| Content | Where its samples must be |
| --- | --- |
| MPC 3 program (`.xpm`, JSON) | In the folder `<name>_[ProgramData]` beside the program |
| Track file (`.xtd`, `.xty`, `.xtp` and so on) | In the folder `<name>_[TrackData]` beside the track |
| Project (`.xpj`) | In the folder `<name>_[ProjectData]` beside the project |
| MPC 2 program (`.xpm`, XML) | Beside the program, as `<sample name>.wav` |

When MPC saves a program, track or project it writes the samples into that folder itself. Keep each file
and its data folder together inside the expansion folder. An expansion is moved between the desktop
install location, drives and standalone units as a whole folder, and anything that points outside it will
not be found.

> **TODO:** where a sequence (`.sxq`) looks for the samples of its audio events.
