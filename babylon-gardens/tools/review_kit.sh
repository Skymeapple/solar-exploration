#!/bin/bash
# tools/review_kit.sh <video.mp4> <audio.wav> <outdir>
set -e
V=$1; A=$2; O=$3; mkdir -p $O/frames $O/sheets
ffmpeg -loglevel error -y -i $V -vf "fps=2,scale=960:-1" -q:v 3 $O/frames/f%03d.jpg
# rename to timestamps
i=0; for f in $(ls $O/frames/f*.jpg | sort); do t=$(python3 -c "print(f'{($i)/2+0.25:05.2f}')"); mv $f $O/frames/t$t.jpg; i=$((i+1)); done
python3 - "$O" <<'PY'
import sys,glob,os,json
from PIL import Image,ImageDraw
O=sys.argv[1]; shots=json.load(open(os.path.join(os.path.dirname(os.path.abspath('tools/shots.json')),'tools','shots.json')))
fs=sorted(glob.glob(O+'/frames/t*.jpg'))
for s in shots:
  sel=[f for f in fs if s['t0']<=float(os.path.basename(f)[1:-4])<s['t1']]
  ims=[Image.open(f) for f in sel]; w,h=480,270; cols=4; rows=(len(ims)+cols-1)//cols
  S=Image.new('RGB',(cols*w,rows*h)); d=ImageDraw.Draw(S)
  for i,(f,im) in enumerate(zip(sel,ims)): x,y=(i%cols)*w,(i//cols)*h; S.paste(im.resize((w,h)),(x,y)); d.text((x+5,y+4),os.path.basename(f)[1:-4]+'s',fill='yellow')
  S.save(f"{O}/sheets/{s['name']}.jpg",quality=88)
PY
ffmpeg -loglevel error -y -i $A -lavfi "showspectrumpic=s=1600x600:legend=1:scale=log:fscale=log" $O/spectrogram.png
ffmpeg -i $A -af ebur128=peak=true -f null - 2> $O/loudness.txt || true
tail -12 $O/loudness.txt > $O/loudness_summary.txt
python3 - "$A" "$O" <<'PY'
import sys,wave,numpy as np
w=wave.open(sys.argv[1]); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768; sr=w.getframerate()
with open(sys.argv[2]+'/rms_per_second.txt','w') as f:
  for s in range(60):
    seg=x[s*sr:(s+1)*sr]; f.write(f"{s:02d}s  rms_dBFS={20*np.log10(np.sqrt((seg**2).mean())+1e-9):6.1f}  peak={20*np.log10(np.abs(seg).max()+1e-9):6.1f}\n")
PY
echo kit ready
