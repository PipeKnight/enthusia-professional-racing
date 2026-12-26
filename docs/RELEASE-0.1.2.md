This version of my independent port of Enthusia Professional Racing (Konami, 2005) shows its first picture sooner and also starts on computers without working sound.

- **Shorter black window at the first start:** the setup now also prepares the graphics card. On my busy test computer the first picture came after 3 to 4 seconds instead of 30. The setup itself takes about half a minute longer for that. I have only seen this on Linux with an NVIDIA card.
- **Starts without sound:** on a computer without a working sound driver, 0.1.1 stopped at once. Now the game runs without sound there. Without sound a game could also run a little too fast; I corrected that too, but measured it only in my Battle Gear 3 port.
- **Slow starts on Linux with an NVIDIA card:** sometimes the graphics driver takes data far too slowly, and the game stays slow until you restart it. The game now notices this in more cases, also for textures, and takes another way. I have not measured how fast a race runs after such a change.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

**Coming from 0.1.1 or 0.1.0:** the setup runs once more. Your memory card and your keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.2/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.2/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.2/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.2/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.2/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.2/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.2/README.md#download-and-play). Windows downloads its tools on first use. Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 14 and 22 minutes in my tests on a busy computer. It needs about 350 MB, on Windows about 1 GB more for the tools. Keep the disc image available for play.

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

- **Shortly before this version:** setup from the US disc and from the European disc, and a start with a saved career on each. An update over 0.1.1 kept the memory card and changed keys. The game also started without a sound driver. The last two changes, for textures and for the first start, came after that. With them I repeated the setup from the US disc, on a system without a usable graphics card, and it finished.
- **Racing with the drawing code of this version:** the start of the race in Rev City at 1x and 2x, with the same pictures as before, also when I slowed the graphics card down on purpose.
- **US disc, earlier versions:** one lap in Free Racing on each of the six courses that are open at first (Rev City, Marco Strada, Tsukuba, Speediapolis Ring, Mystic Caveway and Mirage Crossing), a race won in Enthusia Life and saved, and the first two stages of Driving Revolution.
- **European disc, 0.1.1:** the menus in English, one lap of Rev City to the results, and the start of a career, saved and loaded after a restart.
- **Controllers:** the racing trigger and wheel layouts, with virtual controllers, before 0.1.0.
- **Windows:** the files of 0.1.1 set the US disc up and started it in full screen under Wine on Linux. The launcher window itself did not run there. I did not repeat this for 0.1.2.
- **Speed:** I measured the start of a race with six cars in 0.1.1, on Linux with a fast graphics card (RTX 4000 SFF Ada). Four slow processor cores hold 60 pictures a second up to 4x resolution, two up to 2x.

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
- Weak graphics cards, whole races and other systems are not measured. Try 1x resolution in the F1 menu if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.2/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.2/docs/ACCEPTANCE.md)
