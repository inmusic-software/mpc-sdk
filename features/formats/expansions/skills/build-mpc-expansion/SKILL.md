---
name: build-mpc-expansion
description: Use when asked to create, package, validate or debug an Akai MPC Expansion - a content pack folder (samples, kits/programs, sequences, presets, projects) with an Expansion.xml manifest and cover art - or a .xpn installer file, for MPC standalone hardware or MPC desktop. Also use when an expansion does not show up in MPC, shows without artwork, or will not install.
---

# Build an MPC expansion

An expansion is a folder: `Expansion.xml` + one cover image + content files. A `.xpn` is that folder's
contents zipped. Read the spec pages as you need them rather than guessing:

- Layout: [../../docs/folder-layout.md](../../docs/folder-layout.md)
- Manifest: [../../docs/expansion-xml.md](../../docs/expansion-xml.md)
- Artwork: [../../docs/artwork.md](../../docs/artwork.md)
- Content types and previews: [../../docs/content-types.md](../../docs/content-types.md)
- File naming and tags: [../../docs/file-naming-and-tags.md](../../docs/file-naming-and-tags.md)
- Where to install: [../../docs/install-locations.md](../../docs/install-locations.md)
- `.xpn`: [../../docs/xpn-package.md](../../docs/xpn-package.md)

## Before you start, establish

1. Target: standalone, desktop, or both. (Standalone takes folders on a drive; only desktop installs `.xpn`.)
2. The content the user already has. You cannot author MPC program/project/sequence files
   (`.xpm`, `.xtd`, `.xty`, `.xpj`, `.sxq`, `.xpl`); they must be saved from MPC. You can organise, rename
   and package them, and you can add audio files directly.
3. Title, manufacturer name, version, and a reverse-DNS identifier. If the user has no domain, use
   `personal.<name>.<pack>`. Ask rather than inventing a company name.

## Workflow

1. Start from [../../examples/com.example.mpcsdk.minimalpack](../../examples/com.example.mpcsdk.minimalpack).
   Copy it and name the folder after the identifier.
2. Write `Expansion.xml`:
   - one value per element, on one line, no surrounding whitespace (values are not trimmed);
   - `<identifier>` unique, at least two dots, only `A-Z a-z 0-9 . - _`;
   - `<version>` as `a.b.c.d`, greater than any version previously released under this identifier;
   - `<type>drum</type>` (or omit) whatever the content is;
   - omit `<priority>` or use `50`; never set `<manufacturer>` to `Akai Professional`;
   - no `<directory>`, no `<id>`;
   - `<separator>-</separator>` if file names will follow the separator convention, otherwise omit it.
3. Add the cover image: square PNG or JPEG, about 700 x 700, extension matching the real format, name
   matching `<img>` exactly including case. Sizes of MPC's other images are in
   [../../../ui-assets/docs/images.md](../../../ui-assets/docs/images.md).
4. Add content. Keep every sample a program or project needs inside the expansion folder.
   - To make samples load with their root note, loop, slices, tempo or key already set, tag the WAV
     files using [../../../wav-metadata/](../../../wav-metadata/README.md) and its
     `prepare-mpc-ready-wav-samples` skill.
   - For standalone users, organise into clearly named sub-folders - they browse the folder tree.
   - For desktop users, name files `<Tag>-<Tag>-<Display name>.<ext>` using the tag vocabulary; desktop
     groups and filters by file name, not by folder. No spaces around the separator.
   - Optional extras: `[Previews]/<file name incl. extension>.wav` beside a program for auditioning;
     `<program name>.sxq` beside a program as its demo sequence.
5. Remove junk: `.DS_Store`, `Thumbs.db`, `desktop.ini`, `__MACOSX`, `._*` files, other dot-files,
   backup files, the skeleton's `PLACEHOLDER.txt` files, default-named programs (`Program 001.xpm`),
   and MPC's cache files (`.cache-mpc3.json`, `.tagsCache-mpc3.json`).
