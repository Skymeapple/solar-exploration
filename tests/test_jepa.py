"""Fast checks of the examiner itself: python3 -m pytest tests -q"""
import numpy as np, pytest, torch
from jepa import evolve, gates, model, world


class Oracle:
    """A perfect world model: the latent is the true state (plus background phase), the predictor is the physics."""
    name = "oracle"
    def __init__(self): self.dec = None
    def encode(self, o):
        raw = o @ world.MIX.T; b = world.BEACONS
        d2 = -2 * 0.9 ** 2 * np.log(np.clip(raw[..., :16], 1e-3, None) / 2)
        w = np.clip(raw[..., :16], 1e-3, None) ** 2                       # nearby beacons are the most accurate
        # |r-b|^2 is linear in (|r|^2, r): weighted least squares
        X = np.broadcast_to(np.concatenate([np.ones((16, 1)), -2 * b], 1), (*w.shape, 3)); y = d2 - (b ** 2).sum(-1)
        XtW = np.swapaxes(X * w[..., None], -1, -2)
        r = np.linalg.solve(XtW @ X, (XtW @ y[..., None]))[..., 1:, 0]
        d = r[..., None, :] - b; X = d / np.sqrt((d ** 2).sum(-1) + 0.1)[..., None]; Xt = np.swapaxes(X, -1, -2)
        v = np.linalg.solve(Xt @ X, Xt @ raw[..., 16:32, None])[..., 0]
        return np.concatenate([r, v], -1)
    def predict(self, z, a): return world.step(z, a)


def test_perfect_model_passes_every_gate():
    g, _ = gates.run(Oracle(), 1)
    assert gates.failed(g) == [], [(x.id, x.value) for x in g if not x.ok]


def test_random_model_fails():
    torch.manual_seed(0); g, _ = gates.run(model.Adapter(model.JEPA(model.Config())), 1)
    assert {"D1", "A1", "C2"} <= set(gates.failed(g))


def test_world_matches_kepler_period():
    s = np.array([[1.3, 0.0, 0.0, np.sqrt((1 - 0.2) / 1.3)]])             # aphelion at 1.3 AU, e = 0.2
    a = 1.3 / 1.2
    assert np.allclose(world.propagate(s, 2 * np.pi * a ** 1.5, sub=2000), s, atol=1e-8)


def test_sigreg_separates_gaussian_from_collapse():
    torch.manual_seed(0); z = torch.randn(256, 16)
    x = float(model.sigreg(z, 512)); assert x < 3
    assert float(model.sigreg(z * 0, 512)) > 20 * x and float(model.sigreg(z.sign(), 512)) > 0.9 * x


def test_half_grid_equals_published_sigreg():
    torch.manual_seed(0); z = torch.randn(64, 4) * 1.3 + 0.2; A = model._slices(4, 32); t = torch.linspace(-5, 5, 17)
    e = (1j * (z @ A).unsqueeze(2) * t).exp().mean(0); w = torch.exp(-0.5 * t ** 2)
    assert torch.isclose(torch.trapezoid((e - w).abs() ** 2 * w, t, dim=1).mean() * 64, model._ecf_gap(z, torch.ones(32), A), rtol=1e-4)


def test_promotion_rule_controls_false_promotions():
    g = np.random.default_rng(0); n = 20000; fp = 0; a = evolve.alpha_at(1)
    for _ in range(n // 10):
        old, new = np.exp(g.normal(0, 0.15, (2, evolve.CONFIRM))); fp += evolve.decide(old, new, a)[0]
    assert fp / (n // 10) < a * 1.4
    assert sum(evolve.alpha_at(k) for k in range(1, 5000)) <= evolve.ALPHA
    assert evolve.decide(np.full(6, .5), .5 * np.array([.6, .62, .58, .61, .6, .57]), evolve.alpha_at(6))[0]
    assert not evolve.decide(np.full(6, .5), np.full(6, .5), 0.05)[0]


def test_data_streams_are_disjoint_and_reproducible():
    a = world.rng("train", 3).random(4); assert np.array_equal(a, world.rng("train", 3).random(4))
    assert not np.allclose(a, world.rng("score", 3).random(4)) and not np.allclose(a, world.rng("train", 4).random(4))


def test_training_is_deterministic():
    c = model.Config(steps=20, width=32); a, b = (model.train(c, 5)[0].net.state_dict() for _ in range(2))
    assert all(torch.equal(a[k], b[k]) for k in a)


def test_champion_weights_are_checked(tmp_path, monkeypatch):
    for f in ("champion.json", "champion.npz"): (tmp_path / f).write_bytes((evolve.HOME / f).read_bytes())
    monkeypatch.setattr(evolve, "HOME", tmp_path); evolve.champion()
    with (tmp_path / "champion.npz").open("ab") as fh: fh.write(b"x")
    with pytest.raises(SystemExit): evolve.champion()


def _runs(**values):
    base = {k: (0.0 if op == "<" else 1.0) for k, (_, op, _) in gates.SPEC.items()}
    return [dict(gates=[gates.Gate(k, "", {**base, **values}[k], op, lim) for k, (_, op, lim) in gates.SPEC.items()])] * 6


def test_released_model_is_protected_and_candidate_can_climb():
    assert evolve.gate_check(_runs(), _runs(I2=0.021))                          # any new failure vetoes
    assert not evolve.gate_check(_runs(), _runs())
    assert not evolve.gate_check(_runs(D1=0.5), _runs(D1=0.3, I2=0.021))       # net progress is allowed
    assert evolve.gate_check(_runs(D1=0.12), _runs(I2=0.2))                    # net retreat is not
