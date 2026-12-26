# Enthusia Professional Racing Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `6753caa7e348e86d3a47f1337602522bc476d17e`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


An independent port of Enthusia Professional Racing (Konami, 2005) for PlayStation 2. It compiles the game on your computer from your
own disc and runs it in a window. It works with the US disc `SLUS-20967` and the European disc
`SLES-53125`, both in version 1.01 of the game. The current version of the port is [0.1.3](docs/RELEASE-0.1.3.md).

Finished versions are on the [Releases](https://github.com/PipeKnight/enthusia-professional-racing/releases) page. **The port has not been tested by hand yet**; the table below says what was tested and how.

No game data is included. You need an image of your own disc: `.iso`, or `.bin` with raw sectors.

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | One lap on each of the six courses that are open at first, a career race won, saved and still there after a restart, the first two stages of Driving Revolution |
| European disc | Menus in English, one lap of Rev City to the result table, a career saved and loaded after a restart. The other languages and courses were not tried |
| Setup | From the Linux AppImage of 0.1.2 with the US disc, and with 0.1.3 as an update over 0.1.2 with memory card and keys kept. The European disc with an AppImage shortly before 0.1.2. The code of 0.1.3 with the US disc and only the programs that SteamOS has, but not on a real SteamOS. A start with each setting for RecompLauncher (0.1.0) |
| Speed | Measured at the start of a race with six cars, on Linux with a fast graphics card (RTX 4000 SFF Ada): four slow processor cores (E-cores at 3.5 GHz) hold 60 pictures a second up to 4x, two up to 2x. Weak graphics cards were not measured |
| Not tested by hand | Screen, sound from speakers, real controllers and wheels |
| Not tested on a real computer with a disc | Windows and macOS. Under Wine on Linux the Windows program accepts both discs, and its files set the game up and start it; its window did not run there. The macOS package is only built, and tested with a made-up program |
| Not seen | The courses that are locked at first, later parts of the career, Driving Revolution from stage 3 on |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and [launcher features](docs/LAUNCHER.md) what
the RecompLauncher profile covers.

## Download and play

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `Enthusia-Windows-x64.exe`, or `Enthusia-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `Enthusia-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `Enthusia-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

Start it and choose your disc image. The first start builds the game, which took between 12 and 22 minutes in my tests on a busy computer
and needs about 390 MB, on Windows about 1 GB more for the tools. A Linux system without Clang, CMake, Ninja and the SDL2 development files,
such as SteamOS, downloads 320 MB of build tools into the data folder; they take 1.5 GB there and change nothing in the system. If the data
folder's path has characters such as `:` `,` `[` in it, the tools go to `~/.local/share/game-build-tools` instead, because CMake cannot work
from such a place. If something fails, the newest file in the folder `logs` says why. Later starts go straight to the game. Changing to the other edition builds it again. Memory card, keys, quick saves and
logs are kept in the data folder: `%LOCALAPPDATA%\EnthusiaRecomp`, `~/.local/share/EnthusiaRecomp` or
`~/Library/Application Support/EnthusiaRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--controls wheel` is for a steering wheel.
- `--help` lists every option.

## Developing

```sh
python3 tools/disc.py IMAGE local/game                             # identify the disc, extract its boot program
python3 tools/build.py --entries tools/entries.txt                 # translate and build the runner in local/build
python3 tools/build.py --reuse --cpu avx2                          # another runner, in local/build-avx2
python3 tools/probe.py IMAGE boot                                  # run 600 frames without a window and hash the captures
python3 -m unittest discover -s tests
python3 tools/package.py                                           # packages for this system, in local/packages
```

For the Windows package see [docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md). Images, the boot program, generated code, saves and
captures stay under `local/`, outside Git.

## Credits

The [ps2nr](https://github.com/PipeKnight/ps2nr) runtime and translator adapt ps2-native-recomp
(MIT) by exoteric33 and the changes in [patches/](patches/order.txt), most of them shared with our
other PlayStation 2 projects. The `upstream-*.patch` files bring in later MIT commits by ripsnort, exoteric33, Stilgear and
AsuraSerph; each file names its commits. The list of entry points
in `tools/entries.txt` was made with the scanner of [gt4-staticrecomp](https://github.com/AlexWooz/gt4-staticrecomp).

[phill6787's EnthusiaRecomp](https://github.com/phill6787/EnthusiaRecomp) documented the disc archive
layout, the wheel driver at boot and the course-loading stall. Its repository, and
the related [EnthusiaRecomp by Lilicris12](https://github.com/Lilicris12/EnthusiaRecomp), had no licence file on
24 December 2026 (commits `94be569` and `23142f7`). No code from either is included here so far. The function list of
the first was compared with this translation and gave no entry point that the game refers to and this translation lacks.

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence.

The icon is the game's official cover art. It belongs to its owner, Konami, and is [not covered by the MIT licence](packaging/ICON.md).
