#!/usr/bin/env python3
"""Print the code-verification table from the stored benchmark output."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from aspect_stats import read_statistics, col

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "verification")


def last(name):
    c = read_statistics(os.path.join(V, name))
    return {"t": col(c, "Time (seconds)")[-1], "vrms": col(c, "RMS velocity (m/s)")[-1],
            "Tavg": col(c, "Average temperature")[-1],
            "q_top": col(c, "Outward heat flux through", '"top"')[-1],
            "q_bot": -col(c, "Outward heat flux through", '"bottom"')[-1],
            "vsurf": col(c, "RMS velocity on boundary", '"top"')[-1] if any("RMS velocity on boundary" in k for k in c) else np.nan,
            "err": col(c, "Error")[-1] if "Error" in c else np.nan}


def row(label, got, ref):
    print(f"| {label} | {got:.4f} | {ref:.4f} | {100 * (got - ref) / ref:+.2f} % |")


print("| quantity | this study | reference | deviation |\n|---|---|---|---|")
# Blankenbach et al. (1989); reference values as shipped with ASPECT (benchmarks/blankenbach)
for case, nu, vr in (("1a", 4.884409, 42.864947), ("1b", 10.534095, 193.21454)):
    for r, n in ((4, 16), (5, 32)):
        s = last(f"blankenbach_{case}_r{r}.statistics")
        row(f"Blankenbach {case}, {n}x{n}: v_rms", s["vrms"], vr)
        row(f"Blankenbach {case}, {n}x{n}: Nu (top)", s["q_top"], nu)
# Christensen et al. (2001) case 0
ek = np.loadtxt(os.path.join(V, "magic_case0_e_kin.txt"))
ro, ri = 1 / 0.65, 0.35 / 0.65
vol = 4 * np.pi / 3 * (ro**3 - ri**3)
row("Christensen case 0 (MagIC): kinetic energy density", (ek[-1, 1] + ek[-1, 2]) / vol, 58.348)
# Tosi et al. (2015) case 4, community mean values quoted from memory of the paper (see README caveat)
s = last("tosi_c4_r5.statistics")
row("Tosi case 4, 32x32, patched plugin: <T>", s["Tavg"], 0.5275)
row("Tosi case 4, 32x32, patched plugin: Nu (top)", s["q_top"], 6.615)
row("Tosi case 4, 32x32, patched plugin: v_rms", s["vrms"], 79.09)
print(f"\nTosi case 4 mechanical-energy mismatch (dissipation vs buoyancy work): {s['err']:.4f}")
print(f"Tosi case 4 top/bottom heat-flow mismatch: {abs(s['q_top'] - s['q_bot']) / s['q_top']:.4f}")


def at(name, t0):
    c = read_statistics(os.path.join(V, name))
    t = col(c, "Time (seconds)")
    return np.interp(t0, t, col(c, "Average temperature")), np.interp(t0, t, col(c, "RMS velocity (m/s)"))


t0 = 0.08
print(f"\nDepth-dependence check at the same model time t = {t0} (input: Tosi case 4, d_eta_z = 10):")
for label, f in (("stock plugin, case-4 input", "tosi_c4stock_r5.statistics"),
                 ("patched plugin, case-2 input (no depth dependence)", "tosi_c2_r5.statistics"),
                 ("patched plugin, case-4 input", "tosi_c4_r5.statistics")):
    T, v = at(f, t0)
    print(f"  {label:52s} <T> = {T:.4f}  v_rms = {v:.2f}")
