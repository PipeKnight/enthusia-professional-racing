"""Driver for tools/probe.py --pilot --driver sticks.py: sweep the left stick and list the steering the game stores.

The game keeps steering as a signed byte, -127 to 127, at 0x00376F08 (SLUS_209.67). Pass a checkpoint in which the car can be
driven. Writes sticks.txt: raw stick, steering stored after it has settled.
"""
import argparse
from pathlib import Path
import struct

STEER = 0x00376F08
SETTLE = 40


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--step", type=int, default=8)
    args = parser.parse_args()
    values = sorted({*range(0, 256, args.step), 127, 128, 129, 255})
    commands = open(args.folder / "commands", "wb", 0)
    replies = open(args.folder / "replies", "rb")
    first = None
    with open(args.folder / "sticks.txt", "w") as table:
        while len(header := replies.read(8)) == 8:
            frame = struct.unpack("<Q", header)[0]
            first = frame if first is None else first
            index, phase = divmod(frame - first, SETTLE)
            commands.write(b"R" + struct.pack("<II", STEER, 4))
            stored = struct.unpack("<b", replies.read(4)[:1])[0]
            stick = values[index] if index < len(values) else 128
            if index < len(values) and phase == SETTLE - 1:
                table.write(f"{stick} {stored}\n")
                table.flush()
            commands.write(b"G" + struct.pack("<HBB", 0, stick, 0))


if __name__ == "__main__":
    main()
