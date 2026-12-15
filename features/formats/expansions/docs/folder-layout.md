# Expansion folder layout

An expansion is one directory. Everything MPC needs is inside it, so the directory can be copied between
machines and drives unchanged.

```
com.example.mypack/                 expansion folder (see "Folder name")
├── Expansion.xml                   manifest - required, exact name
├── Expansion.png                   cover image - any name, referenced from <img>
├── Kits/                           content: any sub-folder structure you like
│   ├── Kit-Trap-Night Drive.xpm
│   ├── Kit-Trap-Night Drive.sxq    optional demo sequence for the program above
│   ├── Kit-Trap-Night Drive_[ProgramData]/   the program's samples (see content-types.md)
│   ├── Kick-808-Deep Boom.wav
│   └── [Previews]/
│       └── Kit-Trap-Night Drive.xpm.wav   optional audition preview
├── Loops/
│   └── Loop-Hiphop-Dusty Break 90.wav
└── Demo Song.xpj                   optional project
    Demo Song_[ProjectData]/        its data folder (contents are not listed separately)
```

## Required and optional files

| Item | Required | Notes |
| --- | --- | --- |
| `Expansion.xml` | yes (see below) | At the top level of the folder. The name is matched as written: `Expansion.xml`. Spec: [expansion-xml.md](expansion-xml.md) |
| Cover image | no, but expected | PNG or JPEG at any relative path inside the folder, named by `<img>`. Spec: [artwork.md](artwork.md) |
| Content files | no | Any depth of sub-folders. Recognised types: [content-types.md](content-types.md) |
| `[Previews]` folders | no | Audition audio for non-audio files. See [content-types.md](content-types.md#previews) |

A folder that contains only a valid `Expansion.xml` is already listed as an (empty) expansion.

### Folders without `Expansion.xml`

Any sub-folder of an expansions location that has **no** `Expansion.xml` is still listed. MPC makes up the
metadata:

| Field | Invented value |
| --- | --- |
| title | the folder name |
| identifier | the folder name |
| manufacturer | `Unknown` |
| version | `1.0.0.0` |
| separator | `-` |
| priority | `50` |
| image | none |

On standalone, folders in the internal storage's `Expansions` folder are treated as factory
content: without an `Expansion.xml`, they get the manufacturer `Akai Professional` and priority `10`
instead.

Do not rely on this for anything you distribute: there is no artwork, no description, and the identifier is
not unique. It is also why stray folders dropped into an `Expansions` directory show up as expansions.

If `Expansion.xml` exists but cannot be parsed, or its root element is not `<expansion>`, the folder is
skipped silently - MPC does **not** fall back to the invented metadata.

## Folder name

MPC does not require the folder name to match anything in the manifest. Two conventions are produced by MPC
itself, and following one of them avoids duplicates:

| How the folder got there | Folder name used by MPC |
| --- | --- |
| Installed from a `.xpn` on desktop | the `<identifier>`, e.g. `com.example.mypack` |
| Exported to a drive from MPC desktop (the **Expansion...** entry of the Export menu) | the `<title>`, e.g. `My Pack` |

Recommended: name the folder after the identifier. If your users also install the `.xpn`, MPC then replaces
your folder rather than adding a second copy with the same identifier.

If the folder is going onto SD cards or USB drives, keep the name legal on FAT/exFAT (avoid
`\ / : * ? " < > |` and trailing dots or spaces).

## Files MPC writes into the folder

MPC desktop caches its scan of each expansion inside the expansion folder the first time it sees it:

| File | Written by | Purpose |
| --- | --- | --- |
| `.cache-mpc3.json` | MPC desktop | list of content files found, by category |
| `.tagsCache-mpc3.json` | MPC desktop | tags derived from the file names |

Consequences:

- Do not ship these files. They are regenerated, and a stale cache hides files you added later.
- After changing the contents of an installed expansion on desktop, run **Rebuild Media Browser Database**
  from the MPC menu (it deletes the caches and rescans), or delete the two files by hand and restart.
- If the folder is read-only the cache simply is not saved; the expansion still works and is rescanned on
  every start.

Standalone MPC neither reads nor writes these files.

### Pre-built index files

An expansion may instead ship its own index, which MPC desktop loads in preference to scanning:

| File | Replaces |
| --- | --- |
| `.index-mpc3.json` | `.cache-mpc3.json` (content list) |
| `.tags-mpc3.json` | `.tagsCache-mpc3.json` (tags per item) |

If one of these exists and loads, MPC trusts it and does not look at the directory tree for that purpose.
`.tags-mpc3.json` is discarded if the expansion identifier recorded inside it differs from the manifest's
`<identifier>`.

Do not ship either index file; let MPC build the caches.

The SDK's `make_xpn.py` refuses to build a package while the folder holds hidden files, cache files or
other junk, because users who copy the folder directly would copy those files too. Delete them first.
