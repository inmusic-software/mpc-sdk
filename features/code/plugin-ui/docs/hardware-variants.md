# Hardware-variant skin files

Any skin file can have variants for particular hardware, named

```
<base name> - <suffix>.json
```

for example `TUI - MPC X.json`, `Q-Links - MPC.json`, `Q-Links - 8by1.json`,
`GUI-Popout - MPC XL.json`. The base names are listed in [skin-files.md](skin-files.md).

## Which hardware

The hardware is the MPC or Force that MPC is driving:

- **Standalone:** the device itself, MPC or Force.
- **Desktop:** the MPC connected as a controller. MPC desktop does not use Force as a controller,
  so `Force` variants apply only on Force itself, and `GUI*` files (desktop-only) never have a
  useful `Force` variant. With nothing connected, no suffix is tried and only the plain names
  (`TUI.json`, `Q-Links.json`, `GUI-ProgramEdit.json`, ...) are used.

When the hardware changes, the skin is reloaded with the new candidate list.

## Suffixes, most specific first

1. ` - <ProductName>`
2. ` - <SimpleName>`
3. ` - <Q-Link layout>`
4. no suffix

The suffix loop is the outer loop and the base-name loop the inner one (see
[skin-files.md](skin-files.md#search-order-for-one-file)).

| Product | `<ProductName>` | `<SimpleName>` | `<Q-Link layout>` |
| --- | --- | --- | --- |
| MPC X | `MPC X` | `MPC` | `4by4` |
| MPC X SE | `MPC X SE` | `MPC` | `4by4` |
| MPC Live | `MPC Live` | `MPC` | `1by4` |
| MPC Live II | `MPC Live Mk II` | `MPC` | `1by4` |
| MPC Live III | `MPC Live III` | `MPC` | `1by4` |
| MPC One | `MPC One` | `MPC` | `1by4` |
| MPC One+ | `MPC One+` | `MPC` | `1by4` |
| MPC Key 61 | `MPC Key 61` | `MPC` | `1by4` |
| MPC Key 37 | `MPC Key 37` | `MPC` | `1by4` |
| MPC XL | `MPC XL` | `MPC` | `8by1` |
| MPC Studio mk II (desktop controller) | `MPC Studio 2` | `MPC` | `Single` |
| Force (standalone only) | `Force` | `Force` | `8by1` |

Notes:

- The MPC Live II's product name is **`MPC Live Mk II`**, not `MPC Live II`. A file named
  `TUI - MPC Live II.json` is never used.
- On Force, `<ProductName>` and `<SimpleName>` are both `Force`, so `TUI - Force.json` is tried
  twice; this is harmless.
- The **MPC XL** has its Q-Links in a single row of 16. It uses the `8by1` suffix (two 8-knob
  banks shown side by side), so a `Q-Links - 8by1.json` written for Force also applies to the
  MPC XL.
- The layouts are: `4by4` (16 knobs in a 4 × 4 grid), `1by4` (a column of 4), `8by1` (a row of
  8; also used for a row of 16), `Single` (one knob).
- The second-generation MPC One and MPC Key 37 report the same product names as the originals;
  they cannot be told apart by skin file name.
- Older controllers (MPC Renaissance, MPC Studio, MPC Element, MPC Touch, MPC Studio Black) are not
  used as controllers by MPC 3, so they only ever get the plain file names.
- MPC Sample does not use skins at all.
- The table covers the models MPC 3.11 knows about.

## Example: the candidate list on MPC Live II

Touchscreen:

```
TUI - MPC Live Mk II.json
TUI - MPC.json
TUI - 1by4.json
TUI.json
```

Desktop Program Edit panel, with an MPC Live II connected to MPC desktop:

```
GUI-ProgramEdit - MPC Live Mk II.json
GUI - MPC Live Mk II.json
GUI-ProgramEdit - MPC.json
GUI - MPC.json
GUI-ProgramEdit - 1by4.json
GUI - 1by4.json
GUI-ProgramEdit.json
GUI.json
```

If none of these is in the plugin's folder, the remaining steps in
[skin-files.md](skin-files.md#what-happens-when-no-candidate-exists-in-the-plugins-folder) apply,
using the same suffix order wherever they look.

## Guidance

- Always ship the plain `TUI.json` and `Q-Links.json`. A variant alone does not cover other
  hardware: on hardware it does not match, MPC falls back to its **default** skin for that file,
  not to another variant.
- Prefer the `<Q-Link layout>` suffix to product names; it covers every product with that knob
  layout, including future ones.
- `TUI` and `Q-Links` variants are chosen independently. If a `Q-Links` variant refers to tabs
  (by number) that differ from the `TUI` file chosen on the same hardware, the knobs will not
  match the screen. Keep tab numbering identical across variants, or ship matching variants of
  both files.
