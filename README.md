# Tolstoy's Historical Cosmos

A procedural Blender animation inspired by our vector metaphor for historical causality. Individual spheres represent lives; mass represents modeled influence, not human worth. Gold indicates collective momentum and its integrated trajectory.

## Run on macOS
Install Blender 4.2 or newer. From the cloned repository:

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b -t 0 -P cosmos.py -- --preview
/Applications/Blender.app/Contents/MacOS/Blender -b -t 0 -P cosmos.py -- --render
```

Preview renders 960×540; full mode renders 7680×4320, 900 frames at 30 fps. Both write PNG sequences into separate output directories. Encode full frames with FFmpeg (install separately):

```sh
ffmpeg -framerate 30 -i output/full/%04d.png -c:v libx265 -tag:v hvc1 -pix_fmt yuv420p -crf 18 cosmos-8k.mp4
```

The animation uses an illustrative, non-gravitational model and an independently orbiting camera. Blender runtime and render quality must be validated locally before a full render.
