The picture is **sharper**, a **steering wheel** turns the front wheels all the way at any speed, and the **F1 menu** now has most settings, 16:9 among them.

### Changes since 1.0.2

- **Picture format in the F1 menu:** choose 4:3 or 16:9 there. It changes at once, the window takes the new shape unless you have changed its size yourself, and the game remembers it for the next start. 16:9 shows a third more at both sides; the race display and the menus are stretched, because the game has them for 4:3 only. The default stays 4:3. If you choose 16:9 in RecompLauncher or start with `--widescreen`, the game always starts with 16:9.
- **Racing triggers follow KEY CONFIG:** if you gave Square or Cross to another action in the game's own menu, the triggers did that action as well, and could stop working as pedals. Now they press whatever KEY CONFIG names for GAS and BRAKE, over their whole way.
- **Racing triggers have no duplicate buttons any more:** A and X did the same as the two triggers, and nothing was left for changing gear. While you drive, A now shifts up and X shifts down; LB is the clutch, RB the handbrake, B the driving display and Y the view. In the menus A and X are as before. You can still change all of them in KEY CONFIG; choose SAVE in the OPTION menu to keep it.
- **Settings for the next start in the F1 menu:** what only RecompLauncher or a start option could change until now: controller layout, 60 Hz with the European disc, automatic resolution or 1x for slow computers, the graphics API and simple presentation. They count when you start the game again. Full screen is remembered now, too.
- **A page for the steering wheel in the F1 menu**, also on F6 and in full screen. It lists everything you can do in the game: steering, accelerator, brake, gear up and down, handbrake, clutch, view, driving display, pause and the menus. The game asks for one after the other in the picture, or for a single line. You can skip a line or empty it, a third pedal works as the clutch, and the page tells you when a button is used twice. Before, F6 left out the gears. Your old calibration is still read.
- **Full lock at any speed with a steering wheel:** the game now sees a Logitech Driving Force Pro with 900 degrees instead of a controller's stick. The front wheels follow at once and turn all the way at any speed; before, the game limited them the faster you went. If your wheel turns much less than 900 degrees and feels too direct, choose "about 200 degrees" or "as a controller's stick" at "Wheel turns" in the F1 menu, Settings for the next start. Force feedback stays off.
- **A sharper picture:** the game draws 448 lines and then squeezes them into 224 for the television of its time, 256 with the European disc. The window now shows the picture from before that step. Lettering, lines and distant cars are clearer, most of all while something moves. To go back to the picture of a television, press F1, choose Display settings and switch "Full picture" off.
- **Windows: you choose where the game goes.** Until now the build tools and the compiled game went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything is in that one folder, temporary files too, so deleting it removes the game. In RecompLauncher nothing changes: it already keeps the files in the game's own folder.
- **An existing installation goes on as it is.** To move it to another drive, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less space.** After the setup, whatever only the setup needed is deleted. In my tests the compiled game shrank from 340 to 54 MB on Linux, and the build tools for Windows from 873 to 361 MB. When the game has to be compiled again, after an update or because you change to the other edition, the Windows program says so and downloads about 115 MB of build tools.
- **If the setup fails, it says why:** the last lines name the reason and the first error of the compiler, or that a virus scanner or Windows stopped a program. The newest file in the `logs` folder says the same.
- **Display settings in the F1 menu:** window size, full picture, VSync, less input lag and the speed in the title. Changes count at once and are remembered.
- **Linux and macOS:** the compilers that translate parts of the game while you play stop when you close it, also after a crash. Until now they went on for a while and slowed the computer.
- **The log says what the game waited for** when the picture stood still for a moment, and which display shows it. If the game stutters, please attach the log.
- **A short pause of the screen, up to a quarter of a second, is made up for:** the next pictures come a little faster until the race is on time again, if the computer has time to spare.
- **Sticks and triggers in the F1 menu:** set the dead zone of the left stick, how directly the car follows it, and where the triggers begin to press and are fully pressed. Changes count at once and are remembered. "Put back the defaults" returns to the original. A choice made under "Left stick" before stays.
- **Racing triggers in the menus** are L2 and R2, so they turn the pages, for example when you choose a car.
- **Editor on Windows:** if you opened `keys.ini` from the F1 menu right after the setup, in the same start, the editor could close together with the game. It stays open now.

