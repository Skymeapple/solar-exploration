#!/usr/bin/env bash
# Motion-compensated 12 -> 24 fps interpolation, per shot (never across cuts).
# Input:  <src>/shotNN/####.png rendered with --step 2 (frames 1,3,5,...)
# Output: <dst>/shotNN/####.png for every frame 1..N at 24 fps
# usage: lib/interp.sh <src> <dst> [full-shots, e.g. 4,6,7]
# Shots listed as full were rendered at every 24 fps frame (--step 1): they are
# copied through as-is, because fast camera moves over repeating brick/column
# patterns make motion estimation lock onto the wrong period and smear.
set -euo pipefail
SRC=$1; DST=$2; FULL=",${3:-},"
for d in "$SRC"/shot*; do
  s=$(basename "$d")
  mkdir -p "$DST/$s"
  if [[ "$FULL" == *",$((10#${s#shot})),"* ]]; then
    for f in "$d"/*.png; do ln -sf "$(readlink -f "$f")" "$DST/$s/$(basename "$f")"; done
    echo "full $s: $(ls "$DST/$s" | wc -l) frames"; continue
  fi
  tmp=$(mktemp -d "$DST/.seq_XXXX")
  i=1
  for f in $(ls "$d"/*.png | sort); do
    ln -sf "$(readlink -f "$f")" "$tmp/$(printf '%04d' $i).png"; i=$((i+1))
  done
  m=$((i-1))
  # repeat the last frame (x3) so the tail frames have partners and minterpolate does not drop them
  last=$(ls "$tmp"/*.png | tail -1)
  for k in 0 1 2; do ln -sf "$(readlink -f "$last")" "$tmp/$(printf '%04d' $((i+k))).png"; done
  ffmpeg -v error -y -framerate 12 -i "$tmp/%04d.png" \
    -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" \
    -frames:v $((2*m)) -pix_fmt rgb48be -start_number 1 "$DST/$s/%04d.png"
  rm -rf "$tmp"
  echo "interp $s: $(ls "$DST/$s" | wc -l) frames"
done
