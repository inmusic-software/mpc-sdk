# Fonts

The fonts you can use for text that you put on the MPC screen.

## Where you can choose a font

| Place | How | Spec |
| --- | --- | --- |
| Plugin skins: `TUI.json`, and the desktop `GUI*.json` files | The `font` of a component's `textStyle`: `{"version": 1, "name": "Titillium Web", "style": "SemiBold", "height": 26.0}`. `height` is in pixels. | The MPC Plugin SDK's [`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md); [skin-files.md](../../../code/plugin-ui/docs/skin-files.md) |

Nowhere else that takes your content lets you choose a font. Launcher names, preset and program
names, and Q-Link labels are drawn in MPC's own font. The legacy desktop XML layouts
([legacy-xml-layouts.md](../../../code/plugin-ui/docs/legacy-xml-layouts.md)) always use Roboto.

## Families

Two font families are available. **You cannot add a font**: a skin can only name one of these.

| `name` | Notes |
| --- | --- |
| `Titillium Web` | The font of MPC's touch interface. Use it to make a skin look like part of MPC. |
| `Roboto` | The font of the MPC desktop interface. |

The name must match exactly, including case and the space in `Titillium Web`. Other names are not
supported: most silently give Titillium Web.

## Styles

`style` is one of the strings below, matched exactly (case-sensitive). **Any other string silently
gives `Regular`.** Not every family has a face for every style, so some styles give another face:

| `style` | Titillium Web | Roboto |
| --- | --- | --- |
| `Thin` | Thin | Thin |
| `ThinItalic` | Thin Italic | Thin Italic |
| `Light` | Light | Light |
| `LightItalic` | Light Italic (see TODO below) | Light Italic (see TODO below) |
| `Book` | *Regular* | *Regular* |
| `BookItalic` | *Italic* | *Italic* |
| `Regular` | Regular | Regular |
| `Medium` | *Regular* | *Regular* (not Roboto Medium) |
| `Italic` | Italic | Italic |
| `SemiBold` | SemiBold | *Medium* |
| `SemiBoldItalic` | SemiBold Italic | *Medium Italic* |
| `Bold` | Bold | Bold |
| `BoldItalic` | Bold Italic | Bold Italic |
| `Black` | Black | Black |

*Italics* mark a style that gives a different face from its name. In particular, `Medium` gives
`Regular` in both families; to get Roboto Medium, ask for `SemiBold`.

Avoid `LightItalic`: MPC 3.11 loads those faces incorrectly. Use `Light` or `Italic` instead.

## Checking a skin's fonts

MPC reports no error for an unknown font name or style, so a typo gives a working skin in the
wrong font. Copy the names from the tables above.
