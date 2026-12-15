"""Compose and mix a 60 s score + ambience for each wonder, synced to its shot cuts.

usage: python score.py <wonder_id> <out.wav> [shots.json]

Tunings are Pythagorean (chains of pure 3:2 fifths), the tuning procedure documented for
Mesopotamia (UET VII 126 / CBS 10996) and for Greek theory. Mode choices per culture follow the
research briefs; ancient melodies themselves are lost (apart from fragments such as the Delphic hymns
and the Hurrian hymn h.6), so melodies here are newly composed in period modes and textures:
heterophonic (melody doubled/ornamented by strings over a drone), not harmonic.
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
    # Mesopotamian heptatonic (one rotation of the fifth-tuned diatonic; choice of rotation conjectural)
    'babylonian': ['P1', 'M2', 'm3', 'P4', 'P5', 'M6', 'm7'],
    # Egyptian: anhemitonic pentatonic (tuning unknown; conjectural)
    'pentatonic': ['P1', 'M2', 'P4', 'P5', 'M6'],
}


def freq(root, mode, degree):
    steps = MODES[mode]
    n = len(steps)
    octv, k = divmod(degree, n)
    return root * PY[steps[k]] * (2 ** octv)


CFG = {
    '01': dict(title='Great Pyramid', root=146.8, mode='pentatonic', bpm=66, seed=101,
               drone=('reed', 0.22), melody=['flute', 'reed'], strings='harp', perc=['clap', 'sistrum', 'frame'],
               voice=True, reverb=(1.6, 0.18),
               amb=dict(wind=0.18, water=0.10, kites=0.25, chisel=0.08, crowd=0.04, birds=0.06, frogs=0.0)),
    '02': dict(title='Hanging Gardens', root=146.8, mode='babylonian', bpm=60, seed=202,
               drone=('reed', 0.18), melody=['reed', 'flute'], strings='lyre', perc=['frame', 'cymbal'],
               voice=True, reverb=(1.4, 0.16),
               amb=dict(wind=0.08, water=0.16, birds=0.16, bees=0.05, frogs=0.04, crowd=0.0, windlass=0.06)),
    '03': dict(title='Statue of Zeus', root=164.8, mode='dorian', bpm=58, seed=303,
               drone=('voice', 0.2), melody=['reed', 'kithara'], strings='kithara', perc=['tympanon'],
               voice=True, reverb=(3.6, 0.36),
               amb=dict(wind=0.05, cicadas=0.14, birds=0.06, crowd=0.06, water=0.0)),
    '04': dict(title='Temple of Artemis', root=174.6, mode='lydian', bpm=68, seed=404,
               drone=('reed', 0.18), melody=['reed', 'lyre'], strings='lyre', perc=['tympanon', 'krotala'],
               voice=True, reverb=(1.8, 0.2),
               amb=dict(wind=0.08, bees=0.06, frogs=0.06, birds=0.1, crowd=0.07, water=0.05)),
    '05': dict(title='Mausoleum', root=164.8, mode='mixolydian', bpm=56, seed=505,
               drone=('reed', 0.2), melody=['reed', 'kithara'], strings='kithara', perc=['tympanon'],
               voice=True, reverb=(2.0, 0.22),
               amb=dict(wind=0.08, surf=0.12, gulls=0.12, cicadas=0.1, crowd=0.03)),
    '06': dict(title='Colossus of Rhodes', root=164.8, mode='dorian', bpm=72, seed=606,
               drone=('reed', 0.2), melody=['salpinx', 'reed'], strings='kithara', perc=['tympanon', 'cymbal'],
               voice=True, reverb=(1.6, 0.18),
               amb=dict(wind=0.12, surf=0.18, gulls=0.18, oars=0.08, crowd=0.04)),
    '07': dict(title='Lighthouse of Alexandria', root=146.8, mode='phrygian', bpm=60, seed=707,
               drone=('organ', 0.16), melody=['reed', 'hydraulis'], strings='harp', perc=['sistrum', 'tympanon'],
               voice=False, reverb=(2.2, 0.22),
               amb=dict(wind=0.16, surf=0.24, gulls=0.14, fire=0.0, crowd=0.02)),
    '08': dict(title='Walls of Babylon', root=146.8, mode='babylonian', bpm=72, seed=808,
               drone=('reed', 0.2), melody=['reed', 'lyre'], strings='lyre', perc=['kettle', 'frame', 'cymbal'],
               voice=True, reverb=(1.8, 0.2),
               amb=dict(wind=0.08, crowd=0.12, birds=0.06, water=0.03)),
}


def intensity_curve(cues, dur=60.0):
    """0..1 dynamic envelope: gentle start, swell to the hero shot (~60-75% of film), resolve."""
    t = np.linspace(0, dur, 601)
    base = 0.25 + 0.55 * np.clip((t - 4) / 30, 0, 1) ** 1.3
    hero = 0.25 * np.exp(-((t - dur * 0.72) / 8.0) ** 2)
    tail = np.clip((dur - t) / 9.0, 0, 1)
    return t, np.clip((base + hero) * (0.35 + 0.65 * tail), 0, 1)


def compose(wid, out_path, shots=None, dur=60.0):
    c = CFG[wid]
    S.seed(c['seed'])
    rng = np.random.default_rng(c['seed'])
    n = int(dur * S.SR)
    mus = np.zeros((n, 2))
    amb = np.zeros((n, 2))
    cues = [s['start'] for s in shots] if shots else [0, 10, 20, 30, 40, 50]
    tI, I = intensity_curve(cues, dur)
    inten = lambda tt: float(np.interp(tt, tI, I))
    beat = 60.0 / c['bpm']
    root, mode = c['root'], c['mode']
    nd = len(MODES[mode])

    # ---- drone (root + fifth), long notes with swells
    dkind, dgain = c['drone']
    seg = 8.0
    tt = 0.5
    while tt < dur - 1:
        d = min(seg + 1.0, dur - tt)
        g = dgain * (0.55 + 0.6 * inten(tt + d / 2))
        if dkind == 'reed':
            y = S.reed(root, d, 1.0, vib=0.0, vib_depth=0.0, attack=1.2, formants=((600, 4), (1300, 5), (2600, 7)))
            y5 = S.reed(root * 3 / 2, d, 1.0, vib=0.0, vib_depth=0.0, attack=1.5, formants=((600, 4), (1300, 5), (2600, 7)))
            y = 0.7 * y + 0.4 * y5
        elif dkind == 'voice':
            y = S.voice(root / 2, d, 1.0, 'o', voices=4) + 0.5 * S.voice(root * 3 / 4, d, 1.0, 'a', voices=3)
        else:
            y = S.organ(root / 2, d) + 0.5 * S.organ(root * 3 / 4, d)
        fade = np.ones(len(y)); m = int(1.0 * S.SR)
        fade[:m] = np.linspace(0, 1, m); fade[-m:] = np.linspace(1, 0, m)
        S.place(mus, S.hp(S.lp(y * fade, 3000), 90), tt, g * 0.8, 0.5)
        tt += seg

    # ---- strings: free-rhythm prelude (0-10 s), then pulsed ostinato under the melody
    skind = c['strings']
    body = {'harp': ('harp',), 'lyre': ('lyre',), 'kithara': ('kithara',)}[skind]
    t = 1.2
    while t < 10.0:
        deg = int(rng.choice([0, 2, 4, nd, 4, 2, nd + 2]))
        f = freq(root, mode, deg)
        S.place(mus, S.pluck(f, 3.0, bright=0.45, decay=0.997, body=body), t, 0.32, rng.uniform(0.3, 0.7))
        t += rng.choice([0.45, 0.6, 0.9, 1.3]) * (1.6 - inten(t))
    pattern = [0, 4, nd, 4, 2, 4, nd, 4]
    t = 10.0
    i = 0
    while t < dur - 3.0:
        g = 0.22 * (0.5 + inten(t))
        f = freq(root, mode, pattern[i % len(pattern)] + (0 if (i // 16) % 2 == 0 else 1))
        S.place(mus, S.pluck(f, 1.6, bright=0.5, decay=0.995, body=body), t + rng.normal(0, 0.008), g, 0.35 + 0.3 * ((i % 2)))
        t += beat / 2
        i += 1

    # ---- melody: motif-based phrases in the mode (heterophony: lead + plucked doubling)
    lead = c['melody'][0]
    second = c['melody'][1] if len(c['melody']) > 1 else lead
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
    t = max(10.0, cues[1] if len(cues) > 1 else 10.0)
    p = 0
    while t < dur - 6 and p < 40:
        degs, rhy = phrases[p % len(phrases)]
        shift = 0 if p % 4 < 2 else int(rng.choice([0, 1, -1]))
        inst = lead if p % 3 != 2 else second
        for d_, r_ in zip(degs, rhy):
            L = r_ * beat
            if t + L > dur - 4:
                break
            f = freq(root, mode, d_ + shift)
            g = 0.30 * (0.45 + 0.75 * inten(t))
            if inst == 'reed':      # aulos / reed pipe (double pipe with drone for aulos)
                y = S.reed(f, L * 1.02, 1.0, double=(wid != '01'), drone_f=root, pitch_bend=-0.01)
            elif inst == 'flute':
                y = S.flute(f * 2, L * 1.05)
            elif inst == 'salpinx':
                y = S.brass(f / 2 if f > 400 else f, L)
                g *= 0.8
            elif inst == 'hydraulis':
                y = S.organ(f, L) + 0.5 * S.organ(f * 1.5, L)
                g *= 0.8
            elif inst in ('kithara', 'lyre', 'harp'):
                y = S.pluck(f, max(L, 1.2), bright=0.6, decay=0.996, body=(inst if inst != 'harp' else 'harp',))
            else:
                y = S.reed(f, L)
            S.place(mus, y, t, g, 0.48)
            # heterophonic doubling on the strings (slightly early/ornamented)
            if inst not in ('kithara', 'lyre', 'harp') and rng.random() < 0.6:
                S.place(mus, S.pluck(f, 1.2, 0.55, 0.995, body), t - 0.02, g * 0.45, 0.62)
            t += L
        t += beat * float(rng.choice([1, 2, 2, 3]))
        p += 1

    # ---- voices (unison chant, low) at the hero section
    if c['voice']:
        t = dur * 0.55
        for k in range(6):
            deg = [0, 2, 3, 2, 1, 0][k]
            f = freq(root / 2, mode, deg + nd)
            S.place(mus, S.voice(f, beat * 3.2, 1.0, 'a' if k % 2 == 0 else 'o', voices=5), t, 0.12 * (0.5 + inten(t)), 0.5)
            t += beat * 3

    # ---- percussion
    perc = c['perc']
    t = 10.0
    b = 0
    while t < dur - 4:
        it = inten(t)
        if it > 0.4:
            if 'frame' in perc or 'tympanon' in perc:
                kind = 'frame' if 'frame' in perc else 'tympanon'
                if b % 4 == 0:
                    S.place(mus, S.drum(85, 0.8, kind=kind), t, 0.32 * it, 0.45)
                elif b % 4 == 2:
                    S.place(mus, S.drum(85, 0.4, kind=kind, damp=0.4), t, 0.16 * it, 0.55)
                if b % 2 == 1 and it > 0.6:
                    S.place(mus, S.drum(160, 0.2, kind=kind, damp=0.3), t + beat * 0.5, 0.1 * it, 0.6)
            if 'kettle' in perc and b % 8 == 0:
                S.place(mus, S.drum(55, 2.5, kind='kettle'), t, 0.38 * it, 0.5)
            if 'clap' in perc and b % 2 == 1:
                S.place(mus, S.clap(1.0, 'wood'), t, 0.18 * it, 0.6)
            if 'sistrum' in perc and b % 4 == 0 and it > 0.55:
                S.place(mus, S.metal(0.6, 1.0, 'sistrum'), t, 0.12 * it, 0.35)
            if 'krotala' in perc and b % 2 == 0 and it > 0.5:
                S.place(mus, S.clap(1.0, 'wood'), t + beat * 0.5, 0.12 * it, 0.4)
        t += beat
        b += 1
    # cue accents on cuts (a soft drum/cymbal swell on each shot change after the first)
    for k, cu in enumerate(cues[1:], 1):
        if 'kettle' in perc:
            S.place(mus, S.drum(50, 3.0, kind='kettle'), cu, 0.3, 0.5)
        elif 'cymbal' in perc and k % 2 == 0:
            S.place(mus, S.metal(1.4, 1.0, 'cymbal', 2600), cu, 0.08, 0.5)
        else:
            S.place(mus, S.drum(70, 1.2, kind='frame' if 'frame' in perc else 'tympanon'), cu, 0.16, 0.5)
    # final cadence: root + fifth on strings and lead, long ring
    end_t = dur - 6.0
    for k, deg in enumerate([nd, nd + 4, 2 * nd]):
        S.place(mus, S.pluck(freq(root, mode, deg), 5.0, 0.4, 0.998, body), end_t + k * 0.12, 0.3, 0.3 + 0.2 * k)

    # ---- ambience (location sound)
    A_ = c['amb']
    if A_.get('wind'):
        w = S.wind(dur, A_['wind']); amb += np.stack([w, np.roll(w, 2400)], 1)
    if A_.get('water'):
        amb += S.stereo(S.water_lap(dur, A_['water']), 0.45)
    if A_.get('surf'):
        s1 = S.surf(dur, A_['surf']); amb += np.stack([s1, np.roll(s1, 9000)], 1)
    if A_.get('gulls'):
        amb += S.scatter_events(dur, 0.35, lambda: S.gull(), A_['gulls'])
    if A_.get('kites'):
        amb += S.scatter_events(dur, 0.12, lambda: S.kite_cry(), A_['kites'] * 0.6)
    if A_.get('birds'):
        amb += S.scatter_events(dur, 3.0, lambda: S.bird_chirp(), A_['birds'] * 0.5)
    if A_.get('cicadas'):
        cc = S.cicadas(dur, A_['cicadas']); amb += np.stack([cc, np.roll(cc, 5000)], 1)
    if A_.get('crowd'):
        cr = S.crowd(dur, A_['crowd']); amb += np.stack([cr, np.roll(cr, 3000)], 1)
    if A_.get('chisel'):
        amb += S.chisel(dur, A_['chisel'])
    if A_.get('bees'):
        amb += S.stereo(S.bees(dur, A_['bees']), 0.6)
    if A_.get('frogs'):
        amb += S.frogs(dur, A_['frogs'])
    if A_.get('oars'):
        amb += S.oars(dur, A_['oars'])
    if A_.get('windlass'):
        amb += S.scatter_events(dur, 0.5, lambda: S.resonator(S.RNG.normal(0, 1, 9000) * np.exp(-np.arange(9000) / 1500), 600, 6), A_['windlass'])
    if A_.get('fire'):
        amb += S.fire(dur, A_['fire'])

    # ---- space, balance, master
    sec, wet = c['reverb']
    ir = S.reverb_ir(sec, 0.025, 5000)
    mus = S.apply_reverb(mus, ir, wet)
    amb_ir = S.reverb_ir(0.8, 0.01, 6000, seed_=9)
    amb = S.apply_reverb(amb, amb_ir, 0.12)
    t = np.arange(n) / S.SR
    fade_in = np.clip(t / 2.5, 0, 1)
    fade_out = np.clip((dur - t) / 3.5, 0, 1)
    mus = S.hp(mus.T, 75).T
    mus = mus + 0.6 * S.hp(mus.T, 2200).T          # presence / air (plucks, reed edge)
    mix = (mus * 0.85 + amb * 0.7) * (fade_in * fade_out)[:, None]
    mix = S.master(mix, -18.5)
    S.write_wav(out_path, mix)
    return out_path


if __name__ == '__main__':
    wid, out = sys.argv[1], sys.argv[2]
    shots = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
    compose(wid, out, shots)
    print('wrote', out)
