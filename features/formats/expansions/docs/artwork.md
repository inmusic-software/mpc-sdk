# Expansion artwork

Each expansion has **one** cover image. It is used for the expansion's badge in the browser, in the desktop
expansion manager, and in the `.xpn` import dialog.

## File

| Property | Rule |
| --- | --- |
| Location | Inside the expansion folder, at the path given by `<img>` in [`Expansion.xml`](expansion-xml.md). Normally the top level. |
| File name | Free. `Expansion.png` or `Expansion.jpg` is the convention. |
| Formats | PNG or JPEG |
| Extensions | `.png`, `.jpg`, `.jpeg` (case-insensitive) |
| How the format is chosen | By extension only: `.png` is decoded as PNG, **anything else is decoded as JPEG**. A PNG saved with a `.jpg` name will not load. |

Inside a `.xpn`, `<img>` must match the archive entry name exactly, including case. Keep the image at the
archive root and use a simple name.

## Size and shape

MPC does not enforce a size or aspect ratio. What it does with the image:

| Place | Treatment |
| --- | --- |
| Standalone | If the image is wider or taller than 200 px it is resampled to exactly **200 x 200**. A non-square image is therefore distorted. |
| Desktop browser and manager | Scaled for display. |
| Desktop `.xpn` import dialog | Scaled to fit inside a 200 x 200 box, keeping aspect ratio. |

Recommendations:

- Make it **square**.
- The cover art of the factory expansions is PNG, 8-bit RGB, about 700 x 700 px. That is a good target:
  large enough for desktop, and cheap to downscale on standalone.
- Avoid very large images: every expansion's image is decoded when expansions are scanned, and on
  standalone that happens each time a drive is inserted.
- Do not rely on transparency.

## Missing or broken artwork

If `<img>` is absent, names a file that does not exist, or the file cannot be decoded, the expansion is still
listed, with a blank badge. No error is reported.
