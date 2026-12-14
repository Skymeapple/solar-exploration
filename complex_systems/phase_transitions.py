"""Emergent order and phase transitions: the 2D Ising model.

Laws tested (Onsager 1944, Yang 1952)
------------------------------------
* Critical temperature T_c = 2 / ln(1 + sqrt 2) = 2.26919 (J = k_B = 1).
  Located without using the formula, as the crossing of Binder cumulants
  U_L = 1 - <m^4>/(3<m^2>^2) for two lattice sizes (finite-size scaling).
* Spontaneous magnetization M(T) = (1 - sinh(2/T)^-4)^(1/8) for T < T_c.
* Internal energy per spin u(T) from Onsager's exact solution.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import special

from .common import Check, StudyResult, savefig

TC = 2.0 / np.log(1.0 + np.sqrt(2.0))


def onsager_m(T: float) -> float:
    return float((1.0 - np.sinh(2.0 / T) ** -4) ** 0.125) if T < TC else 0.0


def onsager_u(T: float) -> float:
    b = 1.0 / T
    k = 2.0 * np.sinh(2 * b) / np.cosh(2 * b) ** 2
    K = special.ellipk(k * k)
    return float(-1.0 / np.tanh(2 * b) * (1 + 2 / np.pi * (2 * np.tanh(2 * b) ** 2 - 1) * K))


def simulate(L: int, T: float, R: int, sweeps: int, burn: int, rng, measure_every: int = 2):
    """Checkerboard Metropolis on R independent replicas; returns per-sample m and u."""
    s = np.ones((R, L, L), dtype=np.int8)
    ii, jj = np.indices((L, L))
    masks = [((ii + jj) % 2 == c) for c in (0, 1)]
    beta = 1.0 / T
    ms, us = [], []
    for sweep in range(burn + sweeps):
        for mask in masks:
            nb = (np.roll(s, 1, 1) + np.roll(s, -1, 1) + np.roll(s, 1, 2) + np.roll(s, -1, 2)).astype(np.int16)
            dE = 2 * s * nb
            flip = (rng.random(s.shape) < np.exp(-beta * np.clip(dE, 0, None))) & mask
            s = np.where(flip, -s, s).astype(np.int8)
        if sweep >= burn and (sweep - burn) % measure_every == 0:
            ms.append(s.mean(axis=(1, 2)))
            e = -(s * (np.roll(s, 1, 1) + np.roll(s, 1, 2))).astype(np.int16).sum(axis=(1, 2)) / (L * L)
            us.append(e)
    return np.concatenate(ms), np.concatenate(us)


def binder(m: np.ndarray) -> float:
    m2, m4 = np.mean(m ** 2), np.mean(m ** 4)
    return float(1 - m4 / (3 * m2 ** 2))


def binder_crossing(Ts: np.ndarray, diff: np.ndarray) -> float:
    """Zero of U_L2 - U_L1 by linear interpolation across the sign change.

    (A single straight-line fit over the whole window is biased because the
    difference is curved; an earlier version did that and was off by ~1%.)
    """
    idx = np.flatnonzero(np.sign(diff[:-1]) != np.sign(diff[1:]))
    if idx.size == 0:
        a, b = np.polyfit(Ts, diff, 1)
        return float(-b / a)
    i = idx[np.argmin(np.abs(diff[idx]) + np.abs(diff[idx + 1]))]
    return float(Ts[i] - diff[i] * (Ts[i + 1] - Ts[i]) / (diff[i + 1] - diff[i]))


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    rng = np.random.default_rng(seed)
    if quick:
        sizes, R, sweeps, burn = (8, 16), 48, 800, 300
        Ts_cross = np.linspace(2.15, 2.40, 6)
    else:
        sizes, R, sweeps, burn = (16, 32), 128, 3000, 1000
        Ts_cross = np.linspace(2.20, 2.34, 8)
    Lm = sizes[-1]

    # 1. exact thermodynamics away from T_c
    m20, u20 = simulate(Lm, 2.0, R, sweeps // 2, burn // 2, rng)
    _, u30 = simulate(Lm, 3.0, R, sweeps // 2, burn // 2, rng)
    M_meas = float(np.mean(np.abs(m20)))

    # 2. T_c from Binder cumulant crossing
    U = {L: [] for L in sizes}
    for T in Ts_cross:
        for L in sizes:
            m, _ = simulate(L, T, R, sweeps, burn, rng)
            U[L].append(binder(m))
    diff = np.array(U[sizes[1]]) - np.array(U[sizes[0]])
    tc_est = binder_crossing(Ts_cross, diff)

    checks = [
        Check("spontaneous magnetization M(T=2.0) [Yang]", onsager_m(2.0), M_meas, 0.01, "abs"),
        Check("energy per spin u(T=2.0) [Onsager]", onsager_u(2.0), float(np.mean(u20)), 0.005, "abs"),
        Check("energy per spin u(T=3.0) [Onsager]", onsager_u(3.0), float(np.mean(u30)),
              0.02 if quick else 0.01, "abs"),
        Check("T_c from Binder-cumulant crossing", TC, tc_est, 0.04 if quick else 0.01, "rel"),
    ]

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    TT = np.linspace(1.0, 3.5, 400)
    axes[0].plot(TT, [onsager_m(t) for t in TT], "k-", label="Yang: M(T)")
    axes[0].plot(TT, [-onsager_u(t) for t in TT], "C2-", label="Onsager: -u(T)")
    axes[0].plot([2.0], [M_meas], "C0o", label=f"simulated M, L={Lm}")
    axes[0].plot([2.0, 3.0], [-np.mean(u20), -np.mean(u30)], "C2s", label="simulated -u")
    axes[0].axvline(TC, color="C3", lw=0.8)
    axes[0].set(xlabel="T", title="2D Ising: exact solution vs simulation")
    axes[0].legend(fontsize=8)
    for L in sizes:
        axes[1].plot(Ts_cross, U[L], "o-", label=f"L={L}")
    axes[1].axvline(TC, color="C3", lw=0.8, label="Onsager $T_c$")
    axes[1].axvline(tc_est, color="C0", ls="--", lw=0.8, label="crossing estimate")
    axes[1].set(xlabel="T", ylabel="Binder cumulant U", title="Finite-size scaling locates $T_c$")
    axes[1].legend(fontsize=8)
    fig_name = savefig(fig, outdir, "phase_transitions")

    return StudyResult(
        name="phase_transitions",
        law="Onsager-Yang exact solution of the 2D Ising model; finite-size scaling at criticality",
        relevance=("Local interactions alone produce a sharp, system-wide change of state at a critical "
                   "point, with diverging correlation length and fluctuations. The same mathematics "
                   "governs percolation of failures (see percolation) and the onset of collective "
                   "oscillation (see synchronization); near a critical point small-sample tests "
                   "badly misjudge full-scale behaviour, which is why finite-size scaling matters "
                   "when extrapolating subscale tests."),
        checks=checks,
        figure=fig_name,
        extra={"sizes": list(sizes), "T_cross": Ts_cross.tolist(),
               "binder": {str(k): v for k, v in U.items()}, "Tc_est": tc_est},
    )
