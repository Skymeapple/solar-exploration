#!/usr/bin/env python
"""Analyse the realistic-geometry cross-check (Veros global 4-degree setup).

    python make_global_report.py GLOBAL_RUNS_DIR [OBS_FILE]

Expects the runs g_a (spin-up), g_b (control continuation) and g_warm (+2 K branch)
written by run_global.py. Writes results/global_summary.json and figures/fig8_global.png.
"""
import json
import os
import sys

os.environ.setdefault("HDF5_USE_FILE_LOCKING", "FALSE")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import xarray as xr  # noqa: E402
from scipy import ndimage  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from oceansim import climate as C  # noqa: E402
from oceansim import diagnostics as D  # noqa: E402

RUNS = sys.argv[1]
OBS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "results", "oisst_zonal_mean.nc")
FIG, RES = os.path.join(HERE, "figures"), os.path.join(HERE, "results")
YEAR = 360 * 86400.0
BLUE, ORANGE, RED, INK, MUTED = "#257de0", "#f47230", "#ec4647", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": "#b5b5b5", "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2.0, "figure.dpi": 110,
    "savefig.dpi": 200, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False,
})


def load(*names):
    ds = [xr.open_dataset(os.path.join(RUNS, n, f"{n}.averages.nc")) for n in names]
    return xr.concat(ds, "Time") if len(ds) > 1 else ds[0]


ctrl, warm = load("g_a", "g_b"), load("g_warm")
n_spin = xr.open_dataset(os.path.join(RUNS, "g_a", "g_a.averages.nc")).sizes["Time"]
nt = ctrl.sizes["Time"]
years = np.arange(1, nt + 1)
years_w = n_spin + np.arange(1, warm.sizes["Time"] + 1)

# ---- grid -------------------------------------------------------------------
xt, yt, yu, zt, zw = (ctrl[k].values for k in ("xt", "yt", "yu", "zt", "zw"))
dz = np.diff(np.concatenate([[2 * zt[0] - zw[0]], zw]))        # thickness of each T cell
dx_deg, dy_deg = xt[1] - xt[0], yt[1] - yt[0]
dy = np.deg2rad(dy_deg) * D.RADIUS
dx_t = np.deg2rad(dx_deg) * D.RADIUS * np.cos(np.deg2rad(yt))   # at T latitudes
dx_u = np.deg2rad(dx_deg) * D.RADIUS * np.cos(np.deg2rad(yu))   # at v latitudes
area = (dx_t * dy)[:, None] * np.ones(xt.size)[None, :]
wet = np.isfinite(ctrl.temp.isel(Time=0).values)                # (z, y, x)
wet_s = wet[-1]
RCP = D.RHO0 * D.CP


def fld(ds, var, sl):
    return np.nan_to_num(ds[var].isel(Time=sl).mean("Time").values)


def zonal_sst(ds, sl):
    t = ds.temp.isel(Time=sl, zt=-1).mean("Time").values
    return np.nanmean(np.where(wet_s, t, np.nan), axis=1)


def atlantic_mask():
    """Surface cells connected to the North Atlantic between 32S and 64N."""
    band = wet_s & (yt[:, None] > -32) & (yt[:, None] < 64)
    lab, _ = ndimage.label(band)
    j, i = np.argmin(abs(yt - 30)), np.argmin(abs(xt - 320))
    m = lab == lab[j, i]
    # the label is not periodic in longitude: join the piece east of Greenwich
    for lbl in np.unique(lab[:, 0][m[:, -1] & (lab[:, 0] > 0)]):
        m |= lab == lbl
    return m


ATL = atlantic_mask()


def moc(ds, sl, mask=None):
    """Eulerian overturning streamfunction (Sv) on (zw, yu), positive clockwise (northward above)."""
    v = fld(ds, "v", sl)
    if mask is not None:
        mv = mask & np.roll(mask, -1, axis=0)            # both T cells next to the v point
        v = v * mv[None]
    vt = (v * dx_u[None, :, None]).sum(axis=2) * dz[:, None]
    return -np.cumsum(vt, axis=0) / D.SV


def amoc_index(psi):
    sel = psi[np.ix_(zw < -500, (yu > 20) & (yu < 60))]
    return float(sel.max())


def drake(ds, sl):
    u = fld(ds, "u", sl)
    i = np.argmin(abs(ds.xu.values - 292))
    j = (yt > -72) & (yt < -54)
    return float((u[:, j, i] * dz[:, None]).sum() * dy / D.SV)


def heat_content(ds, t):
    T = np.nan_to_num(ds.temp.isel(Time=t).values)
    return (T * dz[:, None, None]).sum(axis=0) * area * RCP     # J per column


def implied_oht(ds, i0, i1):
    """Northward heat transport (PW) at yu from surface flux minus storage."""
    q = fld(ds, "forc_temp_surface", slice(i0, i1)) * RCP * area
    stor = (heat_content(ds, i1 - 1) - heat_content(ds, i0)) / ((i1 - 1 - i0) * YEAR) if i1 - 1 > i0 else 0.0
    net = (q - stor).sum(axis=1)
    return np.cumsum(net) / 1e15, float(q.sum() / area[wet_s].sum()), float(net.sum() / 1e15)


