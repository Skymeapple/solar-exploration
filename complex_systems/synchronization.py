"""Spontaneous synchronization of coupled oscillators (Kuramoto model).

    dtheta_i/dt = omega_i + (K/N) sum_j sin(theta_j - theta_i)

Laws tested
-----------
* Kuramoto's critical coupling: for unimodal symmetric frequency density g,
  coherence appears at K_c = 2 / (pi g(0)). For Gaussian g with std 1,
  K_c = sqrt(8/pi) = 1.5958.
* Above K_c the order parameter r obeys the self-consistency equation
      1 = K * Int_{-pi/2}^{pi/2} cos^2(t) g(K r sin t) dt .
* Below K_c the incoherent state persists, r = O(N^{-1/2}).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import integrate, optimize, stats

from .common import Check, StudyResult, savefig

KC_GAUSS = float(np.sqrt(8.0 / np.pi))


def r_theory(K: float) -> float:
    if K <= KC_GAUSS:
        return 0.0
    g = stats.norm.pdf

    def h(r):
        val, _ = integrate.quad(lambda t: np.cos(t) ** 2 * g(K * r * np.sin(t)), -np.pi / 2, np.pi / 2)
        return K * val - 1.0

    return float(optimize.brentq(h, 1e-9, 1.0))


def simulate_r(K: float, N: int, T_trans: float, T_avg: float, dt: float, rng) -> float:
    q = (np.arange(N) + 0.5) / N
    omega = stats.norm.ppf(q)
    omega -= omega.mean()
    theta = rng.uniform(0, 2 * np.pi, N)

    def f(th):
        z = np.mean(np.exp(1j * th))
        return omega + K * np.abs(z) * np.sin(np.angle(z) - th)

    n_trans, n_avg = int(T_trans / dt), int(T_avg / dt)
    acc = 0.0
    for k in range(n_trans + n_avg):
        k1 = f(theta); k2 = f(theta + 0.5 * dt * k1); k3 = f(theta + 0.5 * dt * k2); k4 = f(theta + dt * k3)
        theta = theta + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if k >= n_trans:
            acc += np.abs(np.mean(np.exp(1j * theta)))
    return acc / n_avg


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    rng = np.random.default_rng(seed)
    N = 600 if quick else 2000
    Ks = np.linspace(0.4, 3.2, 8 if quick else 15)
    T_trans, T_avg = (80.0, 40.0) if quick else (200.0, 100.0)
    r_sim = np.array([simulate_r(K, N, T_trans, T_avg, 0.05, rng) for K in Ks])
    r_th = np.array([r_theory(K) for K in Ks])

    above = Ks >= 1.25 * KC_GAUSS
    below = Ks <= 0.8 * KC_GAUSS
    err_above = float(np.max(np.abs(r_sim[above] - r_th[above])))
    max_below = float(np.max(r_sim[below]))

    # critical coupling recovered from the simulation by inverting the
    # self-consistency curve: K_c estimate = K - (K_theory(r_sim) - K_c)
    def K_of_r(r):  # theoretical coupling that yields order parameter r
        return optimize.brentq(lambda K: r_theory(K) - r, KC_GAUSS * (1 + 1e-9), 50.0)
    kc_est = float(np.median([K - (K_of_r(r) - KC_GAUSS) for K, r in zip(Ks[above], r_sim[above])]))

    checks = [
        Check("max |r_sim - r_theory| for K >= 1.25 K_c", 0.0, err_above, 0.03, "abs"),
        Check("max r below 0.8 K_c (incoherent, O(N^-1/2))", 0.0, max_below, 4.0 / np.sqrt(N), "upper"),
        Check("critical coupling K_c from simulation", KC_GAUSS, kc_est, 0.04, "rel"),
    ]

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4))
    kk = np.linspace(Ks[0], Ks[-1], 300)
    ax.plot(kk, [r_theory(k) for k in kk], "k-", label="self-consistency theory")
    ax.plot(Ks, r_sim, "C0o", label=f"simulation, N={N}")
    ax.axvline(KC_GAUSS, color="C3", lw=0.8, label=r"$K_c=2/(\pi g(0))$")
    ax.set(xlabel="coupling K", ylabel="order parameter r", title="Kuramoto synchronization transition")
    ax.legend()
    fig_name = savefig(fig, outdir, "synchronization")

    return StudyResult(
        name="synchronization",
        law="Kuramoto critical coupling K_c = 2/(pi g(0)) and self-consistent order parameter",
        relevance=("Many nominally identical subsystems with spread natural frequencies (injector "
                   "elements, clustered engines sharing a thrust structure and tank, turbopumps on "
                   "a common feed) lock into a collective mode once coupling exceeds a threshold set "
                   "by their frequency spread. Manufacturing spread is a design variable for "
                   "suppressing coherent oscillation, not only a tolerance."),
        checks=checks,
        figure=fig_name,
        extra={"N": N, "K": Ks.tolist(), "r_sim": r_sim.tolist(), "r_theory": r_th.tolist(), "Kc_est": kc_est},
    )
