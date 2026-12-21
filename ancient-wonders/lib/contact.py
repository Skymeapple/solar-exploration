"""Make a labelled contact sheet from a render output dir (shotNN/####.png).
usage: python contact.py <render_dir> <out.png> [cols] [thumb_width]"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 2
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 640
files = []
for sd in sorted(glob.glob(os.path.join(src, 'shot*'))):
    for f in sorted(glob.glob(os.path.join(sd, '*.png'))):
        files.append(f)
ims = []
for f in files:
    im = Image.open(f).convert('RGB')
    im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS)
    ims.append((f, im))
th = ims[0][1].height
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * th), 'black')
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception:
    font = None
d = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(ims):
    x, y = (i % cols) * tw, (i // cols) * th
    sheet.paste(im, (x, y))
    lab = os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f)
    d.text((x + 6, y + 4), lab, fill='yellow', font=font, stroke_width=2, stroke_fill='black')
sheet.save(out)
print(out, len(ims))
