# WAV file metadata

✅ Standalone · ✅ Desktop · ✅ Validator · ✅ Agent skill

MPC stores sampler metadata inside `.wav` files: root note, tune, the sample's start/end and loop, slices,
tempo and musical key. This folder specifies every RIFF chunk MPC reads or writes, so that sample-pack
makers and tool authors can produce WAV files that load "MPC-ready": pitched correctly in keygroups, looped,
pre-sliced, and tagged with tempo and key, with no editing on the MPC.

## Availability

| | Supported | Available in |
| --- | --- | --- |
| MPC standalone | ✅ Yes | 3.11 or later |
| MPC desktop (macOS / Windows) | ✅ Yes | 3.11 or later |

Both use the same WAV reader and writer.

## Quick start

1. Generate a tagged file, or tag an existing one (Python 3, standard library only). Run the
   commands in this section from the repository root:

   ```sh
   # a 1-bar loop at 160 BPM in A minor, chopped into 4 slices
   python3 features/formats/wav-metadata/examples/make_mpc_wav.py -o loop.wav --tempo 160 --bars 1 --slices 4 \
       --key A "Natural Minor" --patched-phrase
   # root note and loop on an existing sample
   python3 features/formats/wav-metadata/examples/make_mpc_wav.py --input my-pad.wav -o my-pad-mpc.wav --root 57 --loop-start 22050
   ```

2. Check what MPC will see (`--strict` also fails on warnings):

   ```sh
   python3 features/formats/wav-metadata/examples/dump_mpc_wav.py --summary --strict loop.wav
   ```

3. Load the file on MPC (browser, or drag onto MPC desktop). Root note, loop, slices, tempo and key come
   from the file.

The essentials, if you write your own tool:

- `smpl` with the Akai extension: root note, tune, start/end, loop. See [docs/smpl-chunk.md](docs/smpl-chunk.md).
- `atem` (JSON): slices and key. See [docs/atem-chunk.md](docs/atem-chunk.md).
- `meta`: tempo × 1000. See [docs/meta-chunk.md](docs/meta-chunk.md).
- Every MPC chunk even-sized, `data` last, mono/stereo PCM or tag-3 float. See [docs/overview.md](docs/overview.md).
- MPC ignores `acid`, `inst`, `cue `/`LIST` markers, `bext` and `iXML`, and drops them when it re-saves.

## Contents

| Path | What it is |
| --- | --- |
| [docs/overview.md](docs/overview.md) | Chunk inventory, how MPC walks the file, precedence, what MPC writes, chunk preservation, `[Previews]`, `.xwt` |
| [docs/audio-format.md](docs/audio-format.md) | `fmt `/`data`/`fact`: supported PCM/float/extensible variants, what MPC writes |
| [docs/smpl-chunk.md](docs/smpl-chunk.md) | `smpl` and the Akai extension (root, tune, start/end, loop, crossfade, tail) |
| [docs/atem-chunk.md](docs/atem-chunk.md) | `atem` JSON schema (region, slices, key), legacy version 0 |
| [docs/slic-and-phrs-chunks.md](docs/slic-and-phrs-chunks.md) | `slic` binary slices, `phrs` patched phrase |
| [docs/meta-chunk.md](docs/meta-chunk.md) | `meta` tempo |
| [docs/chsh-chunk.md](docs/chsh-chunk.md) | `chsh` legacy Chop Shop slices (read only) |
| [docs/ignored-chunks.md](docs/ignored-chunks.md) | `acid`, `inst`, `cue `, `LIST`, `bext`, `iXML`, `AKF1` and others |
| [examples/](examples/) | Writer and dumper scripts, two generated example WAVs |
| [skills/prepare-mpc-ready-wav-samples/](skills/prepare-mpc-ready-wav-samples/SKILL.md) | Task instructions for AI coding agents |

## Next steps

- Writing your own tool? Start with [overview.md](docs/overview.md), then the chunk pages.
- Package tagged samples for users as an [expansion](../expansions/README.md).
- Build drum kits and keygroup instruments from them: [programs](../programs/README.md).
