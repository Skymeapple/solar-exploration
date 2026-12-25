"""Synthesises the 15 s score and sound design from scratch. usage: audio.py out.wav

The music keeps the swing's time: from the cut at 6.0 s a note falls on every end of the arc,
one half-period (3.28 s, from physics.json) apart, with the rope creaking as it turns.
"""
import json, pathlib, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR, D = 48000, 15.0
N = int(SR*D); T = np.arange(N)/SR; rng = np.random.default_rng(2088)
HALF = json.load(open(pathlib.Path(__file__).parent.parent/"physics.json"))["swing"]["mars"]/2
dry, wet = np.zeros((2, N)), np.zeros((2, N))
f0 = lambda m: 440*2**((m-69)/12)
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
    return x
def put(x, t, g=1., pan=0., send=.5):
    i = int(t*SR); x = x[:max(0, N-i)]; th = (pan+1)*np.pi/4
    for c, k in enumerate((np.cos(th), np.sin(th))):
        dry[c, i:i+len(x)] += x*g*k; wet[c, i:i+len(x)] += x*g*k*send
def piano(m, t, g=.2, pan=0., dur=6.):       # felted piano: stretched partials, soft hammer
    n = int(min(dur, D-t)*SR); s = np.arange(n)/SR; f = f0(m); x = np.zeros(n)
    for k in range(1, 14):
        fk = f*k*np.sqrt(1+.0004*k*k)
        if fk > 9000: break
        for d in (-.6, .5):
            x += np.sin(2*np.pi*fk*(1+d*2e-4)*s+rng.random()*.6)*np.exp(-s*(.55+.32*k)*(f/260)**.5)/k**1.75
    x *= 1-np.exp(-s/.004); x += filt(rng.normal(size=n), 150, 900)*np.exp(-s/.018)*.10
    x[-600:] *= np.linspace(1, 0, 600); put(x*.5, t, g, pan, .75)
def env(a, b, up, dn): return np.clip((T-a)/up, 0, 1)**1.5*np.clip((b-T)/dn, 0, 1)**1.5
def pad(ms, a, b, g, up=1., dn=1.4, bright=900):  # slow string-like chord
    e = env(a, b, up, dn)
    for j, m in enumerate(ms):
        for v in range(4):
            f = f0(m)*2**(rng.normal()*5/1200); ph = 2*np.pi*f*T+.9*np.sin(2*np.pi*(.17+.05*v)*T+v)*f*.0012
            x = sum(np.sin(k*ph+rng.random()*6)/k**1.5 for k in range(1, 8))
            x = filt(x, 60, bright)*e*g/len(ms)**.6/4; put(x, 0, 1, (v-1.5)*.55, .8)
def noise(a, b, lo, hi, g, up, dn, lfo=.3, pan=0.):
    x = filt(rng.normal(size=N), lo, hi)*env(a, b, up, dn)*(1+.5*np.sin(2*np.pi*lfo*T+pan*3)); put(x, 0, g, pan, .3)

# 1  orbit: air and a held open fifth
noise(-1, 4.2, 40, 180, .25, .6, 1.2)
pad([38, 45, 50, 57], -.3, 4.4, .16, 1.2, 1.6, 700)
piano(74, .35, .16, -.2); piano(69, 1.15, .13, .15); piano(78, 1.95, .13, .3)
# 2  transfer: the arc rises, then holds its breath at the top
pad([43, 50, 55, 59, 62], 3.0, 6.5, .17, 1.1, .7, 1300)
for i, m in enumerate([67, 71, 74, 78, 79, 83, 86]): piano(m, 3.15+i*.33+.012*i*i, .075+.008*i, -.6+.2*i)
k = int(2.6*SR); s = np.arange(k)/SR/2.6
sw = filt(rng.normal(size=k), 500, 5000)*s**3*(1-s)**.35; put(sw, 3.4, .10, 0, .8)
# 3  the swing: one note at each end of the arc
n = int(2.5*SR); s = np.arange(n)/SR
put(np.sin(2*np.pi*(46*s+10*(1-np.exp(-s*9))/9))*np.exp(-s*1.9)*(1-np.exp(-s/.01)), 6.0, .34, 0, .2)
pad([38, 50, 57, 62, 66], 5.75, 10.2, .17, .9, 1.6, 1100)
pad([43, 50, 59, 62, 69], 9.0, 13.2, .20, 1.4, 1.6, 1500)
pad([38, 45, 50, 57, 62, 66, 69], 11.9, 16.5, .24, 1.3, 1.2, 1900)
for j, ms in enumerate([[50, 69, 78], [55, 74, 83], [50, 74, 81]]):
    t = 6.0+j*HALF
    for q, m in enumerate(ms): piano(m, t+q*.028, [.24, .19, .17][q], [-.3, .1, .35][q])
for t, m, g in [(7.0, 76, .10), (7.55, 74, .10), (8.3, 69, .10), (10.2, 81, .10), (10.75, 78, .10), (11.5, 76, .11), (13.35, 86, .11), (13.9, 81, .09)]: piano(m, t, g, rng.uniform(-.4, .4))
# rope creak as the load turns, leaves, and wind that arrives once we are outside the glass
def creak(t, g):
    n = int(.55*SR); s = np.arange(n)/SR; r = 34+26*np.sin(np.pi*s/.55); tr = (np.diff(np.floor(np.cumsum(r)/SR), prepend=0) > 0)*rng.uniform(.5, 1, n)
    x = sum(fftconvolve(tr, np.exp(-s[:3000]*90)*np.sin(2*np.pi*f*s[:3000]))[:n]*a for f, a in ((310, 1), (742, .6), (1290, .3))); put(x*np.sin(np.pi*s/.55), t, g, .25, .4)
creak(6.25, .035); creak(6.0+HALF-.2, .030)
noise(5.8, 11.2, 1800, 7000, .020, .8, 2.4, .31, .3); noise(5.8, 11.0, 2500, 9000, .012, 1., 2.4, .43, -.5)
noise(10.0, 16, 120, 520, .13, 1.8, 1., .23, -.4); noise(10.3, 16, 200, 800, .07, 1.8, 1., .37, .5)
# hall
L = int(3.4*SR); s = np.arange(L)/SR
for c in range(2):
    ir = filt(rng.normal(size=L), 180, 5200)*np.exp(-s*1.9)*(1-np.exp(-s/.012)); ir /= np.sqrt((ir**2).sum())
    dry[c] += fftconvolve(wet[c], ir)[:N]*.55
mix = filt(dry, 28); mix *= np.clip(T/.25, 0, 1)*np.clip((D-T)/.75, 0, 1)
mix = np.tanh(mix/np.abs(mix).max()*1.25)/np.tanh(1.25)*.72
wave_ = wave.open(sys.argv[1], "wb"); wave_.setnchannels(2); wave_.setsampwidth(2); wave_.setframerate(SR)
wave_.writeframes((mix.T*32767).astype("<i2").tobytes()); wave_.close()
