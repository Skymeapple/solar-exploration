"""Static figures for the report (results/*.npy -> results/*.png)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.spines.top": False,
                     "axes.spines.right": False, "lines.linewidth": 2})


def style(ax, title, ylabel):
    ax.set_title(title, loc="left", color=TEXT, fontsize=11)
    ax.set_ylabel(ylabel); ax.set_xlabel("propagation time (days)")
    ax.grid(True, which="major", color=GRID, linewidth=0.8); ax.set_yscale("log")


fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
t, med, mx = np.load(os.path.join(R, "t1_starlink_curve_fp32.npy"))
d = t / 1440
ax.plot(d, med, color=SERIES[0]); ax.plot(d, mx, color=SERIES[1])
ax.text(d[-1] + 0.2, med[-1], "median", color=TEXT, va="center")
ax.text(d[-1] + 0.2, mx[-1], "worst of 2000\n(decaying sats)", color=TEXT, va="center")
ax.axhline(1000, color=TEXT2, linewidth=1, linestyle=(0, (4, 3)))
ax.text(4.6, 880, "1 km (README claim for 2 weeks)", color=TEXT2, fontsize=9, va="top")
ax.set_xlim(0, 17.5)
style(ax, "jaxsgp4 FP32 vs reference C++ SGP4 (Starlink TLEs)", "position difference (m)")
fig.tight_layout(); fig.savefig(os.path.join(R, "fig1_jaxsgp4_fp32.png")); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
names = [("ISS-like", "ISS-like 400 km"), ("Starlink", "Starlink 550 km"), ("SSO", "SSO 800 km"),
         ("GTO", "GTO"), ("Molniya,", "Molniya")]
ends = []
for k, (f, lab) in enumerate(names):
    t, eA, eB = np.load(os.path.join(R, f"t2_{f}.npy"))
    dd = t / 86400
    env = np.maximum.accumulate(eB) / 1000
    ax.plot(dd, env, color=SERIES[k]); ends.append((env[-1], lab, k))
ends.sort()
prev = 0
for v, lab, k in ends:
    y = max(v, prev * 1.45)
    ax.text(7.12, y, lab, color=TEXT, va="center", fontsize=9); prev = y
ax.set_xlim(0, 8.6)
style(ax, "Tensorgator best-case error vs exact-J2 integration", "max position error so far (km)")
fig.tight_layout(); fig.savefig(os.path.join(R, "fig2_tensorgator_floor.png")); plt.close(fig)
print("ok")

# ---- Test 5: Mars 2020 cruise vs Horizons ----
fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
c = np.load(os.path.join(R, "t5_cruise.npy"))
labels = ["two-body (Sun only)", "n-body (Sun + planets)", "n-body + GR + fitted SRP"]
for k, lab in enumerate(labels):
    ax.plot(c[0][1:], c[k + 1][1:], color=SERIES[k])
    ax.text(c[0][-1] + 1, c[k + 1][-1], lab, color=TEXT, va="center", fontsize=9)
ax.set_xlim(0, 112)
style(ax, "Mars 2020 cruise (2020-10-01 +78 d): model vs JPL Horizons", "position error (km)")
fig.tight_layout(); fig.savefig(os.path.join(R, "fig3_mars2020_cruise.png")); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 3.6), dpi=200)
d, dv = np.load(os.path.join(R, "t5_dvscan.npy"))
ax.vlines(d, 0.05, dv, color=SERIES[0], linewidth=2)
for x, y, lab in [(5.0, 519, "Aug 5–6"), (14.0, 1900, "Aug 14–15"), (61.0, 190, "Sep 30–Oct 1"),
                  (139.0, 109, "Dec 17–18")]:
    ax.text(x + 2, y, lab, color=TEXT, fontsize=9, va="center")
ax.axhline(np.median(dv) * 10, color=TEXT2, linewidth=1, linestyle=(0, (4, 3)))
ax.set_ylim(0.05, 5000); ax.set_xlim(-2, 205)
style(ax, "Daily velocity residual, Mars 2020 cruise (from 2020-07-31)", "|Δv| vs model (mm/s)")
ax.set_xlabel("days since 2020-07-31 20:00 TDB")
fig.tight_layout(); fig.savefig(os.path.join(R, "fig4_mars2020_dv_scan.png")); plt.close(fig)
print("ok t5")

# ---- Test 6: maneuver scans, small multiples ----
import json
t6 = json.load(open(os.path.join(R, "t6.json")))
fig, axes = plt.subplots(7, 1, figsize=(7, 9.5), dpi=200, sharey=True)
for ax, (name, r) in zip(axes, t6.items()):
    d, dv = np.load(os.path.join(R, f"t6_scan_{r['id']}.npy"))
    ax.vlines(d, 0.005, np.nan_to_num(dv, nan=0.005), color=SERIES[0], linewidth=1.2)
    ax.set_yscale("log"); ax.set_ylim(0.005, 5e5); ax.set_xlim(0, 310)
    ax.grid(True, color=GRID, linewidth=0.6); ax.set_yticks([1, 100, 1e4])
    ax.text(0.99, 0.82, f"{name}  ({r['launch_tdb'][:10]}, {r['tof_days']:.0f} d)", transform=ax.transAxes,
            ha="right", color=TEXT, fontsize=9)
axes[0].set_title("Daily |Δv| residual vs n-body + GR + SRP model (mm/s)", loc="left", color=TEXT, fontsize=11)
axes[-1].set_xlabel("days since launch")
fig.tight_layout(h_pad=0.4); fig.savefig(os.path.join(R, "fig5_maneuver_scans.png")); plt.close(fig)

# ---- Test 7: porkchops and window summary ----
import datetime as _dt
from matplotlib.colors import LinearSegmentedColormap
seq = LinearSegmentedColormap.from_list("seq", ["#0d3a6e", "#257de0", "#a9cdf5", "#f2f7fd"])
t7 = json.load(open(os.path.join(R, "t7.json")))
win = {w["label"]: w for w in t7["windows"]}
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), dpi=200)
marks = {"2020": [("Hope (EMM)", "2020-07-19", 204.7, (-62, -16)), ("Mars 2020", "2020-07-30", 203.3, (6, -16))]}
for ax, lab in zip(axes, ["2020", "2028"]):
    z = np.load(os.path.join(R, f"t7_porkchop_{lab}.npz"))
    dep = z["dep"] - z["dep"][0]
    lv = [6, 8, 10, 12, 15, 20, 25, 30, 40]
    cs = ax.contourf(dep, z["tof"], z["C3"].T, levels=lv + [60], cmap=seq, extend="neither")
    cl = ax.contour(dep, z["tof"], z["C3"].T, levels=lv, colors="white", linewidths=0.6)
    ax.clabel(cl, fmt="%d", fontsize=7, colors=TEXT)
    w = win[lab]
    def dd(s): return (_dt.datetime.strptime(s, "%Y-%m-%d") - _dt.datetime(1970, 1, 1)).days + 2440587.5 - z["dep"][0]
    mt = min((w["type_I_min_total"], w["type_II_min_total"]), key=lambda x: x["dv_total"])
    ax.plot(dd(mt["depart"]), mt["tof_d"], marker="*", markersize=13, color=SERIES[3], markeredgecolor="white")
    ax.annotate("min total Δv", (dd(mt["depart"]), mt["tof_d"]), xytext=(8, 8), textcoords="offset points",
                color=TEXT, fontsize=8, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    for n, dep_s, tof, off in marks.get(lab, []):
        ax.plot(dd(dep_s), tof, marker="o", markersize=8, color=SERIES[1], markeredgecolor="white")
        ax.annotate(n, (dd(dep_s), tof), xytext=off, textcoords="offset points", color=TEXT, fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    ax.set_title(f"{lab} window: launch C3 (km²/s²)", loc="left", color=TEXT, fontsize=11)
    ax.set_ylabel("time of flight (days)")
    ax.set_xlabel("departure (days after " + (_dt.datetime(1970, 1, 1) + _dt.timedelta(days=float(z['dep'][0]) - 2440587.5)).strftime('%Y-%m-%d') + ")")
fig.tight_layout(); fig.savefig(os.path.join(R, "fig6_porkchops.png")); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 3.8), dpi=200)
labs = [w["label"] for w in t7["windows"]]
best_w = [min((w["type_I_min_total"], w["type_II_min_total"]), key=lambda x: x["dv_total"]) for w in t7["windows"]]
tot = [b["dv_total"] for b in best_w]
upcoming = [b["depart"] > "2026-12-25" for b in best_w]   # optimum still ahead as of the test date
for k, v in enumerate(tot):
    c = SERIES[0] if upcoming[k] else "#9c9c9c"
    ax.plot([k, k], [4.3, v], color=GRID, linewidth=1, zorder=1)
    ax.plot(k, v, "o", markersize=9, color=c, markeredgecolor="white", zorder=2)
    ax.text(k, v + 0.03, f"{v:.2f}", ha="center", color=TEXT, fontsize=8)
ax.plot([], [], "o", color="#9c9c9c", label="optimum already passed")
ax.plot([], [], "o", color=SERIES[0], label="upcoming (as of 2026-12-25)")
ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, fontsize=8)
ax.set_ylim(4.3, 5.35); ax.set_ylabel("km/s"); ax.grid(True, axis="y", color=GRID, linewidth=0.8)
ax.set_title("Minimum LEO-departure + Mars-capture Δv per launch window",
             loc="left", color=TEXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig7_window_dv.png")); plt.close(fig)
print("ok t6/t7")

# ---- Test 8: engine Isp, ours vs CEA ----
t8 = json.load(open(os.path.join(R, "t8.json")))
fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
for k, (frozen, lab) in enumerate([(False, "shifting equilibrium"), (True, "frozen")]):
    for eps, ls in ((150, "-"), (40, (0, (4, 2)))):
        pts = sorted([c for c in t8["comparison"] if c["Pc_bar"] == 300 and c["eps"] == eps and c["frozen"] == frozen],
                     key=lambda c: c["MR"])
        x = [c["MR"] for c in pts]
        ax.plot(x, [c["Isp_ours"] for c in pts], color=SERIES[k], linestyle=ls)
        ax.plot(x, [c["Isp_CEA"] for c in pts], "o", color=SERIES[k], markersize=8, markerfacecolor="white",
                markeredgewidth=2)
        ax.text(x[-1] + 0.04, pts[-1]["Isp_ours"], f"{lab}, ε={eps}", color=TEXT, fontsize=8, va="center")
ax.set_xlim(2.7, 4.75)
ax.set_title("LOX/CH₄ vacuum Isp at 300 bar: Cantera (lines) vs NASA CEA (circles)", loc="left", color=TEXT, fontsize=11)
ax.set_xlabel("mixture ratio O/F"); ax.set_ylabel("ideal vacuum Isp (s)"); ax.grid(True, color=GRID, linewidth=0.8)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig8_engine_isp.png")); plt.close(fig)

# ---- Test 9: mass budget ----
t9 = json.load(open(os.path.join(R, "t9.json")))
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=200, gridspec_kw={"width_ratios": [1.6, 1]})
ax = axes[0]
wl = sorted({b["window"] for b in t9["outbound"]})
profs = ["cargo (min total dv)", "crew <=150 d", "crew <=120 d"]
labels = ["cargo (min total Δv)", "crew ≤150 d", "crew ≤120 d"]
for k, (p, lab) in enumerate(zip(profs, labels)):
    ys = [next(b["max_payload_t_aero"] for b in t9["outbound"] if b["window"] == w and b["profile"] == p) for w in wl]
    xs = np.arange(len(wl)) + (k - 1) * 0.22
    ax.vlines(xs, 0, ys, color=SERIES[k], linewidth=6, label=lab)
ax.set_xticks(range(len(wl))); ax.set_xticklabels(wl)
ax.set_ylabel("max payload to Mars (t)"); ax.grid(True, axis="y", color=GRID, linewidth=0.8)
ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=3)
ax.set_ylim(0, 680)
ax.set_title("Payload bound, aerocapture/entry case (assumed vehicle)", loc="left", color=TEXT, fontsize=11)
ax = axes[1]
gl = t9["tmi_gravity_loss_vs_tw"]
tw = sorted(float(k) for k in gl)
ax.plot(tw, [gl[str(t) if str(t) in gl else repr(t)]["loss_m_s"] for t in tw], color=SERIES[0], marker="o", markersize=6)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("thrust / weight at TMI ignition (g₀)"); ax.set_ylabel("gravity loss (m/s)")
ax.grid(True, which="both", color=GRID, linewidth=0.6)
ax.set_title("TMI finite-burn loss, 2028 cargo C3", loc="left", color=TEXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig9_mass_budget.png")); plt.close(fig)
print("ok t8/t9")

# ---- Test 10: ISRU energy and sunlight ----
import datetime as _dt
t10 = json.load(open(os.path.join(R, "t10.json")))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=200, gridspec_kw={"width_ratios": [1, 1.35]})
ax = axes[0]
srcs = list(t10["specific_energy"])
short = ["ice-rich (90%)", "icy regolith (30%)", "hydrated (8%, 300 °C)"]
comps = list(t10["specific_energy"][srcs[0]]["breakdown_kWh_per_t"])
cnames = ["electrolysis", "CO₂ intake", "digging", "water heating", "liquefaction", "auxiliaries"]
cols = [SERIES[0], SERIES[1], SERIES[3], SERIES[4], SERIES[2], "#9aa0a6"]
for j, s in enumerate(srcs):
    left = 0
    for k, c in enumerate(comps):
        v = t10["specific_energy"][s]["breakdown_kWh_per_t"][c]
        ax.barh(j, v, left=left, color=cols[k], height=0.55, edgecolor="white", linewidth=0.8,
                label=cnames[k] if j == 0 else None)
        left += v
    ax.text(left + 80, j, f"{left:,.0f}", va="center", color=TEXT, fontsize=9)
ax.axvline(t10["thermodynamic_floor_kWh_per_t"], color=TEXT2, linestyle=(0, (4, 3)), linewidth=1)
ax.text(t10["thermodynamic_floor_kWh_per_t"] + 60, -0.42, "thermodynamic floor (ΔG)", color=TEXT2, fontsize=8)
ax.set_yticks(range(len(srcs))); ax.set_yticklabels(short); ax.invert_yaxis()
ax.set_xlim(0, 8600); ax.set_xlabel("electric energy per tonne of propellant (kWh)")
ax.grid(True, axis="x", color=GRID, linewidth=0.8)
ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.17))
ax.set_title("ISRU energy by water source", loc="left", color=TEXT, fontsize=11)
ax = axes[1]
d0 = _dt.date(2029, 1, 1)
dts = [d0 + _dt.timedelta(days=i) for i in range(len(t10["daily_TOA_2029_2035"]["0"]))]
for k, lat in enumerate(("0", "20", "40")):
    ax.plot(dts, t10["daily_TOA_2029_2035"][lat], color=SERIES[k], linewidth=1.6)
    ax.text(dts[-1] + _dt.timedelta(days=25), t10["daily_TOA_2029_2035"][lat][-1], f"{lat}°N", color=TEXT, va="center", fontsize=9)
seen = set()
for p in t10["periods"]:
    if p["arrive"] in seen:
        continue
    seen.add(p["arrive"])
    a, b = (_dt.date.fromisoformat(p[x]) for x in ("arrive", "depart"))
    ax.axvspan(a, b, color="#f0f0f0", zorder=0)
    ax.text(a + (b - a) / 2, 0.25, f"produce\n{p['prop_t']:.0f} t", ha="center", color=TEXT2, fontsize=8)
ax.set_ylim(0, 6.2); ax.set_ylabel("sunlight on flat ground, top of atmosphere\n(kWh/m² per sol)")
ax.grid(True, axis="y", color=GRID, linewidth=0.8)
ax.set_title("Daily sunlight on Mars, with production periods", loc="left", color=TEXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig10_isru.png")); plt.close(fig)
print("ok t10")

# ---- Test 11: EDL ----
t11 = json.load(open(os.path.join(R, "t11.json")))
fig, axes = plt.subplots(1, 3, figsize=(13, 4.3), dpi=200)
ax = axes[0]
for k, name in enumerate(["InSight", "MSL", "Mars 2020"]):
    d = t11["density"][name]
    h = np.array(d["rho_samples"]); rho = np.array(d["rho"])
    keep = h < 100                              # a few noise points near 127 km are not shown
    ax.semilogx(rho[keep], h[keep], ".", color=SERIES[k], markersize=2.5)
    top = int(np.argmax(np.where(keep, h, -1)))
    ax.text(rho[top] * (1.25 if k == 0 else 0.8), h[top] + 1.5, name, color=SERIES[k], fontsize=9,
            ha="left" if k == 0 else "right")
hg = np.linspace(0, 55, 100)
def _glenn(hkm):
    hm = hkm * 1e3; T = -31 - 0.000998 * hm if hm < 7000 else -23.4 - 0.00222 * hm
    return 0.699 * np.exp(-0.00009 * hm) / (0.1921 * (T + 273.1))
ax.semilogx([_glenn(x) for x in hg], hg, color=TEXT2, linestyle=(0, (4, 3)), linewidth=1)
ax.text(_glenn(8) * 0.55, 3, "NASA Glenn model", color=TEXT2, fontsize=8, ha="right")
ax.set_xlabel("density (kg/m³)"); ax.set_ylabel("height above ellipsoid (km)")
ax.grid(True, which="major", color=GRID, linewidth=0.8)
ax.set_title("Mars density from Horizons entry drag", loc="left", color=TEXT, fontsize=11)
ax = axes[1]
cv = t11["cross_validation"]
c0 = cv["InSight with InSight atmosphere"]["curve"]
ax.plot(np.array(c0["true_v"]) / 1e3, c0["true_h"], color=TEXT, linewidth=2.2)
ax.text(0.65, 112, "solid black: Horizons (truth)", color=TEXT, fontsize=8.5)
for k, (key, lab) in enumerate([("InSight with MSL atmosphere", "MSL-measured air"),
                                ("InSight with Mars 2020 atmosphere", "Mars 2020-measured air")]):
    c = cv[key]["curve"]
    ax.plot(np.array(c["v"]) / 1e3, c["h"], color=SERIES[k + 1], linewidth=1.4, linestyle=(0, (5, 2)))
    ax.text(0.65, 104 - 8 * k, f"dashed: with {lab}", color=SERIES[k + 1], fontsize=8.5)
ax.set_xlim(0.5, 6); ax.set_ylim(0, 125)
ax.set_xlabel("air-relative speed (km/s)"); ax.set_ylabel("height (km)")
ax.grid(True, color=GRID, linewidth=0.8)
ax.set_title("InSight entry predicted with other missions' air", loc="left", color=TEXT, fontsize=11)
ax = axes[2]
for k, (rows, lab) in enumerate([(t11["mars_entry"], "Mars arrival"), (t11["earth_entry"], "Earth return")]):
    xs = [r["v_entry"] for r in rows]; ys = [r["guided_min_peak_g"] for r in rows]
    ax.plot(xs, ys, "o", color=SERIES[k], markersize=6)
    ax.text(max(xs) + 0.15, ys[int(np.argmax(xs))], lab, color=SERIES[k], fontsize=9, va="center")
ax.axhline(5, color=TEXT2, linestyle=(0, (4, 3)), linewidth=1)
ax.text(5.3, 5.2, "5 g crew limit (assumed)", color=TEXT2, fontsize=8)
ax.set_xlim(5, 15.5); ax.set_ylim(0, 8.5)
ax.set_xlabel("entry speed (km/s)"); ax.set_ylabel("lowest peak deceleration, guided (g)")
ax.grid(True, color=GRID, linewidth=0.8)
ax.set_title("Ship entry: how hard is the ride?", loc="left", color=TEXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig11_edl.png")); plt.close(fig)
print("ok t11")

# ---- Test 12: aerocapture ----
t12 = json.load(open(os.path.join(R, "t12.json")))
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=200, gridspec_kw={"width_ratios": [1.2, 1]})
ax = axes[0]
mg = t12["min_g_vs_speed"]
ax.plot(mg["v_km_s"], mg["min_peak_g"], color=SERIES[0], marker="o", markersize=5)
ax.text(13.1, mg["min_peak_g"][-1], "aerocapture,\nat the corridor edge", color=SERIES[0], fontsize=8.5, va="center")
ax.plot(mg["v_km_s"], mg["with_margin"]["peak_g"], color=SERIES[1], marker="o", markersize=5)
ax.text(13.1, mg["with_margin"]["peak_g"][-1], "aerocapture,\n0.5° inside the edge", color=SERIES[1], fontsize=8.5, va="center")
d = t11["mars_entry"]
ax.plot([r["v_entry"] for r in d], [r["guided_min_peak_g"] for r in d], "s", color=SERIES[2], markersize=5)
ax.text(13.1, 8.3, "direct guided entry\n(section 10, squares)", color=SERIES[2], fontsize=8.5)
ax.axhline(5, color=TEXT2, linestyle=(0, (4, 3)), linewidth=1)
ax.text(5.6, 5.25, "5 g crew limit (assumed)", color=TEXT2, fontsize=8)
ax.set_xlim(5.3, 15.2); ax.set_ylim(0, 11.5)
ax.set_xlabel("entry speed at 125 km (km/s)"); ax.set_ylabel("lowest peak deceleration (g)")
ax.grid(True, color=GRID, linewidth=0.8)
ax.set_title("Mars arrival: aerocapture vs direct entry", loc="left", color=TEXT, fontsize=11)
ax = axes[1]
hy = t12["hybrid"]
lab = [f"{h['window']} {'≤150 d' if '150' in h['profile'] else '≤120 d'}" for h in hy]
y = np.arange(len(hy))
ax.hlines(y, [min(h["payload_margin_t"], h["payload_t"]) for h in hy], [h["payload_t"] for h in hy], color=GRID, linewidth=2)
ax.plot([h["payload_t"] for h in hy], y, "o", color=SERIES[0], markersize=6, label="at the corridor edge")
ax.plot([h["payload_margin_t"] for h in hy], y, "o", color=SERIES[1], markersize=6, label="0.5° margin")
ax.axvline(0, color=TEXT2, linewidth=1)
ax.set_yticks(y); ax.set_yticklabels(lab); ax.invert_yaxis()
ax.set_xlabel("payload bound to the surface (t)")
ax.grid(True, axis="x", color=GRID, linewidth=0.8)
ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.set_title("Crew ship payload with pre-pass burn to stay ≤5 g", loc="left", color=TEXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig12_aerocapture.png")); plt.close(fig)
print("ok t12")

# ---- Test 13: guidance Monte Carlo and heating ----
t13 = json.load(open(os.path.join(R, "t13.json")))
fig, axes = plt.subplots(1, 3, figsize=(15, 4.4), dpi=200)
ax = axes[0]
mc = t13["mc_vs_speed"]
v = [c["v_km_s"] for c in mc]
ax.plot(v, [c["p_success"] * 100 for c in mc], color=SERIES[0], marker="o", markersize=4)
ax.text(10.15, 72, "closed-loop guidance", color=SERIES[0], fontsize=8.5)
olv = [(c["v_km_s"], c["open_loop"]["p_success"] * 100) for c in mc if c["open_loop"]]
ax.plot(*zip(*olv), color=SERIES[1], marker="o", markersize=4)
ax.text(7.1, 16, "same aim, constant bank (open loop)", color=SERIES[1], fontsize=8.5)
ax.axhline(99, color=TEXT2, linestyle=(0, (4, 3)), linewidth=1)
ax.text(10.6, 93.5, "99 % required", color=TEXT2, fontsize=8)
ax.axvline(t13["v_99_km_s"], color=SERIES[0], linewidth=1, alpha=0.6)
ax.text(t13["v_99_km_s"] - 0.08, 40, f"{t13['v_99_km_s']:.2f} km/s", color=SERIES[0], fontsize=8, ha="right")
vm = t12["min_g_vs_speed"]["with_margin"]["v_at_limit_km_s"]
ax.axvline(vm, color=TEXT2, linewidth=1, linestyle=":")
ax.text(vm + 0.08, 25, f"sec. 11,\n0.5° margin\n{vm:.2f} km/s", color=TEXT2, fontsize=8)
ax.set_xlabel("entry speed at 125 km (km/s)"); ax.set_ylabel("passes captured at ≤5 g (%)")
ax.set_ylim(0, 103); ax.grid(True, color=GRID, linewidth=0.8)
ax.set_title("Aerocapture success, 1000 dispersed passes", loc="left", color=TEXT, fontsize=11)
ax = axes[1]
gs = t13["gamma_sensitivity"]
for i, vv in enumerate(sorted({g["v_km_s"] for g in gs})):
    pts = [(g["sigma_gamma_deg"], g["p_success"] * 100) for g in gs if g["v_km_s"] == vv]
    ax.plot(*zip(*pts), color=SERIES[i + 2], marker="o", markersize=4)
    ax.text(pts[-1][0] + 0.008, max(pts[-1][1], 4), f"{vv:.1f} km/s", color=SERIES[i + 2], fontsize=8.5, va="center")
ax.axhline(99, color=TEXT2, linestyle=(0, (4, 3)), linewidth=1)
ax.set_xlim(0.03, 0.37); ax.set_ylim(0, 103)
ax.set_xlabel("entry-angle delivery error, 1σ (deg)"); ax.set_ylabel("passes captured at ≤5 g (%)")
ax.grid(True, color=GRID, linewidth=0.8)
ax.set_title("Sensitivity to navigation accuracy", loc="left", color=TEXT, fontsize=11)
ax = axes[2]
w = t13["wall_T_vs_speed"]
ha = t13["heating"]["mars_aerocapture"]
pts = sorted([(c["v_km_s"], c["T_wall_K"]) for c in ha if "cargo" in c["profile"]] + list(zip(w["v_km_s"], w["T_K"])))
ax.plot(*zip(*pts), color=SERIES[0], marker="o", markersize=3.5)
ax.text(10.9, 2780, "Mars aerocapture", color=SERIES[0], fontsize=8.5)
ea = t13["heating"]["earth_direct"]
ax.plot([e["v_km_s"] for e in ea], [e["T_wall_K"] for e in ea], "s", color=SERIES[1], markersize=5)
ax.text(11.6, 3900, "Earth return\n(direct, guided)", color=SERIES[1], fontsize=8.5)
for (k, T), ls in zip(t13["assumptions"]["wall_limits_K"].items(), ((0, (4, 3)), ":")):
    ax.axhline(T, color=TEXT2, linewidth=1, linestyle=ls)
    ax.text(13.9, T + 40, k.replace(" (reuse)", " reuse limit"), color=TEXT2, fontsize=8, ha="right")
ax.axvspan(9.0, 14.0, color=GRID, alpha=0.5, linewidth=0)
ax.text(9.1, 1250, "Mars radiative heating\nextrapolated beyond 9 km/s", color=TEXT2, fontsize=7.5)
ax.set_xlim(5.3, 14.0); ax.set_ylim(1100, 4300)
ax.set_xlabel("entry speed (km/s)"); ax.set_ylabel("stagnation wall temperature (K)")
ax.grid(True, color=GRID, linewidth=0.8)
ax.set_title("Convective + radiative heating", loc="left", color=TEXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "fig13_guidance_heating.png")); plt.close(fig)
print("ok t13")
