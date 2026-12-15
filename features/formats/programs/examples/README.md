# Program file format examples

| File | What it is | Origin |
| --- | --- | --- |
| `000-Init.xid` | A drum pad (instrument) preset exactly as MPC ships it: gzip stream, five-line `ACVS` header with data type `SerialisableInstrumentData`, then JSON. The `data` object is one [instrument](../docs/drum-and-keygroup-programs.md#instrument) at version 27, with an empty `layersv` array (pad presets carry sound-shaping settings, not samples). | Copied unmodified from MPC factory content (`InstrumentPresets/Drums`) |
| `000-Init.xid.decompressed.txt` | The same file after `gzip -dc`, for reading. The first five lines are the header; the JSON starts on line 6. | Derived from the file above |
| `minimal-drum-legacy.xpm` | A minimal drum program in the **legacy XML** encoding ([docs/legacy-xml-programs.md](../docs/legacy-xml-programs.md)): pads 1 and 2 with one layer each, referencing `Kick.wav` and `Snare.wav` in the same directory as the `.xpm`. No sample files are included. | Hand-written and checked against the parser logic. **Not yet load-tested in MPC.** |

There is no stand-alone JSON `.xpm` example yet: MPC's factory content ships programs embedded in track
files rather than as `.xpm` files, and those are too large to include. To obtain one, save any program from
MPC and decompress it as shown in the [README](../README.md#quick-start).

To inspect the preset:

```sh
gzip -dc 000-Init.xid | head -5
gzip -dc 000-Init.xid | tail -n +6 | python3 -m json.tool | less
```
