This version of my independent port of Enthusia Professional Racing (Konami, 2005) can also be set up on Linux systems that come without build tools, such as SteamOS. I could not try a real SteamOS. If 0.1.2 already works for you, you do not need this version.

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the game's data folder, nothing in the system. Systems that have the tools use their own, as before.
- **When a setup fails:** the newest file in the `logs` folder now says why. On Linux, a start without RecompLauncher also shows a window with the error, on KDE too, and the disc can be chosen in a KDE window.
- **When a setup is closed early**, for example by a launcher, the parts it started end with it. Before, the game could go on preparing itself unseen for minutes.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **Wrong disc images:** on Windows the message now names the disc it found. Images in other forms, such as `.chd`, get a message that says what to do.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

**Coming from an earlier version:** the setup runs once more. Your memory card and your keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.3/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.3/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.3/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.3/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.3/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.3/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.3/README.md#download-and-play). Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 12 and 22 minutes in my tests on a busy computer. It needs about 390 MB, plus the build tools: about 1 GB on Windows, 1.5 GB on Linux if they are downloaded. Keep the disc image available for play.

### Driving

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate, confirm | Space | Cross |
| Brake | B | Square |
| Steer | A and D | left stick |
| Menus | arrow keys | D-pad |
| Start | Escape | Start |
| Quick menu | F1 | Select and Start together |
| Full screen | F11 | - |

For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. `--controls wheel` is for a steering wheel. It undoes the stick curve of the game, so that the car follows small movements of the wheel.

### What I tested

A test program pressed the buttons, on Linux and without a real screen.

- **Setup without build tools:** with only the programs that SteamOS has, on a Linux server and with the US disc, the whole setup finished. The game then started in a window with a saved career, on an NVIDIA card too, and the pictures look right. The build tools came from a copy there; I tested the download itself with my Initial D port, which uses the same files.
- **A system with its own tools:** nothing was downloaded, and the game drew the same pictures.
- **0.1.2:** setup from the US disc, and an update over 0.1.1 that kept the memory card and changed keys. Shortly before it, the setup from the European disc and a start without a sound driver. The game's own code has not changed since.
- **US disc, earlier versions:** one lap in Free Racing on each of the six courses that are open at first (Rev City, Marco Strada, Tsukuba, Speediapolis Ring, Mystic Caveway and Mirage Crossing), a race won in Enthusia Life and saved, and the first two stages of Driving Revolution.
- **European disc, 0.1.1:** the menus in English, one lap of Rev City to the results, and the start of a career, saved and loaded after a restart.
- **Controllers:** the racing trigger and wheel layouts, with virtual controllers, before 0.1.0.
- **Windows:** the program of 0.1.2 accepted both discs under Wine on Linux and began the setup. A whole setup and a start in full screen ran there with the files of 0.1.1. The program's window did not run.
- **Speed:** I measured the start of a race with six cars in 0.1.1, on Linux with a fast graphics card (RTX 4000 SFF Ada). Four slow processor cores hold 60 pictures a second up to 4x resolution, two up to 2x.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound from speakers, real controllers and wheels.
- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- On Linux, the setup can fail if the path of your data folder contains brackets of any kind, an apostrophe, `&`, a colon or a comma. The usual folder has none.
- Not tested on a real Windows computer or a Mac with a disc. Starting the game through RecompLauncher is untested too.
- On the European disc I have not tried French, German, Italian and Spanish, the other five courses, a finished career race or Driving Revolution.
- Not seen on either disc: the courses that are locked at first, later parts of Enthusia Life, Driving Revolution from stage 3 on, two players.
- Only one of the two editions stays set up. When you change to the other disc, the setup runs again.
- Force feedback is off.
- While you drive, the edge of the picture is darker and hazy, and this frame moves with the car. The game draws that itself; it is not a fault of the port.
- A course, car or mode I have not tried can stutter on first use while something new is compiled. Tsukuba still compiles one part.
- Weak graphics cards, whole races and other systems are not measured. Try 1x resolution in the F1 menu if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.3/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.3/docs/ACCEPTANCE.md)
