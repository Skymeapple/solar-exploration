"""Compose and mix a 60 s score + ambience for each wonder, synced to its shot cuts.

usage: python score.py <wonder_id> <out.wav> [shots.json]

Tunings are Pythagorean (chains of pure 3:2 fifths), the tuning procedure documented for
Mesopotamia (UET VII 126 / CBS 10996) and for Greek theory. Mode choices per culture follow the
research briefs; ancient melodies themselves are lost (apart from fragments such as the Delphic hymns
and the Hurrian hymn h.6), so melodies here are newly composed in period modes and textures:
heterophonic (melody doubled/ornamented by strings over a drone), not harmonic.

Round-2 changes (after the audio review, reviews/r1/audio.md):
- ambience is designed per shot (CFG['amb'] keyed by shot name, '*' = default) with 0.6 s
  crossfades and a short J-cut lead; interior shots muffle the exterior beds (low-pass bleed)
  and get their own close sounds (steps, lamps) in a room reverb
- ostinato/cadence use the mode's real perfect fifth (or fourth) - no more M6 / tritone
- reverb wet level normalised; independent noise per channel (mono compatible)
- per-film climax time (`hero`), music enters on the first cut, beat grid re-phased at every cut
- per-film metre (5 = 3+2 paeonic pulse), female chorus for the Artemision and the Mausoleum,
  aulos (not salpinx) as melodic lead with salpinx only as natural-harmonic calls, hydraulis
  entering with the Pharos fire, a coda treatment for the fallen Colossus
"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth as S

PY = {  # Pythagorean ratios
    'P1': 1, 'm2': 256 / 243, 'M2': 9 / 8, 'm3': 32 / 27, 'M3': 81 / 64, 'P4': 4 / 3, 'A4': 729 / 512,
    'd5': 1024 / 729, 'P5': 3 / 2, 'm6': 128 / 81, 'M6': 27 / 16, 'm7': 16 / 9, 'M7': 243 / 128,
}
MODES = {
    # Greek octave species named by their Greek names (as degrees above the final)
    'dorian': ['P1', 'm2', 'm3', 'P4', 'P5', 'm6', 'm7'],
    'phrygian': ['P1', 'M2', 'm3', 'P4', 'P5', 'M6', 'm7'],
    'lydian': ['P1', 'M2', 'M3', 'P4', 'P5', 'M6', 'M7'],
    'mixolydian': ['P1', 'm2', 'm3', 'P4', 'd5', 'm6', 'm7'],
    'hypolydian': ['P1', 'M2', 'M3', 'A4', 'P5', 'M6', 'M7'],
    # Mesopotamian heptatonic: two different rotations of the fifth-tuned diatonic (the seven
    # tunings of UET VII 126 are rotations of one Pythagorean scale; which rotation suits which
    # context is conjectural)
    'babylonian': ['P1', 'M2', 'm3', 'P4', 'P5', 'M6', 'm7'],
    'babylonian_b': ['P1', 'M2', 'M3', 'P4', 'P5', 'M6', 'm7'],
    # Egyptian: anhemitonic pentatonic (tuning unknown; conjectural)
    'pentatonic': ['P1', 'M2', 'P4', 'P5', 'M6'],
}


def freq(root, mode, degree):
    steps = MODES[mode]
    n = len(steps)
    octv, k = divmod(degree, n)
    return root * PY[steps[k]] * (2 ** octv)


def fifth_degree(mode):
    """Index of the mode's perfect fifth above the final, else its perfect fourth."""
    st = MODES[mode]
    return st.index('P5') if 'P5' in st else st.index('P4')


