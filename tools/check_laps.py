"""Replay the recorded laps from power-on with pad input alone, no memory card, and compare the captures.

Software renderer, drawn only around the captures. The view values are written as the
program does it without --widescreen. Without --only it runs all five courses, one after the other.
"""
import argparse
from pathlib import Path
import subprocess
import sys

import view

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"
# presses of Right in the course menu, last frame
LAPS = {"marco-strada": (1, 15150), "tsukuba": (2, 14400), "speediapolis-ring": (3, 14400), "mystic-caveway": (4, 17250),
        "mirage-crossing": (5, 22800)}


def lines(name):
    return [text for line in (TESTS / name).read_text().splitlines() if (text := line.split("#")[0].strip())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("--only", choices=LAPS, action="append")
    parser.add_argument("--work", type=Path, default=ROOT / "local", help="folder with the runner, its game folder and the output")
    parser.add_argument("--build", default="build", help="folder of the runner under --work")
    parser.add_argument("--prefix", default="replay-", help="start of the output folder names under local/probes")
    parser.add_argument("--gs", choices=("cpu", "vulkan"), default="cpu", help="vulkan: other pictures than the references, to compare two runs")
    parser.add_argument("--env", action="append", default=[], metavar="PS2_NAME=VALUE", help="PS2_THREADS=1: with the drawing thread a player has")
    args = parser.parse_args()
    menus = [line for line in lines("rev-city-menus.route") if int(line.split(":")[0]) <= 3700]
    failed = []
    for name in args.only or LAPS:
        rights, frames = LAPS[name]
        presses = menus + lines("courses.route") + [f"{4916 + 18 * i}:right:5" for i in range(1, rights)]
        command = [sys.executable, "-B", ROOT / "tools/probe.py", args.disc, args.prefix + name, "--work", args.work, "--build", args.build, "--frames", frames, "--every", 150,
                   "--env", "PS2_TEST_DRAW_EVERY=150", "--inputs", TESTS / f"{name}.inputs", "--squeeze", view.ORIGINAL]
        command += ["--gs", args.gs]
        for item in args.env:
            command += ["--env", item]
        for press in presses:
            command += ["--press", press]
        reference = TESTS / f"{name}.sha256"
        if reference.is_file():
            command += ["--reference", reference]
        print(name, flush=True)
        if subprocess.run([*map(str, command)]).returncode:
            failed.append(name)
    sys.exit("Failed: " + ", ".join(failed) if failed else 0)


if __name__ == "__main__":
    main()
