#!/usr/bin/env python
"""Reduce all experiment output to results/summary.json, results/*.csv and figures/*.png.

    python make_report.py RUNS_DIR [OBS_FILE]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import xarray as xr  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from oceansim import diagnostics as D  # noqa: E402
from oceansim import climate as C  # noqa: E402
from oceansim.postprocess import Run  # noqa: E402

RUNS = sys.argv[1]
OBS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "results", "oisst_zonal_mean.nc")
FIG, RES = os.path.join(HERE, "figures"), os.path.join(HERE, "results")

# categorical slots (fixed order; colour follows the experiment everywhere)
COL = dict(ctrl="#257de0", wind15="#f47230", hosing="#00b894", warming="#ec4647", nowind="#6a4ce2",
           nodrake="#008a17", dthalf="#f47230", res1deg="#00b894", theory="#191919", obs="#191919")
LABEL = dict(ctrl="Control", wind15="Southern wind ×1.5", hosing="Freshwater hosing 0.1 Sv",
             warming="Warming +2 K (+4 K north)", nowind="No wind", nodrake="Drake Passage closed",
             dthalf="Half time step", res1deg="1° grid")
INK, MUTED = "#191919", "#666666"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": "#b5b5b5", "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2.0, "figure.dpi": 110,
    "savefig.dpi": 200, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False,
})


def load(*segs):
    try:
        return Run(RUNS, *segs)
    except FileNotFoundError:
        return None


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def end_label(ax, x, y, text, color, dy=0.0):
    ax.annotate(text, (x, y), xytext=(5, dy), textcoords="offset points", va="center", fontsize=8, color=INK)
    ax.plot([x], [y], "o", ms=4, color=color)


runs = dict(
    ctrl=load("ctrl_a", "ctrl_b") or load("ctrl_a"),
    wind15=load("wind15"), hosing=load("hosing"), warming=load("warming"),
    nowind=load("nowind"), nodrake=load("nodrake"), dthalf=load("dthalf"), res1deg=load("res1deg"),
)
runs = {k: v for k, v in runs.items() if v is not None}
ctrl = runs["ctrl"]
g, mask = ctrl.g, ctrl.mask
ts = {k: r.timeseries() for k, r in runs.items()}
S = dict(runs={k: dict(first_year=int(r.years[0]), last_year=int(r.years[-1])) for k, r in runs.items()})

# time series to CSV
for k, t in ts.items():
    keys = list(t)
    np.savetxt(os.path.join(RES, f"timeseries_{k}.csv"), np.column_stack([t[c] for c in keys]),
               delimiter=",", header=",".join(keys), comments="", fmt="%.6g")

yl = int(ctrl.years[-1])
branch_year = 100 if yl > 100 else None
W1 = min(yl, 100)          # end of spin-up window
W0 = max(W1 - 9, 1)


def win_last(run, n=10):
    y1 = int(run.years[-1])
    return max(y1 - n + 1, int(run.years[0])), y1


# =============================================================================
# 1. control state and spin-up
# =============================================================================
temp = ctrl.mean("temp", W0, W1)
psi_bt = ctrl.mean("psi", W0, W1) / D.SV
res = ctrl.residual_moc(W0, W1)
eul = ctrl.eulerian_moc(W0, W1)
taux = ctrl.mean("surface_taux", W0, W1)
ht = ctrl.heat_transports(W0, W1)
t = ts["ctrl"]
iw = (t["year"] >= W0) & (t["year"] <= W1)


def drift(key, per=100.0):
    return float(np.polyfit(t["year"][iw], t[key][iw], 1)[0] * per)


S["control"] = dict(
    window=[W0, W1],
    acc_sv=float(t["acc_sv"][iw].mean()), amoc_sv=float(t["amoc_sv"][iw].mean()),
    amoc_eulerian_sv=float(t["amoc_eulerian_sv"][iw].mean()),
    so_cell_sv=float(t["so_cell_sv"][iw].mean()),
    mean_temp=float(t["mean_temp"][iw].mean()), sst=float(t["sst"][iw].mean()),
    deep_temp=float(t["deep_temp"][iw].mean()),
    surface_heat_wm2=float(t["surface_heat_wm2"][iw].mean()),
    thermocline_m=float(t["thermocline_m"][iw].mean()),
    oht_max_pw=float(ht["total"].max()), oht_max_lat=float(g.yu[ht["total"].argmax()]),
    oht_equator_pw=float(np.interp(0.0, g.yu, ht["total"])),
    oht_30s_pw=float(np.interp(-30.0, g.yu, ht["total"])),
    oht_adv_max_pw=float(ht["advective"].max()),
    oht_residual_at_north_wall_pw=float(ht["total"][-1]),
    drift_per_century=dict(acc_sv=drift("acc_sv"), amoc_sv=drift("amoc_sv"), mean_temp=drift("mean_temp"),
                           deep_temp=drift("deep_temp"), sst=drift("sst")),
    gyre_subtropical_sv=float(np.nanmax(psi_bt[g.yu > 5])), gyre_subpolar_sv=float(np.nanmin(psi_bt[g.yu > 5])),
)

fig, ax = plt.subplots(2, 2, figsize=(11, 7.6))
a = ax[0, 0]
cs = a.contourf(g.xt, g.yt, np.where(mask[-1], temp[-1], np.nan), levels=np.arange(0, 16.1, 1), cmap="YlOrRd")
plt.colorbar(cs, ax=a, label="°C", pad=0.02)
lev = [-40, -30, -20, -10, 10, 20, 30, 40, 80, 120, 160, 200, 240]
cl = a.contour(g.xu, g.yu, psi_bt, levels=lev, colors=INK, linewidths=0.8)
a.clabel(cl, fmt="%d", fontsize=7)
a.set_facecolor("#d9d9d9")
a.set(title="Sea-surface temperature and barotropic streamfunction (Sv)", xlabel="Longitude (°E)", ylabel="Latitude (°N)")
a.grid(False)
a = ax[0, 1]
basin = mask[:, :, :] & (g.xt > 2)[None, None, :]
tz = np.where(basin.sum(axis=2) > 0, (np.nan_to_num(temp) * basin).sum(axis=2) / np.maximum(basin.sum(axis=2), 1), np.nan)
cs = a.contourf(g.yt, g.zt, tz, levels=np.arange(0, 16.1, 1), cmap="YlOrRd")
plt.colorbar(cs, ax=a, label="°C", pad=0.02)
deep_lv = g.zw < -60  # the parameterised-eddy streamfunction is not meaningful inside the mixed layer
cl = a.contour(g.yu, g.zw[deep_lv], res[deep_lv], levels=[-16, -12, -8, -4, 4, 8, 12, 16, 20], colors=INK, linewidths=0.8)
a.clabel(cl, fmt="%d", fontsize=7)
a.set(title="Zonal-mean temperature and residual overturning (Sv)", xlabel="Latitude (°N)", ylabel="Depth (m)")
a.grid(False)
a = ax[1, 0]
a.plot(t["year"], t["amoc_sv"], color=COL["ctrl"])
a.set(title="Spin-up: overturning strength (max. residual streamfunction, 0–44°N)", xlabel="Model year", ylabel="Sv")
a.set_ylim(0, None)
a = ax[1, 1]
a.plot(t["year"], t["surface_heat_wm2"], color=COL["ctrl"])
a.axhline(0, color=MUTED, lw=0.8)
a.set(title="Spin-up: net surface heat flux into the ocean", xlabel="Model year", ylabel="W m$^{-2}$")
fig.tight_layout()
save(fig, "fig1_control_state.png")

# =============================================================================
# 2. physical-law validation on the control state
# =============================================================================
d_last = ctrl.ds.isel(Time=ctrl.idx(W0, W1)).mean("Time")
psi_sv = D.sverdrup_streamfunction(taux, g, mask[-1])
psi_sv_u = 0.5 * (psi_sv + np.roll(psi_sv, -1, axis=0))
selb = np.ix_((g.yu >= 12) & (g.yu <= 40), (g.xu >= 10) & (g.xu <= 56))
x_s, y_s = psi_sv_u[selb].ravel(), psi_bt[selb].ravel()
sv_slope = float(np.polyfit(x_s, y_s, 1)[0])
sv_corr = float(np.corrcoef(x_s, y_s)[0, 1])
tw_a, tw_b = D.thermal_wind_check(d_last.v.values, d_last.rho.values, g)
tw_slope, tw_corr = float(np.polyfit(tw_b, tw_a, 1)[0]), float(np.corrcoef(tw_a, tw_b)[0, 1])
lhs, rhs = D.thermal_wind_terms(d_last.v.values, d_last.rho.values, g)
tw_by_depth = []
ys, xs = (g.yu >= 14) & (g.yu <= 38), (g.xu >= 10) & (g.xu <= 54)
for k in range(len(g.zw) - 1):
    aa, bb = lhs[k][np.ix_(ys, xs)].ravel(), rhs[k][np.ix_(ys, xs)].ravel()
    tw_by_depth.append(dict(depth_m=float(-g.zw[k]), corr=float(np.corrcoef(aa, bb)[0, 1]), slope=float(np.polyfit(bb, aa, 1)[0])))
A_H = (2.0 * 60 * 1852.0) ** 3 * 2e-11  # Veros degtom = 60 nm
ch_lat, ek_inv, ek_visc = D.channel_meridional_transport(d_last.u.values, taux, g, A_H)
ek_mod = D.interior_overturning_at(d_last.v.values, g)[g.yt < -20]
chan = (ch_lat > -38) & (ch_lat < -24)
ek_ratio = float((ek_mod[chan] / ek_inv[chan]).mean())
ek_ratio_visc = float((ek_mod[chan] / ek_visc[chan]).mean())
imbalance = float(t["surface_heat_wm2"][iw].mean())
dTdt = np.gradient(t["mean_temp"], t["year"]) / (365 * 86400.0)
storage_wm2 = D.RHO0 * D.CP * D.DEPTH * dTdt
budget_err = float(np.abs((t["surface_heat_wm2"] - storage_wm2)[5:-1]).max()) if len(dTdt) > 8 else None
S["laws"] = dict(
    sverdrup=dict(slope=sv_slope, corr=sv_corr, model_max_sv=float(y_s.max()), theory_max_sv=float(x_s.max()),
                  model_min_sv=float(y_s.min()), theory_min_sv=float(x_s.min())),
    thermal_wind=dict(slope=tw_slope, corr=tw_corr, n=int(len(tw_a)), by_depth=tw_by_depth),
    ekman_channel=dict(model_over_inviscid=ek_ratio, model_over_viscous=ek_ratio_visc,
                       lat=[float(v) for v in ch_lat], model_sv=[float(v) for v in ek_mod],
                       inviscid_sv=[float(v) for v in ek_inv], viscous_sv=[float(v) for v in ek_visc]),
    heat_budget=dict(net_surface_flux_wm2=imbalance, max_abs_flux_minus_storage_wm2=budget_err,
                     oht_residual_at_north_wall_pw=float(ht["total"][-1])),
)

fig, ax = plt.subplots(2, 2, figsize=(11, 7.6))
a = ax[0, 0]
jj = [int(np.argmin(np.abs(g.yu - y))) for y in (18, 34)]
a.plot(g.yu, psi_bt[:, int(np.argmin(np.abs(g.xu - 12)))], color=COL["ctrl"], label="Veros, 12°E")
a.plot(g.yu, psi_sv_u[:, int(np.argmin(np.abs(g.xu - 12)))], color=INK, ls="--", lw=1.5, label="Sverdrup balance from the wind")
a.set_xlim(8, 44)
a.set_ylim(-50, 50)
a.set(title=f"Sverdrup balance: gyre transport (slope {sv_slope:.2f}, r = {sv_corr:.2f})", xlabel="Latitude (°N)",
      ylabel="Barotropic streamfunction (Sv)")
a.legend(loc="lower left")
a = ax[0, 1]
a.plot(tw_b * 1e9, tw_a * 1e9, ".", ms=3, color=COL["ctrl"], alpha=0.5)
lim = np.abs(tw_b).max() * 1e9
a.plot([-lim, lim], [-lim, lim], color=INK, lw=1, ls="--")
a.set(title=f"Thermal wind below 250 m (slope {tw_slope:.2f}, r = {tw_corr:.2f})",
      xlabel=r"$-(g/\rho_0)\,\partial\rho/\partial x$  (10$^{-9}$ s$^{-2}$)", ylabel=r"$f\,\partial v/\partial z$  (10$^{-9}$ s$^{-2}$)")
a = ax[1, 0]
a.plot(ch_lat, ek_mod, color=COL["ctrl"], label="Veros, overturning at 1100 m")
a.plot(ch_lat, ek_inv, color=INK, ls="--", lw=1.5, label=r"Ekman theory $-\tau_x L/\rho_0 f$")
a.plot(ch_lat, ek_visc, color=COL["wind15"], ls="--", lw=1.5, label="Theory incl. lateral friction")
a.set_ylim(0, None)
a.set(title=f"Channel momentum balance (model/theory: {ek_ratio:.2f} inviscid, {ek_ratio_visc:.2f} viscous)",
      xlabel="Latitude (°N)", ylabel="Northward transport (Sv)")
a.legend(loc="lower center", fontsize=8)
a = ax[1, 1]
a.plot(g.yu, ht["total"], color=COL["ctrl"], label="Total (surface flux − storage)")
a.plot(g.yu, ht["advective"], color=COL["wind15"], label="Resolved flow, ∫∫ v T")
a.plot(g.yu, ht["eddy"], color=COL["hosing"], label="Parameterised eddies + diffusion")
a.axhline(0, color=MUTED, lw=0.8)
a.set(title="Northward ocean heat transport and its closure", xlabel="Latitude (°N)", ylabel="PW")
a.set_ylim(top=float(np.nanmax(ht["total"])) * 1.55)
a.legend(loc="upper left", fontsize=8, ncol=1)
fig.tight_layout()
save(fig, "fig2_physical_laws.png")

# =============================================================================
# 3. numerical convergence (time step, resolution)
# =============================================================================
S["convergence"] = {}
conv = [k for k in ("dthalf", "res1deg") if k in runs]
if conv:
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    y1c = min(int(runs[k].years[-1]) for k in conv)
    for k in ["ctrl"] + conv:
        r = runs[k]
        y1 = min(int(r.years[-1]), 20)
        y0 = max(y1 - 4, 1)
        tt = ts[k]
        sel = tt["year"] <= 20
        ax[0].plot(tt["year"][sel], tt["acc_sv"][sel], color=COL[k], label=LABEL[k], ls="-" if k == "ctrl" else "--")
        ax[1].plot(tt["year"][sel], tt["amoc_sv"][sel], color=COL[k], ls="-" if k == "ctrl" else "--")
        tz_ = np.nanmean(np.where(r.mask[-1], r.mean("temp", y0, y1)[-1], np.nan), axis=1)
        ax[2].plot(r.g.yt, tz_, color=COL[k], ls="-" if k == "ctrl" else "--")
        if k != "ctrl":
            c0 = ts["ctrl"]
            cs_ = (c0["year"] >= y0) & (c0["year"] <= y1)
            ks_ = (tt["year"] >= y0) & (tt["year"] <= y1)
            ref_sst = np.nanmean(np.where(mask[-1], ctrl.mean("temp", y0, y1)[-1], np.nan), axis=1)
            S["convergence"][k] = dict(
                window=[y0, y1],
                **{f"{q}_ctrl": float(c0[q][cs_].mean()) for q in ("acc_sv", "amoc_sv", "mean_temp", "sst", "oht_20n_adv_pw", "thermocline_m")},
                **{f"{q}_test": float(tt[q][ks_].mean()) for q in ("acc_sv", "amoc_sv", "mean_temp", "sst", "oht_20n_adv_pw", "thermocline_m")},
                zonal_sst_rms_diff=float(np.sqrt(np.nanmean((np.interp(g.yt, r.g.yt, tz_) - ref_sst) ** 2))),
            )
    ax[0].set(title="Circumpolar transport", xlabel="Model year", ylabel="Sv")
    ax[1].set(title="Overturning strength", xlabel="Model year", ylabel="Sv")
    ax[2].set(title="Zonal-mean SST, years 16–20", xlabel="Latitude (°N)", ylabel="°C")
    ax[0].legend(loc="lower right")
    fig.tight_layout()
    save(fig, "fig3_convergence.png")

# =============================================================================
# 4. experiments
# =============================================================================
S["experiments"] = {}


def compare(name, n=10):
    r = runs[name]
    y0, y1 = win_last(r, n)
    y0 = max(y0, int(r.years[0]))
    if int(ctrl.years[-1]) < y1:
        y1 = int(ctrl.years[-1]); y0 = max(y1 - n + 1, int(r.years[0]))
    tt, c0 = ts[name], ts["ctrl"]
    a_, b_ = (tt["year"] >= y0) & (tt["year"] <= y1), (c0["year"] >= y0) & (c0["year"] <= y1)
    hx, hc = r.heat_transports(y0, y1), ctrl.heat_transports(y0, y1)
    out = dict(window=[y0, y1])
    for q in ("acc_sv", "amoc_sv", "so_cell_sv", "mean_temp", "sst", "sst_north", "surface_heat_wm2", "thermocline_m", "deep_temp"):
        out[q] = dict(ctrl=float(c0[q][b_].mean()), exp=float(tt[q][a_].mean()))
        out[q]["change"] = out[q]["exp"] - out[q]["ctrl"]
        out[q]["ctrl_interannual_sd"] = float(np.std(c0[q][b_] - np.polyval(np.polyfit(c0["year"][b_], c0[q][b_], 1), c0["year"][b_])))
    for lat in (-30.0, 0.0, 20.0, 34.0):
        out[f"oht_{int(lat)}_pw"] = dict(ctrl=float(np.interp(lat, g.yu, hc["total"])), exp=float(np.interp(lat, r.g.yu, hx["total"])))
    out["oht_max_pw"] = dict(ctrl=float(hc["total"].max()), exp=float(hx["total"].max()))
    sst_c = np.where(mask[-1], ctrl.mean("temp", y0, y1)[-1], np.nan)
    sst_x = np.where(r.mask[-1], r.mean("temp", y0, y1)[-1], np.nan)
    if sst_c.shape == sst_x.shape:
        dz = np.nanmean(sst_x, axis=1) - np.nanmean(sst_c, axis=1)
        out["zonal_sst_change"] = dict(lat=[float(v) for v in g.yt], dT=[float(v) for v in np.nan_to_num(dz)])
        if r.mask.sum() == mask.sum():
            out["steric_sea_level_m"] = D.steric_height(r.mean("rho", y0, y1), ctrl.mean("rho", y0, y1), g, mask)
    return out, hx, hc


exps = [k for k in ("wind15", "hosing", "warming", "nowind", "nodrake") if k in runs]
ohts = {}
for k in exps:
    S["experiments"][k], ohts[k], ohts["ctrl_" + k] = compare(k)

if "wind15" in S["experiments"]:
    e = S["experiments"]["wind15"]
    r = runs["wind15"]
    y0, y1 = e["window"]
    chu = (g.yu > -38) & (g.yu < -24)
    ek_c = D.ekman_transport_model(ctrl.ds.v.isel(Time=ctrl.idx(y0, y1)).mean("Time").values, g)[chu].mean()
    ek_x = D.ekman_transport_model(r.ds.v.isel(Time=r.idx(y0, y1)).mean("Time").values, g)[chu].mean()
    e["channel_ekman_sv"] = dict(ctrl=float(ek_c), exp=float(ek_x), ratio=float(ek_x / ek_c))
    io_c = D.interior_overturning_at(ctrl.ds.v.isel(Time=ctrl.idx(y0, y1)).mean("Time").values, g)[g.yt < -20][chan].mean()
    io_x = D.interior_overturning_at(r.ds.v.isel(Time=r.idx(y0, y1)).mean("Time").values, g)[g.yt < -20][chan].mean()
    e["channel_interior_overturning_sv"] = dict(ctrl=float(io_c), exp=float(io_x), ratio=float(io_x / io_c))
    e["acc_ratio"] = e["acc_sv"]["exp"] / e["acc_sv"]["ctrl"]
    e["channel_Kgm_ratio"] = float(np.nanmean(r.mean("K_gm", y0, y1)[:, g.yt < -20]) / np.nanmean(ctrl.mean("K_gm", y0, y1)[:, g.yt < -20]))
if "warming" in S["experiments"]:
    e = S["experiments"]["warming"]
    tt, c0 = ts["warming"], ts["ctrl"]
    common = np.intersect1d(tt["year"], c0["year"])
    dq = np.array([tt["surface_heat_wm2"][tt["year"] == y][0] - c0["surface_heat_wm2"][c0["year"] == y][0] for y in common])
    area = float((g.area_t[:, None] * mask[-1]).sum())
    e["heat_uptake"] = dict(
        years=[int(common[0]), int(common[-1])], mean_extra_flux_wm2=float(dq.mean()),
        first_decade_wm2=float(dq[:10].mean()), last_decade_wm2=float(dq[-10:].mean()),
        cumulative_zj=float(dq.sum() * 365 * 86400 * area / 1e21), ocean_area_m2=area,
        mean_temp_change=float(tt["mean_temp"][-1] - c0["mean_temp"][c0["year"] == tt["year"][-1]][0]),
    )

if exps:
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 7.6))
    for q, a, ttl, unit in (("amoc_sv", ax[0, 0], "Overturning strength", "Sv"), ("acc_sv", ax[0, 1], "Circumpolar transport", "Sv"),
                            ("sst_north", ax[1, 0], "Mean SST north of 30°N", "°C"), ("mean_temp", ax[1, 1], "Volume-mean temperature", "°C")):
        for k in ["ctrl"] + exps:
            a.plot(ts[k]["year"], ts[k][q], color=COL[k], label=LABEL[k], lw=2.4 if k == "ctrl" else 1.8)
        a.set(title=ttl, xlabel="Model year", ylabel=unit)
        if branch_year:
            a.axvline(branch_year, color=MUTED, lw=0.8, ls=":")
    h, l = ax[0, 0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=8.5, frameon=False)
    save(fig, "fig4_experiment_timeseries.png")

    panels = ["ctrl"] + exps
    fig, ax = plt.subplots(2, 3, figsize=(13, 7), sharex=True, sharey=True, gridspec_kw={"hspace": 0.3})
    lev = np.arange(-24, 24.1, 2)
    for a, k in zip(ax.ravel(), panels):
        r = runs[k]
        y0, y1 = (S["experiments"][k]["window"] if k != "ctrl" else win_last(ctrl))
        cs = a.contourf(r.g.yu, r.g.zw, r.residual_moc(y0, y1), levels=lev, cmap="RdBu_r", extend="both")
        a.contour(r.g.yu, r.g.zw, r.residual_moc(y0, y1), levels=[-16, -8, -4, 4, 8, 16], colors=INK, linewidths=0.5)
        a.set_title(f"{LABEL[k]}\n(years {y0}–{y1})", fontsize=10)
        a.grid(False)
    for a in ax.ravel()[len(panels):]:
        a.axis("off")
    for a in ax[:, 0]:
        a.set_ylabel("Depth (m)")
    for a in ax[-1]:
        a.set_xlabel("Latitude (°N)")
    fig.colorbar(cs, ax=ax, label="Residual overturning streamfunction (Sv, positive clockwise)", shrink=0.8, pad=0.02)
    save(fig, "fig5_overturning.png")

    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    a = ax[0]
    a.plot(g.yu, ctrl.heat_transports(*win_last(ctrl))["total"], color=COL["ctrl"], lw=2.4, label=LABEL["ctrl"])
    for k in exps:
        a.plot(runs[k].g.yu, ohts[k]["total"], color=COL[k], label=LABEL[k], lw=1.8)
    a.axhline(0, color=MUTED, lw=0.8)
    a.set(title="Northward ocean heat transport", xlabel="Latitude (°N)", ylabel="PW")
    a = ax[1]
    for k in exps:
        z = S["experiments"][k].get("zonal_sst_change")
        if z:
            a.plot(z["lat"], z["dT"], color=COL[k], label=LABEL[k], lw=1.8)
    a.axhline(0, color=MUTED, lw=0.8)
    a.set(title="Zonal-mean SST change relative to the control", xlabel="Latitude (°N)", ylabel="K")
    h, l = ax[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=8.5, frameon=False)
    save(fig, "fig6_heat_transport_sst.png")

# =============================================================================
# 5. climate impact (climlab EBM)
# =============================================================================
obs = xr.open_dataset(OBS) if os.path.exists(OBS) else None
D_ATM = 0.50
ref = C.run_ebm(C.oht_profile, D=D_ATM)
cases = {"reference": ref}
cases["no_oht"] = C.run_ebm(None, D=D_ATM, ts_init=ref["Ts"])
frac = None
if "hosing" in S["experiments"]:
    e = S["experiments"]["hosing"]
    frac = 1.0 - e["oht_0_pw"]["exp"] / e["oht_0_pw"]["ctrl"]
    S["experiments"]["hosing"]["cross_equatorial_oht_fraction_lost"] = frac
scen = {"amoc_off": 0.0, "amoc_half": 0.2}
if frac is not None:
    scen["amoc_veros_hosing"] = 0.4 * (1 - frac)
for name, xeq in scen.items():
    cases[name] = C.run_ebm(lambda lb, x=xeq: C.oht_profile(lb, cross_eq_pw=x), D=D_ATM, ts_init=ref["Ts"])
# same perturbations with the ice-albedo feedback switched off (albedo frozen at the reference)
S["climate"] = dict(D_atm=D_ATM, cross_eq_pw_reference=0.4, scenarios_cross_eq_pw=scen)
for name, r in cases.items():
    S["climate"][name] = {k: v for k, v in r.items() if np.isscalar(v)}
    S["climate"][name]["aht_max_pw"] = float(r["aht_pw"].max())
    S["climate"][name]["oht_max_pw"] = float(r["oht_pw"].max())
    S["climate"][name]["dTs_50_70N"] = float((r["Ts"] - ref["Ts"])[(r["lat"] > 50) & (r["lat"] < 70)].mean())
    S["climate"][name]["dTs_50_70S"] = float((r["Ts"] - ref["Ts"])[(r["lat"] < -50) & (r["lat"] > -70)].mean())
    S["climate"][name]["dTs_tropics"] = float((r["Ts"] - ref["Ts"])[np.abs(r["lat"]) < 20].mean())
    S["climate"][name]["d_aht_equator_pw"] = float(np.interp(0, r["lat_bounds"], r["aht_pw"] - ref["aht_pw"]))
    S["climate"][name]["d_oht_equator_pw"] = float(np.interp(0, r["lat_bounds"], r["oht_pw"] - ref["oht_pw"]))
if obs is not None:
    o = obs.sst_zonal_mean.interp(lat=ref["lat"]).values
    sel = np.abs(ref["lat"]) < 50
    S["climate"]["reference"]["rmse_vs_oisst_50S_50N"] = float(np.sqrt(np.nanmean((ref["Ts"] - o)[sel] ** 2)))
    S["climate"]["reference"]["bias_vs_oisst_50S_50N"] = float(np.nanmean((ref["Ts"] - o)[sel]))

ECOL = dict(reference=COL["ctrl"], no_oht=COL["warming"], amoc_off=COL["hosing"], amoc_half=COL["nowind"], amoc_veros_hosing=COL["wind15"])
ELAB = dict(reference="With ocean heat transport", no_oht="Ocean heat transport removed", amoc_off="Cross-equatorial (AMOC) part removed",
            amoc_half="Cross-equatorial part halved", amoc_veros_hosing="Reduced as in the Veros hosing run")
fig, ax = plt.subplots(1, 3, figsize=(13.5, 4))
a = ax[0]
for name in ("reference", "no_oht"):
    a.plot(ref["lat"], cases[name]["Ts"], color=ECOL[name], label=ELAB[name])
if obs is not None:
    a.plot(obs.lat, obs.sst_zonal_mean, color=INK, lw=1.2, ls="--", label="Observed SST (NOAA OISST v2.1)")
a.set(title="Zonal-mean surface temperature", xlabel="Latitude (°N)", ylabel="°C")
a.legend(fontsize=8, loc="lower center")
a = ax[1]
for name in [n for n in cases if n != "reference"]:
    a.plot(ref["lat"], cases[name]["Ts"] - ref["Ts"], color=ECOL[name], label=ELAB[name])
a.axhline(0, color=MUTED, lw=0.8)
a.set(title="Temperature change when the ocean transport is altered", xlabel="Latitude (°N)", ylabel="K")
a.legend(fontsize=8)
a = ax[2]
a.plot(ref["lat_bounds"], ref["oht_pw"], color=COL["ctrl"], label="Ocean (prescribed)")
a.plot(ref["lat_bounds"], ref["aht_pw"], color=COL["wind15"], label="Atmosphere (EBM)")
a.plot(ref["lat_bounds"], cases["no_oht"]["aht_pw"], color=COL["wind15"], ls="--", lw=1.5, label="Atmosphere, ocean transport removed")
a.axhline(0, color=MUTED, lw=0.8)
a.set(title="Northward heat transport", xlabel="Latitude (°N)", ylabel="PW")
a.set_ylim(-5, 7.5)
a.legend(fontsize=8, loc="upper left")
fig.tight_layout()
save(fig, "fig7_climate_impact.png")

with open(os.path.join(RES, "summary.json"), "w") as f:
    json.dump(S, f, indent=1)
print(json.dumps({k: v for k, v in S.items() if k in ("control", "convergence")}, indent=1)[:3000])
