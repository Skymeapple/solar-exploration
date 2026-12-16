#!/usr/bin/env python3
"""Score + soundscape for 'The Hanging Gardens of Babylon' (60 s), synthesized from first principles.

usage: python3 tools/audio.py build/score.wav      (48 kHz / 16-bit stereo, 60.0 s)
       AUDIO_STEMS=dir python3 tools/audio.py out.wav   also writes dir/stems.npz (music, ambience,
       shaduf sfx, post-master gain) and dir/events.json for tools/audio_check.py

MUSIC (pass 2)
- Tuning: seven-note diatonic tuned in pure fifths / fourths (Pythagorean), the procedure of the cuneiform
  tuning texts. Mode 'isartum' on D3 = 146.83 Hz, read (Kilmer / Dumbrill; contested [V]) as the
  T-S-T-T-T-S-T pattern: D E F G A B C with ratios 1 9/8 32/27 4/3 3/2 27/16 16/9.
- Development: at the summit (37.5-48 s) one string is retuned as in the UET VII 126 retuning cycle:
  B (27/16) -> B-flat (128/81), the pure fourth above F, removing the F-B tritone. The string moves by a
  Pythagorean apotome (2187/2048, 114 c). It returns to B natural in s6. The tuning is not named on screen.
- Texture: CBS 10996 string pairs (fifths 1-5, 2-6, 3-7, fourths 5-1', 6-2', ...) as block-and-strum dyads.
  No triads, no arpeggios, no Arabic iqa' on the drum. Double pipe = melody pipe + D3 drone pipe on one
  breath, ornamented (grace notes, trills), no vibrato. Low statements go to the vertical harp, which keeps to
  A2-A3 (the 8-string prop on screen); the lyre stays within D3-E4 (a 9-string range).
- One beat grid: 60 BPM, every onset goes through q(t) (eighth = 0.5 s); all cuts fall on it.
- Arc: s1 open dyads | s2 phrase a, lyre + harp dyads | s3 work song (lyre call / pipe answer, frame drum,
  music ducked under the shadufs) | s4 phrase b on the pipe over rising harp fifths, suspended E-A |
  s5 tutti peak on the summit cut, then the drum drops and the retuned phrase plays for the royal couple |
  s6 harp A3-D3 descent, return of B natural, cadence on a D-A dyad at 55.5 s, then drone + reverb only.
AMBIENCE: river (moving level + lapping), cascade trickles with bubbles, palm rustle, birds (house sparrow,
laughing dove, grey heron, little egret, barn swallow; the hoopoe is seen but silent, as in late October), and shadufs synced and panned from the real
camera basis (src/camera.js via tools/camera_dump.mjs), with creaks, scoop, drips and pour into the basin;
two workers' calls in s3 (distance gain, 2.4 kHz low-pass, wetter reflections; the effects dip under them) and a
distant donkey bray in s4 (~31 s, right, where it leaves frame).
MASTER: -16 LUFS integrated (BS.1770-4), 4x-oversampled look-ahead limiter at -2.1 dBTP, cos^2 fade
57.8-60 s, TPDF dither to 16 bit. Build gates (exit 1, nothing written): |LUFS + 16| > 0.2, true peak > -1.5 dBTP,
s3 (19-27 s) effects less than 2 dB under the music.
"""
import json, os, re, subprocess, sys, wave, zlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, iirpeak, lfilter, resample_poly
from scipy.ndimage import minimum_filter1d, maximum_filter1d, uniform_filter1d

SR = 48000
DUR = 60.0
N = int(SR * DUR)
t_all = np.arange(N) / SR
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def R(name):
    """deterministic RNG per component (adding a component never reshuffles the others)"""
    return np.random.default_rng(zlib.crc32(name.encode()))


def env_lin(points):
    ts, vs = zip(*points)
    return np.interp(t_all, ts, vs)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


def peak(x, f0, Q):
    b, a = iirpeak(f0, Q, fs=SR)
    return lfilter(b, a, x)


def rbj(kind, f0, gain_db, Q=0.707):
    """RBJ cookbook biquad: 'peak' or 'hshelf'"""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * Q); c = np.cos(w)
    if kind == 'peak':
        b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    else:
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)]
        a = [(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]
    return np.array(b) / a[0], np.array(a) / a[0]


def pan_gains(pan):
    pan = np.clip(pan, -1, 1)
    return np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)


def place(buf, sig, t0, pan=0.0, gain=1.0):
    """add mono sig at t0 (s) with constant-power pan; pan / gain may be arrays as long as sig"""
    i = int(round(t0 * SR))
    if i >= N or i + len(sig) <= 0:
        return
    a, b = max(0, -i), min(len(sig), N - i)
    s = sig[a:b] * (gain[a:b] if np.ndim(gain) else gain)
    l, r = pan_gains(pan[a:b] if np.ndim(pan) else pan)
    buf[0, i + a:i + b] += s * l
    buf[1, i + a:i + b] += s * r


def noise1f(rng, n, rates=(0.3, 1.2, 5.0)):
    """unit-variance 1/f-ish slow modulation"""
    g = sum(lp(rng.standard_normal(n), f) / np.sqrt(f) for f in rates)
    return (g - g.mean()) / (g.std() + 1e-12)


