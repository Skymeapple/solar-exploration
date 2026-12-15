#!/usr/bin/env bash
# Build a review package for one film: stills at 3 points of every shot (preview quality),
# a contact sheet (one row per shot), shot timings, audio + spectrogram.
# usage: lib/review_pack.sh 03 scenes/03_statue_of_zeus.py [round]
set -euo pipefail
ID=$1; SCENE=$2; ROUND=${3:-r1}
ROOT=/home/user/solar-exploration/ancient-wonders
SCR=/tmp/claude-0/s/435046331946/scratchpad
. $SCR/venv/bin/activate
cd $ROOT
OUT=$ROOT/reviews/$ROUND/$ID
mkdir -p $OUT out/shots
python lib/render.py --scene $SCENE --quality thumb --out x -- --dump-shots out/shots/$ID.json >/dev/null 2>&1
python lib/render.py --scene $SCENE --quality preview --out $SCR/rev_${ROUND}_$ID --stills --stillpos 0.08,0.5,0.92 2>&1 | grep -E "SHOT|Error" || true
python lib/contact.py $SCR/rev_${ROUND}_$ID $OUT/stills_sheet.jpg 3 640 >/dev/null
# full-res individual stills for close inspection
mkdir -p $OUT/stills
for d in $SCR/rev_${ROUND}_$ID/shot*; do
  for f in $d/*.png; do
    python - "$f" "$OUT/stills/$(basename $d)_$(basename ${f%.png}).jpg" <<'PY'
import sys; from PIL import Image
Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=90)
PY
  done
done
python audio/score.py $ID $OUT/score.wav out/shots/$ID.json >/dev/null
python audio/analyze.py $OUT/score.wav $OUT/spectrogram.png out/shots/$ID.json > $OUT/audio_stats.json
cp out/shots/$ID.json $OUT/shots.json
echo "review pack ready: $OUT"