CFG = {
    '01': dict(title='Great Pyramid', root=146.8, mode='pentatonic', bpm=66, seed=101, hero=46, meter=4,
               drone=('reed', 0.16), melody=['flute', 'reed'], strings='harp', perc=['clap', 'sistrum'],
               cue='sistrum', voice='male', reverb=(1.6, 0.18), memet=True,
               amb={'*': dict(wind=0.16, kites=0.2),
                    'flood': dict(water=0.14, ibis=0.12, birds=0.05, oars=0.08),
                    'harbour': dict(water=0.12, crowd=0.05, birds=0.06),
                    'haulers': dict(wind=0.12, chisel=0.06, chant=0.12, crowd=0.05),
                    'orbit': dict(wind=0.16, chisel=0.12, crowd=0.04),
                    'slope': dict(wind=0.24, kites=0.25, steps=0.05),
                    'silhouette': dict(wind=0.2, kites=0.25)}),
    '02': dict(title='Hanging Gardens', root=146.8, mode='babylonian_b', bpm=66, seed=202, hero=22, meter=2,
               drone=('reed', 0.13), melody=['reed', 'flute'], strings='harp', perc=['frame', 'cymbal'],
               cue='cymbal', voice='male', reverb=(1.4, 0.16),
               interior={'gallery'}, interior_until={'gallery': 0.8}, mus_trim={'gallery': -4.0, 'dusk': -3.0},
               amb={'*': dict(wind=0.07, doves=0.1),
                    'plain': dict(wind=0.1, doves=0.0, birds=0.04),
                    'quay': dict(water=0.16, creak=0.1, frogs=0.04, crowd=0.03),
                    'reveal': dict(water=0.12, cascade=0.1, doves=0.12),
                    'gallery': dict(creak=[(0, 0.06), (7.0, 0.06), (7.8, 0.14)], steps=0.07, cascade=0.06, lamps=0.02, room=0.05),
                    'terrace': dict(cascade=0.08, doves=0.14, bees=0.05),
                    'rack': dict(bees=0.06, doves=0.08),
                    'dusk': dict(frogs=0.06, cascade=0.05, wind=0.08, doves=0.0)}),
    '03': dict(title='Statue of Zeus', root=164.8, mode='dorian', bpm=58, seed=303, hero=34, meter=5, settle=0.6,
               drone=('reed', 0.14), melody=['reed', 'kithara'], strings='kithara', perc=['krotala'],
               cue='krotala', voice='male', reverb=(1.6, 0.18), reverb_in=(3.0, 0.22), air=1.1,
               interior={'threshold', 'pool', 'reveal', 'detail', 'closing'}, room_beds={'crowd'},
               amb={'*': dict(cicadas=0.14, wind=0.05, birds=0.06, crowd=0.05),
                    'valley': dict(crowd=0.0, birds=0.08),
                    'east_front': dict(crowd=[(0, 0.08), (4, 0.05), (8, 0.03)], fire=0.0),
                    'threshold': dict(steps=0.06, lamps=0.03, room=0.04, crowd=0.03),
                    'pool': dict(steps=0.04, lamps=0.04, room=0.05, crowd=0.02),
                    'reveal': dict(steps=0.03, lamps=0.03, room=0.05, crowd=0.04),
                    'detail': dict(lamps=0.03, room=0.05, crowd=0.02),
                    'closing': dict(steps=0.05, lamps=0.04, room=0.05, crowd=[(0, 0.08), (3, 0.12)])}),
    '04': dict(title='Temple of Artemis', root=174.6, mode='lydian', bpm=60, seed=404, hero=24, meter=2,
               drone=('reed', 0.13), melody=['reed', 'lyre'], strings='lyre', perc=['tympanon', 'krotala', 'cymbal'],
               cue='cymbal', voice='female', reverb=(1.8, 0.2), air=1.1,
               interior={'sekos'}, room_beds={'torches'}, mus_trim={'dusk': -1.0},
               amb={'*': dict(wind=0.08, birds=0.1, frogs=0.06, bees=0.06, cicadas=0.08),
                    'lagoon': dict(water=0.06, frogs=0.08),
                    'reeds': dict(frogs=0.1, water=0.06),
                    'altar': dict(fire=0.12, crowd=0.08, steps=0.04),
                    'drums': dict(crowd=0.05),
                    'forest': dict(wind=0.05, frogs=0.0, bees=0.02),
                    'sekos': dict(fire=0.0, torches=0.0, steps=0.0, room=0.05),
                    'dusk': dict(frogs=[(0, 0.03), (2.0, 0.07)], cicadas=0.04, bees=0.0, crowd_far=0.04, fire=0.02)}),
    '05': dict(title='Mausoleum', root=164.8, mode='mixolydian', bpm=60, seed=505, hero=46, meter=2,
               drone=('reed', 0.14), melody=['reed', 'kithara'], strings='kithara', perc=['tympanon'],
               cue='soft', voice='female', reverb=(2.0, 0.22), melody_delay_bars=2, air=1.1, mus_trim={'sunset': -3.0},
               amb={'*': dict(wind=0.08, cicadas=0.1, gulls=0.06),
                    'harbour': dict(water=0.12, gulls=0.12),
                    'avenue': dict(crowd=0.1, steps=0.06, cicadas=0.12, hooves=0.03),
                    'propylon': dict(crowd=0.06, chisel=0.0, steps=0.06),
                    'frieze': dict(chisel=0.0, wind=0.06),
                    'orbit': dict(wind=0.12),
                    'quadriga': dict(wind=0.16, cicadas=0.0, gulls=0.03),
                    'sunset': dict(water=0.05, wind=0.1, cicadas=0.04)}),
    '06': dict(title='Colossus of Rhodes', root=164.8, mode='dorian', bpm=72, seed=606, hero=44, meter=5,
               drone=('reed', 0.14), melody=['reed', 'kithara'], strings='kithara', perc=['tympanon', 'cymbal'],
               cue='cymbal', voice='male', reverb=(1.6, 0.18), salpinx_calls=True, coda='coda', coda_rumble=(0.0, 0.0), air=1.1,
               amb={'*': dict(wind=0.1, gulls=0.1),
                    'predawn': dict(water=0.1, oars=0.08, keleustes=0.05, gulls=0.04),
                    'sunrise': dict(water=0.06, gulls=0.06),
                    'harbour': dict(water=0.1, oars=0.05, crowd=0.04, gulls=0.16),
                    'scale': dict(crowd=0.08),
                    'crown': dict(wind=0.2, gulls=0.06),
                    'reveal': dict(wind=0.14, crowd=0.03),
                    'coda': dict(wind=0.12, gulls=0.02, crowd=0.0, crowd_far=0.04)}),
    '07': dict(title='Lighthouse of Alexandria', root=146.8, mode='phrygian', bpm=60, seed=707, hero=40, meter=4,
               drone=('reed', 0.13), drone_late=('organ', 0.12, 'ignite'), melody=['reed', 'hydraulis'],
               strings='harp', perc=['sistrum', 'tympanon'], cue='soft', voice=None, reverb=(2.2, 0.22),
               hydraulis_from='ignite', whoomp=('ignite', 0.6, 0.35),
               amb={'*': dict(wind=0.14, surf=0.18, gulls=0.12),
                    'shore': dict(surf=0.3, gulls=0.14, wind=0.12),
                    'aerial': dict(surf=0.14),
                    'tiers': dict(wind=0.2, gulls=0.1),
                    'ramp': dict(hooves=0.12, crowd=0.04, wind=0.12, steps=0.04),
                    'ignite': dict(fire=[(0, 0.0), (0.6, 0.02), (1.7, 0.1), (4.0, 0.25)], wind=0.14, gulls=0.0),
                    'beacon': dict(fire=0.0, surf=0.2, gulls=0.0),
                    'night_arc': dict(fire=0.05, crowd=0.03, gulls=0.0, surf=0.14)}),
    '08': dict(title='Walls of Babylon', root=146.8, mode='babylonian', bpm=72, seed=808, hero=29, meter=4,
               drone=('reed', 0.14), melody=['reed', 'lyre'], strings='lyre', perc=['kettle', 'frame', 'cymbal'],
               cue='kettle', voice='male', reverb=(1.8, 0.2), settle=0.55, settle_at=(3.0, 4.0), swell_into='gate_reveal',
               perc_off={'glaze_macro'},
               processional={'lions', 'gate_reveal', 'through_arch'},
               amb={'*': dict(wind=0.08),
                    'aerial': dict(wind=0.1, birds=0.04),
                    'military_road': dict(crowd=0.06, hooves=0.05, steps=0.06),
                    'lions': dict(crowd=0.17, hooves=0.08),
                    'gate_reveal': dict(crowd=0.22, hooves=0.06, cheer=0.35),
                    'glaze_macro': dict(wind=0.05),
                    'through_arch': dict(crowd=0.1, steps=0.05),
                    'closing_crane': dict(crowd=0.0, crowd_far=0.04, wind=0.1, water=0.03)}),
}

