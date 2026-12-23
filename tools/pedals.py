"""Test driver: hold the pedals part of the way, on a schedule, and log the car's speed.

Started by tools/probe.py --pilot --driver pedals.py. Each --set FRAME:THROTTLE:BRAKE holds from that frame on, with
pressures from 0 to 255; the stick stays centred.
"""
import argparse
import math
from pathlib import Path
import struct

from pilot import CARS, CROSS, PLACE, SQUARE

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("--set", action="append", required=True, metavar="FRAME:THROTTLE:BRAKE")
args = parser.parse_args()
schedule = sorted(tuple(map(int, entry.split(":"))) for entry in args.set)
commands = open(args.folder / "commands", "wb", 0)
replies = open(args.folder / "replies", "rb")
last = None
with open(args.folder / "path.txt", "w") as path:
    while len(header := replies.read(8)) == 8:
        frame = struct.unpack("<Q", header)[0]
        commands.write(b"R" + struct.pack("<II", CARS, 4))
        base = struct.unpack("<I", replies.read(4))[0]
        commands.write(b"R" + struct.pack("<II", base + PLACE, 12))
        place = struct.unpack("<3f", replies.read(12))
        speed = math.dist(place, last) * 60 if last else 0.0
        last = place
        throttle, brake = next(((t, b) for f, t, b in reversed(schedule) if frame >= f), (0, 0))
        path.write(f"{frame} {throttle} {brake} {speed:.3f} {place[0]:.3f} {place[2]:.3f}\n")
        if throttle:
            commands.write(b"P" + struct.pack("<BB", 14, throttle))
        commands.write(b"G" + struct.pack("<HBB", (CROSS if throttle else 0) | (SQUARE if brake else 0), 128, brake))
