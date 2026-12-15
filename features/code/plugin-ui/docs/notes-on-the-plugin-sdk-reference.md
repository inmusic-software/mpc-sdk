# Notes on the MPC Plugin SDK's skin reference

The [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk) documents the skin format in
[`docs/ui-reference.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/ui-reference.md), with related material in [`docs/plugin-folder-format.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/plugin-folder-format.md) and
[`docs/supported-devices.md`](https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/supported-devices.md). Checked against MPC's behaviour, the following statements there
are inaccurate or incomplete. Everything else in those files about the lookup and fallback
behaviour agrees with this folder.

## 1. Order of the probes for the skin folder (`ui-reference.md` §1.2)

The SDK says MPC searches `<plugin location>/<Manufacturer> - VST - <Name>/Plugin Skins/` and,
"as fallbacks", the same path under `Instruments/`, `Insert Effects/` or `Plugin/`, then
`<plugin location>/<Name>/Plugin Skins/`.

Actual behaviour ([skin-locations.md](skin-locations.md#the-probes-within-one-location)):

- The type subfolder is tried **first**, not as a fallback: `<L>/<type>/<folder>/Plugin Skins/`,
  then `<L>/<folder>/Plugin Skins/`, then `<L>/<Name>/Plugin Skins/`.
- Only the type subfolder matching the plugin is tried: `Instruments` for an instrument,
  `Insert Effects` for an effect. A skin under the other one is not found.
- `Plugin/` is never used.
- There is more than one location; all three probes are made in one location before the next.
  For an SDK plugin in `VST2 Plugins/` this means a copy of its skins in a drive's `Synths/`
  folder takes precedence over the copy inside the plugin folder.

For a plugin laid out as the SDK describes (`VST2 Plugins/<folder>/Plugin Skins/`) the result is
the same.

## 2. Missing `Q-Links.json` (`ui-reference.md` §1.3 and §8.5)

The SDK says that when `Plugin Skins/` exists but has no `Q-Links.json` (§1.3), or when
`Q-Links.json` "is absent" (§8.5), the knobs are auto-mapped sequentially (parameter *i* to page
*i* / 16, Q-Link (*i* mod 16) + 1).

Actual behaviour: a missing `Q-Links.json` is replaced by MPC's **default** Q-Links file, the
same column-major mapping a plugin with no `Plugin Skins/` folder gets (parameters run down the
columns from the top-left knob, repeated every 16 parameters). The sequential mapping is used
only when a Q-Links file **is found but fails to parse**. See
[default-skins.md](default-skins.md).

## 3. The plain files as "the fallback" (`ui-reference.md` §8.4)

The SDK says `TUI.json` and `Q-Links.json` with no suffix "must always exist as the fallback".
MPC does not require them; if no candidate matches the current hardware, it uses its built-in
default skin for that file rather than any other variant. The advice to ship the plain files
stands; the reason is that a variant alone leaves all other hardware on the default skin.

## 4. `8by1` is not Force-only (`supported-devices.md`, `ui-reference.md` §8.4)

`supported-devices.md` presents `Q-Links - 8by1.json` as the variant for Force. MPC also uses
the `8by1` suffix on the **MPC XL**, whose 16 Q-Links are in one row (shown as two banks of 8).
A Force-specific mapping should be named `Q-Links - Force.json`; an `8by1` file should work on
both. The full product-to-suffix table is in [hardware-variants.md](hardware-variants.md); note
in particular that the MPC Live II's product name is `MPC Live Mk II`.

## Not covered by the SDK (by design)

The SDK targets external VST2 plugins on standalone MPC. These are documented here instead:

- skin locations for desktop VST2, VST3 and Audio Unit plugins, and the VST3/Audio Unit
  fallback to the `VST` folder ([skin-locations.md](skin-locations.md));
- the desktop `GUI-ProgramEdit.json`, `GUI-Popout.json` and `GUI.json` files
  ([desktop-skins.md](desktop-skins.md));
- legacy XML layouts ([legacy-xml-layouts.md](legacy-xml-layouts.md)).
