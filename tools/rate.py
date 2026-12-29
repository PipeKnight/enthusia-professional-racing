"""The European edition at 60 pictures a second.

That edition moves everything in steps of 1/50 s and asks for a 50 Hz picture, while the US one holds the same places with the numbers
for 60. The translated European game has both sets, see sixty-europe.txt. A word that the game leaves unused chooses between them, and
the runner sets it before the first instruction. The race then takes the same time as at 50.
"""
NUMBERS = {"SLES_531.25": "sixty-europe.txt"}  # for eerecomp --toggles
# For the runner's --patches: the choice; one number that is data; a 1 in 1250 of 2997 pictures, which are 25 a second at 59.94 Hz, for the films;
# and BESLES-53126 instead of 53125 at the head of a replay's folder on the memory card. A replay holds the player's input for each picture, so it
# fits only the rate it was made at. Each rate shows its own replays, and everything else on the card is shared.
SWITCH = {"SLES_531.25": "0 37E3F0 2 1\n0 382400 4 3C\n2 37E3F4 2 4E20BB5\n0 49C2EB 1 36\n0 49C313 1 36\n"}


def sixty(program, refresh):
    """The switch as text for --patches; empty when the game keeps the rate of its disc."""
    return SWITCH.get(program, "") if refresh == "60" else ""
