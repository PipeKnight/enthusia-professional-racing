"""Controller settings that belong to this game."""

# Pressures on Cross (throttle) and Square (brake) that Enthusia answers to. It subtracts a rest value of 16 and gives
# full throttle at a quarter and full brake at half of the rest (code at 0x001466E8 to 0x0014683C in SLUS_209.67).
# The shared backend spreads the analog pedals of the racing layouts over these ranges; the classic layout ignores them.
PEDAL_RANGE = "17-76,17-136"

# The game ignores the first 34 of 127 steps of the left stick and squares the rest (code at 0x00146540 to 0x001466F8). That suits
# a thumb; on a wheel the first quarter would do nothing. The backend undoes it for the wheel layout. Pads stay as on the PS2, unless the
# player picks a smaller dead zone under F1, Sticks and triggers, which the backend offers because it gets these two numbers.
STICK_CURVE = "34,2"


# Where the game keeps the buttons that KEY CONFIG gives to GAS and BRAKE, and how far on those of player 2 are. The function that turns a controller into
# the driving of a car (DRIVING in build.py) hands the table to its reader at 0x124480. Each is a word, the number of the button from 1 (Select) to 16 (Square).
# With the racing triggers these two follow the menu, and in menus the triggers are L2 and R2.
PEDALS = {"SLUS_209.67": "377D8C,377D90,FC", "SLES_531.25": "381B8C,381B90,FC"}


def environment(profile, program=None):
    """Runner settings for a layout: classic, racing-triggers or wheel."""
    # The game never pauses for a lost controller. Without the empty moment it can be driven again sooner when the controller is back.
    env = {"PS2_PAD_PROFILE": profile, "PS2_PAD_EMPTY": "0"}
    if profile != "classic":
        env["PS2_PAD_PEDAL_RANGE"] = PEDAL_RANGE
    if profile == "racing-triggers" and program in PEDALS:
        env["PS2_PAD_PEDALS"] = PEDALS[program]
    env["PS2_PAD_WHEEL_CURVE" if profile == "wheel" else "PS2_PAD_STICK_CURVE"] = STICK_CURVE
    return env
