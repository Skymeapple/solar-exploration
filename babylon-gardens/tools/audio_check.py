#!/usr/bin/env python3
"""Measurements for tools/audio.py (pass-2 audio review; pass-4 NF-1 targets and build gates added).
usage: AUDIO_STEMS=/tmp/st python3 tools/audio.py build/score.wav
       python3 tools/audio_check.py build/score.wav /tmp/st [spectrogram.png]
Prints: ffmpeg EBU R128 (integrated, LRA, true peak), per-shot LUFS, grid conformance, shaduf creak / pour
in-band SNR against everything else, pan vs picture side, lyre and harp KS pitch error against Pythagorean
targets, octave-band balance per shot, and renders a spectrogram with ffmpeg."""
import json, os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
wav, stems_dir = sys.argv[1], sys.argv[2]
png = sys.argv[3] if len(sys.argv) > 3 else None
SR = 48000
SHOTS = [('s1', 0, 9), ('s2', 9, 18.5), ('s3', 18.5, 27.5), ('s4', 27.5, 37.5), ('s5a', 37.5, 42), ('s5', 42, 48), ('s6', 48, 60)]


def ebur(path, ss=None, t=None):
    cmd = ['ffmpeg', '-nostats', '-hide_banner']
    if ss is not None:
        cmd += ['-ss', str(ss), '-t', str(t)]
    cmd += ['-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-']
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    summ = err[err.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', summ).group(1))
    return g(r'I'), g(r'LRA'), g(r'Peak')


with wave.open(wav) as w:
    assert w.getframerate() == SR and w.getnchannels() == 2 and w.getsampwidth() == 2
    x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768.0
print(f'file: {x.shape[1] / SR:.3f} s, 48 kHz stereo 16-bit; DC {x.mean(1)}; samples >= 0.999: {(np.abs(x) >= 0.999).sum()}')
I, LRA, TP = ebur(wav)
print(f'ffmpeg ebur128: I {I:.1f} LUFS, LRA {LRA:.1f} LU, true peak {TP:.1f} dBTP')
PS = {n: ebur(wav, a, b - a)[0] for n, a, b in SHOTS + [('s5a+s5', 37.5, 48)]}
print('per shot (ffmpeg integrated):', '  '.join(f'{n} {v:.1f}' for n, v in PS.items()),
      f"| s5a+s5 over the next loudest shot: {PS['s5a+s5'] - max(v for n, v in PS.items() if n not in ('s5a', 's5', 's5a+s5')):+.1f} LU")
# short-term max
err = subprocess.run(['ffmpeg', '-nostats', '-hide_banner', '-i', wav, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [(float(m.group(1)), float(m.group(2))) for m in re.finditer(r't:\s*([\d.]+)\s+TARGET.*?S:\s*(-?[\d.]+)', err)]
ts, ss = np.array(st).T
k = np.argmax(ss)
print(f'short-term (3 s) max {ss[k]:.1f} LUFS at t={ts[k]:.1f} s (window ending); per shot max S:',
      '  '.join(f'{n} {ss[(ts > a + 1.5) & (ts <= b + 0.5)].max():.1f}' for n, a, b in SHOTS))

S = np.load(os.path.join(stems_dir, 'stems.npz'))
E = json.load(open(os.path.join(stems_dir, 'events.json')))
mus, amb, sfx = S['music'].astype(float), S['ambience'].astype(float), S['sfx'].astype(float)


def bandf(lo, hi):
    return butter(4, [lo, hi], 'band', fs=SR, output='sos')


def snr(stem, rest, sos, t0, t1):
    i, j = int(t0 * SR), int(t1 * SR)
    a = sosfilt(sos, stem.mean(0)[i - SR:j + SR])[SR:-SR]
    b = sosfilt(sos, rest.mean(0)[i - SR:j + SR])[SR:-SR]
    return 20 * np.log10(np.sqrt(np.mean(a ** 2)) / np.sqrt(np.mean(b ** 2) + 1e-20))


# grid conformance
onsets = [n['t'] for n in E['lyre']] + [n['t'] for n in E['harp']] + [p[0] for p in E['pipe']] + [d[0] for d in E['drum']]
q = lambda t: round(t * 2) / 2
dev = np.array([t - q(t) for t in onsets])
print(f'grid: {len(onsets)} onsets; max |t - q(t)| = {np.abs(dev).max() * 1000:.0f} ms (strum offsets <= 120 ms are deliberate,'
      f' first string of every strum on grid); onsets off grid by >1 ms: {(np.abs(dev) > 0.001).sum()} (all strum/roll members)')
print(f'last melodic onset: {max(onsets):.2f} s')

# shaduf audibility
crk = S['creak'].astype(float)
rest = mus + amb
cre, pou, sco = bandf(300, 2200), bandf(500, 7000), bandf(250, 2000)
for kind, sos in [('lift', cre), ('return', cre), ('pour', pou), ('scoop', sco)]:
    ev = [e for e in E['events'] if e['kind'] == kind and 18.6 < e['t0'] and e['t1'] < 27.4]
    if not ev:
        continue
    st_ = crk if kind in ('lift', 'return') else sfx - crk
    oth = mus + amb + (sfx - crk if kind in ('lift', 'return') else crk)
    vin = [snr(st_, oth, sos, e['t0'], e['t1']) for e in ev if e['in_frame']]
    vout = [snr(st_, oth, sos, e['t0'], e['t1']) for e in ev if not e['in_frame']]
    f = lambda v: f'median {np.median(v):+.1f} dB, best {max(v):+.1f}, worst {min(v):+.1f}, {sum(np.array(v) > 0)}/{len(v)} > 0 dB' if v else 'none'
    print(f'shaduf {kind:6s} in-frame: {f(vin)} | off-screen: {f(vout)}')
    vm = [snr(st_, mus + amb, sos, e['t0'], e['t1']) for e in ev]
    print(f'        {kind:6s} vs music+ambience only (all): {f(vm)}')
# pan vs picture: re-project every event's source with three.js (PerspectiveCamera.project) and compare
r = subprocess.run(['node', os.path.join(HERE, 'audio_projcheck.mjs'), os.path.join(stems_dir, 'events.json')],
                   capture_output=True, text=True, cwd=os.path.dirname(HERE))
print('shaduf pan:', r.stdout.strip(), f'(audio.py camera from {E["cam_src"]})')
for e in E.get('birds', []):
    if e['kind'] == 'sparrow': continue
    print(f"bird {e['kind']:6s} {next(n for n, a_, b_ in SHOTS if a_ <= e['tmid'] < b_ or n == 's6'):3s} t={e['t0']:5.2f} x_ndc {e['x_ndc']:+.2f} pan {e['pan']:+.2f} dist {e['dist']:.0f} m {'in frame' if e['in_frame'] else 'off-screen'}")
# pour timing against the scene: spill.visible rising edges (tools/shaduf_dump.mjs) vs pour events
try:
    J = json.loads(subprocess.run(['node', os.path.join(HERE, 'shaduf_dump.mjs'), '17', '29', '0.005'], capture_output=True, text=True,
                                  cwd=os.path.dirname(HERE), timeout=120).stdout)
    errs_p, errs_src = [], []
    for e in [e for e in E['events'] if e['kind'] == 'pour' and 18.1 < e['t0'] < 27.9]:
        sh = min(J, key=lambda s_: abs(s_['U'][0] - e['src'][0]) + abs(s_['U'][2] - e['src'][2]))
        tr = np.array(sh['trace'])
        on = [tr[i, 0] for i in range(1, len(tr)) if tr[i, 4] > 0.5 >= tr[i - 1, 4]]
        errs_p.append(min(on, key=lambda t: abs(t - e['t0'])) - e['t0'])
        errs_src.append(np.hypot(sh['U'][0] - e['src'][0], sh['U'][2] - e['src'][2]))
    print(f'pour onset vs spill.visible: {len(errs_p)} pours, max |dt| {1000 * np.abs(errs_p).max():.0f} ms; water lands +{1000 * np.sqrt(2 * 0.4 / 9.81):.0f} ms later; '
          f'source offset from U (xz) max {max(errs_src):.2f} m; pivots from {E.get("shaduf_src")}')
except Exception as ex:
    print('pour timing check failed:', ex)
mp = E.get('musicians', {})
if mp:
    for nm, a, b in [('s5a reverse', 37.5, 42), ('s5 summit', 42, 48)]:
        print(f'{nm} musician pans: lyre', sorted({round(p, 2) for t, p in mp['lyre'] if a <= t < b}), '| harp', sorted({round(p, 2) for t, p in mp['harp'] if a <= t < b}))
# workers' calls: in-band (300-3000 Hz) level against everything else, pan vs the operator on screen
if 'voices' in S.files:
    vo = S['voices'].astype(float); rest = mus + amb + sfx - vo
    for e in E.get('voices', []):
        print(f"worker call {e['kind']} t={e['t0']:.2f}-{e['t1']:.2f}: SNR 300-3000 Hz vs music+amb+sfx {snr(vo, rest, bandf(300, 3000), e['t0'] + 0.05, e['t1'] - 0.15):+.1f} dB, "
              f"vs music {snr(vo, mus, bandf(300, 3000), e['t0'] + 0.05, e['t1'] - 0.15):+.1f} dB; operator x_ndc {e['x_ndc']:+.2f} pan {e['pan']:+.2f} dist {e['dist']:.0f} m")
# master limiter: gain reduction, its steepest slope and the release time of the deepest event
g = S['gain'].astype(float); gdb = 20 * np.log10(g / g.max())
i0 = int(np.argmin(gdb)); thr = gdb[i0]
a = i0
while a > 0 and gdb[a - 1] < 0.1 * thr: a -= 1
b = i0
while b < len(gdb) - 1 and gdb[b + 1] < 0.1 * thr: b += 1
slope = np.abs(np.diff(gdb)).max() * SR / 1000
print(f'master limiter: max GR {-thr:.2f} dB at {i0 / SR:.3f} s, attack (10 %->max) {1000 * (i0 - a) / SR:.1f} ms, release (max->10 %) {1000 * (b - i0) / SR:.1f} ms, '
      f'steepest change {slope:.3f} dB/ms; time over 0.5 dB GR {(gdb < -0.5).sum() / SR:.2f} s')
mixx = x
for (u0, u1) in E.get('breaths', []):
    print(f'breath gap {u0}-{u1}: music stem {10 * np.log10(np.mean(mus[:, int((u0 + .06) * SR):int((u1 - .06) * SR)] ** 2)):.1f} dB vs 0.3 s before {10 * np.log10(np.mean(mus[:, int((u0 - .35) * SR):int((u0 - .05) * SR)] ** 2)):.1f} dB')
# music duck in s3
d3 = lambda a, b: 10 * np.log10(np.mean(mus[:, int(a * SR):int(b * SR)] ** 2))
print(f'music level dB: s2 {d3(9, 18.5):.1f}, s3 {d3(18.5, 27.5):.1f}, s4 {d3(27.5, 37.5):.1f}, s5 tutti {d3(37.5, 41.5):.1f}, s5 rest {d3(41.5, 48):.1f}, s6 {d3(48, 57.8):.1f}')

# s3 balance: sfx vs music, and the creak envelope spread (gaps)
seg = lambda v: v[:, int(19 * SR):int(27 * SR)]
lev = lambda v: 10 * np.log10(np.mean(seg(v) ** 2) + 1e-20)
e100 = lambda v: 10 * np.log10(np.mean(seg(v).mean(0)[:8 * SR].reshape(-1, 4800) ** 2, axis=1) + 1e-20)
ec, es = e100(crk), e100(sfx)
print(f's3 19-27 s: music {lev(mus):.1f} dB, sfx bus {lev(sfx):.1f} (creak {lev(crk):.1f}, water {lev(sfx - crk):.1f}); sfx - music {lev(sfx) - lev(mus):+.1f} dB; '
      f'100 ms env p10/p50/p90: creak {np.percentile(ec, 10):.1f}/{np.percentile(ec, 50):.1f}/{np.percentile(ec, 90):.1f} '
      f'(spread {np.percentile(ec, 90) - np.percentile(ec, 10):.1f} dB), sfx spread {np.percentile(es, 90) - np.percentile(es, 10):.1f} dB')
# pass-4 NF-1 targets for s3 (19-27 s) and the build gates (exit 1 on a gate failure, after the full report)
GATE_FAIL = []
i3, j3 = int(19 * SR), int(27 * SR)
fr3 = int(0.1 * SR); n3 = (j3 - i3) // fr3
pw = lambda v: (v[:, i3:i3 + n3 * fr3] ** 2).reshape(2, n3, fr3).mean((0, 2))
bnd = lambda v, lo, hi, a=19, b=27: 10 * np.log10(np.mean(sosfilt(bandf(lo, hi), v.mean(0))[int(a * SR):int(b * SR)] ** 2) + 1e-20)
bal3 = lev(sfx) - lev(mus)
frames3 = 100 * (pw(sfx) > pw(mus)).mean()
print(f'NF-1 s3 19-27 s: effects {bal3:+.2f} dB re music (target -3.5..-2.5); effects over music in {frames3:.1f} % of 100 ms frames (target <= 35 %); '
      + ', '.join(f'{lo}-{hi} Hz {bnd(sfx, lo, hi) - bnd(mus, lo, hi):+.1f}' for lo, hi in [(300, 600), (600, 1200), (1200, 2400)]))
ms_path = os.path.join(stems_dir, 'mus_stems.npz')
if os.path.exists(ms_path):
    pipe = np.load(ms_path)['pipe'].astype(float)[None]
    for a_, b_ in [(21.0, 23.0), (25.0, 27.5)]:
        print(f'  pipe answer {a_:.1f}: {bnd(pipe, 250, 2500, a_, b_) - bnd(sfx, 250, 2500, a_, b_):+.1f} dB over the effects in 250-2500 Hz (target >= +2 at 21.0)')
_g = S['gain'].astype(float); _gref = np.median(_g[5 * SR:55 * SR]); _k = int(23.285 * SR)
print(f'  master gain reduction at 23.285 s: {20 * np.log10(_gref / _g[_k - int(0.03 * SR):_k + int(0.03 * SR)].min()):.2f} dB (target <= 1.0)')
if 'donkey' in S.files:
    dk = S['donkey'].astype(float); e = 10 * np.log10((dk[:, int(30 * SR):int(35 * SR)][:, :50 * fr3] ** 2).reshape(2, 50, fr3).mean((0, 2)) + 1e-20)
    on = e > e.max() - 20
    print(f'donkey bray s4: {10 * np.log10(np.mean(10 ** (e[on] / 10))):.1f} dBFS RMS while sounding, L-R {10 * np.log10(np.mean(dk[0] ** 2) / np.mean(dk[1] ** 2)):+.1f} dB')
dr = [round(q(d[0]), 3) for d in E['drum']]
if len(set(dr)) != len(dr):
    GATE_FAIL.append(f'duplicate drum onsets at {sorted({t for t in dr if dr.count(t) > 1})}')
hd = [n['deg'] for n in E['harp']]
print(f'harp range: deg {min(hd)}..{max(hd)} (A2 = -3); drum onsets {len(dr)}, unique {len(set(dr))}')
if abs(I + 16) > 0.2:
    GATE_FAIL.append(f'integrated loudness {I:.1f} LUFS more than 0.2 LU off -16')
if TP > -1.5:
    GATE_FAIL.append(f'true peak {TP:.1f} dBTP above -1.5 dBTP')
if bal3 > -2.0:
    GATE_FAIL.append(f's3 effects {bal3:+.2f} dB re music: less than 2 dB under')
if min(hd) < -3:
    GATE_FAIL.append('harp note below A2 (the 8-string prop)')

# lyre / harp pitch accuracy: render isolated notes with the real instrument functions
src = open(os.path.join(HERE, 'audio.py')).read()
ns = {'__file__': os.path.join(HERE, 'audio.py')}
exec(compile(src[:src.index('# ================================================================ score')], 'audio.py', 'exec'), ns)


def f0_est(y, f):
    seg = y[int(0.15 * SR):int(1.6 * SR)] * np.hanning(int(1.6 * SR) - int(0.15 * SR))
    nf = 1 << 23
    sp = np.abs(np.fft.rfft(seg, nf))
    fr = np.fft.rfftfreq(nf, 1 / SR)
    m = (fr > f * 0.97) & (fr < f * 1.03)
    k = np.argmax(sp * m)
    a, b, c = np.log(sp[k - 1:k + 2])
    return (k + 0.5 * (a - c) / (a - 2 * b + c)) * SR / nf


errs = []
names = 'D E F G A B C'.split()
for deg in range(9):
    f = ns['freq'](deg)
    y = ns['lyre_string'](f, ring=2.0, seed=7)
    errs.append(1200 * np.log2(f0_est(y, f) / f))
print('lyre KS pitch error vs Pythagorean (c):', ' '.join(f'{names[d % 7]}{3 + (d + 1) // 7} {e:+.2f}' for d, e in enumerate(errs)),
      f'| RMS {np.sqrt(np.mean(np.square(errs))):.2f}, max {np.abs(errs).max():.2f}')
fb = ns['D3'] * 128 / 81
e_b = 1200 * np.log2(f0_est(ns['lyre_string'](fb, ring=2.0, seed=7), fb) / fb)
herr = [1200 * np.log2(f0_est(ns['harp_string'](ns['freq'](d), ring=2.0, seed=3), ns['freq'](d)) / ns['freq'](d)) for d in range(-3, 5)]
print(f'B-flat3 (128/81) {e_b:+.2f} c; harp A2-A3 max |err| {np.abs(herr).max():.2f} c')

# octave bands per shot
m = x.mean(0)
cent = [63, 125, 250, 500, 1000, 2000, 4000, 8000]
print('octave bands dB re 1 kHz:', ' '.join(f'{c:>5}' for c in cent))
for n, a, b in SHOTS:
    seg = m[int(a * SR):int(b * SR)]
    lv = [10 * np.log10(np.mean(sosfilt(bandf(c / 1.414, min(c * 1.414, 23000)), seg) ** 2) + 1e-20) for c in cent]
    print(f'  {n}: ' + ' '.join(f'{v - lv[4]:+5.1f}' for v in lv))
# stereo correlation s1
L, Rr = x[0, :9 * SR], x[1, :9 * SR]
print(f's1 L/R correlation {np.sum(L * Rr) / np.sqrt(np.sum(L * L) * np.sum(Rr * Rr)):.2f}; '
      f'last 0.1 s rms {20 * np.log10(np.sqrt(np.mean(x[:, -4800:] ** 2)) + 1e-12):.1f} dBFS')
if png:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-lavfi',
                    'showspectrumpic=s=1800x700:mode=combined:scale=log:fscale=lin:legend=1:stop=12000', png], check=True)
    print('spectrogram ->', png)
if GATE_FAIL:
    print('\n' + '!' * 72 + '\nAUDIO GATE FAILED:\n' + '\n'.join('  - ' + f for f in GATE_FAIL) + '\n' + '!' * 72)
    sys.exit(1)
print('audio gates: pass (|LUFS + 16| <= 0.2, TP <= -1.5 dBTP, s3 effects >= 2 dB under the music, unique drum onsets, harp >= A2)')