# beds that belong to the room (not muffled on interior shots)
INTERIOR_BEDS = {'steps', 'lamps', 'creak', 'torches', 'room'}


def intensity_curve(hero, dur=60.0, settle=None, settle_delay=6.0, settle_len=6.0):
    """0..1 dynamic envelope: gentle start, swell to the hero moment, resolve.
    settle: if set, the base level falls to this value over the 6-12 s after the hero."""
    t = np.linspace(0, dur, 601)
    base = 0.25 + 0.5 * np.clip((t - 4) / max(8.0, hero - 4), 0, 1) ** 1.3
    if settle is not None:
        k = np.clip((t - hero - settle_delay) / settle_len, 0, 1)
        base = base * (1 - k) + settle * k
    peak = 0.3 * np.exp(-((t - hero) / 7.0) ** 2)
    tail = np.clip((dur - t) / 9.0, 0, 1)
    return t, np.clip((base + peak) * (0.35 + 0.65 * tail), 0, 1)


def shot_env(shots, values, n, xfade=0.6, lead=0.3):
    """Per-sample gain envelope from per-shot values, crossfaded around each cut (J-cut lead)."""
    t = np.arange(n) / S.SR
    env = np.full(n, values[0], dtype=float)
    for k in range(1, len(shots)):
        c = shots[k]['start'] - lead
        a = np.clip((t - (c - xfade / 2)) / xfade, 0, 1)
        a = a * a * (3 - 2 * a)
        env = env * (1 - a) + values[k] * a
    return env


