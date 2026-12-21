"""Procedural period-instrument synthesis and ambience (numpy/scipy), 48 kHz.

Instruments are physically inspired models, not samples:
  pluck()    Karplus-Strong string with body resonances -> harp, lyre, kithara, lute-less ancient strings
  reed()     single/double reed pipe (aulos, memet double clarinet, Mesopotamian reed pipe)
  flute()    end-blown flute (breathy, nay-like)
  drum()     frame drum / kettle drum (lilissu) membrane modes
  metal()    sistrum / cymbals / krotala jingles
  clap()     ivory/wood clappers, hand-claps
  brass()    salpinx (lip-buzzed straight trumpet)
  organ()    hydraulis (water organ, Ctesibius of Alexandria)
  voice()    formant-filtered male chant / choir
Ambience: wind, water lapping, surf, gulls, cicadas, songbirds, crowd murmur, chisel taps,
fire crackle, bees, frogs, raptor cries, oars.
"""
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve

SR = 48000
RNG = np.random.default_rng(7)


def seed(s):
    global RNG
    RNG = np.random.default_rng(s)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, max(1, a_n)), np.linspace(1, s, max(1, d_n)),
                        np.full(s_n, s), np.linspace(s, 0, max(1, r_n))])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], btype='band', output='sos')
    return sosfilt(sos, x)


def lp(x, f, order=2):
    sos = butter(order, min(f / (SR / 2), 0.99), btype='low', output='sos')
    return sosfilt(sos, x)


def hp(x, f, order=2):
    sos = butter(order, f / (SR / 2), btype='high', output='sos')
    return sosfilt(sos, x)


def resonator(x, f, q, gain=1.0):
    """Two-pole resonant bandpass (formant / body mode)."""
    r = np.exp(-np.pi * f / q / SR)
    th = 2 * np.pi * f / SR
    b = [1 - r]
    a = [1, -2 * r * np.cos(th), r * r]
    return lfilter(b, a, x) * gain


# --------------------------------------------------------------------------- instruments

def pluck(f, dur, bright=0.5, decay=0.996, body=('harp',), amp=1.0):
    """Karplus-Strong plucked string."""
    n = int(dur * SR)
    N = max(2, int(SR / f))
    exc = RNG.uniform(-1, 1, N)
    exc = lp(np.concatenate([exc, np.zeros(8)]), 800 + 7000 * bright)[:N]
    x = np.zeros(n); x[:N] = exc
    g = decay
    a = np.zeros(N + 2); a[0] = 1; a[N] = -g * 0.5; a[N + 1] = -g * 0.5
    y = lfilter([1.0], a, x)
    kind = body[0]
    if kind == 'harp':      # arched harp: soft, round, sound-box resonances
        y = 0.7 * y + resonator(y, 300, 4, 0.35) + resonator(y, 1100, 6, 0.3) + resonator(y, 2800, 8, 0.12)
    elif kind == 'lyre':    # lyre/kithara: brighter wooden box, plectrum attack
        y = 0.55 * y + resonator(y, 240, 5, 0.4) + resonator(y, 900, 6, 0.35) + resonator(y, 2400, 8, 0.22)
    elif kind == 'kithara':
        y = 0.55 * y + resonator(y, 220, 4, 0.4) + resonator(y, 700, 5, 0.35) + resonator(y, 2400, 7, 0.3)
    y *= env_adsr(n, 0.002, 0.05, 1.0, min(0.3, dur * 0.3))
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def reed(f, dur, amp=1.0, vib=5.2, vib_depth=0.006, bright=0.6, double=False, drone_f=None, attack=0.06,
         formants=((650, 6), (1400, 7), (2600, 9)), pitch_bend=0.0):
    """Aulos / reed pipe: band-limited pulse rich in odd harmonics, breath noise, formants."""
    t = t_axis(dur)
    n = len(t)
    vibr = 1 + vib_depth * np.sin(2 * np.pi * vib * t + RNG.uniform(0, 6)) * np.clip(t / 0.4, 0, 1)
    bend = 1 + pitch_bend * np.exp(-t / 0.08)
    ph = 2 * np.pi * np.cumsum(f * vibr * bend) / SR
    y = np.zeros(n)
    for k in range(1, 18):
        if k * f > 9000:
            break
        w = (1.0 / k) * (1.0 if k % 2 else 0.35 + 0.3 * bright)
        y += w * np.sin(k * ph)
    breath = bp(RNG.normal(0, 1, n), f * 0.8, min(f * 6, 9000)) * 0.08
    y = y + breath
    out = 0.3 * y
    for ff, q in formants:
        out += resonator(y, ff, q, 0.6)
    if double and drone_f:
        out = out + 0.6 * reed(drone_f, dur, 1.0, vib, vib_depth * 0.5, bright, False, None, attack, formants)
    out *= env_adsr(n, attack, 0.08, 0.85, min(0.15, dur * 0.25))
    return amp * out / (np.max(np.abs(out)) + 1e-9)


