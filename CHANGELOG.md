# Changelog

## 0.8.0 - 2026-12-31

First public release. The disc is byte for byte the same as 0.1.1; only the version number is new.

## 0.1.1 - 2026-12-30

Corrections from a playtest of the first three areas; see `docs/playtest.md`.

- Map: 64 place names no longer run past the right edge of the screen.
- Battle: no leftover letter behind Attack, Defend and Special after Retreat.
- Numbers in messages are no longer spaced out ("Fame 23 up").
- Messages: spacing and line breaks of "Defense 1 up", "class up!", "learned", "equipped", "obtained", "boarded".
- Failed deal with a thief: "Deal failed / Money lost" on two lines.
- Weapon used up: "lost" instead of "broke", so that every name fits.
- Free Battle: "Victory!" instead of "You won!", because the other player may be the winner.
- Items renamed: Evolve Fire, Devolve Fire.
- Tools: `mem.py`, `bag.py`, `region.py`, `fight.sh`; see `docs/debug_tools.md`. The scripts make their own output folders, so a fresh clone builds.

## 0.1.0 - 2026-12-30

First complete English build.

**Text**
- All dialogue (4,820 records), menus, items, skills, classes, places and messages (1,156 strings) translated; accuracy review,
  editorial pass and proofreading of the whole script.
- Glossary in `work/glossary/` (characters, terms, places, discoveries, items, moves and skills, classes, menus).
- English subtitles for the 32 spoken victory lines, which had no text in the original.
- One slip of the original corrected: a line in the Bharata discussion says "solar almanac" where the lunar one is meant (D4030).

**Program**
- Variable-width font (Fusion Pixel 12px, SIL OFL 1.1); see `docs/vwf.md`.
- Dialogue window with three rows instead of two.
- Byte-pair compression for dialogue and descriptions, so every file keeps its place and size on the disc.
- Name entry with A-Z, a-z, digits and symbols.

**Pictures and movies**
- Title logo, area cards, battle and result lettering redrawn in English.
- English logo in the opening movie, "The End" in the six ending movies; only the picture blocks under the text were coded again.

**Tools**
- Extraction, build, font simulation, scene preview, image check and patch scripts; see `docs/debug_tools.md`.
