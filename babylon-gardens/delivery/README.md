# The Hanging Gardens of Babylon — final cut

`hanging_gardens_of_babylon.mp4`: 60 s, 1920×1080 (2.39:1 picture, letterboxed, captions in the lower bar), 24 fps,
H.264 two-pass ~10.5 Mbit/s, AAC 256 kbit/s stereo, −16 LUFS integrated, −1.9 dBTP.

Pictures: the pass-8 render (`tools/render.js`). Edit, captions and titles: `tools/compose.py`. Score and sound: `tools/audio.py`.
Reviews by seven specialist reviewers, pass 1 to pass 7 (pass 8 applies the remaining polish items), are in `review/pass*/reviews/`. The pass-7 round found no must-fix item
in any of the seven areas. The lossless-quality master (~375 MB) is rebuilt with:

    node tools/render.js <frames> 1920 804 3
    python3 tools/audio.py build/score.wav
    python3 tools/compose.py <frames> build/score.wav <out.mp4> 1920
