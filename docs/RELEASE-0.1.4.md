This version of my independent port of Enthusia Professional Racing (Konami, 2005) shortens the slow seconds with the sun in view, knows many more controllers, and adds a 16:9 view and a smaller dead zone for the left stick. Several of these changes come from your reports. Thank you.

- **Sun in the picture:** the game checks in every picture whether something hides the sun, and the program waited for the graphics card each time. It no longer waits there, so the slow seconds with the sun in view get shorter, most of all at high resolutions. I measured this on one NVIDIA card with Vulkan.
- **Controllers:** many more models get their right button layout at once, from the list that the community keeps. One that is not on the list is no longer ignored: press a button on it and it joins. If its buttons are in the wrong places, swap them under F1, Change keys.
- **Lost controllers:** one that was unplugged or fell asleep comes back to the same player. F1, Change keys, Gamepad buttons has a new last line that swaps the players.
- **Steering:** the game ignores the first quarter of the left stick. F1 has a new line, Left stick, with a small dead zone or direct steering. The default stays as on the PS2.
- **Widescreen:** `--widescreen`, or Picture format in RecompLauncher, shows 16:9 with more to see at both sides, also for two players. The race display and the menus are stretched. It is off by default.
- **Windows without a usable graphics card:** on a computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, the program no longer uses the Windows driver it crashed in. The processor draws instead, and a note over the picture says so. That is too slow to play. I could not try such a computer.
- **RecompLauncher on Windows:** no empty console window stays beside the game. It can still flash for a moment.
- **Folder names on Linux:** the setup now works in folders with brackets, an apostrophe, `&`, a colon or a comma in their path. A semicolon still does not work.
- **Saving:** the game copies the memory card in small parts before it writes the file. Before, it copied all of it at once about a second after a save, which can be a short hitch on a slow computer.
- **Log:** a second that runs too slowly leaves a line that says how long the program waited for the graphics card's values. If the game slows down for you, please send the log.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

**Coming from an earlier version:** the setup runs once more. Your memory card and your keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.4/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.4/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.4/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.4/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.4/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v0.1.4/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, or Metal on a Mac. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.4/README.md#download-and-play). Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 12 and 28 minutes in my tests, the longest on a very busy computer. It needs about 390 MB, plus the build tools: about 1 GB on Windows, 1.5 GB on Linux if they are downloaded. Keep the disc image available for play.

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

- **Setup:** from a Linux package with each of the two discs, and with the AppImage as an update over 0.1.3 (US disc) that kept the memory card and changed keys. After the update the game started and loaded the saved career. With the US disc it also started once with every setting for RecompLauncher.
- **Windows:** the EXE accepted both discs under Wine on Linux, refused another game's disc and a file that is no disc, and began both setups. On a real Windows 11 PC I had set up 0.1.3 with the European disc and seen it start up to the language menu.
- **Sun:** 560 pictures from five laps on the US disc and 300 from a drive on the European one are the same as with the old wait. In short runs in turn at 4x, a picture with the sun in it took 31 ms instead of 54 on a busy computer, and one without it 23 instead of 24. Only the comparison counts there, not the times.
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
- A course, car or mode I have not tried can stutter on first use while something new is compiled. Tsukuba still compiles one part.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.4/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v0.1.4/docs/ACCEPTANCE.md)
