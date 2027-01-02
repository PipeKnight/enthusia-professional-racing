"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import disc
import view


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLUS_209.67", elf=b"\x7fELF" + bytes(100), gap=0):
    """gap: sectors in front of SYSTEM.CNF, where a real disc may have large files. That directory gives its size in bytes, not in whole sectors."""
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = NTSC\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21 + gap)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)
    folder, cnf, elf = (d.ljust(2048, b"\0") for d in (folder, cnf, elf))
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder, *[bytes(2048)] * gap, cnf, elf]


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data, before=0, after=0):
        path = self.folder / name
        path.write_bytes(b"".join(b"\xAA" * before + s + b"\xBB" * after for s in data))
        return path

    def test_plain_and_raw_images_give_the_same_disc(self):
        plain = self.image("plain.iso", sectors())
        for name, before, after in (("mode2.bin", 24, 280), ("mode1.bin", 16, 288), ("sub.bin", 24, 376)):
            source = disc.Disc(self.image(name, sectors(), before, after))
            self.assertEqual(disc.identify(source)[:2], ("SLUS-20967", "SLUS_209.67"))
            info = disc.prepare(source, self.folder / name[:-4], source.file.name)
            self.assertEqual(Path(info["image"]).read_bytes(), plain.read_bytes())
            source.file.close()
        source = disc.Disc(plain)
        self.assertEqual(disc.prepare(source, self.folder / "game", plain)["image"], str(plain.resolve()))
        source.file.close()

    def test_the_european_disc_runs_at_50_hz(self):
        source = disc.Disc(self.image("europe.iso", sectors(b"SLES_531.25")))
        self.assertEqual(disc.prepare(source, self.folder / "europe", Path(source.file.name))["video"], "--pal")
        source.file.close()

    def test_the_profile_and_both_starters_name_every_edition(self):
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        self.assertEqual(profile["inputs"][0]["check"]["ids"], list(disc.EDITIONS))
        for name in ("packaging/Launcher.cs", "packaging/AppRun"):
            for serial in disc.EDITIONS:
                self.assertIn(serial, (ROOT / name).read_text(encoding="utf-8"))

    def test_other_and_damaged_images_are_refused(self):
        other = disc.Disc(self.image("other.iso", sectors(b"SLES_000.01")))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.file.close()
        with self.assertRaisesRegex(ValueError, "not a disc image"):
            disc.Disc(self.image("empty.iso", [bytes(2048)] * 20))
        short = disc.Disc(self.image("short.iso", sectors()[:20]))
        with self.assertRaisesRegex(ValueError, "truncated"):
            disc.identify(short)
        short.file.close()


