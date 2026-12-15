#!/usr/bin/env python3
"""Score + soundscape for 'The Hanging Gardens of Babylon' (60 s), synthesized from first principles.

Music: a seven-note diatonic scale tuned in pure fifths (Pythagorean), as recovered from the
cuneiform tuning texts (CBS 10996, UET VII 126; Hurrian hymn h.6 tradition). Mode: 'išartum'
(read by Kilmer / Dumbrill as a Dorian-like step pattern) on D. No augmented seconds.
Instruments: lyre (plucked, Karplus-Strong), vertical harp (softer, longer decay), double reed
pipe (two slightly detuned reeds with drone), frame drum, small cymbals.
Ambience: Euphrates water, wind in palms, doves, sparrows, shaduf creaks synced to picture,
cascading water, distant city.
"""
import numpy as np, sys, json
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
DUR = 60.0
N = int(SR * DUR)
rng = np.random.default_rng(575)
t_all = np.arange(N) / SR

def env_lin(points):
    """piecewise-linear automation [(t, value), ...] over the whole film"""
    ts, vs = zip(*points); return np.interp(t_all, ts, vs)

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)
def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)

# ---------------- tuning ----------------
D3 = 146.83
RATIOS = [1, 9/8, 32/27, 4/3, 3/2, 27/16, 16/9]  # Dorian-like, pure-fifth chain
def freq(deg, octave=0):
    o, d = divmod(deg, 7)
    return D3 * RATIOS[d] * 2 ** (o + octave)

# ---------------- instruments ----------------
def ks_pluck(f, dur, bright=0.5, decay=0.996, amp=1.0):
    n = int(dur * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    buf = lp(np.concatenate([buf] * 3), 2000 + 7000 * bright)[-p:]  # pluck position / plectrum softness
    out = np.zeros(n); idx = 0
    for i in range(n):
        out[i] = buf[idx]
        nxt = (idx + 1) % p
        buf[idx] = decay * 0.5 * (buf[idx] + buf[nxt])
        idx = nxt
    # body resonance of the sound box (gut strings on a wooden lyre)
    body = bp(out, 180, 2400) * 0.6 + out * 0.4
    a = np.minimum(1, np.arange(n) / (0.004 * SR))
    return body * a * amp

def reed(f, dur, amp=1.0, vib=0.004):
    n = int(dur * SR); tt = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(1, tt / 0.6))) / SR
    sig = sum((1 / k ** 1.15) * np.sin(k * ph) for k in range(1, 14, 2)) + 0.35 * sum((1 / k ** 1.6) * np.sin(k * ph) for k in range(2, 12, 2))
    breath = bp(rng.standard_normal(n), f * 1.5, min(f * 8, 16000)) * 0.08
    e = np.minimum(1, tt / 0.12) * np.minimum(1, (dur - tt) / 0.25).clip(0)
    return (sig * 0.4 + breath) * e * amp

def frame_drum(kind='dum', amp=1.0):
    dur = 0.9 if kind == 'dum' else 0.25; n = int(dur * SR); tt = np.arange(n) / SR
    if kind == 'dum':
        f = 72 * (1 + 0.6 * np.exp(-tt * 30))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5.5) + 0.25 * bp(rng.standard_normal(n), 100, 900) * np.exp(-tt * 18)
    else:  # 'tak' rim slap
        s = bp(rng.standard_normal(n), 700, 5200) * np.exp(-tt * 38) + 0.4 * np.sin(2 * np.pi * 340 * tt) * np.exp(-tt * 30)
    return s * amp

