# Project file format (`.xpj`)

✅ Standalone · ✅ Desktop · ❌ Validator · ❌ Agent skill · 🚧 Documentation in progress

The MPC project file holds an entire project: tracks and their programs, sequences, clips and events,
songs, mixer state and control assignments. Audio is stored beside it in a `<name>_[ProjectData]` folder.

This folder is for developers who want to **read** MPC projects (converters, librarians, analysis tools)
or **generate** them. The format is large; this is currently a scaffold giving the verified container and
top-level structure. The deep per-object detail is still to be written.

For the on-disk layout around the project file (data folder, auto-save, archives, sample references) see
[docs/project-structure-and-file-types.md](../../../docs/project-structure-and-file-types.md).

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.11 or later |

Projects are interchangeable between desktop and standalone. Each file records the product that created
it and the product that last saved it; a product may refuse, or open as "untitled", projects from
products it is not configured to accept.

## High-level facts

```mermaid
flowchart LR
    XPJ["My Song.xpj<br/>gzip stream"]
    Header["Five-line text header"]
    JSON["One JSON document<br/>data object"]
    Content["tracks and their programs,<br/>sequences, songs, mixer, ..."]
    Audio["My Song_[ProjectData]/<br/>WAV files"]
    XPJ --> Header
    XPJ --> JSON
    JSON --> Content
    Content -.->|"bare file names"| Audio
```

| Aspect | Value |
| --- | --- |
| Extension | `.xpj` |
| Container | gzip stream |
| Payload | Five-line text header (`ACVS`, app version, `SerialisableProjectData`, `json`, platform) followed by one JSON document `{"data": { … }}` |
| JSON layout | Current MPC writes project files without indentation. Indentation is irrelevant to the reader. |
| Text encoding | UTF-8 |
| Audio | Not embedded. WAV files in `<name>_[ProjectData]/`, referenced by bare file name |
| Versioning | An integer `version` member in most JSON objects, each versioned independently. The project object's version is 30 in MPC 3.11. The application version is in header line 2. |
| Older files | Loaded. Each object reads the members that existed at its recorded `version`; newer members take defaults. |
| Newer files | Not rejected. Unknown members are ignored; see [tolerance rules](docs/container-and-versioning.md#reader-tolerance). |
| Previous generation | MPC 2 `.xpj` files are plain XML (root `<Project>`) with the same extension. MPC 3 detects them by content and converts on load. It never writes them. |

## Quick start: inspect a project

```sh
# decompress
gzip -dc "My Song.xpj" > project.txt
# first five lines are the header, the rest is JSON
head -5 project.txt
tail -n +6 project.txt | python3 -m json.tool | less
```

Writing a project back is the reverse: header lines, JSON, gzip. See
[docs/container-and-versioning.md](docs/container-and-versioning.md) for the exact rules.

## Contents

| Path | What it is |
| --- | --- |
| [docs/container-and-versioning.md](docs/container-and-versioning.md) | The gzip + header + JSON container shared by `.xpj`, `.xpm`, track files, `.sxq`, `.xfx`, `.xid`; JSON encoding conventions; versioning; reader tolerance and error behaviour |
| [docs/project-outline.md](docs/project-outline.md) | Outline of the project JSON: the top-level member tree with TODOs for the deep detail |

There are no examples in this folder yet. The MPC program format, which is embedded in every track of a
project, is described in [../programs/README.md](../programs/README.md).

## Next steps

- Read [container-and-versioning.md](docs/container-and-versioning.md) first, then [project-outline.md](docs/project-outline.md).
- Programs are embedded in every track: [programs](../programs/README.md).
- The files around a project on disk: [project structure and file types](../../../docs/project-structure-and-file-types.md).
