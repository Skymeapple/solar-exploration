"""Delayed feedback: thermoacoustic (combustion) instability and the Rayleigh criterion.

Model (Crocco n-tau type, time in units of 1/omega_acoustic)
    x'' + 2 zeta x' + x = beta * x'(t - tau)
x is the acoustic mode amplitude, the right-hand side is unsteady heat release
that responds to the acoustic velocity after a convective/combustion lag tau.

Laws tested
-----------
* Rayleigh criterion: the mode grows when heat release is in phase with the
  acoustic oscillation strongly enough to beat damping. For this model the
  Hopf boundary is exactly  beta * cos(Omega tau) = 2 zeta  at the oscillation
  frequency Omega, and to first order the growth rate is
  sigma ~ (beta cos tau - 2 zeta) / 2.
* The growth rate of a direct time-domain simulation equals the real part of
  the dominant root of the characteristic equation
      s^2 + 2 zeta s + 1 - beta s exp(-s tau) = 0.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from .common import Check, StudyResult, savefig


def dominant_root(zeta: float, beta: float, tau: float) -> complex:
    s = 1j + 0.5 * (beta * np.exp(-1j * tau) - 2 * zeta)
    for _ in range(100):
        e = np.exp(-s * tau)
        F = s * s + 2 * zeta * s + 1 - beta * s * e
        dF = 2 * s + 2 * zeta - beta * e + beta * s * tau * e
        step = F / dF
        s -= step
        if abs(step) < 1e-14:
            break
    return complex(s)


def hopf_boundary(zeta: float, beta: float, k_max: int = 2):
    """Delays where the acoustic-branch root crosses the imaginary axis.

    On the boundary cos(Omega tau)=2zeta/beta and 1-Omega^2 = beta Omega sin(Omega tau).
    """
    c = 2 * zeta / beta
    out = []
    for sgn in (+1, -1):
        sn = sgn * np.sqrt(1 - c * c)
        Om = (-beta * sn + np.sqrt(beta ** 2 * sn ** 2 + 4)) / 2  # positive root of Om^2 + b sn Om - 1 = 0
        phase = np.arctan2(sn, c)
        for k in range(0, k_max + 1):
            tau = (phase + 2 * np.pi * k) / Om
            if tau > 0:
                out.append(float(tau))
    return sorted(out)


def simulate_growth(zeta: float, beta: float, taus: np.ndarray, T: float = 300.0,
                    dt: float = 0.01, fit_from: float = 100.0) -> np.ndarray:
    """Integrate the DDE for many delays at once (RK4, linear history interpolation)."""
    taus = np.asarray(taus, dtype=float)
    n = int(T / dt)
    m = len(taus)
    hist_v = np.zeros((n + 1, m))  # x'(t_k)
    x = np.full(m, 1e-3)
    v = np.zeros(m)
    hist_v[0] = v
    cols = np.arange(m)
    log_e = np.empty((n, m))

    def delayed_v(t):
        q = (t - taus) / dt
        neg = q < 0
        q = np.clip(q, 0, None)
        i0 = np.floor(q).astype(int)
        frac = q - i0
        i1 = np.minimum(i0 + 1, n)
        val = (1 - frac) * hist_v[i0, cols] + frac * hist_v[i1, cols]
        val[neg] = 0.0
        return val

    def rhs(x, v, t):
        return v, -2 * zeta * v - x + beta * delayed_v(t)

    for k in range(n):
        t = k * dt
        # the stage at t+dt reads hist_v[k+1]: use a provisional Euler value
        hist_v[k + 1] = v + dt * (-2 * zeta * v - x + beta * delayed_v(t))
        a1, b1 = rhs(x, v, t)
        a2, b2 = rhs(x + 0.5 * dt * a1, v + 0.5 * dt * b1, t + 0.5 * dt)
        a3, b3 = rhs(x + 0.5 * dt * a2, v + 0.5 * dt * b2, t + 0.5 * dt)
        a4, b4 = rhs(x + dt * a3, v + dt * b3, t + dt)
        x = x + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        v = v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        hist_v[k + 1] = v
        log_e[k] = 0.5 * np.log(x * x + v * v + 1e-300)

    t = (np.arange(n) + 1) * dt
    sel = t >= fit_from
    A = np.vstack([t[sel], np.ones(sel.sum())]).T
    coef, *_ = np.linalg.lstsq(A, log_e[sel], rcond=None)
    return coef[0]


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    zeta, beta = 0.05, 0.2
    taus = np.linspace(0.15, 2 * np.pi + 0.6, 14 if quick else 40)
    sigma_sim = simulate_growth(zeta, beta, taus, T=150.0 if quick else 300.0,
                                fit_from=50.0 if quick else 100.0)
    sigma_exact = np.array([dominant_root(zeta, beta, t).real for t in taus])
    sigma_rayleigh = 0.5 * (beta * np.cos(taus) - 2 * zeta)
    boundaries = hopf_boundary(zeta, beta)

    # sign agreement away from the boundary (margin in growth rate)
    margin = 0.004
    clear = np.abs(sigma_exact) > margin
    sign_ok = np.mean(np.sign(sigma_sim[clear]) == np.sign(sigma_exact[clear]))
    roots = [dominant_root(zeta, beta, t) for t in taus]
    rayleigh_exact = np.array([beta * np.cos(r.imag * t) - 2 * zeta for r, t in zip(roots, taus)])
    rayleigh_exact_ok = np.mean(np.sign(rayleigh_exact) == np.sign(sigma_exact))
    rayleigh_first_order_agreement = float(np.mean(np.sign(sigma_rayleigh[clear]) == np.sign(sigma_exact[clear])))
    first_order_boundaries = [float(np.arccos(2 * zeta / beta)), float(2 * np.pi - np.arccos(2 * zeta / beta))]
    err = float(np.max(np.abs(sigma_sim - sigma_exact)))
    # exactness of the boundary formula: the root at each predicted boundary is neutral
    neutral = max(abs(dominant_root(zeta, beta, tb).real) for tb in boundaries)

    checks = [
        Check("max |sigma_sim - Re s*| (growth rate)", 0.0, err, 2e-3 if quick else 1e-3, "abs"),
        Check("sign agreement, simulation vs characteristic root", 1.0, sign_ok, 0.0, "abs"),
        Check("sign agreement, exact Rayleigh rule beta*cos(Omega*tau) > 2*zeta", 1.0, rayleigh_exact_ok, 0.0, "abs"),
        Check("|Re s*| on predicted Hopf boundary", 0.0, neutral, 1e-9, "abs"),
    ]

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4))
    tt = np.linspace(taus[0], taus[-1], 600)
    ax.plot(tt, [dominant_root(zeta, beta, t).real for t in tt], "k-", lw=1.5, label="dominant characteristic root")
    ax.plot(tt, 0.5 * (beta * np.cos(tt) - 2 * zeta), "C1--", label="Rayleigh first-order estimate")
    ax.plot(taus, sigma_sim, "C0o", ms=4, label="time-domain simulation")
    for tb in boundaries:
        ax.axvline(tb, color="C3", lw=0.7, alpha=0.6)
    ax.axhline(0, color="gray", lw=0.6)
    ax.set(xlabel=r"heat-release delay $\omega\tau$", ylabel=r"growth rate $\sigma/\omega$",
           title=rf"Thermoacoustic instability windows ($\zeta$={zeta}, $\beta$={beta}); red: exact Hopf boundaries")
    ax.legend(fontsize=8)
    fig_name = savefig(fig, outdir, "feedback")

    return StudyResult(
        name="feedback",
        law="Rayleigh criterion for delayed feedback (thermoacoustic instability)",
        relevance=("Combustion instability is the classic failure mode of large staged-combustion "
                   "engines. Stability depends on the phase of heat release relative to acoustics, "
                   "so the design levers are the delay (injector geometry, mixing length) and damping "
                   "(baffles, acoustic cavities), not heat release magnitude alone."),
        checks=checks,
        figure=fig_name,
        extra={"zeta": zeta, "beta": beta, "hopf_boundaries_tau": boundaries,
               "first_order_boundaries_tau": first_order_boundaries,
               "first_order_sign_agreement": rayleigh_first_order_agreement,
               "taus": taus.tolist(), "sigma_sim": sigma_sim.tolist(), "sigma_exact": sigma_exact.tolist()},
    )
