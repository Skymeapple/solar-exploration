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
                    'haulers': dict(wind=0.12, chisel=0.06, chant=0.16, crowd=0.05),
                    'orbit': dict(wind=0.16, chisel=0.12, crowd=0.04),
                    'slope': dict(wind=0.24, kites=0.25),
                    'silhouette': dict(wind=0.2, hooves=0.03, steps=0.03)}),
    '02': dict(title='Hanging Gardens', root=146.8, mode='babylonian_b', bpm=60, seed=202, hero=22, meter=4,
               drone=('reed', 0.13), melody=['reed', 'flute'], strings='harp', perc=['frame', 'cymbal'],
               cue='cymbal', voice='male', reverb=(1.4, 0.16),
               interior={'gallery'},
               amb={'*': dict(wind=0.07, doves=0.1),
                    'plain': dict(wind=0.1, doves=0.0, birds=0.04),
                    'quay': dict(water=0.16, creak=0.1, frogs=0.04, crowd=0.03),
                    'reveal': dict(water=0.12, cascade=0.1, doves=0.12),
                    'gallery': dict(creak=0.16, steps=0.05, cascade=0.06),
                    'terrace': dict(cascade=0.08, doves=0.14, bees=0.05),
                    'rack': dict(bees=0.06, doves=0.08),
                    'dusk': dict(frogs=0.06, cascade=0.05, wind=0.08, doves=0.0)}),
    '03': dict(title='Statue of Zeus', root=164.8, mode='dorian', bpm=58, seed=303, hero=36, meter=5,
               drone=('reed', 0.14), melody=['reed', 'kithara'], strings='kithara', perc=['krotala'],
               cue='soft', voice='male', reverb=(3.0, 0.22),
               interior={'threshold', 'pool', 'reveal', 'detail', 'closing'},
               amb={'*': dict(cicadas=0.14, wind=0.05, birds=0.06, crowd=0.05),
                    'east_front': dict(crowd=0.08, fire=0.05),
                    'threshold': dict(steps=0.06, lamps=0.03),
                    'pool': dict(steps=0.04, lamps=0.04),
                    'reveal': dict(steps=0.03, lamps=0.03),
                    'detail': dict(lamps=0.03),
                    'closing': dict(steps=0.05, lamps=0.04, crowd=0.02)}),
    '04': dict(title='Temple of Artemis', root=174.6, mode='lydian', bpm=68, seed=404, hero=24, meter=4,
               drone=('reed', 0.13), melody=['reed', 'lyre'], strings='lyre', perc=['tympanon', 'krotala', 'cymbal'],
               cue='cymbal', voice='female', reverb=(1.8, 0.2),
               interior={'sekos'},
               amb={'*': dict(wind=0.08, birds=0.1, frogs=0.06, bees=0.06, cicadas=0.08),
                    'lagoon': dict(water=0.06, frogs=0.08),
                    'reeds': dict(frogs=0.1, water=0.06),
                    'altar': dict(fire=0.12, crowd=0.08, steps=0.04),
                    'drums': dict(crowd=0.05),
                    'forest': dict(wind=0.05),
                    'sekos': dict(fire=0.06, steps=0.04),
                    'dusk': dict(frogs=0.1, cicadas=0.05, bees=0.0)}),
    '05': dict(title='Mausoleum', root=164.8, mode='mixolydian', bpm=56, seed=505, hero=46, meter=4,
               drone=('reed', 0.14), melody=['reed', 'kithara'], strings='kithara', perc=['tympanon'],
               cue='soft', voice='female', reverb=(2.0, 0.22),
               amb={'*': dict(wind=0.08, cicadas=0.1, gulls=0.06),
                    'harbour': dict(water=0.12, gulls=0.12),
                    'crane': dict(water=0.06, crowd=0.04),
                    'propylon': dict(crowd=0.06, chisel=0.04),
                    'frieze': dict(chisel=0.03),
                    'orbit': dict(wind=0.12),
                    'quadriga': dict(wind=0.25, cicadas=0.0, gulls=0.03),
                    'sunset': dict(water=0.05, wind=0.1, cicadas=0.04)}),
    '06': dict(title='Colossus of Rhodes', root=164.8, mode='dorian', bpm=72, seed=606, hero=44, meter=5,
               drone=('reed', 0.14), melody=['reed', 'kithara'], strings='kithara', perc=['tympanon', 'cymbal'],
               cue='cymbal', voice='male', reverb=(1.6, 0.18), salpinx_calls=True, coda='coda',
               amb={'*': dict(wind=0.1, gulls=0.1),
                    'predawn': dict(water=0.1, oars=0.1, keleustes=0.1, gulls=0.04),
                    'sunrise': dict(water=0.06, gulls=0.06),
                    'harbour': dict(water=0.1, oars=0.05, crowd=0.04, gulls=0.16),
                    'scale': dict(crowd=0.08),
                    'crown': dict(wind=0.2, gulls=0.06),
                    'reveal': dict(wind=0.14, crowd=0.03),
                    'coda': dict(wind=0.12, gulls=0.02)}),
    '07': dict(title='Lighthouse of Alexandria', root=146.8, mode='phrygian', bpm=60, seed=707, hero=40, meter=4,
               drone=('reed', 0.13), drone_late=('organ', 0.12, 'ignite'), melody=['reed', 'hydraulis'],
               strings='harp', perc=['sistrum', 'tympanon'], cue='soft', voice=None, reverb=(2.2, 0.22),
               hydraulis_from='ignite',
               amb={'*': dict(wind=0.14, surf=0.18, gulls=0.12),
                    'open_sea': dict(surf=0.22, gulls=0.14),
                    'aerial': dict(surf=0.14),
                    'tiers': dict(wind=0.2, gulls=0.1),
                    'ramp': dict(hooves=0.12, crowd=0.04, wind=0.12, steps=0.04),
                    'ignite': dict(fire=0.25, wind=0.14, gulls=0.0),
                    'beacon': dict(fire=0.08, surf=0.2, gulls=0.0),
                    'night_rise': dict(fire=0.05, crowd=0.03, gulls=0.0, surf=0.14)}),
    '08': dict(title='Walls of Babylon', root=146.8, mode='babylonian', bpm=72, seed=808, hero=27, meter=4,
               drone=('reed', 0.14), melody=['reed', 'lyre'], strings='lyre', perc=['kettle', 'frame', 'cymbal'],
               cue='kettle', voice='male', reverb=(1.8, 0.2),
               processional={'lions', 'gate_reveal', 'through_arch', 'closing_crane'},
               amb={'*': dict(wind=0.08),
                    'aerial': dict(wind=0.1, birds=0.04),
                    'military_road': dict(crowd=0.06, hooves=0.05, steps=0.06),
                    'lions': dict(crowd=0.15, hooves=0.08),
                    'gate_reveal': dict(crowd=0.15, hooves=0.06),
                    'glaze_macro': dict(wind=0.05),
                    'through_arch': dict(crowd=0.1, steps=0.05),
                    'closing_crane': dict(crowd=0.1, wind=0.08, water=0.03)}),
}

