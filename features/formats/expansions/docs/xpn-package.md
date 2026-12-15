# The `.xpn` package

A `.xpn` file is an expansion folder packed into a single file for distribution. MPC **desktop** installs it;
standalone does not.

## Format

A `.xpn` is a standard **zip archive** with a different extension.

| Property | Rule |
| --- | --- |
| Extension | `.xpn`, lower case. The check is a case-sensitive "name ends with `xpn`"; `.XPN` is not recognised. |
| Container | Zip, stored or deflate entries. MPC's own tools use deflate at maximum compression. |
| Root of the archive | The **contents** of the expansion folder. `Expansion.xml` must be an entry named exactly `Expansion.xml` - not `MyPack/Expansion.xml`. |
| Manifest | [`Expansion.xml`](expansion-xml.md), with a valid `<identifier>` and no `<directory>` |
| Image | The entry whose name equals `<img>` exactly (case-sensitive), PNG or JPEG |
| Everything else | Content files with their relative paths, as in [folder-layout.md](folder-layout.md) |

```
MyPack.xpn  (zip)
├── Expansion.xml
├── Expansion.png
├── Kits/Kit-Trap-Night Drive.xpm
├── Kits/Kick-808-Deep Boom.wav
└── ...
```

Use only plain stored or deflate entries: no zip64, encryption or other compression methods.

The most common mistake is zipping the folder rather than its contents. From a shell:

```sh
cd MyPack && zip -r -9 -X ../MyPack.xpn . -x '.*' -x '*/.*'
```

or use [`examples/tools/make_xpn.py`](../examples/tools/make_xpn.py), which also validates the manifest.

## Validation

When a `.xpn` is opened MPC reads `Expansion.xml` from the archive. The file is rejected with
"This expansion pack file is invalid." if any of these is true:

- the file is not a readable zip, or has no `Expansion.xml` entry at the root;
- the manifest is not well-formed XML or its root element is not `<expansion>`;
- `<identifier>` is missing or fails the [identifier rule](expansion-xml.md#identifier);
- `<directory>` is present and non-empty.

Nothing else is validated: an image that is missing or undecodable, an empty title, or unrecognised content
does not block installation.

## Import dialog

A valid file opens an "Expansion Pack Import" dialog showing the cover image, `<title>`, `<manufacturer>`,
`<version>` (unless it is `0.0.0.0`) and `<description>`.

MPC decides the state by looking for an existing, valid `Expansion.xml` at the install destination:

| Existing install | Dialog | Buttons |
| --- | --- | --- |
| none | - | **Import**, Close |
| present, installed `<version>` lower than the package's | "already been installed, but can be upgraded" | **Upgrade**, Close |
| present, installed `<version>` equal or higher | "already been installed" | Ok only - reinstalling is not offered |

Consequences for publishers:

- **Always raise `<version>` when you ship changed content.** Users who have the old version cannot install
  a package with the same version number without first uninstalling.
- Keep `<identifier>` the same across versions; it is how the existing install is found.
- A package with no `<version>` (`0.0.0.0`) can be installed once and never upgraded in place.

## Installation

Destination: `<user expansions location>/<identifier>/` (paths in
[install-locations.md](install-locations.md#mpc-desktop)).

1. The user expansions directory is created if missing.
2. If the destination folder already exists it is **deleted recursively**. An upgrade is a clean replace:
   files removed from the new version disappear, and anything the user added inside the folder is lost.
3. Every archive entry is extracted into the destination, overwriting.
4. The expansion list is rescanned; the new expansion appears without a restart.

Failure handling:

| Event | Result |
| --- | --- |
| User cancels during extraction | The partially written destination folder is deleted |
| An entry fails to extract (disk full, bad archive) | "There was an error installing this expansion file." The partial folder is left in place |
| Destination cannot be deleted or created | Same error; nothing installed |

Not done at install time: `.progression` files inside the package are not copied to the progressions
folder, and nothing is installed outside the destination folder.

## Building packages with MPC's tools

MPC's packaging logic, for reference when reproducing it:

- Files and folders that are hidden are left out.
- When packaging from a metadata form plus a content folder, the manifest is generated (root attribute
  `version="2.0.0.0"`, `<type>drum</type>`, `<priority>50</priority>`), the chosen image is added at the
  archive root under its own file name, any `Expansion.xml` already in the content folder is not copied,
  and **all other `.png`/`.jpg`/`.jpeg` files in the content folder are skipped**.
- Warnings (not errors) are raised for programs with default names, programs with no demo sequence, and
  folders with more than 300 files - see [content-types.md](content-types.md#demo-sequences-for-programs).

This packaging is done by **MPC Expansion Builder**, an application included with the MPC desktop
installers: on Windows as an installer component of the full and custom installs, on macOS in the
installer's ancillary items. There is no command-line version for end users.

## Protected content

Commercial packs may contain licence-bound content. Creating such content is not possible for third parties
and is out of scope; a `.xpn` you build is always unprotected, and anyone who has the file can install it.
