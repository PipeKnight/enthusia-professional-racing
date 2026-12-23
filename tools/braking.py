"""Test driver: brake with a given pressure from one frame on, steer by a fixed amount, and log the car's path.

Started by tools/probe.py --pilot --driver braking.py. Before --at it replays an inputs.txt, so that runs which start
from the same checkpoint are identical until the brake. Pressure 0 coasts.
"""
import argparse
from pathlib import Path
import struct

from pilot import CARS, PLACE, SQUARE

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("--inputs", type=Path, required=True)
parser.add_argument("--at", type=int, required=True)
parser.add_argument("--pressure", type=int, required=True)
parser.add_argument("--stick", type=int, default=128)
parser.add_argument("--turn-at", type=int, default=1 << 30, help="hold the stick straight until this frame")
args = parser.parse_args()
recorded = {int(f): (int(b), int(s)) for f, b, s in (line.split() for line in args.inputs.read_text().splitlines())}
commands = open(args.folder / "commands", "wb", 0)
replies = open(args.folder / "replies", "rb")
buttons, stick = 0, 128
with open(args.folder / "path.txt", "w") as path:
    while len(header := replies.read(8)) == 8:
        frame = struct.unpack("<Q", header)[0]
        commands.write(b"R" + struct.pack("<II", CARS, 4))
        commands.write(b"R" + struct.pack("<II", struct.unpack("<I", replies.read(4))[0] + PLACE, 12))
        path.write("{} {:.4f} {:.4f} {:.4f}\n".format(frame, *struct.unpack("<3f", replies.read(12))))
        pressure = 0
        if frame < args.at:
            buttons, stick = recorded.get(frame, (buttons, stick))
        else:
            pressure = args.pressure
            buttons, stick = SQUARE if pressure else 0, args.stick if frame >= args.turn_at else 128
        commands.write(b"G" + struct.pack("<HBB", buttons, stick, pressure))
