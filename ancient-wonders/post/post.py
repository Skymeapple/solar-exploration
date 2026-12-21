"""Finish a film: assemble shot frames on a 60 s timeline, grade, add titles, encode with audio.

usage: python post.py <wonder_id> <frames_dir (shotNN/####.png)> <shots.json> <audio.wav> <out.mp4>
                      [--step N]  (frames rendered every N frames -> held/blended to 24 fps)
                      [--preview] (half-res fast encode)

Frames are 2.39:1 renders letterboxed into 16:9 (1280x720). Titles use Cinzel (inscriptional
capitals) and Cormorant Garamond (quotations), both SIL OFL.
"""
import sys, os, json, glob, subprocess, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
FPS = 24
OUT_W, OUT_H = 1280, 720

args = [a for a in sys.argv[1:] if not a.startswith('--')]
wid, fdir, shots_json, wav, out_mp4 = args[:5]
step = 1
if '--step' in sys.argv:
    step = int(sys.argv[sys.argv.index('--step') + 1])
    args = [a for a in args if a != str(step)]
preview = '--preview' in sys.argv
shots = json.load(open(shots_json))
TEXT = json.load(open(os.path.join(HERE, 'text.json')))[wid]
GRADE = TEXT.get('grade', {})


def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if wght is not None:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def load(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    im = im[:, :, :3][:, :, ::-1].astype(np.float32)
    im /= 65535.0 if im.max() > 255 else 255.0
    return im


def frame_for(shot_idx, local_f):
    """Return image for shot (1-based dir) at local frame (1-based), blending if rendered with step."""
    d = os.path.join(fdir, 'shot%02d' % shot_idx)
    if step == 1:
        p = os.path.join(d, '%04d.png' % local_f)
        im = load(p)
        if im is None:  # fall back to nearest existing
            files = sorted(glob.glob(os.path.join(d, '*.png')))
            nums = [int(os.path.basename(x)[:4]) for x in files]
            j = int(np.argmin([abs(n - local_f) for n in nums]))
            im = load(files[j])
        return im
    a = 1 + ((local_f - 1) // step) * step
    b = a + step
    pa, pb = os.path.join(d, '%04d.png' % a), os.path.join(d, '%04d.png' % b)
    ia = load(pa)
    ib = load(pb) if os.path.exists(pb) else None
    if ib is None:
        return ia
    w = (local_f - a) / step
    return ia * (1 - w) + ib * w


# --------------------------------------------------------------------------- grading
def smooth_curve(x, contrast=1.1, pivot=0.45):
    """Filmic S-curve: mid-tone contrast around `pivot`, rolling off to keep 0 -> 0 and 1 -> 1 (no clipping
    of the shadows or highlights; the r1-r6 linear stretch clipped everything below ~15/255 to black)."""
    y = np.clip(x, 0, 1)
    return np.clip(y + (contrast - 1) * (y - pivot) * 4 * y * (1 - y), 0, 1)


def grade(im, fi, total, shot=None):
    g = GRADE
    sg = g.get('shots', {}).get(shot, {}) if shot else {}
    if 'exposure' in sg:                 # per-shot exposure trim in EV (applied to the linear-ish render)
        im = im * (2.0 ** sg['exposure'])
    lift = np.array(g.get('lift', [0.0, 0.0, 0.0]), np.float32)
    gain = np.array(sg.get('gain', g.get('gain', [1.0, 1.0, 1.0])), np.float32)   # per-shot override
    gamma = g.get('gamma', 1.0)
    sat = g.get('saturation', 1.08)
    contrast = g.get('contrast', 1.12)
    x = im * gain + lift * (1 - im)
    x = np.clip(x, 0, 1) ** (1.0 / gamma)
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    if 'shadow_tint' in sg:              # per-shot shade colour: an additive tint weighted to the shadows
        wsh = np.clip(1.0 - lum / sg.get('shadow_pivot', 0.35), 0, 1) ** 1.5
        x = np.clip(x + np.array(sg['shadow_tint'], np.float32) * wsh, 0, 1)
        lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = lum + (x - lum) * sat
    x = smooth_curve(x, contrast)
    # bloom
    h, w = x.shape[:2]
    small = cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    lum_s = small @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    bright = small * np.clip((lum_s - g.get('bloom_threshold', 0.78)) / 0.2, 0, 1)[..., None]
    bl = cv2.GaussianBlur(bright, (0, 0), 6) + 0.5 * cv2.GaussianBlur(bright, (0, 0), 16)
    x = x + cv2.resize(bl, (w, h), interpolation=cv2.INTER_LINEAR) * g.get('bloom', 0.22)
    # soft highlight shoulder: gain + bloom on bright skies would otherwise clip large areas to flat white
    k = 0.86
    x = np.where(x > k, k + (1 - k) * np.tanh((x - k) / (1 - k)), x)
    # vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2 * 0.6)
    x = x * (1 - g.get('vignette', 0.22) * np.clip(r - 0.45, 0, 1) ** 1.6)[..., None]
    # grain (luma, temporal)
    rng = np.random.default_rng(fi * 7919 + 13)
    gr = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
    gr = cv2.resize(gr, (w, h), interpolation=cv2.INTER_LINEAR)
    x = x + gr[..., None] * g.get('grain', 0.012)
    return np.clip(x, 0, 1)


# --------------------------------------------------------------------------- titles
def text_layers():
    items = []
    for it in TEXT['items']:
        sh = shots[it['shot'] - 1]
        t0 = sh['start'] + it.get('at', 0.8)
        dur = it.get('dur', 5.0)
        items.append(dict(it, t0=t0, t1=t0 + dur))
    return items


TITEMS = text_layers()
F_TITLE = font('Cinzel.ttf', 56, 500)
F_SUB = font('Cinzel.ttf', 25, 600)
F_CAP = font('CormorantGaramond.ttf', 30, 500)
F_QUOTE = font('CormorantGaramond-Italic.ttf', 31, 500)
F_CITE = font('Cinzel.ttf', 18, 600)


def alpha_at(t, t0, t1, fade=0.8):
    return float(np.clip(min((t - t0) / fade, (t1 - t) / fade), 0, 1))


def draw_centered(d, y, txt, f, fill, alpha, tracking=0, stroke=0):
    a = int(255 * alpha)
    if tracking:
        widths = [d.textlength(ch, font=f) + tracking for ch in txt]
        tw = sum(widths) - tracking
        x = (OUT_W - tw) / 2
        for ch, wch in zip(txt, widths):
            d.text((x, y), ch, font=f, fill=fill + (a,))
            x += wch
    else:
        tw = d.textlength(txt, font=f)
        d.text(((OUT_W - tw) / 2, y), txt, font=f, fill=fill + (a,))


def overlay(canvas, t):
    txt = _overlay_text(canvas, t)
    if txt is None:
        return canvas
    shade, layer = txt
    # soft drop shadow from the text alpha for legibility on bright skies
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(3))
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * 0.85)))
    out = Image.alpha_composite(canvas, shade)
    out = Image.alpha_composite(out, sh)
    return Image.alpha_composite(out, layer)


