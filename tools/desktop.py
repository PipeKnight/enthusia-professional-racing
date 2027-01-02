"""Build Enthusia Professional Racing from the player's own disc image and play it: window, controllers, memory card.

The first start (or --prepare) translates and compiles the game, then plays the start of a race unseen so that every vector program is
compiled before the player needs it. Later starts verify the files and go straight to the game."""
import argparse
import contextlib
from contextlib import contextmanager
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))  # an isolated Python does not add it
import backend
import controls
from build import EXE, ROOT
import disc as discs
import failure
import linux_tools
import rate
from scratch import scratch
import start_settings
import tidy
import together
import vectors
import view

TITLE = "Enthusia Professional Racing"
DATA = "ENTHUSIA_DATA"
CARD = "Enthusia.ps2"
LIB = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
# From power-on without a card into races in Rev City, on Marco Strada (rain at night) and on Mystic Caveway (dirt). Together they
# need nearly all vector programs of the six courses. The first route saves the menu at SPLIT; the others go on from there.
ROUTES = {"prepare": 8700, "prepare-marco-strada": 9700, "prepare-mystic-caveway": 8700}
SPLIT = 3690
EUROPE = "prepare-europe"  # takes the place of the first route: this edition asks for a language first
# Code addresses the translator cannot find by itself; made by tools/entries.py.
ENTRIES = {"SLUS-20967": "entries.txt", "SLES-53125": "entries-europe.txt"}
QUIET = 5  # seconds without news before the setup reports a smaller step
RUNNER = "build/ps2run" + EXE
PAD_LIST = ROOT / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # button layouts of controllers that SDL does not know
TOOLS = "ENTHUSIA_TOOLS"  # "tidied": the Windows program found that tidy.py has taken tools away
NEED_TOOLS = 8  # exit code for it: bring them back, then start me again


class WrongDisc(ValueError):
    pass


class ToolsGone(Exception):
    pass


