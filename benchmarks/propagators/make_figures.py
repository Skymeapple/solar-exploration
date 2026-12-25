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
