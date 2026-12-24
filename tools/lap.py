"""Turn one lap of any car, logged by tools/pilot.py in cars.txt, into a path with speeds for pilot.py --path --speeds.

    python3 tools/lap.py local/probes/RUN [RUN ...] --car N [--lap 2] --out local/paths/NAME.json
"""
import argparse
import json
import math
from pathlib import Path

STEP = 3.0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", type=Path, nargs="+")
    parser.add_argument("--car", type=int, required=True, help="0 is the player")
    parser.add_argument("--lap", type=int, default=2, help="laps count from the first logged frame")
    parser.add_argument("--skip", type=float, default=0, help="start the lap this many seconds into the log, past a standing start")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = {}
    for run in args.runs:
        for line in (run / "cars.txt").read_text().splitlines():
            frame, *values = line.split()
            rows[int(frame)] = tuple(map(float, values[2 * args.car:2 * args.car + 2]))
    frames = sorted(rows)[round(60 * args.skip):]
    # lap boundaries: passing closest to a point well into the run after having been far away
    origin, starts, away = rows[frames[0]], [frames[0]], False
    for a, b, c in zip(frames, frames[1:], frames[2:]):
        gap = math.dist(rows[b], origin)
        away |= gap > 200
        if away and gap < 40 and gap <= math.dist(rows[a], origin) and gap < math.dist(rows[c], origin):
            starts.append(b)
            away = False
    if len(starts) <= args.lap:
        raise SystemExit(f"Only {len(starts) - 1} complete laps")
    first, last = starts[args.lap - 1], starts[args.lap]
    track = [rows[f] for f in range(first, last + 1)]
    speed = [math.dist(track[max(0, i - 4)], track[min(len(track) - 1, i + 4)]) * 60 / (min(len(track) - 1, i + 4) - max(0, i - 4))
             for i in range(len(track))]
    path, need = [[*track[0], speed[0]]], STEP
    for i in range(1, len(track)):
        a, b = track[i - 1], track[i]
        length = math.dist(a, b)
        while length and need <= length:
            part = need / length
            path.append([a[0] + part * (b[0] - a[0]), a[1] + part * (b[1] - a[1]), speed[i]])
            need += STEP
        need -= length
    if math.dist(path[-1][:2], path[0][:2]) < STEP / 2:
        path.pop()
    args.out.write_text(json.dumps(path))
    print(f"laps start at {starts}; lap {args.lap}: {(last - first) / 60:.2f} s, {len(path) * STEP:.0f} m, "
          f"speed {min(speed):.1f} to {max(speed):.1f} m/s")


if __name__ == "__main__":
    main()
