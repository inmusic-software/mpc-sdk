# Browser images: Sounds mode tile and Track Edit icon

Besides its skin, an instrument plugin can give MPC two small pictures, shown outside the
plugin's own pages:

| Image | File | Size | Where MPC shows it |
| --- | --- | --- | --- |
| Sounds mode tile | `browser_images/soundsmode.png` or `.jpg` | 270 × 110 | The plugin's tile in the 4 × 4 grid of the **Plugins** view in **Sounds** mode |
| Track Edit icon | `browser_images/trackedit.png` or `.jpg` | 64 × 64 | The **TRACK EDIT** button on the Main mode panel of a plugin track |

Both are optional. Without them Sounds mode shows a plain grey tile with the plugin name, and the
Track Edit button shows a generic plugin icon. MPC's own instruments have both.

The [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk) (`docs/plugin-images.md`) covers how to design
the images and has a tool that draws them. This page records what MPC does with them.

Sounds mode and the Main mode panel are part of MPC's touch interface, so the images appear:

- on a standalone MPC's touchscreen;
- with MPC desktop, on the screen of an MPC connected in [Controller Mode](../../../protocols/controller-mode/README.md),
  which shows the same touch interface. MPC desktop's own window does not show them.

MPC looks for the images in the plugin's `Plugin Skins` folder whatever the plugin's format, so on
desktop they work for VST2, VST3 and Audio Unit instruments, using the desktop skin locations.

These facts were checked on standalone MPC from 3.10.x.

## Files

The images live in a `browser_images` folder inside the plugin's `Plugin Skins` folder, which MPC
finds as described in [skin-locations.md](skin-locations.md). A plugin may have the images without
any skin files.

```
<Manufacturer> - VST - <Name>/
  Plugin Skins/
    TUI.json             optional
    Q-Links.json         optional
    browser_images/
      soundsmode.png     Sounds mode tile, 270 × 110
      trackedit.png      Track Edit icon, 64 × 64
```

| Rule | Detail |
| --- | --- |
| Folder name | `browser_images`, lower case |
| File names | Exactly `soundsmode` and `trackedit`, lower case. The standalone file system is case-sensitive. |
| Extensions | `.png` or `.jpg`. `.jpeg` is not looked for. |
| Both present | The `.png` is used. |
| Plugin kind | Instruments only. Effects are not listed in Sounds mode and have no plugin track, so MPC never looks for an effect's images. Every external effect gets the same "External plugin" icon in the effect lists. |
| Caching | MPC keeps an image it has loaded until it restarts. Restart MPC after replacing one. |

## Sounds mode tile

Each cell of the Plugins grid is 270 × 110 pixels. What MPC draws depends on the image's shape:

| Image | Result |
| --- | --- |
| Not square | Drawn at its own size from the cell's top-left corner, **not scaled**, and the plugin name is **not** drawn. A larger image is cropped; a smaller one leaves part of the cell empty. Make it exactly 270 × 110, with the name in the picture. |
| Square, any size | Scaled to fit the right half of the cell, with the plugin name drawn as text on the left of a standard grey tile. |
| None | Standard grey tile with the plugin name in the middle. |

MPC's own tiles have rounded corners with a radius of about 4 pixels, transparent outside the
curve. Use PNG for any transparency; JPEG has none.

## Track Edit icon

The button is 194 × 70 pixels. The image is centred in it and **not scaled**; anything larger
than the button is cut off. MPC's own icons are 64 × 64: a circle cut from a close-up of the
instrument's screen, with a white arrow pointing right drawn into the image. There is no room
for text.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Grey tile with the plugin name | The file is not at `Plugin Skins/browser_images/soundsmode.png` (exact, lower case); or the plugin's manufacturer and name do not match its folder name (then its skin is missing too); or the plugin is an effect. |
| Tile cut off, or with a gap | The image is not exactly 270 × 110. |
| Small picture on the right, name on the left | The image is square. |
| No name on the tile | Expected for a non-square image. Put the name in the image. |
| Old image still shown | Restart MPC. |
| Generic icon on TRACK EDIT | `trackedit.png` is missing or misnamed, or the track is not a plugin track. |
