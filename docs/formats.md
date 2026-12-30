# File formats and storage

Source: `Oasis Road (Japan).bin`, SLPS-01899, MODE2/2352, one track, 174,033 sectors.
sha1 `e006754bd69d76f40ff423738c6e79abf8d5e2d7`, md5 `674a213673541003fbcf06c5d2fa85d3`. It is read-only for every tool.

## Where the text is

| Source | Contents | Tool |
| --- | --- | --- |
| `DATA/DIALOG/DIALOGP0-5.BIN` | discoveries, town talk, party remarks (one file per leader set) | `extract_text.py`, `build.py` |
| `DATA/DIALOG/DIALOGT0-D.BIN` | story scenes, prologue, training, endings | same |
| `SLPS_018.99` (LBA 159537) | menus, items, skills, classes, places, battle and system messages | same |
| `DATA/AREA0-7/MAPn.MRG`, `DATA/COMMON/{TITLE,POST,WIN}.TIM`, `MAPRATA.MRG` | text drawn into pictures | `images.py` |
| `MOVIE/OP.STR`, `END0-5.STR` | logo and "The End" | `movie_text.py` |
| `VOICE/*` | battle voice clips without any text in the original | `voices.py`, `work/translation/en/voices.txt` |

## DIALOG*.BIN

`+0` magic `DT`, `+6` u16 record count, `+8` records of 8 bytes: u16 page, u16 speaker (99 = none), u32 text offset
(`ffffffff` = empty). The game turns the offsets into pointers after loading. Text is Shift-JIS, ends with 0.
`○○○○○○○○` (exactly eight) is replaced with the player's name; the search looks at even offsets only, so `build.py`
adds a skipped byte (0x01) when the name would start at an odd offset. A file must keep its sector count.

When a page opens, all lines of one speaker are copied into the window buffer with 0x0a between them.

Control bytes: `0x0a` wait and clear, `0x0d` line break, `0x01` skipped. English text is stored with byte pairs
(codes 0x81-0x9f and 0xe0-0xef stay free for Shift-JIS lead bytes); `bpe.py` trains the table, `vwf.py` holds the decoder.

## Executable

RAM address = file offset + 0x8000f800, gp = 0x80113758. String pool at file 0x22e4-0x9e1c and 0x9e34-0x9e90; the build packs
the English strings there and rewrites every pointer (code pairs lui/addiu and data words). Strings that the game copies with a
fixed length stay within the original length. The voice subtitle table and its hook code sit at the start of the pool.

Unit records: 0x800f33b8, stride 0x24: +0 id, +4 name, +8 portrait, +0x18 voice channels, +0x20 description.
Index 0-13 the main characters, 14 Fina, 15 Akasha, 16-20 rival leaders, 21 the player, 22 rival caravan.

## Movies and stills

STR frames are 8 or 9 sectors of 2,016 bytes; bitstream version 3; macroblocks run down the columns, blocks Cr Cb Y1-Y4.
`mdec.py` decodes and encodes them. Only macroblocks under the replaced text are written again; everything else keeps its
original bits. A frame must fit the sectors it had. `*.STM` files are single pictures in the same coding (`stm.py`).
