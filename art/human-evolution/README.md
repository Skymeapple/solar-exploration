# The long walk

Seven million years of human evolution as one animated cave painting.

- `the-long-walk.mp4`: the film, 15 s, 1920×1080, 60 fps, stereo.
- `index.html`: the interactive version. Serve this folder (`python3 -m http.server`) and open it.
- `scene.js`: the painting itself. Each frame is a function of time only, so the page and the film share it.
- `tools/build.sh`: re-renders the film and its soundtrack (node with Playwright, Python with numpy, ffmpeg).

Red figures are well-known species in order of age, not a proven line of descent; black figures are other human relatives of the same periods.
Bodies are informed impressions. Dates are rounded; sources are listed on the page.

The typeface is Alegreya Sans, under the licence in `fonts/OFL.txt`.