# beds that belong to the room (not muffled on interior shots)
INTERIOR_BEDS = {'steps', 'lamps', 'creak'}


def intensity_curve(hero, dur=60.0):
    """0..1 dynamic envelope: gentle start, swell to the hero moment, resolve."""
    t = np.linspace(0, dur, 601)
    base = 0.25 + 0.5 * np.clip((t - 4) / max(8.0, hero - 4), 0, 1) ** 1.3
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


def make_bed(kind, dur):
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
    if kind == 'chisel':
        return S.chisel(dur, 1.0)
    if kind == 'bees':
        return S.stereo(S.bees(dur, 1.0), 0.6)
    if kind == 'frogs':
        return S.frogs(dur, 1.0)
    if kind == 'oars':
        return S.oars(dur, 1.0)
    if kind == 'keleustes':
        return S.keleustes(dur, 1.0, period=2.4 * 2)
    if kind == 'creak':
        return S.creak(dur, 1.0, period=2.5)
    if kind == 'fire':
        return S.fire(dur, 1.0)
    if kind == 'lamps':
        f = S.fire(dur, 1.0)
        return S.hp(f.T, 900).T * 0.6
    if kind == 'hooves':
        return S.hooves(dur, 1.0)
    if kind == 'steps':
        return S.steps(dur, 1.0)
    if kind == 'cascade':
        return S.cascade(dur, 1.0)
    if kind == 'chant':
        return S.haul_chant(dur, 1.0)
    raise KeyError(kind)