def flute(f, dur, amp=1.0, breath=0.25, vib=4.5):
    t = t_axis(dur); n = len(t)
    vibr = 1 + 0.004 * np.sin(2 * np.pi * vib * t) * np.clip(t / 0.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vibr) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    nz = bp(RNG.normal(0, 1, n), f * 0.9, f * 3.5) * breath
    chiff = bp(RNG.normal(0, 1, n), 2000, 7000) * np.exp(-t / 0.03) * 0.4
    y = y + nz + chiff
    y *= env_adsr(n, 0.08, 0.1, 0.8, min(0.25, dur * 0.3))
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def drum(f0=90, dur=0.8, amp=1.0, kind='frame', damp=1.0):
    t = t_axis(dur); n = len(t)
    if kind == 'frame':      # tambourine-less frame drum (tof/adapa)
        modes = [(1.0, 1.0, 0.35), (1.59, 0.5, 0.25), (2.14, 0.35, 0.18), (2.65, 0.2, 0.12)]
    elif kind == 'kettle':   # lilissu bronze kettle drum: deeper, longer
        modes = [(1.0, 1.0, 0.9), (1.5, 0.6, 0.6), (1.98, 0.4, 0.45), (2.44, 0.25, 0.3)]
    else:                    # tympanon (Greek frame drum)
        modes = [(1.0, 1.0, 0.45), (1.59, 0.45, 0.3), (2.3, 0.3, 0.2)]
    y = np.zeros(n)
    for r, a, d in modes:
        fr = f0 * r * (1 + 0.15 * np.exp(-t / 0.02))
        y += a * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / (d * damp))
    slap = bp(RNG.normal(0, 1, n), 300, 3000) * np.exp(-t / 0.015) * 0.5
    y = y + slap
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def metal(dur=0.6, amp=1.0, kind='sistrum', base=3000):
    t = t_axis(dur); n = len(t)
    y = np.zeros(n)
    if kind == 'sistrum':   # rattling metal discs: several jingles
        for j in range(5):
            off = int(RNG.uniform(0, 0.06) * SR)
            nz = RNG.normal(0, 1, n)
            mod = np.zeros(n); mod[off:] = np.exp(-t[:n - off] / 0.05)
            y += bp(nz, base * RNG.uniform(0.8, 1.5), base * 2.5) * mod
    else:                   # cymbals / krotala
        for fr in [base * k for k in (1.0, 1.41, 1.73, 2.31, 2.9)]:
            y += np.sin(2 * np.pi * fr * t + RNG.uniform(0, 6)) * np.exp(-t / 0.25)
        y += bp(RNG.normal(0, 1, n), base, 12000) * np.exp(-t / 0.12)
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def clap(amp=1.0, kind='wood'):
    dur = 0.12
    t = t_axis(dur); n = len(t)
    if kind == 'wood':
        y = resonator(RNG.normal(0, 1, n) * np.exp(-t / 0.004), 1800, 12) + resonator(RNG.normal(0, 1, n) * np.exp(-t / 0.004), 900, 8)
    else:
        y = bp(RNG.normal(0, 1, n), 700, 4000) * np.exp(-t / 0.012)
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def brass(f, dur, amp=1.0):
    """Salpinx: lip-buzzed, bright, slightly rough."""
    t = t_axis(dur); n = len(t)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * t))) / SR
    y = np.zeros(n)
    for k in range(1, 20):
        if k * f > 10000:
            break
        y += (1.0 / k ** 0.8) * np.sin(k * ph)
    y = np.tanh(1.8 * y)
    y = 0.4 * y + resonator(y, 1200, 4, 0.5) + resonator(y, 2500, 5, 0.3)
    y *= env_adsr(n, 0.04, 0.1, 0.8, 0.2) * (1 + 0.3 * np.exp(-t / 0.08))
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def organ(f, dur, amp=1.0):
    """Hydraulis: flue pipes, slight wind wobble from the water-regulated pressure."""
    t = t_axis(dur); n = len(t)
    wob = 1 + 0.0025 * np.sin(2 * np.pi * 0.7 * t) + 0.0015 * np.sin(2 * np.pi * 2.3 * t)
    ph = 2 * np.pi * np.cumsum(f * wob) / SR
    y = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.12 * np.sin(4 * ph) + 0.06 * np.sin(6 * ph)
    y += bp(RNG.normal(0, 1, n), f, f * 4) * 0.06
    y *= env_adsr(n, 0.05, 0.05, 0.9, 0.12)
    return amp * y / (np.max(np.abs(y)) + 1e-9)