def cymbal(amp=1.0, dur=2.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    partials = [1260, 1913, 2711, 3402, 4519, 5880, 7300]
    s = sum(np.sin(2 * np.pi * p * tt + rng.uniform(0, 6)) * np.exp(-tt * (1.2 + k * 0.25)) for k, p in enumerate(partials))
    s += hp(rng.standard_normal(n), 5000) * np.exp(-tt * 3) * 0.6
    return s * amp * 0.12

def place(buf, sig, t0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[: j - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[0, i:j] += s * l; buf[1, i:j] += s * r

# ---------------- music ----------------
mus = np.zeros((2, N))
BPM = 66; BEAT = 60 / BPM

# drone: reed-pipe drone on D2/A2 (open fifth), entering softly
drone = np.zeros((2, N))
for f, pan in [(D3 / 2, -0.2), (D3 * 3 / 4, 0.2)]:
    s = reed(f, DUR, amp=0.5, vib=0.0015); s = lp(s, 1400)
    place(drone, s, 0, pan)
drone *= env_lin([(0, 0), (3, 0.15), (9, 0.28), (27, 0.32), (37, 0.42), (48, 0.5), (56, 0.4), (60, 0)])
mus += drone

# lyre: opening open-fifth plucks, then the theme
theme = [  # (beat offset, degree, beats)
    (0, 4, 1), (1, 3, 0.5), (1.5, 2, 0.5), (2, 1, 1), (3, 0, 1),
    (4, 2, 1), (5, 4, 1), (6, 5, 0.5), (6.5, 4, 0.5), (7, 3, 1),
    (8, 4, 1), (9, 6, 0.5), (9.5, 5, 0.5), (10, 4, 1), (11, 3, 0.5), (11.5, 2, 0.5),
    (12, 1, 1.5), (13.5, 2, 0.5), (14, 0, 2),
]
def play_theme(start, octave=0, amp=0.55, pan=-0.25, bright=0.5, inst='lyre'):
    for b, deg, ln in theme:
        tt = start + b * BEAT
        if tt >= DUR - 0.5: continue
        if inst == 'lyre':
            place(mus, ks_pluck(freq(deg, octave), 2.6, bright=bright, decay=0.9965, amp=amp), tt, pan)
        else:
            place(mus, reed(freq(deg, octave + 1), ln * BEAT * 1.02, amp=amp), tt, pan)

# 0-9 s: sparse plucks D-A-D' answering the river
for tt, deg, oc in [(1.2, 0, 0), (2.6, 4, 0), (4.3, 0, 1), (6.0, 4, 0), (7.4, 3, 0)]:
    place(mus, ks_pluck(freq(deg, oc), 3.2, bright=0.35, amp=0.45), tt, -0.3)
# 9-27.5: theme on lyre, harp arpeggio underneath
play_theme(9.0, 0, amp=0.5)
for k in range(int((37.5 - 9) / (BEAT))):
    tt = 9 + k * BEAT
    deg = [0, 4, 7, 4, 2, 4, 7, 9][k % 8]
    place(mus, ks_pluck(freq(deg, -1), 3.0, bright=0.25, decay=0.998, amp=0.22), tt, 0.35)
# 18.5-27.5 (shadufs): theme answered an octave lower, drum enters as work-rhythm
play_theme(18.5 + 0.2, -1, amp=0.42, pan=0.2, bright=0.4)
# 27.5-48: reed pipe takes the melody, lyre doubles at the octave
play_theme(27.5, 0, amp=0.32, pan=0.05, inst='reed')
play_theme(27.5, 1, amp=0.25, pan=-0.35, bright=0.6)
play_theme(37.5 + 2 * BEAT, 0, amp=0.36, pan=-0.05, inst='reed')
# 48-60: full theme with harp, ending on the final (D)
play_theme(48.0, 0, amp=0.5, pan=-0.25, bright=0.55)
for k in range(int(10 / (BEAT / 2))):
    tt = 48 + k * BEAT / 2
    place(mus, ks_pluck(freq([0, 4, 7, 9, 11, 9, 7, 4][k % 8], -1), 2.4, bright=0.3, decay=0.998, amp=0.18), tt, 0.4)
for deg, oc in [(0, -1), (4, -1), (0, 0), (2, 0), (4, 0)]:  # final chord rolled
    place(mus, ks_pluck(freq(deg, oc), 5.5, bright=0.35, decay=0.999, amp=0.35), 56.2 + 0.09 * deg, 0.0)

# frame drum: enters at the shadufs; dum . tak . dum dum tak .
drum = np.zeros((2, N))
pat = [(0, 'dum'), (1, 'tak'), (2, 'dum'), (2.5, 'dum'), (3, 'tak')]
bar = 4 * BEAT; k = 0
tt0 = 18.5
while tt0 + k * bar < 56:
    for b, kind in pat:
        tt = tt0 + k * bar + b * BEAT
        if tt < 56: place(drum, frame_drum(kind, amp=0.55 if kind == 'dum' else 0.25), tt, 0.1)
    k += 1
drum *= env_lin([(0, 0), (18.4, 0), (19.5, 0.6), (27, 0.75), (37, 0.85), (47, 0.9), (53, 0.7), (56, 0), (60, 0)])
mus += drum
# small cymbals mark the royal reveal and the farewell
place(mus, cymbal(0.7), 37.55, 0.3)
place(mus, cymbal(0.5), 48.0, -0.3)
place(mus, cymbal(0.4, 4.0), 56.2, 0.0)

# ---------------- ambience ----------------
amb = np.zeros((2, N))
white = rng.standard_normal((2, N))
# river: low lapping + soft burble (louder on the water shots)
river = bp(white, 120, 900) * (0.5 + 0.5 * lp(np.abs(rng.standard_normal(N)), 3)[None, :] * 3)
river += bp(white[::-1], 900, 4000) * 0.15
amb += river * env_lin([(0, 0.0), (1.5, 0.22), (9, 0.2), (10, 0.06), (18.5, 0.05), (19, 0.12), (27.5, 0.08), (37.5, 0.02), (48, 0.03), (54, 0.1), (60, 0.0)])[None]
# wind in palm fronds: slow gusts
gust = lp(rng.standard_normal(N), 0.4); gust = (gust - gust.min()) / (gust.max() - gust.min())
wind = bp(white[[1, 0]], 400, 3500) * (0.3 + gust)[None]
amb += wind * env_lin([(0, 0.0), (2, 0.05), (9, 0.08), (18, 0.07), (37.5, 0.08), (48, 0.1), (60, 0.0)])[None]
# cascades (shot 4)
casc = bp(white, 600, 9000) * (1 + 0.3 * np.sin(2 * np.pi * 7 * t_all))[None]
amb += casc * env_lin([(0, 0), (27.4, 0), (28.2, 0.14), (34, 0.16), (37.5, 0.06), (38, 0.015), (48, 0.01), (52, 0.03), (60, 0)])[None]
# distant city murmur
city = lp(bp(white[[1, 0]], 150, 1200), 900) * (0.6 + 0.4 * lp(np.abs(rng.standard_normal(N)), 1.5)[None, :] * 4)
amb += city * env_lin([(0, 0), (9, 0.015), (12, 0.04), (18.5, 0.03), (27.5, 0.02), (48, 0.02), (54, 0.035), (60, 0)])[None]

def chirp(f0, f1, dur, amp):
    n = int(dur * SR); tt = np.arange(n) / SR; f = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** 2 * amp
def dove_coo(amp):  # collared-dove style 'coo-COO-coo'
    s = []
    for f, d in [(520, 0.35), (560, 0.55), (480, 0.45)]:
        n = int(d * SR); tt = np.arange(n) / SR
        v = np.sin(2 * np.pi * f * tt + 0.8 * np.sin(2 * np.pi * 28 * tt)) * np.sin(np.pi * tt / d) ** 1.5
        s.append(v); s.append(np.zeros(int(0.12 * SR)))
    return lp(np.concatenate(s), 1600) * amp
birds = np.zeros((2, N))
# sparrows / small passerines throughout the garden shots
for _ in range(110):
    tt = rng.uniform(9, 58); amp = rng.uniform(0.02, 0.06) * (1.6 if 27 < tt < 48 else 1.0)
    for k in range(rng.integers(2, 6)):
        f0 = rng.uniform(3200, 5200); place(birds, chirp(f0, f0 * rng.uniform(0.75, 1.25), rng.uniform(0.04, 0.09), amp), tt + k * 0.11, rng.uniform(-0.8, 0.8))
# doves cooing on the summit
for tt in [38.3, 41.4, 44.6, 47.0, 50.5]:
    place(birds, dove_coo(0.1), tt, rng.uniform(-0.6, 0.6))
# egret / heron croak over the river at the start
for tt in [3.2, 6.8]:
    n = int(0.3 * SR); x = bp(rng.standard_normal(n), 300, 1500) * np.sin(np.linspace(0, np.pi, n)) * 0.18
    place(birds, x, tt, -0.6)
amb += birds

# shaduf creaks synced to the picture (cycle data written by the renderer)
def mulberry32(seed):
    a = [seed & 0xFFFFFFFF]
    def imul(x, y): return (x * y) & 0xFFFFFFFF
    def r():
        a[0] = (a[0] + 0x6D2B79F5) & 0xFFFFFFFF; t = a[0]
        t = imul(t ^ (t >> 15), 1 | t)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r
# reproduce each shaduf's cycle exactly as life.js does (seed 300+k, period, offset)
cyc = []
for k in range(11):
    r = mulberry32(300 + k); period = 6.5 + r() * 1.5; off = r() * period
    px = -84 + 4.6 * k + 2.3 + 0.3
    for n in range(-2, 12):
        base = n * period - off
        for u, key in [(0.12, 't'), (0.6, 'pour'), (0.76, 't')]:
            tt = base + u * period
            if 18.5 <= tt <= 27.5:
                f = (tt - 18.5) / 9; camx = -75.5 + 19 * f; camy = 6.8 + 9 * f; py = -2.6 + 2.5 * (k + 1) + 3
                dist = float(np.hypot(np.hypot(px - camx, 12.0), py - camy)); pan = float(np.clip((px - camx - 7) / 9, -0.9, 0.9))
                cyc.append({'t' if key == 't' else 'pour': tt, 't2': tt, 'pan': pan, 'dist': dist} if key == 't' else {'pour': tt, 'pan': pan, 'dist': dist})
creak = np.zeros((2, N))
def wood_creak(amp):
    d = rng.uniform(0.35, 0.6); n = int(d * SR); tt = np.arange(n) / SR
    pulses = (np.sin(2 * np.pi * np.cumsum(np.linspace(38, 22, n)) / SR) > 0.97).astype(float)
    s = bp(pulses + 0.05 * rng.standard_normal(n), 300, 2200) * np.sin(np.pi * tt / d)
    return s * amp
for c in cyc:  # {t, pan, dist}
    if 't' in c and 18.5 <= c['t'] <= 27.5:
        place(creak, wood_creak(0.5 / max(1.0, c['dist'] / 6)), c['t'], c['pan'])
amb += creak
# splash of poured water
for c in cyc:
    if 18.5 <= c.get('pour', -1) <= 27.5:
        n = int(0.7 * SR); x = bp(rng.standard_normal(n), 500, 7000) * np.exp(-np.arange(n) / SR * 5) * 0.25 / max(1.0, c['dist'] / 6)
        place(amb, x, c['pour'], c['pan'])

# ---------------- reverb & mix ----------------
def reverb(x, t60=2.2, mix=0.25, pre=0.02):
    n = int(t60 * SR); tt = np.arange(n) / SR
    ir = rng.standard_normal((2, n)) * np.exp(-6.9 * tt / t60)
    ir = np.stack([lp(ir[0], 6000), lp(ir[1], 5500)]); ir[:, : int(pre * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    wet = np.stack([fftconvolve(x[0], ir[0])[:N], fftconvolve(x[1], ir[1])[:N]])
    return x * (1 - mix) + wet * mix

mus = reverb(mus, 2.8, 0.32)
amb = reverb(amb, 1.2, 0.12)
mix = mus * 0.9 + amb * 1.0
mix *= env_lin([(0, 0), (0.6, 1), (57.5, 1), (60, 0)])[None]
# gentle bus compression (soft knee) + normalise to -1 dBFS peak / ~-16 LUFS-ish
rms = np.sqrt(lp(mix.mean(0) ** 2, 3).clip(1e-9))
gain = np.where(rms > 0.12, (0.12 / rms) ** 0.4, 1.0)
mix *= gain[None]
mix = hp(mix, 30)
mix /= np.abs(mix).max() / 0.89
out = sys.argv[1] if len(sys.argv) > 1 else 'score.wav'
import wave
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix.T * 32767).astype('<i2').tobytes())
print('wrote', out)
