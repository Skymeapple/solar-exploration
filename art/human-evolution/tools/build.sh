#!/bin/sh
# Rebuilds the video and soundtrack from scene.js. Needs node with playwright, python3 with numpy, ffmpeg.
set -e
cd "$(dirname "$0")/.."; W="${1:-$(mktemp -d)}"
[ -f "$W/f0899.jpg" ] || node tools/render.js "$W" 60 4
python3 tools/score.py "$W/events.json" "$W/score.wav"
ffmpeg -v error -y -framerate 60 -i "$W/f%04d.jpg" -i "$W/score.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset medium -crf 23 -maxrate 12M -bufsize 20M -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -t 15 -movflags +faststart the-long-walk.mp4
ffmpeg -v error -y -i "$W/score.wav" -b:a 128k score.mp3
