# OLED displays

Some models have small monochrome OLED displays, usually one above each Q-Link knob. The computer
draws on them with SysEx.

| Model | Displays | Display index |
| --- | --- | --- |
| MPC X, MPC X SE | 17: one per Q-Link and one Master display | 0–15 = Q-Link 1–16, 16 = Master |
| MPC XL | one per Q-Link and one Master display | 0–15 = Q-Link 1–16, 16 = Master |
| Force | one per knob | 0–7 = knobs 1–8 |

The MPC software draws a volume bar on the MPC XL Master display. On Force it draws the eight knob
displays for the current knob bank, and also sends display 16.

> **TODO:** whether MPC Live has any OLED displays.

## Display geometry

Each display is 128 × 32 pixels, monochrome. It is addressed in **pages** of 8 pixel rows:

- Pages 0–3, top to bottom.
- Columns 0–127, left to right.
- One byte is one column of one page: bit 0 is the top pixel of the page, bit 7 the bottom.
  A set bit is a lit pixel.

A full display is 4 pages × 128 columns = 512 bytes.

## Drawing a rectangle

Both drawing messages write a rectangle of pages and columns. The data bytes run page by page,
and within each page column by column, from the start to the end (inclusive):

```
for page in startPage..endPage:
    for column in startColumn..endColumn:
        byte(page, column)
```

The MPC software sends only the rectangle that changed since the last update.

### Send packed display data (`0B`)

```
F0 47 7F <model ID> 0B <length MSB> <length LSB>
   <display> <startPage> <endPage> <startColumn> <endColumn>
   <packed data…>
F7
```

- `length` = 5 + the number of packed data bytes.
- **Packing**: SysEx data bytes can carry only 7 bits, so the 8-bit image bytes are joined into
  one bit stream, most significant bit first, and cut into 7-bit groups. Each group is one SysEx
  byte. The last group is padded with zero bits.

  ```
  SysEx byte 1: data0 bits 7–1
  SysEx byte 2: data0 bit 0,   data1 bits 7–2
  SysEx byte 3: data1 bits 1–0, data2 bits 7–3
  …
  ```

  Every 7 image bytes become 8 SysEx bytes. A full display (512 bytes) packs to 586 bytes.

This is the format the MPC software uses.

```python
def pack(data):
    out, acc, bits = [], 0, 0
    for b in data:
        acc = (acc << 8) | b
        bits += 8
        while bits >= 7:
            bits -= 7
            out.append((acc >> bits) & 0x7F)
    if bits:
        out.append((acc << (7 - bits)) & 0x7F)
    return out
```

### Send unpacked display data (`0C`)

Same layout as `0B`, but each image byte is sent as two SysEx bytes: the high nibble, then the
low nibble. `length` = 5 + twice the number of image bytes. Simpler to produce, but nearly twice
the size of packed data.

### Fill display (`0A`)

Fills a rectangle with one repeated byte:

```
F0 47 7F <model ID> 0A 00 07
   <display> <startPage> <endPage> <startColumn> <endColumn> <fill high nibble> <fill low nibble>
F7
```

The MPC software uses it to clear a whole display: pages 0–3, columns 0–127, fill `0` `0`.

> **TODO:** confirm that other fill bytes (for example `F` `F` for all lit) work.

## Pacing

The MPC software checks for changed displays 50 times a second. On MPC X, MPC X SE and Force it
sends at most one changed display per check, so display messages are at least 20 ms apart. On MPC
XL it sends every changed display in the same check. MPC desktop sends one per check on every model.
Follow the same pattern: one display every 20 ms is known to work on every model.

> **TODO:** the minimum safe interval between display messages.
