"""Score for the film: python3 score.py out.wav. One chord per idea; the last is left unresolved."""
import sys, wave
import numpy as np
SR, D = 48000, 15.0
N = int(SR * D); rng = np.random.default_rng(7)
dry = np.zeros((N + SR * 4, 2))
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(t, y, pan=0., g=1.):
    i = int(t * SR); a = (pan + 1) * np.pi / 4; n = min(len(y), len(dry) - i)
    dry[i:i+n, 0] += y[:n] * np.cos(a) * g; dry[i:i+n, 1] += y[:n] * np.sin(a) * g
def bell(m, d=2.6):  # felted piano-like tone
    t = np.arange(int(d * SR)) / SR; w = 2 * np.pi * f(m) * t
    y = sum(np.sin(w * k * (1 + .0004 * k * k)) * a * np.exp(-t * (1.3 + .9 * k)) for k, a in [(1, 1), (2, .42), (3, .2), (4, .1), (6, .03)])
    return y * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .05)
def pad(m, d):
    t = np.arange(int(d * SR)) / SR; y = 0
    for det in (-.06, .0, .07):
        w = 2 * np.pi * f(m + det) * t + rng.uniform(0, 6)
        y = y + np.sin(w) + .3 * np.sin(2 * w) + .1 * np.sin(3 * w)
    return y / 3 * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .7)
T0, STEP = 1.5, 1.66
chords = [(38, [62, 66, 69, 74]), (35, [62, 66, 69, 73]), (43, [62, 66, 71, 74]), (40, [62, 67, 71, 78]), (42, [61, 66, 69, 76]), (43, [62, 69, 71, 78])]
put(.0, bell(74, 3), .2, .3); 
for j, m in enumerate([62, 69, 74]): put(.45 + j * .35, bell(m), -.3 + .3 * j, .22)
for k, (b, ns) in enumerate(chords):
    t = T0 + k * STEP
    put(t, bell(b, 3.2), 0, .42); put(t, pad(b, STEP + .7), 0, .13)
    for j, m in enumerate(ns):
        put(t, pad(m, STEP + .7), (-.6, -.2, .2, .6)[j], .028 + .005 * k)
    for j, i in enumerate([0, 2, 1, 3, 2, 3, 1, 2]):  # eighths follow the pen
        put(t + j * STEP / 8, bell(ns[i] + (12 if j in (3, 5) else 0), 2.2), (-1) ** j * .45, (.17 + .012 * k) * (1.15 if j == 0 else .85))
E_ = T0 + 6 * STEP
for m, g in [(33, .2), (45, .12), (57, .05), (62, .05), (64, .045), (67, .045), (71, .03)]: put(E_, pad(m, 3.6), 0, g)
put(E_, bell(33, 3.5), 0, .5)
for j, m in enumerate([57, 62, 64, 67, 71, 74, 79]): put(E_ + j * .2, bell(m, 3), -.6 + .2 * j, .2)
put(E_ + 1.47, bell(86, 3.4), .15, .34); put(E_ + 1.47, bell(74, 3.4), .15, .26)  # the dot lands
n = int(2.4 * SR); t = np.arange(n) / SR  # small hall
L = 2 ** int(np.ceil(np.log2(len(dry) + n))); out = dry.copy()
for c in (0, 1):
    ir = rng.standard_normal(n) * np.exp(-t * 3.2) * np.minimum(1, t / .015)
    ir = np.convolve(ir, np.hanning(24) / np.hanning(24).sum(), 'same'); ir /= np.sqrt((ir ** 2).sum())
    out[:, c] += .3 * np.fft.irfft(np.fft.rfft(dry[:, c], L) * np.fft.rfft(ir, L), L)[:len(dry)]
out = out[:N]; out *= np.minimum(1, (D - np.arange(N) / SR) / .9)[:, None]
out = np.tanh(out / np.abs(out).max() * 1.15); out *= .84 / np.abs(out).max()
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
