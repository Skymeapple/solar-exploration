"""Objective audio QC: spectrogram + loudness envelope image and stats.
usage: python analyze.py in.wav out.png [cues_json]"""
import sys, wave, json
import numpy as np
from scipy.signal import spectrogram
from PIL import Image, ImageDraw, ImageFont

path, out = sys.argv[1], sys.argv[2]
cues = [s['start'] for s in json.load(open(sys.argv[3]))] if len(sys.argv) > 3 else []
w = wave.open(path)
sr = w.getframerate(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), '<i2').reshape(-1, 2).astype(float) / 32768
mono = x.mean(1)
peak = np.max(np.abs(x))
rms = np.sqrt(np.mean(x ** 2))
clip = np.mean(np.abs(x) > 0.99)
# short-term loudness (400 ms RMS dBFS)
hop = int(0.1 * sr); win = int(0.4 * sr)
st = np.array([np.sqrt(np.mean(mono[i:i + win] ** 2) + 1e-12) for i in range(0, len(mono) - win, hop)])
st_db = 20 * np.log10(st + 1e-9)
f, t, Sxx = spectrogram(mono, sr, nperseg=4096, noverlap=3072)
S = 10 * np.log10(Sxx + 1e-12)
# band energy split
def band(lo, hi):
    m = (f >= lo) & (f < hi)
    return 10 * np.log10(np.mean(Sxx[m]) + 1e-15)
bands = {b: round(band(*r), 1) for b, r in {'sub<60': (20, 60), 'low60-250': (60, 250), 'mid250-2k': (250, 2000),
                                            'hi2k-6k': (2000, 6000), 'air6k+': (6000, 16000)}.items()}
corr = np.corrcoef(x[:, 0], x[:, 1])[0, 1]
stats = dict(duration=round(n / sr, 2), peak_dbfs=round(20 * np.log10(peak + 1e-9), 2), rms_dbfs=round(20 * np.log10(rms), 2),
             clipped_fraction=float(clip), loudness_range_db=round(float(np.percentile(st_db, 95) - np.percentile(st_db, 10)), 1),
             stereo_correlation=round(float(corr), 3), band_db=bands)
print(json.dumps(stats))
# image: log-frequency spectrogram 1600x500 + loudness strip
W_, H_ = 1600, 520
fmin, fmax = 40, 16000
logf = np.logspace(np.log10(fmin), np.log10(fmax), 400)
idx = np.searchsorted(f, logf).clip(0, len(f) - 1)
img = S[idx][::-1]
lo, hi = np.percentile(img, 5), np.percentile(img, 99.5)
img = np.clip((img - lo) / (hi - lo), 0, 1)
cm = np.stack([img ** 0.8, img ** 2.0 * 0.9, (1 - img) * img * 3.0], -1)
cm = (np.clip(cm, 0, 1) * 255).astype(np.uint8)
im = Image.fromarray(cm).resize((W_, 400))
canvas = Image.new('RGB', (W_, H_), 'black'); canvas.paste(im, (0, 0))
d = ImageDraw.Draw(canvas)
# loudness strip
xs = np.linspace(0, W_ - 1, len(st_db)); ys = 510 - np.clip((st_db + 60) / 60, 0, 1) * 100
d.line(list(zip(xs, ys)), fill=(120, 220, 120), width=2)
for c in cues:
    xx = c / (n / sr) * W_
    d.line([(xx, 0), (xx, H_)], fill=(255, 255, 0), width=1)
for fr in (100, 250, 500, 1000, 2000, 4000, 8000):
    yy = 400 - (np.log10(fr) - np.log10(fmin)) / (np.log10(fmax) - np.log10(fmin)) * 400
    d.text((4, yy - 6), '%dHz' % fr, fill='white')
for s in range(0, 61, 10):
    d.text((s / (n / sr) * W_ + 2, 402), '%ds' % s, fill='white')
canvas.save(out)
