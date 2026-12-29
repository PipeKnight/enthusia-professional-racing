"""Run the local build without a window, player card or real-time pacing, and save hashed captures."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from disc import program_in, video_mode
import view

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("name", help="output folder under local/probes")
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--every", type=int, default=60)
    parser.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON:DURATION")
    parser.add_argument("--route", type=Path, help="file with one press per line; # starts a comment")
    parser.add_argument("--gs", choices=("cpu", "vulkan"), default="cpu")
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--save", type=int, help="write checkpoint.state at this frame")
    parser.add_argument("--card", type=Path, help="memory card to copy and use")
    parser.add_argument("--reference", type=Path, help="expected SHA256SUMS")
    parser.add_argument("--timeout", type=int, default=3000)
    parser.add_argument("--pilot", action="store_true", help="let tools/pilot.py drive (continues with a checkpoint)")
    parser.add_argument("--driver", default="pilot.py", help="program in tools/ to start for --pilot")
    parser.add_argument("--pilot-arg", action="append", default=[], help="option for tools/pilot.py, as --name=value")
    parser.add_argument("--sound", action="store_true", help="save the sound chip output as chip.wav")
    parser.add_argument("--inputs", type=Path, help="replay inputs.txt from a --pilot run as plain pad input")
    parser.add_argument("--env", action="append", default=[], metavar="PS2_NAME=VALUE")
    parser.add_argument("--build", default="build", help="folder of the runner under --work, such as build-avx2")
    parser.add_argument("--squeeze", type=float, help="width of the 3D view, see tools/view.py: 0.75 is what --widescreen of the program sets")
    parser.add_argument("--sixty", type=Path, help="data patches that switch the European edition to 60 Hz; the runner then follows the mode the game sets")
    parser.add_argument("--window", action="store_true", help="go through the window code, which reads controllers")
    parser.add_argument("--wheel", type=Path, help="wheel calibration (wheel.ini) for the wheel layout, with --window")
    args = parser.parse_args()
    work = args.work.resolve()
    out = work / "probes" / args.name
    out.mkdir(parents=True)
    if args.wheel:
        shutil.copyfile(args.wheel, out / "wheel.ini")  # where the window code looks, beside its keys.ini
    game = work / "game"
    program = program_in(game)
    presses = list(args.press)
    if args.route:
        presses += [line.split("#")[0].strip() for line in args.route.read_text().splitlines()
                    if line.split("#")[0].strip()]
    command = [work / args.build / "ps2run", program, "--disc", args.disc.resolve(strict=True), *(["--patches", args.sixty.resolve()] if args.sixty else [video_mode(program)]),
               "--game-dir", out, "--quick-dir", out, "--no-record", "--rtc", "17000", "--frames", str(args.frames),
               "--frame-every", str(args.every), "--frames-dir", out, "--misses", out / "misses.txt"]
    for press in presses:
        command += ["--press", press]
    if args.inputs:
        rows = [tuple(map(int, line.split())) for line in args.inputs.read_text().splitlines()]
        if len(rows[0]) == 5:  # with pedal pressures, which --press cannot give
            args.pilot, args.driver, args.pilot_arg, rows = True, "replay.py", [f"--inputs={args.inputs.resolve()}"], []
        for (frame, buttons, stick), (end, _, _) in zip(rows, [*rows[1:], (args.frames + 1, 0, 0)]):
            command += ["--axis", f"{frame}:lx:{stick}:{end - frame}"]
            for bit, name in ((14, "cross"), (15, "square")):
                if buttons >> bit & 1:
                    command += ["--press", f"{frame}:{name}:{end - frame}"]
    if args.squeeze:
        (out / "view.txt").write_text(view.values(program, args.squeeze))
        command += ["--patches", out / "view.txt", *(["--widescreen"] if args.squeeze != view.ORIGINAL else [])]
    if args.resume:
        command += ["--load-state", args.resume.resolve(strict=True)]
    if args.save:
        command += ["--save-state", str(args.save) + ":" + str(out / "checkpoint.state")]
    if args.card:
        shutil.copyfile(args.card, out / "card.ps2")
        command += ["--memcard", out / "card.ps2"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    # One folder per kind of runner, since each deletes the programs of the others, and none that tools/measure_race.py uses.
    vu = work / ("vu-tests" if args.build == "build" else f"vu-tests-{args.build}")
    vu.mkdir(exist_ok=True)
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(vu), PS2_VU_CXX=shutil.which("clang++"), PS2_VU_LIVE_DRAIN="1",
               PS2_VU_LIVE_JOBS="2", PS2_NO_LOG_COPY="1", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    if args.gs == "cpu":
        env["PS2_GS"] = "cpu"
    else:
        env["PS2_GPU_BACKEND"] = "vulkan"
    env.update(item.split("=", 1) for item in args.env)
    if args.sound:
        env["PS2_DUMP_AUDIO"] = str(out / "chip.wav")
    pilot = None
    if args.pilot:
        os.mkfifo(out / "commands")
        os.mkfifo(out / "replies")
        env["PS2_DRIVE"] = f"{out / 'commands'},{out / 'replies'}"
        driver = [sys.executable, "-B", ROOT / "tools" / args.driver, out, *args.pilot_arg]
        if args.save and args.driver == "pilot.py":
            driver += ["--save", str(args.save)]
        if args.driver == "pilot.py" and args.resume and args.resume.with_name("pilot.json").exists():
            driver += ["--resume", args.resume.with_name("pilot.json")]
        pilot = subprocess.Popen([*map(str, driver)])
    with (out / "boot.log").open("wb") as log:
        runner = subprocess.Popen([*map(str, command), *(["--window"] if args.window else [])], cwd=game, env=env, stdout=log,
                                  stderr=subprocess.STDOUT)
        code = "timeout"
        # Count seconds in which this script itself ran: the shared server freezes whole job groups for minutes.
        for _ in range(args.timeout):
            try:
                code = runner.wait(1)
                break
            except subprocess.TimeoutExpired:
                pass
        else:
            runner.kill()
            runner.wait()
    if pilot:
        try:
            pilot.wait(10)
        except subprocess.TimeoutExpired:
            pilot.kill()
    text = (out / "boot.log").read_text(errors="replace")
    stop = re.search(r"\[ee\] stopped after .*", text)
    print("exit", code, "|", stop[0] if stop else "no stop report: " + text[-600:])
    misses = out / "misses.txt"
    print("dispatch misses:", len(misses.read_text().split()) if misses.exists() else 0)
    sums = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob("*.ppm"))}
    (out / "SHA256SUMS").write_text("".join(f"{h}  {n}\n" for n, h in sums.items()))
    print(f"{len(sums)} captures, {len(set(sums.values()))} distinct")
    if args.reference:
        expected = dict(reversed(line.split()) for line in args.reference.read_text().splitlines())
        bad = [n for n in sorted(expected.keys() | sums.keys()) if expected.get(n) != sums.get(n)]
        if bad:
            raise SystemExit(f"{len(bad)} captures differ from the reference, first {bad[0]}")
        print("All captures match the reference")
    if code or not stop or "frame limit reached" not in stop[0]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
