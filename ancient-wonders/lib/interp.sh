#!/usr/bin/env bash
# Motion-compensated 12 -> 24 fps interpolation, per shot (never across cuts).
# Input:  <src>/shotNN/####.png rendered with --step 2 (frames 1,3,5,...)
# Output: <dst>/shotNN/####.png for every frame 1..N at 24 fps
# usage: lib/interp.sh <src> <dst>
set -euo pipefail
SRC=$1; DST=$2
for d in "$SRC"/shot*; do
  s=$(basename "$d")
  mkdir -p "$DST/$s"
  tmp=$(mktemp -d "$DST/.seq_XXXX")
  i=1
  for f in $(ls "$d"/*.png | sort); do
    ln -sf "$(readlink -f "$f")" "$tmp/$(printf '%04d' $i).png"; i=$((i+1))
  done
  # repeat the last frame so the final 24 fps frame has a partner
  last=$(ls "$tmp"/*.png | tail -1); ln -sf "$(readlink -f "$last")" "$tmp/$(printf '%04d' $i).png"
  ffmpeg -v error -y -framerate 12 -i "$tmp/%04d.png" \
    -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" \
    -pix_fmt rgb48be -start_number 1 "$DST/$s/%04d.png"
  rm -rf "$tmp"
  echo "interp $s: $(ls "$DST/$s" | wc -l) frames"
done
