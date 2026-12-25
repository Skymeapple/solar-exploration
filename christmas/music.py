"""Synthesises the film's 15 s score: "We Wish You a Merry Christmas" (traditional, public domain),
a waltz at 132 bpm so that each scene lasts exactly one bar.   python3 music.py out.wav"""
import sys, wave
import numpy as np

SR, DUR = 48000, 15.0
BAR = DUR / 11
BEAT = BAR / 3
N = int(SR * DUR)
rng = np.random.default_rng(7)
dry, wet = np.zeros((2, N + SR * 4)), np.zeros((2, N + SR * 4))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def put(sig, t, gain=1.0, pan=0.0, send=0.35):
    i = max(0, int(t * SR)); sig = sig[: dry.shape[1] - i]
    g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None] * gain
    dry[:, i:i + len(sig)] += sig * g; wet[:, i:i + len(sig)] += sig * g * send

def axis(d): return np.arange(int(d * SR)) / SR
def attack(x, a): n = int(a * SR); x[:n] *= np.linspace(0, 1, n); return x
def tail(x, r=.03): n = min(len(x), int(r * SR)); x[-n:] *= np.linspace(1, 0, n); return x

def celesta(m, d=1.8):
    t, f = axis(d), hz(m)
    return tail(attack(np.sin(2*np.pi*f*t + 1.1*np.exp(-t*9)*np.sin(2*np.pi*f*4*t))*np.exp(-t*3.0) + .25*np.sin(2*np.pi*f*2*t)*np.exp(-t*5), .002))
def bell(m, d=2.6):
    t, f = axis(d), hz(m)
    return tail(attack(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r, a, k in [(1, .6, 1.5), (2.0, .4, 2.2), (2.76, .3, 3.2), (5.4, .18, 6), (8.9, .08, 9)]), .002))
def pluck(m, d=1.2, bright=.5, damp=.996):
    p = int(SR / hz(m)); buf = rng.uniform(-1, 1, p)
    for _ in range(int((1 - bright) * 8)): buf = .5 * (buf + np.roll(buf, 1))
    out = np.empty(int(d * SR))
    for i in range(0, len(out), p):
        out[i:i+p] = buf[:len(out[i:i+p])]; buf = damp * .5 * (buf + np.roll(buf, 1)) * 1.0
    step = hz(m) * p / SR  # the loop is a whole number of samples; resample to land exactly on pitch
    out = np.interp(np.arange(0, len(out) - 1, step), np.arange(len(out)), out)
    return tail(out / (np.abs(out).max() + 1e-9))
def marimba(m, d=.7):
    t, f = axis(d), hz(m)
    return tail(attack(np.sin(2*np.pi*f*t)*np.exp(-t*7) + .35*np.sin(2*np.pi*f*3.9*t)*np.exp(-t*22), .002))
def reed(m, d):
    t, f = axis(d), hz(m); v = 1 + .004*np.sin(2*np.pi*5.5*t)
    x = sum(np.sin(2*np.pi*f*k*dt*np.cumsum(v)/SR)/k**1.3 for dt in (.997, 1.003) for k in range(1, 9))
    return tail(attack(x * .4, .03), .08)
def strings(m, d):
    t, f = axis(d), hz(m); x = np.zeros_like(t)
    for det in (.995, 1.0, 1.006): x += sum(np.sin(2*np.pi*f*det*k*t + k*det*50)/k**1.7 for k in range(1, 8))
    e = np.minimum(1, t/.18) * np.minimum(1, (d - t)/.35); return x * e * .3
def noise(d, k, hp=True):
    x = rng.normal(size=int(d*SR)); x = np.diff(x, prepend=0) if hp else x
    return x * np.exp(-axis(d)*k)
def sleigh():
    t = axis(.28); return attack(sum(np.sin(2*np.pi*f*t + f)*np.exp(-t*18) for f in (5200, 6370, 7430, 8810, 10300))*.2 + noise(.28, 24)*.25, .004)
def drum(f0=62, d=.5):
    t = axis(d); return np.sin(2*np.pi*(f0*t + 28*(1-np.exp(-t*26))/26))*np.exp(-t*8)
def whoosh(d=.62):
    x = rng.normal(size=int(d*SR)); t = np.linspace(0, 1, len(x)); X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR)
    bands = [np.fft.irfft(X*np.exp(-((np.log2(f+1)-np.log2(c))/.55)**2), len(x)) for c in (500, 1100, 2400, 5000)]
    return sum(b*np.exp(-((t-m)/.22)**2) for b, m in zip(bands, (.15, .32, .48, .6)))

