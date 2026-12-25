"""Load redistribution and cascading failure.

Laws tested
-----------
* Fibre bundle model, equal load sharing (Daniels 1945): N elements with
  i.i.d. uniform(0,1) strengths share a load equally; when one fails its load
  moves to the survivors. The bundle's critical load per element is
  sigma_c = max_x x(1-x) = 1/4, and the critical surviving fraction is 1/2.
* Burst-size law (Hemmer-Hansen 1992): the number of failures triggered by a
  single quasi-static load increment is distributed as D(Delta) ~ Delta^-5/2
  for any threshold distribution with a single parabolic load maximum.
* Erdos-Renyi giant component: in a random network with mean degree c, a
  giant connected component of fraction S = 1 - exp(-c S) appears at c = 1
  (equivalently: randomly removing nodes from a network with mean degree c
  fragments it when the surviving fraction falls below 1/c).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import optimize, sparse
from scipy.sparse.csgraph import connected_components

from .common import Check, StudyResult, fit_power_law, log_binned_pdf, savefig


def bundle_load_curve(thresholds: np.ndarray):
    """Load per original element needed to break the k-th weakest fibre: F_k = x_(k)(N-k)/N."""
    x = np.sort(thresholds)
    N = len(x)
    return x * (N - np.arange(N)) / N


def burst_sizes(F: np.ndarray) -> np.ndarray:
    """Burst sizes under quasi-static loading: gaps between successive records of F."""
    run_max = np.maximum.accumulate(F)
    rec = np.flatnonzero(np.r_[True, F[1:] > run_max[:-1]])
    peak = int(np.argmax(F))
    rec = rec[rec <= peak]  # the final catastrophic burst at the peak is excluded
    return np.diff(rec)


def er_giant_theory(c: float) -> float:
    if c <= 1.0:
        return 0.0
    return float(optimize.brentq(lambda S: S - 1 + np.exp(-c * S), 1e-12, 1.0))


def er_giant_sim(n: int, c: float, rng) -> float:
    m = rng.poisson(c * n / 2)
    i = rng.integers(0, n, m)
    j = rng.integers(0, n, m)
    A = sparse.coo_matrix((np.ones(m), (i, j)), shape=(n, n))
    _, lab = connected_components(A, directed=False)
    return float(np.bincount(lab).max() / n)


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    rng = np.random.default_rng(seed)
    N = 200_000 if quick else 2_000_000
    reps = 3 if quick else 10
    sig_c, frac_c, bursts = [], [], []
    for _ in range(reps):
        F = bundle_load_curve(rng.random(N))
        k = int(np.argmax(F))
        sig_c.append(F[k])
        frac_c.append((N - k) / N)
        bursts.append(burst_sizes(F))
    bursts = np.concatenate(bursts)
    x, pdf, cnt = log_binned_pdf(bursts, bins_per_decade=6)
    xmax = x[cnt >= 20].max()
    xi, r2 = fit_power_law(x, pdf, 3, xmax)

    n_er = 50_000 if quick else 400_000
    cs = np.array([0.5, 0.8, 1.2, 1.5, 2.0, 3.0, 4.0])
    S_sim = np.array([er_giant_sim(n_er, c, rng) for c in cs])
    S_th = np.array([er_giant_theory(c) for c in cs])
    sel = cs >= 1.5  # well above threshold, finite-size effects O(n^-1/2)

    checks = [
        Check("critical load per element sigma_c [Daniels]", 0.25, float(np.mean(sig_c)), 2e-3, "abs"),
        Check("surviving fraction at collapse", 0.5, float(np.mean(frac_c)), 0.01, "abs"),
        Check("burst-size exponent [Hemmer-Hansen 5/2]", 2.5, xi, 0.12, "abs"),
        Check("max |S_sim - S_theory|, ER giant component, c >= 1.5", 0.0,
              float(np.max(np.abs(S_sim[sel] - S_th[sel]))), 0.01, "abs"),
        Check("largest component fraction at c = 0.5 (subcritical)", 0.0, float(S_sim[0]), 0.01, "upper"),
    ]

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    F = bundle_load_curve(rng.random(20_000))
    axes[0].plot(np.arange(len(F)) / len(F), F, "C0-", lw=0.6, label="simulated, N=20000")
    xx = np.linspace(0, 1, 200)
    axes[0].plot(xx, xx * (1 - xx), "k--", label="x(1-x)")
    axes[0].axhline(0.25, color="C3", lw=0.7)
    axes[0].set(xlabel="fraction failed", ylabel="load per original element", title="Fibre bundle: load capacity peaks at 1/4")
    axes[0].legend(fontsize=8)
    axes[1].loglog(x, pdf, "o", label="bursts")
    xs = np.array([3, xmax])
    axes[1].loglog(xs, pdf[np.argmin(np.abs(x - 3))] * (xs / 3) ** -2.5, "k--", label=r"$\Delta^{-5/2}$")
    axes[1].set(xlabel=r"burst size $\Delta$", ylabel=r"D($\Delta$)", title=rf"Burst law, fitted exponent {xi:.2f}")
    axes[1].legend(fontsize=8)
    cc = np.linspace(0, 4.2, 200)
    axes[2].plot(cc, [er_giant_theory(c) for c in cc], "k-", label="S = 1 - exp(-cS)")
    axes[2].plot(cs, S_sim, "C0o", label=f"simulated, n={n_er}")
    axes[2].set(xlabel="mean degree c", ylabel="giant component S", title="Network connectivity transition")
    axes[2].legend(fontsize=8)
    fig_name = savefig(fig, outdir, "cascades")

    return StudyResult(
        name="cascades",
        law="Load-sharing cascades (fibre bundle, burst law 5/2) and the network giant-component transition",
        relevance=("Redundant load paths (bolted joints, parallel pumps, a cluster of engines sharing "
                   "thrust) fail as a cascade: survivors pick up the load of failed members, and "
                   "collapse comes abruptly at a load well below the average element strength (1/4 vs "
                   "1/2 for uniform strengths). Burst statistics before collapse follow a universal "
                   "power law, which makes acoustic emission / precursor monitoring meaningful."),
        checks=checks,
        figure=fig_name,
        extra={"sigma_c": float(np.mean(sig_c)), "burst_exponent": xi, "burst_r2": r2,
               "er_c": cs.tolist(), "er_S_sim": S_sim.tolist(), "er_S_theory": S_th.tolist()},
    )
