"""Test 5: Mars transfer trajectory against JPL Horizons (Mars 2020 / Perseverance).

Ground truth is JPL Horizons: DE440 planetary ephemerides and the Mars 2020 cruise
trajectory reconstructed by JPL navigation from tracking data (Horizons ID -168).
All states are ICRF, solar-system-barycentric, TDB, km and km/s.

  A. Planet check: start from Horizons' Mars state on launch day and integrate
     204 days with (1) Sun-only two-body and (2) Sun + planets (perturbers taken
     from Horizons). This validates the integrator and the force model.
  B. Real spacecraft cruise: the 2020-10-01..2020-12-18 arc (between TCM-2 and
     TCM-3, one JPL orbit-determination file, no planned maneuvers) with
     (1) two-body, (2) n-body, (3) n-body + Sun GR + solar radiation pressure, where the
     SRP area/mass ratio is fitted (one parameter).
  C. Maneuver scan: propagate each day's Horizons state one day with model (3)
     and difference it with the next day's state; jumps mark velocity changes.
  D. Lambert: solve Earth(launch) -> Mars(arrival) with the Sun only and compare
     launch C3 and arrival v-infinity with the spacecraft's actual ones.

Horizons responses are cached in data/horizons/, so reruns work offline.
Shared code lives in horizons_lib.py.
"""
import json, os
import numpy as np
from scipy.optimize import minimize_scalar

from horizons_lib import (HERE, DAY, GM, PLANETS as PL, horizons, jd, cal, Ephemeris,
                          propagate, lambert)

out = {}
eph = Ephemeris("2020-07-29", "2021-02-20", PL)

# ---- A. Mars itself --------------------------------------------------------
t, mars = horizons("4", "2020-07-30", "2021-02-19", "1 d")
res = {}
for label, bodies, gr in [("Sun only (two-body)", ["10"], False),
                          ("Sun + planets (n-body)", [b for b in PL if b != "4"], False),
                          ("n-body + Sun GR", [b for b in PL if b != "4"], True)]:
    p = propagate(eph, bodies, mars[0], t[0], t, gr=gr)
    err = np.linalg.norm(p[:, :3] - mars[:, :3], axis=1)
    res[label] = {"after_30_d_km": float(err[30]), "after_204_d_km": float(err[-1])}
    print(f"A  Mars {label:24s}: {err[30]:10.1f} km after 30 d, {err[-1]:12.1f} km after {len(t)-1} d")
out["A_mars_ephemeris"] = res

# ---- B. Mars 2020 quiet cruise arc ----------------------------------------
t, sc = horizons("-168", "2020-10-01", "2020-12-18 12:00", "12 h")
nb = PL
res = {}
curves = {}
for label, bodies, k in [("two-body (Sun)", ["10"], 0.0), ("n-body", nb, 0.0)]:
    p = propagate(eph, bodies, sc[0], t[0], t, k)
    err = np.linalg.norm(p[:, :3] - sc[:, :3], axis=1); curves[label] = err
    res[label] = {"after_10_d_km": float(err[20]), "end_km": float(err[-1])}


def rms_for(k):
    p = propagate(eph, nb, sc[0], t[0], t[::4], k, gr=True)
    return np.sqrt(np.mean(np.sum((p[:, :3] - sc[::4, :3]) ** 2, axis=1)))


fit = minimize_scalar(rms_for, bounds=(0, 0.05), method="bounded", options={"xatol": 1e-6})
p = propagate(eph, nb, sc[0], t[0], t, fit.x, gr=True)
err = np.linalg.norm(p[:, :3] - sc[:, :3], axis=1); curves["n-body + SRP (fitted)"] = err
res["n-body + GR + SRP (fitted)"] = {"after_10_d_km": float(err[20]), "end_km": float(err[-1]),
                                "fitted_CrA_over_m_m2_per_kg": float(fit.x)}
for k_, v in res.items():
    print(f"B  Mars 2020 cruise {k_:26s}: {v['after_10_d_km']:9.2f} km after 10 d, {v['end_km']:10.2f} km after {t[-1]-t[0]:.1f} d")
print(f"   fitted Cr*A/m = {fit.x:.5f} m^2/kg")
out["B_cruise_arc"] = {"start": "2020-10-01 TDB", "days": float(t[-1] - t[0]), "models": res}
np.save(os.path.join(HERE, "results", "t5_cruise.npy"),
        np.vstack([t - t[0]] + [curves[k_] for k_ in ["two-body (Sun)", "n-body", "n-body + SRP (fitted)"]]))

# ---- C. Maneuver scan over the whole cruise --------------------------------
t, sc = horizons("-168", "2020-07-31 20:00", "2021-02-17 20:00", "1 d")
dv = []
for i in range(len(t) - 1):
    p = propagate(eph, nb, sc[i], t[i], t[i:i + 2], fit.x, gr=True)[-1]
    dv.append(np.linalg.norm(p[3:] - sc[i + 1, 3:]) * 1e6)  # mm/s
dv = np.array(dv)
thresh = 10 * np.median(dv)
events = [(cal(t[i], "%Y-%m-%d") + " -> " + cal(t[i + 1], "%Y-%m-%d"), float(dv[i])) for i in range(len(dv)) if dv[i] > thresh]
print(f"C  daily velocity residual: median {np.median(dv):.3f} mm/s; days above {thresh:.2f} mm/s:")
for e in events:
    print(f"     {e[0]}: {e[1]:.1f} mm/s")
out["C_maneuver_scan"] = {"median_mm_s": float(np.median(dv)), "threshold_mm_s": float(thresh), "events": events}
np.save(os.path.join(HERE, "results", "t5_dvscan.npy"), np.vstack([t[:-1] - t[0], dv]))

# ---- D. Lambert vs the real departure / arrival ----------------------------
jd_dep, jd_arr = jd("2020-07-30 12:53"), jd("2021-02-18 20:55")
_, e = horizons("399", "2020-07-30 12:53", "2020-07-30 13:53", "1 h", center="500@10")
_, m = horizons("4", "2021-02-18 20:55", "2021-02-18 21:55", "1 h", center="500@10")
v1, v2, _ = lambert(e[0, :3], m[0, :3], (jd_arr - jd_dep) * DAY, GM["10"])
c3_lam = float(np.sum((v1 - e[0, 3:]) ** 2)); vinf_lam = float(np.linalg.norm(v2 - m[0, 3:]))
# actual: geocentric energy one day after launch, Mars-centric energy on approach
_, g = horizons("-168", "2020-07-31 13:00", "2020-07-31 14:00", "1 h", center="500@399")
c3_act = float(np.sum(g[0, 3:] ** 2) - 2 * GM["399"] / np.linalg.norm(g[0, :3]))
_, a = horizons("-168", "2021-02-16 20:00", "2021-02-16 21:00", "1 h", center="500@499")
vinf_act = float(np.sqrt(np.sum(a[0, 3:] ** 2) - 2 * GM["4"] / np.linalg.norm(a[0, :3])))
print(f"D  Lambert C3 {c3_lam:.2f} km^2/s^2 vs actual {c3_act:.2f};  arrival v_inf {vinf_lam:.3f} vs actual {vinf_act:.3f} km/s")
out["D_lambert"] = {"tof_days": jd_arr - jd_dep, "C3_lambert": c3_lam, "C3_actual": c3_act,
                    "vinf_arrival_lambert": vinf_lam, "vinf_arrival_actual": vinf_act}
json.dump(out, open(os.path.join(HERE, "results", "t5.json"), "w"), indent=1)
