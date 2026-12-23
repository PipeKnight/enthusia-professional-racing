# Development status

## 2026-12-23 · Translation and first boot

**Discs.** Both images were identified from their contents with `tools/disc.py`.

| | US (reference) | Europe |
| --- | --- | --- |
| Program | `SLUS_209.67`, VER 1.01, NTSC | `SLES_531.25`, VER 1.01, PAL |
| Volume date | 2005-01-19 | 2005-04-14 |
| Image SHA-256 | `8d009df04525ce72…` (ISO, 1,924,956,160 bytes) | `9d9f412706fa3ff5…` (MDF, 3,103,129,600 bytes) |
| Program SHA-256 | `e3496cc796be89e7…` | `4883a5d7828a0d9c…` |
| Archives | `ENTHUSIA/D000.BIN`, `D001.BIN` | `VOL/D000.BIN`, `D001.BIN` |

All ten IOP modules, including `IOPRP300.IMG`, are byte-identical between the two. The US image is
exactly as long as its volume and shows no sign of modification, but there is no second US copy to
compare it with. The European image is longer than its volume. Only the US edition has been translated.

**Translation.** 621,151 instructions, 6,544 functions, 63,249 dispatch entries in 158 units; no
unsupported instructions. The translator rejected 11 automatic guesses (data words that resemble code
addresses). The entry scan also proposed four addresses in `.vutext`, which holds vector microcode and
DMA tags; `tools/translate.py` now accepts only entries in C and C++ code sections. The program keeps
its section names, including C++ function names.

**First boot** (software renderer, no memory card, no sound device). 900 frames without a dispatch miss.
All ten modules load, including the wheel driver that stopped another port. Captures show both Konami
logos and the road-safety notice.

## 2026-12-23 · Menus, car preview and starting grid

Reached on Vulkan with scripted pad input and checkpoints, no memory card: title screen, main menu,
Free Racing, Rev City with one lap, Nissan R390 GT1, automatic shifting. The car preview draws the whole
car. The course loads, and the grid shows the cars, track, map, mirror, tachometer and grip display.
After the countdown the car accelerates to 69 mph by frame 8400. No dispatch misses.

Vulkan against the software renderer: at most 1 level in 16 pixels during the logos and at most 2
levels in the menus sampled.

Not yet seen: a finished race, other courses and cars, sound, a memory card, real-time speed.
