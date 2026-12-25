# Native 3D profile artwork

The illustrations are modeled procedurally in Blender and rendered as full-color animated WebP. The motion loops are sampled at 60 frames per second with 16/17 ms frame delays. The hero is 1440 pixels wide; project cards are 720 pixels wide. Separate mobile variants reflow detailed visuals and use compact sizes.

## Regenerate illustrations

Requirements: Blender 4.x, Python 3, Pillow and NumPy.

```sh
export PROFILE3D_OUT="$PWD/.profile3d-build"
blender -b -t 8 -P profile/native3d-scenes.py -- full
python profile/native3d-compose.py
cp "$PROFILE3D_OUT"/assets/*-60fps.webp profile/artwork/
```

For a single illustration, append its name after `full` and pass the same name to the compose script. Use `preview` / `--preview` to produce a still preview without rendering the entire loop.

The daily GitHub Actions workflow regenerates just the statistics and language charts and the README layout from real public GitHub data. It does not re-render the Blender scenes.
