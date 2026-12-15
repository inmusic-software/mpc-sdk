# Default skins

MPC has two built-in skins, one for instrument plugins and one for insert-effect plugins
(chosen by whether the plugin reports itself as an instrument). Each consists of a `TUI` file
and a `Q-Links` file only. They are used **per file**: a plugin that ships `TUI.json` but no
`Q-Links.json` gets the default Q-Links, and vice versa (see
[skin-files.md](skin-files.md#what-happens-when-no-candidate-exists-in-the-plugins-folder)).

These defaults are part of MPC's installed resources. Do not modify them, and do not copy them
into a plugin: they reference shared component files by relative path, which do not exist in a
plugin's folder.

## Touchscreen (default `TUI`)

- The page is defined once and repeated for every 16 parameters (a `PartialDescription` with
  offset 16), so a plugin with *N* parameters gets ⌈*N* / 16⌉ pages.
- Each page has 16 sliders in a 4 × 4 grid of 278 × 107 slots, at `x` = 23, 343, 663, 983 and
  `y` = 45, 196, 346, 497, on a `ff1e1d1e` background, with four column-shaped Q-Link focus
  rectangles.
- Each control is the standard `Slider` widget with a focus highlight. Touching it selects its Q-Link bank;
  double-tapping it or pressing Enter opens the large knob overlay.
- A slider whose parameter does not exist (past the last parameter, on the last page) is
  hidden.
- Parameters run **down the columns from the top-left**: parameters 0 to 3 in the left column
  top to bottom, 4 to 7 in the next, and so on.

How the sliders are bound differs:

| Default | Slider binding |
| --- | --- |
| Instrument | Each slider is bound to the **Q-Link at its position** (`PageIndex` handles), so it shows whatever parameter the Q-Links file assigns to that knob. With the default Q-Links this gives the column order above. |
| Insert effect | Each slider is bound directly to a parameter (`Parameter 0` to `Parameter 15`, shifted by 16 per page), in the column order above, whatever the Q-Links file says. |

If the plugin supplies its own `Q-Links.json` but no `TUI.json`, the instrument default page is
still used. It keeps its own page count and names (⌈*N* / 16⌉ pages, named `1`, `2`, …), and
the sliders on page *k* show the Q-Links of tab *k* in the plugin's file. Where the plugin's file
has no tab for a page, that page's sliders are hidden.

## Q-Links (default `Q-Links`)

- Repeated for every 16 parameters, like the default page.
- On each page, the knobs map to the parameters next to them on screen: Q-Link 13, 9, 5, 1
  (the left column, top to bottom) control parameters 0, 1, 2, 3; Q-Links 14, 10, 6, 2 control
  4 to 7; and so on. Bank direction is `Column`.
- Program-mode Q-Link *n* controls parameter *n* − 1.

## On desktop

There is no default `GUI` skin. A plugin that ships no skin at all gets MPC's built-in plugin
panel in Program Edit and its own editor (or MPC's generic parameter editor) in the plugin
window. See [desktop-skins.md](desktop-skins.md).

## When the Q-Links file is broken

If a plugin's own Q-Links file is found but cannot be parsed, MPC does not fall back to the
default Q-Links file. It assigns the knobs sequentially instead: parameter *i* goes to page
*i* / 16, Q-Link (*i* mod 16) + 1, bank direction `Column`. That is not the column order of the
default page, so the knobs do not line up with the sliders. Validate `Q-Links.json` before
shipping it.