def make_bed(kind, dur, t0=0.0):
    """Unit-level ambience bed, stereo (n,2)."""
    if kind == 'wind':
        return S.bed2(S.wind, dur, 1.0)
    if kind == 'water':
        return np.stack([S.water_lap(dur, 1.0), S.water_lap(dur, 1.0)], 1)
    if kind == 'surf':
        return S.bed2(S.surf, dur, 1.0)
    if kind == 'gulls':
        return S.scatter_events(dur, 0.35, lambda: S.gull(), 1.0)
    if kind == 'kites':
        return S.scatter_events(dur, 0.12, lambda: S.kite_cry(), 0.6)
    if kind == 'birds':
        return S.scatter_events(dur, 3.0, lambda: S.bird_chirp(), 0.5)
    if kind == 'doves':
        return S.scatter_events(dur, 0.35, lambda: S.dove(), 0.8)
    if kind == 'ibis':
        return S.scatter_events(dur, 0.4, lambda: S.ibis_call(), 0.7)
    if kind == 'cicadas':
        return S.bed2(S.cicadas, dur, 1.0)
    if kind == 'crowd':
        return S.bed2(S.crowd, dur, 1.0)
    if kind == 'crowd_far':  # a crowd heard from far above / across: no consonant detail
        return 0.7 * S.lp(make_bed('crowd', dur).T, 1000).T
    if kind == 'cheer':      # acclamation bursts (~1.2 s swells of the crowd), the first on the shot's cut
        def burst():
            m = int(1.2 * S.SR); w = np.sin(np.pi * np.arange(m) / m) ** 1.5
            return S.crowd(1.2, 1.0) * w
        out = np.zeros((int(dur * S.SR), 2)); r = np.random.default_rng(88); t = t0
        while t < dur - 1.3:                  # deterministic: the first burst on the shot's cut, then every ~3.2 s
            i = int(t * S.SR); b = burst() * r.uniform(0.7, 1.0); pan = r.uniform(0.3, 0.7)
            out[i:i + len(b), 0] += b * np.sqrt(1 - pan); out[i:i + len(b), 1] += b * np.sqrt(pan)
            t += 3.2 + r.uniform(-0.6, 0.6)
        return out
    if kind == 'chisel':
        return S.chisel(dur, 1.0)
    if kind == 'bees':
        return S.stereo(S.bees(dur, 1.0), 0.6)
    if kind == 'frogs':
        return S.frogs(dur, 1.0)
    if kind == 'oars':
        return S.oars(dur, 1.0)
    if kind == 'keleustes':
        k = S.keleustes(dur, 1.0, period=2.4 * 2)          # the ship is ~300 m off: distance-filtered
        k = S.lp(k.T, 1500).T if k.ndim == 2 else S.stereo(S.lp(k, 1500))
        return S.apply_reverb(k, S.reverb_ir(1.2, 0.04, 3000), 0.35)   # r6: heard across open water
    if kind == 'creak':
        return S.creak(dur, 1.0, period=2.5)
    if kind == 'fire':
        return S.fire(dur, 1.0)
    if kind == 'torches':
        return S.fire(dur, 1.0) * 0.8
    if kind == 'lamps':      # oil lamps: a soft breathy flutter with rare small sputters, no crackle
        fl = S.noise_bed(dur, 250, 1400, 0.35, 0.6, 0.7)

        def sput():
            m = int(0.06 * S.SR); tt = np.arange(m) / S.SR
            return S.lp(np.random.default_rng().normal(0, 1, m), 2200) * np.exp(-tt / 0.012)
        return np.stack([fl, fl * 0.97], 1) + S.scatter_events(dur, 0.5, sput, 0.25)
    if kind == 'hooves':
        return S.hooves(dur, 1.0)
    if kind == 'steps':
        return S.steps(dur, 1.0)
    if kind == 'cascade':
        return S.cascade(dur, 1.0)
    if kind == 'chant':      # pulls every 2 s from t=0: on the beat of film 01's exact 60 bpm grid
        return S.haul_chant(dur, 1.0, period=2.0, t0=0.0)
    if kind == 'room':       # interior room tone: low, slow, barely-moving air
        r = S.noise_bed(dur, 70, 500, 1.0, 0.05, 0.25)
        return np.stack([r, S.noise_bed(dur, 70, 500, 1.0, 0.05, 0.25)], 1)
    raise KeyError(kind)


