# UI

✅ Standalone · ✅ Desktop (wherever the feature is) · ❌ Validator · ❌ Agent skill

Several features let you put your own pictures and colours into the MPC interface: a launcher's
tile in the mode menu, an expansion's cover, a plugin's Sounds mode tile, a plugin skin's
controls, the colours of tracks and pads. Each feature specifies its own files. This folder
collects, in one place, every image MPC will take from you, every place you can set a colour, and
the fonts you can use, with sizes, formats and encodings, so you can design a consistent set of
assets and find the authoritative specification quickly.

It covers only what you can change or add. It does not describe the MPC's own interface.

## Availability

Each item is available where its feature is. See the tables in [docs/images.md](docs/images.md)
and [docs/colours.md](docs/colours.md), and the feature's own README.

## Quick start

- Making artwork for something you ship? Find it in [docs/images.md](docs/images.md), make the
  image at the size given there, and follow the link for the full rules.
- Setting a colour from a file, a script or a protocol? Find the place in
  [docs/colours.md](docs/colours.md) to see how the colour is encoded there. The encodings differ.
- Styling text in a plugin skin? Pick a family and style from [docs/fonts.md](docs/fonts.md).
  You cannot ship your own font.

## Contents

| Path | What it is |
| --- | --- |
| [docs/images.md](docs/images.md) | Every image MPC takes from third parties: file, size, format, how MPC scales it, and what it shows without one; and the screen areas you draw into |
| [docs/fonts.md](docs/fonts.md) | The font families and styles a plugin skin can name, and which face each style gives |
| [docs/colours.md](docs/colours.md) | Every place a third party can set a colour, how the colour is encoded, and the indexed hardware palette |

This folder has no examples or skills of its own. The examples and skills are in the features it
links to.

## Next steps

- The features that take your images: [launchers](../../code/launchers/README.md) (tiles), [expansions](../expansions/README.md) (covers) and [plugin-ui](../../code/plugin-ui/README.md) (skins and Sounds mode tiles).
