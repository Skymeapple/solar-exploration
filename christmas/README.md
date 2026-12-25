# Christmas around the world

Eight animated Christmas scenes and a 15 second film (1080p, 60 fps, with music), all drawn and synthesised in code.
It is independent of the rest of this repository.

| File | Contents |
|---|---|
| `christmas-around-the-world.mp4` | the finished film |
| `index.html` | interactive gallery; serve this folder over HTTP and open it |
| `scenes.js` | the artwork: each scene is a function of time on a 2D canvas |
| `music.py` | the score, "We Wish You a Merry Christmas" (traditional), one bar per scene |
| `render.mjs` | steps the film frame by frame in headless Chromium into ffmpeg |

Rebuild (needs Python with NumPy, Node with Playwright, and ffmpeg):

```bash
python3 music.py /tmp/score.wav && node render.mjs christmas-around-the-world.mp4 /tmp/score.wav 60
```

Fonts: Yeseva One, Josefin Sans, Noto Serif JP and Noto Serif Ethiopic (subset), all under the SIL Open Font License 1.1.
