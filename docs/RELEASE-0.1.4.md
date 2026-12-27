# Enthusia Professional Racing Recomp 0.1.4

In preparation, not released. Changes since [0.1.3](RELEASE-0.1.3.md):

- **Folder names on Linux:** the setup now works in folders with brackets, an apostrophe, `&`, a colon or a comma in their path. A semicolon still does not work.
- **Saving:** the game copies the memory card in small parts before it writes the file. Before, it copied all of it at once about a second after a save, which can be a short hitch on a slow computer.
- **Controllers:** many more models get their right button layout at once, from the list that the community keeps. One that is not on the list is no longer ignored: press a button on it and it joins. Wrong buttons can be swapped under F1, Change keys.
- A controller that was unplugged or fell asleep comes back to the same player. F1, Change keys, Gamepad buttons has a new last line that swaps the players.
- On Windows, no empty console window stays beside the game when RecompLauncher starts it. It can still flash for a moment.
- **Widescreen:** `--widescreen`, or Picture format in RecompLauncher, shows 16:9 with more to see at both sides, also for two players. The race display and the menus are stretched. Off by default.
- **Steering:** the game ignores the first quarter of the left stick. F1 has a new line, Left stick, with a small dead zone or direct steering. The default stays as on the PS2.
- **Sun in the picture:** the game checks in every picture whether something hides the sun, and the program waited for the graphics card each time. It no longer does, so the slow seconds with the sun in view get shorter, most of all at high resolutions. Measured on one NVIDIA card.
- **Windows, start:** on a computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, the game crashed before it began. It starts now and says over the picture what is missing. Without such
  a card it is too slow to play.
- **Log:** a second that runs too slowly leaves a line that says what the program was waiting for. If the game slows down for you, please send the log.
