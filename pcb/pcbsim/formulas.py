"""Closed-form references: exact solutions where they exist, standard design formulas otherwise."""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ellipk, i0, i1, k0, k1

from .tools import C0, MU0, EPS0

ETA0 = MU0 * C0


def stripline_z0_exact(w, b, er):
    """Zero-thickness centred stripline between planes b apart (Cohn 1954, conformal mapping)."""
    k = 1.0 / np.cosh(np.pi * w / (2 * b))
    kp = np.tanh(np.pi * w / (2 * b))
    return ETA0 / (4 * np.sqrt(er)) * ellipk(k ** 2) / ellipk(kp ** 2)


def microstrip_hj(w, h, er):
    """Hammerstad-Jensen (1980) zero-thickness microstrip: returns (Z0, eps_eff)."""
    u = w / h
    f = 6 + (2 * np.pi - 6) * np.exp(-(30.666 / u) ** 0.7528)
    z01 = ETA0 / (2 * np.pi) * np.log(f / u + np.sqrt(1 + (2 / u) ** 2))
    a = 1 + np.log((u ** 4 + (u / 52) ** 2) / (u ** 4 + 0.432)) / 49 + np.log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)
    return z01 / np.sqrt(ee), ee


def plane_cavity_modes(a, b, er, nmax=4):
    """Resonances of a rectangular plane pair with open (magnetic-wall) edges, sorted [Hz]."""
    out = []
    for m in range(nmax + 1):
        for n in range(nmax + 1):
            if m + n:
                out.append((C0 / (2 * np.sqrt(er)) * np.hypot(m / a, n / b), m, n))
    return sorted(out)


def ipc2221_current(dT, area_m2, external=True):
    """IPC-2221 trace current [A] for a temperature rise dT [K]; area in m^2 (chart fit in mil^2)."""
    k = 0.048 if external else 0.024
    mil2 = area_m2 / (25.4e-6) ** 2
    return k * dT ** 0.44 * mil2 ** 0.725


def ipc2221_rise(current, area_m2, external=True):
    k = 0.048 if external else 0.024
    mil2 = area_m2 / (25.4e-6) ** 2
    return (current / (k * mil2 ** 0.725)) ** (1 / 0.44)


def plate_disc_source(r, Q, a, R, G, h_sum):
    """Thin circular plate (sheet conductance G = sum k*t [W/K]) losing heat from both faces
    (h_sum = h_top + h_bottom), heated uniformly over r < a with total power Q, insulated rim R.
    Exact solution of the fin equation: rise above ambient at radius r."""
    m = np.sqrt(h_sum / G)
    qpp = Q / (np.pi * a ** 2)
    # unknowns A (inner I0), B, C (outer I0, K0)
    M = np.array([[i0(m * a), -i0(m * a), -k0(m * a)],
                  [i1(m * a), -i1(m * a), k1(m * a)],
                  [0.0, i1(m * R), -k1(m * R)]])
    A, B, C = np.linalg.solve(M, [-qpp / h_sum, 0.0, 0.0])
    r = np.asarray(r, float)
    return np.where(r < a, qpp / h_sum + A * i0(m * r), B * i0(m * r) + C * k0(m * r))


def slab_heating_transient(x, t, q, k, rhoc, L, h, nterms=40):
    """Slab -L<x<L with uniform heating q [W/m^3] switched on at t=0, convection h on both faces.
    Exact eigenfunction series for the temperature rise."""
    bi = h * L / k
    alpha = k / rhoc
    steady = lambda xx: q * L / h + q * (L ** 2 - xx ** 2) / (2 * k)
    tot = steady(x)
    for n in range(nterms):
        z = brentq(lambda z: z * np.tan(z) - bi, n * np.pi + 1e-9, n * np.pi + np.pi / 2 - 1e-9)
        num = quad(lambda xx: steady(xx) * np.cos(z * xx / L), 0, L)[0]
        den = quad(lambda xx: np.cos(z * xx / L) ** 2, 0, L)[0]
        tot = tot - num / den * np.cos(z * x / L) * np.exp(-z ** 2 * alpha * t / L ** 2)
    return tot
