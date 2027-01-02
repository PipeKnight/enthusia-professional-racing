# Enthusia Professional Racing Recomp

An independent port of Enthusia Professional Racing (Konami, 2005) for PlayStation 2. It compiles the game on your computer from your
own disc and runs it in a window. It works with the US disc `SLUS-20967` and the European disc
`SLES-53125`, both in version 1.01 of the game. The current version of the port is [1.0.6](docs/RELEASE-1.0.6.md).

Finished versions are on the [Releases](https://github.com/PipeKnight/enthusia-professional-racing/releases) page. **The port has not been tested by hand yet**; the table below says what was tested and how.

No game data is included. You need an image of your own disc: `.iso`, or `.bin` with raw sectors.

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | One lap on each of the six courses that are open at first, a career race won, saved and still there after a restart, the first two stages of Driving Revolution |
| European disc | Menus in English, one lap of Rev City to the result table, a career saved and loaded after a restart. The other languages and courses were not tried |
| Setup | For 1.0.6 from the AppImage as an update over 1.0.5 with each disc, with memory card, quick saves and keys kept, and with a start with each setting for RecompLauncher; the Windows EXE only with a made-up disc on GitHub's Windows. For 1.0.5 from the AppImage as an update over 1.0.4 with each disc, and from the Windows EXE under Wine as an update over 1.0.4 with the US disc, with memory card, quick saves and changed keys kept. For 1.0.4 from the AppImage as an update over 1.0.3 with each disc, and from the Windows EXE under Wine as an update over 1.0.3 with the US disc, with memory card, quick saves and changed keys kept. For 1.0.3 from the AppImage as an update over 1.0.2 with each disc, with memory card and quick saves kept, from the Linux package with the European disc and a start with each setting for RecompLauncher, and from the Windows EXE under Wine with the US disc. For 1.0.2 from the AppImage as an update over 1.0.1 with the US disc, with memory card, quick save and changed keys kept, and from the Windows EXE under Wine in a folder with letters such as Ł and Ж. For 1.0.1 from the Linux package with the European disc, with a start with each setting for RecompLauncher, and from the AppImage as an update over 1.0.0 with the US disc, with memory card, quick save and changed keys kept. For 1.0.0 with each disc. The code of 0.1.3 with the US disc and only the programs that SteamOS has, but not on a real SteamOS |
| Speed | Measured at the start of a race with six cars, on Linux with a fast graphics card (RTX 4000 SFF Ada): four slow processor cores (E-cores at 3.5 GHz) hold 60 pictures a second up to 4x, two up to 2x. Weak graphics cards were not measured |
| Not tested by hand | Screen, sound from speakers, real controllers and wheels |
| Not tested on a real computer with a disc | A race on Windows, and macOS. On a Windows 11 PC the program set the European disc up and showed the language menu; nobody played there. The macOS package is only built, and tested with a made-up program |
| Not seen | The courses that are locked at first, later parts of the career, Driving Revolution from stage 3 on |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and [launcher features](docs/LAUNCHER.md) what
the RecompLauncher profile covers.

## Download and play

The game needs a graphics card with Direct3D 12 or Vulkan (on a Mac: Metal). On Windows, Intel graphics of the 4th Core generation (2013, such as HD Graphics 4400) and older have neither. There the game starts from 0.1.4 on, but the processor
has to draw the picture, and that is too slow to play.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `Enthusia-Windows-x64.exe`, or `Enthusia-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `Enthusia-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `Enthusia-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

Start it and choose your disc image. The first start builds the game, which took between 12 and 28 minutes in my tests on a busy computer
and needs about 390 MB, on Windows about 1 GB more for the tools. A Linux system without Clang, CMake, Ninja and the SDL2 development files,
such as SteamOS, downloads 320 MB of build tools into the data folder; they take 1.5 GB there and change nothing in the system. If the data
folder's path has characters such as `:` `,` `[` in it, the tools go to `~/.local/share/game-build-tools` instead, because CMake cannot work
from such a place. If something fails, the newest file in the folder `logs` says why. Later starts go straight to the game. Changing to the other edition builds it again.

**The data folder** holds everything of the game: memory card, keys, quick saves, logs, the build tools and the compiled game. Deleting it removes the game. The program says at the start where it is. From 1.0.3 on, the setup deletes
at its end what only it needed. On Windows the compiler stays, because the game compiles vector programs that turn up while you play; when the game has to be compiled again, after an update or for the other edition, the program says so
and downloads about 115 MB of build tools.

- **Windows, from 1.0.3 on:** the first start asks for the folder, shows the free space of the drive and suggests `EnthusiaRecomp` beside the program. If you have played an older version, its folder stays in use: `%LOCALAPPDATA%\EnthusiaRecomp`.
  To move it, hold Shift while you start the program, or start it with `--move`. A small file `EnthusiaRecomp.txt` in `%LOCALAPPDATA%` only notes the folder, so that a newer program finds it. `--where` lists where everything is.
- **Linux:** `~/.local/share/EnthusiaRecomp`.
- **macOS:** `~/Library/Application Support/EnthusiaRecomp`.
- **RecompLauncher** keeps it in `recompdata` inside the game's folder.

On Linux and macOS, `ENTHUSIA_DATA` or `--data-dir` names another folder.

- **Keyboard:** the arrow keys or W A S D accelerate, brake and steer, and move through the menus. Space is the handbrake, E and Q change gear, Left Shift is
  the clutch, C changes the view, V switches the driving display, Escape pauses. In the menus Enter chooses and Escape goes back. For reverse, also with
  automatic gears, stop, press Q (L2 on a controller) and accelerate; E (R2) goes back to first gear. These keys are new in 1.0.0; a
  `keys.ini` with changed keys stays as it is.
- **The first save:** the memory card is new, so the game asks whether to format it, with NO selected. Choose YES; this is needed only once.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, picture format, resolution, keys, quit. From 1.0.5 the resolutions 6x and 8x are remembered too; after a start that fails with them, the last choice from 1x to 4x counts again.
- Controllers are known by their model, from 0.1.4 on many more through the community's list. One that is not known joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys
  swaps them. If a pad has an X-input mode, that one is always known.
- **Steering with a controller:** the game itself ignores the first quarter of the left stick. F1, Sticks and triggers (from 1.0.3) sets the
  dead zone from 0 to 30 % and how directly the car follows, and where the triggers begin to press and are fully pressed. The default is the original.
- **Widescreen:** F1, Picture format (from 1.0.3) switches between 4:3 and 16:9 while you play and remembers the choice. `--widescreen`, or Picture format in
  RecompLauncher, starts with 16:9 whatever you chose there. It shows 16:9 with a third more to see at both sides, also for two
  players. The race display and the menus are stretched, because the game has them for 4:3 only. In some corners of Tsukuba the sun shines more brightly
  on the road than in 4:3. The default stays 4:3 as on the PS2.
- **60 Hz with the European disc:** `--refresh 60`, or Refresh rate in RecompLauncher. The disc's own 50 Hz stays the default. The game then runs like the US edition, at the right speed,
  and answers a button about 13 ms sooner. Career, records and settings on the memory card are shared. Replays and quick saves are kept apart, because they only fit the rate they were made at.
  With the same driving a car gets 1 to 2 % further than at 50 Hz, as with the US disc, so lap times of the two rates are not quite comparable.
- **Settings for the next start** (F1, from 1.0.3): controller layout, 60 Hz with the European disc, automatic resolution or 1x for slow computers, Direct3D 12 or Vulkan, simple presentation. They
  count when you start the game again. Full screen, F1 or F11, is remembered too. An option below, or a choice in RecompLauncher other than the first, wins over them.
- `--controls racing-triggers`, or Racing triggers in RecompLauncher, puts accelerator and brake on the triggers, over their whole way. From 1.0.3 they follow the game's own OPTION, KEY CONFIG,
  and turn pages in the menus as L2 and R2. While you drive, A shifts up and X down, LB is the clutch, RB the handbrake, B the driving display and Y the view. **To change gears with B and X**, give GAS to R2, BRAKE to L2, SHIFT UP to Circle and SHIFT DOWN to Square there, then choose SAVE in the same menu.
  All six buttons are free for the other actions then.
- `--controls wheel` is for a steering wheel. **Set it up** with F6, or F1, Steering wheel (from 1.0.3): the page lists every action of the game and asks for one after the other, or for a single line. Enter asks,
  Space skips, Delete empties a line. A third pedal works as the clutch. Before 1.0.3 the steps stood only in the window's title and left out the gears.
  Up to 1.0.3 the page could get stuck at "Wheel straight, let go of pedals and buttons" when a button is down all the time, for example with a gear lever.
  RecompLauncher and the program itself each remember their own layout. From 1.0.4 the game says when a wheel is plugged in and the layout is another one; F6 leads to the choice.
  Up to 1.0.5 the page took the place of the wheel at that moment as its centre: hold it straight when you start. From 1.0.6 the centre is the axis' own, and a shifted one that is already stored is put right.
  What you set up stands in `wheel.ini` in the data folder. Copy it to take it to another installation.
- **Display settings** (F1, from 1.0.3): window size, the full picture (off: half the lines, as on a television), VSync, less input lag, speed in the title. They count at once and are remembered.
  After 1.0.6 there are two more: VSync has a third kind, strict, for a system that still tears, and the logos and the opening film can be skipped (`--skip-intro` does the same).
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

The places in memory for the 16:9 view come from the widescreen patches by No.47, El_Patas and PeterDelta in
[pcsx2_patches](https://github.com/PCSX2/pcsx2_patches) (commit `57e7089511430020ad9a8b22c6d27a593057d50a`, taken on 27 December 2026). That project had no licence
file on that day. The third place, for the lower half with two players, is my addition.

The button layouts of controllers that SDL does not know come from the community's
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE).

The default keys that work as pedals only while a car is driven, the replacement of old default keys and the hint at the start come from my port of
[WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved); the correction for reads that the game gives up comes from my port of
[Rumble Racing](https://github.com/PipeKnight/rumble-racing). Both are MIT. How the setup finds
the vector programs in the boot program comes from my port of [Kaido Battle 2](https://github.com/PipeKnight/kaido-battle-2), also MIT.

The runtime and translator are [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp)
(MIT) by exoteric33 at a pinned revision, with the changes in [patches/](patches/order.txt), most of them shared with our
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
