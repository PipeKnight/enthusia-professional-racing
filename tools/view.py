"""The width of the game's 3D view.

The game keeps three views in a table: the whole screen, and the upper and lower half for two players. The third number of each is how much
the picture is squeezed sideways, 1.0 on every disc. With 0.75 the picture holds a third more to the left and right and has the right shape
on a 16:9 screen. The first two addresses of each edition come from the 16:9 patches by No.47, El_Patas and PeterDelta in
https://github.com/PCSX2/pcsx2_patches (SLUS-20967_81D233DC.pnach, SLES-53125_5C63B5AC.pnach); the third is the same place in the next row.
"""
import struct

VIEWS = {"SLUS_209.67": (0x383708, 0x383728, 0x383748), "SLES_531.25": (0x38DCB8, 0x38DCD8, 0x38DCF8)}
ORIGINAL, WIDE = 1.0, 0.75


def values(program, squeeze, place=1):
    """Lines for the runner's --patches, written again before every picture: a quick save made in the other format takes on this one."""
    number, = struct.unpack("<I", struct.pack("<f", squeeze))
    return "".join(f"{place} {address:x} 4 {number:x}\n" for address in VIEWS[program])


def both(program):
    """The lines for 4:3 (place 3) and for 16:9 (place 4). The runner takes those of the format that is shown, so the F1 menu can switch it."""
    return values(program, ORIGINAL, 3) + values(program, WIDE, 4)
