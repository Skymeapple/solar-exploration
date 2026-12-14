"""Deterministic chaos: universality of period doubling and Lyapunov exponents.

Laws tested
-----------
* Feigenbaum universality: successive superstable parameters R_n of a
  unimodal map converge geometrically, (R_{n-1}-R_{n-2})/(R_n-R_{n-1}) -> delta
  = 4.669201609..., and the cycle widths shrink by alpha = 2.502907875...
* The Lyapunov exponent of the fully chaotic logistic map (r = 4) is ln 2
  exactly (it is conjugate to the tent map).
* The Lorenz system (sigma=10, rho=28, beta=8/3) has largest Lyapunov
  exponent ~0.9056 (high-precision literature value).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from .common import Check, StudyResult, savefig

FEIGENBAUM_DELTA = 4.669201609102990
FEIGENBAUM_ALPHA = 2.502907875095892
LORENZ_LAMBDA1 = 0.9056


def _orbit_and_derivative(r: float, n_iter: int):
    x, dx = 0.5, 0.0
    for _ in range(n_iter):
        dx = x * (1.0 - x) + r * (1.0 - 2.0 * x) * dx
        x = r * x * (1.0 - x)
    return x, dx


def superstable_parameters(n_max: int = 12) -> list[float]:
    """R_n such that x=1/2 lies on a superstable 2^n cycle (Newton's method)."""
    R = [2.0, 1.0 + math.sqrt(5.0)]
    delta = 4.7
    for n in range(2, n_max + 1):
        r = R[-1] + (R[-1] - R[-2]) / delta
        for _ in range(60):
            x, dx = _orbit_and_derivative(r, 2 ** n)
            step = (x - 0.5) / dx
            r -= step
            if abs(step) < 1e-15:
                break
        R.append(r)
        delta = (R[-2] - R[-3]) / (R[-1] - R[-2])
    return R


def feigenbaum_constants(n_max: int = 12):
    R = superstable_parameters(n_max)
    deltas = [(R[i - 1] - R[i - 2]) / (R[i] - R[i - 1]) for i in range(2, len(R))]
    d = []  # distance from x=1/2 to its nearest cycle neighbour f^{2^{n-1}}(1/2)
    for n in range(1, len(R)):
        r, x = R[n], 0.5
        for _ in range(2 ** (n - 1)):
            x = r * x * (1.0 - x)
        d.append(x - 0.5)
    alphas = [-d[i] / d[i + 1] for i in range(len(d) - 1)]
    return R, deltas, alphas


def logistic_lyapunov(r: float, n: int = 200_000, x0: float = 0.1234567, burn: int = 1000) -> float:
    x = x0
    for _ in range(burn):
        x = r * x * (1.0 - x)
    acc = 0.0
    for _ in range(n):
        acc += math.log(abs(r * (1.0 - 2.0 * x)) + 1e-300)
        x = r * x * (1.0 - x)
    return acc / n


def lorenz_lyapunov(T: float = 500.0, dt: float = 0.005, burn: float = 20.0,
                    sigma: float = 10.0, rho: float = 28.0, beta: float = 8.0 / 3.0) -> float:
    """Largest Lyapunov exponent by Benettin's tangent-vector method (RK4)."""
    def f(s):
        x, y, z, u, v, w = s
        return np.array([
            sigma * (y - x), x * (rho - z) - y, x * y - beta * z,
            sigma * (v - u), (rho - z) * u - v - x * w, y * u + x * v - beta * w,
        ])

    s = np.array([1.0, 1.0, 1.0, 1.0, 0.0, 0.0])
    acc, t, steps_per_renorm = 0.0, 0.0, 20
    n_burn, n_total = int(burn / dt), int((burn + T) / dt)
    for i in range(n_total):
        k1 = f(s); k2 = f(s + 0.5 * dt * k1); k3 = f(s + 0.5 * dt * k2); k4 = f(s + dt * k3)
        s = s + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        if (i + 1) % steps_per_renorm == 0:
            norm = np.linalg.norm(s[3:])
            s[3:] /= norm
            if i >= n_burn:
                acc += math.log(norm)
                t += steps_per_renorm * dt
    return acc / t


def run(outdir: Path | None = None, quick: bool = False, seed: int = 0) -> StudyResult:
    n_max = 9 if quick else 12
    R, deltas, alphas = feigenbaum_constants(n_max)
    lam_log = logistic_lyapunov(4.0, n=50_000 if quick else 400_000)
    lam_lor = lorenz_lyapunov(T=100.0 if quick else 600.0)

    checks = [
        Check("Feigenbaum delta (last ratio)", FEIGENBAUM_DELTA, deltas[-1],
              1e-3 if quick else 1e-5, "rel"),
        Check("Feigenbaum alpha (last ratio)", FEIGENBAUM_ALPHA, alphas[-1],
              5e-3 if quick else 1e-4, "rel"),
        Check("Lyapunov exponent, logistic r=4", math.log(2.0), lam_log, 0.01, "abs"),
        Check("Largest Lyapunov exponent, Lorenz", LORENZ_LAMBDA1, lam_lor,
              0.08 if quick else 0.03, "rel"),
    ]

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    rs = np.linspace(2.8, 4.0, 1200 if not quick else 300)
    x = np.full_like(rs, 0.5)
    for _ in range(600):
        x = rs * x * (1 - x)
    pts_r, pts_x = [], []
    for _ in range(150):
        x = rs * x * (1 - x)
        pts_r.append(rs.copy()); pts_x.append(x.copy())
    axes[0].plot(np.concatenate(pts_r), np.concatenate(pts_x), ",k", alpha=0.3)
    for r in R[1:6]:
        axes[0].axvline(r, color="C3", lw=0.6, alpha=0.6)
    axes[0].set(xlabel="r", ylabel="x*", title="Logistic map: period doubling (red: superstable $R_n$)")
    axes[1].semilogy(range(2, len(deltas) + 2), np.abs(np.array(deltas) - FEIGENBAUM_DELTA), "o-", label=r"$|\delta_n-\delta|$")
    axes[1].semilogy(range(2, len(alphas) + 2), np.abs(np.array(alphas) - FEIGENBAUM_ALPHA), "s-", label=r"$|\alpha_n-\alpha|$")
    axes[1].set(xlabel="n", title="Convergence to the universal constants")
    axes[1].legend()
    fig_name = savefig(fig, outdir, "chaos")

    return StudyResult(
        name="chaos",
        law="Period-doubling universality (Feigenbaum) and exponential divergence (Lyapunov)",
        relevance=("Turbopump rotordynamics, feed-system oscillations and turbulent combustion are "
                   "nonlinear; Lyapunov time bounds how far ahead any digital twin can predict "
                   "a trajectory, as opposed to statistics, once a regime is chaotic."),
        checks=checks,
        figure=fig_name,
        extra={"R_n": R, "delta_n": deltas, "alpha_n": alphas,
               "lyapunov_logistic": lam_log, "lyapunov_lorenz": lam_lor,
               "lorenz_lyapunov_time": 1.0 / lam_lor},
    )
