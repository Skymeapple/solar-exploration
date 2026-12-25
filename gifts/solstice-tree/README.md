# The Solstice Tree

A Christmas gift: an enamel bauble that opens into a clockwork solar system, whose orbits
telescope upward into a Christmas tree. The Sun becomes the star.

- `page/film.mp4`: the 15 second film (1080p, rendered at 720p in Blender Cycles and upscaled)
- `page/`: the interactive gift. Serve the folder over HTTP and open `index.html`.

## How it works

Each planet's ring rides on its own sleeve, one inside another, as in a traditional orrery. Mercury has the
innermost sleeve, so it can climb furthest; Neptune's outer sleeve climbs least. Leaves hang folded
under the rings and flare as they rise. Planets stop at their heliocentric longitudes for 25 December 2026
(JPL Horizons). The page computes any date from 1800 to 2050 with JPL's approximate elements. Those agree
with Horizons to 0.07° on 25 December 2026, the one date compared. Orbit spacing and planet sizes are not to scale.

This is a digital object: the dimensions are consistent, but it has not been engineered for manufacture.

## Rebuild

Needs Python 3.13, `bpy` 5.3, `numpy`, `pillow` and `ffmpeg`. Rendering takes over an hour on four CPU cores.

```bash
python scene.py frames --scale 66.6667 --spp 12
```

```bash
python music.py music.wav
```

`FONTS` is a folder with Pinyon Script as `pinyon.ttf` and Cormorant Garamond Medium as `cormorant.ttf`.

```bash
python finish.py frames music.wav FONTS film.mp4
```

The page's model comes from the same script:

```bash
python scene.py out --glb gift.glb
```

```bash
python pack_model.py gift.glb page/gift-model.js
```

Music: "O Tannenbaum" (traditional), synthesised in `music.py`.
