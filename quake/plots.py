"""Figures for docs/. Static PNGs; colours are the first three slots of a colour-blind-validated palette."""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.ticker

B, O, A, INK, MUTE = "#257de0", "#f47230", "#00b894", "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTE,
                     "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": MUTE, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.titlesize": 9.5, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "legend.frameon": False, "figure.dpi": 200, "savefig.bbox": "tight"})

def fig_obs():
    g = pd.read_csv("data/structure_grid.csv"); cat = pd.read_csv("data/catalog_la.csv.gz"); t = pd.read_csv("results/obs_tiles.csv")
    z = pd.read_csv("results/obs_by_z25.csv"); bd = pd.read_csv("results/obs_b_by_depth.csv")
    fig = plt.figure(figsize=(11, 7.2)); gs = fig.add_gridspec(2, 3, height_ratios=[1.25, 1], hspace=0.38, wspace=0.3)
    ax = fig.add_subplot(gs[0, :2])
    lats, lons = np.sort(g.lat.unique()), np.sort(g.lon.unique())
    Z = g.sort_values(["lat", "lon"]).z25.values.reshape(len(lats), len(lons))
    im = ax.pcolormesh(lons, lats, Z, cmap="Blues", vmin=0, vmax=8, shading="auto", rasterized=True)
    m3 = cat[cat.mag >= 3.0]
    ax.scatter(m3.lon, m3.lat, s=(m3.mag - 2.2) ** 2 * 3, facecolor="none", edgecolor=O, linewidth=0.5)
    for _, r in t.iterrows():
        ax.text(r.lon, r.lat, f"{r.d95:.0f}", ha="center", va="center", fontsize=8, color=INK,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=MUTE, lw=0.4, alpha=0.85))
    ax.set_aspect(1 / np.cos(np.radians(34))); ax.grid(False)
    ax.set_title("Sediment thickness (CVM-S4), M ≥ 3 earthquakes 1981–2025 (circles)\nand base of seismicity D95 in km per tile (boxes)")
    ax.set_xticks(np.arange(-119.0, -117.1, 0.5))
    ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
    fig.colorbar(im, ax=ax, shrink=0.8, label="sediment thickness, km", pad=0.02)
    ax = fig.add_subplot(gs[0, 2])
    ax.scatter(t.z25, t.d95, s=30, color=B, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_xlabel("mean sediment thickness in tile, km"); ax.set_ylabel("base of seismicity D95, km"); ax.invert_yaxis()
    ax.set_title("Seismicity reaches deeper\nunder sediment")
    ax = fig.add_subplot(gs[1, 0])
    x = np.arange(len(z))
    ax.errorbar(x, z.d95, yerr=2 * z.d95_se, fmt="o", color=B, ms=5, capsize=2)
    ax.set_xticks(x); ax.set_xticklabels(z.bin, rotation=0); ax.invert_yaxis()
    ax.set_xlabel("sediment thickness class, km"); ax.set_ylabel("D95, km"); ax.set_title("Base of seismicity by sediment class (±2 SE)")
    ax = fig.add_subplot(gs[1, 1])
    ax.errorbar(x, z.b, yerr=2 * z.b_se, fmt="o", color=B, ms=5, capsize=2)
    ax.set_xticks(x); ax.set_xticklabels(z.bin); ax.set_xlabel("sediment thickness class, km"); ax.set_ylabel("b-value")
    ax.set_title("b-value by sediment class, all events (±2 SE)")
    ax = fig.add_subplot(gs[1, 2])
    x = np.arange(len(bd))
    ax.errorbar(x, bd.b_main, yerr=2 * bd.b_main_se, fmt="o", color=B, ms=5, capsize=2)
    ax.set_xticks(x); ax.set_xticklabels(bd.depth); ax.set_xlabel("hypocentral depth, km"); ax.set_ylabel("b-value")
    ax.set_title("b-value by depth, declustered (±2 SE)")
    fig.savefig("docs/observed.png"); plt.close(fig)

def fit_line(ax, x, y, p, label):
    xs = np.array([x.min(), x.max()]); c = np.exp(np.mean(np.log(y) - p * np.log(x)))
    ax.plot(xs, c * xs ** p, color=MUTE, lw=1, ls="--", label=label, zorder=1)

def nice_ticks(v):
    lo, hi = v.min(), v.max()
    cands = np.array([m * 10.0 ** e for e in range(-4, 5) for m in (1, 1.5, 2, 3, 4, 5, 6, 8)])
    t = cands[(cands >= lo * 0.98) & (cands <= hi * 1.02)]
    return t if len(t) <= 5 else t[:: int(np.ceil(len(t) / 5))]

def fig_sim():
    r = pd.read_csv("results/sim_sweeps_runs.csv"); f = pd.read_csv("results/sim_fresh_runs.csv")
    for d in (r, f): d["clean"] = (d.n_full == d.n_events) & (d.T_cv < 0.01)
    fig, axs = plt.subplots(2, 4, figsize=(12.5, 6), gridspec_kw=dict(hspace=0.55, wspace=0.42))
    panels = [(r[r.run.str.startswith("W_")], "width_km", "rupture width, km", 0.5, "Seismogenic depth"),
              (r[r.run.str.startswith("MU_")], "mu", "shear modulus, GPa", -0.5, "Rigidity"),
              (f[f.run.str.startswith("DC_")].assign(dc=lambda q: q.dc * 1e3), "dc", "slip-weakening distance Dc, mm", 0.5, "Dc (fresh runs)"),
              (f[f.run.str.startswith("SIG_")], "sig_max", "effective normal stress, MPa", 0.5, "Normal stress (fresh runs)")]
    for ax, (d, col, xl, p, title) in zip(axs[0], panels):
        c = d[d.clean]; nc = d[~d.clean]
        ax.loglog(c[col], c.T_yr, "o", color=B, ms=6, mec="white", zorder=3, label="periodic full ruptures")
        if len(nc): ax.loglog(nc[col], nc.T_yr, "o", mfc="white", mec=B, ms=6, zorder=3, label="with partial ruptures")
        fit_line(ax, c[col].values, c.T_yr.values, p, "slope ±0.5 (theory)")
        fit_line_ = np.polyfit(np.log(c[col]), np.log(c.T_yr), 1)[0]
        ax.set_title(f"{title}\nmeasured slope {fit_line_:+.2f}"); ax.set_xlabel(xl); ax.set_ylabel("recurrence interval, yr")
        for axis, v in ((ax.xaxis, d[col].values), (ax.yaxis, d.T_yr.values)):
            axis.set_major_locator(matplotlib.ticker.FixedLocator(nice_ticks(v))); axis.set_minor_locator(matplotlib.ticker.NullLocator())
            axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:g}"))
    axs[0, 0].legend(fontsize=7, loc="upper left")
    z = r[r.run.str.startswith("Z_")].sort_values("z_sed")
    ax = axs[1, 0]; ax.plot(z.z_sed, z.T_yr, "o-", color=B, ms=6, mec="white", lw=2)
    ax.set_xlabel("velocity-strengthening cover, km"); ax.set_ylabel("recurrence interval, yr"); ax.set_title("Cover shortens the cycle")
    ax = axs[1, 1]
    sb = z.surface_frac > 0.5
    ax.plot(z.z_sed, z.mw, "-", color=B, lw=2, zorder=2)
    ax.plot(z.z_sed[sb], z.mw[sb], "o", color=B, ms=7, mec="white", zorder=3, label="reaches the surface")
    ax.plot(z.z_sed[~sb], z.mw[~sb], "o", mfc="white", mec=B, ms=7, zorder=3, label="buried rupture")
    ax.set_xlabel("velocity-strengthening cover, km"); ax.set_ylabel("magnitude Mw"); ax.set_title("…and shrinks the earthquake"); ax.legend(fontsize=7)
    w = r[r.run.str.startswith("W_")].sort_values("d_seis"); ax = axs[1, 2]
    ax.plot(w.d_seis, w.mw, "o-", color=B, ms=6, mec="white", lw=2); ax.set_xlabel("base of weakening layer, km"); ax.set_ylabel("magnitude Mw")
    ax.set_title("Deeper layer, larger earthquake")
    m = r[r.run.str.startswith("MU_")].sort_values("mu"); ax = axs[1, 3]
    ax.plot(m.mu, m.stress_drop_mpa, "o-", color=B, ms=6, mec="white", lw=2); ax.set_xlabel("shear modulus, GPa"); ax.set_ylabel("stress drop, MPa")
    ax.set_title("Stiffer crust, higher stress drop")
    fig.suptitle("QDYN fault-column simulations at 1 mm/yr loading", x=0.07, y=0.99, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.savefig("docs/simulated.png"); plt.close(fig)

def fig_la():
    r = pd.read_csv("results/sim_la_runs.csv"); t = pd.read_csv("results/obs_tiles.csv")
    r = r[r.run.str.match(r"T\d+")].copy(); r["tile"] = r.run.str[1:].astype(int); d = t.merge(r, on="tile")
    ev = pd.read_csv("results/sim_complex_events.csv"); rc = pd.read_csv("results/sim_complex_runs.csv")
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.6), gridspec_kw=dict(wspace=0.32))
    ax = axs[0]; ax.errorbar(d.mw, d.b, yerr=d.b_se, fmt="o", color=B, ms=5, capsize=0, elinewidth=0.8, mec="white")
    ax.set_xlabel("simulated characteristic magnitude of the tile's column"); ax.set_ylabel("observed b-value in tile (±1 SE)")
    ax.set_title("Simulated size against observed b,\nby Los Angeles tile")
    ax = axs[1]; ax.scatter(d.width_km, d.T_yr, s=30, color=B, edgecolor="white", zorder=3)
    ax.set_xlabel("simulated rupture width, km"); ax.set_ylabel("recurrence interval at 1 mm/yr, yr"); ax.set_title("Simulated cycle by Los Angeles tile")
    ax = axs[2]
    part = ev.merge(rc[["run", "ruina", "width_km"]].rename(columns={"width_km": "wfull"}), on="run")
    part["partial"] = part.width_km < 0.8 * part.wfull
    s = part.groupby("run").agg(ruina=("ruina", "first"), n_part=("partial", "sum"), n_full=("partial", lambda x: (~x).sum())).reset_index()
    for pre, col, lab in (("CW", B, "varying layer depth"), ("CMU", O, "varying rigidity"), ("CZ", A, "varying cover")):
        q = s[s.run.str.startswith(pre + "_")]
        ax.scatter(q.ruina, q.n_part / q.n_full.clip(lower=1), s=36, color=col, edgecolor="white", zorder=3, label=lab)
    ax.set_xlabel("weakening-layer width / nucleation length"); ax.set_ylabel("partial ruptures per full rupture")
    ax.set_title("Smaller earthquakes appear when the layer\nholds many nucleation lengths"); ax.legend(fontsize=7)
    fig.savefig("docs/la_columns.png"); plt.close(fig)

if __name__ == "__main__":
    os.makedirs("docs", exist_ok=True)
    for f in (fig_obs, fig_sim, fig_la):
        try: f(); print("ok", f.__name__)
        except FileNotFoundError as e: print("skipped", f.__name__, e)
