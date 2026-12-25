"""Cut the 15 s film from recorded states.  usage: film.py WORKDIR FONTDIR {shots|titles|audio|mix}"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]); FPS, DUR = 60, 15.0
N = 49152; LAST = 560                     # recorded states 0..LAST
TURN, HOME = 9.35, 12.55                  # film time: arrow of time flips / beginning is reached again
t = np.arange(int(FPS * DUR)) / FPS
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
states = lambda: np.memmap(W / "state.f32", dtype="f4", mode="r").reshape(-1, N, 5)

def clock(t):
    """Film time -> state index: opens briskly, lingers on structure, stops, then runs home."""
    fwd = np.interp(t, [0.5, 1.2, 3.2, 5.6, 7.6, TURN - .5, TURN], [0, 18, 160, 300, 400, 520, LAST])
    k = np.hanning(49); k /= k.sum()
    x = np.concatenate([np.zeros(24), fwd, np.full(24, LAST)]); fwd = np.convolve(x, k, "valid")
    u = np.clip((t - TURN) / (HOME - TURN), 0, 1)
    back = LAST * (1 - (u ** 1.7 / (u ** 1.7 + (1 - u) ** 1.7 + 1e-12)))
    return np.where(t < TURN, fwd, back)

def shots():
    S = states(); idx = clock(t)
    key = np.arange(0, LAST + 1, 20)
    size = np.array([np.percentile(np.linalg.norm(S[k, ::7, :3], axis=1), 80) for k in key])
    wide = np.interp(idx, key, size) * 1.12 + .3
    # Follow the most bound grain during law III.
    last = S[LAST]; near = np.linalg.norm(last[:, :3], axis=1) < 3.5
    star = np.argsort(np.where(near, last[:, 4], -9))[-200:]
    path = np.array([np.median(S[k, star, :3], axis=0) for k in key])
    focus = np.stack([np.interp(idx, key, path[:, j]) for j in range(3)], 1)
    dive = smooth((t - 4.5) / 2.0) * (1 - smooth((t - 7.3) / 1.7))
    scale = np.exp(np.log(wide) * (1 - dive) + np.log(.95) * dive)
    card = smooth((t - HOME + .5) / 1.5)               # step back so the equation has room
    scale *= 1 + 1.6 * (1 - smooth((t - .3) / 2.2)) + .95 * card
    yaw = .25 + .95 * smooth(t / 18) * 1.6; pitch = -.22 + .25 * np.sin(t * .28)
    expo = np.interp(idx, [0, 60, 180, 320, LAST], [9, 9, 7, 7, 7.5]) * np.interp(dive, [0, 1], [1, 2.1])
    expo *= smooth(t / .7) * (1 + .7 * np.exp(-((t - HOME - .05) / .16) ** 2)) * (1 - smooth((t - 14.45) / .5))
    expo *= 1 - .15 * smooth((t - 12.9) / .6)
    f = focus * dive[:, None]; f[:, 1] -= .27 * scale * card
    np.savetxt(W / "shots.txt", np.column_stack([idx, scale, f, yaw, pitch, expo]), fmt="%.6f")

TITLES = [  # (start, end, html)
  (0.55, 2.75, '<i>i.</i><b>Everything is a place and a hue.</b>'),
  (3.05, 5.35, '<i>ii.</i><b>Like hues fall together. Opposites fall apart.</b>'),
  (5.75, 8.35, '<i>iii.</i><b>Nearness persuades. Neighbours grow alike.</b>'),
  (9.20, 12.2, '<i>iv.</i><b>Nothing is ever lost.</b>'),
]
EQ = ('<span class=v>H</span> &ensp;=&ensp; &sum; &frac12;(<span class=v>v</span><sup>2</sup> + <span class=v>λ</span><sup>2</sup>'
      '<span class=v>ω</span><sup>2</sup>) &ensp;&minus;&ensp; &sum; cos(<span class=v>θ<sub>i</sub></span> &minus; <span class=v>θ<sub>j</sub></span>)'
      ' <span class=v>/</span> <span class=v>r<sub>ij</sub></span>')
CARD = (12.95, 14.75)

def titles():
    fonts = Path(sys.argv[2]).resolve()
    face = lambda sub, st, rng: (f"@font-face{{font-family:C;font-style:{st};font-weight:500;unicode-range:{rng};"
        f"src:url(file://{fonts}/cormorant-garamond-{sub}-500-{st}.woff2)}}")
    css = face("latin", "normal", "U+0000-02FF,U+2000-22FF") + face("latin", "italic", "U+0000-02FF,U+2000-22FF") + """
      body{margin:0;width:1920px;height:1080px;background:transparent;color:#fff;font-family:C,'FreeSerif',serif;position:relative;
           text-shadow:0 0 22px rgba(0,0,0,.95),0 0 6px rgba(0,0,0,.8)}
      .cap{position:absolute;left:120px;right:120px;bottom:92px;font-size:58px;display:flex;gap:30px;align-items:baseline}
      .cap i{opacity:.7;font-size:48px;min-width:56px;text-align:right}.cap b{font-weight:500}
      .eq{position:absolute;left:0;right:0;bottom:176px;text-align:center;font-size:66px}
      .v{font-style:italic}sup,sub{font-size:.58em;line-height:0}
      .proof{position:absolute;left:0;right:0;bottom:96px;text-align:center;font-size:38px;opacity:.86}"""
    pages = [f"<div class=cap>{h}</div>" for *_, h in TITLES]
    pages.append(f"<div class=eq>{EQ}</div><div class=proof>One law. {N:,} of {N:,} grains came home, exact to the last bit.</div>")
    jobs = [f"<meta charset=utf8><style>{css}</style>{p}" for p in pages]
    for i, j in enumerate(jobs): (W / f"title{i}.html").write_text(j)
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1920,height:1080}}}});
      for(let i=0;i<{len(jobs)};i++){{await p.goto('file://{W.resolve()}/title'+i+'.html');await p.evaluate(()=>document.fonts.ready);
      await p.screenshot({{path:'{W.resolve()}/title'+i+'.png',omitBackground:true}});}}await b.close();}})()"""
    subprocess.run(["node", "-e", js], check=True)

