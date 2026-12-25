"""Synthesises the 15 s soundtrack (no samples, no speech).  python3 audio.py out.wav"""
import sys, wave
import numpy as np
SR = 44100; N = SR * 15; rng = np.random.default_rng(1628); mix = np.zeros((N, 2))
def put(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); sig = sig[:max(0, N - i)]
    mix[i:i+len(sig), 0] += sig * gain * np.sqrt((1 - pan) / 2); mix[i:i+len(sig), 1] += sig * gain * np.sqrt((1 + pan) / 2)
def tt(d): return np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))
def noise(d, lo, hi):
    x = band(rng.standard_normal(int(d * SR)), lo, hi); return x / np.abs(x).max()
def pluck(m, d=1.6):                      # Karplus-Strong lute string
    p = int(SR / (440 * 2 ** ((m - 69) / 12))); b = rng.uniform(-1, 1, p); b = (b + np.roll(b, 1)) / 2; out = np.empty(int(d * SR) // p * p + p)
    for k in range(0, len(out), p): out[k:k+p] = b; b = .996 * .5 * (b + np.roll(b, 1))
    return out * np.minimum(1, np.linspace(0, 1, len(out))[::-1] * 6)
def drum(f=70, d=.5): t = tt(d); return np.sin(2 * np.pi * (f * t + 25 * (1 - np.exp(-t * 30)) / 30 * 2)) * np.exp(-t * 9)
def swell(d, up): t = tt(d); return np.minimum(1, t / up) * np.minimum(1, (d - t) / (d - up))
def bell(m, d=2.5): t = tt(d); f = 440 * 2 ** ((m - 69) / 12); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for a, r, k in [(1, 1, 1.6), (.5, 2.01, 2.4), (.3, 2.76, 4), (.2, 5.4, 7)])

put(noise(15, 60, 500) * (0.6 + .4 * np.sin(2 * np.pi * .4 * tt(15))) * np.interp(tt(15), [0, 9.8, 10.2, 15], [1, 1, .15, .15]), 0, .05)   # harbour
beat = .25
for i, m in enumerate([62, 69, 65, 69, 62, 69, 65, 70, 69, 65, 64, 61, 62, 69, 65]): put(pluck(m), .3 + i * beat, .20, -.25)                       # D minor dance
for a, b in [(.75, 1.65), (1.75, 2.65), (2.75, 3.7)]:                                                                                             # sixty feet
    for t in np.arange(a, b, .031): put(noise(.05, 150, 900) * np.exp(-tt(.05) * 70), t + rng.uniform(0, .02), .16, np.clip(np.interp(t, [a, b], [-.5, .5]) * (-1 if a == 1.75 else 1), -1, 1))
    put(drum(58), b, .5)
def creak(d, f0, f1):
    t = tt(d); f = np.linspace(f0, f1, len(t)) * (1 + .1 * np.sin(2 * np.pi * 3 * t)); return band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 * swell(d, d * .4), 250, 1400)
put(creak(.9, 38, 62), 2.9, .35, .3); put(creak(.8, 60, 35), 3.95, .3, -.2)
put(pluck(50, 1.2), 3.9, .4); put(pluck(57, 1.2), 3.9, .3)
for i, m in enumerate([62, 65, 69, 74, 72, 69, 65, 69]): put(pluck(m), 5.3 + i * beat, .22, .2)                                                    # she sets sail
for t in (5.3, 5.8, 6.3, 6.8): put(drum(75), t, .4)
put(noise(1.0, 300, 1400) * swell(1.0, .5), 6.4, .22, -.4); put(noise(2.2, 250, 1800) * swell(2.2, .7), 7.1, .5, -.2)                             # two gusts
put(creak(1.6, 30, 75), 7.35, .5, .3); put(drum(45, 1.2), 8.0, .9)
put(noise(2.4, 80, 1100) * swell(2.4, .4), 7.9, .55, .2)
for i in range(34):                                                                                                                               # bubbles
    d = .09; t = tt(d); f = rng.uniform(280, 700); put(np.sin(2 * np.pi * (f * t + f * 3 * t * t)) * np.sin(np.pi * t / d), 8.2 + rng.uniform(0, 1.7), .10, rng.uniform(-.2, .7))
put(bell(50), 8.6, .22)
for i in range(6): put(bell(86 + (i % 2) * 3, .5), 10.32 + i * .17, .06, .2)                                                                       # coins
put(creak(.7, 80, 120), 10.7, .12); put(pluck(69), 11.35, .4, -.3); put(pluck(74), 11.45, .4, -.3)
for i, m in enumerate([62, 66, 69, 74, 78]): put(pluck(m, 2), 12.0 + i * .16, .28, -.1 + i * .05)                                                  # D major at last
put(noise(.6, 400, 2500) * swell(.6, .3), .02, .12); put(noise(.6, 400, 2500) * swell(.6, .3), 13.0, .14)                                        # curtains
for m in (38, 50, 57, 62, 66, 69, 74): put(pluck(m, 2), 13.5, .28)
put(drum(60, .8), 13.5, .6); put(bell(74, 1.8), 13.5, .10)
mix = np.tanh(mix * 1.5); mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]; mix *= .85 / np.abs(mix).max()
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