def progress(part, text):
    """RecompLauncher shows these lines during its setup step."""
    print(f"progress {part:.2f} {text}", flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as file:
        while block := file.read(1 << 20):
            value.update(block)
    return value.hexdigest()


class AlreadyRunning(RuntimeError):
    """The game is open; a second one would have no memory card."""


def take(handle):
    """The lock of the setup folder, which ends with the program that holds it; False while another one has it."""
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


@contextmanager
def locked(folder):
    """One start at a time. The holder writes down whether it sets the game up or plays: a second start waits for a setup, but not for a game."""
    folder.mkdir(parents=True, exist_ok=True)
    note, waiting, deadline = folder / "holder.txt", False, time.monotonic() + 7200
    with (folder / "setup.lock").open("a+b") as handle:
        while not take(handle):
            with contextlib.suppress(OSError):
                if note.read_text() == "game":
                    raise AlreadyRunning("The game is already running. Close it before you start it again.")
            if not waiting:
                print("Waiting until another setup of this game has finished", flush=True)
            waiting = True
            if time.monotonic() > deadline:
                raise RuntimeError("Another setup is still running")
            time.sleep(0.5)
        try:
            note.write_text("setup")
            yield lambda: note.write_text("game")
        finally:
            with contextlib.suppress(OSError):
                note.unlink()


class Log:
    """What the setup prints also goes to a file: a launcher may show only that it failed."""
    def __init__(self, path, setup=None):
        self.path, self.screen, self.setup = path, sys.stdout, setup

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", errors="replace")
        self.file.write(f"{TITLE} {version()}, setup, {time.strftime('%Y-%m-%d %H:%M:%S')}\n{system()}\n")
        sys.stdout = self
        return self

    def write(self, text):
        self.file.write(text)
        self.file.flush()
        return self.screen.write(text)

    def flush(self):
        self.screen.flush()

    def __exit__(self, kind, error, trace):
        sys.stdout = self.screen
        if isinstance(error, ToolsGone):
            self.file.close()
            self.path.unlink()  # nothing failed; the setup begins once more
            return
        if isinstance(error, Exception):
            tools = [shutil.which(name) for name in (os.environ.get("CXX", "clang++"), "cmake", "ninja")]
            error.told = failure.lines(error, [*tools, *(self.setup.glob("*/" + RUNNER) if self.setup else ())], self.setup)
            if not isinstance(error, (RuntimeError, ValueError, OSError, subprocess.SubprocessError)):  # a fault of this program
                self.file.write("".join(traceback.format_exception(type(error), error, error.__traceback__)))
            self.file.write("\n".join(error.told) + "\n")
        elif error:
            self.file.write(f"{failure.BEGIN}{kind.__name__}\n")
        self.file.close()
        if error:
            print(f"Setup log: {self.path}", flush=True)


def version():
    file = ROOT / "VERSION"
    return file.read_text().strip() if file.is_file() else "source"


def system():
    """The system, processor count and memory, for the setup log. Nothing that names the player."""
    try:
        name = re.search(r'^PRETTY_NAME="?([^"\n]*)', Path("/etc/os-release").read_text(), re.M)[1]
    except (OSError, TypeError):
        name = platform.platform()
    free = available_memory()
    return f"{name}, {platform.machine()}, {os.cpu_count()} processors" + (f", {free >> 20} MB of memory free" if free else "")


def available_memory():
    try:
        return int(re.search(r"^MemAvailable:\s*(\d+) kB", Path("/proc/meminfo").read_text(), re.M)[1]) << 10
    except (OSError, TypeError):
        return None


def compile_jobs():
    """Six at most. The largest compiler process seen took 350 MB, so each gets 512 MB of the free memory."""
    free = available_memory()
    return max(1, min(6, os.cpu_count() or 1, free // (512 << 20) if free else 6))


def installed(slot):
    try:
        receipt = json.loads((slot / "ready.json").read_text())
        return RUNNER in receipt and all(digest(slot / name) == value for name, value in receipt.items())
    except (OSError, ValueError, AttributeError):
        return False


def environment(slot, compiler, api="auto"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(slot / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=str(compiler),
               PS2_WHEEL_FFB="off", PS2_WINDOW_TITLE=TITLE, PS2_NO_LOG_COPY="1",
               PS2_FULL_PICTURE="1",  # the game draws 448 lines and shrinks them into a field for the TV: the window shows the whole picture
               PS2_EVEN_SHRINK="1",  # it draws the scene in two halves: without this a line shows in the middle, where they meet
               PS2_FIELD_LINES="1", PS2_FIELD_MOTION="1")  # for what comes in fields after all; see docs/STATUS.md
    if api == "software":
        env["PS2_GS"] = "cpu"
    elif api != "auto":
        env["PS2_GPU_BACKEND"] = api
    return env


def watch(command, env, stream, look, timeout=3600):
    """together.run() that calls look() once a second while the program runs. look() returns how far it is. A slow computer may take as long as it needs:
    only timeout seconds in a row without any news, there or in the log, end the program."""
    with together.started(command, env=env, stdout=stream, stderr=subprocess.STDOUT) as part:
        seen, since = None, time.monotonic()
        while True:
            try:
                status = part.wait(1)
                break
            except subprocess.TimeoutExpired:
                now = look(), os.fstat(stream.fileno()).st_size
                if now != seen:
                    seen, since = now, time.monotonic()
                elif time.monotonic() - since > timeout:
                    raise
    if status:
        raise subprocess.CalledProcessError(status, command[0])


def programs_made(vu, text, known):
    """Vector programs finished so far: those of the finished libraries, which the log names, and those in the files compiled for the next one.
    known keeps what was counted: each file is opened once only, because Windows cannot delete a file that somebody reads."""
    made = sum(int(n) for n in re.findall(r" new vector programs compiled in [\d.]+ s \((\d+) with", text))
    for file in vu.glob("work-*/src/vu1_*.o"):
        try:
            if file not in known:
                known[file] = file.with_suffix(".cpp").read_text(errors="replace").count("(Vu0Regs &r, std::uint8_t *mem) {\n")
            made += known[file]
        except OSError:  # the library is finished and its folder just goes away
            pass
    return made


def picture_reached(folder):
    """How far an unseen race is: the number of the last picture that the game wrote. The ones before it are deleted."""
    done = sorted((int(re.sub(r"\D", "", file.stem)), file) for file in folder.glob("*.ppm"))
    for _, file in done[:-1]:  # the last one can still be open
        with contextlib.suppress(OSError):
            file.unlink()
    return done[-1][0] if done else 0


def warm(slot, command, compiler, program, jobs=2):
    """Compile the vector programs. The software renderer draws only now and then, so no graphics card is needed."""
    (slot / "vu").mkdir(exist_ok=True)
    env = environment(slot, compiler, "software")
    env.update(PS2_TEST_DRAW_EVERY="1000", PS2_VU_LIVE_PRIORITY="normal", PS2_VU_LIVE_JOBS=str(jobs), PS2_VU_LIVE_CHUNK=str(16 * jobs))
    asked = programs = shown = total = 0
    known, news, share = {}, time.monotonic(), 0.23 / len(ROUTES)
    steps = [(0.75 + 0.23 * i / len(ROUTES), name, frames) for i, (name, frames) in enumerate(ROUTES.items())]
    menu = slot / "menu.state"
    for part, name, frames in (*steps, (0.98, "reload", 1)):
        progress(part, "Checking the vector programs" if name == "reload" else "Preparing the vector programs")
        presses = []
        reached = begin = SPLIT if name in ROUTES and name != "prepare" else 0
        if name in ROUTES:
            route = EUROPE if name == "prepare" and "--pal" in command else name
            for line in (ROOT / f"tests/{route}.route").read_text().splitlines():
                step = line.split("#")[0].strip()
                if step and (name == "prepare" or int(step.split(":")[0]) > SPLIT):  # FRAME:BUTTON:FRAMES or FRAME:STICK:VALUE:FRAMES
                    presses += ["--axis" if step.count(":") == 3 else "--press", step]
            presses += ["--save-state", f"{SPLIT}:{menu}"] if name == "prepare" else ["--load-state", menu]
        with tempfile.TemporaryDirectory(dir=slot) as temp:
            env.pop("PS2_VU_PREPARE", None)
            if name == "prepare":  # the races of the routes start only some of the programs
                folder = Path(temp) / "programs"
                folder.mkdir()
                for total, (file, image) in enumerate(vectors.images(program), 1):
                    (folder / file).write_bytes(image)
                env["PS2_VU_PREPARE"] = str(folder)
            log = slot / f"warm-{name}.log"

            def look():  # minutes pass here on a slow computer; without a sign of life they look like a hang
                nonlocal shown, reached, news
                if name not in ROUTES:
                    return None
                made = max(shown, min(programs_made(slot / "vu", log.read_text(errors="replace"), known), total)) if name == "prepare" else shown
                picture = max(reached, picture_reached(Path(temp)))
                if made > shown:
                    text = f"Preparing the vector programs, {made} of {total}"
                elif picture > reached and time.monotonic() - news >= QUIET:  # the race goes on when all programs are ready
                    text = f"Playing the start of a race unseen, picture {picture - begin} of {frames - begin}"
                else:
                    return made, picture
                shown, reached, news = made, picture, time.monotonic()
                gone = (picture - begin) / (frames - begin)
                progress(part + share * ((made / total + gone) / 2 if name == "prepare" and total else gone), text)
                return made, picture
            with log.open("wb") as stream:
                watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt",
                       "--rtc", "17000",  # the same clock for everyone
                       "--frames", str(frames), *(["--frames-dir", temp, "--frame-every", "100"] if name in ROUTES else []), *presses], env, stream, look)
            missed = (Path(temp) / "misses.txt").exists()
        text = log.read_text(errors="replace")
        if missed or f"stopped after {frames} frames" not in text or "frame limit reached" not in text:
            raise RuntimeError(f"The game stopped early while preparing; see {log}")
        if "did not finish compiling" in text or "building failed" in text:
            raise RuntimeError(f"A vector program could not be compiled; see {log}")
        for places, made in re.findall(r"\] (\d+) new vector programs compiled in [\d.]+ s \((\d+) with", text):  # the generator leaves some places to the interpreter
            asked += int(places)
            programs += int(made)
    loaded = re.search(r"\] loaded (\d+) compiled vector programs from ", text)
    menu.unlink()
    if not programs or not loaded or int(loaded[1]) != programs:
        raise RuntimeError(f"{programs} vector programs were compiled, but the next start loaded {loaded[1] if loaded else 'none'}")
    left = f"; {asked - programs} places left out, because the generator compiles no program there" if asked > programs else ""
    print(f"{programs} vector programs ready{left}", flush=True)


def prepare_programs(slot, command, compiler, program, jobs=2):
    """warm(), but the game is built already, so a preparation that fails must not stop the setup: the game compiles what is missing while it runs."""
    try:
        warm(slot, command, compiler, program, jobs)
        return True
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        shutil.rmtree(slot / "vu", ignore_errors=True)  # may hold a half-written library
        (slot / "vu").mkdir(exist_ok=True)
        print(f"{error}\nThe vector programs could not be prepared. The setup goes on, and the game compiles them while you play, so it stutters at first", flush=True)
        return False


def warm_card(slot, command, compiler, api="auto"):
    """Let the graphics driver compile the game's shaders now. Otherwise it does so at the first start, behind a black window. The driver keeps them
    for later starts, if it has a cache; NVIDIA's on Linux keeps them apart by DISPLAY, so the environment stays as it is. Never a reason to fail."""
    progress(0.99, "Preparing the graphics card")
    env = environment(slot, compiler, api)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1")  # no window, but the card draws
    if sys.platform == "darwin":
        env["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen; the card's programs are made all the same
    log = slot / "warm-card.log"
    try:
        with scratch(slot) as temp, log.open("wb") as stream:
            together.run([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--window",
                          "--frames", "2"], env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=180)
        text = log.read_text(errors="replace")
        if "using the software renderer" in text:
            print(f"No graphics card with {'Metal' if sys.platform == 'darwin' else 'Direct3D 12 or Vulkan' if os.name == 'nt' else 'Vulkan'} could be used. The processor will draw the picture, which is too slow to play", flush=True)
            return
        ready = "stopped after 2 frames" in text and re.search(r"^\[gpu\] .* on (Vulkan|Direct3D 12|Metal)$", text, re.M) and "FAILED" not in text
    except (OSError, subprocess.SubprocessError):
        ready = False
    print("Graphics card ready" if ready else f"The graphics card was not prepared, so the first start can take longer; see {log}", flush=True)


def starts(slot, command, compiler):
    """Whether the built game runs at all: one picture with the software renderer."""
    log = slot / "warm-start.log"
    try:
        with scratch(slot) as temp, log.open("wb") as stream:
            together.run([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--frames", "1"],
                         env=environment(slot, compiler, "software"), stdout=stream, stderr=subprocess.STDOUT, timeout=600)
    except (OSError, subprocess.SubprocessError):
        return False
    return "stopped after 1 frames" in log.read_text(errors="replace")


def clean(args, slot, command, compiler):
    """Once for every finished setup. The game is ready already and stays so, whatever happens here."""
    note = slot / "tidied.txt"
    if note.exists():
        return
    print("Deleting what only the setup needed", flush=True)
    for old in slot.glob("tmp*"):  # an earlier clean-up was ended by force; whoever comes here holds the lock, so nobody uses them
        shutil.rmtree(old, ignore_errors=True)
    gone = tidy.build_files(slot, backend.revision(), lambda: starts(slot, command, compiler))
    if not gone:
        print("The files of the build stay, because the game did not start without them", flush=True)
    portable = args.data_dir / "cache/portable"
    if os.name == "nt" and Path(compiler).resolve().is_relative_to(portable):  # the tools of the start program, not a compiler of the system
        tidy.tools(portable, args.setup_dir / "downloads")
    try:
        note.write_text("done\n" if gone else "the files of the build are needed\n")
    except OSError:
        pass  # a full disk; the next start tries again


def runner_command(slot, info, image):
    return [str(slot / RUNNER), str(slot / "game" / info["program"]), "--disc", str(image), info["video"]]


def slot_for(base, serial, elf):
    """The folder of the build that belongs to this game, this version and this compiler; None without a compiler."""
    compiler = shutil.which(os.environ.get("CXX", "clang++"))
    if not compiler:
        return None, None
    key = hashlib.sha256(elf)
    key.update(backend.revision().encode())
    said = subprocess.check_output([compiler, "--version"], stdin=subprocess.DEVNULL)
    # without the lines that name the compiler's own folder: moved together with it, a finished build stays valid
    key.update(b"\n".join(line.strip() for line in said.splitlines() if not line.startswith((b"InstalledDir:", b"Configuration file:"))))
    for name in ("build.py", "disc.py", "desktop.py", "linux_tools.py", "vectors.py", "rate.py", "sixty-europe.txt", ENTRIES[serial]):
        key.update((ROOT / "tools" / name).read_bytes())
    return base / key.hexdigest()[:20], compiler


def follow(lines):
    """Pass on what the build says and turn its steps into progress: first the translator, a minute or more on a slow computer, then the game.
    A build that goes on after an interruption has only a few steps left, so their number does not tell the two apart. Returns what else was said."""
    translated, shown, news, said = False, 0.0, time.monotonic(), []
    for line in lines:
        step = re.match(r"\[([1-9]\d*)/(\d+)\] ", line)  # step 0 is a check that Ninja makes for itself
        if not step:
            said.append(line)
            print(line, end="", flush=True)
            translated = translated or re.match(r"\d+ units, ", line) is not None
            continue
        done, count = map(int, step.groups())
        if not translated:
            progress(0.04 + 0.01 * done / count, f"Building the translator, {done} of {count}")
        elif done / count >= shown + 0.01 or time.monotonic() - news >= QUIET:  # one hundredth can take half a minute
            shown, news = done / count, time.monotonic()
            progress(0.05 + 0.68 * shown, f"Compiling the game, {done} of {count}")
    return said


def setup(args):
    base = args.setup_dir
    try:
        source = discs.Disc(args.disc)
        serial, program, elf, _ = discs.identify(source)
        discs.known(elf)
    except ValueError as error:
        raise WrongDisc(error)
    if sys.platform == "linux":
        linux_tools.use(base)
    slot, compiler = slot_for(base, serial, elf)
    info = {"program": program, "video": discs.EDITIONS[serial]}
    image = args.disc
    if source.stride != 2048:  # raw CD sectors: kept once as a plain image, whatever the build
        image = base / f"{serial}-{hashlib.sha256(source.volume + elf).hexdigest()[:12]}.iso"
    if slot and installed(slot):
        if not image.is_file() and not args.direct:  # the plain copy of a raw image was deleted; nothing has to be compiled for that
            progress(0.03, "Converting the disc image")
            discs.convert(source, image)
        if image.is_file():
            print("Using the verified build", flush=True)
            if not args.direct:
                clean(args, slot, runner_command(slot, info, image), compiler)
            return slot, info, image, compiler
    if args.direct:
        raise RuntimeError("The game is not prepared yet, or its files changed; run --prepare")
    if os.environ.get(TOOLS) == "tidied":
        raise ToolsGone
    if sys.platform == "linux":
        linux_tools.provide(base, lambda part, text: progress(0.01 + 0.02 * part, text))
        slot, compiler = slot_for(base, serial, elf)
    elif missing := [name for name, tool in (("Clang (clang++)", compiler), ("CMake", shutil.which("cmake")), ("Ninja", shutil.which("ninja"))) if not tool]:
        raise RuntimeError(f"This system lacks {', '.join(missing)}. The setup needs them to compile the game; the README says how to install them")
    progress(0.03, f"Reading {TITLE} {serial}")
    discs.prepare(source, slot / "game", args.disc, image)
    (slot / "ready.json").unlink(missing_ok=True)
    (slot / "tidied.txt").unlink(missing_ok=True)
    for rest in ("spare", "spent"):  # of a clean-up that was cut off
        shutil.rmtree(slot / rest, ignore_errors=True)
    progress(0.04, "Translating the game")
    with together.started([sys.executable, "-I", "-X", "utf8", "-B", ROOT / "tools/build.py", "--work", slot, "--downloads", base / "downloads", "--jobs", str(args.jobs),
                           "--entries", ROOT / "tools" / ENTRIES[serial], "--cpu", args.cpu], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as build:
        said = follow(build.stdout)
        build.wait()  # its output ends a moment before it does; leaving the block then would end it by force
    if build.returncode:
        raise failure.BuildError("The game could not be built", said)
    if not (slot / RUNNER).is_file():
        raise RuntimeError(f"The build finished, but its {Path(RUNNER).name} is gone. A virus scanner may have removed it")
    if stopped := failure.refused(slot / RUNNER):
        raise RuntimeError(stopped)
    if (slot / "vu").exists():
        shutil.rmtree(slot / "vu")  # may hold a half-written library from an interrupted setup
    prepare_programs(slot, runner_command(slot, info, image), compiler, elf, args.jobs)
    if args.api != "software":
        warm_card(slot, runner_command(slot, info, image), compiler, args.api)
    files = [slot / RUNNER, slot / "game" / program, *(slot / "build").glob("*.dll"), *(slot / "vu").glob("*" + LIB)]
    part = slot / "ready.part"
    part.write_text(json.dumps({f.relative_to(slot).as_posix(): digest(f) for f in files}, indent=2))
    part.replace(slot / "ready.json")
    for old in base.glob("*/ready.json"):  # an update leaves the former build unused
        if old.parent != slot and re.fullmatch("[0-9a-f]{20}", old.parent.name):
            shutil.rmtree(old.parent, ignore_errors=True)
    clean(args, slot, runner_command(slot, info, image), compiler)
    return slot, info, image, compiler


def play(args, slot, info, image, compiler):
    data = args.data_dir
    (data / "logs").mkdir(parents=True, exist_ok=True)
    env = environment(slot, compiler, args.api)
    env.update(PS2_KEYS=str(data / "keys.ini"), PS2_PAD_LIST=str(PAD_LIST), **controls.environment(args.controls, info["program"]), **controls.usb_wheel(args.controls, args.wheel_type))
    if getattr(args, "start", None):
        env["PS2_START_SETTINGS"] = start_settings.describe(args, info["program"] in rate.SWITCH)
    if args.size:
        env["PS2_WINDOW_SIZE"] = args.size
    if args.presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    if args.vsync:
        env.update(PS2_PRESENT_MODE="fifo" if args.vsync == "on" else "immediate", SDL_RENDER_VSYNC="1" if args.vsync == "on" else "0")
    if args.skip_intro:
        env["PS2_SKIP_INTRO"] = "1"
    if args.scale == "low-spec":
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
    elif args.scale:
        env.update(PS2_SCALE="2" if args.scale == "auto" else args.scale, PS2_AUTO_SCALE="1" if args.scale == "auto" else "0")
    values = slot / "view.txt"
    sixty = rate.sixty(info["program"], args.refresh)
    values.write_text(view.both(info["program"]) + sixty)
    quick = data / "quick saves 60 Hz" if sixty else data  # a quick save holds the rate it was made at
    quick.mkdir(exist_ok=True)
    command = [*runner_command(slot, {**info, "video": "--ntsc"} if sixty else info, image), "--game-dir", str(data), "--quick-dir", str(quick), "--patches", str(values),
               "--fullscreen" if args.fullscreen else "--window"]
    if args.widescreen:
        command.append("--widescreen")
    if not args.no_card:
        command += ["--memcard", str(data / CARD)]
    if args.frames:
        command += ["--frames", str(args.frames), "--no-record"]
    log = data / "logs" / (time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}.log")
    print(f"Session log: {log}", flush=True)
    with log.open("wb") as stream:
        code = subprocess.run(command, env=env, cwd=data, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
    if code:
        raise RuntimeError(f"The game ended with an error ({code}); see {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--disc", type=Path, help="your disc image: .iso, or .bin with raw CD sectors; default: the one of the last start without options")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get(DATA, ROOT / "local/player")), help="memory card, keys, quick saves, logs")
    p.add_argument("--setup-dir", type=Path, help="the compiled game; default: cache/setup in the data folder")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inspect-disc", action="store_true", help="only check the disc image")
    mode.add_argument("--prepare", action="store_true", help="set the game up without starting it")
    mode.add_argument("--direct", action="store_true", help="start a prepared game; never build")
    p.add_argument("--jobs", type=int, default=compile_jobs(), help="compile jobs at the same time")
    p.add_argument("--cpu", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto")
    p.add_argument("--api", choices=("auto", "vulkan", "dx12", "software"), help="without this and the next two: the choice in the F1 menu, at first auto")
    p.add_argument("--presentation", choices=("standard", "sdl"))
    p.add_argument("--controls", choices=("classic", "racing-triggers", "wheel"))
    p.add_argument("--wheel-type", choices=controls.WHEEL_TYPES, help="with --controls wheel: which wheel the game sees; pro turns up to 900 degrees")
    p.add_argument("--scale", choices=("auto", "1", "2", "3", "4", "low-spec"), help="default: the choice in the F1 menu")
    p.add_argument("--size", metavar="WIDTHxHEIGHT")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--widescreen", action="store_true",
                   help="16:9 with more to see at both sides; the race display and the menus are stretched, since the game has them for 4:3 only. "
                        "Default: the choice in the F1 menu, at first 4:3")
    p.add_argument("--refresh", choices=("disc", "60"),
                   help="60: the European disc at 60 pictures a second, with quick saves of its own; the US disc always runs at 60. Default: the choice in the F1 menu, at first the disc's own")
    p.add_argument("--vsync", choices=("on", "off"))
    p.add_argument("--skip-intro", action="store_true", help="straight to the title, without the logos and the film. Default: the choice in the F1 menu, at first off")
    p.add_argument("--no-card", action="store_true")
    p.add_argument("--frames", type=int, help="stop after this many frames")
    args = p.parse_args()
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", args.size) if args.size else None
    if args.size and not (size and 320 <= int(size[1]) <= 7680 and 240 <= int(size[2]) <= 4320):
        p.error("--size takes a window size such as 1280x960")
    if args.jobs < 1 or (args.frames is not None and args.frames < 1):
        p.error("--jobs and --frames take positive numbers")
    if not args.disc and not args.inspect_disc:  # AppRun and the Windows program write down the image that the player chose
        with contextlib.suppress(OSError, ValueError):
            remembered = Path((args.data_dir / "disc.txt").read_text(encoding="utf-8").strip())
            args.disc = remembered if remembered.is_file() else None
    if not args.disc:
        p.error("no disc image known yet: add --disc IMAGE, or start once without options and choose it")
    args.disc = args.disc.resolve(strict=True)
    if args.inspect_disc:
        serial, _, elf, _ = discs.identify(discs.Disc(args.disc))
        discs.known(elf)
        print(serial)
        return
    args.data_dir = args.data_dir.resolve()
    args.setup_dir = (args.setup_dir or args.data_dir / "cache/setup").resolve()
    if os.name != "nt" and DATA in os.environ and "--data-dir" not in sys.argv:  # on Windows the start program has said it
        print(f"The game's files are in {args.data_dir}", flush=True)
    start_settings.choose(args)
    with locked(args.setup_dir) as playing:
        if args.direct:
            ready = setup(args)
        else:
            with Log(args.data_dir / "logs" / time.strftime("setup-%Y%m%d-%H%M%S.log"), args.setup_dir):
                ready = setup(args)
        if not args.prepare:
            playing()
            together.let_go()
            play(args, *ready)


if __name__ == "__main__":
    try:
        main()
    except ToolsGone:
        sys.exit(NEED_TOOLS)
    except WrongDisc as error:
        if "--prepare" in sys.argv:
            print(f"wrong-input game {error}", flush=True)
        sys.exit(f"{TITLE}: Error: {error}")
    except AlreadyRunning as error:
        print(f"{TITLE}: {error}", file=sys.stderr)
        sys.exit(3)
    except Exception as error:
        told = getattr(error, "told", None)  # by a setup that failed
        if not told and not isinstance(error, (RuntimeError, ValueError, OSError, subprocess.SubprocessError)):
            raise
        sys.stdout.flush()
        sys.exit("\n".join(told or [f"{TITLE}: Error: {error}", *filter(None, [failure.explain(error)])]))
