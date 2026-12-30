# Variable-width font

**Font:** Fusion Pixel 12px, proportional (TakWolf), SIL Open Font License 1.1, licence in `tools/font/OFL.txt`.
Glyph rows are in `tools/font/latin.txt`. The converted glyphs replace the unused Greek and Cyrillic glyphs of `FONT.BIN`
(slots 378 on, 22 bytes each: 11 rows of 16 bits; the low 5 bits of row 0 hold the advance width).

**Renderer:** the game draws one 16x16 sprite per 12-pixel cell. The new print routine puts as many letters as fit (15 pixels)
into one sprite and moves the pen by the real widths, so the number of sprites never exceeds the number of cells the window
already had. Code goes into functions nothing calls (0x800c3818, 0x800c4100, 0x800d1a4c) and the old print body (0x800ca994).

**Limits used by the build** (a line that does not fit stops the build):

| Window | Cells | Pixels | Rows |
| --- | --- | --- | --- |
| Dialogue | 16 | 192 | 3 (was 2; line pitch 15 on screen) |
| Item, skill and class descriptions | 16 | 192 | 3 |
| Voice subtitle | 8 | 96 | 2 per page, 2 pages |
| Menus, names, labels | cell count of the original string | x12 | as original |

**Place names on the map** are set from the right: the game puts one full-width space in front for each of 8 cells the name leaves
free and counts two bytes a cell. `right_align` in `tools/build.py` adds bytes 0x01, which the print routine skips, where the letters
are wider than that. **Numbers in messages** use a digit table with a Latin digit and a 0x01 per entry.

**Simulation:** `python tools/preview.py D3507 D4648` draws lines at native size from the converted glyphs.
`python tools/preview.py --pair <frames> <ids>` compares them with frames taken by `tools/scene.py`.

Result for build 0.1.0 (the second command writes `work/ui/preview/pairs.png`, simulation left, game right): ten lines, 3,808 of 3,808 text pixels
in the same place, no wrong neighbours. The lines cover one to three rows, the name placeholder and a line of the full 192 pixels.
Run both commands again after any change to `vwf.py` or the font.
