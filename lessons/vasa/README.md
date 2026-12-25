# The ship no one stopped

A 50-minute history lesson for ages 10 to 14 about the warship Vasa (Stockholm, 1628) and speaking up.

- `vasa-demo.mp4`: the 15-second film (1920 × 1080, 30 fps, music, no speech)
- `index.html`: lesson plan, film with a pause for the class vote, and stability simulator
- `handouts.pdf`: witness cards, inspector and speaking-up cards, exit tickets (A4)

## Rebuild the film

Needs Node with Playwright, Python with NumPy, and ffmpeg. Run from this folder:

```bash
node video/render.mjs /tmp/frames && python3 video/audio.py /tmp/vasa.wav && ffmpeg -y -framerate 30 -i /tmp/frames/f%04d.jpg -i /tmp/vasa.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 192k -t 15 -movflags +faststart vasa-demo.mp4
```

`handouts.pdf` is `handouts.html` printed from Chromium with backgrounds on.

Fonts in `video/fonts` are Grenze Gotisch and Alegreya Sans, both under the SIL Open Font License 1.1.
Historical facts follow [Vasa (ship)](https://en.wikipedia.org/wiki/Vasa_(ship)) on Wikipedia. The simulator is a simplified teaching model.
