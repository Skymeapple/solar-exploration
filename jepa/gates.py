"""The validation battery. It sees a model only through encode() and predict(), never its training loss.

Hard gates block a release. Diagnostics are reported but cannot pass or fail a model, because the
literature shows they do not certify one (arXiv:2612.26987, 2612.41268).
"""
from dataclasses import dataclass
import numpy as np
from . import world

H = 12                 # rollout horizon: 120 days


@dataclass
class Gate:
    id: str
    what: str
    value: float
    op: str            # '<', '>' or '' for a diagnostic
    limit: float = float("nan")

    @property
    def ok(self):
        if not self.op: return True
        return bool(np.isfinite(self.value) and (self.value < self.limit if self.op == "<" else self.value > self.limit))

    @property
    def shortfall(self):
        """How far a failing gate is from its limit, on a log scale; 0 when it passes."""
        if self.ok: return 0.0
        if not np.isfinite(self.value): return 10.0
        a, b = (self.value, self.limit) if self.op == "<" else (1 - self.value, 1 - self.limit)
        return float(min(np.log(max(a, 1e-12) / b), 10))


# id: (description, direction, limit). Set as usefulness targets before any recipe met them (pilot: seed 0 only).
SPEC = {
    "W1": ("world: energy drift over 240 days of coasting", "<", 1e-5),
    "W2": ("world: worst 120-day position error against JPL flown trajectories (AU)", "<", 0.005),
    "I1": ("information: unexplained variance of position read from the latent", "<", 0.01),
    "I2": ("information: unexplained variance of velocity read from the latent", "<", 0.02),
    "D1": ("dynamics: 120-day rollout position error with burns, median (AU)", "<", 0.10),
    "D2": ("dynamics: the same error relative to straight-line motion from the true state", "<", 0.25),
    "D3": ("dynamics: 120-day rollout velocity error, median (km/s)", "<", 3.0),
    "A1": ("action: effect of a changed burn, regression slope against truth, distance from 1", "<", 0.10),
    "A2": ("action: effect of a changed burn, unexplained variance", "<", 0.10),
    "P1": ("physics: energy change over a coasting rollout, relative, median", "<", 0.10),
    "P2": ("physics: angular momentum change over a coasting rollout, relative, median", "<", 0.05),
    "S1": ("surprise: AUROC for a 0.1 AU teleport", ">", 0.95),
    "S2": ("surprise: AUROC for an unreported 3 km/s burn", ">", 0.95),
    "S3": ("surprise: false alarms at a threshold calibrated to 5%", "<", 0.07),
    "C1": ("planning: median miss after planning 60 days of burns (AU)", "<", 0.05),
    "C2": ("planning: that miss relative to coasting", "<", 0.35),
    "T1": ("flown: 80-day coasting position error on JPL trajectories, median (AU)", "<", 0.08),
}
DIAG = {
    "d1": "effective rank of the latent",
    "d2": "SIGReg statistic of the latent (about 1.7 for a true Gaussian)",
    "d3": "one-step latent prediction error over latent variance",
    "d4": "rollout error over the same readout applied to true latents (1 = readout limited)",
    "d5": "surprise AUROC for a jump in the irrelevant background",
    "d6": "surprise AUROC for flight in a world with 10% stronger gravity, one step",
    "d7": "surprise false-alarm rate on JPL flown trajectories at the 5% threshold",
}


class Readout:
    """Ridge regression on random tanh features: a fixed, closed-form nonlinear probe."""
    def __init__(self, z, y, n=512, lam=1e-4):
        g = world.rng("readout", 0)
        self.m, self.s = z.mean(0), z.std(0) + 1e-8
        d = z.shape[1]
        self.W, self.b = g.normal(size=(d, n)) * 0.7 / d ** 0.5, g.uniform(-1, 1, n)
        F = self._f(z); self.C = np.linalg.solve(F.T @ F + lam * len(z) * np.eye(F.shape[1]), F.T @ y)

    def _f(self, z):
        x = (z - self.m) / self.s
        return np.concatenate([x, np.tanh(x @ self.W + self.b), np.ones((*x.shape[:-1], 1))], -1)

    def __call__(self, z): return self._f(z.astype(np.float64)) @ self.C


def rollout(ad, z, a):
    out = [z]
    for t in range(a.shape[1]): out.append(ad.predict(out[-1], a[:, t]))
    return np.stack(out, 1)


def auroc(neg, pos):
    r = np.argsort(np.argsort(np.concatenate([neg, pos]))) + 1
    return (r[len(neg):].sum() - len(pos) * (len(pos) + 1) / 2) / (len(neg) * len(pos))


