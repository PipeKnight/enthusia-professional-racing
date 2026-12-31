# Acceptance

Nothing here is accepted until STATUS.md links a capture, log or test for it.

| Check | State |
| --- | --- |
| Disc identified by contents; second image compared with it | US and European editions identified; no second US copy |
| EE program translated; coverage and rejected seeds recorded | done (US and Europe) |
| Boot, Konami logos and opening movie | logos and first movie scene seen; whole movie open |
| Title screen and main menu | seen |
| Car preview (other port: flat blocks, no car) | seen; matches the software renderer within 2 levels |
| Course load (other port: stalls) | all six unlocked courses load |
| Starting grid: cars, track, HUD | seen on Rev City |
| Finished race and results screen | all six unlocked courses and the first two challenge stages, by the test driver; none by a person |
| Same corner after light and hard braking | differs as expected; not compared with a console |
| Memory card: save, exit, reload | settings, a won career race and two challenge ranks survive a restart |
| Pressure on Cross and Square, sent by a program | both read by the game; its own curve gives full throttle from a pressure below 80 |
| Racing triggers: light, half, full, with buttons | proportional throttle and brake with a virtual controller; not by hand |
| Default keys for driving (from 1.0.0) | real key presses in a virtual window: races and pause menu on both discs, options menu on the US disc; not by hand |
| Steering wheel as a controller | steering proportional with a virtual wheel; no real wheel tried |
| The game's own wheel driver (`LGDEVW.IRX`), pressure from a real controller | open |
| Sound: music, engine, menu | present in the sound chip output; device playback open |
| GPU renderer against the software reference | sampled in menus, preview and five courses; edge pixels differ, see STATUS.md |
| Real-time speed (needs an exclusive measurement window) | start in Rev City with six cars, on a fast card: four slow cores hold 60 pictures a second up to 4x, two up to 2x; slow graphics cards, Windows and whole races open |
| Windows, Linux and macOS packages | 0.1.0 to 0.1.4, 1.0.0 to 1.0.3 released. The files of 1.0.3: the AppImage as an update over 1.0.2 with each disc, with memory card and quick saves, and changed keys of the US installation; setup from the Linux package with the European disc, a start with every launcher setting, 50 and 60 Hz, a second start beside a running game; and the EXE under Wine, which accepts both discs, refuses others, and did a whole setup with the US disc. The files of 1.0.2: the AppImage as an update over 1.0.1 (US disc) with memory card, quick save and changed keys, and the EXE under Wine: a whole setup and a start in a folder with letters outside the old code page. The same files one small change earlier: setup and starts on Linux with the European disc at 50 and at 60 Hz, a second start beside a running game, and the EXE, which accepts both discs, begins both setups and refuses others. The files of 1.0.1: setup on Linux with the European disc, a start with every launcher setting, the AppImage as an update over 1.0.0 (US disc) with memory card, quick save and changed keys, and the EXE under Wine, which accepts both discs, begins both setups and refuses others. The input that the Windows program hands on: checked on GitHub's Windows machine without a game; the start through RecompLauncher on a computer that had the error is open. The files of 1.0.0: setup on Linux with each disc, a start with every launcher setting (US disc), the AppImage as an update over 0.1.4 with memory card, quick save and changed keys, and the EXE under Wine, which accepts both discs, begins both setups and refuses others. The EXE of 0.1.4 under Wine: accepts both discs, begins both setups, refuses others. Its code shortly before: setup from the Linux package with each disc, and the AppImage as an update over 0.1.3. The EXE of 0.1.3 under Wine: accepts both discs, begins both setups, refuses others. Linux AppImage of 0.1.3: the update over 0.1.2, with the graphics card hidden and the software renderer. Its code shortly before: setup and start with the US disc and only SteamOS's programs; a real SteamOS open. Linux AppImage of 0.1.2: setup and start with the US disc, and the update over 0.1.1, both with the graphics card hidden and the software renderer. Shortly before 0.1.2: setup and start with the European disc, and a start without a sound driver. Of 0.1.1: setup and start with each disc. Of 0.1.0: a start with every launcher setting. The files of the Windows program shortly before 0.1.1, under Wine with the US disc. On a real PC with Windows 11 and an RTX 4070, 0.1.2 and then 0.1.3 over it: setup with the European disc and two starts each, seen up to the language menu; no race there. macOS with a disc open |
| European edition | menus in English, a lap in Rev City to the results, a career saved and loaded after a restart, setup from the disc; other languages and courses open |
| RecompLauncher | card on 26 December 2026: 3 of 4 features for the published version. The fourth, Straight to Game, is claimed from 0.1.4. The profile's own commands work with the AppImage; not tried in the launcher |
