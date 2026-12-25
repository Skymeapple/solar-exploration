"""Percolation: when local damage links up into system-spanning failure.

Laws tested
-----------
* Exact bond-percolation thresholds (Sykes-Essam 1964):
    square lattice      p_c = 1/2
    triangular lattice  p_c = 2 sin(pi/18) = 0.34730
  Estimated independently as the occupation probability at which a cluster
  first spans the lattice, for growing L (spanning probability crosses 1/2
  at p_c for large L).
* Universality: the spanning-probability curves for different L collapse
  when plotted against (p - p_c) L^(1/nu) with nu = 4/3, the same for both
  lattices (2D percolation universality class).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

from .common import Check, StudyResult, savefig

PC_SQUARE = 0.5
PC_TRI = 2 * np.sin(np.pi / 18)
NU = 4.0 / 3.0


def _lattice_edges(L: int, triangular: bool):
    idx = np.arange(L * L).reshape(L, L)
    e = [np.c_[idx[:, :-1].ravel(), idx[:, 1:].ravel()],   # horizontal
         np.c_[idx[:-1, :].ravel(), idx[1:, :].ravel()]]   # vertical
    if triangular:  # square lattice plus one diagonal = triangular lattice topology
        e.append(np.c_[idx[:-1, :-1].ravel(), idx[1:, 1:].ravel()])
    return np.vstack(e)


def spanning_probability(L: int, p: float, trials: int, triangular: bool, rng) -> float:
    edges = _lattice_edges(L, triangular)
    n = L * L
    left = np.arange(0, n, L)
    right = np.arange(L - 1, n, L)
    hits = 0
    for _ in range(trials):
        keep = rng.random(len(edges)) < p
        e = edges[keep]
        A = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
        _, lab = connected_components(A, directed=False)
        hits += bool(np.intersect1d(lab[left], lab[right]).size)
    return hits / trials


def threshold_estimate(L: int, triangular: bool, trials: int, rng, pc_guess: float):
    ps = np.linspace(pc_guess - 0.06, pc_guess + 0.06, 9)
    P = np.array([spanning_probability(L, p, trials, triangular, rng) for p in ps])
    # fit a straight line to the central (roughly linear) part of the curve
    m = (P > 0.1) & (P < 0.9)
    if m.sum() < 2:
        m = np.ones_like(P, dtype=bool)
    a, b = np.polyfit(ps[m], P[m], 1)
    return float((0.5 - b) / a), ps, P


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    rng = np.random.default_rng(seed)
    sizes = (16, 32) if quick else (32, 64, 128)
    trials = 60 if quick else 200
    res = {}
    for tri, guess in ((False, 0.5), (True, 0.35)):
        res[tri] = {L: threshold_estimate(L, tri, trials, rng, guess) for L in sizes}
    Lb = sizes[-1]
    tol = 0.02 if quick else 0.01
    checks = [
        Check(f"square bond p_c (spanning, L={Lb})", PC_SQUARE, res[False][Lb][0], tol, "abs"),
        Check(f"triangular bond p_c = 2 sin(pi/18) (spanning, L={Lb})", PC_TRI, res[True][Lb][0], tol, "abs"),
    ]

    # universality: collapse quality with nu = 4/3 vs a wrong exponent
    def collapse_spread(tri, pc, nu):
        xs, ys = [], []
        for L in sizes:
            _, ps, P = res[tri][L]
            xs.append((ps - pc) * L ** (1 / nu)); ys.append(P)
        grid = np.linspace(-0.5, 0.5, 21) * (sizes[0] ** (1 / nu)) * 0.12
        curves = [np.interp(grid, x, y) for x, y in zip(xs, ys)]
        return float(np.mean(np.std(curves, axis=0)))
    spread_true = np.mean([collapse_spread(False, PC_SQUARE, NU), collapse_spread(True, PC_TRI, NU)])
    spread_wrong = np.mean([collapse_spread(False, PC_SQUARE, 0.5), collapse_spread(True, PC_TRI, 0.5)])
    checks.append(Check("data collapse better with nu=4/3 than nu=1/2 (spread ratio)", 1.0,
                        float(spread_true / spread_wrong), 0.0, "upper"))

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for tri, pc, mk in ((False, PC_SQUARE, "o"), (True, PC_TRI, "s")):
        for L in sizes:
            _, ps, P = res[tri][L]
            axes[0].plot(ps, P, mk + "-", ms=3, label=f"{'tri' if tri else 'sq'} L={L}")
            axes[1].plot((ps - pc) * L ** (1 / NU), P, mk, ms=3)
        axes[0].axvline(pc, color="k", lw=0.6)
    axes[0].axhline(0.5, color="gray", lw=0.5)
    axes[0].set(xlabel="bond occupation p", ylabel="spanning probability", title="Thresholds sharpen with size")
    axes[0].legend(fontsize=7, ncol=2)
    axes[1].set(xlabel=r"$(p-p_c)L^{1/\nu}$, $\nu=4/3$", ylabel="spanning probability",
                title="Universal finite-size collapse (both lattices)")
    fig_name = savefig(fig, outdir, "percolation")

    return StudyResult(
        name="percolation",
        law="Exact percolation thresholds and 2D universality (nu = 4/3)",
        relevance=("If each damaged component damages each neighbour with probability q, local "
                   "damage stays local for q < p_c and spans the system above it. For a densely "
                   "packed (triangular / hexagonal) engine cluster the bond threshold is 0.347: "
                   "uncontained-failure shielding must hold the per-neighbour damage probability well "
                   "below that, and the transition is sharp, so small changes in q near p_c change "
                   "outcomes drastically (see reliability)."),
        checks=checks,
        figure=fig_name,
        extra={"pc_est": {("tri" if t else "sq"): {str(L): res[t][L][0] for L in sizes} for t in res},
               "collapse_spread_nu_4_3": float(spread_true), "collapse_spread_nu_1_2": float(spread_wrong)},
    )
