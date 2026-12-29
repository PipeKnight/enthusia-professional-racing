# Enthusia Professional Racing Recomp 1.0.2

In preparation, not released. Changes since [1.0.1](RELEASE-1.0.1.md):

- **Faster start with an older shader compiler:** On Windows, if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.
