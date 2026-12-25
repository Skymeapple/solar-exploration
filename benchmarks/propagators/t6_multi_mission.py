"""Test 6: cross-check the heliocentric model on seven Mars missions (JPL Horizons).

For every mission with a navigation-reconstructed Earth->Mars cruise in Horizons:
  1. Arrival epoch = closest approach to Mars (entry for landers, MOI for orbiters).
  2. Actual launch C3 from the geocentric energy 2 h after the trajectory starts
     (and 1 d after, as a consistency check); actual arrival v_inf from the
     Mars-centric energy 3 d before arrival.
  3. Lambert (Sun only, launch epoch -> arrival epoch) C3 and v_inf vs actual.
  4. Daily velocity-residual scan with the n-body + Sun-GR model -> maneuver days
     and the longest maneuver-free arc.
  5. Orbit-determination-style fit on that arc: initial state + SRP, with three
     SRP models (none / cannonball Cr*A/m / radial-transverse-normal), and a
     predictive test: fit the first half, predict the second half.
Usage: python t6_multi_mission.py [mission-name ...]
"""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares

from horizons_lib import (HERE, DAY, GM, PLANETS, R_MARS, horizons, jd, cal, Ephemeris,
                          propagate, lambert)

# (Horizons id, cruise trajectory start (TDB, from Horizons' notes), arrival search end, launch mass kg or None)
MISSIONS = {
    "MRO":       ("-74",  "2005-08-12 12:42", "2006-03-11 00:00", 2180),
    "MSL":       ("-76",  "2011-11-26 15:52", "2012-08-06 05:03", 3893),
    "MAVEN":     ("-202", "2013-11-18 19:22", "2014-09-23 00:00", 2550),
    "TGO":       ("-143", "2016-03-14 08:14", "2016-10-20 00:00", None),
    "InSight":   ("-189", "2018-05-05 12:39", "2018-11-26 19:40", None),
    "Hope (EMM)": ("-62", "2020-07-19 23:07", "2021-02-10 00:00", 1350),
    "Mars 2020": ("-168", "2020-07-30 12:53", "2021-02-18 20:37", None),
}
RTOL = 1e-11


def shift(s, hours):
    return cal(jd(s) + hours / 24.0)


def energy(state, mu):
    return 0.5 * state[3:] @ state[3:] - mu / np.linalg.norm(state[:3])


def scan(eph, t, sc, k, i0, i1):
    dv = np.full(len(t) - 1, np.nan)
    for i in range(i0, i1):
        p = propagate(eph, PLANETS, sc[i], t[i], t[i:i + 2], k, gr=True, rtol=RTOL)[-1]
        dv[i] = np.linalg.norm(p[3:] - sc[i + 1, 3:]) * 1e6   # mm/s
    return dv


def quiet_arcs(dv, i0, i1, thresh):
    arcs, a = [], None
    for i in range(i0, i1):
        if dv[i] <= thresh:
            a = i if a is None else a
        else:
            if a is not None:
                arcs.append((a, i)); a = None   # states a..i are free of events between them
    if a is not None:
        arcs.append((a, i1))
    return sorted(arcs, key=lambda x: x[1] - x[0], reverse=True)


def od_fit(eph, t, sc, model="cannonball", start=None):
    """Least-squares fit of the initial state and the SRP parameters to positions.
    model: 'none' (state only), 'cannonball' (+Cr*A/m) or 'rtn' (+k_R, k_T, k_N)."""
    s0 = sc[0].copy()
    npar = {"none": 6, "cannonball": 7, "rtn": 9}[model]

    def unpack(x):
        s = s0 + np.concatenate([x[:3], x[3:6] * 1e-6])       # km, mm/s
        k = {"none": 0.0, "cannonball": x[6] * 1e-3 if npar > 6 else 0.0,
             "rtn": x[6:9] * 1e-3 if npar > 6 else 0.0}[model]
        return s, k

    def resid(x):
        s, k = unpack(x)
        return (propagate(eph, PLANETS, s, t[0], t, k, gr=True, rtol=RTOL)[:, :3] - sc[:, :3]).ravel()

    x0 = np.zeros(npar)
    if npar > 6:
        x0[6] = 5.0
    if start is not None:      # warm start from a nested model's solution (avoids local minima)
        x0[:len(start)] = start
    # Finite-difference steps must sit far above integrator noise (~m at 2e8 km with rtol 1e-11):
    # diff_step 0.1 -> 100 m, 0.1 mm/s, 1e-4 m^2/kg per parameter unit.
    sol = least_squares(resid, x0, method="lm", diff_step=0.1, xtol=1e-10, ftol=1e-12, max_nfev=300)
    return unpack(sol.x), sol


