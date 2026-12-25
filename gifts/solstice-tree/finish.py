"""Grade, bloom and title the rendered frames, then mux with the score.   finish.py FRAMES_DIR MUSIC.wav FONT_DIR OUT.mp4"""
import glob, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from design import FPS, DUR, ss

src, music, fonts, out = sys.argv[1:5]
W, H = 1920, 1080
script = ImageFont.truetype(f"{fonts}/pinyon.ttf", 148); serif = ImageFont.truetype(f"{fonts}/cormorant.ttf", 41)
yy, xx = np.mgrid[0:H, 0:W]
vig = (1 - .30 * np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2 - .12, 0, 1))[..., None].astype(np.float32)
rng = np.random.default_rng(7)


def text(lines):
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for s, f, x, y in lines: d.text((x, y), s, font=f, fill=255)
    return im


T1 = text([("Merry Christmas", script, 104, 300)])
T2 = text([("Every planet hangs where it stands today,", serif, 122, 506), ("25 December 2026.", serif, 122, 556)])
wipe = xx.astype(np.float32) / W


def paste(a, mask, alpha):
    m = np.asarray(mask, np.float32) / 255
    sh = np.asarray(mask.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    a = a * (1 - .45 * (sh * alpha)[..., None])
    k = (m * alpha)[..., None]
    return a * (1 - k) + np.array([1.0, .945, .83], np.float32) * k


frames = sorted(glob.glob(f"{src}/*.png")); assert len(frames) == int(DUR * FPS), len(frames)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", music,
    "-af", "volume=-5dB", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i, p in enumerate(frames):
    t = i / FPS; im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    hot = np.clip(a - .80, 0, 1) * 5 * np.array([1, .80, .55], np.float32)
    small = Image.fromarray((np.clip(hot, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    bloom = sum(g * np.asarray(small.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) / 255 for r, g in ((3, .16), (11, .20), (34, .26)))
    a = 1 - (1 - a) * (1 - np.clip(bloom, 0, 1)); a = a * vig
    if t > 11.7: a = paste(a, T1, np.clip((ss(11.8, 13.1, t) * 1.0 - wipe * 1.0) * 5, 0, 1))        # written from left to right
    if t > 12.6: a = paste(a, T2, np.full((H, W), ss(12.7, 13.6, t), np.float32))
    a = a * ss(-.25, .55, t) * (1 - .0 * t) + rng.normal(0, .006, (H, W, 1)).astype(np.float32)
    ff.stdin.write((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
ff.stdin.close(); sys.exit(ff.wait())