# Melody in G, one list per bar as (beat, length, midi). Pick-up on beat 3 of bar 1 (0-based).
G, A, B, C, D, E, Fs = 67, 69, 71, 72, 62, 64, 66
mel = {1: [(2, 1, D)], 2: [(0, 1, G), (1, .5, G), (1.5, .5, A), (2, .5, G), (2.5, .5, Fs)], 3: [(0, 1, E), (1, 1, E), (2, 1, E)],
       4: [(0, 1, A), (1, .5, A), (1.5, .5, B), (2, .5, A), (2.5, .5, G)], 5: [(0, 1, Fs), (1, 1, D), (2, 1, D)],
       6: [(0, 1, B), (1, .5, B), (1.5, .5, C), (2, .5, B), (2.5, .5, A)], 7: [(0, 1, G), (1, 1, E), (2, .5, D), (2.5, .5, D)],
       8: [(0, 1, E), (1, 1, A), (2, 1, Fs)], 9: [(0, 3, G)]}
chords = {0: (43, [62, 67, 71]), 1: (43, [62, 67, 71]), 2: (43, [62, 67, 71]), 3: (48, [64, 67, 72]), 4: (45, [61, 64, 69]), 5: (38, [62, 66, 69]),
          6: (47, [63, 66, 69]), 7: (40, [64, 67, 71]), 8: (38, [60, 66, 69]), 9: (43, [62, 67, 71]), 10: (43, [62, 67, 71])}
# Each place colours its own bar of the tune.
voice = {1: lambda m, d: pluck(m, 1.0, .7), 2: lambda m, d: pluck(m+12, 1.2, .9, .998)*.8, 3: lambda m, d: marimba(m+12), 4: lambda m, d: pluck(m, 1.1, .95, .997),
         5: lambda m, d: bell(m+12, 1.6)*.55, 6: lambda m, d: reed(m, d)*.5, 7: lambda m, d: pluck(m, .9, .5), 8: lambda m, d: pluck(m, 1.3, .8, .998), 9: lambda m, d: bell(m)*.7}

for bar, notes in mel.items():
    for b, l, m in notes:
        t = (bar*3 + b)*BEAT
        put(celesta(m+12), t, .30, -.1, .5); put(celesta(m+24, 1.2), t, .07, .3, .7); put(voice[bar](m, l*BEAT*.97), t, .24, .22, .35)
for bar, (bass, ch) in chords.items():
    t = bar*BAR; last = bar >= 9
    if bar >= 1:
        if bar < 10: put(pluck(bass, 1.6, .35, .998), t, .42, 0, .15)
        for k in (1, 2):
            if not last:
                for j, m in enumerate(ch): put(pluck(m, .45, .5, .985), t+k*BEAT, .09, -.4+.4*j, .3)
    if bar != 10:
        for j, m in enumerate(ch): put(strings(m, BAR*(2 if last else 1)+.3), t, .05 if bar else .04, -.6+.6*j, .6)
    if 1 <= bar <= 9:
        put(drum(), t, .32, 0, .1)
        for k in range(6 if not last else 3): put(sleigh(), t+k*BEAT/2, .20 if k % 2 == 0 else .10, .35, .3)
    if bar == 7:   # a touch of shaker and surdo for Rio
        for k in range(12): put(noise(.05, 60), t+k*BEAT/4, .05+.04*(k % 3 == 0), -.5, .1)
for b in range(9):  # the star flies just before every bar line and chimes as it lands
    t = (b+1)*BAR; put(whoosh(), t-.36, .10, .0, .5)
    for j, m in enumerate([91, 95, 98]): put(bell(m, 1.0), t+.06+j*.035, .035, .5-j*.4, .9)
for j, m in enumerate([67, 71, 74, 79, 83, 86, 91]): put(celesta(m+12), .1+j*.12, .13, -.6+.2*j, .8)
for j, m in enumerate([67, 71, 74, 79, 83, 86, 91, 95, 98]): put(celesta(m), 9*BAR+.12+j*.075, .15, -.6+.15*j, .8)
for j, m in enumerate([55, 67, 71, 74, 79]): put(bell(m, 3.2), 10*BAR, .11, -.4+.2*j, .8)

# Reverb: convolution with a decaying, gently darkened noise tail.
L = int(2.2*SR); t = np.arange(L)/SR; size = 1 << int(np.ceil(np.log2(wet.shape[1]+L)))
mix = dry.copy()
for c in range(2):
    ir = rng.normal(size=L)*np.exp(-t*3.1); ir = np.convolve(ir, np.ones(6)/6, 'same'); ir[:int(.012*SR)] = 0; ir /= np.sqrt((ir**2).sum())
    mix[c] += .75*np.fft.irfft(np.fft.rfft(wet[c], size)*np.fft.rfft(ir, size), size)[:wet.shape[1]]
mix = mix[:, :N]; mix = np.tanh(mix/np.abs(mix).max()*1.2); mix *= .62/np.abs(mix).max()
n = int(.7*SR); mix[:, -n:] *= np.cos(np.linspace(0, np.pi/2, n))**2
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T*32767).astype('<i2').tobytes())
