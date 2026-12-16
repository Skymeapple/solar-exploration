#!/usr/bin/env python3
"""Edit: assembles rendered shots with dissolves, letterbox (2.39:1 in 16:9), titles and source
captions, then muxes the score.  python3 tools/compose.py <framesdir> <audio.wav> <out.mp4> <outW>"""
import sys, json, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

FR, H, DUR = 24, 0.5, 60.0
src, audio, out = sys.argv[1], sys.argv[2], sys.argv[3]
OW = int(sys.argv[4]) if len(sys.argv) > 4 else 1920
OH = OW * 9 // 16
here = os.path.dirname(os.path.abspath(__file__))
shots = json.load(open(os.path.join(here, 'shots.json')))
FONT = os.path.join(here, '..', 'assets', 'fonts')
S = OW / 1920
cinzel = lambda sz, w=500: (lambda f: (f.set_variation_by_axes([w]), f)[1])(ImageFont.truetype(os.path.join(FONT, 'Cinzel.ttf'), int(sz * S)))
corm = lambda sz, w=500: (lambda f: (f.set_variation_by_axes([w]), f)[1])(ImageFont.truetype(os.path.join(FONT, 'Cormorant.ttf'), int(sz * S)))
cormi = lambda sz, w=500: (lambda f: (f.set_variation_by_axes([w]), f)[1])(ImageFont.truetype(os.path.join(FONT, 'Cormorant-Italic.ttf'), int(sz * S)))

def load(i, t):
    a = shots[i]['t0'] - (0 if i == 0 else H)
    n = len(os.listdir(os.path.join(src, f'shot{i}')))
    k = min(n - 1, max(0, int(round((t - a) * FR))))
    return Image.open(os.path.join(src, f'shot{i}', f'f{k:04d}.jpg')).convert('RGB')

DISS = [0.0, 0.375, 0.5, 0.375, 0.0, 0.0]  # s1|s2 hard cut, dissolves, s5a|s5 hard cut, s5->s6 continuous

def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def picture(t):
    for i, s in enumerate(shots):
        if s['t0'] <= t < s['t1'] or i == len(shots) - 1: break
    img = load(i, t)
    # per-cut transitions (half-widths): hard cut on the rise into s2, dissolves through the water story,
    # and none at s5->s6, which is one continuous camera move
    Wo = DISS[i] if i < len(DISS) else 0; Wi = DISS[i - 1] if i > 0 else 0
    if Wo and i + 1 < len(shots) and t > shots[i]['t1'] - Wo:
        a = smooth((t - (shots[i]['t1'] - Wo)) / (2 * Wo)); img = Image.blend(img, load(i + 1, t), a)
    elif Wi and t < shots[i]['t0'] + Wi:
        a = smooth((t - (shots[i]['t0'] - Wi)) / (2 * Wi)); img = Image.blend(load(i - 1, t), img, a)
    return img

def text_layer(draw_fn, alpha):
    layer = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); draw_fn(d)
    if alpha < 1:
        a = layer.split()[3].point(lambda v: int(v * alpha)); layer.putalpha(a)
    return layer

def fade(t, a, b, f=0.8): return smooth((t - a) / f) * smooth((b - t) / f)

def centered(d, y, s, font, fill, tracking=0):
    if tracking:
        w = sum(d.textlength(ch, font=font) for ch in s) + tracking * S * (len(s) - 1); x = (OW - w) / 2
        for ch in s: d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + tracking * S
    else:
        w = d.textlength(s, font=font); d.text(((OW - w) / 2, y), s, font=font, fill=fill)

CAPTIONS = [  # (start, end, text, source) — shown in the lower letterbox band
    (10.4, 16.9, 'The approach sloped like a hillside, the terraces rising one above another like a theatre.', 'after Diodorus Siculus, Library of History 2.10.2'),
    (19.4, 26.8, 'Men set to the task raised water from the Euphrates, beside the stairway, to the top of the garden.', 'after Strabo, Geography 16.1.5 · Strabo speaks of screws; shown here is the older shaduf'),
    (28.6, 37.1, 'Over the galleries: reeds in bitumen, two courses of brick set in gypsum, then sheets of lead against the damp.', 'after Diodorus Siculus, Library of History 2.10.5'),
    (38.6, 47.3, 'In his palace he raised stone terraces like mountains, planted with every kind of tree, for his wife from Media.', 'after Berossus, quoted by Josephus, Against Apion 1.141'),
]

def wrap2(d, txt, font, maxw):
    if d.textlength(txt, font=font) <= maxw: return [txt]
    words = txt.split(' '); best = None
    for k in range(1, len(words)):
        a, b = ' '.join(words[:k]), ' '.join(words[k:]); m = max(d.textlength(a, font=font), d.textlength(b, font=font))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]

