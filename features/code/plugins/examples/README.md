# Examples

These are `plugin.json` descriptor files only. They do not include a plugin binary, so MPC will
ignore these folders until the library each one names is added (a folder whose library file is
missing is skipped). Build the library with the [MPC Plugin SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk).

| Path | What it shows |
| --- | --- |
| [Acme - VST - Wobble/plugin.json](Acme%20-%20VST%20-%20Wobble/plugin.json) | A full descriptor for an instrument: all optional fields, a four-character `uid`, and libraries in a `VST` sub-folder for every host: `VST/wobble-armv7.so` and `VST/wobble-aarch64.so` for 32-bit and 64-bit standalone MPCs, a universal `VST/Wobble.vst` bundle for MPC desktop on macOS (Apple silicon and Intel), and `VST/Wobble.dll` for MPC desktop on x64 Windows. Each host only needs its own library to be present; a host whose library is missing ignores the folder. The library file names are arbitrary. |
| [VST - Plain/plugin.json](VST%20-%20Plain/plugin.json) | The minimum the host accepts: `name` and `file`. With no `manufacturer`, the expected folder name is `VST - <name>`. Listed as an instrument with 0 inputs and 2 outputs. Expects `plain.so` next to the descriptor. Standalone MPC only: MPC desktop ignores a `file` that ends in `.so`. Not recommended for a real plugin: without a `uid` the host cannot match the entry to the ID the plugin reports. |

Both were hand-written and checked against the rules in
[../docs/plugin-folder.md](../docs/plugin-folder.md).