VOWELS = {'a': ((730, 1090, 2440), (80, 90, 120)), 'o': ((570, 840, 2410), (70, 80, 110)),
          'u': ((300, 870, 2240), (60, 80, 100)), 'e': ((530, 1840, 2480), (60, 90, 120)),
          'i': ((270, 2290, 3010), (60, 100, 120))}


def voice(f, dur, amp=1.0, vowel='a', voices=1, vib=5.0, formant_shift=1.0):
    t = t_axis(dur); n = len(t)
    out = np.zeros(n)
    for v in range(voices):
        det = 1 + (RNG.uniform(-0.008, 0.008) if voices > 1 else 0)
        vibr = 1 + 0.008 * np.sin(2 * np.pi * (vib + RNG.uniform(-0.4, 0.4)) * t + RNG.uniform(0, 6)) * np.clip(t / 0.5, 0, 1)
        ph = np.cumsum(f * det * vibr) / SR
        saw = 2 * (ph - np.floor(ph + 0.5))
        src = lp(saw, 4000) + bp(RNG.normal(0, 1, n), 1000, 5000) * 0.03
        fs, bws = VOWELS[vowel]
        y = sum(resonator(src, ff * formant_shift, ff * formant_shift / bw, g) for ff, bw, g in zip(fs, bws, (1.0, 0.6, 0.25)))
        out += y
    out *= env_adsr(n, 0.15, 0.1, 0.9, min(0.4, dur * 0.3))
    return amp * out / (np.max(np.abs(out)) + 1e-9)


# --------------------------------------------------------------------------- ambience

def noise_bed(dur, lo, hi, amp, mod_rate=0.1, mod_depth=0.5):
    t = t_axis(dur); n = len(t)
    y = bp(RNG.normal(0, 1, n), lo, hi)
    m = 1 + mod_depth * (np.sin(2 * np.pi * mod_rate * t + RNG.uniform(0, 6)) * 0.6 +
                         np.sin(2 * np.pi * mod_rate * 2.7 * t + RNG.uniform(0, 6)) * 0.4)
    y = y * m
    return amp * y / (np.std(y) * 4 + 1e-9)


