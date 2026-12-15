# MIDI controller scripting — examples

| File | What it shows |
| --- | --- |
| [`my-controller/myController.ini`](my-controller/myController.ini) | A minimal device definition: one input port and one output port, each with two alternative names, the script file name and the interface version. No `checksum`. |
| [`my-controller/myController.lua`](my-controller/myController.lua) | A minimal but complete script for an imaginary controller: transport buttons handled in the script with LED feedback driven by property listeners; faders handled in the script and scaled to track volume with bounds checking; a tap-tempo button, relative encoders and drum pads mapped directly to MPC controls; state reset in `OnLoad` and complete clean-up in `OnUnload`. |

## Using the example

The device is imaginary, so the example will load but do nothing useful until its port names and
note/CC numbers are changed to match real hardware. Follow the
[quick start](../README.md#quick-start).

To try it without hardware on macOS, create an IAC Driver bus, put its port name in the `input`
and `output` lines, and send notes and CCs to that bus from another application.

## How the example was checked

- `.ini`: written against the parser rules in the
  [`.ini` file reference](../docs/ini-file-reference.md) and passes
  [`check_controller_script.py`](../skills/write-mpc-controller-script/check_controller_script.py).
- `.lua`: syntax-checked with Lua 5.4 (`luac -p`) and exercised against a mock of the interface
  (load, handlers, unload, reload; all mappings and listeners removed on unload). Every interface
  member it uses is listed in the [interface reference](../docs/api-reference.md).
- It has **not** been run inside MPC.

## More examples

The official controller scripts that MPC installs are the best larger examples. They are in the
system `Devices` directory of an MPC installation (see
[Script locations](../docs/script-locations.md)) and are not reproduced in this repository.
