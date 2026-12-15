# Examples

All examples here are **constructed** from the specification in [../docs/](../docs/); none is a capture
from a real unit. They illustrate the byte layouts and the required ordering.

| File | What it is |
| --- | --- |
| [handshake.txt](handshake.txt) | Annotated hex of a connection: MPC's unsolicited pong, the host's broadcast ping, the identifying pong, and keep-alive pings. |
| [clip-grid-update.txt](clip-grid-update.txt) | Annotated hex of a host painting part of the clip grid (scene count, track type/name/colour, clip states/colours/names, selection, tempo and position), followed by a touch gesture from MPC and the host's response. |
| [mpc_live_control.py](mpc_live_control.py) | Dependency-free Python 3 message builders (`ping`, `sysex`, `set_text`, `set_colour`, `clip_state`, …) and a decoder for SysEx received from MPC. Running it prints the host-to-MPC byte strings used in the two `.txt` files. It does not open a MIDI port; pass the returned `bytes` to the MIDI library of your choice. |

In the `.txt` files, `TX` is host → MPC and `RX` is MPC → host; lines starting with `#` are commentary.
