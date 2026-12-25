#!/bin/sh
# Rebuild everything. See README.md for what must be installed.
set -e
cd "$(dirname "$0")"; mkdir -p build/font
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
[ -d build/font/package ] || (cd build && npm pack --silent @fontsource/young-serif && tar xzf fontsource-young-serif*.tgz -C font)
python3 pictures.py; node raster.js
python3 solve.py 4000 2 6                      # compile before going parallel
printf '4\n0\n3\n1\n2\n' | xargs -P4 -I{} python3 solve.py 120000 {} 150
python3 solve.py merge; python3 verify.py
python3 text.py; node raster.js; python3 score.py; python3 export_web.py
python3 render.py film 20                      # near-lossless master, about 150 MB
ffmpeg -v error -y -i build/silent.mp4 -i build/score.wav -c:v libx264 -preset medium -crf 23 -maxrate 16M -bufsize 24M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart three-lives.mp4