only = set(sys.argv[1:])
results = {}
for name, (cid, start, end, mass) in MISSIONS.items():
    if only and name not in only:
        continue
    print(f"== {name} ({cid})", flush=True)
    eph = Ephemeris(cal(jd(start) - 1.5, "%Y-%m-%d"), cal(jd(end) + 1.5, "%Y-%m-%d"))
    t, sc = horizons(cid, shift(start, 2), end, "1 d")

    # 1. arrival: closest approach to Mars
    dmars = np.array([np.linalg.norm(sc[i, :3] - eph.pos("4", t[i])) for i in range(len(t))])
    iday = int(np.argmin(dmars))
    lo, hi = cal(t[iday] - 1), cal(min(t[iday] + 1, jd(end)))
    tm, sm = horizons(cid, lo, hi, "10 m", center="500@499")
    j = int(np.argmin(np.linalg.norm(sm[:, :3], axis=1)))
    jd_arr, r_min = tm[j], float(np.linalg.norm(sm[j, :3]))

    # 2. actual C3 and v_inf
    _, g2 = horizons(cid, shift(start, 2), shift(start, 3), "1 h", center="500@399")
    _, g24 = horizons(cid, shift(start, 24), shift(start, 25), "1 h", center="500@399")
    _, ma = horizons(cid, cal(jd_arr - 3), cal(jd_arr - 3 + 1 / 24), "1 h", center="500@499")
    c3_act, c3_act24 = 2 * energy(g2[0], GM["399"]), 2 * energy(g24[0], GM["399"])
    vinf_act = float(np.sqrt(2 * energy(ma[0], GM["499"])))

    # 3. Lambert
    jd_dep = jd(start)
    _, e = horizons("399", start, shift(start, 1), "1 h", center="500@10")
    _, m = horizons("499", cal(jd_arr), cal(jd_arr + 1 / 24), "1 h", center="500@10")
    v1, v2, dnu = lambert(e[0, :3], m[0, :3], (jd_arr - jd_dep) * DAY, GM["10"])
    c3_lam = float(np.sum((v1 - e[0, 3:]) ** 2)); vinf_lam = float(np.linalg.norm(v2 - m[0, 3:]))

    # 4. maneuver scan (skip 3 days near Earth and the last 5 days before arrival)
    i0, i1 = 3, max(4, iday - 5)
    dv0 = scan(eph, t, sc, 0.0, i0, i1)
    arcs = quiet_arcs(dv0, i0, i1, max(5 * np.nanmedian(dv0), 1.0))
    a, b = arcs[0]

    # 5. OD fit on the longest quiet arc, then rescan with the fitted SRP
    ta, sa = t[a:b + 1], sc[a:b + 1]
    (s_fit, k_fit), sol = od_fit(eph, ta, sa, "cannonball")
    res_srp = np.linalg.norm(sol.fun.reshape(-1, 3), axis=1)
    _, sol0 = od_fit(eph, ta, sa, "none")
    res_nosrp = np.linalg.norm(sol0.fun.reshape(-1, 3), axis=1)
    (_, k_rtn), solr = od_fit(eph, ta, sa, "rtn", start=sol.x)
    res_rtn = np.linalg.norm(solr.fun.reshape(-1, 3), axis=1)
    h = (b - a) // 2
    pred_err = {}
    warm = None
    for model in ("cannonball", "rtn"):
        (s_h, k_h), solh = od_fit(eph, ta[:h + 1], sa[:h + 1], model, start=warm)
        warm = solh.x
        pred = propagate(eph, PLANETS, s_h, ta[0], ta, k_h, gr=True, rtol=RTOL)
        pred_err[model] = float(np.linalg.norm(pred[-1, :3] - sa[-1, :3]))
    dv1 = scan(eph, t, sc, k_fit, i0, i1)
    thr = max(10 * np.nanmedian(dv1), 5.0)
    events = [(cal(t[i], "%Y-%m-%d"), float(dv1[i])) for i in range(i0, i1) if dv1[i] > thr]

    r = {
        "id": cid, "launch_tdb": start, "arrival_tdb": cal(jd_arr), "tof_days": float(jd_arr - jd_dep),
        "closest_approach_alt_km": r_min - R_MARS, "transfer_angle_deg": float(dnu),
        "transfer_type": "I" if dnu < 180 else "II",
        "C3_actual": float(c3_act), "C3_actual_1d": float(c3_act24), "C3_lambert": c3_lam,
        "vinf_actual": vinf_act, "vinf_lambert": vinf_lam,
        "scan_median_mm_s": float(np.nanmedian(dv1)), "scan_threshold_mm_s": float(thr),
        "maneuvers": events,
        "quiet_arc": [cal(t[a], "%Y-%m-%d"), cal(t[b], "%Y-%m-%d")], "quiet_arc_days": float(t[b] - t[a]),
        "fit_CrA_over_m": float(k_fit), "launch_mass_kg": mass,
        "postfit_rms_km_srp": float(np.sqrt(np.mean(res_srp ** 2))), "postfit_max_km_srp": float(res_srp.max()),
        "postfit_rms_km_nosrp": float(np.sqrt(np.mean(res_nosrp ** 2))),
        "postfit_rms_km_rtn": float(np.sqrt(np.mean(res_rtn ** 2))), "fit_kRTN": [float(x) for x in k_rtn],
        "predict_second_half_end_err_km": pred_err["cannonball"],
        "predict_second_half_end_err_km_rtn": pred_err["rtn"],
        "predict_horizon_days": float(ta[-1] - ta[h]),
    }
    results[name] = r
    np.save(os.path.join(HERE, "results", f"t6_scan_{cid}.npy"), np.vstack([t[:-1] - t[0], dv1]))
    print(f"   arrival {r['arrival_tdb']} (alt {r['closest_approach_alt_km']:.0f} km), TOF {r['tof_days']:.1f} d, "
          f"type {r['transfer_type']} ({dnu:.0f} deg)")
    print(f"   C3 actual {c3_act:.2f} (1 d: {c3_act24:.2f})  Lambert {c3_lam:.2f} km2/s2 | "
          f"v_inf actual {vinf_act:.3f}  Lambert {vinf_lam:.3f} km/s")
    print(f"   quiet arc {r['quiet_arc']} ({r['quiet_arc_days']:.0f} d): post-fit RMS {r['postfit_rms_km_srp']:.3f} km "
          f"(no SRP {r['postfit_rms_km_nosrp']:.1f}, RTN {r['postfit_rms_km_rtn']:.2f} km), Cr*A/m {k_fit:.4f} m2/kg, "
          f"kRTN {np.round(k_rtn, 4)}; predict {r['predict_horizon_days']:.0f} d -> "
          f"{pred_err['cannonball']:.1f} km (RTN {pred_err['rtn']:.1f} km)")
    print(f"   maneuver days (> {thr:.1f} mm/s): " + ", ".join(f"{d} {v:.0f}" for d, v in events), flush=True)
    path = os.path.join(HERE, "results", "t6.json")
    prev = json.load(open(path)) if os.path.exists(path) else {}
    prev.update(results)
    json.dump(prev, open(path, "w"), indent=1)
