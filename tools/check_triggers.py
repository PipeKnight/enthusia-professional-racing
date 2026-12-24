"""Press the triggers of a virtual controller in the running game and list the throttle and brake the game stores.

The controller goes through the same window code as a real one and through the PS2 pad protocol. Needs a checkpoint in
which a car can be driven. The game keeps throttle and brake as 0 to 31 in the word at 0x00376F08 (SLUS_209.67).
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

import controls

ROOT = Path(__file__).resolve().parents[1]
HOLD = 30
AXES = {"R": "righttrigger", "L": "lefttrigger"}
FULL, HALF, LIGHT = 32767, 16384, 4096
STEPS = [("released", []), ("right trigger just pressed", [("R", 2100)]), ("right light", [("R", LIGHT)]),
         ("right half", [("R", HALF)]), ("right three quarters", [("R", 24576)]), ("right full", [("R", FULL)]),
         ("released again", []), ("left trigger just pressed", [("L", 2100)]), ("left light", [("L", LIGHT)]),
         ("left half", [("L", HALF)]), ("left three quarters", [("L", 24576)]), ("left full", [("L", FULL)]),
         ("right full, left half", [("R", FULL), ("L", HALF)]), ("right half, R1", [("R", HALF), ("rightshoulder", 0)]),
         ("right half, A button", [("R", HALF), ("a", 0)]), ("A button", [("a", 0)]), ("X button", [("x", 0)]),
         ("released at the end", [])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--start", type=int, required=True, help="frame of the checkpoint")
    parser.add_argument("--name", default="triggers")
    args = parser.parse_args()
    first = args.start + 12
    script = [f"{args.start + 2} plug 0"]
    for i, (_, held) in enumerate(STEPS):
        for control, value in held:
            what = f"axis 0 {AXES[control]} {value}" if control in AXES else f"button 0 {control}"
            script.append(f"{first + i * HOLD} {what} {HOLD}")
    pad = ROOT / f"local/{args.name}.pad"
    pad.write_text("\n".join(script) + "\n")
    table = {}
    for title, env in (("classic", controls.environment("classic")), ("racing, no range", {"PS2_PAD_PROFILE": "racing-triggers"}),
                       ("racing", controls.environment("racing-triggers"))):
        name = f"{args.name}-{title.replace(', ', '-').replace(' ', '-')}"
        command = [sys.executable, "-B", ROOT / "tools/probe.py", args.disc, name, "--resume", args.checkpoint, "--every", "100000",
                   "--frames", str(first + len(STEPS) * HOLD), "--timeout", "900"]
        for key, value in {**env, "PS2_PAD_SCRIPT": pad, "PS2_PAD_LOG": "1", "PS2_WATCH": "376F08,8"}.items():
            command += ["--env", f"{key}={value}"]
        subprocess.run([*map(str, command), "--window"], check=True)
        stored = {}
        for frame, value in re.findall(r"\[watch\] frame (\d+): write 00376F08 = ([0-9A-F]+)",
                                       (ROOT / "local/probes" / name / "boot.log").read_text(errors="replace")):
            stored[int(frame)] = int(value, 16)  # the last write of a frame counts
        for i, (label, _) in enumerate(STEPS):
            frames = [f for f in stored if first + i * HOLD + 10 <= f < first + (i + 1) * HOLD - 4]
            seen = {(stored[f] >> 8 & 31, stored[f] >> 16 & 31) for f in frames}
            table.setdefault(label, []).append(" or ".join(f"{t}/{b}" for t, b in sorted(seen)) or "nothing")
    print(f"{'throttle/brake, 0 to 31':28}{'classic':>18}{'racing, no range':>18}{'racing':>18}")
    for label, values in table.items():
        print(f"{label:28}" + "".join(f"{v:>18}" for v in values))


if __name__ == "__main__":
    main()
