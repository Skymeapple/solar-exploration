"""Ground truth: heliocentric flight with impulsive burns, seen only through mixed sensor channels.

Units: AU, and time such that GM_sun = 1 (one unit = 58.13 days, one speed unit = 29.78 km/s).
One model step is 10 days, the sampling of the flown trajectories in data/ref/missions.csv.
"""
import csv, pathlib, zlib
from dataclasses import dataclass
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
AU, GM = 149597870.7, 1.3271244004127942e11                 # km, km^3/s^2
VU = (GM / AU) ** 0.5                                       # km/s
DAY = 86400 * VU / AU                                       # one day in model time units
DT = 10 * DAY
BURN = 0.1                                                  # largest burn per axis, about 3 km/s
RANGE = (0.45, 2.4)                                         # AU; episodes leaving this band are redrawn

BEACONS = np.array([[x, y] for x in (-1.8, -0.6, 0.6, 1.8) for y in (-1.8, -0.6, 0.6, 1.8)])
OMEGA = np.array([0.35, 0.15])                              # nuisance rotation per step, rad
N_POS, N_VEL, N_NUIS = 16, 16, 8
DIM = N_POS + N_VEL + N_NUIS
_fix = np.random.default_rng(20261225)                      # the instrument itself never changes
MIX = np.linalg.qr(_fix.normal(size=(DIM, DIM)))[0]         # hides which channel is which
SPREAD = _fix.normal(size=(4, N_NUIS))
SPREAD *= 2 / np.linalg.norm(SPREAD, axis=1, keepdims=True)
NOISE = 0.01


def rng(tag, seed):
    """Independent stream per purpose: training, screening and gate data can never coincide."""
    return np.random.default_rng([zlib.crc32(tag.encode()), seed])


def propagate(s, dt, gm=1.0, sub=8):
    """Two-body motion of states (..., 4) by RK4."""
    def f(s):
        r = s[..., :2]
        return np.concatenate([s[..., 2:], -gm * r / np.linalg.norm(r, axis=-1, keepdims=True) ** 3], -1)
    h = dt / sub
    for _ in range(sub):
        k1 = f(s); k2 = f(s + h / 2 * k1); k3 = f(s + h / 2 * k2); k4 = f(s + h * k3)
        s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return s


def step(s, a, gm=1.0):
    """Burn, then coast for one step."""
    s = s.copy(); s[..., 2:] += a
    return propagate(s, DT, gm)


def energy(s):
    return (s[..., 2:] ** 2).sum(-1) / 2 - 1 / np.linalg.norm(s[..., :2], axis=-1)


def ang_mom(s):
    return s[..., 0] * s[..., 3] - s[..., 1] * s[..., 2]


def observe(s, phase, g=None):
    """Sensor vector: beacon strength (position), beacon Doppler (velocity), a loud predictable background."""
    d = s[..., None, :2] - BEACONS
    r2 = (d ** 2).sum(-1)
    pos = 2 * np.exp(-r2 / (2 * 0.9 ** 2))
    vel = (s[..., None, 2:] * d).sum(-1) / np.sqrt(r2 + 0.1)
    nuis = np.concatenate([np.cos(phase), np.sin(phase)], -1) @ SPREAD
    o = np.concatenate([pos, vel, nuis], -1)
    if g is not None: o = o + NOISE * g.normal(size=o.shape)
    return o @ MIX


def keep_channels(*names):
    """Projection of the mixed sensor vector onto channel groups 'pos', 'vel', 'nuis' (used to plant faults)."""
    m = np.zeros(DIM)
    if "pos" in names: m[:N_POS] = 1
    if "vel" in names: m[N_POS:N_POS + N_VEL] = 1
    if "nuis" in names: m[N_POS + N_VEL:] = 1
    return MIX.T @ (m[:, None] * MIX)


@dataclass
class Episodes:
    s: np.ndarray      # (N, T+1, 4) true states
    a: np.ndarray      # (N, T, 2) burns
    phase: np.ndarray  # (N, T+1, 2) background phase
    o: np.ndarray      # (N, T+1, DIM) sensor vectors


def start_states(n, g):
    a, e = g.uniform(0.7, 1.7, n), g.uniform(0, 0.4, n)
    f, w = g.uniform(0, 2 * np.pi, (2, n))
    p = a * (1 - e ** 2); r = p / (1 + e * np.cos(f))
    x = np.stack([r * np.cos(f), r * np.sin(f)], -1)
    v = np.stack([-np.sin(f), e + np.cos(f)], -1) / np.sqrt(p)[:, None]
    c, s = np.cos(w), np.sin(w)
    R = np.stack([np.stack([c, -s], -1), np.stack([s, c], -1)], -2)
    return np.concatenate([np.einsum("nij,nj->ni", R, x), np.einsum("nij,nj->ni", R, v)], -1)


def episodes(n, T, g, burns=True, gm=1.0):
    """n episodes of T steps. Each step fires a random burn with probability one half."""
    S, A = [], []; have = 0
    while have < n:
        m = 2 * n
        s = [start_states(m, g)]
        a = g.uniform(-BURN, BURN, (m, T, 2)) * (g.random((m, T, 1)) < 0.5) * burns
        for t in range(T): s.append(step(s[-1], a[:, t], gm))
        s = np.stack(s, 1); r = np.linalg.norm(s[..., :2], axis=-1)
        ok = (r.min(1) > RANGE[0]) & (r.max(1) < RANGE[1])
        S.append(s[ok]); A.append(a[ok]); have += ok.sum()
    s, a = np.concatenate(S)[:n], np.concatenate(A)[:n]
    ph = g.uniform(0, 2 * np.pi, (n, 1, 2)) + OMEGA * np.arange(T + 1)[None, :, None]
    return Episodes(s, a, ph, observe(s, ph, g))


def flown():
    """JPL trajectories of Curiosity, InSight and Perseverance about the Sun, projected on the ecliptic."""
    rows = {}
    with open(ROOT / "data/ref/missions.csv") as fh:
        for r in csv.DictReader(fh):
            if r["body"] in ("Craft", "Sun"):
                rows.setdefault((r["mission"], r["body"]), []).append([float(r[k]) for k in ("day", "x", "y", "vx", "vy")])
    out = {}
    for m in ("Curiosity", "InSight", "Perseverance"):
        c, sun = np.array(rows[m, "Craft"]), np.array(rows[m, "Sun"])[0]
        c[:, 1:3] -= sun[1:3] + sun[3:5] * 86400 * c[:, :1]     # the Sun drifts almost uniformly
        c[:, 3:5] -= sun[3:5]
        assert np.allclose(np.diff(c[:, 0]), 10)
        out[m] = np.concatenate([c[:, 1:3] / AU, c[:, 3:5] / VU], -1)
    return out
