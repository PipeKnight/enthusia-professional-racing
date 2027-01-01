The game runs **faster in the rain**, and **6x and 8x** are still chosen at the next start.

### Changes since 1.0.4

- **Less work for the graphics card, most of all in the rain.** For a small picture that the game draws again each time, my port copied a large part of the graphics memory up to 230 times, without need. On my test card, one picture of Marco Strada in the rain now takes 23 ms of work instead of 34 at 6x, and 9 instead of 19 at 4x. Tsukuba in the dry gains less, Mystic Caveway nothing. What it brings on your computer depends on your graphics card.
- **6x and 8x stay chosen.** Until now they lasted only until you quit. If the game cannot start with them, the next start goes back to your last choice from 1x to 4x.
- **At 6x and 8x, moving things are no longer double** when "Full picture" is off in the F1 menu.

**After the update the setup runs once more** and takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.5/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.5/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.5/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.5/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.5/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.5/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, or Metal on a Mac. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.5/README.md#download-and-play). Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 12 minutes and an hour in my tests, the longest on a very busy computer. While it runs it needs about 390 MB, plus the build tools: about 1 GB on Windows, 1.5 GB on Linux if they are downloaded. Keep the disc image available for play.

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

Reverse works with automatic gears too: stop, press Q once and accelerate. Braking alone never drives backwards in this game. To change the other gears yourself, choose manual gears before a race. For analog triggers, choose the layout "Racing triggers" in the F1 menu under "Settings for the next start", or launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. `--controls wheel` is for a steering wheel. It undoes the stick curve of the game, so that the car follows small movements of the wheel.

### What I tested

A test program pressed the buttons and keys, on Linux and without a real screen. New for 1.0.5:

- **Less work for the card:** 156 pictures from two courses at 1x, 4x and 6x and two whole laps at 2x with the US disc on an NVIDIA card. Every picture is the same as with 1.0.4. The times come from a computer with other work and are good for a comparison only.
- **6x and 8x:** 6x chosen in F1 with real keys, kept after quitting and after a minute of play, back to 1x after a start that was cut off, and replaced by 3x.
- **Double pictures:** a race at 6x in the real window, before and after the change. 8x was only compared with 4x in stored pictures.
- **Stutter:** in five recorded laps, one on each of five courses, nothing had to be compiled while driving, with what the setup prepares.
- **The finished files:** 1.0.5 as an update over 1.0.4, with the Windows program under Wine (US disc) and with the AppImage on Linux (both discs). The memory card, changed keys and quick saves stayed. Then the first seconds of a race with real keys on the NVIDIA card, five recorded laps, and the steering wheel page with a virtual wheel.

From 1.0.4:

- **Steering wheel page:** 16 kinds of made-up wheels and pedals; with 1.0.3, 11 of them got stuck or were stored wrongly. In the real window a virtual wheel answered all 16 lines while one button was down the whole time, and then it drove in a race with the US disc.
- **Ghost car:** the start of a lap against a ghost with the European disc on an NVIDIA card (Linux), at 1x and 4x, before and after the change, and a whole lap at 2x.
- **Car selection:** 1,200 pictures in a row with the US disc, with the full picture on and off, and the swing of the camera on the same card at 4x.

From 1.0.3:

- **Steering wheel:** a virtual wheel answered all 16 questions in the real window, the settings were there after a restart in full screen, and then it drove in a race with the US disc: half and full pedals, both directions, gears, handbrake and clutch.
- **Full lock:** the angle of the front wheels measured at a standstill and at 27, 50 and 80 mph with the US disc, and both wheels after a quick save from an earlier version.
- **Sharper picture:** races with both discs, the options menu and the logos, at 1x and 3x, and a quick save and load. The switch in F1 with real keys in a race on Linux and at the start of the game with the Windows program under Wine; it was still off at the next start.
- **The finished files:** a whole setup with the Windows program under Wine (US disc), and one from the Linux package with the European disc; a start with every setting for RecompLauncher.
- **The folder on Windows:** the windows for choosing and moving it, with a made-up game under Wine and on GitHub's Windows, where the program also fetched its real build tools and deleted the unneeded ones. I have not moved a real installation yet.
- **Picture format in F1:** switched to 16:9 and back in a race with the European disc, drawn by a graphics card and by the processor, in a window, in one resized by hand and in full screen. The choice was there again at the next start. A race without it gives the same pictures and the same sound as before.

From 1.0.2:

- **60 Hz with the European disc:** the same recorded inputs put the car in the same place as on the US disc, in 1,801 pictures of a drive in Rev City and 1,798 of the first stage of Driving Revolution, with the same score. The race clock, the length and pitch of the sound and the opening film were measured at both rates. A whole lap against a ghost, the start of a race for two players and a career saved at one rate and loaded at the other.
- **With 60 Hz off:** a race with the European disc gives the same pictures and the same sound as before.

From the earlier versions:

- **Start error on Windows (1.0.1):** with every build a Windows machine at GitHub starts the real program in four ways, two of them with an unusable input, and checks what it hands on.
- **Keys:** each new key in a race, the pause menu and the options menu with the US disc, and the reverse gear. With the European disc accelerator, brake, steering, handbrake and the pause menu.
- **Windows:** the EXE accepted both discs under Wine on Linux, refused another game's disc and a file that is no disc, and began both setups, again with 1.0.5. On a real Windows 11 PC I had set up 0.1.3 with the European disc and seen it start up to the language menu.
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
- When the ghost car covers your own car, just after the start, the orange strip at the bottom of the screen is missing for a moment. With "Full picture" off in the F1 menu it stays.
- The resolutions 6x and 8x need a very fast graphics card. If the game slows down, 4x is the better choice.
- While you drive, the edge of the picture is darker and hazy, and this frame moves with the car. The game draws that itself; it is not a fault of the port.
- A course, car or mode I have not tried can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/enthusia-professional-racing/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owner, Konami, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.5/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.5/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.5/docs/ACCEPTANCE.md)
