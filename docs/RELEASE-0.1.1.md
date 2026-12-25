This version of my independent port of Enthusia Professional Racing (Konami, 2005) also takes the European disc and shows fast cars sharp.

- **European disc:** the PAL edition works too, at its own 50 pictures a second.
- **Sharp picture in motion:** cars and other things that move fast show once. In 0.1.0 they had double edges.
- **Fewer waits while driving:** the setup now also prepares the start of a night race in the rain and of a dirt race, so the game compiles less while you play. The setup takes a few minutes longer for that.
- **Full screen on small Linux systems:** without a window manager most of the picture was cut off. Now it fills the screen.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

**Coming from 0.1.0:** the setup runs once more. Your memory card and your keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.1/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.1/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.1/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.1/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.1/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.1/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.1/README.md#download-and-play). Windows downloads its tools on first use. Setup compiles the game on your computer and plays the start of three races to prepare them. That took about a quarter of an hour in my tests on a busy computer. It needs about 350 MB, on Windows about 1 GB more for the tools. Keep the disc image available for play.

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

- **US disc:** one lap in Free Racing on each of the six courses that are open at first (Rev City, Marco Strada, Tsukuba, Speediapolis Ring, Mystic Caveway and Mirage Crossing), a race won in Enthusia Life and saved, and the first two stages of Driving Revolution. That was before 0.1.0. For this version I repeated the laps on Tsukuba and Marco Strada, with the same pictures.
- **European disc:** the menus in English, one lap of Rev City to the results, and the start of a career, saved and loaded after a restart.
- **Picture:** passing cars with and without the change, on both discs; full screen and F11 during a race, with and without a window manager.
- **Controllers:** the racing trigger and wheel layouts, with virtual controllers, before 0.1.0.
- **Windows:** the files of the package set the US disc up and start it in full screen under Wine on Linux. The launcher window itself did not run there.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound from speakers, real controllers and wheels.
- Not tested on a real Windows computer or a Mac with a disc. Starting the game through RecompLauncher is untested too.
- On the European disc I have not tried French, German, Italian and Spanish, the other five courses, a finished career race or Driving Revolution.
- Not seen on either disc: the courses that are locked at first, later parts of Enthusia Life, Driving Revolution from stage 3 on, two players.
- Only one of the two editions stays set up. When you change to the other disc, the setup runs again.
- Force feedback is off.
- While you drive, the edge of the picture is darker and hazy, and this frame moves with the car. The game draws that itself; it is not a fault of the port.
- A course, car or mode I have not tried can stutter on first use while something new is compiled. Tsukuba still compiles one part.
- I am still measuring how fast a computer has to be. Try 1x resolution in the F1 menu if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.1/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.1/docs/ACCEPTANCE.md)
