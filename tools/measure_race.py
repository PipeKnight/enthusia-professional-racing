"""Time two full fields of six cars, Rev City from before the start and Speediapolis Ring just after it, unpaced and without pictures.

    python3 -B tools/measure_race.py DISC.iso [--gs vulkan] [--cpus 12-19 --cpus 12-15 --cpus 12-13] [--build local/build-avx2]

Resumes local checkpoints and replays recorded pad input. Runs before the first timed one of a scene are not counted; they are
repeated until every vector program is compiled. After that a run that had to compile one stops the script. "mean" is the runtime's own PS2_TIME figure. The percentiles come from one extra
run in which this script takes the time at every video frame; that costs a little and is only comparable with itself.
60 frames a second need 16.7 ms. No window, scaling or sound device is involved, so a real game has more to do.
--card times the work of the graphics card instead: the sum of all its steps for a picture, shown in a 1920x1080 window of a virtual
screen (needs Xvfb). The runner waits for the card after every step list then, so such a run says nothing about the processor. A virtual screen takes about 0.2 s for every picture of that size, so give a --state and few --frames.
Nothing here is evidence unless the cores and the graphics card are otherwise idle; the load average is printed for that reason.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import time

from disc import program_in, video_mode

ROOT = Path(__file__).resolve().parents[1]
# checkpoint, first frame timed, presses before the recorded input, recorded input
SCENES = {"Rev City, start": ("grid1", 7900, ["7520:cross:6", "7800:cross:599"], "rev-city-race.inputs"),
          "Speediapolis Ring": ("course4", 8460, [], "speediapolis-ring.inputs")}


def cores_free(cpus):
    """Whether a program can really be pinned to all of CPUS; a control group may exclude some."""
    low, _, high = cpus.partition("-")
    wanted = set(range(int(low), int(high or low) + 1))
    try:
        os.sched_setaffinity(0, wanted)
        return os.sched_getaffinity(0) == wanted
    except OSError:
        return False
    finally:
        os.sched_setaffinity(0, range(os.cpu_count()))


def thread_times(pid):
    """Processor milliseconds that each thread has used so far."""
    used = {}
    for task in Path(f"/proc/{pid}/task").iterdir():
        try:
            used[task.name] = ((task / "comm").read_text().strip(), int((task / "schedstat").read_text().split()[0]) / 1e6)
        except OSError:
            pass  # ended meanwhile
    return used


def card(args, scene, cpus):
    """Milliseconds that the graphics card worked on each picture, and on the last step alone, which puts it into the window."""
    first = args.state[0] + 10 if args.state else SCENES[scene][1]
    with tempfile.TemporaryDirectory(dir=args.temp) as folder:
        profile = Path(folder) / "profile.txt"
        read, write = os.pipe()
        screen = subprocess.Popen(["Xvfb", "-displayfd", str(write), "-screen", "0", "1920x1080x24", "-nolisten", "tcp"], pass_fds=[write],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(write)
        try:
            with os.fdopen(read) as number:
                display = f":{number.readline().strip()}"
            env = dict(DISPLAY=display, SDL_VIDEODRIVER="x11", PS2_WINDOW_SIZE="1920x1080", PS2_GPU_PROFILE=f"{first},{first + args.frames},{profile}")
            compiled = run(args, scene, cpus, window=env)[1]
        finally:
            screen.terminate()
            screen.wait()
        whole, shown = {}, {}
        for line in profile.read_text().splitlines():
            frame, _, step, ns = line.split()[:4]
            whole[frame] = whole.get(frame, 0) + int(ns) / 1e6
            if step == "present":
                shown[frame] = int(ns) / 1e6
    if not shown:
        raise SystemExit(f"{scene}: the card reported no times")
    return sorted(whole.values()), sorted(shown.values()), compiled


def run(args, scene, cpus, stamps=False, warm=False, window=None):
    state, first, presses, recorded = SCENES[scene]
    state = args.probes / state / "checkpoint.state"
    if args.state:
        begins, state = args.state
        first = begins + 10 if window else max(first, begins + 60)
    last = first + args.frames
    game = ROOT / "local/game"
    program = program_in(game)
    with tempfile.TemporaryDirectory(dir=args.temp) as folder:
        folder = Path(folder)
        command = [args.build / "ps2run", program, "--disc", args.disc, video_mode(program), "--game-dir", folder, "--quick-dir", folder,
                   "--no-record", "--load-state", state, "--frames", last + 5, "--misses", folder / "misses.txt"]
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(args.vu), PS2_VU_CXX=shutil.which("clang++"), PS2_NO_LOG_COPY="1", PS2_FIELD_LINES="1", PS2_FIELD_MOTION="1",
                   PS2_NO_SDL_PICTURE="1",  # without a screen SDL would draw every picture again on the processor
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if warm:  # wait for every vector program instead of going on without it
            env["PS2_VU_LIVE_DRAIN"] = "1"
        if args.scale:
            env.update(PS2_SCALE=args.scale, PS2_AUTO_SCALE="0")
        if window:
            del env["PS2_NO_SDL_PICTURE"]
            env.update(window)
            command.append("--window")
        if args.low_spec:  # what the low-spec setting of tools/desktop.py does
            env.update(PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
        env.update({"PS2_GS": "cpu"} if args.gs == "cpu" else {"PS2_GPU_BACKEND": "vulkan"})
        rows = [tuple(map(int, line.split())) for line in (ROOT / "tests" / recorded).read_text().splitlines()]
        rows = [row for row in rows if row[0] <= last + 5]
        for press in presses:
            command += ["--press", press]
        for (frame, buttons, stick), end in zip(rows, [row[0] for row in rows[1:]] + [last + 6]):
            command += ["--axis", f"{frame}:lx:{stick}:{end - frame}"]
            for bit, name in ((14, "cross"), (15, "square")):
                if buttons >> bit & 1:
                    command += ["--press", f"{frame}:{name}:{end - frame}"]
        if stamps:
            os.mkfifo(folder / "commands")
            os.mkfifo(folder / "replies")
            env["PS2_DRIVE"] = f"{folder / 'commands'},{folder / 'replies'}"
        elif not window:
            env["PS2_TIME"] = f"{first},{args.frames}"
        log = folder / "log.txt"
        with log.open("wb") as out:
            runner = subprocess.Popen([*map(str, [*(["taskset", "-c", cpus] if cpus else []), *command])], cwd=game, env=env, stdout=out, stderr=subprocess.STDOUT)
            times, used = {}, {}
            if stamps:
                with open(folder / "commands", "wb", 0) as commands, open(folder / "replies", "rb") as replies:
                    while len(header := replies.read(8)) == 8:
                        frame = struct.unpack("<Q", header)[0]
                        times[frame] = time.perf_counter()
                        if frame in (first, last):
                            used[frame] = thread_times(runner.pid)
                        commands.write(b"N")
            try:
                runner.wait(args.limit)
            except subprocess.TimeoutExpired:
                runner.kill()
                raise SystemExit(f"{scene}: a run took more than {args.limit} s; the lines above are complete") from None
        text = log.read_text(errors="replace")
    if stamps:
        steps = sorted((times[f + 1] - times[f]) * 1000 for f in range(first, last) if f in times and f + 1 in times)
        if len(steps) != args.frames:
            raise SystemExit(f"{scene}: frames are missing\n{text[-800:]}")
        result = [steps[int(len(steps) * share)] for share in (0.5, 0.95, 0.99)] + [steps[-1]]
        spent = [(name, (ms - used[first].get(task, (name, 0.0))[1]) / args.frames) for task, (name, ms) in used[last].items()]
        busy = ", ".join(f"{name} {ms:.1f}" for name, ms in sorted(spent, key=lambda t: -t[1])[:5])
        budget = 1000 / (50 if video_mode(program) == "--pal" else 60)
        result += [busy, sum(steps) / len(steps), sum(ms > budget for ms in steps)]
    elif window:
        result = None
    else:
        took = re.search(r"\[time\] frames .*?: ([\d.]+) ms", text)
        if not took:
            raise SystemExit(f"{scene}: no time line\n{text[-800:]}")
        result = float(took[1])
    return result, "new vector programs compiled" in text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("disc", type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--gs", choices=("cpu", "vulkan"), default="vulkan")
    parser.add_argument("--cpus", action="append", help="cores for taskset; may be given more than once")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--limit", type=int, default=120, help="seconds before a run is stopped")
    parser.add_argument("--probes", type=Path, default=ROOT / "local/probes", help="folder of the checkpoints")
    parser.add_argument("--temp", type=Path, default=ROOT / "local", help="folder for each run's own files")
    parser.add_argument("--scale", help="internal resolution, such as 1 or 2")
    parser.add_argument("--low-spec", action="store_true", help="fewer threads, as in the low-spec setting")
    parser.add_argument("--scene", choices=list(SCENES), action="append", help="only this scene")
    parser.add_argument("--quick", action="store_true", help="one run for each result, printed at once, without a warm-up")
    parser.add_argument("--state", type=lambda s: (int(s.split(":", 1)[0]), Path(s.split(":", 1)[1]).resolve(strict=True)), metavar="FRAME:FILE",
                        help="with one --scene: go on from this state, saved at FRAME on the same drive; the timed part begins 60 frames later at the earliest (--card: 10)")
    parser.add_argument("--card", action="store_true", help="with --quick: time the graphics card's own work")
    parser.add_argument("--build", type=lambda p: Path(p).resolve(strict=True), default=ROOT / "local/build",
                        help="folder of the runner; a vu folder in it is used for the vector programs")
    args = parser.parse_args()
    if args.state and len(args.scene or SCENES) != 1:
        parser.error("--state needs one --scene")
    args.vu = args.build / "vu"
    if not args.vu.is_dir():
        args.vu = ROOT / ("local/vu" if args.build.name == "build" else f"local/vu-{args.build.name}")
        args.vu.mkdir(exist_ok=True)
    cores = args.cpus or ["12-19", "12-15", "12-13"]
    began = time.monotonic()
    if args.quick:
        what = f"{args.build.name}, {args.gs}, {args.scale or 'automatic'}x{', low-spec' if args.low_spec else ''}"
        for scene in args.scene or SCENES:
            for cpus in cores:
                free = cores_free(cpus)
                if args.card:
                    times, shown, compiled = card(args, scene, cpus if free else None)
                    print(f"{what} | {scene} | card's own ms per picture, window 1920x1080: middle {times[len(times) // 2]:.2f}, slowest 5 % {times[len(times) * 95 // 100]:.2f}, "
                          f"longest {times[-1]:.2f}, of these for showing it {shown[len(shown) // 2]:.2f} | {len(times)} pictures | load {os.getloadavg()[0]:.1f}"
                          f"{' | COMPILED' if compiled else ''}", flush=True)
                    continue
                (half, most, worst, longest, busy, mean, over), compiled = run(args, scene, cpus if free else None, stamps=True)
                cpus += "" if free else " WRONG CORES: not available, not pinned"
                print(f"{what} | {scene} | cores {cpus} | pictures per second: mean {1000 / mean:.1f}, middle {1000 / half:.1f}, slowest 5 % {1000 / most:.1f}, slowest 1 % {1000 / worst:.1f} | "
                      f"longest {longest:.1f} ms, over the budget {over} of {args.frames} | processor ms: {busy} | load {os.getloadavg()[0]:.1f}{' | COMPILED' if compiled else ''}", flush=True)
        return
    print(f"{args.build.name}, {args.gs}, {args.frames} frames per run, load average before {os.getloadavg()[0]:.1f}", flush=True)
    for scene in SCENES:
        for _ in range(4):
            if not run(args, scene, cores[0], warm=True)[1]:
                break
        else:
            raise SystemExit(f"{scene}: vector programs are still being compiled after four warm-up runs")
        for cpus in cores:
            means = [run(args, scene, cpus) for _ in range(args.repeat)]
            frames = run(args, scene, cpus, stamps=True)
            if any(compiled for _, compiled in [*means, frames]):
                raise SystemExit(f"{scene}: a vector program was compiled during a timed run; run the script again")
            print(f"{scene}, cores {cpus}: mean {' '.join(f'{ms:.2f}' for ms, _ in means)} ms per frame | "
                  "50 % {:.1f}, 95 % {:.1f}, 99 % {:.1f}, longest {:.1f} ms | processor ms per frame: {}".format(*frames[0]), flush=True)
    print(f"{time.monotonic() - began:.0f} s in all, load average after {os.getloadavg()[0]:.1f}")


if __name__ == "__main__":
    main()
