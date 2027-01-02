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

Not seen then: a career win, a prize car, tuning, Rest or Change Car (all but Change Car: see "A career race won"). The race was run in parts, partly on Vulkan and
partly in software, and has not been replayed from power-on (`tests/career.route`, `tests/career-race.inputs`).

## 2026-12-24 · The other five courses

Free Racing, one lap, on Vulkan unless noted, driven by the test driver in parts from checkpoints (`tests/courses.route`; inputs of
the finished laps in `tests/*.inputs`, replayed from power-on further below). No dispatch misses on any course.

| Course | Car | Driven | Result |
| --- | --- | --- | --- |
| Tsukuba Circuit | Nissan R390 GT1 | **whole lap** | 6th of 6, 1:32.924 |
| Speediapolis Ring | Nissan R390 GT1 | **whole lap** | 6th of 6, 1:30.868 |
| Mystic Caveway (dirt) | Subaru Impreza rally car | **whole lap** | 2nd of 2, 2:20.359 |
| Mirage Crossing (dirt, open route) | Subaru Impreza rally car | **whole route**, last part in software | 2nd of 2, 4:06.228 |
| Marco Strada (night) | Nissan R390 GT1 | **whole lap**, in software and on Vulkan | 2nd of 2, 1:50.329 |

On Marco Strada the R390 spins its rear wheels at full throttle and the test driver then lost it against a fence, from
which it cannot reverse (Triangle, Circle, L1, L2, R1 and R2, each held alone, seemed not to select reverse; found on 27 December: L2 does, once the car stands, see "Keys for driving"). With `--gas=60`
it drove the lap; `--gas=110` still failed. That run needs the driver itself to be replayed:

    python3 tools/probe.py DISC.iso marco --resume CHECKPOINT --frames 16500 --every 150 --pilot --env PS2_TEST_DRAW_EVERY=150 \
        --pilot-arg=--path=LAP.json --pilot-arg=--top=18 --pilot-arg=--grip=4 --pilot-arg=--brake=7 --pilot-arg=--gas=60

**Vulkan against the software renderer.** 80 frames from the same checkpoints and inputs; on Marco Strada the test driver
gave identical inputs on both for the whole lap. Up to 104
pixels on the edges of the tyre gauge differ, by up to 127 levels. Outside the gauge:

| Course | Frames | Largest difference | Pixels over 2 levels in a frame |
| --- | --- | --- | --- |
| Tsukuba Circuit | 4 | 2 levels | 0 |
| Speediapolis Ring | 4 | 8 levels (one frame), else 2 | 4 in that frame, else 0 |
| Mystic Caveway | 7 | 2 levels | 0 |
| Mirage Crossing | 10 | 2 levels | 0 |
| Marco Strada | 45, whole lap, and 10 of the first 100 m | 78 levels | at most 60, usually about 18, scattered |

Which renderer is closer to a console is unknown. The cause of the edge pixels has not been investigated. One software
run on Marco Strada reached its time limit after three of the frames above.

**Vector programs.** Compiled for the first time on these courses: Marco Strada 3, Tsukuba 0, Speediapolis Ring 0,
Mystic Caveway 1, Mirage Crossing 0. They compiled during the run.

**Test drivers.** The hook now accepts a pressure for Cross as well as Square, `tools/pilot.py --gas` limits the
throttle, and `tools/pedals.py` holds both pedals at given pressures. Driving Revolution is unlocked: its guide and
first stage (Ocean Bridge, Toyota Corolla) open without a miss up to the start; see the next section.

## 2026-12-24 · Driving Revolution, first stage

Ocean Bridge, stage 1, Toyota Corolla, software renderer, driven by `tools/pedals.py` with the stick centred. No
dispatch misses. The driver holds a target speed at each gate with partial pressure on Cross and Square.

| Gate | Distance | Speed | Rating |
| --- | --- | --- | --- |
| 1 | 53 m | 31 mph | GOOD (too fast) |
| 2 | 122 m | 38 mph | PERFECT |
| 3 | 202 m | 45 mph | PERFECT |
| 4 | 282 m | 50 mph | PERFECT |
| 5 | 362 m | 62 mph | GREAT |

The gauge ends above the pass mark and the result screen counts 3 PERFECT, 1 GREAT, 1 GOOD and no penalty. An
earlier run with fixed pressures ended below the mark.

    python3 tools/probe.py DISC.iso gates --resume CHECKPOINT --pilot --driver pedals.py --frames 10000 \
        --pilot-arg=--gate=52.7:13.9 --pilot-arg=--gate=122:16.8 --pilot-arg=--gate=202:20.1 \
        --pilot-arg=--gate=282.3:22.4 --pilot-arg=--gate=370:27.8

**Throttle pressure.** Speed at three moments after a standing start, constant pressure on Cross:

| Pressure | Frame 8450 | 8500 | 8600 |
| --- | --- | --- | --- |
| 64 | 1.5 m/s | 3.7 | 8.1 |
| 80, 96, 112, 128, 192, 255 | 2.9 m/s | 6.3 | 12.8 |

Holding a constant 31 to 50 mph took a pressure of about 40. This is the game's own curve: the code at `0x001466E8`
to `0x00146778` divides the scaled button value by 255, limits it to 0.25 and multiplies by 4. The value it stores
(`0x00377248`) is 0.39, 0.56, 0.72, 0.89 and 1 for pressures of 40, 50, 60, 70 and 80. A controller therefore has partial
throttle on Cross only for light pressure; a trigger mapped straight to it would be full after about 30 % of its travel.

**Faster software runs.** `patches/test-skip-draw.patch`, from Racing Battle C1 Grand Prix (2b99856): with
`PS2_TEST_DRAW_EVERY=n` the software renderer draws only around every n-th frame. Checked on two runs that had been
drawn in full, the end of Mirage Crossing (1,200 frames) and the first challenge stage (1,600 frames): inputs, car
path and all 25 shared captures are identical, and the saved states differ only inside graphics memory.

**Passed.** The game's result screen: 6,800 points, rank C, "You barely made it through stage 1", then Next Stage, and
the stage list opens stage 2 (Smart Fortwo).

**Saved and reloaded.** Repeated from the career card, started from power-on, with the first gate at 26 mph: 4 PERFECT,
1 GREAT, 10,200 points, rank S. Saved over the career file from the option menu (START after a stage);
`mcformat.py check` finds no errors. A new process, from power-on with only that card, starts the main menu on
Driving Revolution, shows S for stage 1 and opens stage 2. Another start with that card shows
the career history unchanged: week 1, Rev City, Novice Challenge, 6/6, dated week 2. Route: `tests/challenge.route`.

## 2026-12-24 · Racing trigger layout scaled to the game

The brake has a curve of its own: the code after the throttle's (`0x001467B4` to `0x0014683C`) limits the scaled Square
value to 0.5 and doubles it. After the rest value of 16, full throttle needs a pressure of 76 on Cross and full brake 136
on Square.

`patches/pad-pedal-range.patch` adds a per-game setting to the shared pad backend: `PS2_PAD_PEDAL_RANGE` gives the first
and the full pressure of both pedals, and the analog triggers of the racing layout and the pedals of the wheel layout are
spread over it. Enthusia's value, `17-76,17-136`, is in `tools/controls.py`. Face buttons, keys and the classic layout
keep their pressures; a value that makes no sense is reported and ignored.

**Tested by a program with a virtual controller, not by hand.** `tools/check_triggers.py` drives the running game through
the window code and the pad protocol and reads the throttle and brake it stores (0 to 31, word at `0x00376F08`):

| Held | Classic | Racing, not scaled | Racing |
| --- | --- | --- | --- |
| nothing | 0 / 0 | 0 / 0 | 0 / 0 |
| right trigger, light (1/8) | 0 / 0 | 8 / 0 | 3 / 0 |
| right trigger, half | 0 / 0 | 31 / 0 | 15 / 0 |
| right trigger, 3/4 | 0 / 0 | 31 / 0 | 23 / 0 |
| right trigger, full | 0 / 0 | 31 / 0 | 31 / 0 |
| left trigger, light | 0 / 0 | 0 / 4 | 0 / 4 |
| left trigger, half | 0 / 0 | 0 / 28 | 0 / 15 |
| left trigger, 3/4 | 0 / 0 | 0 / 31 | 0 / 23 |
| left trigger, full | 0 / 0 | 0 / 31 | 0 / 31 |
| right full and left half | 0 / 0 | 31 / 28 | 31 / 15 |
| right half and R1 | 0 / 0 | 31 / 0 | 15 / 0 |
| right half and A | 31 / 0 | 31 / 0 | 31 / 0 |
| X | 0 / 31 | 0 / 31 | 0 / 31 |

The backend's own pad test has new checks for the setting (31 per layout: racing, classic, and a wrong value) and its
older ones for the classic, racing and wheel layouts still pass (78, 89 and 22). The scaled wheel pedals are not tested
in the game. No real controller has been used.

## 2026-12-24 · The five laps replayed from power-on

`tools/check_laps.py DISC.iso` replays each lap in one process from power-on with recorded pad input alone, software
renderer, no memory card. All five reach the same finish; no dispatch misses. Compared with the captures of the driven laps:

| Course | Frames | Shared captures | Result |
| --- | --- | --- | --- |
| Marco Strada | 15,150 | 46 | all identical |
| Tsukuba Circuit | 14,400 | 41 | same pictures; at most 20 pixels differ by more than 16 levels |
| Speediapolis Ring | 14,400 | 41 | at most 16 such pixels |
| Mystic Caveway | 17,250 | 60 | at most 104 |
| Mirage Crossing | 22,800 | 97 | at most 94; the part driven in software identical |

The other four had been driven on Vulkan, so small differences between the renderers are expected (see the table above).
The captures of these replays are now the references in `tests/*.sha256`. Marco Strada's input holds a throttle pressure,
which `tools/replay.py` sends through the test hook; it reads nothing from the game.

**Timing script.** `tools/measure_race.py` times two fields of six cars. A trial on Vulkan (300 frames per
run, load average 31 to 42) finished in two minutes without compiling anything. Its means of 22 to 28 ms per frame, on
eight and on two E-cores, were taken on a busy machine and are only a hint: 60 frames a second need 16.7 ms.

## 2026-12-24 · Driving Revolution, second stage

Ocean Bridge, stage 2, Smart Fortwo, software renderer, from the card saved after stage 1. `tools/pedals.py` held 30 mph
through the first group of gates (about 60 to 95 m), 40 mph through the second (170 to 205 m) and 55 mph through the
third (315 to 355 m): 22 of 22 PERFECT, 8,593 points, rank S, "You have cleared stage 2 perfectly!". Saved over the
earlier file; `mcformat.py check` finds no errors. A new process, from power-on with only that card, shows S for stages 1
and 2 and opens stage 3 (Volkswagen New Beetle, a slalom). No dispatch misses. `tests/challenge-2.route`,
`tests/challenge-2.inputs`.

Constant 27 and 40 mph did not pass, and the game said so. Stage 3 needs steering, which `tools/pedals.py` does not do.

## 2026-12-24 · Choice between SSE2 and AVX2

`tools/build.py --cpu avx2` compiles the runner with `-mavx2 -ffp-contract=off` into `local/build-avx2`; the vector programs
follow the runner. The SSE2 build is unchanged. Both compile the same generated code from one
translator. The only fused multiply-add instructions in either runner are the same 8 in the maths library of the bundled
graphics component. With the AVX2 runner the Tsukuba lap from power-on gives all 96 reference captures and no dispatch
miss. `probe.py`, `check_laps.py` and `measure_race.py` take `--build`. The speed is in the next section.

## 2026-12-24 · Speed of the SSE2 and AVX2 builds

Measured by the coordinator from 06:44 to 06:48 with `tools/measure_race.py`: Vulkan on the RTX 4000 SFF Ada, 400 frames, two
runs each, on E-cores at 3.5 GHz. Our other jobs were paused and the card was free; GRID's jobs still ran on the P-cores, so
the machine was not idle. Runners: SSE2 `c2bb2e4e`, AVX2 `82e5f9a3`. Milliseconds per frame; a 60 fps frame has 16.7.

| Scene | E-cores | Build | Mean of run 1, run 2 | 50 % | 99 % | Longest |
| --- | --- | --- | --- | --- | --- | --- |
| Rev City, start | 8 | SSE2 | 16.19, 16.08 | 16.7 | 17.9 | 19.2 |
| Rev City, start | 8 | AVX2 | 14.29, 14.33 | 14.7 | 15.7 | 15.8 |
| Rev City, start | 2 | SSE2 | 15.81, 15.55 | 16.6 | 17.9 | 18.1 |
| Rev City, start | 2 | AVX2 | 14.26, 14.38 | 14.7 | 15.7 | 15.9 |
| Speediapolis Ring | 8 | SSE2 | 14.51, 14.59 | 14.5 | 18.2 | 18.3 |
| Speediapolis Ring | 8 | AVX2 | 13.05, 12.98 | 13.0 | 15.9 | 16.0 |
| Speediapolis Ring | 2 | SSE2 | 14.23, 13.03 | 13.1 | 15.8 | 15.8 |
| Speediapolis Ring | 2 | AVX2 | 13.17, 13.10 | 13.0 | 16.0 | 16.1 |

- The mean of the two runs is 9 to 11 % lower with AVX2 in three cases and 4 % lower on Speediapolis with two cores, where the
  two SSE2 runs differ by 1.2 ms.
- AVX2 kept every measured frame under 16.7 ms, with about 4 to 5 % to spare in the slowest ones. That is a thin reserve.
- SSE2 does not hold 60 fps at the Rev City start: its middle frame already takes 16.6 to 16.7 ms.
- More than two cores do not help.
- These are two scenes of 400 frames on one computer. Other courses, whole races and slower processors are not measured.

All figures above include a cost that players do not have: without a screen, SDL drew every picture a second time on the
processor. `tools/measure_race.py` now switches that off (`PS2_NO_SDL_PICTURE=1`), so later figures cannot be compared with these.

`tools/build.py` now takes the best instructions of the computer it runs on (`--cpu auto`), as in our project for The Fast and
the Furious. The game is built on the computer that plays it. `--cpu sse2`, `sse4.1` and `avx2` choose by hand.

## 2026-12-24 · Both challenge stages from power-on with pad input alone

Stages 1 and 2 of Driving Revolution, each in one run from power-on, played only from recorded pad input: the menu presses in
`tests/challenge.route` and `challenge-2.route`, and buttons, stick and pedal pressures in the `.inputs` files beside them.
Nothing read the game while it ran. Stage 1 started from a card with a career, stage 2 from the card that stage 1 had saved.

| Stage | Result | Same as the first drive |
| --- | --- | --- |
| 1 | 4 PERFECT, 1 GREAT, 10,200 points, S | yes, all 19 shared captures up to the result screen identical |
| 2 | 22 of 22 PERFECT, 8,593 points, S | yes, same result screen |

A third start with the card from stage 2 shows S for both stages. `mcformat.py check` finds no errors on either card; no dispatch
misses. The menus after the results differ from the first drives only in the picture behind them: those drives were made in
parts with `PS2_TEST_DRAW_EVERY`, which had skipped the frame that the game keeps as background.

    python3 tools/probe.py DISC.iso stage1 --card CAREER.ps2 --route tests/challenge.route --inputs tests/challenge.inputs \
        --frames 10400 --every 50
    python3 tools/probe.py DISC.iso stage2 --card local/probes/stage1/card.ps2 --route tests/challenge-2.route \
        --inputs tests/challenge-2.inputs --frames 8200 --every 50