def wind(dur, amp=0.3, gust=0.12):
    return noise_bed(dur, 150, 1200, amp, gust, 0.6) + noise_bed(dur, 1200, 5000, amp * 0.3, gust * 1.7, 0.8)


def water_lap(dur, amp=0.3, rate=0.6):
    t = t_axis(dur); n = len(t)
    y = np.zeros(n)
    k = 0.0
    while k < dur:
        k += RNG.exponential(1 / rate)
        i = int(k * SR)
        ln = int(RNG.uniform(0.3, 0.9) * SR)
        if i + ln >= n:
            break
        seg = bp(RNG.normal(0, 1, ln), 200, RNG.uniform(1200, 3000)) * np.hanning(ln) ** 2
        y[i:i + ln] += seg * RNG.uniform(0.4, 1.0)
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def surf(dur, amp=0.4, period=7.0):
    t = t_axis(dur); n = len(t)
    env = np.zeros(n)
    k = RNG.uniform(0, period)
    while k < dur + period:
        c = k
        env += np.exp(-((t - c) / 1.6) ** 2) * (1 + 0.6 * np.clip((t - c) / 3, 0, 1) * np.exp(-(t - c) / 2.5) * (t > c))
        k += period * RNG.uniform(0.75, 1.3)
    y = lp(RNG.normal(0, 1, n), 2500) * (0.25 + env) + hp(RNG.normal(0, 1, n), 3000) * env * 0.15
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def gull(dur=0.9, f0=None):
    f0 = f0 or RNG.uniform(1100, 1500)
    t = t_axis(dur); n = len(t)
    calls = np.zeros(n)
    for j in range(RNG.integers(2, 5)):
        st = j * 0.22
        mask = (t >= st) & (t < st + 0.2)
        tt = t - st
        f = f0 * (1 + 0.35 * np.sin(np.pi * np.clip(tt / 0.2, 0, 1)))
        ph = 2 * np.pi * np.cumsum(f * mask) / SR
        calls += mask * (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.sin(np.pi * np.clip(tt / 0.2, 0, 1))
    return calls / (np.max(np.abs(calls)) + 1e-9)


def kite_cry(dur=1.2):
    t = t_axis(dur)
    f = 2200 * (1 - 0.35 * t / dur) * (1 + 0.04 * np.sin(2 * np.pi * 18 * t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 1.5
    return y


def bird_chirp(f0=None):
    f0 = f0 or RNG.uniform(2500, 5000)
    dur = RNG.uniform(0.05, 0.14)
    t = t_axis(dur)
    f = f0 * (1 + RNG.uniform(-0.4, 0.4) * t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur)


def scatter_events(dur, rate, make, amp, jitter_pan=True):
    """Scatter short event sounds; returns stereo (n,2)."""
    n = int(dur * SR)
    out = np.zeros((n, 2))
    k = RNG.exponential(1 / rate)
    while k < dur:
        ev = make()
        i = int(k * SR)
        j = min(n, i + len(ev))
        pan = RNG.uniform(0.15, 0.85) if jitter_pan else 0.5
        a = amp * RNG.uniform(0.4, 1.0)
        out[i:j, 0] += ev[:j - i] * a * np.sqrt(1 - pan)
        out[i:j, 1] += ev[:j - i] * a * np.sqrt(pan)
        k += RNG.exponential(1 / rate)
    return out


def cicadas(dur, amp=0.15):
    t = t_axis(dur); n = len(t)
    y = bp(RNG.normal(0, 1, n), 4500, 8000)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 120 * t))
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t + RNG.uniform(0, 6))
    return amp * y * am * swell / (np.std(y) * 4)


