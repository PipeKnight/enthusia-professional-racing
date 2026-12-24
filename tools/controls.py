"""Controller settings that belong to this game."""

# Pressures on Cross (throttle) and Square (brake) that Enthusia answers to. It subtracts a rest value of 16 and gives
# full throttle at a quarter and full brake at half of the rest (code at 0x001466E8 to 0x0014683C in SLUS_209.67).
# The shared backend spreads the analog pedals of the racing layouts over these ranges; the classic layout ignores them.
PEDAL_RANGE = "17-76,17-136"


def environment(profile):
    """Runner settings for a layout: classic, racing-triggers or wheel."""
    env = {"PS2_PAD_PROFILE": profile}
    if profile != "classic":
        env["PS2_PAD_PEDAL_RANGE"] = PEDAL_RANGE
    return env
