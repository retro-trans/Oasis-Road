# Debug tools

Emulator: headless DuckStation (`E:\Emu\DuckStationAI`, or set `DUCK_AI`), private desktop, sound off. `play.py` runs a copy of the
image (`work/emulator/play.bin`) and only ever stops the process it started. Use `py -3.11` for emulator tools.

| Command | Use |
| --- | --- |
| `py -3.11 tools/play.py [--out sheet.png] TOKEN...` | drive the game: `boot:<cue>` `stop` `save:N` `load:N` `shot` `fast` `slow` `circle:80` `wait:500` `5*circle:80,shot` |
| `sh tools/newgame.sh "<cue>" [tokens]` | boot and run to the first story scene |
| `sh tools/boot_load.sh <version> [tokens]` | boot a build and load the first save |
| `py -3.11 tools/scene.py D3507-D3515 D4483` | show any dialogue lines, with their speakers, in the running game |
| `py -3.11 tools/voicetest.py <character id> <channel 1-4>` | play a victory voice line with its subtitle |
| `py -3.11 tools/mem.py food <n>` / `win` / `dump <file>` / `r16` / `w16` | refill supplies; weaken all enemies; read and write memory |
| `py -3.11 tools/bag.py "Item" ...` (`-l` lists) | put items in the bag; only while the Items screen is closed |
| `py -3.11 tools/region.py [-v] [--find <id>|all]` | required towns of the region; mark them as found, then present the map at a stand |
| `sh tools/fight.sh` | finish the current battle with the cheats; run again if an enemy is left |
| `python tools/preview.py [--pair frames] <ids>` | font simulation and comparison with the game |
| `python tools/find.py "<English text or ID>"` | map a line seen on screen to its record, file and original |
| `python tools/term.py <Japanese term>` | how a term was translated in each line |
| `python tools/readthrough.py <first> <last>` | English script in order, with speaker ids |
| `python tools/glossary.py --check` | term consistency |
| `python tools/verify.py <image.bin> [--report docs/coverage.md]` | read all text back out of a finished image and compare |
| `python tools/mips.py dis|refs|callers <address>` | static look at the executable |
| `duck.py debug regs|disasm|until|watch|read|write|dumpram` | live CPU and memory (see the controller's README) |

`scene.py` takes the lines from the built image, writes them over records 20-35 of the opening's dialogue table and steps through
them. Up to 16 lines per run of the scene; longer lists are split. The name placeholder shows as circles there.

## Addresses

| Address | Meaning |
| --- | --- |
| 0x8019392c | dialogue table of the opening scene (`DIALOGTC`) after loading |
| 0x80114180 | text buffer of the dialogue window in that scene |
| 0x8008afcc | dialogue window constructor |
| 0x800c3818 | state of the font renderer (44 bytes), then the print routine |
| 0x800d1a4c | byte-pair table (512 bytes), then the decoder |
| 0x800598f0, 0x8005a8a0, 0x8005a8c4 | hooks of the voice subtitle |
| 0x80059be0 | victory scene, portrait check |
| 0x800f33b8 | unit records, stride 0x24 |
| 0x801edff0, 0x801edff4, 0x801edffc | food, fuel, gold on the map and in town |
| 0x801edeac | bag: list of item pointers, ended by zero |
| 0x80129940 | fighters in battle, stride 0x30: +0x30 side (1 = enemy), +0x32 HP, +0x33 power; nine or more fighters are possible |
| 0x80113f84 | text buffer of the place name on the map |
| 0x800cd724 | number formatter; digit table at 0x8001b0b8, two bytes a digit |

## Save states (emulator slots, tied to the build they were made with)

After the 0.1.1 playtest slots 2 and 3 hold other places; make all of them again before use.

| Slot | Place |
| --- | --- |
| 1 | training map next to Benchmark 3 |
| 2 | Benchmark 3, cursor on the serai |
| 3, 4 | the same serai, informant |
| 5 | last round of a training fight (`voicetest.py`) |
| 6 | opening, first line |
| 7 | opening, last line of Ribhus' speech (`scene.py`) |

A state keeps the program of the build it was made with. After a new build make states 6 and 7 again:
`sh tools/newgame.sh "<cue>" save:6 slow 19*circle:80,wait:500 save:7`.

## Limits

- No hot reload: a new build needs new states (about a minute with the commands above).
- `scene.py` shows text and portraits, not the original place of a line.

## Jumping to a story step

`py -3.11 tools/jump.py <step> [play.py tokens]` needs a `--debug` capable session and state 7. It writes the story counter at
0x80113760 (gp+8), then finishes the current scene. Steps: 1 training; 2, 4, 6 ... 16 scenes; 3, 5, 7, 9, 11, 13, 15 the seven
regions; 17 final battle; 18 to 20 last scenes; 21 title. The town data stays that of the training area, because the course is skipped.

## Screen coordinates

`python tools/label_ui.py` draws the boxes of `work/ui/ui_elements.json` on `work/ui/screens/*.png` into `work/ui/labelled/`.
