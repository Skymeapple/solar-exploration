"""Planted faults. Each is a way a JEPA can be wrong; the battery must reject every one."""
import numpy as np
from . import world
from .model import Adapter, Config, train


class Wrap:
    """A sound model with a defect added at use time."""
    name = "wrapped"
    def __init__(self, ad, enc=None, pred=None):
        self.encode = enc or ad.encode; self.predict = pred or ad.predict


def jitter(ad, rel, seed=0):
    """Weight damage, as from a bad export or over-aggressive quantisation."""
    import copy, torch
    g = torch.Generator().manual_seed(seed); net = copy.deepcopy(ad.net)
    with torch.no_grad():
        for p in net.parameters(): p += rel * p.std() * torch.randn(p.shape, generator=g) if p.numel() > 1 else 0
    return Adapter(net)


# name: (what is wrong, changes to the training config)
TRAINED = {
    "collapse": ("nothing in the loss prevents a constant latent", dict(lam=0.0, inverse=0.0, pair=False)),
    "background only": ("encoder keeps the loud predictable background and drops the spacecraft", dict(see=("nuis",))),
    "blind to velocity": ("encoder ignores the Doppler channels", dict(see=("pos", "nuis"))),
    "ignores burns": ("predictor never receives the action", dict(burn_gain=0.0)),
    "shuffled time": ("training pairs a state with another episode's future", dict(shuffle_time=True)),
    "wrong gravity": ("training world has 20% stronger gravity", dict(gm=1.2)),
}
# name: (what is wrong, function of a sound model and a second sound model from another seed)
WRAPPED = {
    "burn sign flipped": ("action convention reversed after an interface change",
                          lambda m, o: Wrap(m, pred=lambda z, a: m.predict(z, -a))),
    "burn off by 20%": ("action unit or scale error", lambda m, o: Wrap(m, pred=lambda z, a: m.predict(z, 1.2 * a))),
    "nothing moves": ("predictor returns its input", lambda m, o: Wrap(m, pred=lambda z, a: z)),
    "mixed versions": ("new encoder deployed with the old predictor", lambda m, o: Wrap(m, enc=o.encode)),
    "damaged weights": ("5% noise on every weight", lambda m, o: jitter(m, 0.05)),
}
