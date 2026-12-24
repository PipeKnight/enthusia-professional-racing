# RecompLauncher features

[recomplauncher.json](../recomplauncher.json) claims five of the launcher's six features. `tools/check_profile.py` runs the profile's own
commands with a package and a real disc image, without the launcher and without a real screen. The launcher itself has not been tried.

| Feature | Where in the profile | Evidence |
| --- | --- | --- |
| Easy Setup | `inputs`, `start` | The profile lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball; `tools/check_artifacts.py` compares each with the source. |
| Settings in the launcher | `settings` | Display mode, internal resolution, controller layout. Not yet tested with a package and a disc. |
| Save backups | `saves` | The memory card and `keys.ini` in the data folder. A restored backup is untested. |
| Setup step | `prepare` | Builds the game from the disc without a window and prints its progress. Not yet tested with a package and a disc. |
| Checks the player's copy | `inputs.check` | The profile names the serial `SLUS-20967`. The setup refuses a wrong file with a `wrong-input game` line, and a changed boot program with a reason. |
| Mods | - | Not claimed. The game has no mod support. |
