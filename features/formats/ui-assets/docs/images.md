# Images

Every image MPC takes from a third party. Sizes are in pixels. Follow the link in the last column
for the full rules; this table is a summary and the linked page is the authority.

## Images you supply

| Image | Where MPC shows it | File | Formats | Size | How MPC fits it | Without it | Spec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Launcher tile | The launcher's tile in the touchscreen mode menu | `button.png` in the launcher folder | PNG, transparency supported | 70 × 70 | Larger images scaled down to fit, keeping proportions. Smaller ones drawn at their own size, centred, not enlarged. | First letter of the name in a rounded box | [launcher-format.md](../../../code/launchers/docs/launcher-format.md#tile-buttonpng) |
| Expansion cover | The expansion's badge in the browser, the desktop expansion manager and the `.xpn` import dialog | Any name, given by `<img>` in `Expansion.xml` | PNG or JPEG, chosen by extension (`.png` is PNG, anything else is decoded as JPEG); do not rely on transparency | Square, about 700 × 700 | Standalone: resampled to exactly 200 × 200 if larger, so a non-square image is distorted. Desktop: scaled to fit. | Blank badge | [artwork.md](../../expansions/docs/artwork.md) |
| Plugin preset bank image | The tile of a bank of presets, in a plugin's preset list in Sounds mode | `bankimage.png` in the bank's folder, beside its preset files | PNG | 270 × 110 | As for the Sounds mode tile | Grey tile with the bank name | [Plugin preset bank image](#plugin-preset-bank-image) below |
| Plugin Sounds mode tile | An instrument plugin's tile in the Plugins view of Sounds mode | `Plugin Skins/browser_images/soundsmode.png` or `.jpg` | PNG (preferred, for rounded corners) or JPEG | 270 × 110 | Not scaled; drawn from the top-left, cropped if larger. The plugin name is not drawn, so put it in the image. A square image is instead scaled into the right half, with the name on the left. | Grey tile with the plugin name | [browser-images.md](../../../code/plugin-ui/docs/browser-images.md) |
| Plugin Track Edit icon | The TRACK EDIT button of the Main mode panel, on an instrument plugin's track | `Plugin Skins/browser_images/trackedit.png` or `.jpg` | PNG (preferred, for a round icon) or JPEG | 64 × 64 | Not scaled; centred in a 194 × 70 button and cut off if larger | Generic plugin icon | [browser-images.md](../../../code/plugin-ui/docs/browser-images.md) |
| Plugin skin images | Backgrounds, film-strip knobs, buttons and other controls on a plugin's skin pages | Any name, referenced from a skin JSON file by a path relative to that file | PNG or JPEG; film strips PNG, frames stacked vertically | Your choice, within the drawing area below | As set by the component | Nothing drawn for that image, no error | The MPC Plugin SDK's [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md); locations in [skin-files.md](../../../code/plugin-ui/docs/skin-files.md) |

Effect plugins cannot supply an icon: every external effect is shown with the same "External
plugin" icon in the effect lists.

## Plugin preset bank image

In Sounds mode, tapping a plugin's tile lists its presets (`.xpl` files). When the presets come
from more than one source, MPC groups them into **banks** and shows each bank as a folder tile.
`bankimage.png` gives a bank's tile a picture.

This is not the same as an [MPC Expansion](../../expansions/README.md). Plugin preset banks are
installed in a separate folder, described below.

### Banks

| Bank | Name on the tile | Where its presets are | When it appears as a bank |
| --- | --- | --- | --- |
| Factory | `Factory` | The plugin's factory preset folder | Only when the plugin also has at least one expansion preset bank |
| Expansion preset bank | The bank folder's name | One folder per bank, see below. Desktop only. | Always |
| User | `User` | The user's preset folders for the plugin | Always, when there are user presets |

Expansion preset banks for a plugin are read from one folder per bank, on desktop only:

| Platform | Folder |
| --- | --- |
| macOS | `/Library/Application Support/inMusic/Plugin Expansions/<folder name>/Preset Banks/<bank name>/` |
| Windows | `C:\ProgramData\inMusic\Plugin Expansions\<folder name>\Preset Banks\<bank name>\` |

`<folder name>` is `<Manufacturer> - <Format> - <Plugin name>`, the same form as the plugin's skin
folder ([skin-locations.md](../../../code/plugin-ui/docs/skin-locations.md)). Preset files are found in
the bank folder and its subfolders. Standalone MPC has no expansion preset bank folder, so on
standalone the factory presets are never grouped into a bank.

### The file

| Rule | Detail |
| --- | --- |
| Name | Exactly `bankimage.png` |
| Location | Beside the bank's first preset file, taking the presets in name order, ignoring case. Keep the presets directly in the bank folder and put `bankimage.png` there too. |
| Size | 270 × 110, the size of a Sounds mode tile |
| Drawing | The same as a plugin's Sounds mode tile ([browser-images.md](../../../code/plugin-ui/docs/browser-images.md#sounds-mode-tile)): a non-square image is drawn unscaled from the top-left with no bank name over it, so put the name in the image; a square image is scaled into the right half of a grey tile, with the bank name on the left. |
| Without it | A grey tile with the bank name |

> **TODO:** the bank image has not been tested on a device.

## Screen areas you draw into

| Area | Size | Spec |
| --- | --- | --- |
| A plugin skin tab, on the standalone touchscreen | 1280 × 628, starting 110 px from the top of the screen | The MPC Plugin SDK's [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md) |
| A plugin skin overlay | 1280 × 800, full screen | The MPC Plugin SDK's [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md) |
| A desktop plugin panel or window (`GUI*.json`) | TODO | [desktop-skins.md](../../../code/plugin-ui/docs/desktop-skins.md) |
| The MPC screen in Controller Mode, drawn from a computer | 1280 × 800 on every current model, fixed | [protocol.md](../../../protocols/controller-mode-screen/docs/protocol.md) |

The standalone touch interface is 1280 × 800 on every model ([mpc-models.md](../../../../docs/mpc-models.md)).

## Practical advice

- Make images at the size in the table. Where MPC does not scale (the plugin tile and icon), any
  other size is cropped or leaves a gap.
- Use file names exactly as given, including case. The standalone file system is case-sensitive.
- MPC reports no error for a missing or unreadable image. It falls back to the default shown in
  the table.
- MPC keeps plugin images it has loaded until it restarts.
