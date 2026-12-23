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

## 2026-12-23 · First finished race

Free Racing, Rev City, one lap, Nissan R390 GT1, on Vulkan. The capture at frame 15840 shows GOAL, 6th of 6,
2:05.541. The result table, the lap analysis (three sectors, collision map) and the return to the race menu
follow. No dispatch misses from power-on to frame 16700.

**A program drove, not a person.** `tools/pilot.py` reads the car positions (US program: chassis x, y, z at
`0x016EB3A0`, opponents every `0x1E10` bytes, metres) and follows the path of an opponent through the pad.
[test-driver.patch](../patches/test-driver.patch) provides the hook and does nothing unless `PS2_DRIVE` is set.
The driving is poor: the game marks many fence collisions and the winner needed 1:06.060. This lap says nothing
about how the car handles.

The run was made in ten parts, each resumed from a checkpoint. Replaying the pad input of frames 12298-12810
without the hook gave identical captures at 12400, 12600 and 12800. Not checked: the whole race replayed
from power-on in one run.

* Menus: `tests/rev-city-menus.route`; race input: `tests/rev-city-race.inputs`
* Expected captures: `tests/rev-city-vulkan.sha256` (RTX 4000 SFF Ada, driver 620.73.04)

    python3 tools/probe.py DISC.iso drive --gs vulkan --resume CHECKPOINT --pilot --frames 10300 --save 10298

**Comparison with phill6787's port.** The car preview, course load and starting grid, where that port fails or
stalls, all work here. Vulkan and the software renderer differ by at most 2 levels in 9 car preview captures.
On the starting grid, 8 of 9 captures differ by at most 2 levels; in the last (7980) 8 pixels differ by up to 26
levels, not investigated. Driving itself has not been compared.

**Not yet seen:** other courses and cars, Enthusia Life, sound (no device was attached), a memory card, a
wheel or analog pedals, the opening movie (scripted input skips it), the European program, or real-time speed.

**Next.** Record sound through the race, save and reload with a memory card, then compare light and hard
braking into the same corner from one checkpoint.
