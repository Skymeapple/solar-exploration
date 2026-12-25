"""Test 7: Earth->Mars launch windows 2005-2037 from Lambert on JPL Horizons ephemerides.

  * Coarse scan (5-day grid) of every departure date to find the windows.
  * Fine porkchop (1-day departure, 2-day arrival grid) per window: minimum-C3
    type I (< 180 deg) and type II (> 180 deg) transfers, arrival v_inf, launch
    asymptote declination (DLA), departure delta-v from a 400 km circular LEO, and
    the C3 needed for fast transits (TOF <= 180 / 150 / 120 days).
  * A second optimum: minimum total impulsive delta-v = departure from 400 km LEO
    + Mars orbit insertion into 250 x 33,000 km (what an orbiter actually pays).
  * Validation: the seven missions of t6 are placed on their windows (actual
    launch/arrival from t6.json) and compared with both optima.
Ephemerides: Earth (399) and Mars (499) heliocentric, ICRF, TDB, daily, cached.
"""
import json, os
import numpy as np

from horizons_lib import HERE, DAY, GM, ECL_N, horizons, jd, cal, lambert

MU_E, R_LEO = GM["399"], 6378.137 + 400.0
t_e, E = horizons("399", "2005-01-01", "2038-12-31", "1 d", center="500@10")
t_m, M = horizons("499", "2005-01-01", "2039-12-31", "1 d", center="500@10")
i_e = {int(np.floor(t)): k for k, t in enumerate(t_e)}   # floor: round() is banker's rounding on x.5
i_m = {int(np.floor(t)): k for k, t in enumerate(t_m)}


def solve(jd_dep, jd_arr):
    e, m = E[i_e[int(np.floor(jd_dep))]], M[i_m[int(np.floor(jd_arr))]]
    try:
        v1, v2, dnu = lambert(e[:3], m[:3], (jd_arr - jd_dep) * DAY, GM["10"])
    except (ValueError, RuntimeError, FloatingPointError):
        return None
    vinf_d = v1 - e[3:]
    return {"C3": float(vinf_d @ vinf_d), "vinf_arr": float(np.linalg.norm(v2 - m[3:])), "dnu": float(dnu),
            "DLA": float(np.degrees(np.arcsin(vinf_d[2] / np.linalg.norm(vinf_d))))}


def dv_leo(c3):
    return np.sqrt(c3 + 2 * MU_E / R_LEO) - np.sqrt(MU_E / R_LEO)


MU_M, R_M = GM["499"], 3389.5
RP, RA = R_M + 250.0, R_M + 33000.0     # capture orbit 250 x 33,000 km (about 1 sol)


def dv_moi(vinf):
    """Impulsive Mars orbit insertion at 250 km periapsis into the 250 x 33,000 km orbit."""
    return np.sqrt(vinf ** 2 + 2 * MU_M / RP) - np.sqrt(MU_M * (2 / RP - 2 / (RP + RA)))


def v_entry(vinf, alt=125.0):
    return np.sqrt(vinf ** 2 + 2 * MU_M / (R_M + alt))


np.seterr(all="ignore")
# ---- coarse scan: min C3 over TOF 100-450 d for each departure day ----------
deps = np.arange(jd("2005-01-01 00:00"), jd("2038-01-01 00:00"), 5.0)
best = []
for d in deps:
    c = [solve(d, d + tof) for tof in range(100, 451, 5)]
    c = [x["C3"] for x in c if x and x["dnu"] < 179 or x and x["dnu"] > 181]
    best.append(min(c) if c else np.inf)
best = np.array(best)
# windows = local minima below 40 km^2/s^2, at least 400 days apart
idx = [i for i in range(1, len(best) - 1) if best[i] <= best[i - 1] and best[i] <= best[i + 1] and best[i] < 40]
wins = []
for i in sorted(idx, key=lambda i: best[i]):
    if all(abs(deps[i] - deps[j]) > 400 for j in wins):
        wins.append(i)
wins = sorted(wins)