def advective_oht(ds, sl, mask=None):
    v, T = fld(ds, "v", sl), fld(ds, "temp", sl)
    Tn = np.roll(T, -1, axis=1)
    both = (T != 0) & (Tn != 0)
    vT = v * 0.5 * (T + Tn) * both
    if mask is not None:
        vT = vT * (mask & np.roll(mask, -1, axis=0))[None]
    return (vT * dz[:, None, None] * dx_u[None, :, None]).sum(axis=(0, 2)) * RCP / 1e15


W = slice(nt - 10, nt)                      # last 10 years of the control
Ww = slice(warm.sizes["Time"] - 10, warm.sizes["Time"])
S = dict(years_total=int(nt), branch_year=int(n_spin), window=[int(years[W][0]), int(years[W][-1])])

# ---- control vs observations --------------------------------------------------
sst_m = zonal_sst(ctrl, W)
obs = xr.open_dataset(OBS)
sst_o = np.interp(yt, obs.lat.values, obs.sst_zonal_mean.values)
ok = np.isfinite(sst_m) & np.isfinite(sst_o)
sst_glob = float((np.where(wet_s, ctrl.temp.isel(Time=W, zt=-1).mean("Time").values, 0) * area).sum() / area[wet_s].sum())
S["sst"] = dict(
    model_global_mean=sst_glob,
    rmse_zonal_mean_vs_oisst=float(np.sqrt(np.mean((sst_m - sst_o)[ok] ** 2))),
    bias_zonal_mean_vs_oisst=float(np.mean((sst_m - sst_o)[ok])),
    corr=float(np.corrcoef(sst_m[ok], sst_o[ok])[0, 1]),
)

oht, qmean, oht_res = implied_oht(ctrl, nt - 10, nt)
oht -= oht_res * np.cumsum(area.sum(axis=1) * wet_s.mean(axis=1)) / (area * wet_s).sum()  # spread the tiny residual
oht_adv = advective_oht(ctrl, W)
psi_g, psi_a = moc(ctrl, W), moc(ctrl, W, ATL)
S["control"] = dict(
    amoc_sv=amoc_index(psi_a),
    drake_passage_sv=drake(ctrl, W),
    net_surface_heat_wm2=qmean,
    oht_max_pw=float(oht.max()), oht_max_lat=float(yu[oht.argmax()]),
    oht_min_pw=float(oht.min()), oht_min_lat=float(yu[oht.argmin()]),
    oht_equator_pw=float(np.interp(0, yu, oht)),
    oht_closure_residual_pw=oht_res,
    atlantic_oht_26n_adv_pw=float(np.interp(26, yu, advective_oht(ctrl, W, ATL))),
)
T = ctrl.temp.values
vol = dz[:, None, None] * area[None] * wet
S["control"]["drift_mean_temp_per_century"] = float(
    (np.nansum(T[-1] * vol) - np.nansum(T[-11] * vol)) / vol.sum() * 10)

# ---- time series ----------------------------------------------------------------
amoc_c = [amoc_index(moc(ctrl, slice(t, t + 1), ATL)) for t in range(nt)]
amoc_w = [amoc_index(moc(warm, slice(t, t + 1), ATL)) for t in range(warm.sizes["Time"])]
acc_c = [drake(ctrl, slice(t, t + 1)) for t in range(nt)]

# ---- warming branch ---------------------------------------------------------------
sst_w = zonal_sst(warm, Ww)
qw = fld(warm, "forc_temp_surface", slice(0, None)) * RCP
qc = fld(ctrl, "forc_temp_surface", slice(n_spin, nt)) * RCP
A = area[wet_s].sum()
dT = np.nan_to_num(warm.temp.isel(Time=-1).values) - np.nan_to_num(ctrl.temp.isel(Time=-1).values)
alpha_dz = 0.0
try:
    import gsw
    p = -zt[:, None, None]
    Sa = np.nan_to_num(ctrl.salt.isel(Time=-1).values, nan=35.0)
    Tc = np.nan_to_num(ctrl.temp.isel(Time=-1).values)
    alpha = gsw.alpha(Sa, Tc, p * np.ones_like(Tc))
    alpha_dz = float((alpha * dT * dz[:, None, None] * wet * area[None]).sum() / A)
except Exception:  # pragma: no cover
    alpha_dz = float("nan")
S["warming"] = dict(
    years=[int(years_w[0]), int(years_w[-1])],
    amoc_sv_ctrl=float(np.mean(amoc_c[-10:])), amoc_sv_warm=float(np.mean(amoc_w[-10:])),
    amoc_change_percent=float(100 * (np.mean(amoc_w[-10:]) / np.mean(amoc_c[-10:]) - 1)),
    drake_sv_ctrl=drake(ctrl, W), drake_sv_warm=drake(warm, Ww),
    sst_change_global=float(((np.nan_to_num(warm.temp.isel(Time=Ww, zt=-1).mean("Time").values) * wet_s * area).sum()) / A - sst_glob),
    extra_heat_flux_wm2=float(((qw - qc) * area * wet_s).sum() / A),
    heat_uptake_zj=float(((qw - qc) * area * wet_s).sum() * YEAR * warm.sizes["Time"] / 1e21),
    thermosteric_sea_level_m=alpha_dz,
    atlantic_oht_26n_adv_pw_ctrl=S["control"]["atlantic_oht_26n_adv_pw"],
    atlantic_oht_26n_adv_pw_warm=float(np.interp(26, yu, advective_oht(warm, Ww, ATL))),
)

