#!/usr/bin/env bash
# Rebuild kindred.mp4 from nothing.  usage: make_film.sh SCRATCHDIR
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); w=$1; mkdir -p "$w/fonts"; w=$(cd "$w" && pwd)
gcc -Ofast -march=native -fopenmp "$here/universe.c" -o "$w/universe" -lm
gcc -O3 -ffast-math -march=native -fopenmp "$here/render.c" -o "$w/render" -lm
(cd "$w/fonts" && npm pack @fontsource/cormorant-garamond >/dev/null && tar xzf fontsource-*.tgz)
"$w/universe" 49152 3 0.025 0.18 0.018 560 2 5 "$w" 1 | tee "$w/homecoming.txt"
film() { python3 "$here/film.py" "$w" "$w/fonts/package/files" "$@"; }
film shots; film titles; film audio
"$w/render" "$w/state.f32" 49152 "$w/shots.txt" 1920 1080 0 900 |
  ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -c:v libx264rgb -preset ultrafast -crf 8 "$w/picture.mkv"
film mix "$here/kindred.mp4"