def dist(x, y): return np.linalg.norm(x - y, axis=-1)
def unexplained(y, yh): return float(((y - yh) ** 2).sum() / ((y - y.mean(0)) ** 2).sum())


def plan(ad, z0, zg, T, g, n=200, elite=20, iters=8):
    """Cross-entropy search for the burns whose predicted final latent is closest to the goal's."""
    B, act = len(z0), np.zeros((len(z0), T, 2))
    sd = np.full_like(act, world.BURN / 2)
    for _ in range(iters):
        c = np.clip(act[:, None] + sd[:, None] * g.normal(size=(B, n, T, 2)), -world.BURN, world.BURN)
        z = np.repeat(z0, n, 0)
        for t in range(T): z = ad.predict(z, c[:, :, t].reshape(-1, 2))
        cost = ((z.reshape(B, n, -1) - zg[:, None]) ** 2).sum(-1)
        best = np.take_along_axis(c, np.argsort(cost, 1)[:, :elite, None, None], 1)
        act, sd = best.mean(1), best.std(1) + 1e-4
    return act


def score(ad, seed, n=1500, ro=None):
    """The one number upgrades compete on: median 120-day rollout position error, AU."""
    ro = ro or fit_readout(ad, seed)
    ep = world.episodes(n, H, world.rng("score", seed))
    zr = rollout(ad, ad.encode(ep.o[:, 0]), ep.a)
    return float(np.median(dist(ro(zr[:, -1])[:, :2], ep.s[:, -1, :2])))


def fit_readout(ad, seed):
    ep = world.episodes(500, 24, world.rng("probe", seed))
    return Readout(ad.encode(ep.o).reshape(-1, ad.encode(ep.o[:1, 0]).shape[-1]).astype(np.float64), ep.s.reshape(-1, 4))


