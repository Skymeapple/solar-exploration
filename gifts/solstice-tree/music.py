"""Score for the film: 'O Tannenbaum' (traditional) on a synthesised music box. Writes a 15 s stereo WAV.

The last melody note lands at t = 11.5 s, when the Sun opens into the star.
"""
import sys, wave
import numpy as np

SR, DUR = 48000, 15.0
N = int(SR * DUR)
dry = np.zeros((N + SR * 4, 2)); rng = np.random.default_rng(25)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def add(t, s, pan=0.0, g=1.0):
    i = int(t * SR); s = s[: len(dry) - i] * g
    dry[i:i + len(s), 0] += s * np.cos((pan + 1) * np.pi / 4); dry[i:i + len(s), 1] += s * np.sin((pan + 1) * np.pi / 4)


def tine(m, dur=2.6):
    """A plucked steel comb: near-harmonic partials that die at different rates, plus the pin's tick."""
    t = np.arange(int(dur * SR)) / SR; f = hz(m); s = 0
    for r, a, d in ((1, 1, 1.5), (2.0, .32, 2.6), (3.01, .10, 4), (5.42, .16, 9), (8.9, .06, 16)):
        if f * r < 18000: s = s + a * np.sin(2 * np.pi * f * r * t) * np.exp(-d * t * (f / 700) ** .35)
    s[:240] += rng.normal(0, .10, 240) * np.linspace(1, 0, 240) ** 2
    return s * np.minimum(1, t / .0015)


def pad(m, dur, att=1.0, rel=1.5):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * k * (1 + dt) * t + k) / k ** 2.2 for k in (1, 2, 3, 4) for dt in (-.0016, .0013))
    return s * np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel)


def noise_band(dur, f0, f1, q=.25):
    """Swept air: noise shaped in overlapping spectral frames."""
    n, h = 2048, 512; out = np.zeros(int(dur * SR) + n); w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR)
    for i in range(0, int(dur * SR), h):
        x = i / (dur * SR); c = f0 * (f1 / f0) ** x
        out[i:i + n] += np.fft.irfft(np.fft.rfft(rng.normal(size=n) * w) * np.exp(-(np.log(np.maximum(fr, 1) / c) / q) ** 2)) * w * np.sin(np.pi * x) ** 1.3
    return out


BEAT = .76; T0 = 11.5 - 11 * BEAT - 1 * BEAT      # pickup starts 12 beats before the final note
mel = [(0, 72, 1), (1, 77, .75), (1.75, 77, .25), (2, 77, 1), (3, 79, 1), (4, 81, .75), (4.75, 81, .25), (5, 81, 1.5), (6.5, 81, .5),
       (7, 79, .5), (7.5, 81, .5), (8, 82, 1), (9, 76, 1), (10, 79, 2), (12, 77, 3)]
for b, m, d in mel:
    hum = rng.normal(0, .004)
    add(T0 + b * BEAT + hum, tine(m + 12), .12, .30); add(T0 + b * BEAT + hum, tine(m), -.08, .17)
# broken chords, one per bar: F, F/A, Gm7-C7, C7, F
bars = [(1, (53, 60, 65)), (4, (57, 60, 65)), (7, (58, 62, 67)), (8, (48, 58, 64)), (10, (48, 58, 64))]
for b, ch in bars:
    ln = {1: 3, 4: 3, 7: 1, 8: 2, 10: 2}[b]
    for i in range(ln * 2): add(T0 + (b + i / 2) * BEAT, tine(ch[(0, 1, 2, 1, 2, 1)[i % 6]] + 12, 1.8), -.35 + .12 * (i % 3), .085)
    for m in ch: add(T0 + b * BEAT - .2, pad(m, ln * BEAT + .7, .5, .7), (m % 5 - 2) * .2, .028)
# star chord and bell shimmer
for m in (41, 53, 60, 65, 69, 72): add(11.42, pad(m, 3.6, .15, 2.6), (m % 5 - 2) * .2, .040)
for i, m in enumerate((77, 81, 84, 89, 93, 96, 101)): add(11.5 + .055 * i, tine(m, 3.4), -.6 + .2 * i, .10)
for i, m in enumerate((89, 84, 81, 84, 89)): add(12.7 + .38 * i, tine(m, 2.6), .3 * (-1) ** i, .075 - .008 * i)
for i in range(60): add(11.5 + rng.exponential(.7), tine(rng.choice((101, 105, 108, 113)), .8), rng.uniform(-.9, .9), .010)
# winding key, latch, petals and rising sleeves
for i in range(11): c = rng.normal(size=500) * np.exp(-np.arange(500) / 55); add(.75 + .105 * i, c, .1, .05); add(.79 + .105 * i, tine(103, .08), .1, .015)
add(2.18, tine(58, .5) + np.pad(rng.normal(size=900) * np.exp(-np.arange(900) / 120), (0, int(.5 * SR) - 900)), 0, .12)
for i in range(8): add(2.2 + .13 * ((i * 3) % 8) + .25, noise_band(1.1, 500, 2600), np.sin(i * .8) * .7, .035)
add(7.6, noise_band(3.6, 260, 5200, .35), 0, .075)
t = np.arange(int(3 * SR)) / SR; add(0, pad(41, 3.4, 1.2, 1.4), 0, .035)

# small bright room
ir_t = np.arange(int(2.6 * SR)) / SR
wet = np.zeros_like(dry); L = len(dry) + len(ir_t); L2 = 1 << (L - 1).bit_length()
for c in (0, 1):
    ir = rng.normal(size=len(ir_t)) * np.exp(-ir_t * 2.7); ir = np.convolve(ir, np.ones(5) / 5, "same"); ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    wet[:, c] = np.fft.irfft(np.fft.rfft(dry[:, c], L2) * np.fft.rfft(ir, L2), L2)[: len(dry)]
mix = (dry + .30 * wet)[:N]
mix *= np.minimum(1, (DUR - np.arange(N) / SR) / 1.1)[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.15); mix *= .84 / np.abs(mix).max()
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