def overlay(img, t):
    bar = (OH - int(OW / 2.39)) // 2
    canvas = Image.new('RGB', (OW, OH), (0, 0, 0))
    canvas.paste(img.resize((OW, OH - 2 * bar), Image.LANCZOS), (0, bar))
    canvas = canvas.convert('RGBA')
    # opening title over picture
    a = fade(t, 1.0, 7.4, 1.1)
    if a > 0:
        def f(d):
            centered(d, OH * 0.205, 'BABYLON', cinzel(118, 500), (246, 232, 200, 255), tracking=26)
            centered(d, OH * 0.205 + 132 * S, 'c. 575 BCE  ·  the reign of Nebuchadnezzar II', cormi(40, 500), (238, 226, 200, 255))
        sh = text_layer(f, a).filter(ImageFilter.GaussianBlur(6 * S)); sh = Image.eval(sh, lambda v: v)  # soft glow/shadow
        shadow = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); shadow.putalpha(sh.split()[3].point(lambda v: int(v * 0.55)))
        canvas = Image.alpha_composite(canvas, shadow); canvas = Image.alpha_composite(canvas, text_layer(f, a))
    for (s0, s1, txt, srcs) in CAPTIONS:
        a = fade(t, s0, s1, 0.7)
        if a > 0:
            def f(d, txt=txt, srcs=srcs):
                fnt = cormi(37, 500); lines = wrap2(d, txt, fnt, OW * 0.78)
                y = OH - bar + (16 if len(lines) == 1 else 8) * S
                for ln in lines: centered(d, y, ln, fnt, (232, 222, 200, 255)); y += 44 * S
                centered(d, y + 8 * S, srcs.upper(), corm(23, 600), (190, 172, 140, 255), tracking=1.6)
            canvas = Image.alpha_composite(canvas, text_layer(f, a))
    # end title, in the band of sky of the final pull-back
    a = smooth((t - 53.2) / 1.4) * smooth((59.7 - t) / 1.3)
    if a > 0:
        gy = np.linspace(1, 0, int(OH * 0.56))[:, None] ** 1.0  # deep enough to darken the haze under the sub-line
        grad = np.zeros((OH, OW), np.uint8); grad[:len(gy)] = (gy * 255 * 0.42 * a).astype(np.uint8)
        # plus a soft band behind the two small lines, which sit on the bright horizon haze
        yy = np.arange(OH)[:, None]; yc = OH * 0.185 + 222 * S
        xx = np.arange(OW)[None, :]; xw = np.exp(-((xx - OW / 2) / (OW * 0.40)) ** 2)
        band = np.exp(-((yy - yc) / (70 * S)) ** 2) * xw * 255 * 0.42 * a
        grad = np.maximum(grad, band.astype(np.uint8))
        dark = Image.new('RGBA', (OW, OH), (10, 8, 6, 0)); dark.putalpha(Image.fromarray(grad)); canvas = Image.alpha_composite(canvas, dark)
        def f(d):
            y0 = OH * 0.185  # keeps the sub-line in the darkened sky, above the hazy horizon
            centered(d, y0, 'THE HANGING GARDENS', cinzel(78, 500), (246, 232, 200, 255), tracking=12)
            centered(d, y0 + 96 * S, 'OF BABYLON', cinzel(52, 500), (246, 232, 200, 255), tracking=18)
            centered(d, y0 + 172 * S, 'A reconstruction after the classical sources.', cormi(34, 500), (236, 224, 198, 255))
            centered(d, y0 + 214 * S, 'No trace of the garden has yet been found at Babylon, and its site is still debated.', cormi(30, 500), (226, 214, 188, 255))
        lay = text_layer(f, a); shadow = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); shadow.putalpha(lay.filter(ImageFilter.GaussianBlur(8 * S)).split()[3].point(lambda v: int(v * 0.85)))
        canvas = Image.alpha_composite(canvas, shadow); canvas = Image.alpha_composite(canvas, lay)
    return canvas.convert('RGB')
if __name__ == '__main__':
    only = os.environ.get('STILLS')  # comma list of times -> write PNG stills instead of video
    if only:
        os.makedirs(out, exist_ok=True)
        for tt in map(float, only.split(',')):
            overlay(picture(tt), tt).save(os.path.join(out, f't{tt:05.1f}.png'))
        sys.exit(0)
    # hard gate: refuse to cut a film from frames that contain a one-frame flash (FRAME_CHECK=0 to bypass)
    if os.environ.get('FRAME_CHECK', '1') != '0':
        rc = subprocess.call([sys.executable, os.path.join(here, 'frame_check.py'), src])
        if rc: sys.exit('frame_check found outlier frames: re-render them before composing')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FR), '-i', '-',
           '-i', audio, '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-tune', 'film',
           '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(DUR * FR)):
        t = n / FR
        p.stdin.write(np.asarray(overlay(picture(t), t)).tobytes())
        if n % 120 == 0: print('frame', n, flush=True)
    p.stdin.close(); p.wait(); print('wrote', out)
