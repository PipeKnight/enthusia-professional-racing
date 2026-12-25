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
| Steering wheel as a controller | steering proportional with a virtual wheel; no real wheel tried |
| The game's own wheel driver (`LGDEVW.IRX`), pressure from a real controller | open |
| Sound: music, engine, menu | present in the sound chip output; device playback open |
| GPU renderer against the software reference | sampled in menus, preview and five courses; edge pixels differ, see STATUS.md |
| Real-time speed (needs an exclusive measurement window) | two scenes with six cars never miss 60 pictures a second on two slow cores, but measured without a window, where the program works differently; the way players run it, slow graphics cards and whole races open |
| Windows, Linux and macOS packages | 0.1.0 and 0.1.1 released. Linux AppImage of 0.1.0: setup from the US disc and a start with every launcher setting. State of 0.1.1: setup from both discs on Linux, and the files of the Windows program under Wine with the US disc. A real Windows PC and macOS with a disc open |
| European edition | menus in English, a lap in Rev City to the results, a career saved and loaded after a restart, setup from the disc; other languages and courses open |
| RecompLauncher | the profile's own commands work with the AppImage; not tried in the launcher |
