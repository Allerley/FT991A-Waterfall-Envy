# FT-991A TFT firmware (TFT_AH067M_V02-00.bin): notes

Everything here comes from static analysis of the stock image (SHA-256 `7df2119ce0d9b9074b1a0720bc20bf6f0189696884b2a8cc069fdf5104582fd4`).

## Firmware facts
- Plain, unencrypted image for the display-board CPU (SH-2A, big-endian), load address `0x0C000000`, runs from SDRAM. TFW is a serial uploader. No checksum found.
- Display 320x240 RGB565. Layout is hard-coded as coordinates and bitmap assets. Image pointer table at `0x0C0F34F8` (1024 x u32); lookup `0x0C037354` returns `&table[idx]`.
- Draw-image routine `0x0C025A00(ctx, &table[idx], x, y, then stack: w, h, 0)` clips to the given w/h and dispatches on image type through a jump table at `0x0C064574`.
- Image header (20 bytes): u16 type, w, h, bpp (0x10), flags, u32 size at +12, u32 data pointer at +16. Types: 3 raw RGB565; 10 row-RLE with 0xF81F colour key; 1 same codec, opaque; 12 RAM-buffer image.
- Row-RLE codec (types 1 and 10, decoder at `0x0C068B94`): h u16 row offsets, then rows of tokens (high bit set = run of (b & 0x7F) copies of the next big-endian RGB565 pixel; otherwise b literal pixels), each row ends with 0x00. Offset 0x00FF marks an empty row, so no real row may start at 0x00FF (the encoder pads one byte). See `tools/img10.py`.

## Main-screen layout (stock, y)
- 0-59 top bar, frequency digits 32x31 at y=18. 61-85 info row. 87 box top.
- Meter: box image 124 (320x115, scope screen) or 145 (320x44, meter-only screens); meter content 314x38 at (3,90). Label overlays 144 (y=94) and 131 (y=110), 36x14.
- R/T markers 9x7 at y=129, scope frame 316x61 at (2,137), soft-key bar image at y=206, keys at y=209.
- Only two screens use the meter: the scope screen (redraw function about `0x0AC28`) and the meter-only screens (about `0x0A4FC`). Meter code: `0x0C014EBE`. Per-update scope code: `0x0C01518A` (labels, marker lines, R/T markers). Frame and buffer draw: `0x0C01584C`.

## Meter images (all 314x38)
- Backgrounds 136-141 (type 1: ALC, COMP, ID, PO, SWR, VDD variants), bars 126, 129, 134, 135, 142, 143 (type 10). Rows 1-14 S scale, 16-21 bar zone (bars drawn clipped by width via the draw w parameter; a rectangle clears rows 106-111), 23 lower axis, 24-36 lower ticks and text. The label column (x < 40) and scale area (x >= 40) are separated by blank columns 38-41, so the two areas can drop different rows.

## Scope
- WATER FALL mode: `0x0C01584C` draws the frame (images 826-832 by span nibble, 825 for case 7), then a 299x29 spectrum buffer at (10,138) and a 299x29 waterfall buffer at (10,168). SPECTRUM mode draws image 159 and one 299x59 buffer.
- Buffers (stride 598): waterfall `0x0C3146B8`, spectrum `0x0C318A76` (together 58 rows ending `0x0C31CE34`), spectrum-only `0x0C374888`. Descriptors in ROM .data at `0x0C26939C` (spectrum-only), `0x0C2693B4` (waterfall), `0x0C2693CC` (spectrum), 24-byte stride, copied to RAM `0x0C37D25C` by the copy table at `0x0C260914`.
- Spectrum update `0x0C015C54` (29 = levels = rows), waterfall update and scroll `0x0C015E98` (scroll loops 28 = rows - 1; quantisation to 29 palette levels is separate and must stay), spectrum-only update `0x0C015A12` (59 = levels and rows, 58 = clamp, 59x59 fill sprites).
- Fill sprites: 29x29 at `0x0C0E3F80` + 7 variants; 59x59 at `0x0C08B4B4`, `0x0C08D000` ... Waterfall palettes 7 x 42 entries at `0x0C0E4628 + 0x54*k`.
- Free space: the 8 frame blocks 825-832 form a contiguous chain (data 38,552 + 20-byte header each) from `0x0C098A20` to `0x0C0E3F80` (308,576 bytes). Only the image table and the headers reference them, so they can be recompressed and repacked. Lite uses about 196 KB of it, Full about 292 KB (it also relocates the waterfall buffer there). Classic Spectrum (spectrum 29 rows) uses about 301 KB, leaving roughly 7.8 KB spare, so the spectrum cannot be made taller than stock without freeing more space.

## What Waterfall Envy Lite changes
- Meter images rebuilt 8 rows shorter using two row maps (label column and scale area), box images 124 and 145 adjusted, label overlays rebuilt 35 px wide.
- Everything under the meter moves up 8 px (R/T markers, frame at y=129, labels, marker lines).
- Frame grows to 73 rows (20 spectrum + divider + 50 waterfall); SPECTRUM mode becomes 71 rows. Frames 825-832 are repacked as type 10, frame 159 and marker lines 152/167 rebuilt.
- Buffers and fill sprites are copied into the freed frame area and the descriptors updated; the original sprite images are left untouched.
- About 63 opcode constants and 24 literal-pool words are changed. The patcher checks each opcode before editing and refuses to run on any file other than the stock image.

