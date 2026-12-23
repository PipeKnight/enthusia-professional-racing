# Test driver for finishing races (from Enthusia, 23 December 2026)

Files on drig-1, in ~/recomp/projects/enthusia-professional-racing:
- patches/test-driver.patch: PS2_DRIVE=<commands pipe>,<replies pipe>. Once per frame another process can read guest
  RAM and set the pad, with pressure for Cross and Square. Inactive without the variable. Applied on top of the Tourist Trophy patch stack.
- tools/pilot.py: follows the path of a computer opponent. Only CARS, STRIDE and COUNT are specific to a game.
- tools/probe.py --pilot / --inputs: runs it, and replays its input without the hook (a whole race from power-on, 69 of 69 captures identical).
- tools/braking.py (probe.py --pilot --driver braking.py): fixed brake pressure from a given frame, logs the path.
- tools/pedals.py (probe.py --pilot --driver pedals.py): throttle and brake pressures on a schedule, logs the speed.
- tools/pilot.py --gas limits the throttle pressure; such a run can only be replayed with the driver itself.

Finding car positions: save RAM every 10 frames just after the start, then look for float triples (x, y, z) whose
step length grows smoothly. The player and opponents appear at a constant stride.
Limits: it hits fences, and it needs opponents that drive the whole lap.