def beat_grid(cues, start, end, step):
    """Beat times re-phased at every cut from `start` on."""
    out = []
    bounds = [c for c in cues if c > start] + [end]
    seg0 = start
    for b in bounds:
        t = seg0
        while t < min(b, end) - 1e-6:
            out.append(t)
            t += step
        seg0 = b
        if b >= end:
            break
    return out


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
    tI, I = intensity_curve(hero, dur)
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

    def drone_note(kind, tt, d):
        if kind == 'reed':
            y = S.reed(root, d, 1.0, vib=0.0, vib_depth=0.0, attack=1.2, formants=((600, 4), (1300, 5), (2600, 7)))
            y5 = S.reed(root * PY['P5'], d, 1.0, vib=0.0, vib_depth=0.0, attack=1.5, formants=((600, 4), (1300, 5), (2600, 7)))
            return 0.7 * y + 0.4 * y5
        return S.organ(root, d) + 0.5 * S.organ(root * PY['P5'], d)

    seg = 8.0
    tt = 0.5
    while tt < dur - 1:
        d = min(seg + 1.0, dur - tt)
        use_late = late and tt + d / 2 >= late_t
        kind, dgain = (late[0], late[1]) if use_late else c['drone']
        g = dgain * (0.55 + 0.6 * inten(tt + d / 2))
        y = drone_note(kind, tt, d)
        fade = np.ones(len(y)); m = int(1.0 * S.SR)
        fade[:m] = np.linspace(0, 1, m); fade[-m:] = np.linspace(1, 0, m)
        S.place(mus, S.hp(S.lp(y * fade, 3000), 140), tt, g * 0.8, 0.5)
        tt += seg

    # ---- strings: free-rhythm prelude, then pulsed ostinato under the melody (re-phased at cuts)
    skind = c['strings']
    body = (skind,)
    t = 1.2
    while t < entry:
        deg = int(rng.choice([0, 2, f5, nd, f5, 2, nd + 2]))
        S.place(mus, S.pluck(freq(root, mode, deg), 3.0, bright=0.45, decay=0.997, body=body), t, 0.32, rng.uniform(0.3, 0.7))
        t += rng.choice([0.45, 0.6, 0.9, 1.3]) * (1.6 - inten(t))
    pattern = [0, f5, nd, f5, 2, f5, nd, f5]
    for i, t in enumerate(beat_grid(cues, entry, music_end, beat / 2)):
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
    t = entry
    p = 0
    while t < music_end - 3 and p < 40:
        degs, rhy = phrases[p % len(phrases)]
        shift = 0 if p % 4 < 2 else int(rng.choice([0, 1, -1]))
        inst = lead if p % 3 != 2 else second
        if inst == 'hydraulis' and t < hyd_t:
            inst = lead
        for d_, r_ in zip(degs, rhy):
            L = r_ * beat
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
            t += L
        t += beat * float(rng.choice([1, 2, 2, 3]))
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
        t = max(entry, hero - 7.0)
        for k in range(6):
            deg = [0, 2, 3, 2, 1, 0][k]
            if vk == 'female':
                f = freq(root, mode, deg + nd)          # an octave above the male register
                y = S.voice(f, beat * 3.2, 1.0, 'a' if k % 2 == 0 else 'o', voices=4, formant_shift=1.17)
            else:
                f = freq(root / 2, mode, deg + nd)
                y = S.voice(f, beat * 3.2, 1.0, 'a' if k % 2 == 0 else 'o', voices=5)
            if t + beat * 3.2 < music_end:
                S.place(mus, y, t, 0.12 * (0.5 + inten(t)), 0.5)
            t += beat * 3

    # ---- percussion (metre-aware; re-phased at cuts)
    perc = c['perc']
    meter = c.get('meter', 4)
    strong = {0} if meter == 4 else {0, 3}          # 5 = 3+2 paeonic
    proc = c.get('processional', set())
    seg_name = lambda tt: names[max(i for i, cu in enumerate(cues) if cu <= tt + 1e-6)]
    for b, t in enumerate(beat_grid(cues, entry, music_end - 1, beat)):
        it = inten(t)
        pos = b % meter
        if it <= 0.4:
            continue
        kind = 'frame' if 'frame' in perc else ('tympanon' if 'tympanon' in perc else None)
        if kind:
            if pos in strong:
                S.place(mus, S.drum(85, 0.8, kind=kind), t, 0.3 * it, 0.45)
            elif pos == 2 and meter == 4:
                S.place(mus, S.drum(85, 0.4, kind=kind, damp=0.4), t, 0.15 * it, 0.55)
            if pos % 2 == 1 and it > 0.6:
                S.place(mus, S.drum(160, 0.2, kind=kind, damp=0.3), t + beat * 0.5, 0.09 * it, 0.6)
        if 'kettle' in perc and b % 8 == 0 and seg_name(t) in proc:
            S.place(mus, S.drum(55, 2.2, kind='kettle'), t, 0.3 * it, 0.5)
        if 'clap' in perc:
            if pos % 2 == 1:
                S.place(mus, S.clap(1.0, 'hand'), t, 0.16 * it, 0.62)
            if pos == 0:
                S.place(mus, S.clap(1.0, 'wood'), t, 0.14 * it, 0.4)
        if 'sistrum' in perc and pos == 0 and it > 0.55:
            S.place(mus, S.metal(0.6, 1.0, 'sistrum'), t, 0.11 * it, 0.35)
        if 'krotala' in perc and pos % 2 == 0 and it > 0.5:
            S.place(mus, S.clap(1.0, 'wood'), t + beat * 0.5, 0.11 * it, 0.4)
        if 'cymbal' in perc and b % (2 * meter) == 0 and it > 0.7:
            S.place(mus, S.metal(1.2, 1.0, 'cymbal', 2600), t, 0.05 * it, 0.55)

    # cue accents on cuts, per film character
    cue = c.get('cue', 'soft')
    for k, cu in enumerate(cues[1:], 1):
        if cu >= coda_t - 1e-6:
            continue
        if cue == 'kettle':
            S.place(mus, S.drum(50, 2.5, kind='kettle'), cu, 0.15, 0.5)
        elif cue == 'sistrum':
            S.place(mus, S.metal(1.2, 1.0, 'sistrum'), cu - 0.25, 0.09, 0.5)
        elif cue == 'cymbal' and k % 2 == 0:
            S.place(mus, S.metal(1.4, 1.0, 'cymbal', 2600), cu, 0.07, 0.5)
        else:
            S.place(mus, S.drum(70, 1.0, kind='tympanon', damp=0.6), cu, 0.1, 0.5)

    # final cadence (root + true fifth + octave) or, for a coda, a bare lament
    if coda_t < dur:
        S.place(mus, S.reed(root / 2, dur - coda_t, 1.0, vib=0.0, vib_depth=0.0, attack=0.8), coda_t + 0.2, 0.16, 0.5)
        S.place(mus, S.pluck(freq(root, mode, nd), 4.5, 0.35, 0.998, body), coda_t + 1.2, 0.26, 0.4)
    else:
        end_t = dur - 6.0
        for k, deg in enumerate([nd, nd + f5, 2 * nd]):
            S.place(mus, S.pluck(freq(root, mode, deg), 5.0, 0.4, 0.998, body), end_t + k * 0.12, 0.3, 0.3 + 0.2 * k)

    # ---- ambience: unit beds x per-shot envelopes; interiors muffle exterior beds
    A_ = c['amb']
    default = A_.get('*', {})
    kinds = sorted(set(default) | {k for nm, d in A_.items() if nm != '*' for k in d})
    interior = c.get('interior', set())
    ext = np.zeros((n, 2)); inn = np.zeros((n, 2))
    for kind in kinds:
        vals = [A_.get(nm, {}).get(kind, default.get(kind, 0.0)) for nm in names]
        if max(vals) <= 0:
            continue
        bed = make_bed(kind, dur) * shot_env(shots, vals, n)[:, None]
        (inn if kind in INTERIOR_BEDS else ext).__iadd__(bed)
    if coda_t < dur:
        ext += S.rumble(dur, 0.35, coda_t - 0.2, 3.5)
    ienv = shot_env(shots, [1.0 if nm in interior else 0.0 for nm in names], n, xfade=0.8, lead=0.0)
    if interior:
        muff = S.lp(ext.T, 400).T * 0.13
        ext = ext * (1 - ienv)[:, None] + muff * ienv[:, None]
        room = S.reverb_ir(2.6, 0.02, 3500, seed_=11)
        inn = S.apply_reverb(inn, room, 0.35)
    amb = S.apply_reverb(ext, S.reverb_ir(0.8, 0.01, 6000, seed_=9), 0.12) + inn

    # ---- space, balance, master
    sec, wet = c['reverb']
    mus = S.apply_reverb(mus, S.reverb_ir(sec, 0.025, 5000), wet)
    t = np.arange(n) / S.SR
    fade_in = np.clip(t / 2.5, 0, 1)
    fade_out = np.clip((dur - t) / 3.5, 0, 1)
    mus = S.hp(mus.T, 75).T
    mus = mus - 0.29 * S.bp(mus.T, 180, 350).T           # ~ -3 dB around 250 Hz (mud)
    mus = mus + 0.6 * S.hp(mus.T, 2200).T                # presence / air (plucks, reed edge)
    mix = (mus * 0.85 + amb * 0.7) * (fade_in * fade_out)[:, None]
    mix = S.master(mix, -18.5)
    S.write_wav(out_path, mix)
    return out_path


if __name__ == '__main__':
    wid, out = sys.argv[1], sys.argv[2]
    shots = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
    compose(wid, out, shots)
    print('wrote', out)
