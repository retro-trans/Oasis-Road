# Translation coverage

Made by `python tools/verify.py <image> --report docs/coverage.md` from the finished image `Oasis Road (English v0.1.1).bin`.

| Source | Records with text | In English |
| --- | --- | --- |
| Discoveries, town talk, party remarks (DIALOGP) | 3507 | 3507 |
| Story, prologue, training, endings (DIALOGT) | 1313 | 1313 |
| Menus, items, skills, places, messages (executable) | 1156 | 1156 |
| Battle voice clips (subtitles) | 32 | 32 |
| Images with text | 12 | 12 |
| Movies with text | 7 | 7 |

## Read back from the image

- dialogue records read back: 4820 records, 13442 occurrences
- executable strings read back: 1156 translated + 24 kept, through 1421 references
- sectors changed: 7986 of 174033 in 40 files
- Japanese runs in all data files: 19152 in the original, 152 now
- unchanged EDC/ECC: all changed sectors recomputed and equal
- problems: 0

## Kept on purpose

- 24 executable strings that hold only blanks, digits, a placeholder or a symbol: E009C0, E009F4, E00AC4, E011B4, E01AB4, E01BD4, E01BF8, E01D50, E02288, E073B8, E08C3C, E08C50, E0B884, E0B8B8, ED9974, ED9A68, E103F7C, E103F88, E103F8C, E103FD4, E1040B0, E104188, E104198, E104430.
- 85 byte runs the extractor saw in program code that no instruction or pointer refers to; they are not text.
- Leftover Japanese runs counted above: old copies of two moved strings and the voicing tables of the replaced name grid (nothing refers to the first, the second has no effect on Latin letters); the rest is picture data that looks like text.
- Tibetan script in a spell effect and on stone reliefs in the endings: decoration. English lettering in pictures: as in the original.
- `THREEMIN.DAT` is empty (zeros). The movies have music only, no speech.
- D4030: the original says "solar almanac" where the scene and the answer are about the lunar one; translated as "lunar".
