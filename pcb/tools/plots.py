#!/usr/bin/env python3
"""Figures for docs/REPORT.md, drawn from results/*.csv."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES, DOCS = ROOT / "results", ROOT / "docs"
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "lines.linewidth": 2, "legend.frameon": False, "axes.titlesize": 10,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.dpi": 150})


def load(name):
    with open(RES / name) as f:
        r = list(csv.reader(f))
    return r[0], r[1:]


def col(rows, i, f=float):
    return np.array([f(r[i]) for r in rows])


def save(fig, name):
    fig.tight_layout()
    fig.savefig(DOCS / name, facecolor="white")
    plt.close(fig)


def em_lines():
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.3))
    _, r = load("em_stripline.csv")
    conv = [x for x in r if x[0] == "convergence"]
    ax[0].loglog(col(conv, 2), abs(col(conv, 5)), "o-", color=C[0])
    ax[0].set(title="E1 stripline: FEM error vs exact", xlabel="mesh nodes", ylabel="|Z0 error| (relative)")
    _, r = load("em_microstrip.csv")
    u = col(r, 0)
    ax[1].plot(u, col(r, 2), color=C[0], label="Hammerstad-Jensen formula")
    ax[1].plot(u, col(r, 1), "o", color=C[1], ms=6, label="2-D FEM, zero thickness")
    ax[1].plot(u, col(r, 6), "s", color=C[2], ms=5, label="2-D FEM, 35 um copper")
    _, t = load("em_microstrip_3way.csv")
    ax[1].plot([1.8], [float(t[0][1])], "D", color=C[3], ms=7, label="3-D FDTD (w/h = 1.8)")
    ax[1].set(title="E2 microstrip impedance", xlabel="w / h", ylabel="Z0 (ohm)")
    ax[1].legend()
    _, r = load("em_crosstalk_matrix.csv")
    for k, (kind, c) in enumerate((("microstrip", C[0]), ("stripline", C[1]))):
        rr = [x for x in r if x[0] == kind]
        ax[2].semilogy(col(rr, 1), col(rr, 8) * 100, "o-", color=c, label=f"{kind}: near end")
        if kind == "microstrip":
            ax[2].semilogy(col(rr, 1), abs(col(rr, 9)) * 50 / 100 * 100, "s--", color=C[2],
                           label="microstrip: far end (50 mm, 100 ps)")
    ax[2].set(title="E3 crosstalk vs spacing", xlabel="edge spacing / trace width", ylabel="crosstalk (% of signal)")
    ax[2].legend(fontsize=8, loc="lower left")
    save(fig, "em_lines.png")


def em_crosstalk():
    _, r = load("em_crosstalk_waveforms.csv")
    t = col(r, 0)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
    ax[0].plot(t, col(r, 2) * 1e3, color=C[0], label="near end")
    ax[0].plot(t, col(r, 3) * 1e3, color=C[1], label="far end")
    ax[0].set(title="Microstrip pair (spacing = 2 w)", xlabel="time (ns)", ylabel="victim voltage (mV), 0.5 V aggressor")
    ax[1].plot(t, col(r, 4) * 1e3, color=C[0], label="near end")
    ax[1].plot(t, col(r, 5) * 1e3, color=C[1], label="far end")
    ax[1].set(title="Stripline pair (spacing = 2 w)", xlabel="time (ns)")
    for a in ax:
        a.legend()
    save(fig, "em_crosstalk.png")


def em_planes():
    _, r = load("em_plane_impedance.csv")
    _, m = load("em_plane_modes.csv")
    fig, ax = plt.subplots(figsize=(8, 3.4))
    f = col(r, 0)
    ax.semilogy(f, col(r, 1), color=C[0], label="openEMS, ideal open edges (magnetic wall)")
    ax.semilogy(f, col(r, 2), color=C[1], label="openEMS, real edges in air")
    ax.semilogy(f, col(r, 3), color=C[2], lw=1.3, ls="--", label="ngspice L-C grid")
    for x in m:
        ax.axvline(float(x[1]), color=MUTED, lw=0.8, ls=":")
        ax.text(float(x[1]), ax.get_ylim()[1], f" {x[0]}", va="top", fontsize=8, color=MUTED)
    ax.set(title="E4 plane-pair impedance at the port; dotted: exact cavity modes", xlabel="frequency (GHz)", ylabel="|Z| (ohm)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=8)
    save(fig, "em_planes.png")


def em_return():
    h, r = load("em_return_path_sparams.csv")
    f = col(r, 0)
    names = ["solid plane", "slot", "bridge 3 mm away", "bridge 1 mm away", "bridge 0.3 mm away"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
    for k, n in enumerate(names):
        ax[0].plot(f, col(r, 1 + 2 * k), color=C[k], label=n)
        ax[1].plot(f, col(r, 2 + 2 * k), color=C[k], label=n)
    ax[0].set(title="E5 reflection |S11|", xlabel="frequency (GHz)", ylabel="dB", ylim=(-60, 0))
    ax[1].set(title="E5 transmission |S21|", xlabel="frequency (GHz)", ylabel="dB", ylim=(-4, 0.2))
    ax[1].legend(loc="lower left")
    save(fig, "em_return_path.png")


def em_pdn():
    h, r = load("em_pdn_curves.csv")
    f = col(r, 0)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for k in range(1, len(h)):
        ax.loglog(f, col(r, k), color=C[k - 1], label=h[k])
    ax.axhline(0.1, color=INK, lw=1, ls="--")
    ax.text(1.2e3, 0.105, "target 0.1 ohm", va="bottom", fontsize=8)
    ax.axvspan(1e4, 2e8, color="#f3f3f3", zorder=0)
    ax.set(title="E6 supply impedance at the IC; shaded: band the board must cover", xlabel="frequency (Hz)", ylabel="|Z| (ohm)",
           ylim=(1e-3, 20))
    ax.legend(fontsize=8, loc="upper center", ncol=2)
    save(fig, "em_pdn.png")


def th_spreading():
    h, r = load("th_spreading_profiles.csv")
    x = col(r, 0)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
    for k, n in enumerate(("2-layer, no planes", "4-layer, 2 planes", "6-layer, 4 planes")):
        ax[0].semilogy(x, col(r, 1 + 2 * k), color=C[k], label=f"{n}: FEM")
        ax[0].semilogy(x, col(r, 2 + 2 * k), color=C[k], ls="--", lw=1.2)
    ax[0].plot([], [], color=MUTED, ls="--", lw=1.2, label="thin-plate theory")
    ax[0].axvline(5, color=MUTED, lw=0.8, ls=":")
    ax[0].set(title="T2 rise on the heated face, 2 W on a 10 mm disc", xlabel="radius (mm)", ylabel="temperature rise (K)")
    ax[0].legend(fontsize=8)
    _, t = load("th_trace_ipc.csv")
    for k, dT in enumerate(("10", "30")):
        tt = [q for q in t if float(q[1]) == float(dT)]
        ax[1].semilogx(col(tt, 0), col(tt, 6), "o-", color=C[k], label=f"bare board, chart rise {dT} K")
        ax[1].semilogx(col(tt, 0), col(tt, 7), "s--", color=C[k], lw=1.3, label=f"with planes, chart rise {dT} K")
    ax[1].axhline(1, color=INK, lw=1)
    ax[1].set(title="T3 FEM rise / IPC-2221 chart rise at the chart current", xlabel="trace width (mm), 35 um copper", ylabel="ratio")
    ax[1].set_xticks([0.25, 0.5, 1, 2, 5], ["0.25", "0.5", "1", "2", "5"])
    ax[1].minorticks_off()
    ax[1].legend(fontsize=8)
    save(fig, "th_spreading_trace.png")


def th_et():
    _, r = load("th_electrothermal.csv")
    names = [x[0] for x in r]
    y = np.arange(len(names))[::-1]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for k, (ci, lab) in enumerate(((2, "model v1: one temperature (rejected)"), (3, "model v2: two temperatures"), (4, "3-D reference"))):
        v = col(r, ci)
        ax.barh(y + (1 - k) * 0.27, v, height=0.24, color=C[k], label=lab)
        for yy, vv in zip(y, v):
            ax.text(vv + 1.5, yy + (1 - k) * 0.27, f"{vv:.0f}", va="center", fontsize=7.5, color=MUTED)
    ax.set_yticks(y, names)
    ax.grid(axis="y", visible=False)
    ax.set(title="T4 peak copper temperature rise at 8 A", xlabel="rise above ambient (K)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=3)
    save(fig, "th_electrothermal.png")


def th_vias():
    _, r = load("th_via_board.csv")
    names = [x[0] for x in r]
    y = np.arange(len(names))[::-1]
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.4), gridspec_kw=dict(width_ratios=[1.3, 1]))
    v = col(r, 1)
    ax[0].barh(y, v, height=0.6, color=C[0])
    for yy, vv in zip(y, v):
        ax[0].text(vv + 1, yy, f"{vv:.0f} K", va="center", fontsize=8, color=MUTED)
    ax[0].set_yticks(y, names)
    ax[0].grid(axis="y", visible=False)
    ax[0].set(title="T5 pad temperature rise, 2 W on a 5 x 5 mm pad", xlabel="rise above ambient (K)")
    _, s = load("th_transient_slab.csv")
    _, b = load("th_transient_board.csv")
    ax[1].plot(col(b, 0), col(b, 1), color=C[0], label="pad")
    ax[1].plot(col(b, 0), col(b, 2), color=C[1], label="board rim")
    ax[1].set(title="T6 response to switching 2 W on (case F)", xlabel="time (s)", ylabel="rise (K)")
    ax[1].legend()
    save(fig, "th_vias_transient.png")


if __name__ == "__main__":
    for fn in (em_lines, em_crosstalk, em_planes, em_return, em_pdn, th_spreading, th_et, th_vias):
        fn()
        print("wrote", fn.__name__)
