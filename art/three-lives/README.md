# Three Lives of the Same Dust

A 15-second film. 175,000 grains of dust orbit one star. Each is pushed once and never steered, yet
three times they line up for an instant: a dandelion, a whale, a child who carries the star as a lantern.

**Film:** `three-lives.mp4` (1080p60, stereo) · **Interactive:** `web/index.html` (needs a web server; drag to
look from the side)

## Why it is possible

An orbit has six free numbers. "Be at this point of the screen at this moment" costs two. Three pictures cost
exactly six, so for a well-chosen triple of points there is an orbit through all of them. `solve.py` launches a
random orbit, sees where it lands in each picture, and uses Newton's method to move it onto the nearest free
grain of the same colour. No grain changes colour or is nudged; the film only slows its own clock near each picture.

`verify.py` tests this without the solver's formulas: it integrates 1,500 random grains numerically from a single
starting state through all three pictures. They stay within 1e-5 px of the film's path and every one lands inside
all three drawings.

## Rebuild

Needs Python with `numpy scipy numba opencv-python-headless`, `ffmpeg`, Node with Playwright, and the
Young Serif font from npm in `build/font`. About ten minutes on four cores.

```bash
./make.sh
```

| File | Role |
|---|---|
| `pictures.py`, `raster.js` | the three target drawings |
| `orbits.py` | two-body motion, camera |
| `solve.py` | one orbit per grain through three pictures |
| `verify.py` | independent numerical check |
| `score.py` | soundtrack: 48 voices that come into tune as the dust aligns |
| `text.py`, `render.py` | captions, frames |
| `export_web.py`, `web/` | the interactive version |