def _overlay_text(canvas, t):
    shade = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    any_ = False
    d = ImageDraw.Draw(layer)
    bar = (OUT_H - int(OUT_W / 2.39)) // 2
    for it in TITEMS:
        if not (it['t0'] <= t <= it['t1']):
            continue
        a = alpha_at(t, it['t0'], it['t1'], it.get('fade', 0.9))
        any_ = True
        if it['type'] == 'title':
            # centred inscriptional title with hairline rules, over a soft darkening
            sh = Image.new('L', canvas.size, 0)
            ImageDraw.Draw(sh).rectangle([0, OUT_H // 2 - 80, OUT_W, OUT_H // 2 + 80], fill=int(75 * a))
            sh = sh.filter(ImageFilter.GaussianBlur(60))
            dark = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); dark.putalpha(sh)
            shade = Image.alpha_composite(shade, dark)
            draw_centered(d, OUT_H // 2 - 50, it['text'].upper(), F_TITLE, (244, 236, 220), a, tracking=6)
            w = 260
            d.line([(OUT_W / 2 - w, OUT_H // 2 + 22), (OUT_W / 2 + w, OUT_H // 2 + 22)], fill=(214, 190, 140, int(200 * a)), width=1)
            if it.get('sub'):
                draw_centered(d, OUT_H // 2 + 34, it['sub'].upper(), F_SUB, (230, 220, 200), a, tracking=4)
        elif it['type'] == 'caption':
            # lower letterbox bar
            draw_centered(d, OUT_H - bar + (bar - 34) // 2 - 2, it['text'], F_CAP, (236, 228, 212), a)
        elif it['type'] == 'quote':
            lines = it['text'].split('\n')
            y0 = OUT_H - bar - 30 - 40 * len(lines) - 26
            sh = Image.new('L', canvas.size, 0)
            ImageDraw.Draw(sh).rectangle([0, y0 - 20, OUT_W, OUT_H - bar], fill=int(110 * a))
            sh = sh.filter(ImageFilter.GaussianBlur(30))
            dark = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); dark.putalpha(sh)
            shade = Image.alpha_composite(shade, dark)
            for k, ln in enumerate(lines):
                draw_centered(d, y0 + k * 40, ln, F_QUOTE, (246, 240, 228), a)
            draw_centered(d, y0 + len(lines) * 40 + 8, '— ' + it['cite'].upper(), F_CITE, (214, 196, 160), a, tracking=2)
        elif it['type'] == 'end':
            draw_centered(d, OUT_H - bar + (bar - 34) // 2 - 2, it['text'], F_CAP, (236, 228, 212), a)
    return (shade, layer) if any_ else None


# --------------------------------------------------------------------------- main
def main():
    total = int(round(60 * FPS))
    W_, H_ = (OUT_W // 2, OUT_H // 2) if preview else (OUT_W, OUT_H)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W_, H_),
           '-r', str(FPS), '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'slow' if not preview else 'veryfast', '-crf', '18' if not preview else '26',
           '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE) if '--frame' not in sys.argv else None
    bounds = [(i + 1, s['start'], s['start'] + s['dur']) for i, s in enumerate(shots)]
    pic_h = int(OUT_W / 2.39)
    bar = (OUT_H - pic_h) // 2
    only = None
    if '--frame' in sys.argv:
        only = float(sys.argv[sys.argv.index('--frame') + 1])
    for fi in range(total):
        t = fi / FPS
        if only is not None and abs(t - only) > 0.5 / FPS:
            continue
        si, s0, s1 = next(((i, a, b) for i, a, b in bounds if a <= t < b), bounds[-1])
        local = int(round((t - s0) * FPS)) + 1
        im = frame_for(si, local)
        im = cv2.resize(im, (OUT_W, pic_h), interpolation=cv2.INTER_AREA if im.shape[1] > OUT_W else cv2.INTER_CUBIC)
        im = grade(im, fi, total, shots[si - 1].get('name'))
        # fades from / to black at the head and tail
        fade = min(1.0, t / 1.2, (60 - t) / 1.6)
        im = im * max(0.0, fade)
        canvas = np.zeros((OUT_H, OUT_W, 3), np.float32)
        canvas[bar:bar + pic_h] = im
        c8 = Image.fromarray((canvas * 255 + 0.5).astype(np.uint8)).convert('RGBA')
        c8 = overlay(c8, t).convert('RGB')
        if preview:
            c8 = c8.resize((W_, H_), Image.BILINEAR)
        if only is not None:
            c8.save(out_mp4.replace('.mp4', '_%05.1f.png' % t))
            continue
        p.stdin.write(c8.tobytes())
    if p:
        p.stdin.close()
        p.wait()
    print('wrote', out_mp4)


if __name__ == '__main__':
    main()
