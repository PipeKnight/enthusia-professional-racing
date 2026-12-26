"""Move the left stick of a virtual controller in the running game and list the steering the game stores, for each choice of F1, Left stick.

Like check_wheel.py: the stick goes through the window code and the PS2 pad protocol, from a checkpoint in which a car can be driven.
The first column is the program without this game's numbers, the way every release up to 0.1.3 worked; "original" has to be the same.
"""
import controls
from check_wheel import arguments, steering, table, turning


def main():
    args = arguments(__doc__, "stick")
    pad = args.work / f"{args.name}.pad"
    pad.write_text(turning(args.start))
    known = controls.environment("classic")
    columns = [steering(args, f"{args.name}-before", pad, {"PS2_PAD_PROFILE": "classic"})]
    for feel in ("original", "small", "direct"):
        keys = args.work / f"{args.name}-{feel}.ini"
        keys.write_text(f"left_stick = {feel}\n")
        columns.append(steering(args, f"{args.name}-{feel}", pad, {**known, "PS2_KEYS": keys}))
    table(("stick, % of its way", "before", "original", "small dead zone", "direct"), columns)
    if columns[0] != columns[1]:
        raise SystemExit("The default setting changes the steering")


if __name__ == "__main__":
    main()