def crowd(dur, amp=0.2, people=24):
    n = int(dur * SR)
    out = np.zeros(n)
    for p in range(people):
        src = RNG.normal(0, 1, n)
        vf = VOWELS[RNG.choice(list(VOWELS))][0]
        y = resonator(src, vf[0] * RNG.uniform(0.8, 1.1), 6) + 0.5 * resonator(src, vf[1] * RNG.uniform(0.85, 1.1), 8)
        t = np.arange(n) / SR
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * RNG.uniform(2.5, 5) * t + RNG.uniform(0, 6))
        talk = (np.sin(2 * np.pi * RNG.uniform(0.05, 0.2) * t + RNG.uniform(0, 6)) > 0.2)
        out += y * syl * talk
    out = lp(out, 2500)
    return amp * out / (np.std(out) * 4 + 1e-9)


def chisel(dur, amp=0.2, rate=1.5):
    def tap():
        m = int(0.08 * SR); t = np.arange(m) / SR
        return resonator(RNG.normal(0, 1, m) * np.exp(-t / 0.003), RNG.uniform(2500, 4200), 25) * 0.6
    return scatter_events(dur, rate, tap, amp)


def fire(dur, amp=0.3):
    n = int(dur * SR)
    roar = noise_bed(dur, 60, 500, amp * 0.6, 0.3, 0.5)
    def crack():          # r6: fewer, softer, duller cracks with varied strength (was 12/s, 2 ms, hp only)
        m = int(0.03 * SR); t = np.arange(m) / SR
        return lp(hp(RNG.normal(0, 1, m), 1500), 7000) * np.exp(-t / 0.004) * RNG.uniform(0.3, 1.0)
    st = scatter_events(dur, 6, crack, amp * 0.8)
    return np.stack([roar, roar * 0.95], 1) + st


def bees(dur, amp=0.1):
    t = t_axis(dur); n = len(t)
    y = np.zeros(n)
    for j in range(6):
        f = RNG.uniform(190, 250) * (1 + 0.03 * np.sin(2 * np.pi * RNG.uniform(0.2, 1) * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y += (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * (0.5 + 0.5 * np.sin(2 * np.pi * RNG.uniform(0.05, 0.3) * t + j))
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def frogs(dur, amp=0.1):
    def croak():
        m = int(0.25 * SR); t = np.arange(m) / SR
        f = RNG.uniform(350, 600)
        return np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 30 * t))) * np.sin(np.pi * t / 0.25)
    return scatter_events(dur, 1.5, croak, amp)


def oars(dur, amp=0.2, period=2.4):
    def stroke():
        m = int(0.9 * SR); t = np.arange(m) / SR
        return bp(RNG.normal(0, 1, m), 300, 2500) * np.exp(-((t - 0.25) / 0.12) ** 2)
    n = int(dur * SR); out = np.zeros((n, 2))
    k = 0.3
    while k < dur - 1:
        s = stroke(); i = int(k * SR)
        out[i:i + len(s), 0] += s * amp; out[i:i + len(s), 1] += s * amp * 0.9
        k += period
    return out


# --------------------------------------------------------------------------- space & mix

def reverb_ir(seconds=2.0, predelay=0.02, damp=4000, early=6, seed_=3):
    r = np.random.default_rng(seed_)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    irs = []
    for ch in range(2):
        nz = r.normal(0, 1, n) * np.exp(-6.9 * t / seconds)
        nz = lp(nz, damp)
        pre = np.zeros(int(predelay * SR))
        ir = np.concatenate([pre, nz])
        for e in range(early):
            i = int(r.uniform(0.005, 0.06) * SR) + len(pre)
            if i < len(ir):
                ir[i] += r.uniform(0.3, 0.8) * (1 if r.random() > 0.5 else -1) * 8
        irs.append(ir / np.sqrt(np.sum(ir ** 2)))
    return irs


def apply_reverb(st, ir, wet=0.25):
    out = np.zeros((st.shape[0], 2))
    for ch in range(2):
        w = fftconvolve(st[:, ch], ir[ch])[:st.shape[0]]
        # wet normalised to the dry signal's level, so `wet` is a true dry/wet balance
        w *= (np.sqrt(np.mean(st[:, ch] ** 2)) + 1e-12) / (np.sqrt(np.mean(w ** 2)) + 1e-12)
        out[:, ch] = st[:, ch] * (1 - wet) + w * wet
    return out


