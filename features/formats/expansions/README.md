# MPC Expansions

✅ Standalone (folders; no `.xpn` install) · ✅ Desktop · ✅ Validator · ✅ Agent skill

An MPC Expansion is a folder of content (samples, programs/kits, sequences, patterns, plugin presets,
projects) plus a small `Expansion.xml` manifest and a cover image. MPC lists every expansion it finds in the
browser, with its artwork, so users can browse the content as a named pack rather than as loose files.

Third parties can author expansions by hand: the format is a plain directory tree, an XML file and a PNG/JPEG.
For distribution to MPC desktop users the folder can be zipped into a single `.xpn` file that MPC installs
itself.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes: expansion folders on internal storage and on attached drives. `.xpn` files are **not** installed on standalone | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes: expansion folders, plus `.xpn` install by drag-and-drop | 3.11 or later |

## How an expansion reaches MPC

```mermaid
flowchart LR
    Folder["Expansion folder<br/>Expansion.xml, Expansion.png,<br/>your content"]
    Check["make_xpn.py --check"]
    XPN[".xpn package"]
    Drive["Expansions folder<br/>at a drive's root"]
    User["Desktop: user<br/>Expansions folder"]
    Browser["MPC browser"]
    Folder --> Check
    Check -->|"copy the folder"| Drive
    Check -->|"copy the folder"| User
    Check -->|"package"| XPN
    XPN -->|"drag onto MPC desktop"| User
    Drive -->|"standalone and desktop"| Browser
    User --> Browser
```

An expansion is always a folder by the time MPC reads it. Standalone MPC reads expansion folders from a drive's
`Expansions` folder and from internal storage; MPC desktop also reads its user Expansions folder, and
installs a `.xpn` package into it. Standalone does not install `.xpn` files. See
[install-locations.md](docs/install-locations.md).

## Quick start

1. Copy [examples/com.example.mpcsdk.minimalpack](examples/com.example.mpcsdk.minimalpack) and rename the
   folder.
2. Edit `Expansion.xml`: set a unique reverse-DNS `<identifier>`, `<title>`, `<manufacturer>`, `<version>`.
3. Replace `Expansion.png` with your square cover art (see [docs/artwork.md](docs/artwork.md); the
   [UI image index](../ui-assets/docs/images.md) lists the sizes of every other image MPC takes).
4. Put your content anywhere inside the folder (sub-folders are fine). To have samples load with
   their root note, loop, slices, tempo and key already set, tag the WAV files as described in
   [WAV file metadata](../wav-metadata/README.md).
5. Validate it, and package it as a `.xpn` if you want one. Run from the repository root:

   ```sh
   python3 features/formats/expansions/examples/tools/make_xpn.py --check --strict <folder>
   python3 features/formats/expansions/examples/tools/make_xpn.py --strict <folder> <output>.xpn
   ```

6. Install it. On standalone, copy the folder to `<drive>/Expansions/` on an SD card or USB drive,
   insert the drive, and open the Browser's Expansions view; on desktop, copy it into the user Expansions folder and restart MPC, or drag the `.xpn` onto the
   MPC window. See [install locations](docs/install-locations.md) for every platform's paths.

## Contents

| Path | What it is |
| --- | --- |
| [docs/folder-layout.md](docs/folder-layout.md) | The files and folders that make up an expansion |
| [docs/expansion-xml.md](docs/expansion-xml.md) | `Expansion.xml` field by field, parser tolerance, identifier rules |
| [docs/artwork.md](docs/artwork.md) | Cover image file name, formats and sizes |
| [docs/content-types.md](docs/content-types.md) | Which file types MPC picks up and how each browser shows them |
| [docs/file-naming-and-tags.md](docs/file-naming-and-tags.md) | The separator convention that drives grouping and tag filters |
| [docs/install-locations.md](docs/install-locations.md) | Where expansions live on each platform and how they are discovered |
| [docs/xpn-package.md](docs/xpn-package.md) | The `.xpn` installer file: structure, validation, install and upgrade |
| [examples/](examples/) | A minimal expansion skeleton and a packaging/validation script |
| [skills/build-mpc-expansion/SKILL.md](skills/build-mpc-expansion/SKILL.md) | Task instructions for AI coding agents |

## Out of scope

- **Protected / licensed expansions.** Some commercial expansions and plugin content are tied to a licence
  and unlocked through the user's account, and individual content files can be distributed in a wrapped,
  licence-bound form. That mechanism is not available to third parties and is not documented here. Everything
  in this folder describes unprotected expansions.
- **Plugin-type expansions.** `Expansion.xml` has a `<type>` for entries that represent a built-in instrument
  plugin's patch list. Those are reserved for content shipped with MPC; third-party expansions are always
  `drum` type (the default), whatever kind of content they hold.
- **The content file formats themselves** (`.xpm`, `.xpj`, `.sxq`, `.xpl` ...). An expansion only carries
  them; create them by saving from MPC.

## Next steps

- Read [folder-layout.md](docs/folder-layout.md) and [expansion-xml.md](docs/expansion-xml.md) before you build your own.
- Tag your samples so they load with root note, loops and tempo: [wav-metadata](../wav-metadata/README.md).
- Add grooves and phrases with [patterns](../patterns/README.md), and find every artwork size in the [UI image index](../ui-assets/docs/images.md).
- Expansion not showing up? See [install-locations.md](docs/install-locations.md#discovery-rules) and the [FAQ](../../../docs/faq.md).