6. Validate, then package if a `.xpn` is wanted. Use `--strict`, which also fails on warnings.
   Run from the repository root:
   ```sh
   python3 features/formats/expansions/examples/tools/make_xpn.py --check --strict <folder>
   python3 features/formats/expansions/examples/tools/make_xpn.py --strict <folder> <output>.xpn
   ```
   The packager runs the same checks and writes nothing if any fail. It refuses junk files rather
   than skipping them, because the folder itself is what standalone users copy. The skeleton's
   `PLACEHOLDER.txt` files are only a warning, so the unchanged example passes without `--strict`.
   Lines starting `note:` are advice that never fails, even with `--strict`: a folder name that
   differs from `<identifier>`, a `<priority>` below 50, and an `.xpm` program without a demo
   sequence. Mention them to the user only if they did not choose them on purpose.
7. Tell the user how to install it, using the paths in
   [../../docs/install-locations.md](../../docs/install-locations.md), and that a folder copied into
   the desktop location by hand needs an MPC restart.

## Validation checklist

`make_xpn.py --strict` checks every item below except the version raise, the `.xtd`/`.xpm`
dependency and `unzip -l`; it reports the last two situations as warnings.

- [ ] `Expansion.xml` is at the top level of the folder / the root of the zip, with that exact name.
- [ ] It is well-formed XML with root `<expansion>`.
- [ ] `<identifier>` has two or more dots, no leading/trailing dot, no `..`, no whitespace, and is safe as a
      folder name.
- [ ] `<title>` is non-empty and legal as a FAT/exFAT folder name (it becomes the folder name on export).
- [ ] `<version>` is not `0.0.0.0` and was raised if this is an update.
- [ ] The file named by `<img>` exists with that exact case, has a `.png`/`.jpg`/`.jpeg` extension that
      matches its real format (PNG data in a `.jpg` will not load), and is square.
- [ ] No `<directory>` element; `<type>` is `drum` or absent.
- [ ] Content extensions are lower case and are in the recognised lists.
- [ ] If any `.xtd`/`.xty` is present, the pack does not depend on `.xpm`/`.pgm` being listed on desktop.
- [ ] `.xpn` name ends in lower-case `.xpn`; `unzip -l` shows `Expansion.xml` with no leading folder.
- [ ] No dot-files, OS metadata, backup files or `PLACEHOLDER.txt` files in the folder or the package.

## Troubleshooting

| Symptom | Likely cause |
| --- | --- |
| "This expansion pack file is invalid." | Zipped the folder instead of its contents; identifier has fewer than two dots; `<directory>` present; extension is `.XPN` |
| `.xpn` only offers "Ok", no Import | Same identifier already installed with an equal or higher `<version>`. Raise the version or uninstall first |
| Folder on a drive not listed on standalone | Not at `<drive>/Expansions/<folder>/`; nested one level too deep; `Expansions` created after the drive was mounted (re-insert); manifest XML is malformed |
| An unexpected extra expansion named after a folder | A sub-folder of an expansions location without `Expansion.xml` is listed under its folder name |
| Listed but no artwork | `<img>` name or case mismatch; PNG data in a `.jpg` file; image not at the referenced path |
| Listed on desktop but new files missing | Stale cache: use Rebuild Media Browser Database, or delete `.cache-mpc3.json` and `.tagsCache-mpc3.json` and restart |
| `.xpm` kits missing on desktop | The pack also contains `.xtd`/`.xty`, which replace `.xpm` in the Programs list |
| No tag filters / flat lists on desktop | `<separator>` missing, or spaces around the separator in file names |
| Pack sorts above factory content | `<priority>` is non-numeric or lower than 50 |
| Kit loads with missing samples | Samples live outside the expansion folder |

## Limits - say so rather than improvising

- Do not attempt protected/licensed expansions, plugin-type (`vst`/`internal`) manifests, or hand-written
  index files (`.index-mpc3.json`, `.tags-mpc3.json`); these are undocumented or reserved.
- Do not fabricate MPC content files. If the user needs kits, have them build and save the kits in MPC,
  then package the results.
- Items marked `TODO` in the docs are unknowns; do not fill them with assumptions.
