import sys,glob,os
from PIL import Image,ImageDraw
d=sys.argv[1]; pat=sys.argv[2]; out=sys.argv[3]; cols=int(sys.argv[4]) if len(sys.argv)>4 else 3; w=int(sys.argv[5]) if len(sys.argv)>5 else 640
fs=sorted(glob.glob(os.path.join(d,pat)))
ims=[Image.open(f) for f in fs]; h=int(w*ims[0].height/ims[0].width)
rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*w,rows*h),'black'); dr=ImageDraw.Draw(S)
for i,(f,im) in enumerate(zip(fs,ims)):
  x,y=(i%cols)*w,(i//cols)*h; S.paste(im.resize((w,h)),(x,y)); dr.text((x+6,y+4),os.path.basename(f),fill='yellow')
S.save(out,quality=90)
