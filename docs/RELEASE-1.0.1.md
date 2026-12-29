On Windows, if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.

This update fixes a **Windows start error**: with 1.0.0 the game may not start from RecompLauncher and say "[WinError 50] The request is not supported". If you play Enthusia on Windows, please take it.

### Changes since 1.0.0

- **Windows:** the game now starts from RecompLauncher on computers where it stopped with "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid" after a finished setup. The mistake was in my own start program. I'm sorry about that.
- **Less stutter:** the setup now also prepares parts of the game that it only met during some races before. In the races I recorded in Rev City and at Tsukuba, nothing had to be compiled while driving any more; with 1.0.0 it was one part each.

**After the update the setup runs once more** and takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

Nobody has yet tried the whole way from RecompLauncher into the game on a Windows computer that showed this error. Without a game, GitHub's Windows machines showed it with the old start program of Kaido Racer, which works the same way, and no longer with the new one. If the game still doesn't start for you, please tell me.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.1/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.1/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.1/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.1/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.1/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.1/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, or Metal on a Mac. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.1/README.md#download-and-play). Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 12 and 28 minutes in my tests, the longest on a very busy computer. It needs about 390 MB, plus the build tools: about 1 GB on Windows, 1.5 GB on Linux if they are downloaded. Keep the disc image available for play.

### Driving

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate | Up or W | Cross |
| Brake | Down or S | Square |
| Steer | Left and Right, or A and D | left stick |
| Handbrake | Space | R1 |
| Gear up, gear down | E, Q | R2, L2 |
| Reverse, forwards again | when the car stands: Q, E | L2, R2 |
| Clutch | Left Shift | L1 |
| Change the view | C | Triangle |
| Driving display on or off | V | Circle |
| Pause | Escape or P | Start |
| Menus: move, choose, back | arrow keys or W A S D, Enter, Escape or C | D-pad, Cross, Triangle |
| Quick menu | F1 | Select and Start together |
| Full screen | F11 | - |

Reverse works with automatic gears too: stop, press Q once and accelerate. Braking alone never drives backwards in this game. To change the other gears yourself, choose manual gears before a race. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. `--controls wheel` is for a steering wheel. It undoes the stick curve of the game, so that the car follows small movements of the wheel.

### What I tested

A test program pressed the buttons and keys, on Linux and without a real screen. New for 1.0.1:

- **Start error:** with every build a Windows machine at GitHub starts the real program in four ways, two of them with an unusable input, and checks what it hands on. A small stand-in takes the place of the game.
- **Setup:** with each of the two discs, and eleven drives and menus with the same pictures as with 1.0.0.

From the earlier versions:

- **Setup:** from the Linux package with each of the two discs, and with the AppImage as an update over 0.1.4 (US disc) that kept the memory card, a quick save and changed keys.
- **Keys:** each new key in a race, the pause menu and the options menu with the US disc, and the reverse gear. With the European disc accelerator, brake, steering, handbrake and the pause menu.
- **Windows:** the EXE accepted both discs under Wine on Linux, refused another game's disc and a file that is no disc, and began both setups. On a real Windows 11 PC I had set up 0.1.3 with the European disc and seen it start up to the language menu.
- **Sun:** pictures from three drives on the US disc and one on the European disc are the same as without the change for quick saves.
- **Controllers:** virtual ones only, among them all 71 models of 8BitDo from the list, two of the same model together, and one that was unplugged in a race.
- **Widescreen:** one lap on each of the six courses that are open at first, a replay, the two other cameras and a race for two players with the US disc, and the start in Rev City with the European one. Nothing was missing at the edges.
- **No usable graphics card:** on Linux without a driver and with one that only runs on the processor, and on one of GitHub's Windows machines.
- **Earlier versions:** a race won in Enthusia Life and saved, and the first two stages of Driving Revolution with the US disc; a career saved and loaded after a restart with the European one.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Not tested by hand: the picture on a real screen, sound from speakers, real controllers and wheels.
- I have not driven a race on a real Windows computer, and not tried a Mac with a disc, a real SteamOS or AMD and Intel graphics cards. If something goes wrong for you there, please send me the newest file from the `logs` folder.
- If the game slows down, try a lower resolution in the F1 menu. Weak graphics cards and whole races are not measured.
- With 16:9, the sun shines more brightly on the road in some corners of Tsukuba.
- On the European disc I have not tried French, German, Italian and Spanish, the other five courses, a finished career race or Driving Revolution.
- Not seen on either disc: the courses that are locked at first, later parts of Enthusia Life, Driving Revolution from stage 3 on.
- Only one of the two editions stays set up. When you change to the other disc, the setup runs again.
- Force feedback is off.
- While you drive, the edge of the picture is darker and hazy, and this frame moves with the car. The game draws that itself; it is not a fault of the port.
- A course, car or mode I have not tried can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.1/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.1/docs/ACCEPTANCE.md)
