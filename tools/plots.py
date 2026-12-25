#!/usr/bin/env python3
"""Draw docs/*.png from results/*.csv (needs matplotlib, numpy)."""
import csv, datetime as dt, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.colors import LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parent.parent
B, O, A = "#257de0", "#f47230", "#00b894"
INK, MUTE = "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTE, "xtick.color": MUTE,
    "ytick.color": MUTE, "axes.titlesize": 11, "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.grid": True,
    "grid.color": "#ececec", "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 2, "legend.frameon": False, "text.color": INK})

def load(name):
    with open(ROOT / f"results/{name}.csv") as f: rows = list(csv.reader(f))
    a = np.array(rows[1:], float)
    return {k: a[:, i] for i, k in enumerate(rows[0])}
def save(fig, name):
    fig.tight_layout(); fig.savefig(ROOT / f"docs/{name}.png", dpi=160); plt.close(fig)
(ROOT / "docs").mkdir(exist_ok=True)

fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9))
m = load("engine_mixture"); e = load("engine_expansion")
a.plot(m["of"], m["isp_vac_eq"], color=B, label="equilibrium flow"); a.plot(m["of"], m["isp_vac_frozen"], color=O, label="frozen flow")
a.axvline(3.6, color="#bbbbbb", lw=1); a.text(3.63, .93, "O/F 3.6", color=MUTE, transform=a.get_xaxis_transform())
a.set(title="Ideal vacuum Isp vs mixture ratio (300 bar, 34.34:1)", xlabel="oxygen / methane by mass", ylabel="Isp, s"); a.legend(loc="lower left")
b.plot(e["eps"], e["isp_vac_eq"], color=B, label="in vacuum"); b.plot(e["eps"], e["isp_sl_eq"], color=O, label="at sea level")
b.plot(34.34, 347, "o", ms=8, color=INK, mec="white", mew=2); b.annotate("quoted 347 s", (34.34, 347), (48, 352), color=INK)
b.set(title="Ideal Isp vs nozzle area ratio (300 bar, O/F 3.6)", xlabel="exit area / throat area", ylabel="Isp, s", ylim=(240, 405)); b.legend(loc="lower left")
save(fig, "engine")

fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9))
s = load("gas_sod"); n = load("gas_nozzle")
a.plot(s["x"], s["rho_exact"], color="#999999", lw=5, alpha=.45, label="exact"); a.plot(s["x"], s["rho_first_order"], color=O, lw=1.5, label="1st-order scheme")
a.plot(s["x"], s["rho"], color=B, lw=1.5, label="2nd-order scheme")
a.set(title="Shock tube: density at t = 0.2 (400 cells)", xlabel="position", ylabel="density"); a.legend()
b.plot(n["x"], n["mach_exact"], color="#999999", lw=5, alpha=.45, label="exact, shock-free"); b.plot(n["x"], n["mach_shock"], color=B, label="simulated, raised back pressure")
xs = 1.5 + (0.8 / 2.2) ** .5; b.axvline(xs, color=O, lw=1.5, ls="--", label="shock position from theory")
b.set(title="Nozzle with a standing shock (200 cells)", xlabel="position", ylabel="Mach number"); b.legend(loc="upper left", fontsize=9)
save(fig, "gasdynamics")

fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9))
h = load("orbit_horizons"); f = load("orbit_flights")
a.semilogy(h["day"][1:] / 365.25, h["Mercury_newton"][1:], color=O, label="Newtonian gravity"); a.semilogy(h["day"][1:] / 365.25, h["Mercury_gr"][1:], color=B, label="with relativity term")
a.set(title="Mercury: distance from JPL's position", xlabel="years after 2026-01-01", ylabel="km", ylim=(5e-3, 1e5)); a.legend(loc="upper left")
k = f["mission"] == 0; d, y, br = f["day"][k], f["miss_with_srp_km"][k], f["reported_burn"][k] == 1
b.axhline(20, color="#bbbbbb", lw=1); b.text(222, 22, "20 km", color=MUTE, ha="right", va="bottom")
b.semilogy(d[~br] + 5, y[~br], "o", ms=8, color=B, mec="white", label="no burn reported"); b.semilogy(d[br] + 5, y[br], "o", ms=8, color=O, mec="white", label="contains a reported burn")
for x, v, t in zip(d[br] + 5, y[br], ("22 Dec 2011", "11 Jan 2012", "26 Mar 2012")): b.annotate(t, (x, v), (8, 0), textcoords="offset points", va="center", color=INK)
b.set(title="Curiosity's cruise: miss after coasting 10 days", xlabel="days after 2011-12-10", ylabel="km", ylim=(.3, 3e4)); b.legend(loc="upper right")
save(fig, "orbit")

best = [r for r in csv.DictReader(open(ROOT / "results/mission_windows.csv")) if r["type"] == "minimum-energy"]
p = load("mission_porkchop"); cm = LinearSegmentedColormap.from_list("b", ["#0d3f78", B, "#dcebfb"])
fig, ax = plt.subplots(1, 4, figsize=(13, 4), sharey=True, layout="constrained")
for w, a in enumerate(ax):
    k = p["window"] == w; x, y, c = p["dep_day"][k], p["tof"][k], p["c3"][k]
    X, Y = np.unique(x), np.unique(y); Z = np.full((len(Y), len(X)), np.nan)
    Z[np.searchsorted(Y, y), np.searchsorted(X, x)] = c
    g = best[w]; bx = (dt.date.fromisoformat(g["depart"]) - dt.date(2026, 1, 1)).days; by, bc = float(g["tof_days"]), float(g["c3"])
    lo, hi = bx - 90, bx + 90
    im = a.contourf(X, Y, Z, levels=[7, 8, 10, 12, 15, 20, 25, 30, 40], cmap=cm)
    a.plot(bx, by, "o", ms=8, color=O, mec="white", mew=1.5)
    t = lambda q: dt.date(2026, 1, 1) + dt.timedelta(days=int(q))
    a.set(xlim=(lo, hi), ylim=(90, 390), title=f"best {t(bx):%d %b %Y}\nC3 {bc:.1f} km²/s², {by:.0f} days", xlabel="departure")
    tk = [lo + 30, lo + 90, lo + 150]; a.set_xticks(tk, [f"{t(q):%d %b}" for q in tk])
ax[0].set_ylabel("flight time, days"); fig.colorbar(im, ax=ax, label="departure energy C3, km²/s² (blank: above 40)")
fig.savefig(ROOT / "docs/porkchop.png", dpi=160)
