# Examples

| File | What it is |
| --- | --- |
| [drum-and-synth-scene.spec.json](drum-and-synth-scene.spec.json) | Hand-written input for `mcn_tool.py build`: starts from the new-project defaults and changes a few controls |
| `drum-and-synth-scene.mcn` | The scene built from that spec in the **current encoding** (gzip + ACVS header + JSON), as MPC writes today. View it with `gzip -dc` or `mcn_tool.py dump`. |
| [legacy-xml-scene.mcn](legacy-xml-scene.mcn) | A small hand-written scene in the **legacy XML encoding**, which current MPC still loads. It sets three mappings in bank A and leaves every other mapping as it was. |

What the example scene changes from the defaults:

| Control | Banks | Mapping |
| --- | --- | --- |
| Pads 1–4 | A | Notes 36, 38, 42, 46 on channel 10, velocity on, no aftertouch |
| Q-Link 1 | all | CC 74 on channel 1, absolute 0–127, touch sends note 0 |
| Q-Link 2 | all | CC 71, absolute, limited to 20–100, no touch note |
| Q-Link 3 | all | CC 21, relative: sends 63 when turned left and 65 when turned right |
| Step Seq | all | CC 80, toggle. The LED follows incoming MIDI only. |
| Copy | all | Unmapped (sends nothing) |
| XY pad | all | X = CC 16, Y = CC 17 on channel 1 |

Rebuild and check (run from the repository root):

```
python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py build features/formats/midi-control-scenes/examples/drum-and-synth-scene.spec.json features/formats/midi-control-scenes/examples/drum-and-synth-scene.mcn
python3 features/formats/midi-control-scenes/skills/create-mpc-midi-control-scene/mcn_tool.py check features/formats/midi-control-scenes/examples/*.mcn
```

## Factory scene structure

The factory `Classic MPC.mcn` is not copied here, because it is 266 KB of repeated XML. It is legacy
XML with one `<Bank number="0">` … `<Bank number="7">` per bank. Each bank holds 67 `<Mapping
control="…">` elements with all 12 child elements, in the same layout as
[legacy-xml-scene.mcn](legacy-xml-scene.mcn). It uses the old names `QLink 1`…`QLink 16`,
`Prog Edit` and `Prog Mix`, which current MPC skips. See
[scene-locations.md](../docs/scene-locations.md#factory-scenes).
