"""The soundtrack, synthesised from the film's own clock.

48 voices wander while the dust is scattered and slide onto a chord as it
aligns: how in-tune they are is read from how slowly simulation time runs.
"""
import numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt
from render import _clock, _t, DUR, KEYT
SR = 48000; n = int(SR*DUR); t = np.arange(n)/SR; rng = np.random.default_rng(3)
rate = np.gradient(_clock(), _t); w = np.interp(t, _t, np.exp(-rate/.55)); rush = np.interp(t, _t, rate/rate.max())
w[t < 2] = np.minimum(w[t < 2], .2); w[t > 11.6] = np.maximum(w[t > 11.6], np.clip((t[t > 11.6]-11.6)/1.5, 0, 1))
hz = lambda m: 440*2**((m-69)/12)
CH = [[38,45,50,57,62,66,69,73,76,81], [34,41,46,53,58,62,65,69,72,76], [36,43,48,55,60,64,67,71,74,79], [31,43,50,55,59,62,67,71,74,79]]  # D, Bb, C, G
edge = [5.2, 9.0, 12.0]
L = np.zeros(n); R = np.zeros(n)
def glide(x, s):                                      # smooth steps between chords
    out = np.full(n, float(x[0]))
    for e, a, b in zip(edge, x, x[1:]): u = np.clip((t-e+s)/(2*s), 0, 1); out += (b-a)*u*u*(3-2*u)
    return out
for v in range(48):
    note = glide([c[v%10] for c in CH], .8)
    drift = sum(rng.uniform(1.5, 4)*np.sin(2*np.pi*rng.uniform(.05,.3)*t+rng.uniform(0,7)) for _ in range(3))+rng.uniform(-9, 9)
    f = hz(note+drift*(1-w)+rng.normal(0, .035)); ph = 2*np.pi*np.cumsum(f)/SR+rng.uniform(0, 7)
    s = np.sin(ph)+.35*np.sin(2*ph)*np.exp(-f/900)+.16*np.sin(3*ph)*np.exp(-f/700)
    s *= (180/(f+180))**.62*(.32+.68*w)*(1+.25*np.sin(2*np.pi*rng.uniform(.1,.5)*t+v)); p = rng.uniform(.1, .9)
    L += s*np.cos(p*np.pi/2); R += s*np.sin(p*np.pi/2)
L *= .030; R *= .030
for ch in (L, R):                                     # wind of the dust
    x = rng.normal(0, 1, n); lo = sosfilt(butter(2, [160, 700], "band", fs=SR, output="sos"), x); hi = sosfilt(butter(2, [1800, 6500], "band", fs=SR, output="sos"), x)
    ch += .055*lo*rush**1.2+.018*hi*rush**2
def add(at, sig, pan=.5, g=1.):
    i = int(at*SR); m = min(len(sig), n-i); L[i:i+m] += g*sig[:m]*np.cos(pan*np.pi/2); R[i:i+m] += g*sig[:m]*np.sin(pan*np.pi/2)
def box(m, d=2.6):                                    # music-box tine
    q = np.arange(int(d*SR))/SR; f = hz(m); return (np.sin(2*np.pi*f*q)*np.exp(-q*2.2)+.35*np.sin(2*np.pi*f*3.01*q)*np.exp(-q*6)+.12*np.sin(2*np.pi*f*6.2*q)*np.exp(-q*14))*np.minimum(1, q*600)
def boom(f, d=2.5): q = np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*9))/9))*np.exp(-q*1.9)*np.minimum(1, q*150)
for i, m in enumerate([74,81,78,86,85,90,93]): add(KEYT[1]-.42+i*.115, box(m), .2+.1*i, .085)      # dandelion: seeds lift off
q = np.arange(int(1.7*SR))/SR                         # whale: one long call
for k, f0, f1, f2 in [(0,116.5,233,155), (.09,174.6,349,233)]:
    f = np.interp(q, [0,.7,1.1,1.7], [f0,f1,f1*1.03,f2])*(1+.012*np.sin(2*np.pi*5.5*q)); ph = 2*np.pi*np.cumsum(f)/SR
    add(KEYT[2]-.62+k, (np.sin(ph)+.5*np.sin(2*ph)+.22*np.sin(3*ph))*np.sin(np.pi*q/1.7)**1.3, .35, .13)
for i, (at, m) in enumerate([(0,79),(.24,84),(.48,83),(.72,79),(.96,76),(1.2,79)]): add(KEYT[3]-.45+at, box(m, 3), .65-.06*i, .12)   # child: a small tune
for at, m in [(12.55,67),(12.7,74),(12.85,79),(13.0,83),(13.6,86)]: add(at, box(m, 2.4), .5, .10)
for k, f in zip(KEYT[1:4], (73.4, 58.3, 65.4)): add(k-.45, boom(f), .5, .20)
add(12.4, boom(49), .5, .20)
q = np.arange(int(2.6*SR))/SR; out = []
for x in (L, R):
    ir = rng.normal(0, 1, len(q))*np.exp(-q*2.4); ir = sosfilt(butter(1, 4200, fs=SR, output="sos"), ir); ir /= np.sqrt((ir**2).sum())
    out.append(x+.42*fftconvolve(x, ir)[:n])
x = np.array(out); x = sosfilt(butter(2, 28, "high", fs=SR, output="sos"), x)
x *= np.clip(t/.6, 0, 1)*np.clip((DUR-t)/.8, 0, 1)**1.3; x = np.tanh(x/np.percentile(np.abs(x), 99.7)*.62); x *= .89/np.abs(x).max()
with wave.open("build/score.wav", "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x.T*32767).astype("<i2").tobytes())
