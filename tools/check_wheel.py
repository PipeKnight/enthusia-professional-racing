"""Turn a virtual steering wheel in the running game and list the steering the game stores, with and without the wheel curve.

The wheel goes through the window code (host/wheel.hpp) and the PS2 pad protocol like a real one. Needs a checkpoint in which a car
can be driven. The game keeps the steering as a signed byte, -127 to 127, at 0x00376F08 (SLUS_209.67).
"""
import argparse
import ctypes
from pathlib import Path
import re
import subprocess
import sys

import controls

ROOT = Path(__file__).resolve().parents[1]
HOLD = 80
TURNS = [0, 2, 5, 10, 25, 50, 75, 100, 0, -2, -5, -10, -25, -50, -75, -100, 0]  # per cent of full lock, right is positive


class Desc(ctypes.Structure):  # SDL_VirtualJoystickDesc
    _fields_ = [(n, ctypes.c_uint16) for n in ("version", "type", "naxes", "nbuttons", "nhats", "vendor", "product", "padding")] + [
        ("button_mask", ctypes.c_uint32), ("axis_mask", ctypes.c_uint32), ("name", ctypes.c_char_p)] + [
        (n, ctypes.c_void_p) for n in ("userdata", "update", "player", "rumble", "triggers", "led", "effect")]


def device_id():
    """The name under which the backend stores its own first virtual controller (plug_virtual in host/window.cpp)."""
    sdl = ctypes.CDLL("libSDL2-2.0.so.0")
    sdl.SDL_JoystickGetDeviceGUID.restype = guid_type = type("GUID", (ctypes.Structure,), {"_fields_": [("data", ctypes.c_uint8 * 16)]})
    sdl.SDL_JoystickGetGUIDString.argtypes = [guid_type, ctypes.c_char_p, ctypes.c_int]
    if sdl.SDL_Init(0x200):
        raise SystemExit("SDL has no joysticks here")
    desc = Desc(version=1, type=1, naxes=6, nbuttons=15, name=b"ps2run virtual controller 0")
    index = sdl.SDL_JoystickAttachVirtualEx(ctypes.byref(desc))
    if index < 0:
        raise SystemExit("SDL cannot attach a virtual controller")
    text = ctypes.create_string_buffer(33)
    sdl.SDL_JoystickGetGUIDString(sdl.SDL_JoystickGetDeviceGUID(index), text, 33)
    sdl.SDL_Quit()
    return text.value.decode() + "-0"


def turning(start):
    """A pad script that plugs in a controller and holds its left stick (or the wheel) at each of the TURNS."""
    first = start + 12
    return "\n".join([f"{start + 2} plug 0", *(f"{first + i * HOLD} axis 0 leftx {round(32767 * turn / 100)} {HOLD}" for i, turn in enumerate(TURNS) if turn)]) + "\n"


def steering(args, name, pad, env, *options):
    """Plays the pad script from the checkpoint and returns the steering that the game stored during each turn."""
    first = args.start + 12
    command = [sys.executable, "-B", ROOT / "tools/probe.py", args.disc, name, "--work", args.work, "--build", args.build, "--resume", args.checkpoint,
               "--every", "100000", "--frames", first + len(TURNS) * HOLD, "--timeout", "900", *options, "--window"]
    for key, value in {**env, "PS2_PAD_SCRIPT": pad, "PS2_PAD_LOG": "1", "PS2_WATCH": "376F08,8"}.items():
        command += ["--env", f"{key}={value}"]
    subprocess.run([*map(str, command)], check=True)
    stored = {}
    for frame, value in re.findall(r"\[watch\] frame (\d+): write 00376F08 = ([0-9A-F]+)",
                                   (args.work / "probes" / name / "boot.log").read_text(errors="replace")):
        low = int(value, 16) & 255
        stored[int(frame)] = low - 256 if low > 127 else low
    return [sorted({v for f, v in stored.items() if first + i * HOLD + HOLD - 20 <= f < first + (i + 1) * HOLD - 4}) for i in range(len(TURNS))]


def table(heads, columns):
    print("".join(f"{head:>{24 if i else 0}}" if i else f"{head:24}" for i, head in enumerate(heads)) + "   (% of the game's 127)")
    for turn, *row in zip(TURNS, *columns):
        print(f"{turn:<24}" + "".join(f"{' to '.join(str(round(100 * v / 127)) for v in dict.fromkeys((c[0], c[-1]))) if c else 'nothing':>24}" for c in row))


def arguments(text, name):
    parser = argparse.ArgumentParser(description=text)
    parser.add_argument("disc", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--start", type=int, required=True, help="frame of the checkpoint")
    parser.add_argument("--name", default=name)
    parser.add_argument("--work", type=Path, default=ROOT / "local", help="folder with the runner, its game folder and the output")
    parser.add_argument("--build", default="build")
    args = parser.parse_args()
    args.work = args.work.resolve()
    return args


def main():
    args = arguments(__doc__, "wheel")
    pad, wheel = args.work / f"{args.name}.pad", args.work / f"{args.name}.ini"
    pad.write_text(turning(args.start))
    me = device_id()  # left, right, throttle, brake: device, axis, value at rest, value at the end; no buttons, no dead zone
    wheel.write_text("wheel-v1 0 100\n" + f"{me} 0 0 -32768\n{me} 0 0 32767\n{me} 5 -32768 32767\n{me} 4 -32768 32767\n" + "- -1 0 0\n" * 5)
    curve = controls.environment("wheel")
    plain = {name: value for name, value in curve.items() if name != "PS2_PAD_WHEEL_CURVE"}
    table(("wheel, % of full lock", "without curve", "with curve"),
          [steering(args, f"{args.name}-{title}", pad, env, "--wheel", wheel) for title, env in (("plain", plain), ("curve", curve))])


if __name__ == "__main__":
    main()
