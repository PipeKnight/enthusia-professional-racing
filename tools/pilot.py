"""Test driver: steer the player's car along the path a computer opponent has just driven.

Runs beside the game through the PS2_DRIVE hook (patches/test-driver.patch); tools/probe.py --pilot starts it.
It reads only car positions and answers with ordinary pad input, which it also writes to inputs.txt so that the
same race can be replayed without this program. The addresses belong to the US program, SLUS_209.67; the
European one, SLES_531.25, needs --cars=0x381DA4 --stride=0x1E20 --hertz=50.
"""
import argparse
import json
import math
from pathlib import Path
import struct

CARS = 0x00377FA4  # points to the first car record, which is the player
STRIDE, PLACE, COUNT = 0x1E10, 0x20, 6  # record size; x, y, z in metres as floats; cars read
CROSS, SQUARE = 1 << 14, 1 << 15


STEP = 3.0  # metres between path points


class Pilot:
    """Follow a path of points STEP metres apart: a stored lap, or the track of an opponent that is still driving it."""

    def __init__(self, args, state=None, path=None):
        self.a = args
        self.gas = args.gas
        self.s = state or {"path": path or [], "closed": bool(path), "last": None, "at": None, "yaw": None, "slow": 0,
                           "back": 0, "travel": 0.0}
        if args.speeds and len(self.s["path"][0]) < 3:
            raise SystemExit("--speeds needs a lap with a speed at each point (tools/lap.py)")
        self.corner = [args.speeds * p[2] if args.speeds else self.corner_speed(i) for i, p in enumerate(self.s["path"])]

    def point(self, i):
        path = self.s["path"]
        return path[i % len(path)] if self.s["closed"] else path[max(0, min(len(path) - 1, i))]

    def corner_speed(self, i):
        a, b, c = self.point(i - 4), self.point(i), self.point(i + 4)
        bend = abs(math.remainder(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]), math.tau))
        reach = (math.dist(a, b) + math.dist(b, c)) / 2
        return min(self.a.top, math.sqrt(self.a.grip * reach / bend)) if bend > 0.01 and reach > 1 else self.a.top

    def extend(self, lead):
        path = self.s["path"]
        while not path or math.dist(path[-1], lead) >= STEP:
            if path:
                part = STEP / math.dist(path[-1], lead)
                path.append([path[-1][k] + part * (lead[k] - path[-1][k]) for k in (0, 1)])
            else:
                path.append(list(lead))
            self.corner.append(self.a.top)
            if len(path) > 4:
                self.corner[-5] = self.corner_speed(len(path) - 5)

    def pass_side(self, cars, yaw, at):
        """Metres to the left of the path (negative: right). Picks a side when a car comes near, keeps it until past."""
        s, a = self.s, self.a
        near = [c for c in cars[1:] if -7 < (c[0] - cars[0][0]) * math.cos(yaw) + (c[1] - cars[0][1]) * math.sin(yaw) < 25
                and math.dist(c, cars[0]) < 25]
        if near and not s.get("side"):
            b, c, d, e = self.point(at + 3), self.point(at + 5), self.point(at + 18), self.point(at + 20)
            bend = math.remainder(math.atan2(e[1] - d[1], e[0] - d[0]) - math.atan2(c[1] - b[1], c[0] - b[0]), math.tau)
            s["side"] = a.aside * math.copysign(1, bend)  # the inside of what comes next
        elif not near:
            s["side"] = 0
        now = s.get("aside", 0.0)
        s["aside"] = now + max(-0.05, min(0.05, s["side"] - now))
        return s["aside"]

    def step(self, cars):
        s, a = self.s, self.a
        me = cars[0]
        if not s["closed"]:
            self.extend(cars[a.leader])
        if s["last"] is None:
            s["last"] = me
            return CROSS, 128, 0.0, 0.0
        vx, vz = (me[0] - s["last"][0]) * a.hertz, (me[1] - s["last"][1]) * a.hertz
        s["last"] = me
        v = math.hypot(vx, vz)
        count = len(s["path"])
        if s["at"] is None:
            s["at"] = min(range(count), key=lambda i: math.dist(s["path"][i][:2], me))
        window = range(s["at"] - 3, s["at"] + 15)
        at = min(window, key=lambda i: math.dist(self.point(i)[:2], me))
        s["at"] = at if s["closed"] else max(0, min(count - 1, at))
        offset = math.dist(self.point(at)[:2], me)
        yaw = math.atan2(vz, vx) if v > 3 else s["yaw"]
        if yaw is None:
            ahead = self.point(at + 3)
            yaw = math.atan2(ahead[1] - me[1], ahead[0] - me[0])
        turn = math.remainder(yaw - s["yaw"], math.tau) if s["yaw"] is not None else 0.0
        s["yaw"] = yaw
        lead = at + max(2, round((6 + a.look * v) / STEP))
        tx, tz = self.point(lead)[:2]
        if a.aside:  # leave the path sideways to go round a car
            before, after = self.point(lead - 1), self.point(lead + 1)
            along = max(0.1, math.dist(before[:2], after[:2]))
            aside = self.pass_side(cars, yaw, at)
            tx -= aside * (after[1] - before[1]) / along
            tz += aside * (after[0] - before[0]) / along
        error = math.remainder(math.atan2(tz - me[1], tx - me[0]) - yaw, math.tau) if math.dist((tx, tz), me) > 1 else 0.0
        limit = a.top
        for i in range(50):
            if not s["closed"] and at + i >= count:
                break
            corner = self.corner[(at + i) % count] if s["closed"] else self.corner[max(0, at + i)]
            limit = min(limit, math.sqrt(corner ** 2 + 2 * a.brake * max(0, i - 2) * STEP))
        if a.traffic:  # brake for a slower car straight ahead
            if yaw is not None and s.get("others"):
                for old, new in zip(s["others"], cars[1:]):
                    dx, dz = new[0] - me[0], new[1] - me[1]
                    ahead, aside = dx * math.cos(yaw) + dz * math.sin(yaw), dz * math.cos(yaw) - dx * math.sin(yaw)
                    if 0 < ahead < 40 and abs(aside) < 2.2:
                        limit = min(limit, math.sqrt((a.hertz * math.dist(old, new)) ** 2 + 2 * a.brake * max(0, ahead - a.traffic)))
            s["others"] = cars[1:]
        if s["back"]:  # against a wall: back out with opposite lock
            s["back"] -= 1
            return a.reverse, 128 - int(110 * math.copysign(1, error)), v, offset
        s["slow"] = s["slow"] + 1 if v < 2 and s["travel"] > 20 else 0
        s["travel"] += v / a.hertz
        if s["slow"] > 150:
            s["slow"], s["back"] = 0, 100
        if a.dead:  # aim for the turning rate that leads to the target point, through the measured response of the stick
            rate = 2 * v * math.sin(error) / max(6.0, math.dist((tx, tz), me))
            most = a.grip / max(v, 5.0)
            rate = max(-most, min(most, rate + a.damp * (rate - a.hertz * turn)))
            steer = math.copysign(min(1.0, a.dead + abs(rate) / a.rate), rate)
            if a.share:  # the throttle gets the grip that the corner leaves; pressure 16 is none and 76 is full
                self.gas = 16 + round(60 * max(a.share, math.sqrt(max(0.0, 1 - (v * rate / a.grip) ** 2))))
        else:
            steer = max(-1.0, min(1.0, a.gain * error - 6.0 * turn))
        stick = max(0, min(255, int(128 + 127 * steer)))
        buttons = SQUARE if v > limit + 1.0 else CROSS if v < limit and (abs(steer) < a.lift or v < 12) else 0
        return buttons, stick, v, offset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cars", type=lambda n: int(n, 0), default=CARS, help="address of the pointer to the first car")
    parser.add_argument("--stride", type=lambda n: int(n, 0), default=STRIDE, help="size of a car record")
    parser.add_argument("--hertz", type=int, default=60, help="pictures per second of the edition")
    parser.add_argument("--leader", type=int, default=3)
    parser.add_argument("--path", type=Path, help="follow this stored lap (JSON list of x, z points) instead of an opponent")
    parser.add_argument("--grip", type=float, default=7.0, help="cornering, m/s2")
    parser.add_argument("--brake", type=float, default=6.0, help="braking, m/s2")
    parser.add_argument("--gain", type=float, default=2.0, help="steering per radian of error")
    parser.add_argument("--dead", type=float, default=0, help="share of the stick the game ignores (measured: 0.4); replaces --gain")
    parser.add_argument("--rate", type=float, default=1.2, help="with --dead: rad/s for a full stick beyond the dead part")
    parser.add_argument("--damp", type=float, default=0.4, help="with --dead: correction by the difference to the actual turning rate")
    parser.add_argument("--share", type=float, default=0, help="with --dead: ease the throttle in corners, at least this share")
    parser.add_argument("--traffic", type=float, default=0, help="keep this many metres behind a slower car straight ahead")
    parser.add_argument("--aside", type=float, default=0, help="go round a car this many metres beside the path; negative: on the outside")
    parser.add_argument("--lift", type=float, default=0.45, help="no throttle beyond this share of full lock")
    parser.add_argument("--look", type=float, default=0.33, help="seconds of travel to look ahead for steering")
    parser.add_argument("--speeds", type=float, default=0, help="share of the speeds stored with the lap, instead of --grip")
    parser.add_argument("--top", type=float, default=36, help="speed limit, m/s")
    parser.add_argument("--gas", type=int, default=255, help="throttle pressure; less than 255 is recorded with the input")
    parser.add_argument("--reverse", type=int, default=SQUARE, help="pad bits that back the car away from a wall")
    parser.add_argument("--save", type=int)
    parser.add_argument("--resume", type=Path)
    args = parser.parse_args()
    load = lambda file: json.loads(file.read_text()) if file else None
    pilot = Pilot(args, load(args.resume), load(args.path))
    commands = open(args.folder / "commands", "wb", 0)
    replies = open(args.folder / "replies", "rb")
    held = None
    with open(args.folder / "inputs.txt", "w") as inputs, open(args.folder / "pilot.txt", "w") as log, open(args.folder / "cars.txt", "w") as everyone:
        while len(header := replies.read(8)) == 8:
            frame = struct.unpack("<Q", header)[0]
            commands.write(b"R" + struct.pack("<II", args.cars, 4))
            base = struct.unpack("<I", replies.read(4))[0] + PLACE
            cars = []
            for car in range(COUNT):
                commands.write(b"R" + struct.pack("<II", base + car * args.stride, 12))
                x, _, z = struct.unpack("<3f", replies.read(12))
                cars.append((x, z))
            buttons, stick, v, offset = pilot.step(cars)
            gas = pilot.gas if buttons & CROSS else 0
            if buttons & CROSS and pilot.gas < 255:
                commands.write(b"P" + struct.pack("<BB", 14, gas))
            commands.write(b"G" + struct.pack("<HBB", buttons, stick, 0))
            if (buttons, stick, gas) != held:
                held = buttons, stick, gas
                pressures = f" {gas} {255 if buttons & SQUARE else 0}" if args.gas < 255 or args.share else ""
                inputs.write(f"{frame} {buttons} {stick}{pressures}\n")
            everyone.write(" ".join([str(frame), *(f"{x:.3f} {z:.3f}" for x, z in cars)]) + "\n")
            if frame % 60 == 0:
                gaps = [round(math.dist(cars[0], c)) for c in cars[1:]]
                log.write(f"{frame} pos {cars[0][0]:.0f},{cars[0][1]:.0f} v {v:.1f} off {offset:.1f} "
                          f"stick {stick} buttons {buttons:04x} path {pilot.s['at']}/{len(pilot.s['path'])} gaps {gaps}\n")
            if frame == args.save:
                (args.folder / "pilot.json").write_text(json.dumps(pilot.s))


if __name__ == "__main__":
    main()
