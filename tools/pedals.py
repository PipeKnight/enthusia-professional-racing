"""Test driver: hold the pedals part of the way and log the car's speed.

Started by tools/probe.py --pilot --driver pedals.py. Either --set FRAME:THROTTLE:BRAKE holds pressures from 0 to 255
from that frame on, or --gate METRES:SPEED (m/s, distance from the start) holds the speed wanted at the next gate with
partial pressure on both pedals. The stick stays centred. --dump FRAME writes guest memory to ram.bin.
"""
import argparse
import math
from pathlib import Path
import struct

from pilot import CARS, CROSS, PLACE, SQUARE

pair = lambda text: tuple(map(float, text.split(":")))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("--set", action="append", default=[], metavar="FRAME:THROTTLE:BRAKE")
parser.add_argument("--gate", action="append", default=[], type=pair, metavar="METRES:SPEED")
parser.add_argument("--dump", type=int)
args = parser.parse_args()
schedule = sorted(tuple(map(int, entry.split(":"))) for entry in args.set)
gates = sorted(args.gate)
commands = open(args.folder / "commands", "wb", 0)
replies = open(args.folder / "replies", "rb")
start = last = None


def read(address, size):
    commands.write(b"R" + struct.pack("<II", address, size))
    return replies.read(size)


held = None
with open(args.folder / "path.txt", "w") as path, open(args.folder / "inputs.txt", "w") as inputs:
    while len(header := replies.read(8)) == 8:
        frame = struct.unpack("<Q", header)[0]
        place = struct.unpack("<3f", read(struct.unpack("<I", read(CARS, 4))[0] + PLACE, 12))
        speed = math.dist(place, last) * 60 if last else 0.0
        start, last = start or place, place
        gone = math.dist(place, start)
        throttle, brake = next(((t, b) for f, t, b in reversed(schedule) if frame >= f), (0, 0))
        if gates:
            error = next((v for d, v in gates if gone < d), 0.0) - speed
            throttle = round(max(0, min(255, 40 + 60 * error))) if error > -0.6 else 0
            brake = round(max(1, min(255, -40 * error))) if error < -0.6 else 0
        path.write(f"{frame} {throttle} {brake} {speed:.3f} {gone:.2f}\n")
        if frame == args.dump:
            (args.folder / "ram.bin").write_bytes(read(0, 32 << 20))
        if throttle:
            commands.write(b"P" + struct.pack("<BB", 14, throttle))
        buttons = (CROSS if throttle else 0) | (SQUARE if brake else 0)
        if (throttle, brake) != held:
            held = throttle, brake
            inputs.write(f"{frame} {buttons} 128 {throttle} {brake}\n")
        commands.write(b"G" + struct.pack("<HBB", buttons, 128, brake))