## 2026-12-24 · A career race won, saved and still there after a restart

Enthusia Life from New Game, Mazda Cosmo Sport, week 2 of the second month, Mystic Caveway, Novice Challenge, two cars: **1st of 2**,
best lap 1:39.905, about 300 yards ahead of a 1956 VW Beetle. The game then showed "CAR UNLOCKED! 1956 Beetle Type 1", level 2 for
driver and car, one weight reduction for the Cosmo, 12 ranking points and rank 993 instead of 1000.

**From power-on.** New Game to the ranking points, 35,900 frames, ran in one process with recorded pad input alone
(`tests/career-win.route`, `tests/career-win.inputs`), without a dispatch miss. The last result screens and the save (from
frame 35,098) continued from a checkpoint of that run, so the save itself has not been part of the uninterrupted run.

**After a restart.** A new process, from power-on with only the saved card, offers CONTINUE and shows the history: week 01/02/01 rest,
week 01/02/02 Mystic Caveway, Novice Challenge, odds 1.2, a crown, 1/2, 12 points, rank 993. `mcformat.py check` finds no errors.

**How the race was found and driven.** Lower odds mean a better chance. The week 1 lists of all 12 starting cars and weeks 2 to 12 for
the Cosmo and 2 to 10 for the Suzuki Cappuccino were read from the screen; this race had the lowest odds, 1.2. Retiring from the start
menu cost no Enthu points and moved the calendar on a week; REST does the same and restores the points. Before that the best of
the tuned drives with the Cosmo on Autumn Hill, six cars, was 5th. `tools/pilot.py` drove along the opponent's own lap at 1.2 times its speed
and passed it on the outside (`--aside`); all four settings tried won. The driver reads car positions, the recorded replay does not.

    python3 tools/lap.py local/probes/RUN --car 1 --lap 1 --skip 25 --out local/paths/cave-beetle.json
    python3 tools/pilot.py ... --path=local/paths/cave-beetle.json --speeds=1.2 --aside=-2.4 --grip=6.5 --brake=5 \
        --look=0.4 --lift=2 --dead=0.4 --share=0.3 --top=45 --traffic=6

Seen: Rest, retiring, unlocking a car, a level-up of driver and car. Not seen: Change Car, the prize car in a race, RIV events,
other seasons. No person has played the career.

## 2026-12-24 · Fixes from our other projects, first batch

Our recompilations share one runtime, so a fix found in one game belongs in all of them. Taken over here: `load-pads`,
`held-textures`, `live-sse41`, `vu-kick-store`, `texel-rounding`, `vif-in-place`, `state-version-message`,
`quick-load-version-notice` and `no-sdl-picture`. The five driven laps were replayed from power-on with the AVX2 build, Tsukuba
also with SSE2, on the software renderer:

- Every lap ends at the same processor cycle as before.
- The pictures of all five changed slightly: 64 captures in total, at most about 196 pixels in one, mostly by one level, single
  pixels by up to 106. A build without `texel-rounding` and `vif-in-place` gave the old captures of Marco Strada, Mirage
  Crossing and Tsukuba exactly, so the change comes from `texel-rounding`, which rounds texture positions as the console does.
- The captures of the new build are now the references in `tests/`; both builds match them.
- On the graphics card two race scenes gave identical captures with and without `texel-rounding`. In the menus up to the Rev
  City start, 111 captures are identical or differ by one level in at most 36 pixels.

## 2026-12-24 · Fixes from our other projects, second batch

Twenty-nine more patches, from `upstream-tile-spans` to `vu1-add-immediate-guard` in `patches/order.txt`. The `upstream-*` files are later MIT commits of
ps2-native-recomp; `upstream-vu1-xgkick-delay` replaces `vu-kick-store`. Checked with the AVX2 build on the software renderer:

- All five driven laps run through from power-on, without dispatch misses. Each ends one processor cycle earlier than before.
- 352 of 560 captures changed: per lap a median of 2,600 to 6,400 of 286,720 pixels, mostly by a few levels, single pixels by up
  to 216. In the pictures with the largest differences, places, times and speeds are the same; fine edges and textures move slightly.
- The reason is the arithmetic of the compiled vector programs, which now cut results toward zero as the console does. In
  600 frames of the Rev City start (11 captures) the old and the new runner give identical pictures when the exact interpreter runs those
  programs. So the other patches change no picture there. The new compiled programs are closer to the exact interpreter in
  all but one of these captures by number of pixels; 6,258 pixels still differ in total, against 13,792 before.
- `vu1-add-immediate-guard` comes from our WRC 3 port, where the new rounding alone lit dark surfaces in false colours. Here it changes no
  picture: not in the scene above, the five laps or the 139 captures of the Rev City race on the graphics card. In the vector programs of the setup's
  race start, 16 of the 21 sums it touches use the constants 0 and 1, which it leaves alone, and 5 add 32. The sum with 2^23 that went
  wrong in WRC 3 does not occur.
- Tsukuba gives the same 96 captures with the SSE2, SSE4.1 and AVX2 builds, and the rounding tests pass on all three.
- The patches' own tests without game data pass: rounding, clean-up and clipping of the vector unit, lines in software and on the card,
  the texture index, and the threads of the sound processor.

Not checked: which patch causes the one cycle, and how a console draws the same pictures.

Left out, with reasons:

- `vu0-image`, `vu0-fixed-jumps`, `vu0-fast-calls`: they speed up programs of the first vector unit. This game started none in 1,000 frames
  of the Rev City race start, and the translated program contains no instruction that starts one.
- `gs-native32`: does not fit this patch stack. `parallel-draw` and `intel-dx12-draw` need it.
- `achievements`, `achievements-bracket-path`: a separate feature, to be decided for all games together.
- `multitap`, `multitap-menu`: not looked at for this game.
- `vu-xgkick-delay`: the same correction as `upstream-vu1-xgkick-delay`.

`tests/rev-city-vulkan.sha256` is new: the whole race from power-on on the graphics card (NVIDIA RTX 4000 SFF Ada), 16,700 frames, no dispatch
misses, a capture every 120 frames, with cross also pressed for 6 frames at 16250 and 16500.

## 2026-12-24 · Steering with a wheel

The game ignores the first 34 of 127 steps of the left stick and squares the rest. That suits a thumb. On a wheel, half a turn
gave about a tenth of the steering. The new setting `PS2_PAD_WHEEL_CURVE=34,2` (`patches/wheel-steering-curve.patch`) undoes this for
the wheel layout only. It is off unless a game sets it, and controllers stay as on the PS2.

`tools/check_wheel.py` turned a virtual wheel during a race and read the steering that the game made of it:

| Wheel, % of full lock | Game without the curve, % | Game with the curve, % |
| --- | --- | --- |
| 5 | 0 | 5 |
| 10 | 0 | 10 to 11 |
| 25 | 0 | 26 |
| 50 | 10 to 11 | 50 |
| 75 | 43 | 73 to 74 |
| 100 | 98 to 99 | 99 |

Turning left gives the same values within one point. Nobody has tried it with a real wheel.

## 2026-12-24 · Packages, setup and launcher profile

Taken over from our Racing Battle and Bomberman Kart ports: the packages for Windows, Linux and macOS with their workflow, the setup that
players run, the RecompLauncher profile and the icon. `tools/disc.py` and `tools/build.py` are now the shared ones, too. They also read `.bin`
images with raw sectors and no longer fetch the entry-point scanner; its 16 addresses are in `tools/entries.txt` (`tools/entries.py`
makes the list). Commands in older sections use the former tools.

The setup plays `tests/prepare.route`, the start of a race in Rev City, without a window, a memory card or a graphics card, so that the vector
programs are compiled before the player needs them. The tests without game data pass.

**Setup from the disc.** The Linux AppImage was used the way RecompLauncher does it (`tools/check_profile.py`): it refused a wrong file, built
the game from the disc image, prepared 49 vector programs and started the game with every choice of the launcher profile. That took eight and a
half minutes on a busy server and 350 MB. The generated code is the same as that of the former tools. These starts used the software renderer
and no real screen, so they say nothing about how a choice looks.

**What the setup built, in use.** With its runner and only its 49 programs, all five laps from power-on match their references, and the first stage
of Driving Revolution ends with the same result as before: S, 10,200 points. The setup lacks 4 programs for Marco Strada, 1 each for Tsukuba and
Mystic Caveway and none for the other two courses and the challenge. Those are compiled while the game runs.

    python3 tools/check_laps.py DISC.iso --work SETUP_COPY   # a folder with build, game and vu (renamed to vu-tests) of a setup

## 2026-12-25 · Career race in one run, fields and slow uploads

**Career.** The race of `tests/career-win.route` now ran from power-on to the save in one process, 38,600 frames, with recorded pad input alone:
1st of 2, best lap 1:39.905, 12 points, rank 993, saved. A new process with only the saved card shows CONTINUE and the same history. No
dispatch misses; `mcformat.py check` finds no errors. The runner had all patches except the two below, which do not touch the game's logic.

    python3 tools/probe.py DISC.iso win --card CARD.ps2 --route tests/career-win.route --inputs tests/career-win.inputs --frames 38600 --every 50
    python3 tools/probe.py DISC.iso after --card local/probes/win/card.ps2 --press 1300:cross:6 --press 1500:cross:6 --press 2060:cross:6 \
        --press 2260:cross:6 --frames 3600 --every 50

**Text on two fields.** The game draws 448 lines and shows the even ones in one field and the odd ones in the next. A TV puts them between each
other; the window mixed both at the same height, which blurs text and thin lines. `field-lines.patch` from our Battle Gear 3 port puts the odd field half a
line lower, and `tools/desktop.py` switches it on (`PS2_FIELD_LINES=1`). Pictures of the window from the history page of the career, enlarged and looked at: at 1x the letters
fell apart into double lines and are whole now; at 4x, where each field holds every line, the vertical edges in the text area are a third sharper
(mean squared step from row to row 58.6 instead of 44.7). Moving the wrong field would blur them. There is no automatic test. Things that move fast have double edges, as before.
Captures made with `--frames-dir` hold one field and do not change.

**Slow uploads.** `host-uploads.patch` from our Racing Battle port sends the data through ordinary memory when the graphics driver copies it far too
slowly (Linux, Vulkan). In 2,400 frames of the Rev City race at 4x, all 41 captures are the same with the normal setting, with the change forced
at the 20th large upload (2,384 of 2,404 uploads then took the other way), from the start (all 2,404), and switched off. I have not seen the real fault in this game.

**Frame in the driving view.** While the car moves, a lighter rectangle lies in a darker, hazy edge. The game draws it: after the scene it darkens everything
outside a rectangle (x 26.9 to 621.3, y 22.1 to 441 in the frame looked at) and adds an edge that fades over 6 pixels. The rectangle is absent on the starting grid and
moves with the driving. The software renderer and the graphics card show the same. Not compared with a console.

All test runs now use a fixed clock (`--rtc 17000`).

## 2026-12-25 · Release 0.1.0

Version 0.1.0 was built by the [workflow](../.github/workflows/packages.yml) from commit b892cbf and published on 25 December 2026. Before that the final files
were checked on Linux:

- All checksums match. The AppImage, the tarball and the Windows program hold the files of the commit, the runtime with all its patches, and
  the same launcher profile. For macOS only checksum and profile were compared.
- The AppImage refused a wrong file, set the game up from the disc in under ten minutes on a busy server and started with every choice of the launcher
  profile (software renderer, no real screen). Its generated code is the same as in the tests above.
- With the runner that this setup built, the Tsukuba lap from power-on gave the 96 captures of its reference, and the saved career was still there after a restart.

Not tested when it was published: the package in a window on a graphics card, any Windows or macOS setup with a disc, the start through
RecompLauncher, and playing by hand.

**Windows, under Wine only.** On the same day the files inside the published Windows program set the game up from the disc on Linux with Wine 9 and the
build tools that the program would download (all seven checksums right). It took 14 minutes on four slow shared cores. All 49 vector programs were
ready, the generated code equals the Linux one, and another game was refused. The setup itself plays from power-on into a race in Rev City without a miss. The game
then opened its window, showed the logos and the opening movie, loaded a saved career and left the card unchanged. All with the software renderer.
The launcher of the program needs .NET, which this Wine does not have. Its window, its downloads, the graphics card and a real Windows PC are untested.

## 2026-12-25 · European edition

`SLES_531.25`, version 1.01: 631,499 instructions, 6,584 functions, 160 units, no unsupported instructions, 7 rejected guesses. It needs 16 extra entry
points of its own (`tools/entries-europe.txt`). `tools/entries.py` made that list; for the US program it gives exactly the list used before.

| Seen, software renderer, pad input alone, no dispatch miss | |
| --- | --- |
| Start | logos, language menu (English chosen), card warning, picture setup, title and main menu, 640x512 |
| Speed | 200 pictures advance the race clock by 4.0 s, so 50 pictures a second as on a PAL console |
| Race | Rev City, one lap, six cars, to the result table: 6th, 2:10.161, driven by `tools/pilot.py` |
| Career | New Game, Mazda Cosmo Sport, first race retired, week 2 (`tests/career-europe.route`) |
| Save | made from the start menu on an empty card; a new process loads it by itself, skips the language menu and shows week 1 under CONTINUE |
| Setup | `tools/desktop.py --prepare` from the disc image in 13.5 minutes on a busy server, 54 vector programs |

Not seen: the other four languages, the other courses, a finished career race, the 60 Hz mode if there is one, and a package of this version.

## 2026-12-25 · More vector programs in the setup

After the setup of 0.1.0 three courses still had to compile programs while driving: Marco Strada four, Tsukuba one, Mystic Caveway one. That took 6 to 27 s
each time on a busy server, and the game is slower meanwhile. The setup now also plays the starts of Marco Strada (night, rain) and Mystic Caveway
(dirt). Both go on from a state saved in the main menu. 54 programs are ready instead of 49, for 130 s more on the server. Laps on those two courses then
compiled nothing; Tsukuba still compiles one. All three laps match their references.

## 2026-12-25 · Fast things show once

`field-lines.patch` mixes two fields, and this game draws a new picture for every field, so in 0.1.0 a car passing close by was visible twice.
`field-motion.patch` from our Battle Gear 3 port (`PS2_FIELD_MOTION=1`) mixes only what stands still. Compared in the real window at 1920x1080 and 4x,
through WebGPU as players get it, with and without the patch: Tsukuba (US) and the start in Rev City (Europe), and once more through SDL (US).
The cars show once on both discs. Placing, course map, speed and lettering keep all their lines over the moving road. The lap time is one
readable number in all 19 successive pictures caught (5 and 4 through WebGPU, 10 through SDL); more were not caught, because the server was busy.
Two further patches for lettering that loses lines are therefore left out. Judged by eye, not on a real screen.

Later that day two longer rows through WebGPU: 64 successive pictures on the US disc (5.049 to 6.099 s) and 62 on the European one (1.819 to 3.039 s).
The time goes on by one field from picture to picture, none is missing, and each shows one readable number. On the US disc thin strokes of these digits are grey
instead of white. The game draws them so: single fields of the software renderer, not mixed, have the same grey.

## 2026-12-25 · Speed on two and four slow cores, without a window

Measured from 09:27 to 09:30 on an otherwise idle computer (load below 3 after the first run) with `tools/measure_race.py --quick`: the runner that the
setup of 0.1.0 built (AVX2, `c26b678e`) and the same code for SSE2 (`ecc548a0`), 600 frames of six cars for each result, unpaced, on E-cores at 3.5 GHz as a
stand-in for a weak processor, with Vulkan on an RTX 4000 SFF Ada. Pictures per second; the game needs 60.