def place(buf, mono, t0, gain=1.0, pan=0.5):
    i = int(t0 * SR)
    if i >= buf.shape[0]:
        return
    j = min(buf.shape[0], i + len(mono))
    buf[i:j, 0] += mono[:j - i] * gain * np.sqrt(1 - pan)
    buf[i:j, 1] += mono[:j - i] * gain * np.sqrt(pan)


def stereo(mono, pan=0.5):
    return np.stack([mono * np.sqrt(1 - pan), mono * np.sqrt(pan)], 1)


def master(st, target_rms_db=-19.0, ceiling=0.80, lookahead=0.005, release=0.08):
    """Normalise to target RMS, then a look-ahead gain limiter (no waveshaping): the gain needed to keep
    every sample under `ceiling` (~ -1.5 dBFS, about -1.5 dBTP after the 2x headroom of the smoothing) is
    min-filtered over +-lookahead, box-smoothed (attack) and released with a one-pole."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    from scipy.signal import lfilter
    st = hp(st.T, 30).T if st.ndim == 2 else st
    rms = np.sqrt(np.mean(st ** 2)) + 1e-12
    st = st * (10 ** (target_rms_db / 20) / rms)
    pk = np.max(np.abs(st), axis=1) if st.ndim == 2 else np.abs(st)
    g_req = np.minimum(1.0, ceiling / (pk + 1e-12))
    if g_req.min() < 1.0:
        L = max(2, int(lookahead * SR))
        gm = minimum_filter1d(g_req, 2 * L + 1)
        ga = uniform_filter1d(gm, L + 1)
        a = np.exp(-1.0 / (release * SR))
        gr = lfilter([1 - a], [1, -a], ga, zi=[ga[0] * a])[0]
        g = np.minimum(ga, gr)
        st = st * (g[:, None] if st.ndim == 2 else g)
    return st


def write_wav(path, st):
    import wave
    x = np.asarray(st, np.float64) * 32767
    r = np.random.default_rng(12345)
    x = x + (r.random(x.shape) - r.random(x.shape))          # TPDF dither, +-1 LSB
    pcm = np.clip(np.round(x), -32768, 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# --------------------------------------------------------------------------- round-2 additions

def bed2(fn, dur, amp, **kw):
    """Independent noise realisations per channel (no rolled copies -> mono-compatible width)."""
    return np.stack([fn(dur, amp, **kw), fn(dur, amp, **kw)], 1)


def hooves(dur, amp=0.2, rate=3.0):
    """Hoof clops on paving: pairs of short band-passed knocks (donkey/horse walk)."""
    def clop():
        m = int(0.09 * SR); t = np.arange(m) / SR
        k = bp(RNG.normal(0, 1, m), 700, 2600) * np.exp(-t / 0.012)
        k += 0.5 * np.sin(2 * np.pi * RNG.uniform(320, 420) * t) * np.exp(-t / 0.02)
        g = np.zeros(int(0.32 * SR)); g[:m] += k; d = int(RNG.uniform(0.11, 0.17) * SR); g[d:d + m] += 0.8 * k
        return g
    return scatter_events(dur, rate, clop, amp)


def creak(dur, amp=0.15, period=2.5):
    """Wooden windlass/shaduf creak: friction noise through a sweeping resonator, periodic."""
    n = int(dur * SR); out = np.zeros((n, 2))
    t0 = RNG.uniform(0, period)
    while t0 < dur:
        m = int(RNG.uniform(0.5, 0.9) * SR); t = np.arange(m) / SR
        src = RNG.normal(0, 1, m) * (0.6 + 0.4 * np.sin(2 * np.pi * RNG.uniform(25, 45) * t) > 0.7)
        f = np.linspace(RNG.uniform(280, 360), RNG.uniform(700, 950), m)
        y = np.zeros(m)
        for seg in range(8):
            a, b = seg * m // 8, (seg + 1) * m // 8
            y[a:b] = resonator(src[a:b], float(f[(a + b) // 2]), 9)
        y *= np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.7
        y /= np.max(np.abs(y)) + 1e-9
        place(out, y, t0, amp, RNG.uniform(0.35, 0.65))
        t0 += period * RNG.uniform(0.93, 1.07)
    return out


def cascade(dur, amp=0.15):
    """Running water / small falls: broadband splash bed."""
    return np.stack([noise_bed(dur, 800, 6000, amp, 0.6, 0.25) + noise_bed(dur, 250, 1100, amp * 0.5, 0.3, 0.3)
                     for _ in range(2)], 1)


def dove(f0=None):
    """Collared/turtle-dove coo, rhythm 1-2-1."""
    f0 = f0 or RNG.uniform(430, 560)
    parts = []
    for L in (0.35, 0.55, 0.3):
        m = int(L * SR); t = np.arange(m) / SR
        f = f0 * (1 + 0.06 * np.sin(np.pi * t / L))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / L) ** 1.5
        parts += [y, np.zeros(int(0.12 * SR))]
    return lp(np.concatenate(parts), 1400)


def steps(dur, amp=0.1, rate=1.8):
    """Sandal steps/scuffs on stone."""
    def st():
        m = int(0.07 * SR); t = np.arange(m) / SR
        return bp(RNG.normal(0, 1, m), 250, 2500) * np.exp(-t / 0.018)
    return scatter_events(dur, rate, st, amp)


def rumble(dur, amp=0.3, t0=0.0, length=3.0):
    """Earthquake/collapse rumble: 30-120 Hz noise swell with debris crackle."""
    n = int(dur * SR); out = np.zeros((n, 2))
    m = int(length * SR); t = np.arange(m) / SR
    y = lp(RNG.normal(0, 1, m), 120) * np.clip(np.sin(np.pi * np.clip(t / length, 0, 1)), 0, 1) ** 0.6
    y += 0.25 * bp(RNG.normal(0, 1, m), 400, 3000) * (RNG.random(m) > 0.995) * np.exp(-t / length)
    y /= np.max(np.abs(y)) + 1e-9
    place(out, y, t0, amp, 0.5)
    return out


def haul_chant(dur, amp=0.15, period=2.5, f=105.0, t0=0.3):
    """Work-gang call-and-response grunts on a pulling cycle (t0: first call, s)."""
    n = int(dur * SR); out = np.zeros((n, 2))
    k = 0
    while t0 < dur:
        L = 0.55 if k % 2 == 0 else 0.4
        y = voice(f * (1.0 if k % 2 == 0 else 0.9), L, 1.0, 'o' if k % 2 == 0 else 'a', voices=6 if k % 2 else 1)
        place(out, y, t0, amp * (0.8 if k % 2 == 0 else 1.0), 0.4 if k % 2 == 0 else 0.6)
        t0 += period / 2
        k += 1
    return out


def ibis_call():
    """Low nasal croak (sacred ibis / waders)."""
    m = int(0.45 * SR); t = np.arange(m) / SR
    f = 260 * (1 - 0.15 * t / t[-1])
    ph = np.cumsum(f) / SR
    y = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + np.sin(4 * np.pi * ph) * 0.5
    return bp(y, 300, 2200) * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.5


def keleustes(dur, amp=0.12, period=4.8):
    """Rowing master's call over the oar stroke."""
    n = int(dur * SR); out = np.zeros((n, 2))
    t0 = 0.4
    while t0 < dur:
        place(out, voice(RNG.uniform(140, 165), 0.45, 1.0, 'o'), t0, amp, 0.4)
        t0 += period
    return out
