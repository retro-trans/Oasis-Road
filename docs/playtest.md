# Playtest record

What was seen running. For what is translated, see [coverage.md](coverage.md).
Emulator: headless DuckStation, fresh boot of the CUE. **No real console was used.**

## 0.8.0 and 0.1.1 (both sha1 c492ff88a9e471cb659f8b8426ff7253a26be08e)

0.8.0 is the same disc as 0.1.1 with a new version number. It was booted again and a save was loaded; the rest below was played as 0.1.1.

The full record with 173 screenshots is kept locally and is not in the repository.

- Training course, Ilavrita and Ramyakan Road cleared, Land of Daitya entered. In the two regions 7 required towns each were marked
  as found by a memory edit, so those towns were not visited.
- Nine defects found in 0.1.0 and corrected. The Free Battle result was replayed on an earlier 0.1.1 image, the others on the final one
  (for the place names: "Benchmark 2" on the final image, "Phantom Town" on the one before).
- New since 0.1.0: Collection with items, ruins, summon, retreat, thief, game over and recovery, Free Battle with two players.

## 0.1.0 (sha1 e89b904b92e585e5734cbc12d49c40fbbeb662e0)

"Earlier 0.1.0 image" means an image made before the last label corrections (sale label, Library header, Collection text).
The dialogue, movies, pictures and font were the same.

| Area | Result | How it was reached |
| --- | --- | --- |
| Opening movie, title, attract | good | normal play |
| Name entry (both pages), portrait, class, party | good | normal play, final image |
| Save, load, replace prompt, settings | good | normal play; loading repeated on the final image |
| Training course to its end, report to the stand | good | normal play from a save beside Benchmark 3 |
| Meeting scenes, title card, arrival in Ilavrita | good | normal play |
| Town: storyteller, guildmaster, informant, fuel purchase, sale, barter, rival caravan battle | good | normal play |
| Battle: attack, defend, special, capture, spell menu, retreat, loot, loss of food | good | normal play |
| Map: HUD, encounter prompt, town found, Items, Members, Library, Collection (empty), Settings | good | normal play; Library and sale label repeated on the final image |
| Title cards and first screen of the other six regions, final battle screen | good | story counter changed in memory (`tools/jump.py`) |
| Scenes before and after the final battle, return to the title | sampled | story counter changed in memory |
| Six ending movies with "The End" | good | test disc that plays an ending in the place of the opening |
| Voice subtitles | two clips seen | test routine (`tools/voicetest.py`) |
| Font simulation against the running game | 3808 of 3808 text pixels equal | `tools/preview.py --pair` |

## Not seen running

- A complete playthrough from start to finish, and an ending reached by normal play.
- "First Strike" and "Congrats!" pictures, the notice picture `POST.TIM`, a lost weapon message, a successful capture.
- Most item, monster and special-move names.
- Most of the 4820 dialogue records. They were checked by reading back the finished image, for width and by a full read-through.
- Most subtitled voice clips.
- A real PlayStation. See [hardware_notes.md](hardware_notes.md).
