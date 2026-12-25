#!/usr/bin/env bash
# Rebuilds a-slower-swing.mp4. Needs node + playwright (Chromium), python3 + numpy + scipy, ffmpeg.
# Takes about half an hour on 4 CPU cores; no GPU needed. Interrupted renders resume.
set -euo pipefail; cd "$(dirname "$0")"
[ -d node_modules ] || npm install
python3 tools/physics.py
python3 tools/audio.py score.wav
K=${WORKERS:-4}; pids=()
for ((p=0; p<K; p++)); do node render.mjs --out frames --n 10 --part "$p/$K" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
ffmpeg -y -v error -framerate 24 -i frames/%04d.png -i score.wav -t 15 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -movflags +faststart a-slower-swing.mp4