class TempoMap:
    """One beat grid shared by every rhythmic layer. Each shot from `start` gets its own local tempo
    (within a few % of the nominal) so that it holds a whole number of bars; the bar restarts on
    every cut, so cuts always land on beat 1 and no beat is truncated."""

    def __init__(self, cues, start, end, beat, meter, search=0.25, ramp_tol=0.04, nramp=3):
        bounds = [start] + [c for c in cues if start + 1e-6 < c < end - 1e-6] + [end]
        segs = [b - a for a, b in zip(bounds[:-1], bounds[1:])]
        # allowed beats per shot: whole bars, or whole bars plus a short closing bar (2 or 3 of 4, 3 or 4 of 6,
        # a '2' or '3' group of 5/8, 2 of 3)
        part = {4: (2, 3), 6: (3, 4), 5: (2, 3), 3: (2,), 2: (1,)}.get(meter, ())
        allowed = sorted({k * meter for k in range(1, 64)} |
                         {k * meter + h for h in part for k in range(0, 64)})

        def fit(bt):
            nbs, dev = [], 0.0
            for j, L in enumerate(segs):
                last = j == len(segs) - 1          # the music's tail is not a cut: whole beats are fine
                pool = range(1, 400) if last else allowed
                nb = min(pool, key=lambda q: abs(L / q / bt - 1))
                nbs.append(nb)
                if not last:
                    dev = max(dev, abs(L / nb / bt - 1))
            return dev, nbs

        def build(bt, nbs):
            """Beat durations per shot. Where neighbouring shots differ by more than ramp_tol the
            tempo is ramped symmetrically across the cut (the last nramp beats before it and the
            first nramp after it step through the mean); only the shot's other beats are rescaled
            to keep its length, so the body of every shot stays at its own steady tempo."""
            lbs = [L / nb for L, nb in zip(segs, nbs)]
            ds = [np.full(nb, lb) for nb, lb in zip(nbs, lbs)]
            fixed = [np.zeros(nb, bool) for nb in nbs]
            for j in range(len(segs) - 1):
                a, b = lbs[j], lbs[j + 1]
                if abs(b / a - 1) <= ramp_tol:
                    continue
                r = min(nramp, nbs[j] // 3, nbs[j + 1] // 3)
                if r < 1:
                    continue
                ramp = np.linspace(a, b, 2 * r + 2)[1:-1]      # 2r steps strictly between a and b
                ds[j][-r:] = ramp[:r]; fixed[j][-r:] = True
                ds[j + 1][:r] = ramp[r:]; fixed[j + 1][:r] = True
            for j, L in enumerate(segs):
                free = ~fixed[j]
                if free.any():
                    ds[j][free] *= (L - ds[j][fixed[j]].sum()) / ds[j][free].sum()
                else:
                    ds[j] *= L / ds[j].sum()
            return ds

        best = None
        for f in np.linspace(1 - search, 1 + search, 201):
            bt = beat * f
            _, nbs = fit(bt)
            ds = build(bt, nbs)
            body = np.concatenate(ds[:-1]) if len(ds) > 1 else ds[0]
            dev = float(np.max(np.abs(body / bt - 1)))
            allb = np.concatenate(ds)
            step = float(np.max(np.abs(allb[1:] / allb[:-1] - 1))) if len(allb) > 1 else 0.0
            key = (round(max(dev, step) + 0.2 * abs(f - 1), 4), abs(f - 1))   # stay near the composed tempo
            if best is None or key < best[0]:
                best = (key, bt, nbs, ds, dev, step)
        self.beat = best[1]
        self.max_dev = best[4]        # largest beat deviation from the film tempo (after ramps, tail excluded)
        self.max_step = best[5]       # largest beat-to-beat tempo change
        self.times = []          # beat onset times (seconds)
        self.pos = []            # position in bar (0 = downbeat)
        for j, (a, d) in enumerate(zip(bounds[:-1], best[3])):
            tt = a + np.concatenate([[0.0], np.cumsum(d)[:-1]])
            for k in range(len(d)):
                self.times.append(float(tt[k]))
                self.pos.append(k % meter)
        self.times.append(end)
        self.tarr = np.array(self.times)
        self.nbeats = len(self.times) - 1

    def t(self, b):
        """Time of (fractional) global beat position b."""
        b = float(np.clip(b, 0, self.nbeats))
        i = int(min(np.floor(b), self.nbeats - 1))
        return self.tarr[i] + (b - i) * (self.tarr[i + 1] - self.tarr[i])

    def beat_at(self, tt):
        return float(np.interp(tt, self.tarr, np.arange(len(self.tarr))))

    def next_downbeat(self, b):
        """First downbeat at or after beat position b."""
        i = int(np.ceil(b - 1e-6))
        while i < self.nbeats and self.pos[i] != 0:
            i += 1
        return i


def compose(wid, out_path, shots=None, dur=60.0):
    c = CFG[wid]
    S.seed(c['seed'])
    rng = np.random.default_rng(c['seed'])
    n = int(dur * S.SR)
    mus = np.zeros((n, 2))
    if not shots:
        shots = [dict(name='s%d' % i, start=10.0 * i, dur=10.0) for i in range(6)]
    cues = [s['start'] for s in shots]
    names = [s['name'] for s in shots]
    start_of = {s['name']: s['start'] for s in shots}
    hero = c.get('hero', dur * 0.72)
    tI, I = intensity_curve(hero, dur, c.get('settle'), *c.get('settle_at', (6.0, 6.0)))
    inten = lambda tt: float(np.interp(tt, tI, I))
    beat = 60.0 / c['bpm']
    root, mode = c['root'], c['mode']
    nd = len(MODES[mode])
    f5 = fifth_degree(mode)
    entry = cues[1] if len(cues) > 1 and cues[1] >= 6 else 10.0
    coda_t = start_of.get(c.get('coda'), dur + 1)
    music_end = min(dur - 3.0, coda_t)

    # ---- drone (root + fifth), long notes with swells; optional late drone (e.g. hydraulis at the fire)
    late = c.get('drone_late')
    late_t = start_of.get(late[2], dur + 1) if late else dur + 1

    r5 = freq(root, mode, f5) / root          # the mode's own fifth (P4 where the mode has no P5)

    def drone_note(kind, tt, d):
        if kind == 'reed':
            y = S.reed(root, d, 1.0, vib=0.0, vib_depth=0.0, attack=1.2, formants=((600, 4), (1300, 5), (2600, 7)))
            y5 = S.reed(root * r5, d, 1.0, vib=0.0, vib_depth=0.0, attack=1.5, formants=((600, 4), (1300, 5), (2600, 7)))
            return 0.7 * y + 0.4 * y5
        return S.organ(root, d) + 0.5 * S.organ(root * r5, d)

    seg = 8.0
    tt = 0.5
    while tt < dur - 1:
        d = min(seg + 1.0, dur - tt)
        if late and tt < late_t - 0.5 < tt + d:      # end this note at the switch, next starts on it
            d = late_t + 0.5 - tt
        use_late = late and tt + d / 2 >= late_t
        kind, dgain = (late[0], late[1]) if use_late else c['drone']
        g = dgain * (0.55 + 0.6 * inten(tt + d / 2))
        y = drone_note(kind, tt, d)
        fade = np.ones(len(y)); m = int(1.0 * S.SR)
        fade[:m] = np.linspace(0, 1, m); fade[-m:] = np.linspace(1, 0, m)
        S.place(mus, S.hp(S.lp(y * fade, 3000), 140), tt, g * 0.8, 0.5)
        tt = late_t - 0.5 if (late and tt < late_t - 0.5 < tt + seg) else tt + seg

    # ---- strings: free-rhythm prelude, then pulsed ostinato under the melody (re-phased at cuts)
    skind = c['strings']
    body = (skind,)
    t = 1.2
    while t < entry:
        deg = int(rng.choice([0, 2, f5, nd, f5, 2, nd + 2]))
        S.place(mus, S.pluck(freq(root, mode, deg), 3.0, bright=0.45, decay=0.997, body=body), t, 0.32, rng.uniform(0.3, 0.7))
        t += rng.choice([0.45, 0.6, 0.9, 1.3]) * (1.6 - inten(t))
    meter = c.get('meter', 4)
    TM = TempoMap(cues, entry, music_end, beat, meter)
    beat = TM.beat
    pattern = [0, f5, nd, f5, 2, f5, nd, f5]
    for i, t in enumerate(TM.t(h / 2) for h in range(2 * TM.nbeats)):
        g = 0.22 * (0.5 + inten(t))
        f = freq(root, mode, pattern[i % len(pattern)] + (0 if (i // 16) % 2 == 0 else 1))
        S.place(mus, S.pluck(f, 1.6, bright=0.5, decay=0.995, body=body), t + rng.normal(0, 0.008), g, 0.35 + 0.3 * (i % 2))

    # ---- melody: motif-based phrases in the mode (heterophony: lead + plucked doubling)
    lead = c['melody'][0]
    second = c['melody'][1] if len(c['melody']) > 1 else lead
    hyd_t = start_of.get(c.get('hydraulis_from'), 0.0)

    def make_motif(length=6):
        degs = [nd + int(rng.choice([0, 1, 2, 3, 4]))]
        for _ in range(length - 1):
            step = int(rng.choice([-2, -1, -1, 1, 1, 2, 0]))
            degs.append(int(np.clip(degs[-1] + step, nd - 2, 2 * nd + 2)))
        rhy = list(rng.choice([1, 1, 2, 0.5, 0.5, 1.5], size=length))
        rhy[-1] = 3
        return degs, rhy
    A = make_motif(6); B = make_motif(7); C = make_motif(5)
    phrases = [A, A, B, A, C, B, A]
    bpos = float(TM.next_downbeat(c.get('melody_delay_bars', 0) * meter))
    p = 0
    while TM.t(bpos) < music_end - 3 and p < 40:
        degs, rhy = phrases[p % len(phrases)]
        shift = 0 if p % 4 < 2 else int(rng.choice([0, 1, -1]))
        t = TM.t(bpos)
        inst = lead if p % 3 != 2 else second
        if c.get('hydraulis_from'):
            inst = 'hydraulis' if t >= hyd_t else (lead if inst == 'hydraulis' else inst)
        for d_, r_ in zip(degs, rhy):
            t = TM.t(bpos)
            L = TM.t(bpos + r_) - t
            if t + L > music_end - 1:
                break
            f = freq(root, mode, d_ + shift)
            g = 0.30 * (0.45 + 0.75 * inten(t))
            if inst == 'reed':      # aulos / reed pipe (double pipe with drone); memet = beating unison
                if c.get('memet'):
                    y = S.reed(f, L * 1.02, 1.0, double=True, drone_f=f * 1.004, pitch_bend=-0.01)
                else:
                    y = S.reed(f, L * 1.02, 1.0, double=True, drone_f=root, pitch_bend=-0.01)
            elif inst == 'flute':
                y = S.flute(f * 2, L * 1.05)
            elif inst == 'hydraulis':
                y = S.organ(f, L) + 0.5 * S.organ(f * 1.5, L)
                g *= 0.8
            elif inst in ('kithara', 'lyre', 'harp'):
                y = S.pluck(f, max(L, 1.2), bright=0.6, decay=0.996, body=(inst,))
            else:
                y = S.reed(f, L)
            S.place(mus, y, t, g, 0.48)
            if inst not in ('kithara', 'lyre', 'harp') and rng.random() < 0.6:
                S.place(mus, S.pluck(f, 1.2, 0.55, 0.995, body), t - 0.02, g * 0.45, 0.62)
            bpos += float(r_)
        bpos += float(rng.choice([1, 2, 2, 3]))
        if p % 2 == 1:                      # phrase pairs start on a downbeat
            bpos = float(TM.next_downbeat(bpos))
        p += 1

    # ---- salpinx: signal calls on natural harmonics only, at the hero moment
    if c.get('salpinx_calls'):
        f0 = 110.0
        for k, (h, L) in enumerate([(2, 0.5), (3, 0.5), (4, 1.4), (3, 0.4), (4, 1.8)]):
            tt = hero - 1.0 + sum(x[1] for x in [(2, 0.5), (3, 0.5), (4, 1.4), (3, 0.4), (4, 1.8)][:k]) + 0.08 * k
            S.place(mus, S.brass(f0 * h, L), tt, 0.16, 0.45)

    # ---- voices (unison chant) before/at the hero; female chorus where the cult had women
    vk = c.get('voice')
    if vk:
        vb = float(TM.next_downbeat(TM.beat_at(max(entry, hero - 7.0))))
        for k in range(6):
            t = TM.t(vb)
            deg = [0, 2, 3, 2, 1, 0][k]
            if vk == 'female':
                f = freq(root, mode, deg + nd)          # an octave above the male register
                y = S.voice(f, beat * 3.2, 1.0, 'a' if k % 2 == 0 else 'o', voices=4, formant_shift=1.17)
            else:
                f = freq(root / 2, mode, deg + nd)
                y = S.voice(f, beat * 3.2, 1.0, 'a' if k % 2 == 0 else 'o', voices=5)
            if t + beat * 3.2 < music_end:
                S.place(mus, y, t, 0.12 * (0.5 + inten(t)), 0.5)
            vb += 3

    # ---- percussion (metre-aware; re-phased at cuts)
    perc = c['perc']
    strong = {0} if meter in (2, 4) else {0, 3}     # 5 = 3+2 paeonic; 2/4 accents alternate bars
    proc = c.get('processional', set())
    seg_name = lambda tt: names[max(i for i, cu in enumerate(cues) if cu <= tt + 1e-6)]
    for b in range(TM.nbeats):
        t = TM.t(b)
        if t > music_end - 1:
            break
        beat_l = TM.t(b + 1) - t
        it = inten(t)
        pos = TM.pos[b]
        if it <= 0.4 or seg_name(t) in c.get('perc_off', ()):
            continue
        kind = 'frame' if 'frame' in perc else ('tympanon' if 'tympanon' in perc else None)
        if kind:
            if pos in strong:
                light = meter == 2 and TM.beat_at(t + 1e-3) % 4 >= 2
                S.place(mus, S.drum(85, 0.8 if not light else 0.4, kind=kind, damp=1.0 if not light else 0.4),
                        t, (0.3 if not light else 0.15) * it, 0.45 if not light else 0.55)
            elif pos == 2 and meter == 4:
                S.place(mus, S.drum(85, 0.4, kind=kind, damp=0.4), t, 0.15 * it, 0.55)
            if pos % 2 == 1 and it > 0.6:
                S.place(mus, S.drum(160, 0.2, kind=kind, damp=0.3), t + beat_l * 0.5, 0.09 * it, 0.6)
        if 'kettle' in perc and pos == 0 and seg_name(t) in proc:
            S.place(mus, S.hp(S.drum(75, 1.4, kind='kettle', damp=0.55), 45), t, 0.18 * it, 0.5)
        if 'clap' in perc:
            if pos % 2 == 1:
                S.place(mus, S.clap(1.0, 'hand'), t, 0.16 * it, 0.62)
            if pos == 0:
                S.place(mus, S.clap(1.0, 'wood'), t, 0.14 * it, 0.4)
        if 'sistrum' in perc and pos == 0 and it > 0.55:
            S.place(mus, S.metal(0.6, 1.0, 'sistrum'), t, 0.11 * it, 0.35)
        if 'krotala' in perc and pos % 2 == 0 and it > 0.5:
            S.place(mus, S.clap(1.0, 'wood'), t + beat_l * 0.5, 0.11 * it, 0.4)
        if 'cymbal' in perc and pos == 0 and TM.beat_at(t + 1e-3) % (2 * meter) < 1 and it > 0.7:
            S.place(mus, S.metal(1.2, 1.0, 'cymbal', 2600), t, 0.05 * it, 0.55)

    # cue accents on cuts, per film character
    cue = c.get('cue', 'soft')
    for k, cu in enumerate(cues[1:], 1):
        if cu >= coda_t - 1e-6:
            continue
        if cue == 'none':
            continue
        if cue == 'kettle':
            if names[k] in proc:
                S.place(mus, S.hp(S.drum(70, 1.6, kind='kettle', damp=0.55), 45), cu, 0.12, 0.5)
        elif cue == 'sistrum':
            S.place(mus, S.metal(1.2, 1.0, 'sistrum'), cu - 0.25, 0.09, 0.5)
        elif cue == 'cymbal' and k % 2 == 0:
            S.place(mus, S.metal(1.4, 1.0, 'cymbal', 2600), cu, 0.07, 0.5)
        elif cue == 'krotala':
            S.place(mus, S.clap(1.0, 'wood'), cu, 0.1, 0.5)
        else:
            S.place(mus, S.drum(70, 1.0, kind='tympanon', damp=0.6), cu, 0.1, 0.5)
    # optional swell into one cut (lilissu roll + cymbal)
    if c.get('swell_into') in start_of:
        cu = start_of[c['swell_into']]
        for j in range(14):
            S.place(mus, S.hp(S.drum(90, 0.5, kind='kettle', damp=0.5), 60), cu - 1.6 + j * 0.115,
                    min(0.15, 0.05 + 0.008 * j), 0.5)
        S.place(mus, S.metal(2.4, 1.0, 'cymbal', 2600), cu, 0.1, 0.5)

    # final cadence (root + true fifth + octave) or, for a coda, a bare lament
    if coda_t < dur:
        # r6: the lament sits in the speaker range (reed at the root, the sub-octave only as support) and a
        # descending kithara figure (scale degrees 4-3-2-1) closes on the final
        S.place(mus, S.reed(root, dur - coda_t, 1.0, vib=0.0, vib_depth=0.0, attack=0.8), coda_t + 0.2, 0.10, 0.5)
        S.place(mus, S.reed(root / 2, dur - coda_t, 1.0, vib=0.0, vib_depth=0.0, attack=0.8), coda_t + 0.2, 0.06, 0.5)
        for k, (deg, dt) in enumerate(((3, 1.2), (2, 2.4), (1, 3.6), (0, 5.5))):
            S.place(mus, S.pluck(freq(root, mode, nd + deg), 4.5 if k == 3 else 2.5, 0.35, 0.998, body),
                    coda_t + dt, 0.26 if k == 3 else 0.2, 0.4)
    else:
        end_t = dur - 6.0
        for k, deg in enumerate([nd, nd + f5, 2 * nd]):
            S.place(mus, S.pluck(freq(root, mode, deg), 5.0, 0.4, 0.998, body), end_t + k * 0.12, 0.3, 0.3 + 0.2 * k)

    # ---- ambience: unit beds x per-shot envelopes; interiors muffle exterior beds
    A_ = c['amb']
    default = A_.get('*', {})
    kinds = sorted(set(default) | {k for nm, d in A_.items() if nm != '*' for k in d})
    interior = c.get('interior', set())
    room_beds = INTERIOR_BEDS | set(c.get('room_beds', ()))
    ext = np.zeros((n, 2)); inn = np.zeros((n, 2))
    for kind in kinds:
        raw = [A_.get(nm, {}).get(kind, default.get(kind, 0.0)) for nm in names]
        # a value may be a list of (seconds into the shot, level) keys: the level then moves within
        # the shot (e.g. a fire that catches); the cut crossfade uses the first / last key
        vals = [v[0][1] if isinstance(v, (list, tuple)) else v for v in raw]
        peak = max(max(k[1] for k in v) if isinstance(v, (list, tuple)) else v for v in raw)
        if peak <= 0:
            continue
        env = shot_env(shots, vals, n)
        tt_ = np.arange(n) / S.SR
        for sh, v in zip(shots, raw):
            if isinstance(v, (list, tuple)):
                m = (tt_ >= sh['start']) & (tt_ < sh['start'] + sh['dur'])
                env[m] = np.interp(tt_[m] - sh['start'], [k[0] for k in v], [k[1] for k in v])
        t0k = next((sh['start'] for sh, v in zip(shots, raw) if (max(k[1] for k in v) if isinstance(v, (list, tuple)) else v) > 0), 0.0)
        bed = np.nan_to_num(make_bed(kind, dur, t0k)) * env[:, None]
        (inn if kind in room_beds else ext).__iadd__(bed)
    if c.get('whoomp') and c['whoomp'][0] in start_of:      # a fire catching: low soft 'whoomp'
        t0 = start_of[c['whoomp'][0]] + c['whoomp'][1]
        m = int(1.4 * S.SR); tt = np.arange(m) / S.SR
        env = np.minimum(tt / 0.07, 1) * np.exp(-tt / 0.45)
        body = S.lp(np.random.default_rng(7).normal(0, 1, m), 260) * 3.0
        sweep = np.sin(2 * np.pi * np.cumsum(95 * np.exp(-tt / 0.5) + 42) / S.SR)
        w = S.hp((body + 0.8 * sweep) * env, 30)
        w = c['whoomp'][2] * w / (np.max(np.abs(w)) + 1e-9)
        i0 = int(t0 * S.SR); i1 = min(n, i0 + m)
        ext[i0:i1] += w[:i1 - i0, None]
    if coda_t < dur:
        ra, rl = c.get('coda_rumble', (0.35, 3.5))
        if ra > 0:
            ext += S.rumble(dur, ra, coda_t - 0.2, rl)
    ienv = shot_env(shots, [1.0 if nm in interior else 0.0 for nm in names], n, xfade=0.8, lead=0.3)
    # an interior shot whose camera walks out into daylight: open the room up from a given fraction
    tt = np.arange(n) / S.SR
    for sh in shots:
        f = c.get('interior_until', {}).get(sh['name'])
        if f is not None:
            t0 = sh['start'] + f * sh['dur']; t1 = sh['start'] + sh['dur']
            m = (tt >= t0 - 0.6) & (tt < t1)
            ienv[m] *= np.clip((t0 + 0.6 - tt[m]) / 1.2, 0, 1)
    if interior:
        muff = S.lp(ext.T, 400).T * 0.13
        ext = ext * (1 - ienv)[:, None] + muff * ienv[:, None]
        room = S.reverb_ir(2.6, 0.02, 3500, seed_=11)
        inn = inn * (1 - ienv)[:, None] + S.apply_reverb(inn, room, 0.35) * ienv[:, None]
    amb = S.apply_reverb(ext, S.reverb_ir(0.8, 0.01, 6000, seed_=9), 0.12) + inn

    # ---- per-shot music trim (dB), before the reverb so tails follow it
    if c.get('mus_trim'):
        tr = shot_env(shots, [10 ** (c['mus_trim'].get(nm, 0.0) / 20) for nm in names], n, xfade=1.5, lead=0.3)
        mus = mus * tr[:, None]

    # ---- space, balance, master
    sec, wet = c['reverb']
    if interior and c.get('reverb_in'):
        si, wi = c['reverb_in']
        mus = (S.apply_reverb(mus, S.reverb_ir(sec, 0.025, 5000), wet) * (1 - ienv)[:, None]
               + S.apply_reverb(mus, S.reverb_ir(si, 0.025, 5000), wi) * ienv[:, None])
    else:
        mus = S.apply_reverb(mus, S.reverb_ir(sec, 0.025, 5000), wet)
    t = np.arange(n) / S.SR
    fade_in = np.clip(t / 2.5, 0, 1)
    fade_out = np.clip((dur - t) / 3.5, 0, 1)
    mus = S.hp(mus.T, 75).T
    mus = mus - 0.29 * S.bp(mus.T, 180, 350).T           # ~ -3 dB around 250 Hz (mud)
    mus = mus + c.get('air', 0.6) * S.hp(mus.T, 2200).T  # presence / air (plucks, reed edge); more in the Greek films
    mix = (mus * 0.85 + amb * 0.7) * (fade_in * fade_out)[:, None]
    mix = S.master(mix, -18.5)
    if not np.isfinite(mix).all() or np.sqrt(np.mean(mix ** 2)) < 10 ** (-40 / 20):
        raise RuntimeError('score %s: non-finite or near-silent master' % wid)
    S.write_wav(out_path, mix)
    return out_path


if __name__ == '__main__':
    wid, out = sys.argv[1], sys.argv[2]
    shots = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
    compose(wid, out, shots)
    print('wrote', out)
