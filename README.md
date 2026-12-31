# Oasis Road — translation project

An English translation of **Oasis Road** (PlayStation, Idea Factory, 1999), and the tools it is built with.
It supports the original Japanese release, **SLPS-01899**.

## Contribute

The whole script is translated, but no human has proofread it yet, and only the first three areas have been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Oasis-Road/releases/tag/v0.8.0)**, the first public version. It covers:

- All dialogue: 4,820 records of story, town talk, discoveries and party remarks.
- 1,156 strings in the program: menus, items, skills, classes, places and messages.
- Text in pictures: title logo, area cards, battle and result lettering, and the logo and "The End" in the movies.
- English subtitles for the 32 spoken victory lines, which had no text in the original. The voices stay in Japanese.
- A proportional English font, a dialogue window with three rows, and name entry with English letters.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, click
**Refresh catalog**, select your Japanese disc image (BIN or CHD), choose **Latest** and click **Patch**. Or patch it yourself:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation | Original (SLPS-01899) | Japanese disc as one raw `.bin` (2352 bytes per sector) | `Oasis-Road-English-v0.8.0.xdelta` |

Your Japanese `.bin` must match these values. The patch refuses a disc that does not match.

| | |
| --- | --- |
| Size | 409,325,616 bytes |
| SHA-1 | `e006754bd69d76f40ff423738c6e79abf8d5e2d7` |
| MD5 | `674a213673541003fbcf06c5d2fa85d3` |
| SHA-256 | `214184023f9803336ccffa958249fa251a0853e026900947cd70dc2d2e8198e2` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Oasis Road (Japan).bin" Oasis-Road-English-v0.8.0.xdelta "Oasis Road (English v0.8.0).bin"

The result must have the SHA-1 `c492ff88a9e471cb659f8b8426ff7253a26be08e`. Put the `.cue` from the release next to it and open the `.cue`.

**Start the English game from a cold boot.** Emulator save states from the Japanese disc keep the old program in memory. Memory card saves
made with the Japanese version have not been tested.

## Check the translation

With your own disc extracted (the first two commands [below](#translate-it)), this prints the Japanese beside our English, with the speaker's number:

```sh
python tools/find.py "Signpost of Light"    # search the English, or give an ID such as D0004
python tools/readthrough.py 0 40            # the English script in order
```

The English is stored by record number. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translator_guide.md](docs/translator_guide.md)**.

Put `Oasis Road (Japan).bin` and its `.cue` in this folder and make the working copies of the text:

```sh
cp work/translation/en/dialog.en.json work/translation/en/dialog.json
cp work/translation/en/exe.en.json work/translation/en/exe.json
```

Then extract, edit, build and check:

```sh
python tools/extract_files.py            # extract the disc
python tools/extract_text.py             # export the Japanese text
python tools/movies.py                   # cut out the movies
#   edit dialog.json and exe.json
python tools/build.py 0.8.0              # build the disc in work/output
python tools/verify.py "work/output/Oasis Road (English v0.8.0).bin"    # read the disc back and check it
python tools/make_patch.py 0.8.0         # make the xdelta patch
python tools/strip_jp.py                 # write your edits back to the .en.json files
```

The build takes about a minute. Without edits it makes exactly the 0.8.0 disc above.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translator_guide.md](docs/translator_guide.md) | **start here**: how to find and edit lines, and the rules the game enforces |
| [docs/debug_tools.md](docs/debug_tools.md) | the tools, memory addresses, and shortcuts for testing scenes |
| [docs/formats.md](docs/formats.md) | how the disc, text and movies are stored |
| [docs/vwf.md](docs/vwf.md) | the proportional font and its limits |
| [docs/coverage.md](docs/coverage.md) | what is translated, counted from the finished disc |
| [docs/playtest.md](docs/playtest.md) | what was seen running, and what was not |
| [docs/hardware_notes.md](docs/hardware_notes.md) | what to watch for on a real console |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

The build has been run on Windows only. You need Python 3, `ffmpeg` and `xdelta3` on the `PATH` (or the path to xdelta3 in the variable `XDELTA3`), and:

```sh
pip install numpy pillow capstone keystone-engine
```

The lettering in pictures is drawn with Noto Sans JP (`NotoSansJP-VF.ttf`), which must be in `C:\Windows\Fonts`.

The tools read the Japanese disc image and never change it. The English copy goes to `work/output`. The playtest tools (`play.py`, `scene.py`,
`mem.py` and others in [docs/debug_tools.md](docs/debug_tools.md)) also need a local DuckStation controller. You do not need them to build.

## Do not sell this

This translation is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game that belongs to its owners, including Idea Factory. This repository has no disc image and no
Japanese script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

Fonts, all under the SIL Open Font License 1.1: Fusion Pixel Font by TakWolf ([license](tools/font/OFL.txt)) for the game text, and
Noto Sans JP for lettering in pictures.

We found no official English spellings for the names, so the spellings in the [glossary](work/glossary) are our own.

## Status

| | |
| --- | --- |
| Translation | 4,820 of 4,820 dialogue records, 1,156 program strings, 32 voice lines, all text found in pictures |
| Human proofreading | not started. The script has had three machine passes: accuracy, editing, proofreading |
| Playtesting | partial, in DuckStation only |

Played so far: the training course, Ilavrita and Ramyakan Road, up to the first town in the Land of Daitya. Two thirds of the required towns in
Ilavrita and Ramyakan Road were skipped with a memory edit. The six ending movies were seen on a special test disc.

Not played yet: the later areas, an ending reached by normal play, a successful Capture, most voice subtitles, and a real PlayStation.
Details are in [docs/playtest.md](docs/playtest.md), and every version is in [CHANGELOG.md](CHANGELOG.md).