def run(ad, seed):
    """All gates on data drawn from `seed`. Returns (gates, diagnostics)."""
    v, G = {}, lambda tag: world.rng("gate-" + tag, seed)
    ro = fit_readout(ad, seed)

    # the referee itself
    ep = world.episodes(300, 24, G("world"), burns=False)
    v["W1"] = np.abs(world.energy(ep.s) - world.energy(ep.s[:, :1])).max()
    fl = world.flown(); err = []
    for s in fl.values():
        q = s[:-H]
        for _ in range(H): q = world.propagate(q, world.DT)
        err.append(dist(q[:, :2], s[H:, :2]).max())
    v["W2"] = max(err)

    # what the latent keeps, and rollouts under burns
    ep = world.episodes(1000, H, G("roll")); z = ad.encode(ep.o); S = ep.s
    est = ro(z); flat, fz = S.reshape(-1, 4), z.reshape(-1, z.shape[-1])
    v["I1"] = unexplained(flat[:, :2], est.reshape(-1, 4)[:, :2])
    v["I2"] = unexplained(flat[:, 2:], est.reshape(-1, 4)[:, 2:])
    zr = rollout(ad, z[:, 0], ep.a); sr = ro(zr)
    e = dist(sr[:, -1, :2], S[:, -1, :2]); v["D1"] = np.median(e)
    x, u = S[:, 0, :2].copy(), S[:, 0, 2:].copy()
    for t in range(H): u += ep.a[:, t]; x += world.DT * u
    v["D2"] = v["D1"] / np.median(dist(x, S[:, -1, :2]))
    v["D3"] = np.median(dist(sr[:, -1, 2:], S[:, -1, 2:])) * world.VU
    ev = np.linalg.eigvalsh(np.cov(fz.T)); ev = np.clip(ev, 0, None)
    p = ev / (ev.sum() + 1e-30); v["d1"] = np.exp(-(p * np.log(p + 1e-30)).sum())
    v["d2"] = sigreg_stat(z[:, 0])
    v["d3"] = ((ad.predict(z[:, :-1], ep.a) - z[:, 1:]) ** 2).sum(-1).mean() / (ev.sum() + 1e-30)
    v["d4"] = v["D1"] / np.median(dist(est[:, -1, :2], S[:, -1, :2]))

    # same start, a different first burn: does the predicted difference match the true one six steps later?
    g = G("action"); ep = world.episodes(1000, 6, g, burns=False); z0 = ad.encode(ep.o[:, 0])
    a1, a2 = np.zeros((2, 1000, 6, 2)); a1[:, 0], a2[:, 0] = g.uniform(-world.BURN, world.BURN, (2, 1000, 2))
    def true(a):
        s = ep.s[:, 0]
        for t in range(6): s = world.step(s, a[:, t])
        return s
    dt = (true(a1) - true(a2)).ravel(); dp = (ro(rollout(ad, z0, a1)[:, -1]) - ro(rollout(ad, z0, a2)[:, -1])).ravel()
    v["A1"] = abs(dt @ dp / (dt @ dt) - 1); v["A2"] = ((dt - dp) ** 2).sum() / (dt ** 2).sum()

    # conserved quantities along predicted coasting flight, each measured from the model's own start
    ep = world.episodes(1000, H, G("coast"), burns=False)
    sr = ro(rollout(ad, ad.encode(ep.o[:, 0]), ep.a))
    for k, f in (("P1", world.energy), ("P2", world.ang_mom)):
        v[k] = np.median(np.abs(f(sr[:, -1]) - f(sr[:, 0])) / np.abs(f(ep.s[:, 0])))

    # violation of expectation: is the impossible more surprising than the ordinary?
    g = G("surprise"); ep = world.episodes(12000, 1, g); s0, s1, ph = ep.s[:, 0], ep.s[:, 1], ep.phase[:, 1]
    zh = ad.predict(ad.encode(ep.o[:, 0]), ep.a[:, 0])
    def surprise(o): return ((ad.encode(o) - zh) ** 2).sum(-1)
    base = surprise(ep.o[:, 1]); th = g.uniform(0, 2 * np.pi, len(s0)); d = np.stack([np.cos(th), np.sin(th)], -1)
    tele, kick, jump = s1.copy(), s1.copy(), ph + g.uniform(0.5, 2 * np.pi - 0.5, ph.shape)
    tele[:, :2] += 0.1 * d; kick = s0.copy(); kick[:, 2:] += ep.a[:, 0] + 3 / world.VU * d; kick = world.propagate(kick, world.DT)
    v["S1"] = auroc(base, surprise(world.observe(tele, ph, g)))
    v["S2"] = auroc(base, surprise(world.observe(kick, ph, g)))
    v["d5"] = auroc(base, surprise(world.observe(s1, jump, g)))
    v["d6"] = auroc(base, surprise(world.observe(world.step(s0, ep.a[:, 0], 1.1), ph, g)))
    n = len(base) // 2; thr = np.sort(base[:n])[int(np.ceil(0.95 * (n + 1))) - 1]
    v["S3"] = (base[n:] > thr).mean()

    # planning with the model, flown in the true world
    g = G("plan"); ep = world.episodes(100, 6, g)
    act = plan(ad, ad.encode(ep.o[:, 0]), ad.encode(ep.o[:, -1]), 6, g)
    s = c = ep.s[:, 0]
    for t in range(6): s = world.step(s, act[:, t]); c = world.step(c, 0 * act[:, t])
    goal = ep.s[:, -1, :2]
    v["C1"] = np.median(dist(s[:, :2], goal)); v["C2"] = v["C1"] / np.median(dist(c[:, :2], goal))

    # real trajectories; only the sensors are simulated
    g = G("flown"); e, fa, tot = [], 0, 0
    for s in fl.values():
        for _ in range(8):                                        # eight background phases, random orientation
            q = g.uniform(0, 2 * np.pi); R = np.array([[np.cos(q), np.sin(q)], [-np.sin(q), np.cos(q)]])
            r = np.concatenate([s[:, :2] @ R, s[:, 2:] @ R], -1)
            ph = g.uniform(0, 2 * np.pi, 2) + world.OMEGA * np.arange(len(r))[:, None]
            z = ad.encode(world.observe(r, ph, g)); a = np.zeros((len(r) - 8, 8, 2))
            e.append(dist(ro(rollout(ad, z[:-8], a)[:, -1])[:, :2], r[8:, :2]))
            sup = ((ad.predict(z[:-1], np.zeros((len(r) - 1, 2))) - z[1:]) ** 2).sum(-1); fa += (sup > thr).sum(); tot += len(sup)
    v["T1"] = np.median(np.concatenate(e)); v["d7"] = fa / tot

    return ([Gate(k, w, float(v[k]), op, lim) for k, (w, op, lim) in SPEC.items()],
            [Gate(k, w, float(v[k]), "") for k, w in DIAG.items()])


def sigreg_stat(z):
    import torch
    from .model import sigreg
    with torch.random.fork_rng(), torch.no_grad():
        torch.manual_seed(0); return float(sigreg(torch.as_tensor(z[:256], dtype=torch.float32), 512))


def failed(gates): return [g.id for g in gates if not g.ok]