| Runner, resolution, cores | Rev City, start: mean / slowest 5 % | Speediapolis Ring: mean / slowest 5 % | Longest frame |
| --- | --- | --- | --- |
| AVX2, 1x, two | 94.6 / 86.5 | 111.2 / 87.9 | 12.1 ms |
| AVX2, 1x, four | 96.1 / 87.8 | 111.9 / 88.4 | 11.9 ms |
| AVX2, 1x, eight | 95.2 / 87.1 | 112.7 / 88.9 | 12.0 ms |
| AVX2, 1x, two, low-spec setting | 95.8 / 87.6 | 112.2 / 88.8 | 12.0 ms |
| AVX2, 2x, two | 82.6 / 75.5 | 98.6 / 77.7 | 13.9 ms |
| AVX2, 2x, four | 82.7 / 75.4 | 98.0 / 77.1 | 13.9 ms |
| SSE2, 1x, two | 80.5 / 73.5 | 96.5 / 73.6 | 14.2 ms |
| SSE2, 1x, four | 80.6 / 73.4 | 96.6 / 73.8 | 14.3 ms |

- No frame of the 12,000 took longer than the 16.7 ms it may take, on two cores as well. In a second pass at 1x with AVX2 on two and four
  cores the means differed by 1.2 % at most, the slowest 5 % by 1.4 %.
- **Correction, same day:** these runs had no window, and that is not how the game runs for players. Without a window the emulation, the vector units and the
  drawing share one thread, and every picture is copied back from the card. In a window they have a thread each and nothing is copied back. So the table does not
  show what more cores, 2x or the low-spec setting change for players, and the figures cannot be compared with other computers. The measurement in a window stands below.
- Not covered: a slow graphics card, showing the picture on a screen, sound, other courses, and `field-motion.patch`, which came later.

## 2026-12-25 · Full screen

The released 0.1.0 package fills the screen under a window manager (openbox, 1920x1080: picture 1440x1080 in the middle), and F11 in a running race switches
there and back; X11, the game and the picture agree on the size each time. On a bare X server without a window manager most of the picture was cut off: SDL
2.30 reports the size of the display while the window keeps its own. `fullscreen-guard.patch` uses a borderless window over the display there. Its test
`ps2fullscreentest` compares SDL's size with the one X11 gives the window: right without a window manager, with openbox and after openbox was killed; with the guard
switched off (`PS2_FULLSCREEN_GUARD=0`) it finds the fault. The game itself, started in full screen in a race without a window manager and switched
twice with F11, shows the whole picture each time (Vulkan, WebGPU window). The Windows files, set up and started in full screen under Wine 9 with the
software renderer, use SDL's own full screen as before.

## 2026-12-25 · Release 0.1.1

Version 0.1.1 was built by the [workflow](../.github/workflows/packages.yml) from commit f9e64d9 and published on 25 December 2026. Before that the finished
AppImage was checked on Linux the way a player uses it: a home folder of its own, `--disc` and nothing else. Software renderer, virtual screen, full screen.

| | US disc, new | European disc, new | Update over 0.1.0 |
| --- | --- | --- | --- |
| Setup, 54 vector programs | under 11 minutes | 17 minutes | runs by itself and replaces the former build |
| Start | 1,500 frames | 1,900 frames | 1,500 frames |
| Saved career | read from the card | read from the card | read from the card |
| Memory card afterwards | unchanged | unchanged | unchanged, and the changed `keys.ini` too |

The computer was busy, so the times are no measurement. Nothing had to be compiled during the starts. The European disc asks for the driving assist after
loading a save; the game does that itself. The home folder takes 362 to 364 MB.

Not tested with the finished files: a graphics card, Windows and macOS with a disc, the start through RecompLauncher, and playing by hand.

## 2026-12-25 · Start without a sound system (for 0.1.2)

With a sound driver that SDL does not know, the runner of 0.1.1 ended at once ("Audio target ... not available"). With `sound-driver.patch` from our
Battle Gear 3 port it says so in the log and plays on without sound: 400 frames to the end, as with a silent driver. `silent-clock.patch` from there keeps
the right pace without sound. Its test, which needs no game, holds 60 pictures a second with exact, early and late waits. Not measured in this game.
The package check builds and runs both tests. The packer now takes every file that a patch adds and stops if an included one is missing (from our Racing Battle port).

## 2026-12-25 · Speed in a window, 1x to 4x on two, four and eight slow cores

This replaces the measurement without a window above. Taken from 15:16 to 15:18 on an otherwise idle computer (load about 3) with `tools/measure_race.py --quick --window 64x48`:
the runner of 0.1.1 (AVX2, commit 0e98745, `c2dce5f1`), the way the picture takes for players, no speed limit. Rev City from the start camera into the race, six cars, the
same 600 pictures in every run. E-cores at 3.5 GHz stand in for a weak processor; Vulkan on an RTX 4000 SFF Ada. Pictures per second; the game needs 60.

| Resolution | Cores | Mean | Slowest 5 % | Slowest 1 % | Longest | Later than 16.7 ms |
| --- | --- | --- | --- | --- | --- | --- |
| 1x | two | 120.8 | 77.9 | 63.9 | 17.9 ms | 3 of 600 |
| 1x | four | 196.6 | 178.9 | 161.1 | 8.8 ms | 0 |
| 1x | eight | 207.8 | 189.3 | 187.5 | 6.8 ms | 0 |
| 2x | two | 108.7 | 71.2 | 60.6 | 20.7 ms | 3 of 600 |
| 2x | four | 172.1 | 147.2 | 115.8 | 11.2 ms | 0 |
| 2x | eight | 177.2 | 161.5 | 119.2 | 9.2 ms | 0 |
| 3x | two | 91.5 | 63.6 | 56.5 | 22.0 ms | 14 of 600 |
| 3x | four | 120.9 | 106.7 | 76.7 | 13.2 ms | 0 |
| 3x | eight | 122.0 | 112.8 | 94.1 | 11.8 ms | 0 |
| 4x | two | 73.1 | 54.2 | 47.7 | 26.9 ms | 80 of 600 |
| 4x | four | 87.5 | 74.1 | 64.8 | 19.2 ms | 1 of 600 |
| 4x | eight | 89.1 | 82.6 | 73.7 | 15.4 ms | 0 |

- **Four such cores hold 60 at every resolution up to 4x, two up to 2x** in this scene, with a card like this one.
- On two cores the processor is the limit: the five busiest threads need 16 ms of processor time for a picture at 1x and 26 ms at 4x, and two cores share that. From two to
  four cores the rate rises by 63 % at 1x and by 20 % at 4x. More than four cores bring little.
- With four cores or more, the thread that hands the work to the card is the busiest from 2x on (5.5 ms at 2x, 11 ms at 4x). Its time follows that of the card, so
  part of it may be waiting. This measurement cannot tell the two apart.

The time that the card itself works on a picture of the race, all its steps added up, 200 pictures without a window. The program waits for the card after every step
here, so the card lowers its clock at times. The last column takes that out: time multiplied by the clock, for a steady 1560 MHz. That is a rough estimate.

| Resolution | Middle | Slowest 5 % | Clock, middle (range) | At 1560 MHz |
| --- | --- | --- | --- | --- |
| 1x | 4.6 ms | 8.2 ms | 1560 MHz (870 to 1560) | 4.6 ms |
| 2x | 5.8 ms | 9.4 ms | 1560 MHz (960 to 2265) | 5.8 ms |
| 3x | 9.8 ms | 12.3 ms | 1230 MHz (1020 to 1620) | 7.7 ms |
| 4x | 10.5 ms | 14.0 ms | 1515 MHz (1185 to 2265) | 10.2 ms |
| 4x, window of 1920x1080 | 11.0 ms | 11.5 ms | 1560 MHz (steady) | 11.0 ms, 0.5 of it for putting the picture into the window |

Not covered: weak graphics cards, other drivers and Windows, SSE2, the European disc, other courses and whole races, sound, and a real screen. One run for each figure.

## 2026-12-25 · Slow uploads: small and scattered ones count too