class Program(unittest.TestCase):
    def test_only_the_known_program_is_accepted(self):
        with self.assertRaisesRegex(ValueError, "another version"):
            disc.known(b"\x7fELF" + bytes(100))


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a launcher without a console can leave it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class Input(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        import together
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/SLES_531.25").write_bytes(b"made up")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", wheel_type=None, size=None, presentation="standard", vsync=None,
                                      scale=None, fullscreen=False, widescreen=False, refresh="disc", no_card=True, frames=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, {"program": "SLES_531.25", "video": "--pal"}, "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())

            def part():
                with (slot / "part.log").open("wb") as log:
                    together.run(game, stdout=log)
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, "SLES-53125", b"made up")), ("start of the game", play),
                                ("part of the setup", part), ("choice of the processor", lambda: build.best_cpu(sys.executable))):
                with self.subTest(name), mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            if not name.endswith(".py"):
                continue
            for call in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"{name}, line {call.lineno}")


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_edition_has_the_three_places_of_the_view(self):
        self.assertEqual({name.replace("_", "-").replace(".", "") for name in view.VIEWS}, set(disc.EDITIONS))
        self.assertEqual(view.values("SLUS_209.67", view.WIDE), "1 383708 4 3f400000\n1 383728 4 3f400000\n1 383748 4 3f400000\n")
        self.assertEqual(view.values("SLES_531.25", view.ORIGINAL).count(" 4 3f800000\n"), 3)
        for program, places in view.VIEWS.items():  # the runner takes place 3 at 4:3 and place 4 at 16:9
            self.assertEqual(view.both(program).split("\n")[:-1],
                             [f"3 {p:x} 4 3f800000" for p in places] + [f"4 {p:x} 4 3f400000" for p in places])

    def test_the_triggers_follow_the_menu_on_every_known_disc_only(self):
        import controls
        self.assertEqual(set(controls.PEDALS), set(view.VIEWS))
        for program, places in controls.PEDALS.items():
            gas, brake, step = (int(p, 16) for p in places.split(","))
            self.assertEqual((brake - gas, step, gas % 4), (4, 0xFC, 0))
            self.assertEqual(controls.environment("racing-triggers", program)["PS2_PAD_PEDALS"], places)
            self.assertNotIn("PS2_PAD_PEDALS", controls.environment("classic", program))
        self.assertNotIn("PS2_PAD_PEDALS", controls.environment("racing-triggers", "ABCD_123.45"))

    def test_wheel_actions(self):
        import controls
        for program, first in (("SLUS_209.67", 0x377D8C), ("SLES_531.25", 0x381B8C)):
            lines = [line.split("|") for line in controls.environment("wheel", program)["PS2_WHEEL_ACTIONS"].split(";")]
            self.assertEqual(len({line[0] for line in lines}), len(lines))
            self.assertEqual([line[3] for line in lines[:8]], [f"{first + 4 * i:X}" for i in range(8)])  # the order of the game's KEY CONFIG table
            self.assertEqual([line[2] for line in lines[:8]], ["15", "16", "10", "9", "12", "11", "13", "14"])
            self.assertTrue(all(len(line) == 4 and len(line[1]) <= 21 and line[3] in ("", "menu") for line in lines[8:]))
        self.assertNotIn("PS2_WHEEL_ACTIONS", controls.environment("racing-triggers", "SLUS_209.67"))
        self.assertEqual(controls.usb_wheel("wheel", "pro"), {"PS2_WHEEL_USB": "pro", "PS2_WHEEL_USB_PORT": "2"})
        self.assertEqual([controls.usb_wheel("wheel", "stick"), controls.usb_wheel("classic", "pro"), controls.usb_wheel("racing-triggers", "force")], [{}, {}, {}])

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here."""
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in scripts:
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_tests_for_windows_find_every_name_they_use(self):
        """They run on Windows only, so a missing name would show there first. Each is loaded here, and what it takes from this project's modules has to be there."""
        files = sorted((ROOT / "tests").glob("windows_*.py"))
        self.assertGreater(len(files), 2)
        code = "import runpy,sys"
        if os.name != "nt":  # stand-ins for what only Windows has; subprocess has to be loaded before them
            code += ",ctypes,subprocess;from unittest import mock;ctypes.WinDLL=ctypes.windll=mock.MagicMock();ctypes.WINFUNCTYPE=ctypes.CFUNCTYPE;sys.modules['msvcrt']=mock.MagicMock()"
        code += ";runpy.run_path(sys.argv[1],run_name='loaded')"
        own = {path.stem for folder in ("tests", "tools") for path in (ROOT / folder).glob("*.py")}
        for path in files:
            with self.subTest(path.name), mock.patch.object(sys, "path", [str(ROOT / "tests"), str(ROOT / "tools"), *sys.path]):
                done = subprocess.run([sys.executable, "-B", "-c", code, path], env=dict(os.environ, SystemRoot=os.environ.get("SystemRoot", "C:/Windows")), stdin=subprocess.DEVNULL, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr[-600:])
                tree = ast.parse(path.read_text(encoding="utf-8"))
                taken = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names} & own
                for node in ast.walk(tree):
                    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in taken:
                        self.assertTrue(hasattr(__import__(node.value.id), node.attr), f"line {node.lineno}: {node.value.id}.{node.attr}")
                    if isinstance(node, ast.ImportFrom) and node.module in own:
                        for alias in node.names:
                            self.assertTrue(hasattr(__import__(node.module), alias.name), f"line {node.lineno}: {node.module}.{alias.name}")

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)

    def test_a_disk_image_that_does_not_open_at_once_is_tried_again(self):
        import package

        def refuse(times):
            return mock.patch.object(package, "run", side_effect=[subprocess.CalledProcessError(1, "hdiutil")] * times + [None])
        for times in (0, 2):
            with refuse(times) as run, contextlib.redirect_stderr(io.StringIO()):
                package.attach("a.dmg", "mount", pause=0)
                self.assertEqual(run.call_count, times + 1)
        with refuse(3), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(subprocess.CalledProcessError):
            package.attach("a.dmg", "mount", pause=0)

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and text.endswith("The setup stopped: a reason\n") and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_choices_keep_their_places(self):
        """RecompLauncher remembers the position of a choice, not its name. New ones go to the end of the list."""
        settings = {s["id"]: [c["args"] for c in s["choices"]] for s in json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))["settings"]}
        released = {"display": [[], ["--fullscreen"]], "picture-format": [[], ["--widescreen"]], "render-scale": [[], ["--scale", "1"], ["--scale", "2"]],
                    "controller-layout": [[], ["--controls", "racing-triggers"], ["--controls", "wheel"]],
                    "refresh-rate": [[], ["--refresh", "60"]]}
        for name, choices in released.items():
            self.assertEqual(settings[name][:len(choices)], choices, name)

    def test_choices_of_the_menu_count_at_the_next_start_unless_an_option_is_given(self):
        import start_settings
        options = dict.fromkeys(("controls", "wheel_type", "refresh", "scale", "api", "presentation")) | {"fullscreen": False}
        with tempfile.TemporaryDirectory() as temp:
            def started(text, **given):
                (Path(temp) / "keys.ini").write_bytes(text)
                args = argparse.Namespace(data_dir=Path(temp), **(options | given))
                start_settings.choose(args)
                return args
            args = started(b"cross = L\r\n")
            self.assertEqual((args.controls, args.refresh, args.scale, args.api, args.presentation, args.fullscreen), ("classic", "disc", None, "auto", "standard", False))
            text = b"start_controls = wheel\r\nStart_Controls = racing-triggers\r\nstart_fullscreen = on\nstart_refresh = 60\nstart_resolution = low-spec\nstart_graphics = software\nstart_presentation = nonsense\n# start_presentation = sdl\n"
            args = started(text)
            self.assertEqual((args.controls, args.refresh, args.scale, args.api, args.presentation, args.fullscreen), ("racing-triggers", "60", "low-spec", "software", "standard", True))
            args = started(text, controls="classic", scale="2")
            self.assertEqual((args.controls, args.scale), ("classic", "2"))
            said = start_settings.describe(args, True)
            self.assertIn("|@used=classic|@next=racing-triggers|@fixed;", said)
            self.assertIn("start_refresh|", said)
            self.assertNotIn("start_refresh|", start_settings.describe(args, False))
            self.assertTrue(said.isascii())

    def test_sixty_is_for_the_european_disc_and_only_on_request(self):
        import rate
        self.assertEqual([rate.sixty(p, r) for p, r in (("SLES_531.25", "disc"), ("SLUS_209.67", "60"))], ["", ""])
        self.assertTrue(rate.sixty("SLES_531.25", "60"))
        switch = {line.split()[1] for line in rate.sixty("SLES_531.25", "60").splitlines()}
        places = [line.split() for line in (ROOT / "tools/sixty-europe.txt").read_text().splitlines() if line and line[0] != "#"]
        self.assertEqual(len({p[0] for p in places}), len(places))
        self.assertTrue({p[2] for p in places} <= switch)

    def test_sixty_changes_the_start_and_keeps_its_own_quick_saves(self):
        info = {"program": "SLES_531.25", "video": "--pal"}
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp)
            for refresh, video, quick in (("disc", "--pal", data), ("60", "--ntsc", data / "quick saves 60 Hz")):
                args = argparse.Namespace(data_dir=data, api="auto", controls="classic", wheel_type=None, size=None, presentation="standard", vsync=None, scale=None, widescreen=False,
                                          refresh=refresh, fullscreen=False, no_card=True, frames=None, skip_intro=refresh == "60")
                with mock.patch.object(desktop.subprocess, "run", return_value=mock.Mock(returncode=0)) as run, mock.patch.object(desktop, "environment", return_value={}), \
                        contextlib.redirect_stdout(io.StringIO()):
                    desktop.play(args, data, info, data / "disc.iso", "clang++")
                command = run.call_args.args[0]
                self.assertIn(video, command)
                self.assertNotIn({"--pal": "--ntsc", "--ntsc": "--pal"}[video], command)
                self.assertEqual(command[command.index("--quick-dir") + 1], str(quick))
                self.assertTrue(quick.is_dir())
                self.assertEqual(run.call_args.kwargs["env"].get("PS2_SKIP_INTRO"), "1" if args.skip_intro else None)  # only when it is asked for
                self.assertEqual("37E3F0" in (data / "view.txt").read_text(), refresh == "60")

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made. From my port of Battle Gear 3 (62633fa)."""
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else "
                  "'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in' "
                  "if '1' not in open('first').read() else ''); open('first', 'a').write('1'); open('menu', 'w'); print(f'[ps2run] stopped after {n} frames: frame limit reached')")
        for loaded, right in ((22, True), (24, False), (20, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                first = Path(temp) / "first"
                first.write_text("")
                command = [sys.executable, "-c", (runner % loaded).replace("'first'", repr(first.as_posix())).replace("'menu'", repr((Path(temp) / "menu.state").as_posix()))]
                if right:
                    desktop.warm(Path(temp), command, "clang++", b"")
                    self.assertIn("22 vector programs ready; 2 places left out", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"22 vector programs were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", b"")

    def test_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"]):
                (Path(temp) / "vu").mkdir(exist_ok=True)
                (Path(temp) / "vu/half.so").write_text("half")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertFalse(desktop.prepare_programs(Path(temp), command, "clang++", b""))
                self.assertIn("The setup goes on", out.getvalue())
                self.assertEqual(list((Path(temp) / "vu").iterdir()), [])

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_options_alone_take_the_disc_of_the_last_time(self):
        with tempfile.TemporaryDirectory(prefix="data [test] ") as temp:
            data, image = Path(temp), Path(temp) / "other game.iso"
            image.write_bytes(b"".join(sectors(b"SLES_000.01")))
            start = lambda *more: subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--data-dir", data, "--widescreen", *more], capture_output=True, text=True)
            self.assertIn("no disc image known yet", start("--prepare").stderr)
            (data / "disc.txt").write_text(f"{image}\n")
            self.assertIn("found SLES-00001", start("--prepare").stderr)
            self.assertIn("no disc image known yet", start("--inspect-disc").stderr)
            image.unlink()
            self.assertIn("no disc image known yet", start("--prepare").stderr)

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        import desktop
        import tidy
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/a.cpp", "build/vurecomp.exe", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLUS_209.67")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        import tidy
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, a deleted copy of a raw image made again, and only a changed game needs the tools."""
        import argparse
        import desktop
        plain, raw = b"".join(sectors()), b"".join(b"\xAA" * 24 + s + b"\xBB" * 280 for s in sectors())
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            (temp / "disc.bin").write_bytes(raw)
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "ready.json").write_text(json.dumps({desktop.RUNNER: desktop.digest(slot / desktop.RUNNER)}))
            args = argparse.Namespace(disc=temp / "disc.bin", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop.discs, "known", lambda elf: None), \
                    mock.patch.object(desktop.linux_tools, "use", lambda *a: None), mock.patch.object(desktop, "starts", return_value=True) as starts, \
                    mock.patch.dict(os.environ, {desktop.TOOLS: "tidied"}):
                image = desktop.setup(args)[2]
                self.assertTrue(image.is_file() and image.read_bytes() == plain)
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                image.unlink()
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
                args.direct = False
                desktop.setup(args)
                self.assertTrue(image.is_file())
                (slot / desktop.RUNNER).write_text("changed")
                self.assertRaises(desktop.ToolsGone, desktop.setup, args)
                log = temp / "logs/setup-1.log"
                with self.assertRaises(desktop.ToolsGone), desktop.Log(log):
                    desktop.setup(args)
                self.assertFalse(log.exists())
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_a_finished_build_moves_with_its_compiler(self):
        import desktop
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), "SLUS-20967", b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_every_part_of_the_build_shows_progress(self):
        """Also the small translator, and a build that has only a few steps left after an interruption."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            desktop.follow(["[1/2] Building CXX object a.o\n", "[2/2] Linking eerecomp\n", "80 units, 5 unsupported-instruction stops\n", "[0/2] Re-checking globbed directories...\n", "[1/300] b\n", "[3/300] b\n", "[300/300] b\n"])
            desktop.follow(["[1/1] Linking eerecomp\n", "80 units, 5 unsupported-instruction stops\n", "[1/4] b\n", "a warning\n", "[4/4] b\n"])
        self.assertEqual(said.getvalue().splitlines(), [
            "progress 0.04 Building the translator, 1 of 2", "progress 0.05 Building the translator, 2 of 2", "80 units, 5 unsupported-instruction stops", "[0/2] Re-checking globbed directories...",
            "progress 0.06 Compiling the game, 3 of 300", "progress 0.73 Compiling the game, 300 of 300",
            "progress 0.05 Building the translator, 1 of 1", "80 units, 5 unsupported-instruction stops", "progress 0.22 Compiling the game, 1 of 4", "a warning",
            "progress 0.73 Compiling the game, 4 of 4"])

        self.assertIn("unsupported-instruction stops\", flush=True)", (ROOT / "tools/build.py").read_text())  # held back, it would come after the last step

    def test_the_setup_shows_how_many_vector_programs_are_done(self):
        """A stand-in for the runner compiles two files, makes a library of them and goes on with the next one."""
        runner = """if True:
            import pathlib, shutil, sys, time
            work = pathlib.Path(sys.argv[1]) / "vu/work-1/src"
            if sys.argv[sys.argv.index("--frames") + 1] == "1":
                print("[vu-live +0.0s] loaded 5 compiled vector programs from 2 files in vu")
                print("[ee] stopped after 1 frames, 5 cycles: frame limit reached")
                raise SystemExit
            def make(name, programs):
                (work / f"vu1_{name}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\\n}\\n" * programs)
                (work / f"vu1_{name}.o").write_text("")
                time.sleep(2.2)
            work.mkdir(parents=True)
            make("000", 2)
            make("001", 1)
            shutil.rmtree(work.parent)
            print("[vu-live +9.1s] 4 new vector programs compiled in 9.0 s (3 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", flush=True)
            work.mkdir(parents=True)
            make("000", 2)
            shutil.rmtree(work.parent)  # for a moment nothing says that these two are done
            pictures = pathlib.Path(sys.argv[sys.argv.index("--frames-dir") + 1])
            (pictures / "frame_00050.ppm").write_text("")
            time.sleep(2.2)
            print("[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in", flush=True)
            for number in (100, 200, 7800):
                (pictures / f"frame_{number:06d}.ppm").write_text("")
                if number != 100:
                    time.sleep(2.2)
            pathlib.Path(sys.argv[1], "menu.state").write_text("")
            print(f"[ee] stopped after {sys.argv[sys.argv.index('--frames') + 1]} frames, 5 cycles: frame limit reached")
            """
        images = [(f"0_{n:04X}.bin", b"") for n in range(6)]
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch("vectors.images", return_value=images), mock.patch.object(desktop, "QUIET", 0), \
                mock.patch.object(desktop, "ROUTES", {"prepare": 7900}):
            desktop.warm(Path(temp), [sys.executable, "-c", runner, temp], "clang++", b"")
        self.assertEqual(re.findall(r"progress ([\d.]+) Preparing the vector programs, (\d of \d)", said.getvalue()), [("0.79", "2 of 6"), ("0.81", "3 of 6"), ("0.85", "5 of 6")])
        self.assertEqual(re.findall(r"progress ([\d.]+) Playing the start of a race unseen, picture (\d+ of \d+)", said.getvalue()), [("0.85", "50 of 7900"), ("0.85", "200 of 7900"), ("0.96", "7800 of 7900")])
        self.assertIn("5 vector programs ready; 1 places left out", said.getvalue())

    def test_a_program_that_never_ends_is_stopped(self):
        with tempfile.TemporaryFile() as log, self.assertRaises(subprocess.TimeoutExpired):
            desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, log, lambda: None, timeout=1)

    def test_only_a_standstill_ends_the_preparation_not_its_length(self):
        """A made-up runner on a made-up clock: one sign of life every 100 seconds, for two hours or only for the first 1,000 seconds."""
        def prepare(sign, last):
            clock = [0]

            @contextlib.contextmanager
            def started(command, env, stdout, stderr):
                frames, begun = command[command.index("--frames") + 1], clock[0]

                def wait(_):
                    clock[0] += 10
                    gone = clock[0] - begun
                    if frames != "1" and gone < 7300:
                        if gone % 100 == 0 and gone <= last:
                            sign(Path(command[command.index("--frames-dir") + 1]), stdout, gone)
                        raise subprocess.TimeoutExpired(command, 1)
                    (data / "menu.state").write_text("")
                    stdout.write(b"[vu-live] 6 new vector programs compiled in 9.0 s (6 with jump targets)\n" if frames != "1" else b"[vu-live] loaded 6 compiled vector programs from 1 files\n")
                    stdout.write(f"[ee] stopped after {frames} frames, 5 cycles: frame limit reached\n".encode())
                    return 0
                yield mock.Mock(wait=wait)
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()), mock.patch("vectors.images", return_value=[(f"{n}.bin", b"") for n in range(6)]), \
                    mock.patch.object(desktop, "ROUTES", {"prepare": 7900}), mock.patch.object(desktop, "QUIET", 10 ** 6), \
                    mock.patch.object(desktop.together, "started", started), mock.patch.object(desktop.time, "monotonic", lambda: clock[0]):
                data = Path(temp)
                try:
                    desktop.warm(data, ["runner"], "clang++", b"")
                except subprocess.TimeoutExpired:
                    return "stopped", clock[0]
                return "ready", clock[0]

        def picture(folder, log, number):
            (folder / f"frame_{number:06d}.ppm").write_text("")

        def program(folder, log, number):
            work = folder.parent / "vu/work-1/src"
            work.mkdir(parents=True, exist_ok=True)
            if number <= 600:
                (work / f"vu1_{number}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\n}\n")
                (work / f"vu1_{number}.o").write_text("")

        def line(folder, log, number):
            log.write(b"news\n")
            log.flush()
        for sign in (picture, line):
            self.assertEqual(prepare(sign, 7300), ("ready", 7310), sign.__name__)
            self.assertEqual(prepare(sign, 1000), ("stopped", 4610), sign.__name__)
        self.assertEqual(prepare(program, 7300), ("stopped", 4210))  # the last of the six programs came after 600 seconds

    def test_a_second_start_waits_for_a_setup_but_not_for_a_game(self):
        """The first one is another process that holds the real lock."""
        holder = (f"import sys, time; sys.path.insert(0, {str(ROOT / 'tools')!r}); import desktop, pathlib\n"
                  "with desktop.locked(pathlib.Path(sys.argv[1])) as playing:\n if sys.argv[2] == 'game': playing()\n print('up', flush=True); time.sleep(float(sys.argv[3]))")
        with tempfile.TemporaryDirectory() as temp:
            data, image = Path(temp), Path(temp) / "disc.iso"
            image.write_bytes(b"".join(sectors(b"SLES_000.01")))
            folder = data / "cache/setup"
            start = [sys.executable, "-B", ROOT / "tools/desktop.py", "--data-dir", data, "--disc", image]
            for what, seconds in (("game", 60), ("setup", 3)):
                with subprocess.Popen([sys.executable, "-B", "-c", holder, folder, what, str(seconds)], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as first:
                    self.assertEqual(first.stdout.readline().strip(), b"up")
                    begun = time.monotonic()
                    try:
                        second = subprocess.run([*start, "--direct"], capture_output=True, text=True, timeout=50)
                        if what == "game":
                            self.assertEqual(second.returncode, 3)
                            self.assertIn("The game is already running. Close it before you start it again.", second.stderr)
                            self.assertLess(time.monotonic() - begun, 20)
                            self.assertEqual(subprocess.run([*start, "--prepare"], capture_output=True, timeout=50).returncode, 3)
                            self.assertIsNone(first.poll())
                        else:  # it waited, went on and found the wrong disc
                            self.assertIn("Waiting until another setup of this game has finished", second.stdout)
                            self.assertIn("found SLES-00001", second.stderr)
                            self.assertEqual(second.returncode, 1)
                    finally:
                        first.kill()  # as after a crash: the lock is free again, whatever the note says
                self.assertIn("found SLES-00001", subprocess.run([*start, "--direct"], capture_output=True, text=True, timeout=50).stderr)
            self.assertFalse((folder / "holder.txt").exists())

    def test_an_unknown_boot_program_gets_neither_the_sixty_nor_its_places(self):
        import disc
        import rate
        self.assertEqual(rate.sixty("TEST.ELF", "60"), "")
        self.assertNotIn("TEST.ELF", rate.NUMBERS)
        with self.assertRaisesRegex(ValueError, "another version"):  # also under the name of the European one: its places belong to one version
            disc.known(b"\x7fELF" + bytes(100))

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    @unittest.skipUnless(os.name == "nt", "Linux and macOS end only the parts of the setup")
    def test_an_editor_opened_after_a_setup_stays_open(self):
        for free in (False, True):
            code = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\ntogether.run([sys.executable,'-c','pass'])\n"
                    + "together.let_go()\n" * free + "print(subprocess.Popen([sys.executable,'-c','import time;time.sleep(4);print(1)']).pid,flush=True)")
            with self.subTest(free=free):  # the editor writes a line when nobody ends it
                said = subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.split()
                self.assertEqual(said[1:], ["1"] if free else [])

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)

    def test_vector_programs_are_found_in_the_boot_program(self):
        import vectors
        idle, end, jump, call, back, branch, stop = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0), (0x8000033C, 1 << 27)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (60, stop), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), ["0_0000.bin", "0_0020.bin", "0_0060.bin", "0_00B0.bin", "0_0100.bin", "0_01E8.bin"])
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        self.assertEqual(list(vectors.images(b"")), [])
        for rest in range(1, 4):  # a file whose size is no multiple of four
            self.assertEqual(dict(vectors.images(program + bytes(8 - len(program) % 8 + rest))), found)


if __name__ == "__main__":
    unittest.main()
