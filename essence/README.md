# Everything we know, in one line

A summary of human knowledge drawn as one continuous line: six ideas that together form a question mark.
Separate from the solar simulator in the rest of this repository.

- `film.mp4`: the 15-second film (1920x1080, 60 fps, stereo)
- `index.html`: the illustrated summary page
- `line.js`: the geometry, shared by both
- `film.html`, `render.js`, `score.py`: sources of the picture and the music

Rebuild from this folder (needs Node with Playwright, Python with NumPy, and ffmpeg):

```bash
node render.js frames && python3 score.py score.wav && ffmpeg -y -framerate 60 -i frames/%04d.jpg -i score.wav -c:v libx264 -crf 15 -preset slow -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 224k -t 15 -movflags +faststart film.mp4
```

The typeface is Alegreya, under the SIL Open Font License (`ALEGREYA-LICENSE.txt`).