**After the update the setup runs once more** and takes as long as the first time. Keep the disc image at hand. Your memory card, keys, settings and quick saves stay.

You need your own PS2 disc image, as `.iso` or as `.bin` with raw sectors. No game files or BIOS are included. Two discs are accepted:

| Region | Serial | Version |
| --- | --- | --- |
| USA | SLUS-20967 | 1.01 |
| Europe | SLES-53125 | 1.01 |

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.3/Enthusia-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.3/Enthusia-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.3/Enthusia-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.3/Enthusia-Linux-x64.tar.gz) and run `Enthusia/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.3/Enthusia-macOS-arm64.dmg) and copy Enthusia to Applications. The [ZIP](https://github.com/PipeKnight/enthusia-professional-racing/releases/download/v1.0.3/Enthusia-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, or Metal on a Mac. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.3/README.md#download-and-play). Setup compiles the game on your computer and plays the start of three races to prepare them. That took between 12 minutes and an hour in my tests, the longest on a very busy computer. While it runs it needs about 390 MB, plus the build tools: about 1 GB on Windows, 1.5 GB on Linux if they are downloaded. Keep the disc image available for play.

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

A test program pressed the buttons and keys, on Linux and without a real screen. New for 1.0.3:

- **Steering wheel:** a virtual wheel answered all 16 questions in the real window, the settings were there after a restart in full screen, and then it drove in a race with the US disc: half and full pedals, both directions, gears, handbrake and clutch.
- **Full lock:** the angle of the front wheels measured at a standstill and at 27, 50 and 80 mph with the US disc, and both wheels after a quick save from an earlier version.
- **Sharper picture:** races with both discs, the options menu and the logos, at 1x and 3x, and a quick save and load. The switch in F1 with real keys in a race on Linux and at the start of the game with the Windows program under Wine; it was still off at the next start.
- **The finished files:** a whole setup with the Windows program under Wine (US disc), and one from the Linux package with the European disc; a start with every setting for RecompLauncher; the AppImage as an update over 1.0.2, which kept the memory card, changed keys and quick saves of both discs.
- **The folder on Windows:** the windows for choosing and moving it, with a made-up game under Wine and on GitHub's Windows, where the program also fetched its real build tools and deleted the unneeded ones. I have not moved a real installation yet.
- **Picture format in F1:** switched to 16:9 and back in a race with the European disc, drawn by a graphics card and by the processor, in a window, in one resized by hand and in full screen. The choice was there again at the next start. A race without it gives the same pictures and the same sound as before.

From 1.0.2:

- **60 Hz with the European disc:** the same recorded inputs put the car in the same place as on the US disc, in 1,801 pictures of a drive in Rev City and 1,798 of the first stage of Driving Revolution, with the same score. The race clock, the length and pitch of the sound and the opening film were measured at both rates. A whole lap against a ghost, the start of a race for two players and a career saved at one rate and loaded at the other.
- **With 60 Hz off:** a race with the European disc gives the same pictures and the same sound as before.

From the earlier versions:

- **Start error on Windows (1.0.1):** with every build a Windows machine at GitHub starts the real program in four ways, two of them with an unusable input, and checks what it hands on.
- **Keys:** each new key in a race, the pause menu and the options menu with the US disc, and the reverse gear. With the European disc accelerator, brake, steering, handbrake and the pause menu.
- **Windows:** the EXE accepted both discs under Wine on Linux, refused another game's disc and a file that is no disc, and began both setups, again with 1.0.3. On a real Windows 11 PC I had set up 0.1.3 with the European disc and seen it start up to the language menu.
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

[Setup and controls](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.3/README.md) · [Tested routes](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/enthusia-professional-racing/blob/v1.0.3/docs/ACCEPTANCE.md)
