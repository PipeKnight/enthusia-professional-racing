"""Choices from the F1 menu, "Settings for the next start". They stand in keys.ini as lines start_...; a launch option wins over them."""
import re
import sys

GRAPHICS = [("auto", "automatic"), *([("dx12", "Direct3D 12")] if sys.platform == "win32" else []), *([] if sys.platform == "darwin" else [("vulkan", "Vulkan")]), ("software", "processor only, slow")]
# line in keys.ini, option, label, choices as (value, text); the first one is the default
SETTINGS = [
    ("start_fullscreen", "fullscreen", "Full screen", [("off", "off"), ("on", "on")]),
    ("start_controls", "controls", "Controller layout", [("classic", "Classic"), ("racing-triggers", "Racing triggers"), ("wheel", "Steering wheel")]),
    ("start_wheel", "wheel_type", "Wheel turns", [("pro", "up to 900 degrees"), ("force", "about 200 degrees"), ("stick", "as a controller's stick")]),
    ("start_refresh", "refresh", "Pictures a second", [("disc", "50 as on the disc"), ("60", "60")]),
    ("start_resolution", "scale", "Internal scale", [("menu", "as set in this menu"), ("auto", "automatic, 2x or 1x"), ("low-spec", "1x for slow computers")]),
    ("start_graphics", "api", "Graphics", GRAPHICS),
    ("start_presentation", "presentation", "Presentation", [("standard", "standard"), ("sdl", "simple (SDL)")]),
]


def read(path):
    """The valid choices in keys.ini. As in the game the last line of a name counts."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    found = {}
    for name, value in re.findall(r"^[ \t]*(start_\w+)[ \t]*=[ \t]*(\S*)[ \t]*\r?$", text, re.MULTILINE | re.IGNORECASE):
        found[name.lower()] = value.lower()
    return {key: found[key] for key, _, _, choices in SETTINGS if found.get(key) in [v for v, _ in choices]}


def choose(args):
    """Fills in the options that were not given and remembers which were."""
    stored = read(args.data_dir / "keys.ini")
    args.start = {}
    for key, option, _, choices in SETTINGS:
        given = getattr(args, option)
        fixed = given not in (None, False)
        following = stored.get(key, choices[0][0])
        if not fixed:
            value = {"on": True, "off": False, "menu": None}.get(following, following)
            setattr(args, option, value)
        used = {True: "on", False: "off", None: "menu"}.get(getattr(args, option), getattr(args, option))
        args.start[key] = (used if used in [v for v, _ in choices] else choices[0][0], following, fixed)


def describe(args, sixty):
    """For the menu, in the form of host/start_settings.hpp. `sixty`: this disc has a choice of the picture rate."""
    return ";".join("|".join([key, label, *(f"{value}={text}" for value, text in choices), f"@used={args.start[key][0]}", f"@next={args.start[key][1]}", *(["@fixed"] if args.start[key][2] else [])])
                    for key, _, label, choices in SETTINGS if key != "start_refresh" or sixty)
