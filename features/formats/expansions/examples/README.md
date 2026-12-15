# Expansion examples

| Path | What it is |
| --- | --- |
| [com.example.mpcsdk.minimalpack/](com.example.mpcsdk.minimalpack/) | A minimal expansion folder: manifest, cover image, and two content folders holding placeholders |
| [com.example.mpcsdk.minimalpack/Expansion.xml](com.example.mpcsdk.minimalpack/Expansion.xml) | Hand-written manifest using every field a third-party pack normally needs |
| [com.example.mpcsdk.minimalpack/Expansion.png](com.example.mpcsdk.minimalpack/Expansion.png) | 700 x 700 RGB PNG placeholder cover (generated artwork, free to replace) |
| [tools/make_xpn.py](tools/make_xpn.py) | Validates an expansion folder against the rules in [../docs/](../docs/) and zips it into a `.xpn` (Python 3, standard library only) |

## About the placeholders

The skeleton contains **no audio and no MPC content files**. `Samples/PLACEHOLDER.txt` and
`Programs/PLACEHOLDER.txt` only mark where content goes and show the naming convention; MPC ignores `.txt`
files. As shipped, the folder loads as a valid but empty expansion: it appears in the expansion list with its
artwork and shows no content.

To turn it into a real pack: rename the folder, change `<identifier>` (and the other fields) in
`Expansion.xml`, replace the image, add content, delete the placeholder files.

Because of the placeholder files, `make_xpn.py --strict` reports warnings and fails on the
skeleton as shipped. This is expected: those warnings go away when you delete the placeholder
files.

## Try it

Run from the repository root:

```sh
# check the manifest and artwork reference
python3 features/formats/expansions/examples/tools/make_xpn.py --check \
    features/formats/expansions/examples/com.example.mpcsdk.minimalpack

# build com.example.mpcsdk.minimalpack.xpn next to the folder
python3 features/formats/expansions/examples/tools/make_xpn.py \
    features/formats/expansions/examples/com.example.mpcsdk.minimalpack
```

- Desktop: drag the resulting `.xpn` onto the MPC window.
- Standalone: copy the **folder** (not the `.xpn`) to `Expansions/` at the root of an SD card or USB drive.

See [../docs/install-locations.md](../docs/install-locations.md).
