"""Interacting failures in a clustered-engine stage.

An illustrative (parametric, not vehicle-specific) stage with N engines on a
hexagonal disc. Each flight:
  * each engine fails independently with probability (1 - beta) p,
  * a common-cause event (shared propellant, software, contamination) with
    probability beta p fails every engine (beta-factor model),
  * a failed engine damages each neighbour with probability q (uncontained
    failure), and damage propagates.
The stage tolerates up to k engines out.

Laws tested (closed forms vs Monte Carlo of the full interacting model)
-----------------------------------------------------------------------
* Independent redundancy: P_loss = P[Bin(N, p) > k].
* Common-cause floor: P_loss = c + (1 - c) P[Bin(N,(1-beta)p) > k], c = beta p,
  so P_loss >= beta p however large k is (redundancy saturates).
* Neighbour cascade, k = 1, exact:
  P_loss = 1 - (1-p)^N - p(1-p)^(N-1) sum_i (1-q)^deg(i).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import stats

from .common import Check, StudyResult, savefig


def hex_cluster(radius: int):
    """Axial coordinates of a hexagonal disc and its nearest-neighbour edges."""
    pts = [(a, b) for a in range(-radius, radius + 1) for b in range(-radius, radius + 1)
           if abs(a + b) <= radius]
    index = {p: i for i, p in enumerate(pts)}
    edges = set()
    for (a, b), i in index.items():
        for da, db in ((1, 0), (0, 1), (-1, 1)):
            j = index.get((a + da, b + db))
            if j is not None:
                edges.add((i, j))
    xy = np.array([(a + b / 2, b * np.sqrt(3) / 2) for a, b in pts])
    return xy, np.array(sorted(edges))


def simulate_loss(N: int, edges: np.ndarray, p: float, beta: float, q: float, k: int,
                  trials: int, rng, batch: int = 200_000) -> tuple[float, np.ndarray]:
    losses, failed_counts = 0, np.zeros(N + 1, dtype=np.int64)
    done = 0
    while done < trials:
        M = min(batch, trials - done)
        F = rng.random((M, N)) < (1 - beta) * p
        cc = rng.random(M) < beta * p
        F[cc] = True
        if q > 0 and len(edges):
            open_ = (rng.random((M, len(edges))) < q).astype(np.float32)
            u, v = edges[:, 0], edges[:, 1]
            # incidence matrices scatter edge activity onto nodes; a plain
            # fancy-indexed |= would drop updates for repeated node indices
            Bu = np.zeros((len(edges), N), dtype=np.float32); Bu[np.arange(len(edges)), u] = 1
            Bv = np.zeros((len(edges), N), dtype=np.float32); Bv[np.arange(len(edges)), v] = 1
            while True:
                Ff = F.astype(np.float32)
                newF = F | (((Ff[:, u] * open_) @ Bv) > 0) | (((Ff[:, v] * open_) @ Bu) > 0)
                if (newF == F).all():
                    break
                F = newF
        n_failed = F.sum(axis=1)
        losses += int((n_failed > k).sum())
        failed_counts += np.bincount(n_failed, minlength=N + 1)
        done += M
    return losses / trials, failed_counts


def p_independent(N, p, k):
    return float(stats.binom.sf(k, N, p))


def p_common_cause(N, p, beta, k):
    c = beta * p
    return float(c + (1 - c) * stats.binom.sf(k, N, (1 - beta) * p))


def p_cascade_k1(N, deg, p, q):
    return float(1 - (1 - p) ** N - p * (1 - p) ** (N - 1) * np.sum((1 - q) ** deg))


def _agree(name, exact, mc, trials, nsig=4.0):
    se = np.sqrt(max(exact * (1 - exact), 1e-12) / trials)
    return Check(name, exact, mc, nsig * se, "abs", note=f"tolerance = {nsig:.0f} binomial standard errors")


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    rng = np.random.default_rng(seed)
    xy, edges = hex_cluster(3)
    N = len(xy)
    deg = np.bincount(edges.ravel(), minlength=N)
    trials = 200_000 if quick else 2_000_000
    p, beta = 0.01, 0.05

    mc_ind, _ = simulate_loss(N, edges, p, 0.0, 0.0, 1, trials, rng)
    mc_cc, _ = simulate_loss(N, edges, p, beta, 0.0, 3, trials, rng)
    q_test = 0.2
    mc_cas, _ = simulate_loss(N, edges, p, 0.0, q_test, 1, trials, rng)

    checks = [
        _agree("P_loss independent, k=1 [binomial]", p_independent(N, p, 1), mc_ind, trials),
        _agree(f"P_loss common cause beta={beta}, k=3 [beta-factor]", p_common_cause(N, p, beta, 3), mc_cc, trials),
        _agree(f"P_loss neighbour cascade q={q_test}, k=1 [exact]", p_cascade_k1(N, deg, p, q_test), mc_cas, trials),
    ]

    # design study 1: redundancy saturation
    ks = np.arange(0, 9)
    curve_ind = [p_independent(N, p, k) for k in ks]
    curve_cc = {b: [p_common_cause(N, p, b, k) for k in ks] for b in (0.01, 0.05, 0.1)}

    # design study 2: cascade transition vs q (k = N//4: a quarter of engines may be lost)
    k_big = N // 4
    qs = np.linspace(0.0, 0.7, 8 if quick else 15)
    t2 = 20_000 if quick else 100_000
    loss_q = []
    big_xy, big_edges = hex_cluster(8)  # 217-site cluster to show sharpening with size
    loss_q_big = []
    for qq in qs:
        loss_q.append(simulate_loss(N, edges, p, 0.0, qq, k_big, t2, rng)[0])
        loss_q_big.append(simulate_loss(len(big_xy), big_edges, p, 0.0, qq, len(big_xy) // 4,
                                        t2 // 10, rng)[0])
    qs_l = qs.tolist()
    # condition on at least one initiating failure so the cascade threshold is visible
    # (ratio of two Monte Carlo estimates; clipped at 1 where sampling noise exceeds it)
    loss_q = np.clip(np.array(loss_q) / (1 - (1 - p) ** N), 0, 1).tolist()
    loss_q_big = np.clip(np.array(loss_q_big) / (1 - (1 - p) ** len(big_xy)), 0, 1).tolist()

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    axes[0].scatter(xy[:, 0], xy[:, 1], s=300, c=deg, cmap="viridis", edgecolors="k")
    for u, v in edges:
        axes[0].plot(*xy[[u, v]].T, "k-", lw=0.5, alpha=0.5)
    axes[0].set_aspect("equal"); axes[0].axis("off")
    axes[0].set_title(f"Illustrative {N}-engine cluster\n(colour = number of neighbours)", fontsize=10)
    axes[1].semilogy(ks, curve_ind, "k-o", label="independent only")
    for b, cv in curve_cc.items():
        axes[1].semilogy(ks, cv, "-s", ms=4, label=rf"common cause $\beta$={b}")
        axes[1].axhline(b * p, lw=0.5, ls=":", color="gray")
    axes[1].set(xlabel="engines-out tolerance k", ylabel="P(loss of stage) per flight",
                title=f"Redundancy saturates at the\ncommon-cause floor beta*p (p={p})")
    axes[1].legend(fontsize=8)
    axes[2].plot(qs, loss_q, "o-", label=f"N={N}, k={k_big}")
    axes[2].plot(qs, loss_q_big, "s-", label=f"N={len(big_xy)}, k={len(big_xy)//4}")
    axes[2].axvline(2 * np.sin(np.pi / 18), color="C3", lw=0.8, label="triangular bond $p_c$")
    axes[2].set(xlabel="neighbour damage probability q", ylabel="P(loss | >=1 engine fails)", title="Cascades: threshold sharpens\nwith cluster size")
    axes[2].legend(fontsize=8)
    fig_name = savefig(fig, outdir, "reliability")

    return StudyResult(
        name="reliability",
        law="Interacting failures: binomial redundancy, beta-factor common-cause floor, neighbour cascades",
        relevance=("Engine-out capability only buys reliability while failures are independent. "
                   "Common-cause coupling sets a floor of about beta*p per flight that no amount of "
                   "redundancy removes, and neighbour damage turns redundancy into exposure once the "
                   "per-neighbour damage probability approaches the lattice percolation threshold. "
                   "Containment and diversity cut the couplings; adding engines does not."),
        checks=checks,
        figure=fig_name,
        extra={"N": N, "p": p, "beta": beta, "k": ks.tolist(), "loss_independent": curve_ind,
               "loss_common_cause": {str(b): v for b, v in curve_cc.items()},
               "q": qs_l, "loss_vs_q": loss_q, "loss_vs_q_big": loss_q_big, "k_big": k_big},
    )
