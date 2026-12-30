# Real hardware

Nothing here was tested on a console; the build was run in DuckStation only. What the patch does and why it should be safe:

- **Disc layout:** every file keeps its LBA and sector count. EDC/ECC of each changed sector is recomputed (`verify.py` checks
  them). Sub-headers of the movies are untouched, so the streaming rate is the same.
- **Memory:** no new RAM areas. Code and tables use unreferenced functions and the string pool of the executable.
  Two window buffers grow inside the game's own heap allocation: dialogue text 0x8c0 -> 0xd00 bytes, popup text 0x60 -> 0xc0 bytes.
- **Code patches** respect load delay and branch delay slots; no cache-dependent self-modifying code.
- **Drawing load:** never more sprites per window than the original grid had.

Things to look at first if a console misbehaves:

1. The third dialogue row reaches line 226 of 240. A television with strong overscan may cut into it; the original's two rows end higher.
2. The enlarged dialogue buffer when many windows are open at the same time (heap space).
3. The victory voice subtitle: the scene waits until the popup is closed.
4. Re-encoded movie frames: the bitstreams follow the original coding rules and stay within the original frame size.
