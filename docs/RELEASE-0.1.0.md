This is the first public build of my independent port of Enthusia Professional Racing (Konami, 2005). It needs your own **US PS2 disc image (SLUS-20967, version 1.01)**, as `.iso` or as `.bin` with raw sectors. The European edition (SLES-53125) and other editions are not accepted. No game files or BIOS are included.

A test program pressed the buttons, on Linux and without a screen. **Nobody has played this version by hand yet.**

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.0/Enthusia-Windows-x64.exe), run it and select the disc image. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage, or extract the tarball and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy Enthusia to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.0/README.md#download-and-play). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. That took under ten minutes in my test and can take longer on a slower computer. It needs about 350 MB, on Windows about 1 GB more for the tools. Keep the disc image available for play.

### Driving

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate, confirm | Space | Cross |
| Brake | B | Square |
| Steer | A and D | left stick |
| Menus | arrow keys | D-pad |
| Start | Escape | Start |
| Quick menu | F1 | Select and Start together |

For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. `--controls wheel` is for a steering wheel. It undoes the stick curve of the game, so that the car follows small movements of the wheel.

### What I tested

- One lap in Free Racing on each of the six courses that are open at first: Rev City, Marco Strada, Tsukuba, Speediapolis Ring, Mystic Caveway and Mirage Crossing.
- A race won in Enthusia Life and saved. The result was still there after a restart.
- The first two stages of Driving Revolution.
- The racing trigger and wheel layouts, with virtual controllers.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from a disc image with the AppImage and started it with every setting that the RecompLauncher profile offers.

### Known limits

- Not tested by hand: the picture on a real screen, sound from speakers, real controllers and wheels.
- Not tested with a disc: Windows and macOS. There the packages were only built, and tested with a made-up program. Starting the game through RecompLauncher is untested too.
- Not seen: the courses that are locked at first, later parts of Enthusia Life, Driving Revolution from stage 3 on, two players.
- Force feedback is off.
- While you drive, the edge of the picture is darker and hazy, and this frame moves with the car. The game draws that itself; it is not a fault of the port.
- Things that move fast can have double edges, because the window mixes two pictures like the game's TV output.
- A course, car or mode I have not tried can stutter on first use while something new is compiled. Try 1x resolution if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.0/docs/ACCEPTANCE.md)
