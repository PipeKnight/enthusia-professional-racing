"""Test driver: play a recorded input file, including pedal pressures, without reading anything from the game.

Started by tools/probe.py --inputs for files with five columns: frame, buttons, stick, throttle and brake pressure.
From the frame of the last line on, the menu presses drive the pad again.
"""
import argparse
from pathlib import Path
import struct

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("--inputs", type=Path, required=True)
args = parser.parse_args()
recorded = {row[0]: row[1:] for row in (tuple(map(int, line.split())) for line in args.inputs.read_text().splitlines())}
last = max(recorded)
commands = open(args.folder / "commands", "wb", 0)
replies = open(args.folder / "replies", "rb")
state = None
while len(header := replies.read(8)) == 8:
    frame = struct.unpack("<Q", header)[0]
    state = recorded.get(frame, state)
    if state is None or frame >= last:  # the menu presses drive the pad
        commands.write(b"N")
        continue
    buttons, stick, throttle, brake = state
    for bit, pressure in ((14, throttle), (15, brake)):
        if pressure:
            commands.write(b"P" + struct.pack("<BB", bit, pressure))
    commands.write(b"G" + struct.pack("<HBB", buttons, stick, 0))
