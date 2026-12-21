#!/usr/bin/env bash
# Final render of one film, resumable: 12 fps Cycles final (--step 2) -> motion
# interpolation to 24 fps -> score -> grade/titles/encode -> films/NN.mp4
# usage: lib/final.sh 03 scenes/03_statue_of_zeus.py
# ID may carry a suffix (e.g. 08b) to queue a re-run; the film number is its first two
# characters. If $SCR/final/NN.full lists shots (e.g. 4,6,7), those shots are also
# rendered at every frame (--step 1) and are not interpolated (see lib/interp.sh).
# NOTE: post/text.json is the source of truth for titles and grades (it holds hand
# edits that post/make_text.py does not have); do not regenerate it here.
set -euo pipefail
ID=${1:0:2}; SCENE=$2
ROOT=/home/user/solar-exploration/ancient-wonders
SCR=/tmp/claude-0/s/435046331946/scratchpad
. $SCR/venv/bin/activate
cd $ROOT
R12=$SCR/final/$ID/f12; R24=$SCR/final/$ID/f24
mkdir -p $R12 films out/shots
python lib/render.py --scene $SCENE --quality thumb --out x -- --dump-shots out/shots/$ID.json >/dev/null 2>&1
# drop the newest frame of each shot (may be a partial write from an interrupted run) and unreadable ones
for d in $R12/shot*; do
  [ -d "$d" ] || continue
  n=$(ls -t "$d"/*.png 2>/dev/null | head -1 || true); [ -n "$n" ] && rm -f "$n"
  for f in "$d"/*.png; do [ -e "$f" ] || continue; python -c "import sys;from PIL import Image;Image.open(sys.argv[1]).load()" "$f" 2>/dev/null || rm -f "$f"; done
done
python lib/render.py --scene $SCENE --quality final --out $R12 --step 2 --resume 2>&1 | grep --line-buffered -E "BUILD|SHOT|TOTAL|Error|Traceback"
FULL=$(cat $SCR/final/$ID.full 2>/dev/null || true)
[ -n "$FULL" ] && python lib/render.py --scene $SCENE --quality final --out $R12 --step 1 --resume --shots $FULL 2>&1 | grep --line-buffered -E "BUILD|SHOT|TOTAL|Error|Traceback"
rm -rf $R24; lib/interp.sh $R12 $R24 "$FULL"
python audio/score.py $ID out/audio/$ID.wav out/shots/$ID.json >/dev/null
python post/post.py $ID $R24 out/shots/$ID.json out/audio/$ID.wav films/$ID.mp4
echo "FINAL $ID done: films/$ID.mp4"