`host-uploads.patch` now has the newer form from my [Racing Battle](https://github.com/PipeKnight/racing-battle-c1-grand-prix) port (commit 871ec34). The form in 0.1.1
looks at single large copies to the graphics card. The new one adds up the time that slow copies lose, small ones too: it changes to the other way when copies in a row
have lost 250 ms, or several within about a second 500 ms. One short pause of the computer is no longer enough.

- The package check now builds and runs the patch's own test of this rule (`ps2uploadtest`).
- 158 pictures of five courses at 1x and at 2x are the same as with the form before. That runner also had other new drawing patches, which are not in this version yet.
- The real fault had not shown up in this game then. It has since; see the entry of 26 December below.

## 2026-12-25 · Triangle strips in blocks: tested and left out

My ports of WRC 3, WRC 4 and The Fast and the Furious set up triangle strips in blocks, eight triangles at a time (`strip-blocks.patch`, with `setup-pixels.patch` and
`draw-shortcuts.patch` before it). I tested it here on top of the patches in this version and left it out.

**Pictures.** The first form drew the blur at the left edge of the picture differently at 2x: 39 of 158 pictures of five courses. It asked whether the game had drawn a texture
itself before it sent off the shapes that drew it. With the order corrected none of the 158 differ, at 1x or at 2x. A test without game data (`ps2striporder`, in the corrected
patch) fails with the old order and passes with the new one, at 1x to 4x. Not looked at: 3x and 4x with pictures of the game, and menus.

**Speed.** Two slow cores, a busy computer, 500 pictures of the Rev City start, four runs with the blocks and four without:

| Drawing thread | 1x | 2x |
| --- | --- | --- |
| Instructions, for one of the emulation thread | 0.650 to 0.464 | 0.825 to 0.577 |
| Cycles, for one of the emulation thread | 0.448 to 0.418 (-7 %) | 0.564 to 0.508 (-10 %) |
| Estimate for the five busiest threads together | about -1 % | about -2 % |

**Why it stays out.** The drawing thread is not the busiest one in this game, so nobody would notice the gain, and a large patch can bring new faults. It is worth another look only
if the drawing thread becomes the limit, for example after the emulation thread gets faster.

## 2026-12-26 · Slow uploads: textures too, and the real fault in this game

`host-uploads.patch` now has the extended form from my [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) port (commit 3b73629). The textures are sent by another
thread, which kept the slow way after a change, so a race could stay slow. Now both threads watch their uploads, and both change over together.

Rev City race, frames 7,500 to 8,500, every 20th picture, on an RTX 4000 SFF Ada and a busy computer. All 51 pictures are the same in every run:

| Run | Changed over |
| --- | --- |
| 1x, form of 0.1.1 | **by itself**: one upload of 1.9 MB took 1,617 ms |
| 1x, new form | **by itself**: 19 texture uploads in a row lost 251 ms, 0.01 MB in 8 ms at the end |
| 2x, form of 0.1.1 | **by itself**: one upload of 3.4 MB took 1,307 ms |
| 2x, new form | no |
| 2x, new form, textures slowed on purpose from the first on | after 43 texture uploads |
| 2x, new form, other uploads slowed on purpose from the first on | after 2 uploads |
| 2x, new form, ordinary memory from the start | not needed |

After a change no texture took the slow way any more. The three in bold used no test setting: this is the first time I have seen the real fault in this game. Not measured: how
fast a race runs after a real change. I therefore do not promise full speed there.

## 2026-12-26 · The setup prepares the graphics card

At the first start the graphics driver compiles the shaders for 1x to 4x, and the window stays black meanwhile. The setup now does this at its end: it runs two pictures
without a window, and the driver keeps the result. The step comes from my [Kaido Battle 2](https://github.com/PipeKnight/kaido-battle-2) port (commit e166743). US disc, Linux, RTX 4000 SFF Ada, a very busy
computer, each time with an empty shader cache:

| First start | First picture after | Compiling, for each of the four resolutions |
| --- | --- | --- |
| Without the step | 30.8 and 29.4 s | 6 to 8 s |
| After the step, which took 29 and 27 s | 3.6 and 2.8 s | less than 0.1 s |

- **No usable card:** a fresh setup from the finished AppImage says that the card was not prepared, and finishes. The game then started with `--api software`. A test
  in `tests/test_tools.py` covers a program that is missing, one that fails, and a run without a card. After 180 seconds the step gives up.
- Seen only on Linux with an NVIDIA card. Whether other drivers, Windows and macOS keep the shaders is not tested. After a driver update the wait comes back once.

## 2026-12-26 · Finished packages before 0.1.2

Two Linux AppImages were checked the way a player uses them: a home folder of their own, `--disc` and nothing else, software renderer, virtual screen, full screen, a saved career on the card.

| | Commit | Result |
| --- | --- | --- |
| US disc, new | 9340fd6, built on GitHub | set up and started, 1,500 frames |
| US disc, sound driver that does not exist | 9340fd6 | 1,500 frames; the log says that it goes on without sound |
| European disc, new | 9340fd6 | set up and started, 1,900 frames |
| Update over 0.1.1 | 9340fd6 | built again, card and changed `keys.ini` the same |
| US disc, new, no usable graphics card | with the two changes above, built here | setup finished, started, 1,500 frames |

54 vector programs were ready each time, nothing had to be compiled during the starts, and the memory card was unchanged afterwards. The home folder takes 362 to 365 MB.
Not tested with these files: the picture on a real screen, sound from speakers, Windows and macOS with a disc, the start through RecompLauncher, and playing by hand.

## 2026-12-26 · Release 0.1.2

Version 0.1.2 was built by the [workflow](../.github/workflows/packages.yml) from commit 24602e7 and published on 26 December 2026. Before that the finished
AppImage was checked on Linux the way a player uses it: a home folder of its own, `--disc` and nothing else. Software renderer, virtual screen, full screen.

| | US disc, new | Update over 0.1.1 |
| --- | --- | --- |
| Setup, 54 vector programs | finished | runs by itself and replaces the former build |
| Start | 1,500 frames | 1,500 frames |
| Saved career | read from the card | read from the card |
| Memory card afterwards | unchanged | unchanged, and the changed `keys.ini` too |

The graphics card was hidden from this check. The setup said that it was not prepared, and finished. A test package with the same files except the version number started
on the RTX 4000 SFF Ada before (900 frames, card unchanged). All six files fit their checksums and hold the same runtime sources and tools on all three systems.

Not tested with the finished files: the European disc (last with 9340fd6, before the last two changes), writing a save, a graphics card, Windows and macOS with a disc,
the start through RecompLauncher, and playing by hand.

## 2026-12-26 · The parts of the setup end with it (for 0.1.3)

Found in WRC 3: a program without a terminal that ended only the first process of the setup left the unseen game of the preparation running until its last frame. `tools/together.py`
from my [WRC 3](https://github.com/PipeKnight/wrc-3) port ties the compiler, the preparation and the graphics card step to the setup: a small watcher on Linux and macOS, a job object on Windows.
A new test in `tests/test_tools.py` kills a made-up setup and waits for everything it started to end. In this game the setup itself was not ended on purpose, and
no full setup has run with this change yet. A launcher that ends only the Windows EXE still leaves the setup below it running.

## 2026-12-26 · The disc check of the Windows EXE

The EXE takes a quick look at the disc before the setup begins. In my Battle Gear 3 port that look refused every right disc, because it searched only the first 1,024 sectors.
Until now it had not seen a real disc in this project either, so the published EXE of 0.1.2 was run as it is, under Wine 9 with Wine's own .NET:

| Image | 0.1.2 as published | For 0.1.3 |
| --- | --- | --- |
| US disc | accepted, the setup begins to translate and compile | accepted |
| European disc | accepted, the setup begins to translate and compile | accepted |
| Another game's disc | refused | refused, and the message names that disc's program and version |
| A file that is no disc | refused | refused |
| Made-up discs of both editions, `SYSTEM.CNF` behind sector 3,000 | refused | accepted |

So the published version is right for both discs. For 0.1.3 the EXE reads the disc's directory, as in [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) (commit df2c7df), so that the place of the file no
longer matters. The last column was tested with `packaging/Launcher.cs` compiled under Wine, not with a finished package. The package build on Windows now repeats the check with the made-up discs.
The setups under Wine were stopped after they had begun; the build tools were already in place there, so their download was not tested. The EXE's window did not run.

## 2026-12-26 · Linux without build tools (for 0.1.3)

Up to 0.1.2 the setup needs Clang, CMake, Ninja and the SDL2 development files of the system. SteamOS does not come with them, so the game could not be installed there. Now the setup fetches a locked set of
packages from conda-forge when something is missing (`tools/linux_tools.py`, unchanged from my [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) port, commit 6bdaf42).

Two whole setups of the same package with the US disc, on a busy computer. The network was blocked in both; the packages for the first came from a copy.

| | Only the programs of a SteamOS package list | A system with its own tools |
| --- | --- | --- |
| Missing | Clang, CMake, Ninja, ar | nothing |
| Setup | finished after 19 minutes, 54 vector programs | finished after 12 minutes, 54 vector programs; no tools fetched |
| Header files of the test computer used | none | - |
| On the disk | 1,850 MB, 1,465 of them build tools | - |
| 18 pictures of the first 3,600 frames, software renderer | the same | the same |

The first build then started in a window with a saved career, 1,500 frames each time: with Vulkan on the processor and on an RTX 4000 SFF Ada. It takes SDL2, the Vulkan loader and the driver from the system.
For systems without SDL2 it also ran 600 frames with the one from the set. The pictures (logos, notice, loading the save, start of the opening film) look right, and the memory card stayed the same.

The setup now writes a log to the folder `logs`, compiles fewer files at once when memory is short, and offers a file dialog and error messages on KDE too. A `.chd` file got the message that it has to be converted;
the dialog itself was a stand-in. Not tested: a real SteamOS, its Gaming Mode, a Radeon card, the download in this project (Initial D's port has tested it), the European disc with the fetched tools,
and a data folder with brackets, a colon or a comma in its path, which can fail with the fetched tools. Round brackets, an apostrophe or `&` in the path stop the build with any tools.

## 2026-12-26 · Release 0.1.3

Version 0.1.3 was built by the [workflow](../.github/workflows/packages.yml) from commit 85dd4f2 and published on 26 December 2026. The finished files were checked before that:

- **All six files** fit their checksums and hold the same runtime sources and tools on all three systems.
- **The EXE under Wine**, with Wine's own .NET: it accepts both real discs and begins both setups, until the compiler runs. It refuses another game's disc by name, and a file that is no disc.
- **The AppImage as an update over 0.1.2**, with a saved career and a changed `keys.ini`: the setup ran by itself, 54 vector programs were ready, and the new build replaced the former one.
  The game ran 1,500 frames in full screen on a virtual screen. The pictures show the logos, the traffic notice, "Load successful" and the dark beginning of the opening film. Card and keys stayed the same.

The graphics card was hidden from the check, and the software renderer drew. Not tested with the finished files: a setup in an empty folder, the European disc beyond the start of its setup, a graphics card, writing a save,
the EXE's window and its download of the build tools, a real Windows PC, macOS and SteamOS, the start through RecompLauncher, and playing by hand.

## 2026-12-26 · Folder names and the copy of the memory card (for 0.1.4)

**Folder names.** With 0.1.3 the setup on Linux can fail if the data folder's path has brackets, an apostrophe, `&`, a colon or a comma in it. `patches/any-folder.patch` protects the paths in the runtime's own build steps,
and `tools/linux_tools.py` puts the fetched tools into `~/.local/share/game-build-tools` for such folders. Both are unchanged from my [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) port
(commits 09b598f and c631619). The package made from this source set the game up from the US disc in a folder named `Enthusia: (SD card) & [2], it's mine`, with only the programs that SteamOS has and the network blocked;
the tools came from a copy. The setup finished with 54 vector programs, used no header file of the test computer, and the game then ran 1,500 frames in a window and loaded a saved career. Vulkan ran on the processor.
The same folder also works with the system's own Clang and CMake 3.28: the whole setup without a network ended with exit 0 and 54 vector programs, and the finished game started and ran 600 frames with the software renderer.
Not tried: a folder with `#` in its name, which CMake 3.28 does not accept. A `;` is not possible with CMake.

**Memory card.** `ps2-native-recomp-z-card-write.patch` has the newer form from my [WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved) port (commit fb5f1d4). It copies the 8 MB card in 32 parts over quiet frames
instead of all at once. That port's test of the writer (interrupted saves, a slow disk, failed writes, ending the game) passes with this source. In the running game, stage 2 of Driving Revolution was driven from power-on with
`tests/challenge-2.route` and `tests/challenge-2.inputs` and then saved, once with the sources of 0.1.3 and once with the new form:

| Game ended at frame | Card file, old and new form |
| --- | --- |
| 7,450 and 7,500, before anything is written | the same, unchanged |
| 7,560 and 7,650, while the game says "Now saving" | the same |
| 8,200, after "Save successful" | the same, and `mcformat.py check` finds no errors |

All 164 pictures of both drives are the same too. With the software renderer and without real-time pacing, so this says nothing about the length of the hitch. The European disc was not tried.

**Controllers** (for 0.1.4). Two patches from my other ports. `pad-layout.patch` is unchanged from [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) (commit c4c85e4): a controller that SDL has no
layout for joins at its first button, with the usual layout for its shape. `pad-ports.patch` comes from [Rumble Racing](https://github.com/PipeKnight/rumble-racing) (commit a50c700) with the positions fitted to the sources here; every
line it adds or removes is the same. A lost controller comes back to its own player, the game sees an empty port 1 for 30 frames, and F1, Change keys, Gamepad buttons can swap the players.
`ps2padtest` passes with 180 checks in the classic layout, 182 with racing triggers, 24 with a wheel, 31 for this game's pedal ranges and 24 for its wheel curve.

In the running game (US disc, start in Rev City, software renderer, a virtual controller), the controller was pulled out just after the start, once for 400 frames and once for 10. This game does not pause then: the race goes on and the
car rolls without throttle. After the controller is back, Start opens the pause menu, it closes again, and the car accelerates as usual. Not tried: real controllers, the second player, and the European disc.

**On a real Windows PC** (26 December 2026). Windows 11, RTX 4070, the published EXE of 0.1.2 and then 0.1.3 over the same data, European disc. The setups took 1,005 and 911 seconds with four compile jobs at low priority. Every start
showed the Konami logo and the language menu. Nobody played, so races, sound, controllers and speed on Windows are still open there. The antivirus program's live check was off on this PC, so a block by it is not covered.

**Started by RecompLauncher on Windows** (for 0.1.4). RecompLauncher does not hide the console of a game that it starts, and the EXE is a console program, so an empty console window stood beside the game. With `--direct` and a console
that nobody else uses, the EXE now lets go of it and passes messages and exit code on. The change is the one from [Wangan Midnight](https://github.com/PipeKnight/wangan-midnight) (commit ea6e309). Checked under Wine with a made-up game
that shows a window and ends with an error: the EXE of 0.1.2 had its console on the screen in all 58 looks at the list of windows while the game was open, the new one in none of 57. Both pass the error on. The setup, a double-click
and a start from a terminal keep their console.

## 2026-12-26 · The dead zone of the left stick

A player found the dead zone large. It is the game's own: it ignores the first 34 of 127 steps to left and right and squares the rest. F1 now has the line "Left stick" (`patches/left-stick.patch`, for 0.1.4): original, small
dead zone (8 % of the way, then the game's curve) and direct (3 %, then in proportion to the stick). The choice works at once and stays in `keys.ini`. `tools/check_stick.py` moved the stick of a virtual controller in a race and read
the steering that the game made of it:

| Stick, % of its way | Before | Original | Small dead zone | Direct |
| --- | --- | --- | --- | --- |
| 5 | 0 | 0 | 0 | 2 |
| 10 | 0 | 0 | 0 | 7 |
| 25 | 0 | 0 | 3 to 4 | 23 |
| 50 | 10 to 11 | 10 to 11 | 21 | 48 to 49 |
| 75 | 43 | 43 | 53 to 54 | 73 to 74 |
| 100 | 98 to 99 | 98 to 99 | 98 to 99 | 99 |

To the left it is the same within one step of the table. `ps2padtest` checks both players, a refused value, and that keyboard, right stick and up and down do not change. In a real window the menu line switched and the choice was there
again at the next start. The way it feels in the hand is not tested, and a worn stick that does not return to the middle may steer a little with "direct".

**The community's list of button layouts** (for 0.1.4; `pad-list.patch` from my [Wangan Midnight](https://github.com/PipeKnight/wangan-midnight) port, a35e719, now in the corrected form of my [Bomberman Kart](https://github.com/PipeKnight/bomberman-kart) port, eb7936a). A controller that SDL has no layout for is looked up in
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) first; the usual layout by shape is for those that are not there either. The test tries all 71 entries of 8BitDo for Windows on virtual controllers, each button,
stick and trigger alone: 154 checks passed. No real controller was tried.

Of several controllers of one model that only the list knows, connected together, only the first one joined. Now they all do. Two virtual ones plugged in at the same picture of a race: before the correction the first was in
port 1 and the second nowhere, with it they are in ports 1 and 2. The other controller tests pass as before, with `left-stick.patch` and `late-depth.patch` behind it.

**A lost controller costs less time.** `pad-ports.patch` now has the switch `PS2_PAD_EMPTY` from the same port. This game does not pause when it sees an empty port, it only needs time to set the controller up again. With the
controller gone for 60 frames at the start of a race and the accelerator pressed again right after, the car did 11 mph 150 frames after the controller went without the switch and 33 mph with it. So the game never sees the port empty.

## 2026-12-27 · 16:9

The game has no 16:9 option. It keeps how much the picture is squeezed sideways in a table with three rows: the whole screen, and the upper and lower half for two players, 1.0 on both discs. `--widescreen` writes 0.75 there
(`tools/view.py`), so a third more is seen to the sides, and shows the picture as 16:9. Two of the three places come from the widescreen patches in [pcsx2_patches](https://github.com/PCSX2/pcsx2_patches). The program always writes the
values, 1.0 without the option, so that a quick save made in one format takes on the other when it is loaded.

**Nothing is missing at the edges.** `tools/check_wide.py` drives each recorded lap twice, at 16:9 and with a view that is half as wide again. In its middle, the wider picture shows the same scene, with the edges of the 16:9 picture
well inside the view, so whatever the game leaves out too early would be there only in the wider one. I looked at the eight pictures of each run that differ most: only the race display, the dark frame around the picture and the
brightness of the road differ.

| US disc | Pictures compared |
| --- | --- |
| Rev City, Marco Strada, Tsukuba, Speediapolis Ring, Mystic Caveway, Mirage Crossing, one lap each | 59, 49, 44, 44, 63, 100 |
| Replay of the Rev City lap | 153 |
| Rev City with each of the two other cameras | 95, 95 |
| Two players in Rev City, two virtual controllers | 65 |

Tsukuba's road shines in the sun, and in some corners more so the wider the view is: a piece of road had a brightness of 57 of 255 at 4:3 and 93 at 16:9 in the clearest case, and the same in most pictures. Other courses, the career
and the car views in the menus were not looked at. On the European disc the same three values are 1.0 in the boot program. Its picture at 16:9 was looked at in the menus, at the start in Rev City and along
a wall there: more at both sides, the same drive with the same times and speeds.

**Without the option nothing changes.** The five recorded laps of `tools/check_laps.py`, now with the written 1.0 values, give the stored pictures again.

## 2026-12-27 · The sun in the picture

A player with a Ryzen 7 5800X and an RX 6900 XT saw slow seconds in groups at 4x. They come from the sun. While it is in view, the game reads 8 x 8 values of the depth buffer back at the end of every picture (192 bytes; is
something in front of the sun?) and looks at them in its next picture. The program waited for the drawing thread and for the whole graphics card at each of these reads, up to once per picture.

`patches/late-depth.patch` moves the wait: the read is noted and copied on the card in its place among the drawing, and the function that looks at the values waits for them when it starts. Which function, where the values lie and how many
there are stand in `tools/build.py` for both discs. `tools/depth_reads.py` found them: `depth_reads.py PROGRAM` lists the functions that turn the bus towards main memory and their callers, `depth_reads.py PROGRAM ADDRESS SIZE` every function
that forms an address in the values. On both discs it is a single one.

| Rev City, 4x, window, eight short runs each in turn | before | now |
|---|---|---|
| sun in the picture, median time per picture | 34.7 ms | 24.8 ms |
| no sun | 22.5 ms | 22.6 ms |

The machine was busy with other work: compare the columns, the times themselves say nothing about a player's computer.

**Checked on the American disc**, with `PS2_LATE_DEPTH=test`, which fills the place with A5 until the values are there, against `PS2_LATE_DEPTH=0`, which waits at the read as before. All with the drawing thread (`PS2_THREADS=1`): a run
without a window has none and then the patch does nothing, so the usual comparison of the laps does not test it.

- The whole state in the middle of a read, just before the values are used, and 950 pictures later: the same without a card, and at 1x and 4x on a card, except for bytes that nothing uses. One is the upper half of register v0, which keeps
  the A5 of the last quadword read. The other is a buffer for one pixel whose fill count is 0; it differs only on the card.
- A state saved between the read and the use waits for the values. Going on from it gives the same pictures and, 950 pictures later, the same state (without a card).
- Hardware breakpoints on all 192 bytes during 100 pictures with the sun: only the read-back itself and that one function touch them.
- The five laps from power-on, on a card at 1x: all 560 pictures are the same with the old and with the late wait. The sun is read in Tsukuba and Mirage Crossing. (With the drawing thread the laps cannot be compared under
  `PS2_TEST_DRAW_EVERY`: what is left out then changes from run to run, also with the old wait. `tools/check_laps.py --gs vulkan --env PS2_TEST_DRAW_EVERY=0` draws everything.)
- European disc, 15,000 pictures from power-on into a race in Rev City, on a card at 1x: all 300 pictures compared are the same, the state too except for that one-pixel buffer. More than 150 reads came late. (The recorded steering ends at a wall, so it is not a whole lap.)

Not checked: AMD and Intel cards and Direct3D 12.

Up to 0.1.4 one fault was left: if a quick save is loaded in the few instructions between the start of the game's read and its first value, the copy's buffer stays in use, and the program ends at the next copy ("Buffer is still mapped").
The game itself cannot get there: its function reads all 192 bytes, or gives up only after 16.7 million looks at a transfer that never ends. Found by reading the program of both discs, not seen in a run. 1.0.0 corrects it, see below.

## 2026-12-27 · A computer without a usable graphics card

A player with an i3-4005U (Intel HD Graphics of 2013) could not start 0.1.3 on Windows. Intel [took Direct3D 12 out](https://www.intel.com/content/www/us/en/support/articles/000057520/processors.html) of the driver for this chip
because of a security hole, and there is no Vulkan for it on Windows. What is left is Microsoft's Basic Render Driver, a graphics card that a program only plays. The runner took it as a last resort and crashed inside
`d3d10warp.dll` while it built the draw programs, before the game started. The log ends there, so the call is most likely the one that creates a compute pipeline. It was not reproduced: on GitHub's Windows Server 2022, with the same driver by name, the runner of this version made all its draw programs and
ran on. So it also depends on the version of Windows or on the processor.

`patches/no-software-card.patch` passes over such a card as if there were none, also when `--api` asks for one. The runner's own software renderer draws, and a note over the picture names the cause for 12 seconds. The setup says it too.

- Checked on Linux in a window: no driver at all, a software driver (lavapipe), the same asked for by name, and with a controller plugged in at the same time. Each start ran to its end with the note. With `PS2_GPU_SOFTWARE_ADAPTER=1`
  the runner takes the software driver as before. A real card is used as before.
- `tools/check_package.py` now starts the runner the way a player does, without choosing an API. The machines that build the Windows package have the Basic Render Driver, so each package shows that this start works. There it also starts once
  with that driver allowed and prints what happens. First run: the driver was passed over and the start ended as it should.
- That check also showed that the step of the setup that prepares the graphics card could never work on a Mac: it opens its window without a screen, and SDL offers no Metal there. It said so in the setup and went on. Now it does without
  such a window.

**It is too slow to play like that.** In a race with six cars the software renderer needs about 600 million processor cycles for a picture (E-cores of an i5-13500, 300 pictures; lavapipe: about 1,000 million), nearly all in one thread.
Two cores at 1.7 GHz have 3,400 million a second in all: at best 5 pictures a second instead of 60. This is counted in cycles, not measured on such a computer.

**A line in the log for each slow second** (`patches/slow-seconds.patch`, for 0.1.4). A second below 95 % of the speed writes the load of the processor, and how often and how long the program waited for values that the game reads back from
the card. Two players saw slow stretches at 4x, one with an RX 6900 XT, one with an RX 7600, and the log could not say why. The sun explains the first. For the second (25 to 34 pictures a second for 20 seconds) it is likely, because the
old wait gave about 29 at 4x on the card used here, but not proven.

Seen on a card at 4x with the sun in the picture: with the old wait each such second has a wait for every picture, 38 to 43 of them; the late wait has them too, but waits less than half as long. Without the sun there are none.
The load of the card is left out on purpose: the figure in the title is an estimate from a few steps and showed 2 % where the card was working.

**The sun once more**, with this build, because one long run seemed to contradict the first measurement. Again eight short runs each in turn at 4x: 53.8 ms for a picture with the old wait and 31.4 ms with the late one while the sun is in
view (the slowest late run 35.7, the fastest old one 48.2), 23.8 and 22.5 ms without the sun. The machine was busier than the first time; only the comparison counts.

## 2026-12-27 · Release 0.1.4

Version 0.1.4 was built by the [workflow](../.github/workflows/packages.yml) from commit 096cdf5 and published on 27 December 2026. The finished files were checked before that:

- **All six files** fit their checksums and hold the same runtime sources and tools on all three systems. The EXE and the AppImage name themselves 0.1.4.
- **The EXE under Wine**, with Wine's own .NET: it accepts both real discs and begins both setups, until the compiler runs. It refuses another game's disc by name, and a file that is no disc.
- **The AppImage as an update over 0.1.3**, with a saved career and a changed `keys.ini`: the setup ran by itself, 54 vector programs were ready, and the new build replaced the former one. The game ran 1,500 frames in full screen on a
  virtual screen and said "Load successful". Card and keys stayed the same. This ran with the files of commit 18b4e43, which name themselves 0.1.4-dev; what is inside is the same except for the version, the build date and marks that
  compilers and the Mac's signature set anew in each build.
- **A Linux package of commit 72d2637**, one correction of a note on the screen earlier: the whole setup with each disc, and with the US disc a start with every setting for RecompLauncher.
- **GitHub's machines** built and started the packages of all three systems without game data, the Mac with Metal.

Not tested with the finished files: writing a save, the EXE's window and its download of the build tools, a race on a real Windows PC, macOS with a disc, SteamOS, AMD and Intel cards, the start through RecompLauncher, and playing by hand.

## 2026-12-27 · Keys for driving, the hint at the start and a setup that goes on (for 1.0.0)

**Keys.** The game accelerates only with Cross, brakes only with Square and steers only with the left stick; the D-pad and the right stick do nothing in a race. Up to 0.1.4 this meant Space and B for the pedals beside A and D.
Now Up or W accelerates and Down or S brakes, but the same keys must also move through the menus. `driving-keys.patch` settles this in the runner: the game calls one function for every picture in which a player drives a car
(`0x146500` on the US disc, `0x147B58` on the European one), and only within three pictures after such a call the keys count as Cross and Square. In the pause menu the function is not called, so there they only move the selection.
A `keys.ini` that still holds the old default keys gets the new ones once; one with a changed key stays as it is.

Tested with real key presses in a window on a virtual screen, US disc, in a race in Rev City. The test read what the game stores for the car (`0x376F08`) while each key was held:

| Keys | The game stores |
| --- | --- |
| Up, W, Enter | accelerator, full |
| Down, S, Left Ctrl | brake, full |
| Left, A, Right, D | steering, growing to the side; also together with the accelerator |
| Space, Left Shift, E, Q | handbrake, clutch, gear up, gear down |

C changed the view and V the driving display. Escape paused the race; there Up, Down, W and S moved the selection and the game stored nothing for the car. Escape again, or Enter on "Continue", went back to the race with the same view, and Up accelerated at once.
In the options menu each press moved one line, Enter opened a page and Escape left it.

The European disc, judged by the pictures of a race in Rev City: Up and W accelerate, Down and S brake, Left and D steer, Space sets the handbrake, and the pause menu behaves the same.

**Reverse.** With automatic gears Q (L2) selects reverse once the car stands; the accelerator then drove it backwards at 52 mph, and E (R2) went back to first gear. Holding the brake at a standstill does nothing.

**The hint** "F1: menu and quit" stands at the top for five seconds after the start (`start-hint.patch`, `PS2_START_HINT=0` turns it off).

**The setup** stopped when the vector programs could not be prepared, although the game was already built. Now it says so and goes on, and the game compiles them while it runs. The change and its test come from my port of Wangan Midnight.

**Options without a disc.** The AppImage and the Windows EXE stopped when they were started with options but without `--disc`, although a start without options remembers the image. Now they take that one. The change and its test come from my port of Kaido Battle 2.
RecompLauncher always names the disc and was not affected.

## 2026-12-27 · A quick save loaded while the sun is read (for 1.0.0)

`late-depth-places.patch` from my port of Rumble Racing gives up a started read cleanly and starts the next one in another buffer. To force the fault I started every read twice. 0.1.4's form ended the program at the first such read, at 1x and at 4x; with the patch all 171 compared
pictures of a drive in Rev City were the same as with the old way of waiting for the card. Without the forced fault the pictures of the old and the new form are the same too:

| Drive | Pictures compared | Different |
| --- | --- | --- |
| Rev City, US disc, 1x and 4x | 171 each | 0 |
| Tsukuba, US disc | 96 | 0 |
| Mirage Crossing, US disc | 152 | 0 |
| Rev City, European disc | 300 | 0 |

The processor time per picture did not grow (medians of five runs each: 40.9 ms before and 41.5 ms after with the sun in view, 38.6 and 40.1 ms without). These runs shared a busy computer, so they only show that nothing became much slower.

## 2026-12-27 · Packages before 1.0.0

A Linux package with the code of 1.0.0 (it names itself 1.0.0-dev), on a virtual screen and with the software renderer:

- **The AppImage as an update over the published 0.1.4**, US disc, started with only `--widescreen`: it found the disc image of the last time, the setup ran by itself, and the new build replaced the former one. A saved career, a quick save made by 0.1.4 and a
  `keys.ini` with one changed key stayed the same. The quick save loaded, and the game ran on from it into the opening film.
- **An untouched `keys.ini` of 0.1.4** got the new keys at the next start.
- **The hint** stood on the black picture before the first logo and was gone when the logo came.
- **RecompLauncher's profile**, US disc: the setup step refused a wrong file and finished with the real disc, and the game started with every setting.
- **The European disc**: setup, then a start with a saved career, which loaded. The game then asks for the driving assist, as it always does.

54 vector programs were ready in each setup. Not tested here: a graphics card, the EXE and the Mac package, playing by hand.

## 2026-12-28 · Release 1.0.0

Version 1.0.0 was built by the [workflow](../.github/workflows/packages.yml) from commit 489ef47 and published on 28 December 2026. The finished files were checked before that:

- **All six files** fit their checksums and hold the same runtime sources and tools on all three systems. The Linux package differs from the one tested the day before only in the two files that name the version.
- **The EXE under Wine** names itself 1.0.0, accepts both real discs and begins both setups, until the compiler runs. It refuses another game's disc by name, and a file that is no disc.
- **The AppImage as an update over 0.1.4**, US disc: a saved career, a quick save of 0.1.4 and a changed `keys.ini` stayed the same, and the quick save loaded. An untouched old `keys.ini` got the new keys.
- **Setup on Linux** with each disc, a start with a saved career on each, and with the US disc a start with every setting for RecompLauncher. The pictures were looked at.
- **GitHub's machines** built and started the packages of all three systems without game data.

**Sounds that start again and again.** My port of Tourist Trophy started engine sounds anew 30 times a second, because the sound chip answered level 0 right after a start. Enthusia does not have this fault. In a lap of Tsukuba one sound does start every
33 to 50 ms, up to 16 times in a row. With that port's correction all sound events stayed the same: 3,811 at Tsukuba and 1,601 in a race in Rev City. So the game wants it that way. On the European disc only a race was heard in which the car stood at a wall for most of the time.

Not tested with the finished files: a race on a real Windows PC, macOS with a disc, SteamOS, AMD and Intel cards, the start through RecompLauncher, and playing by hand.

## 2026-12-28 · Every vector program of the boot program in the setup (for 1.0.1)

The setup of 1.0.0 prepares 54 vector programs by playing the starts of three races. Counted with the finished 1.0.0 in eleven scenes, which programs the game still meets unprepared:

| Scene | 1.0.0 | New setup |
| --- | --- | --- |
| Rev City, whole race (US) | 1 | 0 |
| Tsukuba (US) | 1, the same | 0 |
| Marco Strada, Mystic Caveway, Mirage Crossing, Speediapolis Ring (US) | 0 | 0 |
| New career, choice of a car, a race won (US) | 0 | 0 |
| Driving Revolution, stages 1 and 2 (US) | 0 | 0 |
| New career in the garage; a race in Rev City (Europe) | 0 | 0 |

**The change.** `tools/vectors.py` finds the upload commands of the vector code in the player's own boot program and every place in it where a program can start: 97 places, the same on both discs. `vu1-prepare-programs.patch`
hands them to the compiler during the first of the three drives. 95 programs are then ready. Eight of them came only from the drives, so the drives stay.

**The setup takes no longer** as far as a busy server can show it. Only the preparation, in the order old, new, new, old: 236, 233, 257 and 394 s. The programs of the list took about 20 s of that. The whole setup took 834 s with the US disc and 774 s with the European one.

**The longest picture.** From a state shortly before the missing program first runs in Rev City, at normal speed on four slow cores with a graphics card, six runs each in turn, 720 pictures:

| Median of six runs (lowest to highest) | 1.0.0 | Prepared |
| --- | --- | --- |
| Longest picture | 65.0 ms (60.0 to 66.8) | 55.7 ms (54.6 to 65.8) |
| Pictures over 50 ms | 12 (7 to 31) | 10.5 (3 to 13) |
| Mean | 34.3 ms | 33.2 ms |
| Pictures with interpreted programs | 265 | 0 |

The server was so busy that even the prepared runs were far from 60 pictures a second. So these numbers compare the two versions and say nothing about the speed a player gets. The gain is small: the program runs only once or twice in a picture, and it compiles in 6 to 13 s.

**Same pictures and sound.** All 1,223 captured pictures of the eleven scenes are the same as with the setup of 1.0.0, and so is the whole sound of four of them: Rev City and Tsukuba (US), the new career and the race (Europe).
In the European race the car stands at a wall for much of the time. With the separate drawing thread its pictures differ from run to run, also between two runs of the same version, so it was compared without that thread.

In a lap of Tsukuba every 64th call of a vector program was compared with the interpreter (`PS2_VU_CHECK=1`): 2,311,500 calls, no difference. The check reports that 96 % of them left the compiled code. That is its own doing: it lets the
interpreter finish a call from the first computed jump on. Without the check the jump goes on to the next compiled program, which is compared as a call of its own. No call at all was interpreted in the six prepared runs above.

Not counted: two players, replays, the courses that are locked at first and Driving Revolution from stage 3 on. Not measured on a Steam Deck.

**The count of the prepared programs (2026-12-28).** The setup compared the number of places it asked for with the number of programs that the next start loaded. The generator may leave a place to the interpreter, and then the setup
would have thrown all prepared programs away, although all was well. It now counts the programs that were made. The fix comes from my port of Battle Gear 3 (62633fa). With both supported discs both numbers have been equal in every setup so far,
in 1.0.0 as well, so no player should have met this. The new test fails with the old count and passes with the new one.

**The start from a launcher on Windows (2026-12-29, for 1.0.1).** For `--direct` the Windows program closes its console when it has it for itself. The number of the closed input went on to Python, which copies the input for every program whose output it redirects.
Depending on what the number belongs to by then, Windows answers "[WinError 50] The request is not supported" or error 6, and the game does not start although the setup is complete. Players reported it for two of my other ports; Enthusia has the same start program.
Now every such start in the tools names an empty input, and the program hands one on itself. Both parts and their tests come from my port of Kaido Battle 2 (4139e38, 1a6b027). `tests/windows_launcher.py` compiles the real `Launcher.cs` and starts it in four ways;
it needs Windows and runs with every build of the packages. Not seen: RecompLauncher starting the real game on a computer that had the error.

## 2026-12-29 · Release 1.0.1

Version 1.0.1 was built by the [workflow](../.github/workflows/packages.yml) from commit 60bed95 and published on 29 December 2026. The finished files were checked before that:

- **All six files** fit their checksums and hold the same runtime sources and tools on all three systems. Compared with 1.0.0, the Linux package differs in three setup tools, the new `vectors.py`, the two files that name the version, and three source files of the runtime.
- **The EXE under Wine** names itself 1.0.1, accepts both real discs and begins both setups. It refuses another game's disc by name, and a file that is no disc.
- **The AppImage as an update over 1.0.0**, US disc: the setup ran once more. A saved career, a quick save of 1.0.0, a changed `keys.ini` and the remembered disc stayed the same. The quick save and the career loaded. The pictures were looked at.
- **Setup on Linux** with the European disc, and a start with every setting for RecompLauncher.
- **GitHub's machines** built and started the packages of all three systems without game data. On Windows the real program was started in four ways, two of them with an unusable input, and handed on a usable one each time.

Not tested with the finished files: a race, a real Windows PC, the start through RecompLauncher on a computer that showed the error, macOS with a disc, SteamOS, AMD and Intel cards, and playing by hand.

**For 1.0.2, not checked yet.** `scale-cache.patch` no longer prepares the shaders of unused resolutions at the start when Direct3D 12 falls back to the older FXC compiler. This change came after 1.0.1 and is not in its files.

## 2026-12-29 · The European disc at 60 Hz (setting, for 1.0.2, off by default)

The European program moves everything in steps of 1/50 s and counts many times in pictures. The US program holds the same places with the numbers for 60, so both programs were laid over each other. `tools/sixty-europe.txt` names the 493 places that differ
for this reason. The translated game holds both versions of these instructions and chooses by a word that the game leaves unused (`--toggles` of the translator, `tools/rate.py`). Nine of the places lie in functions that nothing calls, so they are not translated.
The translator skipped instructions behind a branch without saying so; `toggle-delay-slots.patch` corrects that.

| Check | Result |
| --- | --- |
| Setting off, race in Rev City | 100 pictures and the whole sound the same as with the build before |
| Same throttle, brakes and steering by time at 60 Hz and with the US disc, Time Attack in Rev City | the car's place is the same in all 1,801 pictures, a crash included |
| The same drive at 50 Hz | 119.8 m instead of 121.6 m after 5 s; the two discs differ in the same way |
| Race clock | 8.000 s for 8 s of play, 50 and 60 Hz |
| Sound | same length, same pitch of the music at four moments |
| Picture | mode NTSC, all 448 lines, race display and menus in their places |
| Brake to picture | 4 pictures at both rates, so 67 instead of 80 ms inside the game |
| Memory card | a career saved at 50 Hz is loaded at 60 Hz |
| Replays | saved, listed, and loaded as a ghost at 60 Hz; under the name used at 50 Hz the list does not show them, and both kinds fit on one card |
| Whole lap against such a ghost | it starts in the same picture as the car, stays within half a metre of the drive it was saved from, and the game compares the two lap times |
| Memory card saved at 60 Hz | a career begun and saved at 60 Hz is loaded at 50 and at 60 Hz |
| Driving Revolution, stage 1, with the inputs of the US recording | at 60 Hz the car is within half a millimetre of its place on the US disc in all 1,798 pictures: rank S, 10,200 points on both. At 50 Hz the same inputs clear the stage with rank A and 10,000 points |
| Two players in Rev City, two virtual controllers | both halves of the picture right for the first 25 s of driving; the race clock runs 24.0 s in 1,440 pictures at 60 Hz and 18.0 s in 900 at 50 Hz |
| Setup from this source, European disc | finished without network; it starts at 60 and at 50 Hz as set |

**Films.** The film player starts a new picture at every second refresh: 25 a second at 50 Hz, as these films need, but 30 at 60 Hz. The picture of the opening film ran up to 2.6 s ahead of its sound. At 60 Hz the player now reads a value that the runner sets
25 times a second (`part-time-values.patch`). At eight moments of the film the picture is then 6.2 s and the sound 6.14 s earlier than at 50 Hz, in steps of 0.1 s. Both are earlier because the menus before it pass sooner.

**Replays** seem to hold the player's input for each picture (`key0.rep`), so they fit only one rate. At 60 Hz their folders on the card begin with BESLES-53126 instead of BESLES-53125.

Not checked: a whole race for two players, Driving Revolution from stage 2 on, a replay of 50 Hz under the name of 60 Hz, playing by hand, and the speed on a weak computer. The work per picture is that of the US disc.
Five numbers that differ between the programs were left as they are, because their meaning is not clear (`2043D8`, `138CB8`, `13A5AC`, `1C6CE8`, and a group at `1E0608`). The pictures in the background of the main menu change a fifth faster at 60 Hz.

## 2026-12-29 · A second start and the progress of the setup (for 1.0.2)

- **A second start.** The start keeps the lock of the setup folder as long as the game runs, so a second one never opened a second game, but it waited without a word until the first was closed. In some of my other ports a second game did
  open, without a memory card. The holder of the lock now writes beside it whether it sets the game up or plays. A second start waits for a setup and says so; while the game runs it ends with "The game is already running. Close it before you start it again.", code 3.
  The lock ends with the program that holds it, so nothing is left after a crash. The test uses two real processes.
- **Progress.** The build of the translator, the vector programs and the races played unseen now report how far they are, and after five seconds without news every finished step of the compiler does. The races write a small picture every 100 pictures; the setup reads its number and deletes it.
  From my port of Initial D: Special Stage (ebf8d96, 7733ea5) and R: Racing Evolution (6bd3de5). On Windows the download of the build tools reports too.
- **A closed setup** could leave compilers running until their file was done, because Ninja gives each its own process group. `together.py` is now that of my WRC port (e7a758f) with its two tests.
- **An unknown boot program** gets no 60 Hz: another version of the disc is refused, as before, and the package check translates a made-up program without the places of the European one.

**Checked with a Linux package of this source**, before the finished files: its own package check; a whole setup with the European disc on two compile jobs in 1,298 s, with 15.2 s as the longest time without news and no step back;
starts at 60 and at 50 Hz; a second start beside a running game, which ended with code 3 while the first game went on and its memory card stayed the same; a setup killed among 11 processes of the compiler, of which none was left after 4 s.

The change for the FXC compiler needs Windows with Direct3D 12 and without DXC. It is compiled here, but nobody has seen it at work with this game.

## 2026-12-30 · Picture format in the F1 menu, for 1.0.3

Until now only `--widescreen` chose 16:9. `patches/picture-format.patch` adds the line "Picture format" to the quick menu. `tools/view.py` now hands the runner the values of the 3D view for both formats, with place 3 for 4:3 and
place 4 for 16:9, and the runner writes those of the format that is shown. The choice is kept in `keys.ini` (`picture_format`). `--widescreen` starts with 16:9 whatever stands there. A window that nobody has resized takes the new
shape at the same height; that part comes from my port of WRC 1.

Checked with a package built from this source and the European disc:

- The package check, a whole setup, and the menu test in `ps2padtest`: each optional line is there or not, and the others keep their order.
- A race without the option: 100 pictures and the sound the same as before.
- In a window on a virtual screen, from a saved race, once with Vulkan on a graphics card and once with the software renderer:

| Step | Window | Width of the view in memory |
| --- | --- | --- |
| Start | 960x720 | 1.0 |
| 16:9 in F1 | 1280x720 | 0.75 |
| 4:3 in F1 | 960x720 | 1.0 |
| Next start after choosing 16:9 | 1280x720 | 0.75 |
| `--widescreen` with 4:3 in `keys.ini` | 1280x720 | 0.75 |
| 4:3 in F1 after resizing the window to 1000x800 | 1000x800 | 1.0 |
| 16:9 in F1 in full screen | 1920x1080 | 0.75 |

The saved race stands close to a wall, so these pictures show the shape but hardly the wider view; that was looked at for `--widescreen` (2026-12-27), which writes the same values. While the menu is open the game waits, so the scene
itself changes when it goes on. With the software renderer the shape of the picture changes only then, too. Not tried: Windows, macOS, the US disc and a race for two players with the new line.

**The finished disk image is opened up to three times.** On GitHub's Mac `hdiutil attach` failed once right after the image was made. `tools/package.py` now tries again after five seconds and lets hdiutil say why. The test uses
made-up failures.

**The editor for `keys.ini` stays open on Windows.** When the setup and the game ran in one start, the editor opened from F1 belonged to the setup's job and closed with the game. `let_go()` in `tools/together.py` comes from my port
of Battle Gear 3. Its test needs Windows and has not run here yet.

## 2026-12-30 · Letters in the folder's name stopped the setup on Windows

Python reads and prints in the old code page of Windows, and the translator writes the names of its files in UTF-8. So some letters in the path of the data folder, such as a
user's name, can stop the setup. My Rumble Racing port has the same lines: its setup failed on a real Windows in a folder with "Ł И" in its name and finished with this change,
which I took over unchanged. Every part of the setup now uses UTF-8, and the package test runs in such a folder. For this game it has not run on Windows yet.

## 2026-12-30 · Racing triggers and the game's own KEY CONFIG

A player gave SHIFT DOWN to Square in the game's menu and then could not brake with the left trigger any more. The layout always sent Cross and Square for the triggers, also in the menus, where the car
selection asks for L2 and R2 to turn its pages.

`patches/pedals-follow.patch` changes both. Whether somebody drives is known from the function that the translator marks with `--driving`. Then the triggers press the buttons that the game keeps for GAS and
BRAKE, eight words from `0x377D8C` on the US disc and from `0x381B8C` on the European one, `0xFC` further for player 2. Otherwise they are L2 and R2.

| Same KEY CONFIG: gas R2, brake L2, up Circle, down Square | 1.0.2 | now |
| --- | --- | --- |
| right trigger half and full | no throttle | 15 and 31 of 31 |
| left trigger half and full | shifts down | brake 15 and 31 of 31 |
| B and X at full throttle | shift, without throttle | shift, throttle stays at 31 |
| triggers in the car selection | Cross and Square | R2 and L2, the pages turn |

**A whole race** in Rev City with manual gears was driven by a program and then repeated by a virtual controller with triggers, B and X. The game stored the same steering, throttle, brake and gears in all 10,875 pictures, with 13
shifts up and 10 down, and both cars reached the finish. **KEY CONFIG stays** after SAVE in the OPTION menu and a new start with that memory card; without the save the default is back.

Seen on the US disc. On the European one the controller data are right with a changed table; its menu pages were not looked at. Not tried: a real controller and two players in the game.

## 2026-12-30 · Sticks and triggers in the F1 menu

A player found dead zones at both ends of the triggers' way. `patches/analog-feel.patch` turns the line "Left stick" into a page of its own: dead zone and response of the left stick, and where the triggers begin to
press and are fully pressed. The numbers stand in `keys.ini`; the old line `left_stick` is still read.

Tried in a window with the software renderer and a virtual controller that held the same position all the time, about half of the stick and 73 % of the trigger:

| | left stick | right trigger |
| --- | --- | --- |
| defaults | 190 | 187 |
| dead zone 30 %, response 30 %, triggers 10 to 90 % | 194 | 202 |
| the same after a new start | 194 | 202 |
| "Put back the defaults" | 190 | 187 |

These are the values that the game reads, 0 to 255 with 128 as the middle of the stick. Not tried: a real controller, and the page with the graphics card.

## 2026-12-30 · The launcher's settings and the wheel's calibration in the F1 menu

A player who starts the game without RecompLauncher missed its settings, and nothing in the menu said that F6 calibrates the wheel. `patches/start-settings.patch` adds the page "Settings for the next start". The
start program names the settings and reads the choices back from `keys.ini`, lines `start_...` (`tools/start_settings.py`); a launch option wins, and the page then says "set at launch". In `recomplauncher.json`
the first choice of the controller layout passes no option any more, so that the menu counts. The places of the choices are the same.

Tried with the packaged program in a window, software renderer: wheel layout and automatic resolution chosen, F11, started again in full screen with the wheel's layout; the calibration's first step stands over the
picture; `--controls classic` against the choice; 60 Hz with the European disc. Not tried: a real wheel, Windows, macOS.

## 2026-12-30 · When the screen pauses for a moment

A player saw the speed drop for a moment although the computer had little to do. The log could not say what the game had waited for. `patches/late-screen.patch` adds two kinds of lines: which display shows the
game, and for a wait of 30 ms or more, whether it was for a free picture, for handing over the work, for showing the picture or for the window system. `patches/catch-up.patch` lets the game make up for a single
pause of at most 250 ms: the next pictures follow a little faster until the time is right again. It does so only when the game needs at most 80 % of its time and the last pause is a second ago; the log says so.

Tried with a graphics card in the game's first, light screen, with pauses made on purpose:

| pause | result |
| --- | --- |
| 100 ms and 220 ms, 60 Hz without a wait for the screen | made up, 59 to 60 pictures a second over the whole run |
| about 210 ms, a screen of 59.94, 60 and 120 Hz | made up in 3 to 6 of the pauses of each run; not when a second pause followed at once |
| 220 ms, European disc, 50 Hz | made up |
| 220 ms on one processor core at 3x | made up |
| F1 opened while the game made up for a pause | the menu came at once and the speed stayed right after it |
| 1,000 ms, or 200 ms again and again | left alone, as before |

Not known: whether this is what the player saw, and how it feels in a race. The machine was shared with other work, so the numbers show the rule at work and not the speed of the game.

## 2026-12-30 · Racing triggers: every action has a button of its own

A player could not bind all actions with the racing triggers. With the game's own KEY CONFIG the triggers press Cross and Square, A and X pressed the same two, and nothing on the controller was L2 or R2, so gears could
not be changed. `patches/free-buttons.patch`: while driving, the button that a trigger takes over presses L2 or R2 instead. In menus nothing changes.

| While driving, KEY CONFIG unchanged | |
| --- | --- |
| right trigger, left trigger | accelerate, brake |
| A, X | gear up, gear down (at a standstill: forwards, reverse) |
| LB, RB | clutch, handbrake |
| B, Y | driving display, view |

`ps2padtest` presses all eight for eight different assignments of the pedals, for both players and with the places of both discs: each button of the console is reached exactly once. In a race on the US disc a virtual
controller pressed the triggers, A, X, LB and RB, and the game stored accelerator, brake, gear up, gear down, clutch and handbrake. With GAS on R2 and BRAKE on L2 everything is as before. Not tried: a real controller, and
A and X as gears in a race on the European disc.

## 2026-12-31 · The whole picture instead of the fields

A player asked whether the interlaced picture can be avoided. What the game does, on both discs: it draws 640x448, and at the start of the next picture shrinks that with 280 textured rectangles in two passes (the second at
half strength, one line lower) into a buffer of 224 lines, 256 at 50 Hz, one line further down in every second field. The display reads that buffer. So half of the lines and some sharpness were lost before our window saw them.

`patches/full-picture.patch` (`PS2_FULL_PICTURE=1`, set by the start program) recognises this step by its shape and not by the game: rectangles one to one across, up to two to one down, one colour, from a picture nobody has
changed since, and a display that then reads the target. It keeps the picture from before and shows it with the same brightness. Where anything does not fit, everything is as before.

| line-to-line detail, before and after | |
| --- | --- |
| race, US disc, 1x / 3x | 3.45 to 5.63 / 4.15 to 5.62 |
| options menu, US disc, 1x / 3x | 6.45 to 9.26 / 8.15 to 9.27 |
| race, European disc, 50 Hz, 1x / 3x | 1.91 to 2.58 / 2.12 to 2.60 |

The picture belongs to the same moment as the newest field, so nothing comes later. `ps2fullpicturetest` checks 25 cases without a disc. With a graphics card it was seen in a window at 1x and 3x and after a quick save and load.
It costs next to nothing: with a graphics card at 1x and two processor cores, three runs each took 19.7 to 22.9 ms of processor time for a picture without it and 19.9 to 20.7 ms with it.
PCSX2's no-interlacing patch for this game was read as a finding (where the picture lies); its code is not used.

## 2026-12-31 · The page "Steering wheel"

`patches/wheel-page.patch`. The old steps asked for buttons of the PS2 controller by name, only in the window's title in released versions, and left out L2, R2, Triangle, Square and the D-pad, so gears could not be changed. The
page has a line for each of the game's actions (`PS2_WHEEL_ACTIONS`, made in `tools/controls.py`). While driving, the buttons follow the game's KEY CONFIG. `ps2padtest` runs through it with a virtual wheel, for the names of both
discs and for the general list. In the real window a virtual wheel was asked for all 16 lines, one line was bound again and emptied after a restart in full screen, and the car was driven with it in a race on the US disc.
Not tried: a real wheel, the page in a race on the European disc.

## 2026-12-31 · Display settings

`patches/f1-display-settings.patch`, by the Battle Gear 3 project of the same author: window size, VSync, less input lag and the speed in the title, kept in `keys.ini`. Two changes here: a window size chosen in the menu follows the
switch between 4:3 and 16:9, and a value set from outside (`PS2_PICTURE_QUEUE`) wins over the file also at the start.

Tried in a window with a graphics card: size 960x720 to 1280x960, VSync, less input lag and the speed switched on in the menu, at once and in `keys.ini`. With less input lag on, single pauses of the screen were still made up for (6 in a run, none
without a pause). Not tried: Windows, macOS, and how the shorter delay feels.

## 2026-12-31 · The game's own steering wheel

A player found that the front wheels do not reach full lock at speed. With the wheel layout the wheel was the left stick of a controller, and the game lets a stick build up over two thirds of a second and turns the front wheels less the
faster the car is. The disc's driver knows four Logitech wheels. `patches/usb-wheel.patch` emulates two of them: Driving Force and Driving Force Pro. With the Pro the game asks for 900 degrees and leaves its limit out (at 0x10B084
in SLUS_209.67). The angle of the front wheels at full lock, read from the game's memory in a race on the US disc:

| speed | Driving Force Pro | Driving Force |
| --- | --- | --- |
| standstill | 33.0 degrees | 33.0 |
| 27 mph | 33.0 | 16.8 |
| 50 mph | 33.0 | 13.3 |
| 80 mph | 33.0 | 7.5 |

The wheel layout now uses the Pro; "Wheel turns" under F1, Settings for the next start, or `--wheel-type` chooses the Driving Force or the stick as before. Steering and pedals go to that wheel while the player drives, the buttons stay with
the controller: gear up, gear down, handbrake, clutch, view, driving display and pause were seen in the game that way. The game begins to set the wheel up when it is moved for the first time and needs three seconds; until then the
controller's way works beside it. After a quick save from an earlier version, with the accelerator held and the wheel turned all the time, not one picture was without them, with both wheels. A quick save made with the wheel can be loaded with a controller. On the European disc the game asks for 900 degrees too, and its display showed the
front wheels turned far at 88 km/h.

`ps2usbwheeltest` checks both wheels, both sockets and the changes between quick saves without a disc. Not tried: a real wheel, a race for two players with one, and the game's own menu for wheels. Force feedback stays off.

## 2026-12-31 · The folder of the game on Windows, less space, and setups that say why they failed

Taken over from my Rumble Racing port, where the choice of the folder and the clean-up come from my The Fast and the Furious port and the reasons of a failure from my WRC: Rally Evolved port:

- `packaging/GameFolder.cs`: the first start on Windows asks for the folder, and `--move` or Shift moves an installation. `tests/windows_folder.py` presses the buttons of the real windows with a made-up game. It passed under Wine: first start,
  moving on one drive and to another, a move that is cut off, folders that cannot be used, the folder of another port, a setup that fails.
- `tools/tidy.py`: after the setup, whatever only the setup needed is deleted, once the game has started without it. On Linux, with each of the two real discs, the build's folder shrank from 340 to 54 MB and the game started afterwards. A race
  start with this build and no prepared vector program gave the same 16 pictures as a build that was not cleaned. With the Windows program under Wine and the US disc, 80 MB of the build's folder stay, and the build tools shrink from 873 to 361 MB.
- `tools/failure.py`: a setup that fails ends with its reason and the first error of the build, on the screen and in the newest `.log`.
- `forget_old_places()` in `tools/build.py`: a setup that was broken off goes on when another copy of CMake runs than the last time.

`tests/windows_first_setup.py` sets the finished EXE up on GitHub's Windows with the real build tools, cleans them, compiles with what stays, and breaks a build off twice. Not tried: a whole setup with the disc on Windows, and moving a real installation.

## 2026-12-31 · Three repairs shared with my other PS2 ports

- **Compilers that went on after the game was closed** (`patches/compilers-end.patch`, Linux and macOS). The game compiles vector programs the setup did not meet while it is played. I closed the real US game on Linux with software drawing while
  three compilers were at work, with a compiler slowed down for the test. Closed like a window, the same with the log copy on, and ended by force: 1.5 seconds later no compiler was left; without the patch it was three each time. The game itself was gone in less than a second. Without a disc, `ps2exitcompilerstest` checks it with every package. A run with `--frames`, as in the setup, waits for the compilers on purpose. Not tried: the game on macOS.
- **The places of smaller textures** (`patches/mip-addresses.patch`). The game lets the chip work them out on Marco Strada and Tsukuba; on the other three recorded courses it does not. In 8.2 million triangles of those two laps the old and the new
  rule name the same places, and all 560 pictures of the five laps (software drawing, every 150th picture) are the same as before and as the stored sums. So nothing is known to look different; the patch is here for courses I have not
  recorded.
- **A clean-up that is ended by force** left a temporary folder in the game's folder. The next clean-up deletes it.

The package of this state passed its check with both discs: setup, clean-up, both ways to start, and 16 of 16 race pictures as before.

## 2026-12-31 · Release 1.0.2

Version 1.0.2 was built by the [workflow](../.github/workflows/packages.yml) from commit 2126f8b and published on 31 December 2026. A first build from commit c47d5f6 went through the whole check. Then the change for letters in the
folder's name came in, and the new files were checked again where it matters:

- **All six files** fit their checksums and hold the same runtime sources and tools on all three systems. Apart from the date, the second build differs from the first only in the UTF-8 switch for the setup.
- **The EXE under Wine** in a folder with "Ł Ж" in its name: the first build stopped at those letters, the second finished the setup with the real disc and started the game.
- **The AppImage as an update over 1.0.1**, US disc: memory card, quick save, a changed `keys.ini` and the remembered disc stayed the same, and the quick save loaded.
- **Only the first build:** setup on Linux with the European disc and a start with every setting for RecompLauncher; starts at 50 and at 60 Hz, each with quick saves of its own; a second start, which said that the game is already
  running; Driving Revolution, stage 1, at 60 Hz with the European disc, driven with the inputs from the US disc; a race with the setting off, with 100 of 100 pictures and the sound as before; the EXE under Wine, which accepts both discs,
  begins both setups and refuses others.

Not tested with the finished files: a race on a real Windows PC, macOS with a disc, SteamOS, AMD and Intel cards, and playing by hand.

## 2026-12-31 · The full picture can be switched off

The full picture stays on without any setting. `patches/full-picture-switch.patch` adds "Full picture" to F1, Display settings. It changes with the next picture the game shows, and `full_picture = off` in `keys.ini` keeps the choice. With real keys in a race on
an NVIDIA card (Linux, 2x) it was switched off, on and off again, and the next start kept it. `ps2fullpicturetest` switches it with made-up drawing, `ps2displaysettingstest` checks the line and the setting. The finished Windows program under Wine switched it off with real keys too, and its next start kept it. Not tried: the switch on a real Windows PC and on macOS.

## 2026-12-31 · Release 1.0.3

The [workflow](../.github/workflows/packages.yml) built the files of 1.0.3 from commit bb749ab. They were published on 31 December 2026. Before the release I checked:

- **All six files** fit their checksums and hold the same 305 support files on all three systems.
- **The EXE under Wine** did a whole setup with the US disc, about an hour on a very busy computer, and started the game. F1, Display settings switched the full picture off, and the next start kept it. The EXE also accepted both discs, began
  both setups, and refused another game's disc and a file that is no disc.
- **The clean-up of the Windows build tools** goes by the marks of the installer, which Wine's PowerShell does not write, so in that setup the tools stayed whole. With the marks put in place in a copy of the tools, the packaged `tidy.py` deleted
  CMake, Ninja and the unneeded parts of the compiler, and the rest still compiled a program that ran. On GitHub's Windows, where the installer itself writes the marks, `tests/windows_first_setup.py` checks the same.
- **The AppImage as an update over 1.0.2**, with each of the two discs: memory card and quick saves stayed the same, and a quick save of 1.0.2 loaded. The changed `keys.ini` and the remembered disc of the US installation were kept.
- **The Linux package** with the European disc: a whole setup, a start with every setting for RecompLauncher, 50 and 60 Hz with quick saves of their own, and a second start, which said that the game is already running.

Not tested with the finished files: a race, a real Windows PC with the disc, moving a real installation, macOS with a disc, a real steering wheel, SteamOS, AMD and Intel cards.

After the release, on 31 December, the finished files drove as well. The AppImage loaded the start of a race with the US disc on an NVIDIA card (Linux, 2x) and drove it for a few seconds with real keys. The runner
that these files compile replayed the recorded lap of Tsukuba from power-on to the result on that card, and all five recorded laps with software drawing, with 560 of 560 pictures as stored.

## 2026-12-31 · The page Steering wheel got stuck with a real wheel

A player's page stood at "Wheel straight, let go of pedals and buttons" and did not go on. It waited until no button was down and nothing moved, without an end. `tests/wheel_page.cpp` is a made-up player who does what the page asks,
with 16 kinds of virtual wheels and pedals. With the page of 1.0.3, 11 of them fail:

| | 1.0.3 | now |
| --- | --- | --- |
| a button or a hat that is down all the time, such as a gear lever or a rotary switch; an axis that never rests | stuck at the first question | works |
| a wheel that stays where it is let go | stuck at "Good. Let go." | works |
| a brake that measures force and trembles; pedals that are pressed and let go at once | stuck at the pedal | works |
| a switch that stays down; pedals that do not come back all the way | stuck at "Good. Let go." | works |
| pedals that tell where they are only once they are touched | wrong end stored, half a pedal does nothing | works |

`patches/wheel-page-ways.patch` changes that. The page also shows what it receives, names the devices it found and writes them into the log.

**The start ways.** The player saw this with the EXE, not with RecompLauncher. With the published files of 1.0.3 the choice in RecompLauncher, the option `--controls wheel` and the choice in F1 hand the same settings to the game: compared
in the AppImage with the real game and in the EXE under Wine with a made-up one. The page got stuck the same way in all three with a virtual wheel that holds a button, and went on without the button. What differs: RecompLauncher's choice counts
for its own starts only, and an EXE without a choice of its own starts with the layout for controllers. There 1.0.3 says that a wheel "cannot be used here", or takes it for a controller, and F6 does nothing. The calibration
(`wheel.ini`) lies in the data folder, and RecompLauncher has another one than the EXE.

So the game now names a wheel that is plugged in and the key F6, and F6 leads to the line where the layout is chosen.

In the real window (US disc, software drawing, Linux) a virtual wheel answered all 16 lines while one button was down the whole time. After a restart in full screen everything was there; one line was asked for again and one emptied. Then it
drove in a race: half and full accelerator and brake, both directions, both gears, handbrake and clutch arrived in every picture that was looked at. In a second run the game started with the layout for controllers, named the wheel that was
plugged in, F6 led to the choice, and the next start had the page with the wheel in it.

Not known: which of these the player's wheel does. Not tried: a real wheel.

## 2027-01-01 · The full picture: a striped ghost car, and a picture that stood still

Two faults of 1.0.3, reported by a player, both with "Full picture" on:

- **The ghost car in time trial showed every other line.** The trace of a picture with a ghost (European disc) has 81 groups of shapes with SCANMSK 2 in one run, all in the large picture, and 655 without. The game leaves out every
  other line, and the step into the field mixes the lines into a half transparent car. The full picture leaves that step out.
- **The car selection stood still while the camera swings and then jumped.** During the swing the game lays each picture over the last one: with 127 of 128 at first, with 14 in the fastest part, and the second pass with half of that.
  Only 128 was accepted.

`patches/full-picture-ghost.patch` changes both. What was tried:

| | |
| --- | --- |
| Made-up pictures, no disc | `ps2fullpicturetest`, 56 checks, with software drawing and with the graphics card's programs at 1x, 2x and 4x on a software Vulkan driver |
| Car selection, US disc, 1,200 pictures in a row, software drawing | the old picture stood still in 127 of them before, in none during a swing now; with the full picture off all 1,200 are the same as before |
| The same swing on an NVIDIA card at 4x | 53 pictures stood still before, none now |
| Start of a lap against a ghost, European disc, NVIDIA card, 1x and 4x | stripes before, a see-through car now |
| Whole lap against the ghost, same card, 2x | 2'09"226 against the ghost's 2'10"133, 83 pictures, all different, 21 of them looked at |

An earlier form of the patch (commit 4c49202) stopped the real game's picture: the made-up test drew the two passes one after the other, the game draws them piece by piece. The test does both now.

What the patch does not get right: a shape that the game draws after the ghost and that lies behind it. On a television it shows on every other line, here the ghost hides it completely. With the European disc this is an orange strip at the
bottom of the screen that pulses; of 24 pictures, one every 5, from the start of a lap, it was missing in two, while the ghost drives through the player's car.

What the change costs on the same NVIDIA card, on a busy computer, so the numbers are good for a comparison only. Made-up drawing, 400 pictures each: 0.7 to 1.0 ms more at 1x, 1.7 to 1.8 at 2x, 2.5 to 3.8 at 4x. The first ten seconds of a lap
with a ghost, without the speed limit, five runs each: 26.5 ms a picture with 1.0.3 and 29.0 with 1.0.4 at 1x, 31.6 and 32.7 at 4x. The runs differ by more than that among themselves.

## 2027-01-01 · Release 1.0.4

Built from commit 0a64ea0 and published on 1 January 2027. The provenance names this commit for all six files.

| | |
| --- | --- |
| Windows program under Wine, over an installation of 1.0.3, US disc | setup to the end, memory card, changed key and quick save kept, quick load, the full picture switched off in F1 and stored, the page Steering wheel without a wheel. Wine has no curl, so the three archives that the setup fetches again were put there by hand; GitHub's Windows tests that step with the real program |
| AppImage over 1.0.3, both discs | setup to the end, everything of the player kept, start with the card |
| Race with real keys, US disc, NVIDIA card, 2x | driven into the tunnel, F1 opened and closed |
| Recorded laps, US disc, software drawing | five courses, all 560 pictures the same as the stored ones |
| Steering wheel page with the finished game | a virtual wheel answered all 16 lines with one button down the whole time, one line asked again and emptied after a restart in full screen, then pedals, both directions, gears, handbrake and clutch in a race. In a first try the page came up so late on the busy computer that the made-up wheel was already turned; the test turns it later now |
| The same contents on all three systems | all six files, 306 files the same on the three systems, checksums right |

## 2027-01-01 · 6x and 8x stay chosen

A player asked why 6x has to be chosen again at every start. That was on purpose: only 1x to 4x were written to `keys.ini`, because a graphics card that cannot start with 6x leaves no menu to go back in.

`patches/keep-high-scale.patch` keeps them on a line of their own, `high_scale`. The game takes the line out before the graphics start, and writes it back when pictures have been shown for a minute or the game is quit. After a start that fails,
the line `scale` (1x to 4x) counts again.

Tried with the US disc in a real window on an NVIDIA card (Linux), with real keys:

| | |
| --- | --- |
| 6x chosen in F1, game quit | the next start has 6x, also when the game was quit right after the choice |
| The start with 6x killed half a second after it began | the next start has 1x |
| Left running with 6x | the line stands again after about a minute |
| 3x chosen afterwards | 6x is gone, 3x is there at the next start |

20 checks without a window: `ps2highscaletest`. Not tried: Windows, where a start at 4x or more asks for Vulkan first, and a graphics card that really fails with 6x.

## 2027-01-01 · Rain: a third of the passes, and why

A player's graphics card held 35 to 40 pictures a second with 6x on Marco Strada in the rain. In the recorded lap of this course the card made 280 passes for one picture at 6x, 235 of them for a single shape or a few, each after a
copy of a large part of the memory. That took 20 of the 31 to 34 ms. The drops are not the reason. The game redraws a small picture of 256 x 256 each time, with mipmap textures whose level 1 is at address 0. The runtime took everything from
there up to the texture as read, the small picture lies in between, and so nearly every shape of it ended a batch. `patches/mip-levels-apart.patch` counts each level by itself.

On an NVIDIA card (Linux, Vulkan), the sum of all steps of a picture, the middle of 60, on a computer with other work, so good for a comparison only:

| | Passes before | after | Time before | after |
| --- | --- | --- | --- | --- |
| Marco Strada, rain, 1x | 239 | 61 | 4.8 ms | 2.6 ms |
| the same, 4x | 278 | 62 | 19.4 ms | 9.4 ms |
| the same, 6x | 280 | 62 | 33.7 ms | 23.4 ms |
| Tsukuba, dry, 1x | 110 | 56 | 3.1 ms | 2.0 ms |
| the same, 4x | 111 | 57 | 9.8 ms | 7.9 ms |
| the same, 6x | 111 | 57 | 19.7 ms | 16.5 ms |

156 pictures of these runs are the same before and after, and so are all pictures of two whole laps at 2x, Marco Strada (101 pictures, 216 passes before and 68 after) and Mystic Caveway (115 pictures, 54 passes before and after). Without a disc: `ps2miplevelstest`, seven layouts of texture, levels and picture in memory,
shape by shape against all in one go, at 1x, 2x and 4x.

Not tried: Direct3D 12, Metal, other graphics cards, and what the change brings in pictures a second on a player's computer. The load of the processor did not change.

## 2027-01-01 · 6x and 8x with the full picture off

With "Full picture" off, two fields lie on top of each other at 6x and 8x, so that moving things were visible twice. `patches/field-motion-ultra.patch`, from my port of Tokyo Xtreme Racer Zero, keeps four fields there as at the lower
resolutions. Seen in the real window at 6x in a race (US disc, NVIDIA card, Linux): before, the last digits of the clock were two numbers in one place and thin poles were double; now they look as at 4x. With the full picture on nothing changes.
Without room for four fields (made up by a test switch) 6x stays and the picture is the same as before. 8x was only captured, not looked at in the window.

## 2027-01-01 · What the extra processor load on Vulkan is

In a player's logs the game needs about half a processor core with Direct3D 12 and a whole one with Vulkan. On an NVIDIA card under Linux, in the rain at 6x, the busiest thread is the one that hands pictures to the card. It sits in the
driver's call that shows the picture and reads the clock again and again until the picture is through: it waits, it does not work. The game itself needs about 11 % of a core there and the tile lists about 30 %. Whether the driver does the same
on Windows is not known.

## 2027-01-01 · Vector programs of both discs

The vector code of the two accepted discs is the same byte for byte, so the setup prepares both in the same way. `tools/vectors.py` has two more rules from my port of Tokyo Xtreme Racer Zero and finds one start more, 98 instead of 97.
It was not needed in what I tried: in the five recorded laps (US disc) the game loaded the 95 programs that the setup of 1.0.4 had made, compiled none while driving and interpreted none. Not counted with the European disc.

## 2027-01-01 · Before 1.0.5

All changes since 1.0.4 together, without a disc: `ps2highscaletest`, `ps2wheelpagetest` (34 checks), `ps2fullpicturetest` (56 checks, in software and on the card's programs at 1x, 2x and 4x), `ps2miplevelstest` and `ps2fieldmotiontest`
(1x and 4x), all passed on a software Vulkan driver. The finished files are not checked yet.

## 2027-01-01 · Release 1.0.5

Built from commit 1e832d0 and published on 1 January 2027. The provenance names this commit for all six files.

| | |
| --- | --- |
| Windows program under Wine, over an installation of 1.0.4, US disc | setup to the end, memory card, changed key and quick save kept, quick load, the full picture switched off in F1. Wine has no curl, so the archives that the setup fetches again were put there by hand; GitHub's Windows tests that step with the real program |
| Windows program under Wine | accepts both discs, refuses another game's disc and a file that is no disc, and begins both setups |
| AppImage over 1.0.4, both discs | setup to the end, everything of the player kept, a second start beside the first one refused |
| Race with real keys, US disc, NVIDIA card, 2x | quick load, the first seconds of driving, F1 opened and closed. The computer was so busy that only about three seconds of the race went by |
| The Tsukuba lap on the same card at 2x | the overview of its pictures is the same as with 1.0.4, and the same number of processor cycles |
| Recorded laps, US disc, software drawing | five courses, all 560 pictures the same as the stored ones |
| Steering wheel page with the finished game | as with 1.0.4: all 16 lines with one button down the whole time, then pedals, both directions, gears, handbrake and clutch in a race |
| The same contents on all three systems | all six files, 309 files the same on the three systems, checksums right |

A first try of the race was cut off: the computer stood still for eight minutes for another measurement, longer than the test allows. Not tried: a real Windows PC, a real steering wheel, a Mac with a disc, and cards of AMD and Intel.

## 2027-01-01 · After 1.0.5: the disc image read beside the game

`patches/disc-beside.patch` takes the disc reader of ps2nr (commit dfd8b2b) as it is there. In the window a thread of its own now reads the disc image ahead where the game reads in a row, so that a disk that is slow for a moment does not stop
picture and sound. In ps2nr a film on a slow disk stood still 26 times without it and never with it, in another game. The first read at a new place still waits.

`tools/check_package.py` builds and runs `ps2discbesidetest` on all three systems, plain and as on a busy computer, and with it the tests for the mipmap levels and for 6x and 8x. Open: Enthusia itself from power-on to a race with and without it,
where pictures and sound have to be the same.

## 2027-01-01 · A slow computer may take as long as it needs to prepare the game

The setup ended each unseen race after an hour in all, also while it moved on. The game was kept, but the vector programs made so far were thrown away, so that it stuttered at first on exactly those computers. Now each new picture, each
finished program and each line in the log counts as a sign of life, shown or not, and only an hour without any ends the step. Found in my port of Tourist Trophy.

The test uses a made-up clock: with a sign of life every 100 seconds the step is ready after two hours, and one that stands still ends an hour after its last sign. With the old code it fails. Two fixed limits stay, because a setup does not
fail by them: three minutes for the graphics card's programs, which the first start makes otherwise, and ten minutes for the one picture that decides whether the files of the build can go.

## 2027-01-01 · The first save on a new memory card

Every player starts with a card that is not formatted, and this had never been tried. With the finished 1.0.5 and the US disc it works: Option, SAVE, YES to a new save file, a warning, then "Format memory card?". There the game has NO
selected; with YES it formats the card and saves. A new start loads the save by itself, and the card checker finds no errors. At the start the game says nothing about a card that is not formatted. Not tried with the European disc.

## 2027-01-01 · 1.0.5 on a player's computer, and the camera swing in the car selection

Logs of a GeForce RTX 3070 Ti with Vulkan: at 6x the median went from 40 refreshes a second with 1.0.4 to 56 with 1.0.5, and the game waited 25 times for the card instead of 2,703 times. At 4x it held 60 for all 299 seconds.

The camera swing in the car selection costs frames at 6x. Measured on an NVIDIA card: the passes go from 17 to 112 a picture when the car appears, with 1.0.4 as with 1.0.5, but the small ones cost next to nothing. The time goes into the car,
which fills the screen, and into blending two views over the whole screen: about 50 ms a picture at 6x in the dearest stretch, on a busy computer. Over the whole scene the median was 35 ms at 6x and 12 ms at 4x.

## 2027-01-01 · The disc reader with the real disc

Pictures and sound were the same with and without it in two stretches with the US disc: from power-on through the film (130 pictures, 44 s of sound; the pictures also with a disk made slow) and from the main menu to the car selection
(68 pictures, 34 s of sound). Open: the loading of a course and the race after it. The computer was too busy to get there in time.

## 2027-01-01 · A thin line across the middle of the car selection

A player saw a horizontal split in the middle of the screen, with this port and with an emulator. It is the game's own: in the car selection it draws the scene in two halves, upper and lower, each with 448 lines, shrinks each to 224 and puts
them together. The filter takes the lines 2y - 1 and 2y instead of 2y and 2y + 1. At the upper edge of the lower half line -1 is missing, so the scene jumps there. At higher resolutions the jump grows to half a line, with the same line repeated under it.

`patches/even-shrink.patch` (`PS2_EVEN_SHRINK=1`, set by the start program) lets such a step read one line further down. It is recognised by its shape, not by the game: filtered, one to one across, exactly two to one down, and a region that ends with the piece.

| Checked | Result |
| --- | --- |
| `ps2evenshrinktest` with made-up halves, 1x, and 4x with the card's renderer on a software driver | every line the mean of its own two, no jump; without the setting both checks fail at 1x, and 4x has the jump and the repeated lines |
| The player's car in the car selection, US disc, 4x, same driver | the break across a slanted line and a round mark before, none after |
| From the car selection into a race, 140 pictures at 1x | only the car selection changes (frames 6220 to 7560); loading, grid and race are the same to the last pixel |
| A whole lap of Tsukuba to the result, and every camera view and the pause there and on Marco Strada, 1x | drawn in one piece, no seam in the middle |
| The replay after that lap, 1x | the same |

The European disc at 50 Hz does the same. At 4x on the software driver the decal on the car's wing is broken before and whole after. Of 130 pictures from there into the race in Rev City at 1x, only the 26 of the car selection change.

The player had reported the line in races too. I could not reproduce that, and they now think that they saw it in a video of an emulator. Not tried: a real graphics card, and 6x and 8x with the game.

## 2027-01-01 · The steering counts from the middle of the wheel's axis

The page "Steering wheel" took the place where the wheel stood as its centre. A player with a real wheel met a dead zone to one side or a centre beside the real one. `patches/wheel-centre.patch`: 0 of the axis is straight, its ends are full lock. Pedals are
measured as before. A `wheel.ini` with a shifted centre is put right when it is read. Two more faults went with it: with the wheel at one of its stops the page got stuck, and a wheel turned only half way became full lock at half a turn.

A way to full lock of less than half the axis stays as long as it was: middle 900 with the ends 12000 and -10000 becomes 0 with 11100 and -10900. The first form of the patch made the whole axis of it, so that the same turn steered about three times less.
It was never released; the ps2nr project found it.

`ps2wheelpagetest` has 48 checks with virtual wheels: all pass. Of the first 47, 13 fail with the page of 1.0.5; the one for the short way fails with the first form of the patch. Not tried: a real wheel. A wheel whose axis does not reach its ends gets no full lock; `wheel.ini` has a range for that.

## 2027-01-01 · What the game sends to a steering wheel

Recorded with `PS2_WHEEL_FFB=trace` in a race in Rev City, US disc, with a made-up driver. Nothing of it reaches a real wheel: force feedback stays off.

- **Driving Force Pro** (what the wheel layout uses): three forces at once. A spring towards a centre that moves with the front wheels, a damper that is strong at a standstill and weaker at speed, and jolts, up to about 20 of 127 on the road and
  up to the full 127 in crashes.
- **Driving Force:** one constant force every 8 ms, in which the game has worked all that out itself.
- When the game sets the wheel up, it turns it with 60 % of its force for three seconds to one side and then to the other. A strong wheel must never get that.

`ps2/wheel_feedback.hpp` understands the constant force only. With the Driving Force Pro that would be the jolts without the pull of the steering, so the spring and the damper have to come first.

## 2027-01-01 · A step that nobody sees is left out

With the whole picture on the screen the game still shrinks every picture into a field for the TV. In the records of an NVIDIA card at 6x that step is the first of every picture and no small one:

| Scene, 6x | Whole picture | This step |
| --- | --- | --- |
| Tsukuba, dry | 16.5 ms | 2.4 ms, 15 % of the time |
| Marco Strada, rain | 23.4 ms | 2.3 ms, 10 % |
| Car selection with the camera swing | 34.6 ms | 2.0 ms, 7 % |

`patches/full-picture-spare.patch` draws it only in every eighth picture, and always while the whole picture is not certain to be shown (`PS2_FULL_PICTURE_SPARE=0` draws it always). On average that should save seven eighths of these shares;
the one picture in eight takes as long as before. The times come from a busy computer and from before the change. **The time with the change is not measured on a card yet.**

- `ps2fullpicturetest`: 60 checks pass in software and with the card's renderer on a software driver at 1x and 2x; 56 of 64 steps are left out.
- Work counted picture by picture on the US disc, 1x, software driver: from the first time the whole picture is on the screen, the step is missing in seven of eight pictures of the camera swing (two rounds of eight counted) and in all five counted of a race. The captures are the same.
- European disc, card's renderer on a software driver at 1x: all 1,700 pictures from the car selection over the loading screen into the race and the pause menu are the same with and without it.

## 2027-01-02 · Before 1.0.6

Since 1.0.5: the split line in the car selection, the centre of a steering wheel, the unseen step, reading the disc beside the game, and a setup that no longer ends because it takes long. The state before the last repair of the wheel page (a03a5a8)
passed the checks of the packages on GitHub's Windows, Linux and macOS, without a disc. `ps2wheelpagetest` with that repair: 48 checks on Linux. The finished files are not checked yet.

## 2027-01-02 · The finished files of 1.0.6

Built from commit 8abc101. The provenance names this commit for all six files. Everything here was drawn by the processor.

| | |
| --- | --- |
| The six files | checksums and signatures right, the same support files on the three systems |
| AppImage over 1.0.5, both discs | setup to the end, memory card, keys and quick saves kept (a changed key with the US disc), a second start beside the first one refused |
| A quick save made with the finished 1.0.5 | loads in 1.0.6, both discs |
| European disc | the setup step and a start with each setting for RecompLauncher, 50 Hz, and 60 Hz with its own quick saves; only the menus at the start |
| Race with real keys, US disc, 1x | quick load, the first two and a half seconds of driving, F1 opened and closed, the window closed |
| Recorded laps, US disc | five courses, all 560 pictures the same as the stored ones |
| Steering wheel page with the finished game | all 16 lines with one button down the whole time, one line again, one emptied; then pedals, both directions, gears, handbrake and clutch in a race |
| Windows program | on GitHub's Windows with a made-up disc: fetches its build tools, starts the setup, names the reason when it fails, and goes on with a build that was broken off |

Not tried: the Windows program with a real disc, this version on a graphics card, a real steering wheel, and a Mac with a disc.

## 2027-01-02 · Written for the version after 1.0.6

Nothing here is in a release yet. The small tests passed; none of it has run in a finished build of the game.

| Change | Where | Still to be seen |
|---|---|---|
| Skip the logos and the opening film, off by default (issue 9): F1, `skip_intro` in `keys.ini`, `--skip-intro`, RecompLauncher | `patches/skip-intro.patch`; `ps2introtest` | both discs, with and without a memory card; that everything stays the same while it is off |
| Strict VSync (from my engine ps2nr, 731d69c and 71dee2c) | `patches/strict-vsync.patch`; `ps2displaysettingstest` | F1 off, on, strict and round; the restart; whether it ends tearing anywhere |
| The screen may sleep while the window is minimized, and after five minutes without input in the F1 menu (ps2nr, 221f85b and 7a43df3) | `patches/screen-awake.patch` | Windows and Linux with a screen |
| The game's files never go into the folder of another port, and a renamed memory card does not make the own folder a foreign one (ps2nr, b0b2f75 and ec45b92) | `packaging/GameFolder.cs` | `tests/windows_folder.py` on Windows |
| The setup works with Python 3.9, which a Mac has of its own (ps2nr, 5befb5e) | `tools/scratch.py`, `tools/desktop.py` | a whole setup with it |
| A busy Linux computer whose compiler answers late no longer counts as one without a compiler | `tools/linux_tools.py` | |

Measured with the US disc and the program of 1.0.6, by button presses from outside: the title comes after about 143 s as it is, and after about 9 s with the logos switched off and the film ended by Start.
