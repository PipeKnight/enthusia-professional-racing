# Enthusia Professional Racing — native port (in development)

A static recompilation of Konami's 2005 PlayStation 2 racing game (US `SLUS-20967`).
There is no release, and nobody has played it yet; a test program has finished one race. [docs/STATUS.md](docs/STATUS.md) lists what has been
observed so far, and [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) lists what is still open.

The game program is translated on your own computer, from your own disc. This repository
contains no game code, assets, saves or captures; all of those stay in the ignored `local/`.

## Building (Linux, developers)

Needs Clang, CMake, Ninja, SDL2 development files, Git, curl and Python 3.

    python3 tools/disc.py DISC.iso            # identify a disc
    python3 tools/build.py DISC.iso           # translate and compile into local/
    python3 tools/probe.py DISC.iso boot      # run 600 frames and hash the captures

## Credits

The runtime and translator are [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp)
(MIT) at a pinned revision, with the changes in [patches/](patches/order.txt). The entry-point scanner
is fetched from [gt4-staticrecomp](https://github.com/AlexWooz/gt4-staticrecomp).

[phill6787's EnthusiaRecomp](https://github.com/phill6787/EnthusiaRecomp) documented the disc archive
layout, the wheel driver at boot and the course-loading stall. Its repository has no licence file, so
only those findings were used, not its code.
