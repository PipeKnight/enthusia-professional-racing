"""Look for objects that the game leaves out at the edges of the 16:9 view.

Each recorded lap runs twice with the same pad input: as --widescreen shows it (0.75, see view.py) and with a view half as wide again (0.5).
The middle two thirds of the wider picture show the same scene, but there the edges of the 16:9 picture lie far inside the view. An object
that the game drops too early at the edge is missing in the first picture and present in the second. The race display does not move with the
view, so places that differ in most pictures are left out. The result is a list and a sheet of the pictures that differ most: look at them.
"""
import argparse
from pathlib import Path
import subprocess
import sys

import numpy
from PIL import Image, ImageDraw

from check_laps import LAPS, ROOT, TESTS, lines
import view

WIDER = 0.5
CELLS = 80, 56
REV_CITY = 16700


def lap(args, name, squeeze):
    out = f"{args.prefix}{name}-{round(100 * squeeze)}"
    menus = lines("rev-city-menus.route")
    if name == "rev-city":
        presses, frames, record = menus, REV_CITY, "rev-city-race.inputs"
    else:
        rights, frames = LAPS[name]
        presses = [line for line in menus if int(line.split(":")[0]) <= 3700] + lines("courses.route") + [f"{4916 + 18 * i}:right:5" for i in range(1, rights)]
        record = f"{name}.inputs"
    command = [sys.executable, "-B", ROOT / "tools/probe.py", args.disc, out, "--work", args.work, "--build", args.build, "--frames", frames, "--every", 150,
               "--env", "PS2_TEST_DRAW_EVERY=150", "--inputs", TESTS / record, "--squeeze", squeeze]
    for press in presses:
        command += ["--press", press]
    return subprocess.Popen([*map(str, command)]), args.work / "probes" / out


def cells(picture, part=1.0):
    width, height = picture.size
    side = width * (1 - part) / 2
    return numpy.asarray(picture.resize(CELLS, Image.BOX, (side, 0, width - side, height)), numpy.float32)


def compare(first, second, sheet, start):
    pairs = [(a, second / a.name) for a in sorted(first.glob("frame_*.ppm")) if int(a.stem[6:]) >= start]
    off = numpy.stack([numpy.abs(cells(Image.open(a)) - cells(Image.open(b), WIDER / view.WIDE)).max(2) > 40 for a, b in pairs])
    off &= ~(off.mean(0) > 0.4)
    edge = numpy.zeros(CELLS[0], bool)
    edge[:CELLS[0] // 6] = edge[-CELLS[0] // 6:] = True
    score = off[:, :, edge].mean((1, 2))
    order = numpy.argsort(-score)[:8]
    page = Image.new("RGB", (4 * 430, 4 * 260), "white")
    for i, n in enumerate(order):
        x, y = i % 4 * 430, i // 4 * 520
        a, b = (Image.open(p).convert("RGB") for p in pairs[n])
        side = b.width * (1 - WIDER / view.WIDE) / 2
        page.paste(a.resize((427, 240)), (x, y + 16))
        page.paste(b.resize((427, 240), Image.BILINEAR, (side, 0, b.width - side, b.height)), (x, y + 276))
        ImageDraw.Draw(page).text((x + 4, y + 2), f"{pairs[n][0].stem}: {100 * score[n]:.0f} % of the edges differ; below: the wider view", "black")
    page.save(sheet, quality=88)
    return len(pairs), [(pairs[n][0].stem, round(100 * float(score[n]))) for n in order], round(100 * float(numpy.median(score)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("--only", choices=[*LAPS, "rev-city"], action="append")
    parser.add_argument("--work", type=Path, default=ROOT / "local", help="folder with the runner, its game folder and the output")
    parser.add_argument("--build", default="build")
    parser.add_argument("--prefix", default="wide-")
    args = parser.parse_args()
    args.work = args.work.resolve()
    for name in args.only or ["rev-city", *LAPS]:
        runs = [lap(args, name, squeeze) for squeeze in (view.WIDE, WIDER)]
        if any([run.wait() for run, _ in runs]):
            raise SystemExit(f"{name}: a run failed")
        count, worst, middle = compare(runs[0][1], runs[1][1], args.work / f"{args.prefix}{name}.jpg", 7900)
        print(f"{name}: {count} pictures, edges that differ, per cent: middle {middle}, most {worst}", flush=True)


if __name__ == "__main__":
    main()
