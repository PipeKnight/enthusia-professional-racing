"""Test driver: steer the player's car along the path a computer opponent has just driven.

Runs beside the game through the PS2_DRIVE hook (patches/test-driver.patch); tools/probe.py --pilot starts it.
It reads only car positions and answers with ordinary pad input, which it also writes to inputs.txt so that the
same race can be replayed without this program. Addresses belong to the US program, SLUS_209.67.
"""
import argparse
import json
import math
from pathlib import Path
import struct

CARS, STRIDE, COUNT = 0x016EB3A0, 0x1E10, 6  # chassis x, y, z as floats, player first, metres
CROSS, SQUARE = 1 << 14, 1 << 15


class Pilot:
    def __init__(self, state=None, top=99.0):
        self.top = top
        self.s = state or {"trail": [], "speed": [], "last": None, "at": 0, "yaw": None,
                           "slow": 0, "back": 0}

    def step(self, frame, cars, leader, pace):
        s = self.s
        me, lead = cars[0], cars[leader]
        if s["last"] is None:
            s["last"] = [me, lead]
            return CROSS, 128, 0.0, 0.0
        (px, pz), (qx, qz) = s["last"]
        s["last"] = [me, lead]
        vx, vz = (me[0] - px) * 60, (me[1] - pz) * 60
        v = math.hypot(vx, vz)
        lead_speed = math.hypot(lead[0] - qx, lead[1] - qz) * 60
        if not s["trail"] or math.dist(s["trail"][-1], lead) > 1.0:
            s["trail"].append(lead)
            s["speed"].append(lead_speed)
        trail, speed = s["trail"], s["speed"]
        window = range(max(0, s["at"] - 5), min(len(trail), s["at"] + 60))
        s["at"] = at = min(window, key=lambda i: math.dist(trail[i], me))
        offset = math.dist(trail[at], me)
        yaw = math.atan2(vz, vx) if v > 3 else (s["yaw"] or 0.0)
        turn = math.remainder(yaw - s["yaw"], math.tau) if s["yaw"] is not None else 0.0
        s["yaw"] = yaw
        ahead = at
        look = 7 + 0.38 * v
        while ahead < len(trail) - 1 and math.dist(trail[ahead], me) < look:
            ahead += 1
        dx, dz = trail[ahead][0] - me[0], trail[ahead][1] - me[1]
        error = math.remainder(math.atan2(dz, dx) - yaw, math.tau) if math.hypot(dx, dz) > 1 else 0.0
        # Slow for the slowest point within braking distance, assuming about 9 m/s2.
        limit, gone = 99.0, 0.0
        for i in range(at, len(trail) - 1):
            limit = min(limit, math.sqrt((pace * speed[i]) ** 2 + 2 * 9 * max(0.0, gone - 4)))
            gone += math.dist(trail[i], trail[i + 1])
            if gone > 160:
                break
        if s["back"]:  # against a wall: reverse out with opposite lock
            s["back"] -= 1
            return SQUARE, 128 - int(110 * math.copysign(1, error)), v, offset
        s["slow"] = s["slow"] + 1 if v < 2 and at > 5 else 0
        if s["slow"] > 150:
            s["slow"], s["back"] = 0, 100
        # Turn rate damping; no throttle while steering hard, because the powerful rear-drive cars spin.
        steer = max(-1.0, min(1.0, 1.7 * error - 6.0 * turn))
        stick = max(0, min(255, int(128 + 127 * steer)))
        limit = min(limit, self.top)
        buttons = SQUARE if v > limit + 1.5 else CROSS if v < limit and (abs(steer) < 0.45 or v < 12) else 0
        return buttons, stick, v, offset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--leader", type=int, default=3)
    parser.add_argument("--pace", type=float, default=0.8)
    parser.add_argument("--top", type=float, default=36, help="speed limit, m/s")
    parser.add_argument("--save", type=int)
    parser.add_argument("--resume", type=Path)
    args = parser.parse_args()
    pilot = Pilot(json.loads(args.resume.read_text()) if args.resume else None, args.top)
    commands = open(args.folder / "commands", "wb", 0)
    replies = open(args.folder / "replies", "rb")
    held = None
    with open(args.folder / "inputs.txt", "w") as inputs, open(args.folder / "pilot.txt", "w") as log:
        while len(header := replies.read(8)) == 8:
            frame = struct.unpack("<Q", header)[0]
            cars = []
            for car in range(COUNT):
                commands.write(b"R" + struct.pack("<II", CARS + car * STRIDE, 12))
                x, _, z = struct.unpack("<3f", replies.read(12))
                cars.append((x, z))
            buttons, stick, v, offset = pilot.step(frame, cars, args.leader, args.pace)
            commands.write(b"G" + struct.pack("<HBB", buttons, stick, 0))
            if (buttons, stick) != held:
                held = buttons, stick
                inputs.write(f"{frame} {buttons} {stick}\n")
            if frame % 60 == 0:
                gaps = [round(math.dist(cars[0], c)) for c in cars[1:]]
                log.write(f"{frame} pos {cars[0][0]:.0f},{cars[0][1]:.0f} v {v:.1f} off {offset:.1f} "
                          f"stick {stick} buttons {buttons:04x} trail {pilot.s['at']}/{len(pilot.s['trail'])} gaps {gaps}\n")
            if frame == args.save:
                (args.folder / "pilot.json").write_text(json.dumps(pilot.s))


if __name__ == "__main__":
    main()
