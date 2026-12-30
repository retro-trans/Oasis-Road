# Editing the translation

You need your own Japanese disc image, extracted and built once as shown in the [README](../README.md#translate-it).

## Where the English is

| File | Contents | Key |
| --- | --- | --- |
| `work/translation/en/dialog.en.json` | dialogue, discoveries, town talk | `D0000`: number of the record |
| `work/translation/en/exe.en.json` | menus, items, skills, classes, places, messages | `E022E4`: position in the program |
| `work/translation/en/voices.txt` | subtitles for the spoken victory lines | `character.channel` |
| `work/glossary/*.json` | approved names and terms | |

The build reads `dialog.json` and `exe.json`. Those are working copies that git ignores. Make them once from the `.en.json` files, edit them,
and run `python tools/strip_jp.py` before you commit. It writes the `.en.json` files again and stops if Japanese script text is left in them.

## Find a line

```sh
python tools/find.py "Signpost of Light"    # any words seen on screen, or an ID such as D0004
python tools/readthrough.py 0 40            # the English in order, with speaker numbers
```

`find.py` prints the ID, the speaker, the files that use the line, the Japanese and the English.

## Rules the game enforces

- **Dialogue:** 3 lines of 192 pixels. Lines wrap by themselves; `\n` forces a break. About 30 letters fit on a line.
- **Program strings** are either plain text or `{"c": cells, "r": rows, "t": text}`. A cell is 12 pixels. Keep `c`, `r` and `pad` as they are.
- **The player's name** is written as eight `○` in a row. Keep exactly eight.
- **Letters:** ASCII without `` $ ^ ` { | } `` and `\`. Accented letters need new glyphs in `tools/font/latin.txt`; see [vwf.md](vwf.md).
- A line that does not fit stops the build and its ID is printed. Nothing is cut off silently.

## Names and voices

Names and terms follow `work/glossary/`. `characters.json` also has each character's role and manner of speaking. We found no official English
spellings, so the spellings are our own. After changing a term, `python tools/glossary.py --check` lists lines worth a second look; not every line it prints is wrong.

The order of work is accuracy first, then style and character voice, then proofreading. [BASE_RULES.md](../BASE_RULES.md) has the details.

## Another language

Replace the English in the working copies and build as usual. The text in pictures and movies is drawn by `tools/images.py` and `tools/movie_text.py`,
where the words are written in the scripts.
