This version can run the **European disc at 60 Hz**. It is off until you choose it. With the US disc nothing changes, because it always runs at 60.

### Changes since 1.0.1

- **60 Hz for the European disc:** choose Refresh rate, 60 Hz, in RecompLauncher, or start with `--refresh 60`. The game shows 60 instead of 50 pictures a second at the right speed, and your inputs reach the picture a little sooner. Without it the disc runs at its own 50 Hz as before.
  - Your memory card works at both rates.
  - **Replays and ghosts belong to the rate they were saved at.** The game seems to store what you did in each picture, so a replay does not play back the same way at the other rate. The lists in the game show only those of the rate you are playing at; the others stay on the card.
  - Quick saves are separate for each rate too.
  - With the same driving a car gets 1 to 2 % further than at 50 Hz, as on the US disc, so lap times of the two rates are not quite comparable.
- **A second start:** starting the game again while it runs no longer waits without a word. It says that the game is already running.
- **Setup:** it now shows progress in its long steps too, such as the races that it plays unseen, so it no longer looks as if it hangs.
- **Folder names on Windows:** letters that the old code page of your Windows lacks, such as Ł or И in a user's name, no longer stop the setup.
- **A closed setup** no longer leaves a compiler running in the background on Linux and macOS.
- **Older shader compiler on Windows:** if Direct3D 12 falls back to the older FXC compiler, the start now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.

**After the update the setup runs once more** and takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.2/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.2/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.2/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.2/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.2/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.2/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, or Metal on a Mac. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.2/README.md#download-and-play). Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 12 and 28 minutes in my tests, the longest on a very busy computer. It needs about 390 MB, plus the build tools: about 1 GB on Windows, 1.5 GB on Linux if they are downloaded. Keep the disc image available for play.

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

A test program pressed the buttons and keys, on Linux and without a real screen. New for 1.0.2:

- **60 Hz with the European disc:** the same recorded inputs put the car in the same place as on the US disc, in 1,801 pictures of a drive in Rev City and 1,798 of the first stage of Driving Revolution, with the same score. The race clock, the length and pitch of the sound and the opening film were measured at both rates. A whole lap against a ghost, the start of a race for two players and a career saved at one rate and loaded at the other.
- **With 60 Hz off:** a race with the European disc gives the same pictures and the same sound as before.

From the earlier versions:

- **Start error on Windows (1.0.1):** with every build a Windows machine at GitHub starts the real program in four ways, two of them with an unusable input, and checks what it hands on.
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
- **60 Hz on a weak computer is not measured.** It needs a fifth more pictures in the same time than 50 Hz. If the game slows down with it, try a lower resolution or go back to 50 Hz.
- At 60 Hz the pictures behind the menus change a little faster than at 50.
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

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.2/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.2/docs/ACCEPTANCE.md)