def audio():
    from scipy.signal import fftconvolve
    from scipy.io import wavfile
    sr = 48000; n = int(sr * DUR); ta = np.arange(n) / sr; rng = np.random.default_rng(5)
    S = states(); key = np.arange(0, LAST + 1, 8); K = 10
    # Hue circle -> pentatonic in circle-of-fifths order, so neighbouring hues are consonant.
    semis = np.array([0, 7, 14, 9, 16, 12, 19, 26, 21, 28]); freq = 73.416 * 2 ** (semis / 12)
    glow = np.zeros((len(key), K)); pan = np.zeros((len(key), K))
    for a, k in enumerate(key):
        s = S[k]; b = np.clip(s[:, 4], 0, None) ** 1.5; sec = (s[:, 3] * K).astype(int) % K
        glow[a] = np.bincount(sec, b, K); pan[a] = np.bincount(sec, b * np.clip(s[:, 0] / 2, -1, 1), K) / (glow[a] + 1e-9)
    idx = clock(ta); g = (glow / glow.max()) ** .5
    L = np.zeros(n); R = np.zeros(n)
    for k in range(K):
        amp = np.interp(idx, key, g[:, k]); p = np.interp(idx, key, pan[:, k])
        for h, w in ((1, 1), (2, .35), (3, .12), (4, .05)):
            for det in (-.0017, .0019):
                o = np.sin(2 * np.pi * freq[k] * h * (1 + det) * ta + rng.uniform(0, 6.3)) * w * amp * (.8 + .2 * np.sin(ta * rng.uniform(.6, 1.9) + k))
                q = np.clip(p + det * 200, -1, 1); L += o * np.sqrt((1 - q) / 2); R += o * np.sqrt((1 + q) / 2)
    L *= .11; R *= .11
    def add(sig, at, q, a):
        i = int(at * sr); j0 = max(0, -i); j1 = min(len(sig), n - i)
        if j1 > j0: L[i+j0:i+j1] += sig[j0:j1] * a * np.sqrt((1 - q) / 2); R[i+j0:i+j1] += sig[j0:j1] * a * np.sqrt((1 + q) / 2)
    def bell(f, d):
        u = np.arange(int(sr * d * 4)) / sr
        return sum(w * np.sin(2 * np.pi * f * m * u) * np.exp(-u / d * m ** .6) for m, w in ((1, 1), (2.01, .4), (3.02, .15))) * np.minimum(1, u / .004)
    # Each bell struck on the way out is un-struck, played backwards, on the way home.
    back_t = np.linspace(TURN, HOME, 4000); back_i = clock(back_t)
    for at in np.sort(rng.uniform(1.6, TURN - .15, 62)):
        i = clock(t)[min(int(at * FPS), len(t) - 1)]
        pr = np.array([np.interp(i, key, g[:, k]) for k in range(K)]) ** 2 + .01; k = rng.choice(K, p=pr / pr.sum())
        b = bell(freq[k] * rng.choice([4, 8], p=[.7, .3]), rng.uniform(.25, .6)); q = rng.uniform(-.8, .8); a = rng.uniform(.02, .06)
        add(b, at, q, a)
        m = back_t[np.argmin(abs(back_i - i))]; r = b[:int(.9 * sr)][::-1] * np.minimum(1, np.arange(min(len(b), int(.9 * sr))) / (.3 * sr))
        add(r, m - len(r) / sr, -q, a)
    # Breath: white light is white noise.
    noise = fftconvolve(rng.standard_normal((2, n)), np.hanning(60)[None] / 30, "same", axes=1)
    white = np.interp(idx, [0, 200], [1, 0]) * smooth(ta / .6) * .05 + .12 * np.exp(-((ta - HOME) / .35) ** 2) * (ta < HOME) + .12 * np.exp(-(np.maximum(ta - HOME, 0) / .25)) * (ta >= HOME)
    L += noise[0] * white; R += noise[1] * white
    u = ta - .5; boom = lambda u, a: np.where(u > 0, a * np.sin(2 * np.pi * (36.7 * u + 14 * (1 - np.exp(-u * 9)) / 9)) * np.exp(-np.maximum(u, 0) * 1.5) * np.minimum(1, np.maximum(u, 0) / .01), 0)
    sub = boom(u, .3) + boom(ta - HOME, .5); L += sub; R += sub
    for f, q in ((146.83, 0), (220, -.4), (293.66, .4), (369.99, -.6), (440, .6), (587.33, 0)): add(bell(f, 1.1), HOME, q, .075)
    u = np.arange(int(2.6 * sr)) / sr; ir = rng.standard_normal((2, len(u))) * np.exp(-u * 2.6); ir = fftconvolve(ir, np.hanning(24)[None], "same", axes=1); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    wet = [fftconvolve(c, i)[:n] for c, i in zip((L, R), ir)]
    m = np.stack([L * .75 + wet[0] * .5, R * .75 + wet[1] * .5], 1); m -= m.mean(0)
    m *= (smooth(ta / .3) * (1 - smooth((ta - 14.3) / .68)))[:, None]
    m = np.tanh(m / np.percentile(abs(m), 99.5) * .75) * .8
    wavfile.write(W / "score.wav", sr, (m * 32767).astype("i2"))

def mix():
    """Concatenate raw segments, lay titles over them, add the score."""
    spans = [(a, b) for a, b, _ in TITLES] + [CARD]; ins = []; fc = []; last = "0:v"
    for i, (a, b) in enumerate(spans):
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", str(DUR), "-i", str(W / f"title{i}.png")]
        fc.append(f"[{i+1}:v]format=rgba,fade=in:st={a}:d=0.45:alpha=1,fade=out:st={b-.45:.2f}:d=0.45:alpha=1[t{i}]")
        fc.append(f"[{last}][t{i}]overlay=format=auto:enable='between(t,{a},{b})'[o{i}]"); last = f"o{i}"
    fc.append(f"[{last}]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]")
    out = sys.argv[4]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(W / "picture.mkv"), *ins, "-i", str(W / "score.wav"),
        "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{len(spans)+1}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
        "-maxrate", "10M", "-bufsize", "16M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k",
        "-t", str(DUR), "-movflags", "+faststart", out], check=True)

{"shots": shots, "titles": titles, "audio": audio, "mix": mix}[sys.argv[3]]()