def smoothstep(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


# ================================================================ grid & tuning
BPM = 60
BEAT = 60 / BPM
EIGHTH = BEAT / 2
GRID0 = 0.0


def q(t):
    """the one master grid: every musical onset is snapped to the eighth"""
    return GRID0 + round((t - GRID0) / EIGHTH) * EIGHTH


CUTS = [9.0, 18.5, 27.5, 37.5, 42.0, 48.0]
assert all(abs(q(c) - c) < 1e-9 for c in CUTS), 'cuts must sit on the eighth grid'
# transitions (centred on the cut): 9.0 hard cut, 18.5 0.75 s, 27.5 1.0 s, 37.5 0.75 s dissolves; 42.0 hard cut
# (s5a reverse angle -> s5 summit front view: left/right flip on the summit); 48.0 no cut
XF = {9.0: 0.04, 18.5: 0.75, 27.5: 1.0, 37.5: 0.75, 42.0: 0.04}
DISSOLVE = 0.75

D3 = 146.83
ISARTUM = [1, 9 / 8, 32 / 27, 4 / 3, 3 / 2, 27 / 16, 16 / 9]      # D E F G A B C
RETUNED = [1, 9 / 8, 32 / 27, 4 / 3, 3 / 2, 128 / 81, 16 / 9]     # B -> B-flat (pure 4th above F)
RETUNE_T = (37.5, 48.0)


def tuning_at(t):
    return RETUNED if RETUNE_T[0] <= t < RETUNE_T[1] else ISARTUM


def freq(deg, octave=0, t=0.0):
    o, d = divmod(deg, 7)
    return D3 * tuning_at(t)[d] * 2.0 ** (o + octave)


# ================================================================ Karplus-Strong core (fractional delay)
def lagrange3(d):
    h = np.ones(4)
    for k in range(4):
        for m in range(4):
            if m != k:
                h[k] *= (d - m) / (k - m)
    return h


def ks_design(P):
    """loop = z^-N * (0.5 + 0.5 z^-1) * Lagrange-3 fractional delay. The fractional part is solved so the
    loop's phase delay at the fundamental is exactly P samples (pitch error << 0.1 c)."""
    w = 2 * np.pi / P
    Nd = int(np.floor(P - 1.5))
    d = P - 0.5 - Nd
    for _ in range(6):
        h = np.convolve([0.5, 0.5], lagrange3(d))
        tau = Nd - np.angle(np.sum(h * np.exp(-1j * w * np.arange(5)))) / w
        d += P - tau
    return Nd, np.convolve([0.5, 0.5], lagrange3(d))


def ks_core(x, n, P, g):
    """y[n] = x[n] + g * sum_k h[k] y[n-N-k], vectorised in blocks of N samples (all taps are >= N back)"""
    Nd, h = ks_design(P)
    off = Nd + 5
    y = np.zeros(off + n)
    xx = np.zeros(off + n)
    m = min(len(x), n)
    xx[off:off + m] = x[:m]
    gh = g * h
    for s in range(off, off + n, Nd):
        e = min(s + Nd, off + n)
        acc = xx[s:e].copy()
        for k in range(5):
            acc += gh[k] * y[s - Nd - k:e - Nd - k]
        y[s:e] = acc
    return y[off:]


def loop_gain(f, t60):
    return 10 ** (-3.0 / (t60 * f))


def release_env(n, ring, damp):
    tt = np.arange(n) / SR
    e = np.where(tt < ring, 1.0, np.exp(-(tt - ring) / damp))
    k = int(0.005 * SR)
    e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return e


def lyre_string(f, ring=2.5, bright=0.5, pos=0.17, t60=3.6, seed=0):
    """gut-strung lyre string: 2 polarisations (+-0.15 c, fast/slow decay = double decay), plectrum pluck,
    a 2 c tension glide over the attack, finger-damped release (no truncation). Body is applied on the bus."""
    rng = np.random.default_rng(seed)
    P = SR / f
    L = int(round(P))
    e = rng.uniform(-1, 1, L)
    e = lp(np.tile(e - e.mean(), 3), 1800 + 6500 * bright)[-L:]
    e = e - np.roll(e, max(1, int(pos * L)))
    n = int((ring + 0.6) * SR)
    ya = ks_core(e, n, P * 2 ** (0.3 / 1200), loop_gain(f, t60 * 0.55))    # fast-decaying polarisation, 0.3 c flat
    yb = ks_core(e, n, P, loop_gain(f, t60 * 1.45))                         # slow polarisation carries the pitch
    y = 0.62 * ya + 0.38 * yb
    tt = np.arange(n) / SR
    cents = 2.0 * np.exp(-tt / 0.014)                          # pitch glide down over ~40 ms
    warp = tt + np.cumsum(2 ** (cents / 1200) - 1) / SR
    y = np.interp(warp, tt, y)
    y *= np.minimum(1, tt / 0.003) ** 0.7                                 # 3 ms finger/plectrum attack
    y *= release_env(n, ring, 0.07)
    return y / (np.abs(y[:int(0.2 * SR)]).max() + 1e-9)


def harp_string(f, ring=4.0, t60=6.0, seed=0):
    """vertical angular harp: finger pluck at mid-string (comb notch, P/2), soft 6 ms attack, dark, long decay,
    nearly one polarisation, no lyre bridge/body."""
    rng = np.random.default_rng(seed)
    P = SR / f
    L = int(round(P))
    e = rng.uniform(-1, 1, L)
    e = lp(np.tile(e - e.mean(), 3), 1100)[-L:]
    e = e - np.roll(e, L // 2)
    n = int((ring + 0.8) * SR)
    y = 0.85 * ks_core(e, n, P, loop_gain(f, t60)) + 0.15 * ks_core(e, n, P * 2 ** (-0.4 / 1200), loop_gain(f, t60 * 0.5))
    tt = np.arange(n) / SR
    y *= np.minimum(1, tt / 0.006) ** 1.5
    y *= release_env(n, ring, 0.12)
    return y / (np.abs(y[:int(0.25 * SR)]).max() + 1e-9)


LYRE_BODY = [(210, 5, 0.85), (390, 6, 0.5), (720, 7, 0.45), (1300, 8, 0.3)]


def lyre_body(x):
    y = 0.45 * x
    for f0, Q, a in LYRE_BODY:
        y = y + a * peak(x, f0, Q)
    return y


def harp_box(x):
    return lp(0.65 * x + 0.45 * peak(x, 160, 1.3) + 0.15 * peak(x, 470, 2.0), 3800)


# ================================================================ double pipe (one player, one breath)
def wavetable(K, fref, fc, even=0.3, M=4096):
    ph = np.arange(M) / M * 2 * np.pi
    tab = np.zeros(M)
    for k in range(1, K + 1):
        tab += (1.0 / k) * (1 if k % 2 else even) * np.exp(-k * fref / fc) * np.sin(k * ph)
    return tab / np.abs(tab).max()


def table_osc(tab, phase):
    M = len(tab)
    x = (phase / (2 * np.pi) * M) % M
    i = x.astype(int)
    fr = x - i
    return tab[i] * (1 - fr) + tab[(i + 1) % M] * fr


def double_pipe(notes, drone_env, mel_gain=1.0, breaths=()):
    """notes: (t, deg, beats, orn) on the melody pipe (deg 0 = D4). orn: 'g' upper grace, 't' trill.
    Returns (melody, drone, breath) mono arrays. Both pipes share one breath; no vibrato."""
    rng = R('pipe')
    breath = 10 ** (1.5 / 20 * noise1f(rng, N, (0.4, 1.5, 4.0)))
    tb = np.arange(N) / SR
    for a, b in breaths:                                  # the player breathes: both pipes stop together
        breath *= 1 - smoothstep(a, a + 0.04, tb) * (1 - smoothstep(b - 0.05, b, tb))
    # ---- melody pitch track (log2 freq), phase-continuous, with ornaments
    lf = np.full(N, np.log2(freq(7)))
    gate = np.zeros(N)
    artic = np.ones(N)
    onsets = []
    notes = sorted(notes)
    for i, (t, deg, bl, orn) in enumerate(notes):
        t = q(t)
        i0, i1 = int(t * SR), int((t + bl * BEAT) * SR)
        lf[i0:] = np.log2(freq(deg, 1, t))
        up = np.log2(freq(deg + 1, 1, t))
        if 'g' in orn:                                    # upper-neighbour grace, 45 ms
            lf[i0:i0 + int(0.045 * SR)] = up
        if 't' in orn:                                    # trill on the penultimate note, ~11 Hz, 60 % of the note
            tt = np.arange(int(0.6 * bl * BEAT * SR)) / SR
            sq = (np.sin(2 * np.pi * 11 * tt) > 0)
            seg = lf[i0:i0 + len(tt)]
            seg[sq] = up
        nxt = notes[i + 1][0] if i + 1 < len(notes) else None
        legato = nxt is not None and abs(q(nxt) - (t + bl * BEAT)) < 1e-6
        end = i1 + (int(0.01 * SR) if legato else -int(0.04 * SR))
        gate[i0:end] = 1
        k = int(0.03 * SR)
        artic[i0:i0 + k] *= 0.45 + 0.55 * np.sin(np.linspace(0, np.pi / 2, k)) ** 2   # finger articulation
        onsets.append(t)
    lf = uniform_filter1d(lf, int(0.018 * SR))            # 18 ms glides between notes
    gate = uniform_filter1d(gate, int(0.035 * SR))
    f = 2 ** lf
    ph = 2 * np.pi * np.cumsum(f) / SR
    amp = gate * artic * breath * mel_gain
    bright = np.clip(0.25 + 0.6 * (amp / (amp.max() + 1e-9)), 0, 1)
    dark_t, bright_t = wavetable(14, 440, 1300), wavetable(14, 440, 4200)
    mel = (1 - bright) * table_osc(dark_t, ph) + bright * table_osc(bright_t, ph)
    mel = mel * amp
    # reed buzz formant + breath noise + attack chiff
    nz = rng.standard_normal(N)
    mel = mel + 0.35 * peak(mel, 1500, 2.5) + 0.05 * bp(nz, 1200, 6000) * amp
    chiff = np.zeros(N)
    for t in onsets:
        n = int(0.03 * SR)
        place_mono(chiff, bp(rng.standard_normal(n), 1800, 5200) * np.exp(-np.arange(n) / SR / 0.008), t)
    mel = mel + 0.25 * chiff * breath
    # ---- drone pipe on D3 (the final), same breath
    dph = 2 * np.pi * np.cumsum(np.full(N, D3) * (1 + 0.0004 * noise1f(rng, N, (0.2, 0.8)))) / SR
    db = np.clip(0.2 + 0.5 * drone_env / (drone_env.max() + 1e-9), 0, 1)
    dr = (1 - db) * table_osc(wavetable(36, 147, 1000), dph) + db * table_osc(wavetable(36, 147, 2600), dph)
    dr = dr + 0.25 * peak(dr, 1400, 2.5) + 0.04 * bp(nz[::-1].copy(), 900, 4000)
    dr = dr * drone_env * breath
    return mel, dr


def place_mono(buf, sig, t0):
    i = int(round(t0 * SR))
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


# ================================================================ percussion
DRUM_MODES = np.array([1, 1.59, 2.14, 2.30, 2.65, 2.92, 3.16])


def frame_drum(kind, amp, seed):
    """modal membrane (inharmonic modes), <=4 % pitch bend over 30 ms, fingertip/palm slap."""
    rng = np.random.default_rng(seed)
    n = int(0.7 * SR)
    tt = np.arange(n) / SR
    f0 = 86 * (1 + 0.035 * np.exp(-tt / 0.01))
    if kind == 'dum':        # palm stroke near the centre
        A = np.array([1, .5, .35, .3, .2, .15, .1]); T = np.array([.35, .3, .24, .2, .15, .11, .08])
        slap = 0.35 * bp(rng.standard_normal(n), 1000, 4000) * np.exp(-tt / 0.0025)
    elif kind == 'slap':     # accented open slap
        A = np.array([.6, .55, .5, .45, .4, .35, .3]); T = np.array([.25, .2, .17, .15, .12, .1, .07])
        slap = 0.9 * bp(rng.standard_normal(n), 1000, 4500) * np.exp(-tt / 0.003)
    else:                    # 'tap': finger on the rim
        A = np.array([.08, .18, .25, .25, .22, .2, .16]); T = np.array([.12, .1, .08, .07, .06, .05, .04])
        slap = 0.55 * bp(rng.standard_normal(n), 2000, 5000) * np.exp(-tt / 0.004) \
            + 0.25 * np.sin(2 * np.pi * rng.uniform(450, 700) * tt) * np.exp(-tt / 0.02)
    ph0 = 2 * np.pi * np.cumsum(f0) / SR
    s = sum(a * np.sin(r * ph0 + rng.uniform(0, 6.28)) * np.exp(-tt / (d / 3)) for r, a, d in zip(DRUM_MODES, A, T))
    s = s * np.minimum(1, tt / 0.0008) + slap
    k = int(0.02 * SR)
    s[-k:] *= np.linspace(1, 0, k)
    return s * amp


def cymbal(amp, seed, dur=2.4):
    """small bronze cymbals: 50 inharmonic partials (25 beating pairs, 1-3 Hz apart), 900-9000 Hz,
    decays 0.6-1.8 s (higher = shorter), plus the strike."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for _ in range(25):
        f = np.exp(rng.uniform(np.log(900), np.log(9000)))
        T = rng.uniform(0.6, 1.8) * (1.25 - 0.45 * np.log(f / 900) / np.log(10))
        a = rng.uniform(0.4, 1.0) * (900 / f) ** 0.25
        for ff in (f, f + rng.uniform(1, 3)):
            s += a * np.sin(2 * np.pi * ff * tt + rng.uniform(0, 6.28)) * np.exp(-6.9 * tt / T)
    s = s / 25 + 0.25 * hp(rng.standard_normal(n), 4000) * np.exp(-tt / 0.004) \
        + 0.08 * bp(rng.standard_normal(n), 3000, 9000) * np.exp(-tt / 0.08)
    s *= np.minimum(1, tt / 0.0005)
    s[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return s * amp


# ================================================================ score
lyre_notes, harp_notes, pipe_notes, drum_hits, cym_hits = [], [], [], [], []


def lyre(t, deg, amp=0.5, ring=None, pan=-0.28, bright=0.6, beats=1.0):
    assert 0 <= deg <= 8, 'lyre stays within D3-E4 (9 strings)'
    lyre_notes.append(dict(t=q(t), deg=deg, amp=amp, ring=ring or max(1.6, beats + 1.2), pan=pan, bright=bright))


HARP_RANGE = (-3, 4)    # the on-screen harp (people.js) has 8 strings, ~0.84 m longest: A2..A3 (pass-4 NF-4)


def harp(t, deg, amp=0.4, ring=4.0, pan=0.32):
    assert HARP_RANGE[0] <= deg <= HARP_RANGE[1], 'harp stays within A2-A3 (8 strings, the prop on screen)'
    harp_notes.append(dict(t=q(t), deg=deg, amp=amp, ring=ring, pan=pan))


def strum(inst, degs, t, amp, spread=0.025, **kw):
    """block-and-strum: the open dyad strings are swept low to high from the grid point; others blocked"""
    for i, d in enumerate(sorted(degs)):
        fn = lyre if inst == 'lyre' else harp
        fn(q(t), d, amp=amp * (1 - 0.08 * i), **kw)
        (lyre_notes if inst == 'lyre' else harp_notes)[-1]['t'] = q(t) + i * spread


def phrase(inst, t0, seq, amp, **kw):
    for b, deg, bl, *orn in seq:
        if inst == 'lyre':
            lyre(t0 + b, deg, amp=amp, beats=bl, **kw)
        elif inst == 'harp':
            harp(t0 + b, deg, amp=amp, **kw)
        else:
            pipe_notes.append((q(t0 + b), deg, bl, orn[0] if orn else ''))


# degrees: 0 D3, 1 E3, 2 F3, 3 G3, 4 A3, 5 B3 (B-flat in s5), 6 C4, 7 D4, 8 E4; harp uses deg-7 for the low octave
# (8-string harp: -3 A2 .. 4 A3; dyads that went below A2 are inverted, fifth <-> fourth, same string pair)
# ---- s1 (0-9): open CBS dyads over the river; the drone pipe breathes in
strum('lyre', [0, 4], 1.0, 0.42, ring=3.5)        # D-A  (fifth, pair 1-5)
harp(1.0, -3, amp=0.25, ring=7.5)                 # soft A2 pedal (the harp's lowest string): the drone pipe only enters at 20.5
strum('lyre', [4, 7], 3.0, 0.38, ring=3.0)        # A-D' (fourth, pair 5-1')
strum('lyre', [0, 4], 5.0, 0.32, ring=3.0)
strum('lyre', [3, 7], 6.5, 0.36, ring=2.5)        # G-D' (fourth)
lyre(8.0, 4, amp=0.34, ring=2.0)
# ---- s2 (9-18.5): phrase a on the lyre, harp fifths/fourths on beats 1 and 3, crescendo to the cut
PHRASE_A = [(0, 4, 1), (1, 3, .5), (1.5, 2, .5), (2, 1, 1), (3, 0, 1), (4, 2, 1), (5, 4, .5), (5.5, 3, .5), (6, 4, 1), (7, 3, 1)]
phrase('lyre', 9.0, PHRASE_A, 0.5)
strum('lyre', [0, 4], 9.0, 0.3, ring=2.0)
for t, ds, a in [(9, [-3, 0], .38), (11, [-1, 2], .36), (13, [-3, 0], .4), (15, [0, 3], .42), (17, [-3, 1], .46)]:
    strum('harp', ds, t, a, spread=0.03)
lyre(17.0, 4, amp=0.5, beats=1)
strum('lyre', [3, 7], 18.0, 0.44, ring=1.5)
# ---- s3 (18.5-27.5): work song, lyre call / pipe answer over the frame drum (music ducked for the shadufs)
phrase('lyre', 19.0, [(0, 0, .5), (.5, 2, .5), (1, 3, 1)], 0.52)
harp(19.0, -3, amp=0.2, ring=2.5)                 # A2 pedal bridging to the drone's entry
strum('lyre', [4], 19.025, 0.3, ring=1.5)          # D3 is already in the phrase at 19.0: no doubled pluck
phrase('pipe', 21.0, [(0, 4, .5, 'g'), (.5, 3, .5), (1, 2, .5), (1.5, 1, .5)], 0)
strum('lyre', [3, 7], 23.0, 0.2, ring=1.5)                     # the call at 23.0 is a worker's (pass-3 fix 3)
phrase('pipe', 25.0, [(0, 6, .5, 'g'), (.5, 5, .5), (1, 4, .5), (1.5, 3, .5), (2, 1, 1)], 0)
# ---- s4 (27.5-37.5): phrase b on the pipe, harp in rising fifths, lyre fourths, building to E-A at 37
PHRASE_B = [(0, 4, 1, 'g'), (1, 6, .5), (1.5, 5, .5), (2, 4, 1), (3, 3, 1), (4, 4, .5), (4.5, 5, .5), (5, 6, 1),
            (6, 7, 1.5, 'g'), (7.5, 6, .5), (8, 5, .5, 't'), (8.5, 4, .5)]
phrase('pipe', 28.0, PHRASE_B, 0)
pipe_notes.append((37.0, 1, 0.5, ''))                         # E: suspension
for t, ds, a in [(28, [-3, 0], .42), (30, [-2, 1], .44), (32, [-1, 2], .46), (34, [0, 3], .5), (36, [-3, 1], .55)]:
    strum('harp', ds, t, a, spread=0.03)
for t, ds in [(29, [4, 7]), (31, [5, 8]), (33, [3, 6]), (35, [4, 7])]:
    strum('lyre', ds, t, 0.36, ring=1.6)
strum('lyre', [4, 8], 37.0, 0.5, ring=0.6)                    # suspended A-E
# ---- s5 (37.5-48): tutti on D-A at the summit cut, then drum out, retuned (B-flat) phrase for the couple
for t in (37.5, 39.5):
    strum('harp', [0, 4], t, 0.37, spread=0.045, ring=3.0)       # D3-A3: D in the bass at the summit cut (A2 under it read as a 6/4); wide sweep
    strum('lyre', [0, 4, 7], t + 0.5, 0.32, spread=0.045, ring=1.8)   # lyre answers on the 'and': peaks don't stack
strum('lyre', [4, 7], 41.0, 0.40, ring=1.0)
phrase('pipe', 37.5, [(0, 0, 2, 'g'), (2, 4, 1, 'g'), (3, 3, .5), (3.5, 4, .5, 't')], 0)
cym_hits.append((37.5, 0.7, 0.25, 0.03))                      # cymbal 30 ms after the strum: peaks don't stack
# retuned phrase a (B-flat at 47.5 forms a pure fourth over F)
phrase('lyre', 42.0, [(0, 4, 1), (1, 3, .5), (1.5, 2, .5), (2, 1, 1), (3, 0, 1), (4, 2, .5), (4.5, 3, .5), (5, 4, .5), (5.5, 5, .5)], 0.42)
# B-flat is a structural melody note (44.5, 47.5); every B-flat stops by 48.0, where B natural returns
phrase('pipe', 43.0, [(0, 4, 1.5, 'g'), (1.5, 5, .5), (2, 0, 2, 'g'), (4, 2, .5), (4.5, 5, .5, 'g')], 0)
lyre_notes[-1]['ring'] = 0.45                                   # lyre B-flat3 at 47.5, damped before the join
for t, ds, a, rg in [(42, [-2, 2], .31, 1.9), (44, [-3, 0], .26, 1.9), (46, [-2, 2], .31, 1.9)]:   # B-flat2-F3 fifths (pair 3-7 of the F2-B-flat2 fourth)
    strum('harp', ds, t, a, spread=0.055, ring=rg)
# ---- s6 (48-60): B natural returns; harp A3-D3 descent, final phrase lands on D-A at 55.5
phrase('harp', 48.0, [(0, 4, 1), (1, 3, .5), (1.5, 2, .5), (2, 1, 1), (3, 0, 1)], 0.45)   # A3-D3 descent on the harp's own octave
pipe_notes.append((48.0, 4, 1.0, 't'))
phrase('lyre', 51.0, [(0, 2, .5), (.5, 3, .5), (1, 4, .5), (1.5, 5, .5), (2, 4, .5), (2.5, 1, 1.5), (4, 2, .5)], 0.48)
phrase('pipe', 52.0, [(0, 4, 1, 'g'), (1, 4, .5), (1.5, 1, 1.5), (3, 2, .5, 't'), (3.5, 0, 1.0)], 0)
harp(55.0, -3, amp=0.22, ring=1.5)                # A2 bass step into the final D chord
for d, i, hp_ in [(0, 0, True), (4, 1, True), (4, 2, False), (7, 3, False)]:  # final D-A (harp D3-A3 + lyre A3-D4): D3 is the lowest note, rolled 60 ms so the limiter stays off it
    (harp if hp_ else lyre)(55.5, d, amp=0.42 if hp_ else 0.35, ring=4.5)   # lyre lighter: keeps the limiter off the chord
    (harp_notes if hp_ else lyre_notes)[-1]['t'] = 55.5 + 0.06 * i
cym_hits.append((55.5, 0.25, 0.0, 0.0))
assert max(n['t'] for n in lyre_notes + harp_notes) <= 55.75 and max(p[0] for p in pipe_notes) <= 56.0
assert len({p[0] for p in pipe_notes}) == len(pipe_notes), 'one pipe note per onset'
assert all(n['t'] + n['ring'] <= 48.0 + 1e-6 for n in lyre_notes + harp_notes if n['deg'] % 7 == 5 and RETUNE_T[0] <= n['t'] < 48.0), \
    'B-flat must stop before B natural returns at 48.0'

# ---- frame drum: 2-beat work pulse (palm stroke + finger taps, varied per cell), not an iqa'
rd = R('drum')
drum_hits.append((18.5, 'dum', 0.55))
for c in range(19, 37, 2):
    s4 = c >= 27.5
    v = 0.55 + (0.25 * (c - 27) / 10 if s4 else 0)
    drum_hits.append((c, 'dum', v))
    for off in (0.5, 1.0, 1.5):
        if rd.random() < (0.85 if s4 else 0.7):
            kind = 'dum' if (off == 1.0 and s4 and rd.random() < 0.5) else 'tap'
            drum_hits.append((c + off, kind, (0.45 if kind == 'dum' else 0.32) * (1.15 if s4 else 1.0)))
drum_hits = [h for h in drum_hits if h[0] < 36.75] + [(36.0, 'slap', 0.6), (36.5, 'tap', 0.4)]
# pass-4 NF-2: the random cell hits at 36.0 / 36.5 doubled the written slap and tap (0-8 ms flams): drop the random ones
# (h[0] < 35.9). Each hit keeps its pass-4 seed (3000 + position) so the timbre and timing of every other hit is unchanged.
_DRUM_DROP = {i for i, h in enumerate(drum_hits[:-2]) if h[0] >= 35.9}
for t in np.arange(37.5, 41.5, 1.0):
    drum_hits.append((t, 'dum', 0.7 if (t - 37.5) % 2 == 0 else 0.85))   # lighter on the strum downbeats
    if (t - 37.5) % 2 == 1:
        drum_hits.append((t + 0.5, 'slap', 0.4))                 # slap on the off-beats 39.0, 41.0 (clear of the strums)
    else:
        drum_hits.append((t + 0.5, 'tap', 0.3))
drum_hits.append((42.0, 'dum', 0.45))                            # lands the 42.0 hard cut with the harp strum
for t, v in [(48.0, 0.5), (50.0, 0.4)]:                # farewell pulse, then silence (52.0 hit dropped, pass-3 fix 4)
    drum_hits.append((t, 'dum', v))
DRUM_SEEDS = [3000 + i for i in range(len(drum_hits)) if i not in _DRUM_DROP]
drum_hits = [h for i, h in enumerate(drum_hits) if i not in _DRUM_DROP]
assert len({round(q(t), 3) for t, *_ in drum_hits}) == len(drum_hits), 'duplicate drum onsets (flams)'

# ================================================================ render music
# ---- camera (real basis) for synced panning (also places the s5 musicians)
def load_cameras():
    try:
        out = subprocess.run(['node', os.path.join(HERE, 'camera_dump.mjs'), '0.05'], cwd=ROOT, capture_output=True,
                             text=True, timeout=60, check=True).stdout
        cams = {k: np.array(v) for k, v in json.loads(out).items()}
        return cams, 'node:src/camera.js'
    except Exception as e:  # fallback: parse SHOTS and evaluate centripetal Catmull-Rom like three.js
        return parse_cameras(), f'python port ({type(e).__name__})'


def parse_cameras():
    src = open(os.path.join(ROOT, 'src', 'camera.js')).read()
    cams = {}
    num = r'(-?[\d.]+)'
    vec = r'\[\s*' + r'\s*,\s*'.join([num] * 3) + r'\s*\]'
    shots = list(re.finditer(r"name:\s*'(\w+)',\s*t0:\s*([\d.]+),\s*t1:\s*([\d.]+)", src))
    for si, m in enumerate(shots):
        body_ = src[m.end(): shots[si + 1].start() if si + 1 < len(shots) else len(src)]
        keys = [(np.array(list(map(float, k[0:3]))), np.array(list(map(float, k[3:6]))), float(k[6]))
                for k in re.findall(r'pos:\s*' + vec + r',\s*target:\s*' + vec + r',\s*fov:\s*' + num, body_)]
        t0, t1 = float(m.group(2)), float(m.group(3))
        rows = []
        for t in np.arange(t0 - 0.5, t1 + 0.5 + 1e-9, 0.05):
            u = (t - t0) / (t1 - t0)
            first, last = si == 0, si == len(shots) - 1
            ez = u * u * (3 - 2 * u)
            e = 0.15 * ez + 0.85 * u if first else (0.4 * smoothstep(0, 1, u) + 0.6 * u if last else u)
            ec = min(1, max(0, e))
            P_ = crom([k[0] for k in keys], ec); T_ = crom([k[1] for k in keys], ec)
            over = e - ec
            if over:
                for arr, pts in ((P_, [k[0] for k in keys]), (T_, [k[1] for k in keys])):
                    tan = crom(pts, min(1, ec + 1e-4)) - crom(pts, max(0, ec - 1e-4)); L_ = curve_len(pts)
                    arr += tan / (np.linalg.norm(tan) + 1e-12) * over * L_
            nk = len(keys) - 1; fi = ec * nk; i = min(nk - 1, int(fi)); fr = fi - i
            rows.append([t, *P_, *T_, keys[i][2] + (keys[i + 1][2] - keys[i][2]) * fr])
        cams[m.group(1)] = np.array(rows)
    return cams


def crom(pts, t):
    pts = [np.asarray(p, float) for p in pts]
    l = len(pts); p = (l - 1) * t; ip = int(np.floor(p)); w = p - ip
    if w == 0 and ip == l - 1:
        ip, w = l - 2, 1.0
    tmp = None
    p0 = pts[ip - 1] if ip > 0 else 2 * pts[0] - pts[1]
    p1, p2 = pts[ip], pts[ip + 1]
    if ip + 2 < l:
        p3 = pts[ip + 2]
    else:
        p3 = 2 * pts[-1] - pts[-2]
        if ip == 0:
            p0 = p3  # three.js shares one temp vector for both extrapolated points
    dt0, dt1, dt2 = (np.sum((a_ - b_) ** 2) ** 0.25 for a_, b_ in ((p0, p1), (p1, p2), (p2, p3)))
    if dt1 < 1e-4: dt1 = 1.0
    if dt0 < 1e-4: dt0 = dt1
    if dt2 < 1e-4: dt2 = dt1
    t1 = ((p1 - p0) / dt0 - (p2 - p0) / (dt0 + dt1) + (p2 - p1) / dt1) * dt1
    t2 = ((p2 - p1) / dt1 - (p3 - p1) / (dt1 + dt2) + (p3 - p2) / dt2) * dt1
    c0, c1, c2, c3 = p1, t1, -3 * p1 + 3 * p2 - 2 * t1 - t2, 2 * p1 - 2 * p2 + t1 + t2
    return c0 + c1 * w + c2 * w * w + c3 * w ** 3


def curve_len(pts, n=200):
    P_ = np.array([crom(pts, u) for u in np.linspace(0, 1, n + 1)])
    return float(np.sum(np.linalg.norm(np.diff(P_, axis=0), axis=1)))


CAMS, CAM_SRC = load_cameras()


def load_fauna():
    try:
        out = subprocess.run(['node', os.path.join(HERE, 'fauna_dump.mjs')], cwd=ROOT, capture_output=True, text=True,
                             timeout=60, check=True).stdout
        return json.loads(out)
    except Exception:
        return {'waders': [], 'hoopoe': None, 'doves': [], 'sparrows': [], 'musicians': {}}


FAUNA = load_fauna()


def shot_at(t):
    for name, rows in CAMS.items():
        if rows[0, 0] + 0.5 <= t < rows[-1, 0] - 0.5:
            return name
    return list(CAMS)[-1]


ASPECT = 1920 / 804


def project(shot, t, src):
    """screen x in NDC (-1..1 = frame edges), depth, distance for a world point at time t"""
    c = CAMS[shot]
    row = np.array([np.interp(t, c[:, 0], c[:, j]) for j in range(1, 8)])
    pos, tgt, fov = row[0:3], row[3:6], row[6]
    fw = tgt - pos; fw /= np.linalg.norm(fw)
    right = np.array([-fw[2], 0.0, fw[0]]); right /= np.linalg.norm(right)   # fw x up (three.js camera right)
    up = np.cross(right, fw)
    rel = np.asarray(src, float) - pos
    z = rel @ fw
    th = np.tan(np.radians(fov) / 2)
    x = (rel @ right) / (max(z, 0.3) * th * ASPECT)
    y = (rel @ up) / (max(z, 0.3) * th)
    return x, y, z, float(np.linalg.norm(rel))


mus = {k: np.zeros((2, N)) for k in ('lyre', 'harp', 'pipe', 'drone', 'drum', 'cym', 'symp')}


def damp_on_restrike(notes):
    for n in notes:
        later = [m['t'] for m in notes if m['deg'] == n['deg'] and m['t'] > n['t'] + 1e-6]
        if later:
            n['ring'] = min(n['ring'], min(later) - n['t'])


damp_on_restrike(lyre_notes)
damp_on_restrike(harp_notes)
def musician_pan(t, who, default):
    """s5 / early s6: the lyre and harp sit where the on-screen musicians are (projected, kept within +-0.8)"""
    src = FAUNA.get('musicians', {}).get(who)
    if src is None or not (37.5 <= t < 51.0):
        return default
    x, y, z, d = project(shot_at(t), t, np.array(src))
    if z <= 0:
        return default
    w = 1.0 if t < 48.5 else max(0.0, (51.0 - t) / 2.5)          # ease back to the score's layout as the camera rises
    return float(np.clip(0.8 * x, -0.8, 0.8) * w + default * (1 - w))


MUSICIAN_PANS = {}
lyre_mono = np.zeros(N)
for i, n in enumerate(lyre_notes):
    n['pan'] = musician_pan(n['t'], 'lyre', n['pan'])
    f = freq(n['deg'], 0, n['t'])
    s = lyre_string(f, n['ring'], n['bright'], seed=1000 + i) * n['amp']
    place(mus['lyre'], s, n['t'], n['pan'])
    place_mono(lyre_mono, s, n['t'])
for i, n in enumerate(harp_notes):
    n['pan'] = musician_pan(n['t'], 'harp', n['pan'])
    f = freq(n['deg'], 0, n['t'])
    s = harp_string(f, n['ring'], t60=7.0 if f < 120 else 5.0, seed=2000 + i) * n['amp']
    place(mus['harp'], s, n['t'], n['pan'] - 0.05 * n['deg'] / 7)
mus['lyre'] = 2.8 * np.stack([lyre_body(mus['lyre'][0]), lyre_body(mus['lyre'][1])])
mus['harp'] = np.stack([harp_box(mus['harp'][0]), harp_box(mus['harp'][1])])
# A2-A3 range (pass-4 NF-4): the higher strings carry fewer partials near 1 kHz than the old D2-G2 ones did, so the
# 500 Hz octave rose re 1 kHz; a gentle lift at 1.1 kHz (and a small dip at 440) keeps it <= +2.5 dB in every shot
mus['harp'] = lfilter(*rbj('peak', 1100, 3.0, 0.9), lfilter(*rbj('peak', 440, -1.5, 0.9), mus['harp'], axis=-1), axis=-1)
# sympathetic ringing of the undamped open strings D3, G3, A3, D4 (fed 3 % of every pluck)
symp = np.zeros(N)
for d in (0, 3, 4, 7):
    f = D3 * ISARTUM[d % 7] * 2 ** (d // 7)
    symp += ks_core(0.03 * lyre_mono, N, SR / f, loop_gain(f, 4.0))
symp = lyre_body(hp(symp, 120)) * 0.11
place(mus['symp'], symp, 0, -0.2)

drone_env = env_lin([(0, 0), (20.5, 0), (21.0, 0.6), (27.5, 0.6), (37.5, 0.95), (41.5, 0.9),
                     (43, 0.55), (48, 0.55), (56, 0.6), (60, 0.6)])
# shared breath gaps (0.3 s, both pipes): placed where the melody pipe rests or ends a note, never across an onset
BREATHS = [(24.3, 24.6), (27.65, 27.95), (36.66, 36.94), (42.6, 42.9), (51.5, 51.8)]
assert not any(a - 0.03 < q(p[0]) < b + 0.03 for a, b in BREATHS for p in pipe_notes), 'breath gap across a pipe onset'
pmel, pdr = double_pipe(pipe_notes, drone_env, breaths=BREATHS)
pmel = pmel * env_lin([(0, 1), (51.5, 1), (51.9, 10 ** (-1.5 / 20)), (60, 10 ** (-1.5 / 20))])   # farewell recedes
place(mus['pipe'], pmel * 0.19, 0, 0.0)          # centred: score, not the on-screen players
# -4 dB at 460 Hz (Q 0.9) on the pipe for the whole film: its fundamentals (D4-A4) pile up in the 500 Hz octave
mus['pipe'] = lfilter(*rbj('peak', 460, -4.0, 0.9), mus['pipe'], axis=-1)
place(mus['drone'], pdr * 0.095, 0, 0.0)                          # drone pipe ~8 dB under the melody pipe

for (t, kind, v), sd in zip(drum_hits, DRUM_SEEDS):
    rh = np.random.default_rng(sd)
    tq = q(t) + rh.uniform(-0.004, 0.004)                         # +-4 ms human timing, on the master grid
    place(mus['drum'], frame_drum(kind, v * 10 ** (rh.uniform(-2, 2) / 20), sd), tq, 0.0)
mus['drum'] = hp(mus['drum'], 55, 2)
# drum bus peak control (fast look-ahead, ~6 dB on the hardest slaps) so the master limiter stays light
_pk = np.abs(mus['drum']).max(0)
_c = 10 ** (-9 / 20) * _pk.max()
_g = minimum_filter1d(np.minimum(1, _c / np.maximum(_pk, 1e-12)), int(0.003 * SR))
mus['drum'] *= uniform_filter1d(minimum_filter1d(_g, int(0.03 * SR)), int(0.003 * SR))[None]
for i, (t, a, pn, dt) in enumerate(cym_hits):
    place(mus['cym'], cymbal(a, 4000 + i), q(t) + dt, pn)

# arc: per-shot music level (the peak lands on the summit cut) and the shaduf duck (-1 dB in s3)
arc = env_lin([(0, 0.75), (8.6, 0.8), (9.4, 0.85), (18.1, 1.15), (18.9, 1.0), (27.1, 1.0), (27.9, 0.775),
               (37.0, 0.87), (37.5, 1.38), (41.5, 1.3), (42.1, 1.3), (47.5, 1.2), (48, 1.05), (50.5, 0.95), (53.5, 0.86),
               (55.3, 0.86), (55.5, 1.0), (60, 1.0)])
duck = env_lin([(0, 1), (18.2, 1), (18.6, 10 ** (-1 / 20)), (27.4, 10 ** (-1 / 20)), (27.8, 1), (60, 1)])
WET_GROUP = ('pipe', 'drone', 'drum', 'cym')                   # centred and wetter: read as score (pass-3 fix 2)


def bus_eq(x):
    x = x * (arc * duck)[None]
    x = lfilter(*rbj('hshelf', 6000, 2.5, 0.707), x, axis=-1)    # air: +2.5 dB above 6 kHz
    return lfilter(*rbj('peak', 500, -3.5, 0.75), x, axis=-1)     # 500 Hz octave <= +2.5 dB re 1 kHz (pass-3 fix 6)


music_wet_grp = bus_eq(sum(v for k, v in mus.items() if k in WET_GROUP))
music_dry_grp = bus_eq(sum(v for k, v in mus.items() if k not in WET_GROUP))
music_dry = music_wet_grp + music_dry_grp


def gain_curve(g0, look, hold, rate=25.0):
    """gain computer shared by the bus control and the master limiter (dB domain). g0 = required gain per sample.
    Attack: look-ahead only (max over +-look, then a centred (look+1)-sample ramp), so the gain is fully down at
    the peak and starts no earlier than `look` before it. Release (pass-3 fix): hold for `hold` s AFTER the peak
    (backward-looking max; the old hold ran forwards, i.e. before the peak), then a linear ramp back to unity
    at `rate` dB/s (cumulative max of r[j] + s*j, minus s*i)."""
    r = -20 * np.log10(np.minimum(1.0, np.maximum(g0, 1e-6)))
    L = max(1, int(look * SR))
    ra = uniform_filter1d(maximum_filter1d(r, 2 * L + 1), L + 1)
    H = max(1, int(hold * SR))
    rh = maximum_filter1d(r, H, origin=(H - 1) // 2)                  # out[i] = max(r[i-H+1 .. i])
    sl = rate / SR
    j = np.arange(len(r)) * sl
    rr = np.maximum.accumulate(rh + j) - j                            # linear release after the hold
    return 10 ** (-np.maximum(np.maximum(ra, rr), r) / 20)


def peak_ctrl(x, thr, att=0.005, rel=0.12):
    """music-bus peak control: 5 ms look-ahead attack, hold + release 120 ms after the peak"""
    pk = np.abs(x).max(0)
    g0 = np.minimum(1.0, thr / np.maximum(pk, 1e-12))
    return gain_curve(g0, att, rel * 0.5)


_env10 = maximum_filter1d(np.abs(music_dry).max(0), int(0.01 * SR))
MUS_THR = np.percentile(_env10[int(9 * SR):], 99.6)
MUS_GR = peak_ctrl(music_dry, MUS_THR)
_ipk = int(np.argmax(np.abs(music_dry).max(0) / MUS_THR))
assert _ipk - 0.006 * SR <= np.argmin(MUS_GR) <= _ipk + 0.13 * SR, 'bus gain reduction must follow, not precede, the peak'
music_dry = music_dry * MUS_GR[None]
music_wet_grp = music_wet_grp * MUS_GR[None]; music_dry_grp = music_dry_grp * MUS_GR[None]
print(f'music bus peak control: max GR {-20 * np.log10(MUS_GR.min()):.1f} dB at {np.argmin(MUS_GR) / SR:.2f} s, '
      f'{(MUS_GR < 10 ** (-1 / 20)).sum() / SR:.2f} s over 1 dB')


# ================================================================ reverbs
def music_ir():
    """open terrace between brick walls: ERs at 11/17/23/31/43 ms, 20 ms predelay, band-dependent T60
    (2.0 s <500 Hz, 1.6 s 0.5-3 kHz, 1.0 s >3 kHz)"""
    rng = R('irm')
    n = int(2.4 * SR)
    tt = np.arange(n) / SR
    ir = np.zeros((2, n))
    for ch in range(2):
        z = rng.standard_normal(n)
        tail = lp(z, 500, 4) * np.exp(-6.9 * tt / 2.0) + bp(z, 500, 3000, 3) * np.exp(-6.9 * tt / 1.6) \
            + hp(z, 3000, 4) * np.exp(-6.9 * tt / 1.0)
        tail *= np.clip((tt - 0.02) / 0.03, 0, 1)
        ir[ch] = tail / np.sqrt(np.sum(tail ** 2))
        for k, (ms, g) in enumerate([(11, .55), (17, .45), (23, .4), (31, .32), (43, .26)]):
            j = int((ms + (1.3 if (k + ch) % 2 else 0)) * SR / 1000)
            ir[ch, j] += g * (0.8 if (k + ch) % 2 else 1.0)
    return ir


def amb_ir():
    """ambience: discrete wall reflections only (no diffuse tail)"""
    rng = R('ira')
    n = int(0.12 * SR)
    ir = np.zeros((2, n))
    for ch in range(2):
        for ms in (7, 13, 19, 29, 41, 58, 77):
            ir[ch, int((ms + rng.uniform(-1.5, 1.5)) * SR / 1000)] += rng.uniform(0.25, 0.55) * np.exp(-ms / 60)
        ir[ch] = lp(ir[ch], 5000)
    return ir


def convolve(x, ir, mix, norm=True):
    wet = np.stack([fftconvolve(x[c], ir[c])[:N] for c in range(2)])
    return x * (1 - mix) + wet * mix


_IRM = music_ir()
music = convolve(music_dry_grp, _IRM, 0.15) + convolve(music_wet_grp, _IRM, 0.3)

# ================================================================ ambience
amb = {k: np.zeros((2, N)) for k in ('river', 'wind', 'casc', 'city', 'birds')}
rng = R('river')
a, b = bp(rng.standard_normal(N), 150, 1100), bp(rng.standard_normal(N), 150, 1100)
am = 10 ** (0.2 * noise1f(rng, N, (0.25, 0.8, 1.8)))                       # ~5 dB slow level movement
body = np.stack([a + 0.5 * b, a - 0.5 * b]) * am[None] * 0.7
hiss = bp(rng.standard_normal((2, N)), 1500, 5000) * 0.08 * am[None]
lap = np.zeros((2, N))
tq_ = 0.0
while tq_ < DUR:                                                             # lapping against the reed beds
    tq_ += rng.exponential(1 / 4.5)
    d = rng.uniform(0.08, 0.25); n = int(d * SR); tt = np.arange(n) / SR
    lo = rng.uniform(200, 450)
    blob = bp(rng.standard_normal(n), lo, lo * rng.uniform(2, 3)) * np.minimum(1, tt / 0.006) * np.exp(-tt / (d / 3))
    if rng.random() < 0.35:
        fb = rng.uniform(350, 900); blob[:n // 2] += 0.4 * np.sin(2 * np.pi * fb * (1 + 0.15 * tt[:n // 2] / d) * tt[:n // 2]) * np.exp(-tt[:n // 2] / 0.02)
    place(lap, blob * rng.uniform(0.6, 1.6), tq_, rng.uniform(-0.6, 0.6))
reeds = hp(rng.standard_normal((2, N)), 2500) * (0.5 + 0.5 * np.clip(lp(rng.standard_normal(N), 2) * 8, 0, 2))[None] * 0.025
river = body + hiss + 1.3 * lap + reeds
river_env = env_lin([(0, 0.0), (0.8, 0.3), (8.98, 0.3), (9.02, 0.03), (18.125, 0.03), (18.875, 0.12), (27.0, 0.12), (28.0, 0.02),
                     (37.5, 0.0), (48, 0.0), (53, 0.04), (60, 0.12)])
amb['river'] = river * river_env[None]

# palm fronds: smooth wind + crackle whose density follows the gusts
rng = R('wind')
gust = lp(rng.standard_normal(N), 0.35); gust = (gust - gust.min()) / (gust.max() - gust.min())
wind = bp(rng.standard_normal((2, N)), 350, 3000) * (0.25 + gust)[None]
crk = (rng.random((2, N)) < (gust ** 2 * 0.012)[None]) * rng.uniform(-1, 1, (2, N))
wind = wind + 1.8 * bp(crk, 2000, 8000)
amb['wind'] = wind * env_lin([(0, 0.02), (9, 0.04), (18.5, 0.035), (27.5, 0.04), (37.5, 0.055), (48, 0.06), (60, 0.05)])[None]

# distant city / workers
rng = R('city')
city = lp(bp(rng.standard_normal((2, N)), 150, 1200), 900) * (10 ** (0.25 * noise1f(rng, N, (0.3, 1.0, 3.0))))[None]
amb['city'] = city * env_lin([(0, 0), (9, 0.02), (12, 0.035), (18.5, 0.03), (27.5, 0.018), (48, 0.018), (54, 0.035), (60, 0.03)])[None]


def spatialise(buf, sig, t0, shot, src, amp_fn, lp_off=2000.0, events=None, tag='', off_gain=0.25):
    """place a world-located event: pan from the camera's right vector, level from distance, off-screen
    sources at -12 dB and low-passed; parameters follow the moving camera every 50 ms"""
    n = len(sig)
    ts = t0 + np.arange(0, n / SR + 0.05, 0.05)
    xs, ins, gs = [], [], []
    for t in ts:
        x, y, z, d = project(shot, t, src)
        inside = 1.0 if (z > 0 and abs(x) <= 1.0 and abs(y) <= 1.1) else 0.0
        xs.append(np.clip(0.85 * x, -0.95, 0.95) if z > 0 else 0.95 * (np.sign(x) or 1.0))
        ins.append(inside); gs.append(amp_fn(d))
    tt = t0 + np.arange(n) / SR
    pan = np.interp(tt, ts, xs)
    inside = uniform_filter1d(np.interp(tt, ts, ins), int(0.1 * SR))
    g = np.interp(tt, ts, gs) * (off_gain + (1 - off_gain) * inside)
    s = sig * inside + lp(sig, lp_off, 2) * (1 - inside)
    place(buf, s, t0, pan, g)
    if events is not None:
        x, y, z, d = project(shot, t0 + n / SR / 2, src)
        events.append(dict(kind=tag, t0=round(t0, 4), t1=round(t0 + n / SR, 4), x_ndc=round(float(x), 3),
                           pan=round(float(pan[n // 2]), 3), dist=round(d, 2), src=[float(v) for v in src], tmid=round(t0 + n / SR / 2, 4), in_frame=bool(inside[n // 2] > 0.5)))


# ---- shaduf water stair: geometry + timing (life.js makeShaduf, seed 300 + k)
def mulberry32(seed):
    a = [seed & 0xFFFFFFFF]

    def imul(x, y):
        return (x * y) & 0xFFFFFFFF

    def r():
        a[0] = (a[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = a[0]
        t = imul(t ^ (t >> 15), 1 | t)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


def read_layout():
    src = open(os.path.join(ROOT, 'src', 'lib', 'layout.js')).read()
    m = re.search(r'WATERSTAIR\s*=\s*\{([^}]*)\}', src)
    ws = {k: float(v) for k, v in re.findall(r'(\w+)\s*:\s*(-?[\d.]+)', m.group(1))} if m else {}
    m = re.search(r'RIVER\s*=\s*\{([^}]*)\}', src)
    rv = {k: float(v) for k, v in re.findall(r'(\w+)\s*:\s*(-?[\d.]+)', m.group(1))} if m else {}
    ws = {'z': -67, 'x0': -84, 'stages': 11, 'dx': 4.6, 'dy': 2.5, **ws}
    return ws, rv.get('level', -2.6)


SHADUF_SRC = 'layout formula'


def shaduf_list():
    ws, level = read_layout()
    # architecture.js buildWaterStair: basin 0 is the river itself; basin k>=1 sits on platform y1 + (k-1)*dy
    basins = [np.array([ws['x0'] - 1.6, level, ws['z'] + 2.4])]
    basins += [np.array([ws['x0'] + k * ws['dx'], ws.get('y1', 0.3) + (k - 1) * ws['dy'] + 0.45, ws['z'] + 2.4])
               for k in range(1, int(ws['stages']) + 1)]
    out = []
    for k in range(int(ws['stages'])):
        lo, hi = basins[k], basins[k + 1]
        r = mulberry32(300 + k)
        period = 6.5 + r() * 1.5
        off = r() * period
        pivot = np.array([(lo[0] + hi[0]) / 2 + 0.3, hi[1] - 0.45 + 3.1, lo[2] - 1.7])
        out.append(dict(k=k, period=period, off=off, pivot=pivot, lower=lo, upper=hi, pour_h=0.4,
                        stand=np.array([(lo[0] + hi[0]) / 2 + 0.3, lo[1] + 0.9, lo[2] - 2.6]),
                        phases=dict(dip=(0.0, 0.12), lift=(0.12, 0.45), swing=(0.4, 0.6), pour=(0.622, 0.735), ret=(0.75, 0.98))))
    # preferred: the shadufs exactly as the scene builds them (people.js makeShaduf via tools/shaduf_dump.mjs):
    # pivot P, dip point D (lower tank / river), pour point U over the upper tank, and the sampled bucket trace,
    # from which the water-entry and spill (tilt > 0.3) phases are measured rather than assumed
    global SHADUF_SRC
    try:
        J = json.loads(subprocess.run(['node', os.path.join(HERE, 'shaduf_dump.mjs'), '16', '30', '0.01'], cwd=ROOT,
                                      capture_output=True, text=True, timeout=120, check=True).stdout)
        for it in J:
            sd = out[it['k']]
            tr = np.array(it['trace'])                      # t, bx, by, bz, spill, lift, u
            lo_y, up_y = it['lower'][1], it['upper'][1]
            sd.update(period=it['period'], off=it['off'], pivot=np.array(it['P']),
                      lower=np.array([it['D'][0], lo_y, it['D'][2]]), upper=np.array([it['U'][0], up_y, it['U'][2]]),
                      pour_h=max(0.05, it['U'][1] - up_y))
            if it.get('stand'):
                sd['stand'] = np.array(it['stand'], float) + np.array([0, 1.6, 0])   # operator's mouth above the stand
            sp = tr[tr[:, 4] > 0.5, 6]
            enter = [tr[i, 6] for i in range(1, len(tr)) if tr[i - 1, 2] > lo_y >= tr[i, 2]]
            if len(sp):
                sd['phases']['pour'] = (float(sp.min()), float(sp.max()))
            if enter:
                e_u = float(np.median(enter))                   # bucket meets the water at u ~ 0.96
                sd['phases']['dip'] = (e_u - 1 + 0.035, 0.12)   # scoop event starts at dip[0] - 0.035
        SHADUF_SRC = 'node:people.js makeShaduf'
    except Exception as e:
        SHADUF_SRC = f'layout formula ({type(e).__name__})'
    jf = os.path.join(HERE, 'shaduf_timing.json')
    if os.path.exists(jf):                       # contract from the geometry agent, if present: it wins
        J = json.load(open(jf))
        items = J.get('shadufs', J) if isinstance(J, dict) else J
        for it in items:
            k = int(it.get('k', it.get('index', -1)))
            if 0 <= k < len(out):
                for key in ('period', 'off'):
                    if key in it: out[k][key] = float(it[key])
                for key in ('pivot', 'lower', 'upper'):
                    if key in it: out[k][key] = np.array(it[key], float)
                if 'pour_h' in it: out[k]['pour_h'] = float(it['pour_h'])
                if 'phases' in it: out[k]['phases'].update({p: tuple(v) for p, v in it['phases'].items()})
        if isinstance(J, dict) and 'phases' in J:
            for s in out: s['phases'].update({p: tuple(v) for p, v in J['phases'].items()})
    return out


def bubble(rng, f, dur, amp, rise=0.1):
    n = int(dur * SR); tt = np.arange(n) / SR
    fr = f * (1 + rise * tt / dur)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / (dur / 4)) * np.minimum(1, tt / 0.001) * amp


def creak_sound(rng, D, rising=True, strength=1.0):
    """stick-slip friction at the pivot through three sustained wooden resonances + an intermittent rope squeak.
    Pulse rate and level follow the beam's angular velocity (smoothstep derivative)."""
    n = int(D * SR); tt = np.arange(n) / SR; u = tt / D
    vel = 6 * u * (1 - u) / 1.5
    rate = (16 + 34 * vel + (12 * u if rising else 12 * (1 - u))) * (1 + 0.18 * noise1f(rng, n, (6, 20)))
    ph = np.cumsum(rate) / SR
    imp = np.zeros(n); idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    imp[idx] = rng.uniform(0.4, 1.0, len(idx))
    exc = lfilter([1], [1, -0.6], imp) + 0.03 * rng.standard_normal(n) * vel
    # broadband pivot friction: low-Q wooden resonances well above the music's register (pass 3)
    wood = 1.0 * peak(exc, 380 * rng.uniform(0.75, 1.25), 5) + 0.8 * peak(exc, 850 * rng.uniform(0.75, 1.25), 6) \
        + 0.5 * peak(exc, 1700 * rng.uniform(0.75, 1.25), 6)
    fs = rng.uniform(1300, 2200) * (1 + (0.12 * u if rising else -0.08 * u)) * (1 + 0.02 * noise1f(rng, n, (8, 25)))
    squeak_gate = np.clip(lp(imp, 40) * 30, 0, 1) * (rng.random() < 0.45) * np.clip(vel - 0.3, 0, 1)
    squeak = 0.25 * np.sin(2 * np.pi * np.cumsum(fs) / SR) * squeak_gate
    e = np.clip(vel, 0, 1) ** 2.2 * np.minimum(1, tt / 0.03) * np.minimum(1, (D - tt) / 0.05)
    wood = wood / (np.sqrt(np.mean(wood[n // 4: 3 * n // 4] ** 2)) + 1e-12)          # unit RMS in the middle of the move
    sq = squeak / (np.abs(squeak).max() + 1e-9)
    return 0.1 * (wood + 0.35 * sq) * e * strength


def scoop_sound(rng, D):
    """bucket hits the basin water, fills with a gurgle"""
    n = int(D * SR); tt = np.arange(n) / SR
    plop = 0.8 * np.sin(2 * np.pi * np.cumsum(np.linspace(260, 420, n)) / SR) * np.exp(-tt / 0.025)
    slosh = bp(rng.standard_normal(n), 250, 1800) * (1 + 0.8 * noise1f(rng, n, (6, 14))).clip(0) * np.exp(-tt / (D / 2.5)) * 0.5
    s = plop + slosh
    for _ in range(rng.integers(8, 16)):
        t0 = rng.uniform(0.02, D * 0.8); b_ = bubble(rng, rng.uniform(300, 900), rng.uniform(0.02, 0.06), rng.uniform(0.2, 0.5))
        i = int(t0 * SR); s[i:i + len(b_)] += b_[:max(0, n - i)]
    return 0.1 * s * np.minimum(1, tt / 0.002) / (np.sqrt(np.mean(s[:n // 2] ** 2)) + 1e-12)


def pour_sound(rng, D, fall):
    """the bucket tips: a gush (300-4000 Hz noise, random 8-20 Hz AM) lands in the upper basin after the fall
    delay sqrt(2h/g), with an impact and Minnaert bubbles (600-2500 Hz, rising ~10 %)"""
    delay = np.sqrt(2 * fall / 9.81)
    n = int((D + delay + 0.4) * SR); tt = np.arange(n) / SR
    flow = smoothstep(delay, delay + 0.08, tt) * (1 - smoothstep(delay + D * 0.35, delay + D * 0.7, tt))
    amf = rng.uniform(8, 20)
    am_ = 1 + 0.5 * np.sin(2 * np.pi * amf * tt + 3 * noise1f(rng, n, (3,))) + 0.3 * noise1f(rng, n, (20, 40))
    gush = bp(rng.standard_normal(n), 300, 4000) * am_.clip(0) * flow
    imp = np.zeros(n); i0 = int(delay * SR)
    k_ = int(0.05 * SR)
    imp[i0:i0 + k_] = bp(rng.standard_normal(k_), 200, 2500) * np.exp(-np.arange(k_) / SR / 0.012) * 1.4
    s = gush + imp
    for _ in range(rng.integers(8, 16)):
        t0 = delay + rng.uniform(0, D); b_ = bubble(rng, rng.uniform(600, 2500), rng.uniform(0.02, 0.06), rng.uniform(0.3, 0.7))
        i = int(t0 * SR); s[i:i + len(b_)] += b_[:max(0, n - i)]
    # a little spill from the lip before it reaches the basin
    s += 0.15 * bp(rng.standard_normal(n), 1500, 6000) * smoothstep(0, 0.08, tt) * (1 - smoothstep(0.3, 0.6, tt))
    return 0.1 * s / (np.sqrt(np.mean(s[int(delay * SR):int((delay + D) * SR)] ** 2)) + 1e-12), delay


def drips(rng, D):
    n = int(D * SR); s = np.zeros(n)
    for _ in range(rng.integers(3, 7)):
        t0 = rng.uniform(0.05, D - 0.08); b_ = bubble(rng, rng.uniform(1200, 3000), rng.uniform(0.015, 0.035), 0.12, 0.15)
        i = int(t0 * SR); s[i:i + len(b_)] += b_[:max(0, n - i)]
    return s


sfx = np.zeros((2, N))
sfx_creak = np.zeros((2, N))
EVENTS = []
PLAN = []
S3 = ('s3_shadufs', 18.5, 27.5)
win0, win1 = S3[1] - XF[18.5] / 2, S3[2] + XF[27.5] / 2
creak_amp = lambda d: 1.6 / max(1.0, d / 8)
water_amp = lambda d: 1.1 / max(1.0, d / 8)
SHADUFS = shaduf_list()
for sh in SHADUFS:
    rs = np.random.default_rng(5000 + sh['k'])
    Pd, ph = sh['period'], sh['phases']
    for ncyc in range(-2, 8):
        base = ncyc * Pd - sh['off']                        # u = 0 here, i.e. ((t + off) % period) == 0
        def T(u): return base + u * Pd
        if T(1.0) < win0 - 1 or T(0.0) > win1:
            continue
        evs = [('lift', ph['lift'], sh['pivot'], lambda D: creak_sound(rs, D, True, 1.0), creak_amp),
               ('swing', ph['swing'], sh['pivot'], lambda D: creak_sound(rs, D, True, 0.15), creak_amp),
               ('return', ph['ret'], sh['pivot'], lambda D: creak_sound(rs, D, False, 0.3), creak_amp),
               ('scoop', (ph['dip'][0] - 0.035, ph['dip'][1] - 0.02), sh['lower'], lambda D: scoop_sound(rs, D), water_amp),
               ('drips', (ph['lift'][0] + 0.02, ph['lift'][1]), sh['lower'], lambda D: drips(rs, D), water_amp)]
        for tag, (u0, u1), src, make, af in evs:
            t0, D = T(u0), (u1 - u0) * Pd
            if t0 + D < win0 or t0 > win1:
                continue
            PLAN.append(dict(tag=tag, t0=t0, D=D, src=src, make=make, af=af))
        u0, u1 = ph['pour']
        if win0 - 1 < T(u0) < win1:
            s, delay = pour_sound(rs, (u1 - u0) * Pd, sh['pour_h'])
            PLAN.append(dict(tag='pour', t0=T(u0), D=None, src=sh['upper'], make=(lambda s_: (lambda D: s_))(s), af=water_amp))
# only the 2 nearest in-frame lifts sounding at a moment play at full level; the others drop 16 dB (gaps)
for ev in PLAN:
    tm = ev['t0'] + (ev['D'] or 0.5) / 2
    x, y, z, d = project(S3[0], tm, ev['src'])
    ev['inframe'] = z > 0 and abs(x) <= 1.0 and abs(y) <= 1.1
    ev['dist'] = d
creaks = [e for e in PLAN if e['tag'] in ('lift', 'swing', 'return')]
for e in creaks:                     # rank against all creaks sounding at this event's midpoint
    tm = e['t0'] + e['D'] / 2
    pool = [o for o in creaks if o['tag'] == 'lift'] if e['tag'] == 'lift' else creaks
    rivals = [o for o in pool if o is not e and o['inframe'] and o['t0'] <= tm <= o['t0'] + o['D'] and o['dist'] < e['dist']]
    full = len(rivals) < (2 if e['tag'] == 'lift' else 1)     # 2 nearest lifts; a swing/return only if it is the nearest creak
    e['gain'] = 1.0 if (e['inframe'] and full) else 10 ** (-16 / 20)
for ev in PLAN:
    g = ev.get('gain', 1.0)
    af = (lambda f, g: (lambda d: f(d) * g))(ev['af'], g)
    spatialise(sfx_creak if ev['tag'] in ('lift', 'swing', 'return') else sfx, ev['make'](ev['D']), ev['t0'], S3[0], ev['src'], af,
               events=EVENTS, tag=ev['tag'])
    EVENTS[-1]['gain_db'] = round(20 * np.log10(g), 1)
_sw = env_lin([(0, 0), (win0, 0), (S3[1] + XF[18.5] / 2, 1), (S3[2] - XF[27.5] / 2, 1), (win1, 0), (60, 0)])[None]
G_CREAK, G_WATER = 2.75, 2.13        # pass-4 NF-1 (was 3.6, 2.6): the s3 effects sit ~3.4 dB under the work song again;
                                     # creaks trimmed more than the water (the creaks fill the frames between the phrases)
sfx_creak *= _sw * G_CREAK
sfx = sfx * _sw * G_WATER + sfx_creak
SFX_GR = peak_ctrl(sfx, 10 ** (-3 / 20) * np.abs(sfx).max())     # tame the one or two pour impacts that hit the master
sfx = sfx * SFX_GR[None]; sfx_creak = sfx_creak * SFX_GR[None]

# ---- cascades: narrow chutes, trickles + bubble fields (s4), panned from the s4 camera
S4 = ('s4_cascades', 27.5, 37.5)
casc = np.zeros((2, N))
try:
    lay = open(os.path.join(ROOT, 'src', 'lib', 'layout.js')).read()
    CZ = [float(v) for v in re.search(r'CASCADE_Z\s*=\s*\[([^\]]*)\]', lay).group(1).split(',')]
except Exception:
    CZ = [-21.0, 21.0]
rng = R('casc')
c0, c1 = S4[1] - XF[27.5] / 2 - 0.2, S4[2] + 1.0
nC = int((c1 - c0) * SR); ttc = np.arange(nC) / SR
for i in range(5):
    for zc in CZ:
        src = np.array([-60 + 18 * i - 1.4, i * 5 + 0.3, zc])
        mod = 10 ** (0.3 * noise1f(rng, nC, (0.5, 2.0, 8.0)))
        s = bp(rng.standard_normal(nC), 400, 5000) * mod * 0.35
        for _ in range(int(rng.uniform(40, 120) * (c1 - c0) / 3)):
            t0 = rng.uniform(0, c1 - c0 - 0.1)
            b_ = bubble(rng, np.exp(rng.uniform(np.log(500), np.log(3000))), rng.uniform(0.015, 0.06), rng.uniform(0.3, 1.0))
            j = int(t0 * SR); s[j:j + len(b_)] += b_
        s = lp(s, 6500, 4)
        spatialise(casc, s, c0, S4[0], src, lambda d: 1.0 / max(1.0, d / 10), lp_off=3000)
amb['casc'] = casc * env_lin([(0, 0), (S4[1] - 0.5, 0), (S4[1] + 0.5, 0.4), (S4[2] - 0.375, 0.4), (S4[2] + 0.375, 0.0), (60, 0)])[None]


# ---- birds
def harm_sweep(f_tr, amps=(1.0, 0.4, 0.16)):
    ph = 2 * np.pi * np.cumsum(f_tr) / SR
    return sum(a * np.sin((k + 1) * ph) * (f_tr * (k + 1) < 20000) for k, a in enumerate(amps))


def sparrow(rng):
    """house sparrow 'chis-ick': two-part FM chirp, harmonics 2/3 at -8/-16 dB, noisy edge"""
    out = []
    d1 = rng.uniform(0.035, 0.06); n1 = int(d1 * SR); u = np.linspace(0, 1, n1)
    f1 = rng.uniform(3800, 4600) - rng.uniform(900, 1500) * u + 300 * np.sin(np.pi * u)
    e1 = np.sin(np.pi * u) ** 0.7
    out.append(harm_sweep(f1) * e1 + 0.15 * bp(rng.standard_normal(n1), 3000, 7000) * e1)
    out.append(np.zeros(int(rng.uniform(0.012, 0.025) * SR)))
    d2 = rng.uniform(0.025, 0.045); n2 = int(d2 * SR); u = np.linspace(0, 1, n2)
    f2 = rng.uniform(2800, 3300) + rng.uniform(800, 1300) * u
    out.append(harm_sweep(f2) * np.sin(np.pi * u) ** 0.6)
    return np.concatenate(out)


def laughing_dove(rng):
    """Spilopelia senegalensis: 5-7 soft bubbling hoots 'oo-oo-OO-oo-oo', ~120 ms, 400-480 Hz rise-fall"""
    k = rng.integers(5, 8); out = []
    for i in range(k):
        c = np.sin(np.pi * (i + 0.5) / k)
        f = 400 + 80 * c + rng.uniform(-6, 6); d = rng.uniform(0.1, 0.14); n = int(d * SR); u = np.linspace(0, 1, n)
        ft = f * (1 + 0.04 * np.sin(np.pi * u))
        v = harm_sweep(ft, (1.0, 0.12, 0.03)) * np.sin(np.pi * u) ** 1.5 * (0.6 + 0.4 * c)
        out += [v, np.zeros(int(rng.uniform(0.04, 0.07) * SR))]
    return lp(np.concatenate(out), 1500)


def heron(rng):
    """grey heron 'fraank': jittered band-passed sawtooth, f0 280-380 Hz gliding down, formants 900/2200 Hz"""
    d = rng.uniform(0.32, 0.42); n = int(d * SR); u = np.linspace(0, 1, n)
    f0 = rng.uniform(330, 380) * (1 - 0.22 * u) * (1 + 0.05 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1)))
    ph = np.cumsum(f0) / SR
    saw = 2 * (ph % 1) - 1
    rough = 1 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(f0 / 2) / SR))   # subharmonic rasp
    x = saw * rough + 0.3 * rng.standard_normal(n)
    x = peak(x, 900, 3) + 0.8 * peak(x, 2200, 4) + 0.2 * bp(x, 300, 3500)
    return x * np.minimum(1, u / 0.06) * np.minimum(1, (1 - u) / 0.25)


def egret_croak(rng):
    """little egret: short guttural 'kark', very rough low pulse train"""
    d = rng.uniform(0.14, 0.24); n = int(d * SR); u = np.linspace(0, 1, n)
    f0 = rng.uniform(170, 220) * (1 - 0.1 * u) * (1 + 0.12 * rng.standard_normal(n))
    ph = np.cumsum(f0) / SR
    pulses = np.diff(np.floor(ph), prepend=0) * rng.uniform(0.5, 1, n)
    x = lfilter([1], [1, -0.5], pulses) + 0.2 * rng.standard_normal(n)
    x = peak(x, 700, 2.5) + 0.7 * peak(x, 1600, 3) + 0.3 * peak(x, 2800, 4)
    return x * np.sin(np.pi * u) ** 0.5


def hoopoe(rng):
    """hoopoe 'oop-oop-oop': three soft hollow hoots ~90-110 ms near 400 Hz"""
    out = []; f = rng.uniform(380, 420)
    for _ in range(3):
        d = rng.uniform(0.09, 0.11); n = int(d * SR); u = np.linspace(0, 1, n)
        out += [harm_sweep(f * (1 + 0.03 * u), (1.0, 0.08)) * np.sin(np.pi * u) ** 2, np.zeros(int(0.15 * SR))]
    return lp(np.concatenate(out), 1200)


def swallow(rng):
    """barn swallow twitter: rapid varied FM notes 2.5-7 kHz with a short rattle element"""
    out = []
    for _ in range(rng.integers(5, 11)):
        d = rng.uniform(0.02, 0.08); n = int(d * SR); u = np.linspace(0, 1, n)
        kind = rng.random()
        if kind < 0.25:   # rattle
            f = rng.uniform(3500, 4500) * np.ones(n); amp = (np.sin(2 * np.pi * rng.uniform(30, 50) * u * d) > 0) * 1.0
        else:
            fa, fb = rng.uniform(2500, 7000, 2); f = fa + (fb - fa) * u + rng.uniform(200, 900) * np.sin(2 * np.pi * u * rng.uniform(1, 3))
            amp = 1.0
        out += [harm_sweep(f, (1.0, 0.3)) * np.sin(np.pi * u) * amp, np.zeros(int(rng.uniform(0.01, 0.05) * SR))]
    return np.concatenate(out)


rng = R('birds')
B = amb['birds']
SPARROW_BURSTS = []
for _ in range(70):                                     # sparrows in the garden shots (bursts of 2-5 chirps)
    t = rng.uniform(9.5, 52)
    a = rng.uniform(0.02, 0.05) * (1.3 if 27.5 < t < 48 else 1.0)
    p = rng.uniform(-0.8, 0.8)
    SPARROW_BURSTS.append((t, a, p, [(sparrow(rng) * a, t + k * rng.uniform(0.15, 0.35)) for k in range(rng.integers(2, 6))]))
DOVE_CALLS = [(38.5, -0.4), (41.0, 0.5), (44.2, -0.55), (47.3, 0.3), (50.2, -0.2)]   # laughing doves on the summit
# located calls are panned through the camera like the shadufs (positions from src via tools/fauna_dump.mjs)
def pick(kinds, t, prefer_in_frame=True):
    cands = [np.array([w['x'], w['y'], w['z']]) for w in FAUNA['waders'] if w['kind'] in kinds]
    if not cands:
        return None
    sh = shot_at(t)
    scored = []
    for c in cands:
        x, y, z, d = project(sh, t, c)
        inside = z > 0 and abs(x) <= 1 and abs(y) <= 1.1
        scored.append(((0 if (inside or not prefer_in_frame) else 1), d, c))
    return min(scored, key=lambda v: (v[0], v[1]))[2]


def bird_call(sig, t, src, fallback_pan, off_gain=0.5, lp_off=2500.0, tag=''):
    if src is None:
        place(B, sig, t, fallback_pan)
    else:
        spatialise(B, sig, t, shot_at(t), src, lambda d: 1.0, lp_off=lp_off, events=BIRD_EVENTS, tag=tag, off_gain=off_gain)


BIRD_EVENTS = []
rpick = R('birdpick')
for t, p in DOVE_CALLS:                    # a perched dove that is still on the walk (not yet put up by the party)
    perched = [np.array([d['x'], d['y'], d['z']]) for d in FAUNA.get('doves', []) if d['T'] is None or t < d['T']]
    vis = [c for c in perched if (lambda x, y, z, d: z > 0 and abs(x) <= 1 and abs(y) <= 1.1)(*project(shot_at(t), t, c))]
    src = (vis or perched or [None])[int(rpick.integers(0, max(1, len(vis or perched))))]
    bird_call(laughing_dove(rng) * 0.08, t, src, p, off_gain=0.6, tag='dove')
sp_spots = [np.array([d['x'], d['y'], d['z']]) for d in FAUNA.get('sparrows', [])]
for t, a, p, calls in SPARROW_BURSTS:      # sparrows on the summit walk in s5 sit at their spots; elsewhere unlocated
    src = sp_spots[int(rpick.integers(0, len(sp_spots)))] if (sp_spots and 37.5 <= t < 48.0) else None
    for sig, tk in calls:
        bird_call(sig, tk, src, p, off_gain=0.6, tag='sparrow' if src is not None else '')
hoopoe_src = np.array(FAUNA['hoopoe']) if FAUNA.get('hoopoe') else None
for t in ():   # pass-7 NF24: hoopoes are largely silent in late October and do not sing while probing the ground
    bird_call(hoopoe(rng) * 0.07, t, hoopoe_src, 0.95, off_gain=0.6, lp_off=2500, tag='hoopoe')
heron_s1 = pick(('heron',), 4.2)
heron_s3 = pick(('heron',), 25.6)
for t, src, a in [(4.2, heron_s1, 0.11), (25.6, heron_s3, 0.035)]:                     # grey heron
    bird_call(heron(rng) * a, t, src, 0.6, off_gain=0.5, lp_off=2000, tag='heron')
for t in (2.3, 2.62, 6.9, 7.25):                                                         # little egrets in s1
    bird_call(egret_croak(rng) * 0.05, t, pick(('little', 'great'), t), 0.4, tag='egret')
for k in range(9):                                                                      # swallows over the farewell
    t = 48.6 + k * 1.05 + rng.uniform(-0.3, 0.3)
    s = swallow(rng) * rng.uniform(0.025, 0.05)
    p0 = rng.uniform(-0.9, 0.9); pan = np.linspace(p0, -p0 * rng.uniform(0.3, 1), len(s))
    place(B, s, t, pan)
amb['birds'] = B


def worker_call(rng, d, f0a, f0b):
    """distant, unintelligible man's call: glottal pulses (f0 rising then falling) through moving vowel formants
    (~700/1200/2600 Hz, 'ho-ay'), soft onset, falling end; 2.4 kHz low-pass for ~35 m of air (pass-4 NF-3)"""
    n = int(d * SR); u = np.linspace(0, 1, n)
    f0 = (f0a + (f0b - f0a) * np.sin(np.pi * np.minimum(1, u * 1.4)) - 25 * smoothstep(0.6, 1.0, u)) * (1 + 0.01 * noise1f(rng, n, (5, 12)))
    ph = np.cumsum(f0) / SR
    src_ = np.diff(np.floor(ph), prepend=0) * 1.0
    src_ = lfilter([1], [1, -0.97], src_) - lfilter([1], [1, -0.97], src_).mean()   # glottal-ish tilt
    src_ += 0.04 * rng.standard_normal(n)
    out = np.zeros(n)
    for fa, fb, Q, g in [(650, 560, 5, 1.0), (1050, 1700, 6, 0.6), (2500, 2600, 8, 0.25)]:
        # formants glide from 'o' to 'e'
        # smooth glide (pass-3 fix 3): 24 fixed-centre filters, per-sample linear interpolation between neighbours
        K = 24
        fc = fa + (fb - fa) * smoothstep(0.35, 0.75, u)
        pos = (fc - fa) / (fb - fa) * (K - 1) if fb != fa else np.zeros(n)
        for j in range(K):
            w = np.clip(1 - np.abs(pos - j), 0, 1)
            if w.any():
                out += g * w * peak(src_, fa + (fb - fa) * j / (K - 1), Q)
    out = lp(out, 2400) * np.minimum(1, u / 0.08) * np.minimum(1, (1 - u) / 0.3)
    out = out / (np.abs(out).max() + 1e-9)
    return np.tanh(2.5 * out) / np.tanh(2.5)          # a shout is compressed: lower crest factor, same peak


VOICES = np.zeros((2, N))
rv = R('voices')
VOICE_EVENTS = []
G_VOICES = 0.25                   # pass-4 NF-1/NF-3: re-trimmed for the lower SFX and the distance gain below
VOICE_DIST = lambda d: min(1.0, 12.0 / max(d, 1e-3)) ** 0.25      # gentle distance cue: -2.3 dB at 35 m
VOICE_IR_MIX = 0.4                # calls are heard across the canal: wetter than the near ambience (0.25)
for t, (f0a, f0b), d in [(20.5, (150, 180), 0.6), (23.0, (140, 165), 0.7)]:
    # the call comes from the nearest in-frame shaduf operator (stand position from people.js)
    cand = []
    for sh in SHADUFS:
        x, y, z, dd = project(S3[0], q(t) + d / 2, sh['stand'])
        if z > 0 and abs(x) <= 0.95 and abs(y) <= 1.0:
            cand.append((dd, sh['k'], sh['stand']))
    dd, kk, st = min(cand) if cand else (0, -1, SHADUFS[0]['stand'])
    spatialise(VOICES, worker_call(rv, d, f0a, f0b), q(t), S3[0], st, VOICE_DIST, events=VOICE_EVENTS, tag=f'call k{kk}')
amb['voices'] = VOICES * G_VOICES
# the shaduf effects dip under the two calls (-8 dB, 120 ms in / 150 ms out), as a mixer rides effects under a line:
# the call reads over the creaks without being pushed louder than a 35 m shout should be (pass-4 NF-1 / NF-3)
SFX_CALL_DIP_DB = 5.0
_dip = np.ones(N)
for e in VOICE_EVENTS:
    _dip = np.minimum(_dip, 1 - (1 - 10 ** (-SFX_CALL_DIP_DB / 20)) * np.clip(np.minimum((t_all - (e['t0'] - 0.12)) / 0.08, (e['t1'] + 0.15 - t_all) / 0.15), 0, 1))
sfx = sfx * _dip[None]; sfx_creak = sfx_creak * _dip[None]


def donkey_bray(rng, cycles=4):
    """distant donkey: 'hee' on the in-breath (f0 ~420-520 Hz, breathy) alternating with 'haw' on the out-breath
    (f0 ~160-220 Hz, rough, rich in harmonics), each cycle a little lower and weaker; vowel formants, 3 kHz low-pass"""
    parts = []
    for c in range(cycles):
        for kind, d in (('hee', 0.24 - 0.015 * c), ('haw', 0.34 - 0.02 * c)):
            n = int(d * SR); u = np.linspace(0, 1, n)
            if kind == 'hee':
                f0 = (500 - 18 * c) * (1 - 0.12 * u) * (1 + 0.02 * noise1f(rng, n, (8, 20)))
                form, breath = [(900, 6, 1.0), (1900, 7, 0.6), (2700, 8, 0.3)], 0.35
            else:
                f0 = (210 - 10 * c) * (1 - 0.25 * u ** 1.5) * (1 + 0.05 * noise1f(rng, n, (15, 35)))
                form, breath = [(600, 5, 1.0), (1100, 6, 0.7), (2400, 8, 0.25)], 0.12
            ph = np.cumsum(f0) / SR
            src_ = 2 * (ph % 1.0) - 1                                          # sawtooth: buzzy larynx
            src_ = src_ * (1 + 0.3 * rng.standard_normal(n) * (kind == 'haw')) + breath * rng.standard_normal(n)
            y = sum(g * peak(src_, f, Q) for f, Q, g in form)
            y *= np.minimum(1, u / 0.12) * np.minimum(1, (1 - u) / 0.15) * (0.85 ** c) * (0.7 if kind == 'hee' else 1.0)
            parts.append(y)
            parts.append(np.zeros(int(0.025 * SR)))
    y = lp(np.concatenate(parts), 3000, 4)
    y = np.tanh(2.0 * y / np.abs(y).max()) / np.tanh(2.0)                 # a bray is a forced, compressed sound: crest ~10 dB
    fr = int(0.1 * SR); e = np.array([np.mean(y[k:k + fr] ** 2) for k in range(0, len(y) - fr + 1, fr)])
    return y / np.sqrt(e[e > e.max() / 100].mean())                        # unit RMS over the 100 ms frames that sound


# s4 flora/fauna note: a donkey brays far off (right, where it leaves frame) at ~31 s; RMS ~-30 dBFS in the master while it sounds
DONKEY_T, DONKEY_PAN, DONKEY_DB = 31.25, 0.75, -26.0           # DONKEY_DB pre-pan, pre-reverb, pre-master
amb['donkey'] = np.zeros((2, N))
_bray = donkey_bray(R('donkey')) * 10 ** (DONKEY_DB / 20)
place(amb['donkey'], _bray, DONKEY_T, DONKEY_PAN)
DONKEY_T1 = DONKEY_T + len(_bray) / SR
assert DONKEY_T >= 27.6 and DONKEY_T1 <= 37.4, 'the bray stays inside s4, clear of the s3 balance window'
donkey_w = convolve(amb['donkey'], amb_ir(), 0.4)               # across the canal: wetter than the near ambience

ambience_dry = sum(amb.values())
voices_w = convolve(amb['voices'], amb_ir(), VOICE_IR_MIX)
ambience = convolve(ambience_dry - amb['voices'] - amb['donkey'], amb_ir(), 0.25) + voices_w + donkey_w
sfx_w = convolve(sfx, amb_ir(), 0.3)

# ================================================================ mix & master
G_MUS, G_AMB, G_SFX = 1.0, 1.0, 1.0
mix = G_MUS * music + G_AMB * ambience + G_SFX * sfx_w
mix = hp(mix, 25, 2)
mix_pre = mix
fade = np.ones(N)
fi = t_all < 0.5
fade[fi] = np.sin(np.pi / 2 * t_all[fi] / 0.5) ** 2
fo = t_all >= 57.8
fade[fo] = np.cos(np.pi / 2 * (t_all[fo] - 57.8) / 2.2) ** 2
mix *= fade[None]


def k_weight(x):
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    return lfilter(b2, a2, lfilter(b1, a1, x, axis=-1), axis=-1)


def lufs(x, t0=None, t1=None):
    """BS.1770-4 integrated loudness (400 ms blocks, 75 % overlap, -70 LUFS absolute / -10 LU relative gates)"""
    y = k_weight(x)
    if t0 is not None:
        y = y[:, int(t0 * SR):int(t1 * SR)]
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    if y.shape[1] < blk:
        return -np.inf
    p2 = np.cumsum(np.concatenate([np.zeros((2, 1)), y ** 2], axis=1), axis=1)
    st = np.arange(0, y.shape[1] - blk + 1, hop)
    z = ((p2[:, st + blk] - p2[:, st]) / blk).sum(0)
    l = -0.691 + 10 * np.log10(z + 1e-20)
    z = z[l > -70]
    if not len(z):
        return -np.inf
    rel = -0.691 + 10 * np.log10(z.mean()) - 10
    z = z[-0.691 + 10 * np.log10(z) > rel]
    return -0.691 + 10 * np.log10(z.mean())


def true_peak(x):
    return np.abs(resample_poly(x, 4, 1, axis=1)).max()


def tp_gain(x, ceil_db=-2.1, look=0.002, hold=0.04):
    """4x-oversampled look-ahead true-peak limiter: 2 ms attack, 40 ms hold after the peak, then 25 dB/s release"""
    c = 10 ** (ceil_db / 20)
    os4 = np.abs(resample_poly(x, 4, 1, axis=1)).max(0)
    pk = os4[:4 * (len(os4) // 4)].reshape(-1, 4).max(1)
    pk = np.concatenate([pk, np.full(x.shape[1] - len(pk), pk[-1])])
    g0 = np.minimum(1.0, c / np.maximum(pk, 1e-12))
    return gain_curve(g0, look, hold)


TARGET = -16.0
TP_CEIL = -2.1                                                # limiter ceiling (WAV); the AAC encode lands ~0.3 dB higher
gain_total = np.ones(N)
y = mix.copy()
for it in range(6):
    gl = 10 ** ((TARGET - lufs(y)) / 20)
    y = y * gl
    gain_total *= gl
    lim = tp_gain(y, TP_CEIL)
    y = y * lim[None]
    gain_total *= lim
    if abs(lufs(y) - TARGET) < 0.05 and true_peak(y) <= 10 ** (-2.0 / 20):
        break
for _ in range(4):                                            # make sure the ceiling holds after the last pass
    tp = true_peak(y)
    if tp <= 10 ** (-2.02 / 20):
        break
    y *= 10 ** (-2.02 / 20) / tp
    gain_total *= 10 ** (-2.02 / 20) / tp
mix = y

if os.environ.get('AUDIO_STEMS'):
    d = os.environ['AUDIO_STEMS']; os.makedirs(d, exist_ok=True)
    fg = (gain_total * fade)[None]
    np.savez_compressed(os.path.join(d, 'stems.npz'), music=(music * fg).astype(np.float32),
                        ambience=(ambience * fg).astype(np.float32), sfx=(sfx_w * fg).astype(np.float32),
                        sfx_dry=(sfx * fg).astype(np.float32), creak=(convolve(sfx_creak, amb_ir(), 0.3) * fg).astype(np.float32), gain=gain_total.astype(np.float32),
                        voices=(voices_w * fg).astype(np.float32), donkey=(donkey_w * fg).astype(np.float32))
    gl = gain_total.mean()
    np.savez_compressed(os.path.join(d, 'mus_stems.npz'), **{k: (bus_eq(v) * MUS_GR[None] * fg).mean(0).astype(np.float32) for k, v in mus.items()})
    rows = [('mus:' + k, v * (arc * duck)[None]) for k, v in mus.items()] + [('amb:' + k, v) for k, v in amb.items()] + [('sfx', sfx)]
    print('stem dB per shot (pre-reverb, post-arc, x master gain):  s1     s2     s3     s4     s5a    s5     s6')
    for k, v in rows:
        print(f'  {k:10s}', ' '.join(f'{10 * np.log10(np.mean((v[:, int(a * SR):int(b * SR)] * gl) ** 2) + 1e-20):6.1f}'
                                      for a, b in [(0, 9), (9, 18.5), (18.5, 27.5), (27.5, 37.5), (37.5, 42), (42, 48), (48, 60)]))
    _pm = maximum_filter1d(np.abs(mix_pre).max(0), int(0.05 * SR))
    _top = []
    for i in np.argsort(-np.abs(mix_pre).max(0))[:4000]:
        if all(abs(i - j) > 0.1 * SR for j in _top):
            _top.append(i)
        if len(_top) == 6:
            break
    for i in _top:
        print(f'  peak {i / SR:.3f} s {20 * np.log10(np.abs(mix_pre[:, i] * gl).max()):.1f} dB:',
              ' '.join(f'{k}={v[np.argmax(np.abs(mix_pre[:, i])), i] * gl:+.2f}' for k, v in rows if abs(v[:, i]).max() * gl > 0.05))
    print('bus peaks (dBFS x master gain) in climax windows:')
    for w0, w1 in [(37.4, 37.8), (37.95, 38.2), (39.4, 39.7), (39.95, 40.2)]:
        i, j = int(w0 * SR), int(w1 * SR)
        print(f'  {w0}-{w1}: ' + ' '.join(f'{k} {20 * np.log10(np.abs(v[:, i:j] * gl).max() + 1e-12):.1f}' for k, v in rows if np.abs(v[:, i:j]).max() > 0)
              + f' | music_wet {20 * np.log10(np.abs(music[:, i:j] * gl).max()):.1f} mix {20 * np.log10(np.abs(mix_pre[:, i:j] * gl).max()):.1f}')
    json.dump(dict(events=EVENTS, birds=BIRD_EVENTS, voices=VOICE_EVENTS, breaths=BREATHS, cuts=CUTS, cam_src=CAM_SRC, shaduf_src=SHADUF_SRC,
                   musicians={'lyre': [(n['t'], n['pan']) for n in lyre_notes if 37.5 <= n['t'] < 51], 'harp': [(n['t'], n['pan']) for n in harp_notes if 37.5 <= n['t'] < 51]}, lyre=lyre_notes, harp=harp_notes, pipe=pipe_notes,
                   drum=[(float(a), b, float(c)) for a, b, c in drum_hits]), open(os.path.join(d, 'events.json'), 'w'), default=float)

# TPDF dither (+-1 LSB triangular) and round to 16 bit
rd = R('dither')
pcm = np.round(mix * 32767 + (rd.random(mix.shape) - rd.random(mix.shape))).clip(-32768, 32767).astype('<i2')

# ---- build gates (pass-4 fix 6): measured on the 16-bit master and the post-master stems; a failure writes nothing
GATE_LUFS_TOL, GATE_TP_DBTP, GATE_S3_SFX_DB = 0.2, -1.5, -2.0
_q = pcm.astype(np.float64) / 32768.0
_fg = (gain_total * fade)[None]
_s3 = slice(int(19 * SR), int(27 * SR))
_lvl = lambda v: 10 * np.log10(np.mean((v[:, _s3] * _fg[:, _s3]) ** 2) + 1e-20)
GATES = dict(lufs=lufs(_q), tp=20 * np.log10(true_peak(_q)), s3_sfx_re_music=_lvl(sfx_w) - _lvl(music))
_fail = []
if abs(GATES['lufs'] - TARGET) > GATE_LUFS_TOL:
    _fail.append(f"integrated loudness {GATES['lufs']:.2f} LUFS is more than {GATE_LUFS_TOL} LU off {TARGET}")
if GATES['tp'] > GATE_TP_DBTP:
    _fail.append(f"true peak {GATES['tp']:.2f} dBTP is above {GATE_TP_DBTP} dBTP")
if GATES['s3_sfx_re_music'] > GATE_S3_SFX_DB:
    _fail.append(f"s3 (19-27 s) effects are {GATES['s3_sfx_re_music']:+.2f} dB re the music: less than {-GATE_S3_SFX_DB:.0f} dB under it")
print(f"gates: {GATES['lufs']:.2f} LUFS, {GATES['tp']:.2f} dBTP, s3 effects {GATES['s3_sfx_re_music']:+.2f} dB re music, "
      f"SFX dip under the calls {SFX_CALL_DIP_DB:.0f} dB")
if _fail:
    sys.stderr.write('\n'.join(['', '!' * 72, 'AUDIO BUILD GATE FAILED - nothing written:'] + ['  - ' + f for f in _fail] + ['!' * 72, '']))
    sys.exit(1)
out = sys.argv[1] if len(sys.argv) > 1 else 'score.wav'
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.T.tobytes())
# note onsets for the picture (pluck flicks etc.): build/music_cues.json next to the wav, sorted by time.
# t = actual onset in s (strums: each string at its swept time), instr in harp | lyre | pipe | drum, deg = scale degree
# (0 = D3; harp degrees < 0 are the low octave), amp = relative pluck strength
cues = [dict(t=round(float(n['t']), 4), instr='lyre', deg=int(n['deg']), amp=round(float(n['amp']), 3)) for n in lyre_notes] + \
       [dict(t=round(float(n['t']), 4), instr='harp', deg=int(n['deg']), amp=round(float(n['amp']), 3)) for n in harp_notes] + \
       [dict(t=round(float(q(t)), 4), instr='pipe', deg=int(dg), amp=1.0) for t, dg, *_ in pipe_notes] + \
       [dict(t=round(float(q(t)), 4), instr='drum', deg=0, amp=round(float(v), 3)) for t, kind, v in drum_hits]
cues.sort(key=lambda c: (c['t'], c['instr']))
cue_path = os.path.join(os.path.dirname(os.path.abspath(out)), 'music_cues.json')
with open(cue_path, 'w') as f:
    json.dump(cues, f, indent=0)
print(f'wrote {cue_path}: {len(cues)} cues ({sum(c["instr"] == "harp" for c in cues)} harp, {sum(c["instr"] == "lyre" for c in cues)} lyre)')
print(f'wrote {out}: {N / SR:.1f} s, {lufs(mix):.2f} LUFS, TP {20 * np.log10(true_peak(mix)):.2f} dBTP, '
      f'limiter max GR {-20 * np.log10(gain_total.min() / gain_total.max()):.1f} dB, camera {CAM_SRC}, '
      f'{len(EVENTS)} shaduf events ({SHADUF_SRC})')
