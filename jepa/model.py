"""An action-conditioned JEPA trained end to end with a prediction loss plus SIGReg, and its optional upgrades.

The defaults follow LeWorldModel (arXiv:2603.19312) scaled down to vectors. Options are small-scale
adaptations of ideas in recent papers, not reproductions of those papers' systems.
"""
import dataclasses, time
from dataclasses import dataclass
import numpy as np
import torch
from torch import nn
from . import world


@dataclass(frozen=True)
class Config:
    zdim: int = 16
    width: int = 128
    lam: float = 0.1          # weight of the anti-collapse term
    residual: bool = False    # predict the change of the latent (Res-JEPA, 2612.30832)
    rollout: int = 1          # open-loop steps in the loss (LS-JEPA, 2612.40732)
    inverse: float = 0.0      # recover the burn from two latents (LS-JEPA, Res-JEPA)
    pair: bool = False        # joint Gaussianity of consecutive latents (AP-JEPA, 2612.24874)
    lr: float = 2e-3
    steps: int = 2000
    batch: int = 128
    # planted faults only; see faults.py
    see: tuple = ("pos", "vel", "nuis")
    gm: float = 1.0
    burn_gain: float = 1.0
    shuffle_time: bool = False

    def replace(self, **k): return dataclasses.replace(self, **k)

    @staticmethod
    def load(d): return Config(**{**d, "see": tuple(d.get("see", Config.see))})


def mlp(i, w, o):
    return nn.Sequential(nn.Linear(i, w), nn.LayerNorm(w), nn.GELU(), nn.Linear(w, w), nn.GELU(), nn.Linear(w, o))


class JEPA(nn.Module):
    def __init__(self, c: Config):
        super().__init__()
        self.c = c
        self.enc = mlp(world.DIM, c.width, c.zdim)
        self.pred = mlp(c.zdim + 2, c.width, c.zdim)
        self.register_buffer("see", torch.tensor(world.keep_channels(*c.see), dtype=torch.float32))

    def e(self, o): return self.enc(o @ self.see)

    def p(self, z, a):
        d = self.pred(torch.cat([z, a * (self.c.burn_gain / world.BURN)], -1))
        return z + d if self.c.residual else d


class Adapter:
    """All a gate may touch. To validate another model, provide these two methods and `name`."""
    def __init__(self, net, name="jepa"): self.net, self.name = net.eval(), name

    def encode(self, o):
        with torch.inference_mode(): return self.net.e(torch.as_tensor(o, dtype=torch.float32)).numpy()

    def predict(self, z, a):
        with torch.inference_mode():
            return self.net.p(torch.as_tensor(z, dtype=torch.float32), torch.as_tensor(a, dtype=torch.float32)).numpy()


T_GRID = torch.linspace(0, 5, 9)     # the integrand is even, so half of the published -5..5 grid suffices


def _slices(d, m):
    a = torch.randn(d, m); return a / a.norm(dim=0)


def _ecf_gap(x, var, slices):
    """N times the weighted squared gap between empirical and Gaussian characteristic functions."""
    xt = (x @ slices).unsqueeze(-1) * T_GRID
    w = torch.exp(-T_GRID ** 2 / 2); target = torch.exp(-T_GRID ** 2 / 2 * var.unsqueeze(-1))
    gap = (xt.cos().mean(0) - target) ** 2 + xt.sin().mean(0) ** 2
    return 2 * torch.trapezoid(gap * w, T_GRID, dim=-1).mean() * x.shape[0]


def sigreg(z, m=128):
    """SIGReg (LeJEPA, arXiv:2511.08544, algorithm 1)."""
    return _ecf_gap(z, torch.ones(m), _slices(z.shape[1], m))


def pair_sigreg(z, z2, m=128):
    """Consecutive latents jointly Gaussian with a fitted covariance (2612.24874, equation 9)."""
    u = torch.cat([z, z2], -1); u = u - u.mean(0)
    v = _slices(u.shape[1], m)
    return _ecf_gap(u, (u @ v).var(0), v)


def train(c: Config, seed: int):
    """Returns (adapter, log). Deterministic in (config, seed)."""
    torch.set_num_threads(1); torch.manual_seed(seed)
    t0 = time.time(); g = world.rng("train", seed)
    ep = world.episodes(3000, 24, g, gm=c.gm)
    o, a = torch.tensor(ep.o, dtype=torch.float32), torch.tensor(ep.a, dtype=torch.float32)
    net = JEPA(c); inv = mlp(2 * c.zdim, 64, 2)
    params = list(net.parameters()) + (list(inv.parameters()) if c.inverse else [])
    opt = torch.optim.AdamW(params, lr=c.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, c.lr, total_steps=c.steps, pct_start=0.1)
    tail = []
    for i in range(c.steps):
        k = torch.randint(len(o), (c.batch,)); t = torch.randint(a.shape[1] - c.rollout + 1, (c.batch,))
        idx = t[:, None] + torch.arange(c.rollout + 1)
        z = net.e(o[k[:, None], idx]); act = a[k[:, None], idx[:, :-1]]
        if c.shuffle_time: z = torch.cat([z[:, :1], z[torch.randperm(c.batch), 1:]], 1)
        loss, zh = 0., z[:, 0]
        for h in range(c.rollout):
            zh = net.p(zh, act[:, h]); loss = loss + ((zh - z[:, h + 1]) ** 2).mean() / c.rollout
        reg = torch.stack([sigreg(z[:, j]) for j in (0, 1)]).mean()
        total = loss + c.lam * reg
        if c.pair: total = total + c.lam * pair_sigreg(z[:, 0], z[:, 1])
        if c.inverse:
            total = total + c.inverse * ((inv(torch.cat([z[:, 0], z[:, 1]], -1)) - act[:, 0] / world.BURN) ** 2).mean()
        opt.zero_grad(); total.backward(); nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sched.step()
        if i >= c.steps - 100: tail.append((loss.item(), reg.item()))
    pl, rg = np.mean(tail, 0)
    n = sum(p.numel() for m in (net.enc, net.pred) for p in m.parameters())
    return Adapter(net), dict(pred_loss=float(pl), sigreg=float(rg), params=n, seconds=time.time() - t0)


def save(ad, path):
    np.savez_compressed(path, **{k: v.numpy() for k, v in ad.net.state_dict().items() if k != "see"})


def load(c, path):
    net = JEPA(c)
    with np.load(path, allow_pickle=False) as f: sd = {k: torch.tensor(f[k]) for k in f.files}
    net.load_state_dict({**sd, "see": net.see})
    return Adapter(net)
