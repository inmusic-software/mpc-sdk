---
name: prepare-mpc-ready-wav-samples
description: Prepare WAV samples that load "MPC-ready" on Akai MPC (standalone or desktop) - root note, tune, start/end trim, loop points, slices, tempo and musical key embedded in the file. Use when asked to tag, convert, batch-process, validate or debug WAV files for MPC sample packs or expansions, to write a tool that emits MPC WAV metadata (smpl/atem/slic/phrs/meta chunks), or when MPC ignores a sample's loop, root note, tempo or slices.
---

# Prepare MPC-ready WAV samples

MPC reads sampler metadata only from its own chunk set. Read the spec pages as you need them:

- Chunk list, parse rules, precedence: [../../docs/overview.md](../../docs/overview.md)
- Audio formats: [../../docs/audio-format.md](../../docs/audio-format.md)
- Root note / tune / trim / loop: [../../docs/smpl-chunk.md](../../docs/smpl-chunk.md)
- Slices and key (JSON): [../../docs/atem-chunk.md](../../docs/atem-chunk.md)
- Binary slices, patched phrase: [../../docs/slic-and-phrs-chunks.md](../../docs/slic-and-phrs-chunks.md)
- Tempo: [../../docs/meta-chunk.md](../../docs/meta-chunk.md)
- What MPC ignores: [../../docs/ignored-chunks.md](../../docs/ignored-chunks.md)

Tools: [../../examples/make_mpc_wav.py](../../examples/make_mpc_wav.py) (writer) and
[../../examples/dump_mpc_wav.py](../../examples/dump_mpc_wav.py) (reader, prints the "MPC view"). Both are
Python 3 standard library only; reuse or adapt them rather than writing a RIFF writer from scratch.
Run them from the repository root; the commands below give their paths from there.

## Establish first

1. Per sample: is it a pitched one-shot/keygroup sample (needs root note, maybe tune and loop) or a loop
   (needs tempo, maybe bars, slices, key)? Get the values from the user or from existing metadata; do not
   guess a root note or key from the file name unless the user asks you to.
2. Where the values come from today: `dump_mpc_wav.py` shows `acid`, `inst`, `cue `/`LIST` and `smpl` data
   from other software. Those (except `smpl`) are ignored by MPC and must be converted.
3. Whether the files must stay usable in other software (then keep their other chunks, which MPC ignores).

## Workflow

1. Check the audio is loadable: mono or stereo; PCM 8/16/24/32-bit or float 32/64 with format tag 3. Convert
   multichannel, RF64, compressed or extensible-float files first.
2. Write the chunks in MPC's order: `fmt `, `atem`, `slic` (if slices), `phrs` (if patched phrase), `smpl`,
   `meta` (if tempo), `data` last. `make_mpc_wav.py` does this; it copies the audio unchanged but drops
   all other chunks. If other chunks must be kept, insert the MPC chunks yourself before `data` using the
   layouts in the docs.
   ```sh
   python3 features/formats/wav-metadata/examples/make_mpc_wav.py --input in.wav -o out.wav ...
   ```
3. Run the dumper on every output and compare the MPC view with what you intended. Treat any `WARNING`
   or `ERROR` as a failure; with `--strict` the exit status is 1 for either.
   ```sh
   python3 features/formats/wav-metadata/examples/dump_mpc_wav.py --summary --strict <file>.wav
   ```
4. If a device is available, load one file of each kind on MPC and confirm.

## Validation checklist

- [ ] `dump_mpc_wav.py --strict` exits 0 (no errors and no warnings).
- [ ] Root note: `smpl` `dwMIDIUnityNote` and the Akai extension `orig_pitch` agree.
- [ ] End is **frames - 1** for a full-length sample, as MPC writes, not the frame count.
- [ ] Looping sample: one loop record, its end = sample end, Akai `looptype` 2. Non-looping: 0 loops, `looptype` 0.
- [ ] Tempo: `meta` = BPM × 1000, never 0; same tempo in `phrs` if present.
- [ ] Key: `atem` `value1` has `"version": 1`, a sharp note name and one of the 12 storable scale names.
- [ ] Slices: `atem` and `slic` agree; `phrs` (if any) comes after them with the same slice count.
- [ ] Every MPC chunk has an even size; `atem` JSON is NUL-padded to even length, pad counted in the size.

## Pitfalls

- MPC uses the `smpl` loop **end as the sample end**. A sustain loop followed by a release tail loses the tail
  in MPC.
- `smpl` decides the loop on/off state even if `atem` says otherwise, because MPC writes and reads `smpl`
  after `atem`.
- `dwMIDIPitchFraction`, `acid` tempo/root, `inst` tuning and cue markers are all ignored. Tune goes only in
  the Akai extension (`semitune` + `finetune` cents); key only in `atem`.
- An odd-sized MPC chunk (or an odd `data` chunk followed by more chunks) desynchronises MPC's parser and
  silently loses everything after it.
- A `phrs` chunk whose slice count does not match the slices already read makes the whole file fail to load.
- 32-bit float written as `WAVE_FORMAT_EXTENSIBLE` loads as noise.
- More than one `smpl` loop together with the Akai manufacturer ID corrupts the extension.
- Missing fields in `atem` slice objects get unspecified values: write all ten fields.
- MPC drops every chunk it does not know when it re-saves a sample, and its own files understate the `RIFF`
  size: never trust the `RIFF` size when reading.
- Browser previews for non-audio files are a naming convention, not metadata:
  [../../../expansions/docs/content-types.md#previews](../../../expansions/docs/content-types.md#previews).
