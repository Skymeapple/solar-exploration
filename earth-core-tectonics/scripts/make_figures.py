#!/usr/bin/env python3
"""Build all figures from the reduced data in results/ (no raw simulation output needed)."""
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
# categorical slots (fixed order): one colour per core condition
CORE = {"ins": ("#257de0", "insulating CMB (no core heat)"),
        "T0.8": ("#f47230", "T_cmb = 0.8"),
        "T0.9": ("#00b894", "T_cmb = 0.9"),
        "T1.0": ("#f2a600", "T_cmb = 1.0"),
        "T1.1": ("#ee7fac", "T_cmb = 1.1")}
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "lines.linewidth": 2, "lines.markersize": 7, "savefig.dpi": 200,
                     "figure.facecolor": "white", "axes.titlesize": 10.5, "axes.titleweight": "bold",
                     "axes.titlelocation": "left"})


def load(name):
    with open(os.path.join(RES, name)) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except ValueError:
                pass
    return rows


def sel(rows, **kw):
    out = [r for r in rows if all(r[k] == v for k, v in kw.items())]
    return sorted(out, key=lambda r: r["sigma_y"])


def fig_regimes(rows):
    """Surface mobility and CMB heat flow versus yield stress, one line per core condition."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    panels = [("M", "surface mobility  M = v_surface / v_rms", "Do plates move?"),
              ("vsurf", "surface (plate) speed", "How fast?"),
              ("q_cmb", "heat flow core -> mantle", "How much heat leaves the core?")]
    for ax, (key, ylabel, title) in zip(axes, panels):
        for core, (colr, label) in CORE.items():
            lo = sel(rows, core=core, H=3.0, ref=4.0, ic="hot")
            hi = sel(rows, core=core, H=3.0, ref=5.0, ic="hot")
            if lo:
                ax.plot([r["sigma_y"] for r in lo], [r[key] for r in lo], "-o", color=colr, mfc="white",
                        mew=1.6, label=label)
                if key != "M":   # direct labels where the lines separate; the legend covers panel 1
                    ax.annotate(label.replace(" (no core heat)", ""), (lo[0]["sigma_y"], lo[0][key]),
                                xytext=(-4, 7), textcoords="offset points", fontsize=8.5, color=INK, ha="left")
            if hi:
                ax.plot([r["sigma_y"] for r in hi], [r[key] for r in hi], "D", color=colr, mec="white", mew=1.2,
                        ms=8, zorder=5)
        ax.set_xlabel("yield stress  sigma_y  (lithosphere strength)")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.set_xscale("log")
        ax.set_xticks([0.5, 1, 2, 3, 4, 6, 8]); ax.set_xticklabels(["0.5", "1", "2", "3", "4", "6", "8"])
        ax.minorticks_off()
    axes[2].axhline(0, color=MUTED, lw=1)
    h = [plt.Line2D([], [], color=c, marker="o", mfc="white", mew=1.6, label=l) for c, l in CORE.values()]
    h += [plt.Line2D([], [], color=MUTED, marker="o", mfc="white", ls="", label="16x16 Q2 cells (sweep)"),
          plt.Line2D([], [], color=MUTED, marker="D", mec="white", ls="", label="32x32 Q2 cells (check)")]
    fig.legend(handles=h, loc="lower center", ncol=7, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(FIG, "fig1_regimes.png"))
    plt.close(fig)


def fig_core_supply(rows):
    """Mobile-lid state (sigma_y = 1) as a function of what the core supplies."""
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
    keys = [("vsurf", "plate speed"), ("q_top", "surface heat flow"), ("q_cmb", "core heat flow"),
            ("Tavg", "mean mantle temperature")]
    cores = [c for c in CORE if sel(rows, core=c, H=3.0, sigma_y=1.0, ic="hot")]
    for ax, (key, title) in zip(axes, keys):
        for i, core in enumerate(cores):
            rr = sel(rows, core=core, H=3.0, sigma_y=1.0, ic="hot")
            r = max(rr, key=lambda r: r["ref"])         # finest available resolution
            ax.bar(i, r[key], width=0.6, color=CORE[core][0])
            ax.text(i, r[key], f"{r[key]:.3g}", ha="center", va="bottom", fontsize=9)
        ax.set_xticks(range(len(cores)))
        ax.set_xticklabels([c.replace("ins", "insul.").replace("T", "T=") for c in cores])
        ax.set_title(title)
        ax.grid(axis="x", visible=False)
    fig.suptitle("Plate-like (mobile-lid) regime, sigma_y = 1: effect of the core boundary condition",
                 x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig2_core_supply.png"))
    plt.close(fig)


def fig_fields():
    """Temperature fields and surface velocity for mobile vs stagnant lid, with/without core heat."""
    cases = [("ins_H3_sy1_r5", "no core heat, plates (sigma_y=1)"),
             ("T1.0_H3_sy1_r5", "core T=1.0, plates (sigma_y=1)"),
             ("T1.0_H3_sy4_r5", "core T=1.0, stagnant lid (sigma_y=4)")]
    cases = [(n, t) for n, t in cases if os.path.exists(os.path.join(RES, "snapshots", n + ".npz"))]
    if not cases:
        return
    fig, axes = plt.subplots(2, len(cases), figsize=(4.1 * len(cases), 5.6),
                             gridspec_kw={"height_ratios": [1, 3.2]}, squeeze=False)
    vmax = 0
    data = []
    for n, _ in cases:
        d = np.load(os.path.join(RES, "snapshots", n + ".npz"))
        top = d["z"] > 1 - 1e-6
        o = np.argsort(d["x"][top])
        data.append((d, d["x"][top][o], d["vx"][top][o]))
        vmax = max(vmax, abs(d["vx"][top]).max())
    for j, ((n, title), (d, xs, vs)) in enumerate(zip(cases, data)):
        a = axes[0, j]
        a.plot(xs, vs, color=INK)
        a.axhline(0, color=MUTED, lw=0.8)
        a.set_ylim(-1.1 * vmax, 1.1 * vmax)
        a.set_xlim(0, 1)
        a.set_title(title, fontsize=9.5)
        a.set_xticklabels([])
        if j == 0:
            a.set_ylabel("surface velocity")
        b = axes[1, j]
        tri = mtri.Triangulation(d["x"], d["z"])
        im = b.tricontourf(tri, d["T"], levels=np.linspace(0, 1.0, 21), cmap="Oranges", extend="max")
        s = slice(None, None, max(1, len(d["x"]) // 400))
        b.quiver(d["x"][s], d["z"][s], d["vx"][s], d["vz"][s], color=INK, alpha=0.55, width=0.004)
        b.set_aspect("equal"); b.set_xlim(0, 1); b.set_ylim(0, 1); b.grid(False)
        b.set_xlabel("x")
        if j == 0:
            b.set_ylabel("height above CMB")
    cb = fig.colorbar(im, ax=axes[1, :].tolist(), shrink=0.8, pad=0.02)
    cb.set_label("temperature")
    fig.savefig(os.path.join(FIG, "fig3_fields.png"), bbox_inches="tight")
    plt.close(fig)


def fig_core(core):
    """Core: lateral temperature contrast needed to carry the heat, vs flow speed."""
    homog = [r for r in core if r["name"].startswith("f_")]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4))
    ax = axes[0]
    x = np.array([r["Re"] for r in homog])
    y = np.array([r["dT_mid"] / r["Fc_mid"] for r in homog])
    ax.loglog(x, y, "o", color="#257de0", mec="white", mew=1.2, ms=9, label="MagIC runs")
    C = np.exp(np.mean(np.log(y * x)))
    xx = np.array([x.min() * 0.7, x.max() * 1.4])
    ax.loglog(xx, C / xx, "-", color=MUTED, lw=1.5, label=f"dT / F_conv = {C:.1f} / Pe")
    ax.set_xlabel("Peclet number of the flow  Pe = U d / kappa")
    ax.set_ylabel("lateral dT / convective heat flux")
    ax.set_title("Faster flow needs less temperature contrast")
    ax.legend(frameon=False)
    ax = axes[1]
    ax.semilogx(x, [r["dT_cmb"] / r["dT_mid"] for r in homog], "o", color="#257de0", mec="white", mew=1.2, ms=9)
    ax.set_ylim(0, 1.5)
    ax.set_xlabel("Peclet number  Pe")
    ax.set_ylabel("dT at CMB / dT at mid shell")
    ax.set_title("CMB contrast is comparable to interior contrast")
    for a in axes:
        a.set_xticks([20, 50, 100, 200]); a.set_xticklabels(["20", "50", "100", "200"]); a.minorticks_off()
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig4_core_scaling.png"))
    plt.close(fig)


def fig_core_maps():
    names = [("f_ra4e5", "homogeneous CMB heat flux"), ("h_ra4e5_q1.0", "mantle-imposed Y22 heat-flux pattern")]
    names = [(n, t) for n, t in names if os.path.exists(os.path.join(RES, "core_maps", n + ".npz"))]
    if len(names) < 2:
        return
    fig, axes = plt.subplots(3, 2, figsize=(11, 7.2), sharex=True, sharey=True)
    rows = [("q", "CMB heat flux (out of core)", "Oranges", None),
            ("T", "CMB temperature anomaly", "RdBu_r", "sym"),
            ("ur", "radial flow 0.1 d below CMB", "RdBu_r", "sym")]
    for j, (n, title) in enumerate(names):
        d = np.load(os.path.join(RES, "core_maps", n + ".npz"))
        lon, lat = np.degrees(d["phi"]), 90 - np.degrees(d["theta"])
        for i, (key, lab, cmap, mode) in enumerate(rows):
            f = d[key].T.copy()
            if key == "T":
                f -= (f * np.cos(np.radians(lat))[:, None]).sum() / (np.cos(np.radians(lat)).sum() * f.shape[1])
            if mode == "sym":
                v = np.abs(f).max(); kw = dict(vmin=-v, vmax=v)
            else:
                kw = {}
            im = axes[i, j].pcolormesh(lon, lat, f, cmap=cmap, shading="auto", **kw)
            axes[i, j].grid(False)
            axes[i, j].set_title(f"{lab} - {title}" if i == 0 else lab, fontsize=9.5)
            fig.colorbar(im, ax=axes[i, j], pad=0.01, fraction=0.035)
    for a in axes[-1]:
        a.set_xlabel("longitude (deg)")
    for a in axes[:, 0]:
        a.set_ylabel("latitude (deg)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig5_core_maps.png"))
    plt.close(fig)


def fig_timeseries():
    """Mobility time series of the fine-resolution runs: steady plates, episodic overturn, stagnant lid."""
    cases = [("T1.0_H3_sy1_r5", "#257de0", "sigma_y = 1"), ("T1.0_H3_sy2_r5", "#f47230", "sigma_y = 2"),
             ("T1.0_H3_sy3_r5", "#00b894", "sigma_y = 3"), ("T1.0_H3_sy4_r5", "#f2a600", "sigma_y = 4")]
    cases = [c for c in cases if os.path.exists(os.path.join(RES, "snapshots", c[0] + ".npz"))]
    if not cases:
        return
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for n, colr, lab in cases:
        d = np.load(os.path.join(RES, "snapshots", n + ".npz"))
        k = d["t"] > 0.01
        axes[0].plot(d["t"][k], (d["vsurf"] / d["vrms"])[k], color=colr, label=lab)
        axes[1].plot(d["t"][k], d["q_cmb"][k], color=colr, label=lab)
    axes[0].set_ylabel("surface mobility M"); axes[1].set_ylabel("heat flow core -> mantle")
    axes[0].set_title("Plates, episodic overturn, stagnant lid (core T = 1.0, 32x32)")
    axes[1].set_title("Core cooling follows the tectonic regime")
    for a in axes:
        a.set_xlabel("time (diffusion times)")
        a.set_xlim(0, None)
    axes[1].legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig6_timeseries.png"))
    plt.close(fig)


if __name__ == "__main__":
    rows = load("mantle_sweep.csv")
    fig_regimes(rows)
    fig_core_supply(rows)
    fig_fields()
    fig_timeseries()
    if os.path.exists(os.path.join(RES, "core_runs.csv")):
        fig_core(load("core_runs.csv"))
        fig_core_maps()
    print("figures written to", os.path.abspath(FIG))
