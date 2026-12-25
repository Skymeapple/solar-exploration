"""Synthesises the 15 s soundtrack from the scene's own events. Usage: score.py events.json out.wav"""
import json, sys, wave
import numpy as np

SR, DUR = 48000, 15.0
N = int(SR * DUR); t = np.arange(N) / SR; rs = np.random.default_rng(7)
ev = json.load(open(sys.argv[1])); L, R = np.zeros(N), np.zeros(N)

def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0:
        L[i:i + n] += sig[:n] * gain * np.sqrt((1 - pan) / 2) * 1.41
        R[i:i + n] += sig[:n] * gain * np.sqrt((1 + pan) / 2) * 1.41

def band(n, lo, hi):
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rs.standard_normal(n))
    s *= np.exp(-(np.maximum(0, lo - f) / (lo * .4 + 1)) ** 2 - (np.maximum(0, f - hi) / (hi * .4)) ** 2)
    x = np.fft.irfft(s, n); return x / (np.abs(x).max() + 1e-9)

ramp = lambda a, b, x=t: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

# Cave air, then a drone on D that opens when the fire is lit
air = band(N, 90, 520) * (.5 + .5 * np.sin(2 * np.pi * .11 * t + 1))
add(air, 0, .055, -.3); add(np.roll(air, 9000), 0, .055, .3)
def drone(f, amp, det=.4):
    for p, d in ((-.5, -det), (.5, det)):
        s = sum(np.sin(2 * np.pi * (f + d * .5) * k * t + k * 1.3) / k ** 1.9 for k in range(1, 7)); add(s * amp, 0, 1, p)
drone(73.42, .075 * ramp(0, 2) * (1 - .3 * ramp(13.8, 15)))
drone(110.0, .045 * ramp(6.9, 8.2))
drone(146.83, .034 * ramp(7.0, 8.6))
drone(174.61, .026 * ramp(8.6, 10) * (1 - ramp(11.4, 12.2)))      # F, minor, while there is company
drone(185.0, .030 * ramp(12.0, 13.2)); drone(220.0, .026 * ramp(12.0, 13.4))  # F sharp, major, for the hands

# Footfalls: skin drum on each step the walker takes
def drum(f, dec, click=.25):
    x = np.arange(int(.7 * SR)) / SR
    return np.sin(2 * np.pi * (f * x + f * .9 * .035 * (1 - np.exp(-x / .035)))) * np.exp(-x / dec) + click * band(len(x), 300, 1800) * np.exp(-x / .012)
for i, s in enumerate(ev["steps"]):
    g = .20 + .16 * ramp(6.8, 8.5, np.array(s)) - .16 * ramp(11.5, 12.5, np.array(s))
    add(drum(62 if i % 2 else 70, .16), s, float(g), -.12 if i % 2 else .12)
    if 8.6 < s < 11.7:                                             # the others' feet
        for k in range(3): add(drum(96 + 17 * k, .07, .5), s + .09 + .10 * k + rs.uniform(0, .03), .085, [-.6, .5, .8][k])

# Stone on stone for Homo habilis
for at in (5.20, 5.52, 5.68, 6.05):
    x = np.arange(int(.25 * SR)) / SR
    add(sum(np.sin(2 * np.pi * f * x) * np.exp(-x / d) for f, d in ((2310, .030), (3740, .018), (5230, .010))) + band(len(x), 2000, 7000) * np.exp(-x / .006), at, .085, .15)

# Fire: the rush as it catches, then crackle
n = int(2.4 * SR); x = np.arange(n) / SR
add(band(n, 60, 900) * (1 - np.exp(-x / .10)) * np.exp(-x / .60), 7.0, .55)
add(drum(44, .55, .1), 7.08, .60)
bed = band(N, 250, 2200) * (.6 + .4 * band(N, 1, 7)) * ramp(7.0, 7.6); add(bed, 0, .045)
for at in 7.2 + np.sort(rs.uniform(0, 7.6, 95)):
    x = np.arange(int(.03 * SR)) / SR; add(band(len(x), 1200, 8000) * np.exp(-x / rs.uniform(.001, .006)), at, rs.uniform(.03, .16), rs.uniform(-.2, .7))

# Each hand is a mouthful of pigment, blown
for h in ev["hands"]:
    n = int(.30 * SR); x = np.arange(n) / SR; add(band(n, 700, 4200) * np.sin(np.pi * np.clip(x / .28, 0, 1)) ** 1.4, h, .060, rs.uniform(-.7, .7))

# A bone flute, once there are bone flutes: about 40,000 years ago
def flute(f, d, slide=0):
    n = int((d + .25) * SR); x = np.arange(n) / SR; env = ramp(0, .09, x) * (1 - ramp(d - .05, d + .25, x))
    vib = .0045 * ramp(.25, .7, x) * np.sin(2 * np.pi * 5.1 * x); ph = 2 * np.pi * np.cumsum(f * (1 + vib - slide * np.exp(-x / .05))) / SR
    return env * (np.sin(ph) + .22 * np.sin(2 * ph) + .09 * np.sin(3 * ph) + .30 * band(n, f * .9, f * 2.6))
D5 = 587.33
for at, r, d in ((11.62, 3/2, .42), (12.04, 4/3, .22), (12.26, 5/4, .62), (12.92, 9/8, .20), (13.12, 5/4, .24), (13.36, 1, 1.35)):
    add(flute(D5 * r, d, .03), at, .125, .1)

# Cave reverb
n = int(2.6 * SR); x = np.arange(n) / SR; out = []
for ch in (L, R):
    ir = band(n, 120, 3600) * np.exp(-x / .55); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); m = N + n
    out.append(ch + .34 * np.fft.irfft(np.fft.rfft(ch, m) * np.fft.rfft(ir, m), m)[:N])
o = np.stack(out, 1) * (ramp(0, .25) * (1 - ramp(14.35, 14.98)))[:, None]
o = np.tanh(o / np.abs(o).max() * 1.5) / np.tanh(1.5) * .89
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
print("peak", np.abs(o).max(), "rms", np.sqrt((o ** 2).mean()))