# ---- climate: the simulated global ocean heat transport drives the EBM ------------
D_ATM = 0.50
lat_ext = np.concatenate([[-90.0], yu, [90.0]])
oht_ext = np.concatenate([[0.0], oht, [0.0]])
oht_ext[-2] = 0.0 if abs(oht_ext[-2]) < 0.05 else oht_ext[-2]


def veros_oht(lat_bounds):
    return np.interp(lat_bounds, lat_ext, oht_ext)


ref = C.run_ebm(C.oht_profile, D=D_ATM)
with_veros = C.run_ebm(veros_oht, D=D_ATM, ts_init=ref["Ts"])
without = C.run_ebm(None, D=D_ATM, ts_init=ref["Ts"])
lat_e = np.asarray(with_veros["lat"])
dTs = np.asarray(with_veros["Ts"]) - np.asarray(without["Ts"])


def band(a, lo, hi):
    w = np.cos(np.deg2rad(lat_e)) * ((lat_e >= lo) & (lat_e <= hi))
    return float((a * w).sum() / w.sum())


S["climate"] = dict(
    global_mean_with=float(with_veros["global_mean_Ts"]), global_mean_without=float(without["global_mean_Ts"]),
    effect_tropics_20S_20N=band(dTs, -20, 20), effect_50_70N=band(dTs, 50, 70), effect_50_70S=band(dTs, -70, -50),
    ice_edge_north_with=float(with_veros["ice_edge_north"]), ice_edge_north_without=float(without["ice_edge_north"]),
    ice_edge_south_with=float(with_veros["ice_edge_south"]), ice_edge_south_without=float(without["ice_edge_south"]),
)

json.dump(S, open(os.path.join(RES, "global_summary.json"), "w"), indent=1)
print(json.dumps(S, indent=1))

# ---- figure ---------------------------------------------------------------------------
fig, ax = plt.subplots(2, 3, figsize=(13.5, 7.4))
a = ax[0, 0]
a.plot(yt, sst_m, color=BLUE, label="Veros global 4°")
a.plot(yt[ok], sst_o[ok], color=INK, ls="--", lw=1.4, label="Observed (NOAA OISST v2.1)")
a.set(title="Zonal-mean sea-surface temperature", xlabel="Latitude (°N)", ylabel="°C")
a.legend(loc="lower center", fontsize=8)

a = ax[0, 1]
a.plot(yu, oht, color=BLUE, label="Total (surface flux − storage)")
a.plot(yu, oht_adv, color=ORANGE, label="Resolved flow, ∫∫ v T")
a.axhline(0, color=MUTED, lw=0.8)
a.set(title="Global northward ocean heat transport", xlabel="Latitude (°N)", ylabel="PW")
a.set_ylim(top=max(oht.max(), oht_adv.max()) * 1.5)
a.legend(loc="upper left", fontsize=8)

a = ax[0, 2]
lev = np.arange(-24, 24.1, 3)
P = np.where(np.abs(psi_a) > 0, psi_a, np.nan)
cs = a.contourf(yu, zw, P, levels=lev, cmap="RdBu_r", extend="both")
a.contour(yu, zw, P, levels=[-12, -6, 6, 12, 18], colors=INK, linewidths=0.5)
a.set(title="Atlantic overturning streamfunction (Sv)", xlabel="Latitude (°N)", ylabel="Depth (m)", xlim=(-30, 62))
a.grid(False)
fig.colorbar(cs, ax=a, pad=0.02)

a = ax[1, 0]
a.plot(years, amoc_c, color=BLUE, lw=2.4, label="Control")
a.plot(years_w, amoc_w, color=RED, label="Surface warming +2 K")
a.axvline(n_spin, color=MUTED, lw=0.8, ls=":")
a.set(title="Atlantic overturning strength", xlabel="Model year", ylabel="Sv")
a.set_ylim(bottom=0)
a.legend(loc="lower left", fontsize=8)

a = ax[1, 1]
a.plot(yt, sst_w - sst_m, color=RED)
a.axhline(2, color=MUTED, lw=0.8, ls=":")
a.text(yt[1], 2.03, "imposed +2 K", color=MUTED, fontsize=8, va="bottom")
a.set_ylim(top=2.3)
a.set(title="Zonal-mean SST change under warming", xlabel="Latitude (°N)", ylabel="K")
a.set_ylim(bottom=0)

a = ax[1, 2]
a.plot(lat_e, dTs, color=BLUE)
a.axhline(0, color=MUTED, lw=0.8)
a.set(title="Climate effect of the simulated ocean heat transport", xlabel="Latitude (°N)", ylabel="K (with − without)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig8_global.png"))
print("wrote fig8_global.png")
