# MIDI Learn maps — examples

| File | What it shows |
| --- | --- |
| [`Acme Keys 25.xmm`](Acme%20Keys%2025.xmm) | Hand-written map for a fictional controller, format version 0.2. `Manufacturer="Acme"`, so it is listed under **Factory › Acme** and MPC never rewrites it. Two ports named `Acme Keys 25`, and a preamble that sends one harmless MIDI Identity Request (`F0 7E 7F 06 01 F7`) when the device is connected with CONTROL on. All 121 targets are listed. 30 are assigned: pads 1–16 to notes 36–51 on channel 10 (type 4, Note); Q-Links 1–8 to CC 70–77 on channel 1 (type 5, Abs CC); Play CC 118, Stop CC 117, Tap Tempo CC 116 and Undo CC 115 (type 3, Fixed Button); Record CC 119 (type 1, Toggle Button); Main Volume CC 7 (type 5). |
| [`Akai MPK mini 3.xmm`](Akai%20MPK%20mini%203.xmm) | Unmodified copy of a factory map shipped with MPC (factory set 2.9.0.21), for reference. It is the most complete factory example: format version 0.3 with `<device>`, a 254-byte sysex preamble that configures the controller, and `<shouldSyncMidi/>`. Like many factory maps, it omits four targets (117–120) that were added after it was written, so the validator warns about them. Run `xmm_tool.py dump` on it to see the decoded preamble and assignments. |

Neither file is short: a correct map lists every target, so even a small map has 121 pairings.
Both files pass `xmm_tool.py check`. With `--strict`, the MPK mini 3 map fails because of the
four missing targets. This is expected: it is kept as an unmodified copy of the factory map. Maps
you write should list every target and pass `--strict`.

The Acme map is illustrative: there is no such device, and it has not been loaded in MPC with
hardware. To try it with a real controller, change the port names and `Mapping_*` values to match
your controller.
