# Program file format (`.xpm`)

✅ Standalone · ✅ Desktop · ❌ Validator · ❌ Agent skill · 🚧 Documentation in progress

A program is the sound source of an MPC track: a drum kit, a keygroup (multi-sampled) instrument, a plugin
instrument, an external MIDI or CV destination, or an audio channel. A `.xpm` file is one program saved on
its own; the same program object is also embedded in every track of a project (`.xpj`) and in every
stand-alone track file (`.xtd`, `.xty`, ...).

This folder is for developers who want to read or generate programs - most commonly to build drum kits and
multi-sampled instruments from sample libraries. It is currently a scaffold: the container and the
top-level structure are verified, the drum/keygroup instrument and layer structure is documented one level
deep, and the sound-shaping detail (filters, envelopes, LFOs, modulation, effects) is still to be written.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.11 or later |

## High-level facts

| Aspect | Value |
| --- | --- |
| Extension | `.xpm` |
| Container | gzip stream containing a five-line text header (`ACVS`, app version, `SerialisableProgramData`, `json`, platform) and one JSON document `{"data": { ... }}`. See [container-and-versioning](../projects/docs/container-and-versioning.md). |
| Samples | Not embedded. MPC saves them as WAV into a sibling folder `<name>_[ProgramData]` and references them by bare file name. |
| Program kinds | `Drum`, `Keygroup`, `Plugin`, `MIDI`, `CV`, `Audio` (plus the mixer-only kinds `Send`, `Submix`, `Output`, `Input`, which appear inside projects) |
| Versioning | Integer `version` on the program object (6 in MPC 3.11) and independently on nested objects. Older versions load; newer versions are not rejected. |
| Previous generation | MPC 2 `.xpm` files are plain XML (root `<MPCVObject>`, child `<Program type="...">`). MPC 3 still loads them but only writes the JSON form. See [docs/legacy-xml-programs.md](docs/legacy-xml-programs.md). |
| How MPC tells the two apart | First byte `<` means XML; first two bytes `1F 8B` mean gzip/JSON. The extension is the same. |
| "Clip" programs | An MPC 2 program kind that no longer exists. XML clip programs are loaded as drum programs; a JSON program with the numeric clip type (2) does not load in MPC. |

## Quick start

To see what MPC writes, save a program from MPC and decompress it:

```sh
gzip -dc "My Kit.xpm" | head -5            # the header
gzip -dc "My Kit.xpm" | tail -n +6 | python3 -m json.tool | less
ls "My Kit_[ProgramData]"                  # the samples
```

> [!CAUTION]
> Generating a program file from nothing is not recommended yet: members that are missing load as
> defaults without any message. See
> [reader tolerance](../projects/docs/container-and-versioning.md#reader-tolerance).

To generate a program, start from a program saved by MPC, change the sample references and the
per-pad / per-keygroup settings described in
[docs/drum-and-keygroup-programs.md](docs/drum-and-keygroup-programs.md), write it back with the same
container, and place the WAV files in `<name>_[ProgramData]` next to it.

## Contents

| Path | What it is |
| --- | --- |
| [docs/program-outline.md](docs/program-outline.md) | The program object: members common to all kinds, the per-kind sections, sample references, how the kind is identified |
| [docs/drum-and-keygroup-programs.md](docs/drum-and-keygroup-programs.md) | Drum and keygroup programs: pads / keygroups ("instruments"), layers, sample references, key ranges, velocity ranges, tuning |
| [docs/legacy-xml-programs.md](docs/legacy-xml-programs.md) | The MPC 2 generation XML program format (load only): top-level structure and parser constraints |
| [examples/](examples/) | A real factory drum-pad preset (`.xid`) in the same container, with a decompressed copy, and a hand-written minimal XML drum program |

No agent skill is provided yet; one should be added once a generated JSON program has been validated in
MPC.

## Next steps

- Read [program-outline.md](docs/program-outline.md), then [drum-and-keygroup-programs.md](docs/drum-and-keygroup-programs.md).
- The container is shared with projects: [container-and-versioning.md](../projects/docs/container-and-versioning.md).
- Tag the samples a program uses: [wav-metadata](../wav-metadata/README.md). Ship kits to users in an [expansion](../expansions/README.md).