# ---- fine porkchop per window ---------------------------------------------
windows = []
for i in wins:
    d0 = deps[i]
    dep_grid = np.arange(d0 - 70, d0 + 71, 1.0)
    tof_grid = np.arange(90, 451, 2.0)
    C3 = np.full((len(dep_grid), len(tof_grid)), np.nan); VA = C3.copy(); DNU = C3.copy()
    for a, d in enumerate(dep_grid):
        for b, tof in enumerate(tof_grid):
            s = solve(d, d + tof)
            if s and abs(s["dnu"] - 180) > 2:
                C3[a, b], VA[a, b], DNU[a, b] = s["C3"], s["vinf_arr"], s["dnu"]
    w = {"label": cal(d0, "%Y"), "dep_grid": [float(dep_grid[0]), 1.0], "tof_grid": [float(tof_grid[0]), 2.0]}
    for typ, mask in (("I", DNU < 180), ("II", DNU > 180)):
        cc = np.where(mask, C3, np.inf)
        a, b = np.unravel_index(np.argmin(cc), cc.shape)
        s = solve(dep_grid[a], dep_grid[a] + tof_grid[b])
        w[f"type_{typ}"] = {"depart": cal(dep_grid[a], "%Y-%m-%d"), "arrive": cal(dep_grid[a] + tof_grid[b], "%Y-%m-%d"),
                             "tof_d": float(tof_grid[b]), "C3": s["C3"], "vinf_arr": s["vinf_arr"], "DLA_deg": s["DLA"],
                             "dv_from_LEO400_km_s": float(dv_leo(s["C3"]))}
        tot = np.where(mask, dv_leo(C3) + dv_moi(VA), np.inf)
        a, b = np.unravel_index(np.argmin(tot), tot.shape)
        w[f"type_{typ}_min_total"] = {"depart": cal(dep_grid[a], "%Y-%m-%d"), "tof_d": float(tof_grid[b]),
                                      "C3": float(C3[a, b]), "vinf_arr": float(VA[a, b]),
                                      "dv_LEO": float(dv_leo(C3[a, b])), "dv_MOI": float(dv_moi(VA[a, b])),
                                      "dv_total": float(tot[a, b]), "entry_speed_km_s": float(v_entry(VA[a, b]))}
    for lim in (180, 150, 120):
        cc = np.where(tof_grid[None, :] <= lim, C3, np.inf)
        a, b = np.unravel_index(np.argmin(cc), cc.shape)
        w[f"fast_{lim}d"] = {"depart": cal(dep_grid[a], "%Y-%m-%d"), "tof_d": float(tof_grid[b]),
                             "C3": float(C3[a, b]), "vinf_arr": float(VA[a, b]), "dv_from_LEO400_km_s": float(dv_leo(C3[a, b]))}
    w["label"] = w["type_I"]["depart"][:4]       # name the window by its type-I optimum's year
    windows.append(w)
    np.savez_compressed(os.path.join(HERE, "results", f"t7_porkchop_{w['label']}.npz"),
                        dep=dep_grid, tof=tof_grid, C3=C3, VA=VA, DNU=DNU)
    t1, t2 = w["type_I"], w["type_II"]
    mt = min((w["type_I_min_total"], w["type_II_min_total"]), key=lambda x: x["dv_total"])
    print(f"{w['label']}: I  {t1['depart']} +{t1['tof_d']:.0f} d  C3 {t1['C3']:5.2f}  vinf {t1['vinf_arr']:.2f}  "
          f"DLA {t1['DLA_deg']:+5.1f} | II {t2['depart']} +{t2['tof_d']:.0f} d  C3 {t2['C3']:5.2f}  vinf {t2['vinf_arr']:.2f} | "
          f"C3 for <=150 d: {w['fast_150d']['C3']:.1f}, <=120 d: {w['fast_120d']['C3']:.1f} | min total dv "
          f"{mt['dv_total']:.3f} km/s ({mt['depart']} +{mt['tof_d']:.0f} d)", flush=True)

# ---- validation against the real missions (t6) -----------------------------
t6 = json.load(open(os.path.join(HERE, "results", "t6.json")))
val = {}
for name, r in t6.items():
    dep, arr = jd(r["launch_tdb"]), jd(r["arrival_tdb"])
    w = min(windows, key=lambda w: abs(w["dep_grid"][0] + 70 - dep))
    typ = r["transfer_type"]
    opt = w[f"type_{typ}"]
    s = solve(np.floor(dep - 0.5) + 0.5, np.floor(arr - 0.5) + 0.5)
    val[name] = {"window": w["label"], "type": typ, "lambert_C3_at_actual_dates": s["C3"], "actual_C3": r["C3_actual"],
                 "same_type_min_C3": opt["C3"], "C3_above_min_pct": 100 * (r["C3_actual"] / opt["C3"] - 1),
                 "launch_days_from_opt": dep - jd(opt["depart"] + " 00:00"),
                 "tof_days_vs_opt": r["tof_days"] - opt["tof_d"]}
    mt = w[f"type_{typ}_min_total"]
    act_tot = float(dv_leo(r["C3_actual"]) + dv_moi(r["vinf_actual"]))
    val[name].update({"actual_dv_total": act_tot, "window_min_dv_total": mt["dv_total"],
                      "dv_total_above_min_pct": 100 * (act_tot / mt["dv_total"] - 1),
                      "launch_days_from_min_total": dep - jd(mt["depart"] + " 00:00")})
    print(f"  {name:11s} {w['label']} type {typ}: actual C3 {r['C3_actual']:5.2f} vs type-{typ} min {opt['C3']:5.2f} "
          f"(+{val[name]['C3_above_min_pct']:.0f}%), launch {val[name]['launch_days_from_opt']:+.0f} d, "
          f"TOF {val[name]['tof_days_vs_opt']:+.0f} d vs optimum | total dv {act_tot:.3f} vs min {mt['dv_total']:.3f} "
          f"({val[name]['dv_total_above_min_pct']:+.1f}%), launch {val[name]['launch_days_from_min_total']:+.0f} d")
json.dump({"windows": windows, "validation": val, "coarse": {"dep": deps.tolist(), "minC3": best.tolist()}},
          open(os.path.join(HERE, "results", "t7.json"), "w"), indent=1)
