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

**A program drove, not a person.** `tools/pilot.py` reads the car positions (US program: the word at
`0x00377FA4` points to the first car record, the player; records are `0x1E10` bytes apart, with x, y, z in metres at
`0x20`) and follows the path of an opponent through the pad.
[test-driver.patch](../patches/test-driver.patch) provides the hook and does nothing unless `PS2_DRIVE` is set.
The driving is poor: the game marks many fence collisions and the winner needed 1:06.060. This lap says nothing
about how the car handles.

The run was made in ten parts, each resumed from a checkpoint. The section below replays
the whole race from power-on.

* Menus: `tests/rev-city-menus.route`; race input: `tests/rev-city-race.inputs`
* Expected captures: `tests/rev-city-vulkan.sha256` (RTX 4000 SFF Ada, driver 620.73.04)

    python3 tools/probe.py DISC.iso drive --gs vulkan --resume CHECKPOINT --pilot --frames 10300 --save 10298

**Comparison with phill6787's port.** The car preview, course load and starting grid, where that port fails or
stalls, all work here. Vulkan and the software renderer differ by at most 2 levels in 9 car preview captures.
On the starting grid, 8 of 9 captures differ by at most 2 levels; in the last (7980) 8 pixels differ by up to 26
levels, not investigated. Driving itself has not been compared.

## 2026-12-23 · Whole-race replay, sound, memory card and braking

**Replay from power-on.** One process, `tests/rev-city-menus.route` plus `tests/rev-city-race.inputs`, without the
test driver: 16,700 frames, all 69 captures shared with `tests/rev-city-vulkan.sha256` identical, no dispatch
misses. The first attempt diverged between frames 8400 and 9120: the route released the accelerator at frame 8398,
one frame before the recorded inputs began. The route now holds it for that frame.

    python3 tools/probe.py DISC.iso race --gs vulkan --sound --route tests/rev-city-menus.route \
        --inputs tests/rev-city-race.inputs --press 16250:cross:6 --press 16500:cross:6 --frames 16700

**Sound.** Output of the emulated sound chip (`--sound`), not of a sound device. The same replay gives 278 s of
48 kHz stereo; after the course has loaded (55 s) there is no digital silence of 50 ms or more through the race and
results. Two runs from the grid, with and without throttle, both have the music, three countdown beeps and the
start tone. Only the throttle run has an engine tone that climbs, drops at each gear change and climbs again.
770 samples in the race are at full scale; whether the console clips there too is unknown. Nobody has listened to
it, and device playback, dropouts and movie sync are untested.

**Memory card.** On an empty formatted card the game created `BASLUS-20967SYBO0` (4 files); `mcformat.py check`
found no errors. Speaker Settings had been changed from Stereo to Monaural. A new process, started from power-on
with only that card, showed AUTO LOAD and then Monaural in the sound options. Career progress, race records,
overwriting a save and an unformatted card are untested.

**Light against hard braking.** `tools/braking.py`, software renderer, three runs from one checkpoint (frame 10298),
R390 at 30 m/s: brake from frame 10400, stick at 200 of 255 from 10420. Paths are identical until 10402.

| Square pressure | Speed at 10410 | at 10440 | at 10470 | Heading change 10425-10470 |
| --- | --- | --- | --- | --- |
| 0 (coast) | 30.5 m/s | 29.4 | 28.1 | 7 degrees |
| 64 | 29.8 m/s | 25.6 | 21.5 | 6 degrees |
| 255 | 29.6 m/s | 22.5 | 15.1 | 1 degree |

The game reads partial pressure, full braking costs steering, and its grip display moves the weight forward more
under harder braking. Repeating the 255 run gave the same path and captures. This is one car and one corner, and
it has not been compared with a console. Coasting reaches the fence at about 10480, so later frames are not used.

**Not yet seen:** other courses and cars, Enthusia Life, sound on a device, a wheel, analog triggers through a
real controller, the European program, real-time speed, or a person playing. The opening movie starts and shows
its first scene; it has not been watched to the end.

**Next.** The first events of Enthusia Life with a save and reload of career progress, then the other five
unlocked courses, each checked against the software renderer.

## 2026-12-23 · First career event, saved and reloaded

Enthusia Life, new game, Nissan March: Novice Challenge on Rev City, two laps, 6th of 6 in 4:29.852 (first lap
2:12.812, winner 3:16.243), driven by the test driver along a stored lap. Tutorial, results, lap analysis, ranking
points (0) and ranking screens appear. The driver's fence hits cost all 300 Enthu Points; the game then says so,
moves to week 2 and blocks the next race for lack of points.

Saved over the earlier file from the career option menu; `mcformat.py check` finds no errors. A new process, from
power-on with only that card, shows AUTO LOAD, CONTINUE and a history entry for week 1: Rev City, Novice
Challenge, 6/6, 0 points, March, dated week 2. No dispatch misses. Car records move in memory between modes,
so both test drivers now find them through the pointer above.

Not seen: a career win, a prize car, tuning, Rest or Change Car. The race was run in parts, partly on Vulkan and
partly in software, and has not been replayed from power-on (`tests/career.route`, `tests/career-race.inputs`).