## What Waterfall Envy Full adds (on top of Lite)
- Main frequency digits use the 22x21 small-glyph table (the digit-function pool words at `0x0C013918` and `0x0C013BE0` point at `0x0C37D7E8` instead of `0x0C37D7C0`). Draw x becomes 81, 104, 127, dot 150 (7x21), 158, 181, 204, y=16. The last two digits use the 15x17 glyph table `0x0C37D838` (the VFO-B small digits), pool word `0x0C013BF4`, at x=227 and 243, y=20 (bottom aligned with the others).
- The MULTI-knob label (state byte in `@(5,r14)` of `0x0C013C04`, image 737..764 by function) draws at (41,18); the AMP/IPO label at (0,41). MIC gauge image y 53 to 41, its clear rectangles 54 to 42 and 55 to 43.
- Background gradients (images 11-17) are shortened by 12 rows; the info row and everything under it moves up 16 rows; the info-row erase rectangles become (0,45)-(...,70). The CLAR/0 Hz/VFO-B block therefore starts 16 rows higher.
- Scope box image 124 grows to 134 rows at y=71. Its draw arguments no longer fit `mov #imm8`, so the 12-word argument block at `0x0C00AC92` is rewritten. Meter-only box 145 is rebuilt at 52 rows.
- Frame 113..201 (89 rows): 20 spectrum rows + divider + 66 waterfall rows; SPECTRUM mode 87 rows. The stock waterfall buffer holds only 58 rows in place, so the waterfall buffer moves into the freed frame area (pool words `0x0C016000`, `0x0C01622C`, descriptor `0x0C2693B4`).
- The memory-tag text is drawn at (102,0) by `0x0C018F08` and does not collide with the digits at y=16.

## Open items
- Frame-only draw (function menu, settings menu, memory list) moved up with the scope; a thin strip of scale ticks shows under the meter on those screens.
- Touch hit-areas for the scope were not located.
- The header-text function at `0x0C008340` (rect (80,3)-(210,20), text at y=5) could in principle collide with the digits of Full if it appears on the main screen. It was not seen in any test.
- The CLAR label overlaps the VFO-B block in split mode on stock and on Lite.

## Frequency display findings (static analysis; implemented in Full)
- Top-bar function `0x0C009B50` erases the left part of the info row, draws the left-column labels, calls `0x0C013C04`, then the digit function `0x0C0136AC` (or `0x0C013B86` for the alternate display). It runs on every screen.
- Digit function: ten 32x31 glyph images (table indices 19 and 26-34 for 0-9, looked up through a RAM index table at `0x0C37D7C0`), a decimal-point image (index 35, narrower), and twelve 22x21 small glyphs (20-25, 53, 55, 56, 58, 60, 61; RAM index table `0x0C37D7E8`). Draw positions are literals in the code: y=18; x = 45, 79, 113, dot 146, then 157, 191, 225; small digits y=28 at x=259 and 282. Width and height are passed as literals (32, 31 and 22, 21), so any resized glyph needs those literals patched at every call site (0x0C01377A to 0x0C013B7A).
- The glyph images have no 0xF81F key pixels. Their background is 0x632C (grey) and the glyph is white with blended edge pixels, so a resize must work on coverage between those two colours.
- The left column (VFO label, mode, DNR/other labels, a label at y=45) runs down to y=57, and a gauge bar sits at y=53-56. The band is therefore set by the left column as much as by the digits. Shrinking the digits alone does not free any rows; reclaiming rows would also need the left column compacted, the gauge, info row (y=61-85), box top (87) and everything under it (already moved once by Lite) shifted up, and the menu screens (background at y=59) checked for a gap.
- Image 18 is the YAESU splash screen, not the band background.
- The top bar background is a 320x59 vertical gradient, one of seven colour-theme images (indices 11-17, drawn at y=0 by `0x0C009562`). Each row is a single colour, so it can be shortened easily.
- The left column is a stack of opaque labels with almost no blank rows: VFO and mode (y=0-31), label at y=33 (h10), label at y=45 (h12), then the info row labels at y=62 and y=74 (h10 each). Only about 10 rows of gaps exist in the whole stack, of which the 5-row gap between y=57 and y=62 is the largest. That limits how far the band and info row can be pulled up: roughly 4-5 rows with the labels touching, not 8. Digits, gauge and info-row text on the right of x=41 could move further, but the left column cannot.
- The info row (y=59-86) is erased by two rectangles (0,59)-(109,86) and (110,59)-(319,86) after the gauge and digits are drawn, so the digits and gauge must end above the new info-row top before it is moved.


## Settings menu screen (investigated, not patched)

- Draw routine at `0x0C00B300` (called from `0x0C008BC6` for message id 0x40). Layout: "MENU" label image 230 (124x9) at y=133; three row frames (320x19, images 268-270) at y = 143 + 21*i; row text at x=7, y=145 + 21*i; BACK/SELECT buttons at y=209.
- The row loop is a fixed `i < 3`. Row text is ASCII supplied by Main: each row is a 56-byte record (name at +2, value at +18) in a 170-byte payload (2 header bytes + 3 x 56), copied from the serial receive buffer `0x0C31D13C` into `0x0C31D812` with length 170 (`0x0C019ECA` and `0x0C01A346`).
- Conclusion: a fourth row cannot be added in the display firmware. Main sends exactly three rows per page and the message length is fixed, so a fourth row would need a Main firmware change. Moving the list up would only leave empty space.
