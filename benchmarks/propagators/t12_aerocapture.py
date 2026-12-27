"""Test 12: aerocapture at Mars for the fast crew transfers.

Section 10 (t11) found that a guided direct entry at 11.7-13 km/s (2031 and 2028 <=120-day
crew transfers) cannot stay under a 5 g crew limit. Here the ship instead makes one pass
through the atmosphere, leaves it below escape speed into a 250 x 33,000 km orbit (the
propulsive-capture orbit of t9), and lands later from that orbit at about 4.6 km/s.

Same planar dynamics, ship aerodynamics (Newtonian cylinder, L/D 0.47) and Mars density
profiles as t11 (measured from the Horizons InSight / MSL / Mars 2020 entries). Computed:
  * the classic constant-bank aerocapture corridor (steep edge: full lift up reaches the
    target apoapsis; shallow edge: full lift down does) and its peak deceleration;
  * a two-phase scheme: full lift up until the pull-up, then the constant bank that hits
    the target apoapsis (solved by bisection), and its lowest peak deceleration;
  * how much a higher target apoapsis (up to near the sphere of influence) helps;
  * robustness: the bank needed when the air is InSight-like instead of MSL-like;
  * the periapsis-raise burn, the later entry from orbit, and, where the pass still
    exceeds 5 g, the retro-burn just before the pass that brings it under 5 g and what that
    costs in payload.
Convective heating only (Sutton-Graves); CO2 radiative heating is not modelled.
"""
import json, math, os
import multiprocessing as mp
Pool = mp.get_context("fork").Pool   # workers inherit the loaded tables; no re-import
import numpy as np
from scipy.integrate import solve_ivp

from horizons_lib import HERE, GM

R = lambda f: os.path.join(HERE, "results", f)
G0 = 9.80665
MU = GM["499"] * 1e9
RM = 3396.19e3
H0 = 125e3
K_SG = 1.9027e-4

t11 = json.load(open(R("t11.json")))
t9 = json.load(open(R("t9.json")))
SHIP = t11["assumptions"]["ship"]
G_CREW = t11["assumptions"]["g_limit"]["crew"]
cp = ((1.2 + 1) ** 2 / (4 * 1.2)) ** (1.2 / 0.2) * 4 / 2.2           # modified Newtonian, gamma 1.2
a_ = math.radians(SHIP["alpha_deg"])
CN = 2 / 3 * cp * math.sin(a_) ** 2
CD, CL = CN * math.sin(a_), CN * math.cos(a_)
AREF = SHIP["diameter_m"] * SHIP["length_m"]
M_ENTRY = 250e3
CDA_M, CLA_M = CD * AREF / M_ENTRY, CL * AREF / M_ENTRY
RA_TARGET = RM + 33000e3
out = {"ship": {"CD": CD, "CL": CL, "L/D": CL / CD, "mass_t": M_ENTRY / 1e3}, "target_apoapsis_km": 33000}


def make_rho(name):
    d = t11["density"][name]
    c = np.array(d["fit"]); lo, hi = d["h_range_km"]; dc = np.polyder(c)
    hs = np.arange(-10.0, 300.0, 0.05)
    hc = np.clip(hs, lo, hi)
    tab = np.polyval(c, hc) + np.polyval(dc, hc) * (hs - hc)
    return lambda hk: math.exp(np.interp(hk, hs, tab))


RHO = {n: make_rho(n) for n in ("MSL", "InSight")}


def apoapsis(h, v, g):
    r = RM + h
    en = v * v / 2 - MU / r
    if en >= 0:
        return math.inf
    a = -MU / (2 * en); hh = r * v * math.cos(g)
    e = math.sqrt(max(0.0, 1 - hh * hh / (MU * a)))
    return a * (1 + e), a * (1 - e)


def fly(v0, g0, cos1, cos2=None, atm="MSL"):
    """One pass from the entry interface. cos2=None: constant bank cos1. Otherwise cos1
    until the pull-up (flight-path angle back to zero), then cos2. Returns exit apoapsis
    (inf if hyperbolic, -inf if it does not leave the atmosphere), periapsis, peak g, heat."""
    rho = RHO[atm]
    st = {"peak": 0.0}

    def rhs(t, s, cb):
        h, v, g, q = s
        r = RM + h; rh = rho(h / 1e3)
        D = 0.5 * rh * v * v * CDA_M; L = 0.5 * rh * v * v * CLA_M
        gr = MU / r ** 2
        return [v * math.sin(g), -D - gr * math.sin(g), (L * cb - (gr - v * v / r) * math.cos(g)) / v,
                K_SG * math.sqrt(rh / SHIP["nose_radius_m"]) * v ** 3]

    ex = lambda t, s, cb: s[0] - (H0 + 1.0); ex.terminal, ex.direction = True, 1
    deep = lambda t, s, cb: min(s[0] - 15e3, s[1] - 1500.0); deep.terminal = True   # too low or too slow to leave
    pull = lambda t, s, cb: s[2]; pull.terminal, pull.direction = True, 1
    s0 = [H0, v0, math.radians(g0), 0.0]
    segs = []
    if cos2 is None:
        sol = solve_ivp(rhs, (0, 5000), s0, args=(cos1,), events=[ex, deep], rtol=1e-8, atol=1e-6, max_step=5.0)
        segs.append(sol)
    else:
        s1 = solve_ivp(rhs, (0, 5000), s0, args=(cos1,), events=[ex, deep, pull], rtol=1e-8, atol=1e-6, max_step=5.0)
        segs.append(s1)
        y1 = s1.y[:, -1]
        if len(s1.t_events[2]) and y1[0] > 15e3 and y1[1] > 1500.0:   # pulled up and still able to leave
            sol = solve_ivp(rhs, (0, 3000), y1, args=(cos2,), events=[ex, deep], rtol=1e-8, atol=1e-6,
                            max_step=5.0)
            segs.append(sol)
        else:
            sol = s1
    peak, qmax = 0.0, 0.0
    for sg in segs:
        h, v = sg.y[0], sg.y[1]
        rh = np.array([rho(x / 1e3) for x in h])
        peak = max(peak, float(np.max(0.5 * rh * v * v * math.hypot(CDA_M, CLA_M)) / G0))
        qmax = max(qmax, float(np.max(K_SG * np.sqrt(rh / SHIP["nose_radius_m"]) * v ** 3)) / 1e4)
    h, v, g, Q = sol.y[:, -1]
    if len(sol.t_events[0]) == 0:
        return -math.inf, None, peak, qmax, Q / 1e6
    ap = apoapsis(h, v, g)
    if ap == math.inf:
        return math.inf, None, peak, qmax, Q / 1e6
    return ap[0], ap[1], peak, qmax, Q / 1e6


def fly_hold(v0, g0, v_switch, atm="MSL"):
    """Lift up until the pull-up, then roll the lift vector to hold altitude (the guided entry
    of t11) until the speed has fallen to v_switch, then full lift up to climb out."""
    rho = RHO[atm]

    def rhs(t, s, mode):
        h, v, g, q = s
        r = RM + h; rh = rho(h / 1e3)
        D = 0.5 * rh * v * v * CDA_M; L = 0.5 * rh * v * v * CLA_M
        gr = MU / r ** 2
        if mode == 1:
            need = v * (-g) / 10.0 + (gr - v * v / r) * math.cos(g)
            cb = max(-1.0, min(1.0, need / L)) if L > 1e-9 else 1.0
        else:
            cb = 1.0
        return [v * math.sin(g), -D - gr * math.sin(g), (L * cb - (gr - v * v / r) * math.cos(g)) / v,
                K_SG * math.sqrt(rh / SHIP["nose_radius_m"]) * v ** 3]

    ex = lambda t, s, m: s[0] - (H0 + 1.0); ex.terminal, ex.direction = True, 1
    deep = lambda t, s, m: min(s[0] - 15e3, s[1] - 1500.0); deep.terminal = True
    sw = lambda t, s, m: s[1] - v_switch; sw.terminal = True
    s1 = solve_ivp(rhs, (0, 5000), [H0, v0, math.radians(g0), 0.0], args=(1,), events=[ex, deep, sw],
                   rtol=1e-8, atol=1e-6, max_step=5.0)
    segs = [s1]; sol = s1
    y1 = s1.y[:, -1]
    if len(s1.t_events[2]) and y1[0] > 15e3 and y1[1] > 1500.0:
        sol = solve_ivp(rhs, (0, 5000), s1.y[:, -1], args=(2,), events=[ex, deep], rtol=1e-8, atol=1e-6, max_step=5.0)
        segs.append(sol)
    peak, qmax = 0.0, 0.0
    for sg in segs:
        h, v = sg.y[0], sg.y[1]
        rh = np.array([rho(x / 1e3) for x in h])
        peak = max(peak, float(np.max(0.5 * rh * v * v * math.hypot(CDA_M, CLA_M)) / G0))
        qmax = max(qmax, float(np.max(K_SG * np.sqrt(rh / SHIP["nose_radius_m"]) * v ** 3)) / 1e4)
    h, v, g, Q = sol.y[:, -1]
    if len(sol.t_events[0]) == 0:
        return -math.inf, None, peak, qmax, Q / 1e6
    ap = apoapsis(h, v, g)
    if ap == math.inf:
        return math.inf, None, peak, qmax, Q / 1e6
    return ap[0], ap[1], peak, qmax, Q / 1e6


def solve_hold(v0, g0, atm="MSL", ra_t=RA_TARGET):
    """Switch speed of the hold-then-exit scheme that reaches the target apoapsis."""
    a, b = 4500.0, v0 - 1.0              # below ~4.8 km/s at 125 km the ship cannot leave anyway
    if fly_hold(v0, g0, b, atm)[0] < ra_t or fly_hold(v0, g0, a, atm)[0] > ra_t:
        return None
    for _ in range(22):
        m = (a + b) / 2
        a, b = (m, b) if fly_hold(v0, g0, m, atm)[0] < ra_t else (a, m)
    r = fly_hold(v0, g0, (a + b) / 2, atm)
    if not (0.98 * ra_t < r[0] < 1.02 * ra_t):
        return None
    return {"v_switch": (a + b) / 2, "ra_km": (r[0] - RM) / 1e3, "rp_km": (r[1] - RM) / 1e3 if r[1] else None,
            "peak_g": r[2], "peak_q_Wcm2": r[3], "heat_MJm2": r[4]}


def solve_bank(v0, g0, two_phase, atm="MSL", ra_t=RA_TARGET):
    """Bank (cosine) that reaches the target apoapsis; None if outside the corridor."""
    f = (lambda c: fly(v0, g0, 1.0, c, atm)) if two_phase else (lambda c: fly(v0, g0, c, None, atm))
    hi = f(1.0)
    lo = f(-1.0)
    if hi[0] < ra_t or lo[0] > ra_t:
        return None
    a, b = -1.0, 1.0
    for _ in range(22):
        m = (a + b) / 2
        a, b = (a, m) if f(m)[0] > ra_t else (m, b)
    r = f((a + b) / 2)
    return {"cos_bank": (a + b) / 2, "ra_km": (r[0] - RM) / 1e3, "rp_km": (r[1] - RM) / 1e3 if r[1] else None,
            "peak_g": r[2], "peak_q_Wcm2": r[3], "heat_MJm2": r[4]}


def corridor(v0, atm="MSL", ra_t=RA_TARGET):
    """Constant-bank corridor edges by bisection on entry angle."""
    def edge(cb):
        lo, hi = -2.0, -30.0                                     # shallow ... steep
        if fly(v0, lo, cb, None, atm)[0] < ra_t:
            return None
        for _ in range(25):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if fly(v0, m, cb, None, atm)[0] > ra_t else (lo, m)
        return (lo + hi) / 2
    steep, shallow = edge(1.0), edge(-1.0)
    return steep, shallow


def best_pass(v0, atm="MSL", ra_t=RA_TARGET, n=12):
    steep, shallow = corridor(v0, atm, ra_t)
    res = {"steep_deg": steep, "shallow_deg": shallow, "width_deg": (shallow - steep) if steep and shallow else None}
    if not res["width_deg"]:
        return res
    best = {"const": None, "two": None, "hold": None}
    two, hold = [], []
    # the lowest loads sit just inside the shallow edge, so sample it densely there
    gs = sorted(set([shallow - d for d in (0.01, 0.03, 0.1, 0.2, 0.35)] + list(np.linspace(shallow, steep, n))),
                reverse=True)
    for g in gs:
        for mode in ("const", "two", "hold"):
            s = solve_hold(v0, g, atm, ra_t) if mode == "hold" else solve_bank(v0, g, mode == "two", atm, ra_t)
            if s and mode == "two":
                two.append(g)
            if s and mode == "hold":
                hold.append(g)
            if s and (best[mode] is None or s["peak_g"] < best[mode]["peak_g"]):
                best[mode] = s | {"gamma_deg": float(g)}
    res.update({"const_best": best["const"], "two_best": best["two"], "hold_best": best["hold"],
                "two_phase_width_deg": (max(two) - min(two)) if two else None,
                "hold_width_deg": (max(hold) - min(hold)) if hold else None})
    return res


def best_of(b):
    """Lowest-peak-g pass among the three schemes, with its scheme name."""
    c = [(b.get(k), k) for k in ("const_best", "two_best", "hold_best") if b.get(k)]
    if not c:
        return None
    s, k = min(c, key=lambda x: x[0]["peak_g"])
    return s | {"scheme": k.replace("_best", "")}


# ---- 1. every outbound case from t9 / t11 -------------------------------------------
def _case(r):
    return best_pass(r["v_entry"] * 1e3)


def _speed(v):
    return best_pass(v * 1e3, n=10)


with Pool(4) as pool:
    results = pool.map(_case, t11["mars_entry"])
rows = []
for r, b in zip(t11["mars_entry"], results):
    b.update({"window": r["window"], "profile": r["profile"], "v_entry": r["v_entry"],
              "direct_guided_min_g": r["guided_min_peak_g"]})
    b["best"] = best_of(b)
    rows.append(b)
    c, t, hb = b.get("const_best"), b.get("two_best"), b.get("hold_best")
    hs = f"{hb['peak_g']:.1f} g" if hb else "-"
    print(f"{r['window']} {r['profile']:22s} v {r['v_entry']:5.2f} km/s | corridor {b['width_deg']:.2f} deg "
          f"[{b['shallow_deg']:.2f}, {b['steep_deg']:.2f}] | min peak: const bank {c['peak_g']:.1f} g, "
          f"two-phase {t['peak_g']:.1f} g, hold-then-exit {hs} (direct guided entry {r['guided_min_peak_g']:.1f} g) | "
          f"best: q {b['best']['peak_q_Wcm2']:.0f} W/cm^2, load {b['best']['heat_MJm2']:.0f} MJ/m^2", flush=True)
out["passes"] = rows

# ---- 2. does a higher target apoapsis help? (2028 <=120 d) ----------------------------
v_hard = next(r for r in rows if r["window"] == "2028" and "120" in r["profile"])["v_entry"] * 1e3
apo = {}
APO = (5000, 33000, 100000, 300000, 500000)
with Pool(4) as pool:
    apo_res = pool.starmap(best_pass, [(v_hard, "MSL", RM + ra * 1e3, 10) for ra in APO])
for ra_km, b in zip(APO, apo_res):
    bb = best_of(b)
    apo[ra_km] = {"min_g": bb["peak_g"] if bb else None, "scheme": bb["scheme"] if bb else None,
                  "width_deg": b["width_deg"]}
    print(f"2028 <=120 d, target apoapsis {ra_km:6d} km: min peak {apo[ra_km]['min_g']:.2f} g ({apo[ra_km]['scheme']}), "
          f"corridor {b['width_deg']:.2f} deg", flush=True)
v_inf_exit = {ra: math.sqrt(2 * MU / (RM + H0) - 2 * MU / (2 * RM + H0 + ra * 1e3)) for ra in apo}
print("   speed needed at 125 km to reach that apoapsis: " +
      ", ".join(f"{ra}: {v/1e3:.3f} km/s" for ra, v in v_inf_exit.items()) +
      f" (escape {math.sqrt(2 * MU / (RM + H0))/1e3:.3f} km/s)")
out["apoapsis_sensitivity"] = apo

# ---- 3. robustness to the atmosphere ----------------------------------------------------
rob = {}
for r in rows:
    if "crew" not in r["profile"] or not r.get("best"):
        continue
    bb = r["best"]; g = bb["gamma_deg"]; v0 = r["v_entry"] * 1e3
    alt = solve_hold(v0, g, "InSight") if bb["scheme"] == "hold" else \
        solve_bank(v0, g, bb["scheme"] == "two", "InSight")
    rob[f"{r['window']} {r['profile']}"] = {"gamma_deg": g, "scheme": bb["scheme"], "MSL": bb, "InSight": alt}
    print(f"robustness {r['window']} {r['profile']:14s} ({bb['scheme']}, {g:.2f} deg): peak {bb['peak_g']:.1f} g with MSL air -> "
          + (f"{alt['peak_g']:.1f} g with InSight air" if alt else "target apoapsis unreachable with InSight air"),
          flush=True)
out["robustness"] = rob

# ---- 4. after the pass: periapsis raise and entry from orbit --------------------------
r0 = next(r for r in rows if r["window"] == "2028" and "120" in r["profile"])["best"]
ra, rp = RM + r0["ra_km"] * 1e3, RM + r0["rp_km"] * 1e3
v_apo = math.sqrt(MU * (2 / ra - 2 / (ra + rp)))
v_apo2 = math.sqrt(MU * (2 / ra - 2 / (ra + RM + 250e3)))
a2 = (ra + RM + 250e3) / 2
v_ei_orbit = math.sqrt(MU * (2 / (RM + H0) - 1 / a2))
print(f"\nafter the pass: periapsis {r0['rp_km']:.0f} km -> raise to 250 km at apoapsis: {v_apo2 - v_apo:.1f} m/s; "
      f"later entry from 250 x 33,000 km reaches 125 km at {v_ei_orbit/1e3:.2f} km/s")
out["periapsis_raise_m_s"] = v_apo2 - v_apo
out["entry_speed_from_orbit_km_s"] = v_ei_orbit / 1e3

# ---- 5. where the pass is still above 5 g: retro-burn just before it --------------------
grid = np.arange(7.0, 13.01, 1.0)
curve = []
with Pool(4) as pool:
    sp = pool.map(_speed, list(grid))
for v, b in zip(grid, sp):
    bb = best_of(b)
    curve.append(bb["peak_g"] if bb else np.nan)
    print(f"   v {v:4.1f} km/s: min peak {curve[-1]:.2f} g ({bb['scheme'] if bb else '-'})", flush=True)
curve = np.array(curve)
ok = ~np.isnan(curve)
v5 = float(np.interp(G_CREW, curve[ok], grid[ok]))
print(f"aerocapture (best scheme) stays under {G_CREW:.0f} g up to an entry speed of {v5:.2f} km/s")
out["min_g_vs_speed"] = {"v_km_s": grid.tolist(), "min_peak_g": curve.tolist(), "v_at_limit_km_s": v5}

# ---- 6. with a navigation margin: aim 0.5 deg inside the shallow edge -------------------
MARGIN = 0.5                                    # deg, ASSUMED entry-angle delivery margin


def at_margin(v0, atm="MSL"):
    st, sh = corridor(v0, atm)
    if not st:
        return None
    g = sh - MARGIN
    c = [(solve_bank(v0, g, False, atm), "const"), (solve_bank(v0, g, True, atm), "two"), (solve_hold(v0, g, atm), "hold")]
    c = [(x, k) for x, k in c if x]
    if not c:
        return None
    x, k = min(c, key=lambda z: z[0]["peak_g"])
    return x | {"scheme": k, "gamma_deg": g}


with Pool(4) as pool:
    mg = pool.map(at_margin, [v * 1e3 for v in grid])
curve_m = np.array([m["peak_g"] if m else np.nan for m in mg])
okm = ~np.isnan(curve_m)
v5m = float(np.interp(G_CREW, curve_m[okm], grid[okm]))
print("with a 0.5 deg margin inside the shallow edge: " + ", ".join(f"{v:.0f} km/s {g:.2f} g" for v, g in zip(grid, curve_m)) +
      f"; under {G_CREW:.0f} g up to {v5m:.2f} km/s")
out["min_g_vs_speed"]["with_margin"] = {"margin_deg": MARGIN, "peak_g": curve_m.tolist(), "v_at_limit_km_s": v5m}

c_vac = t9["isp_vac"] * G0 / 1e3
c_sl = t9["isp_sea_level_nozzle_on_mars"] * G0 / 1e3
dv_land = t11["landing_dv_used"] / 1e3
VEH = t9["assumptions"]
hyb = []
for r in rows:
    if "crew" not in r["profile"]:
        continue
    pre = max(0.0, r["v_entry"] - v5)
    pre_m = max(0.0, r["v_entry"] - v5m)
    b9 = next(b for b in t9["outbound"] if b["window"] == r["window"] and b["profile"] == r["profile"])
    dv_vac = b9["dv_aerocapture_case"] + pre + (v_apo2 - v_apo) / 1e3
    k = math.exp(dv_vac / c_vac) * math.exp(dv_land / c_sl)
    payload = VEH["prop_capacity_t"] / (k - 1) - VEH["dry_mass_t"]
    prop_pre = M_ENTRY / 1e3 * (math.exp(pre / c_vac) - 1)
    k_m = math.exp((dv_vac - pre + pre_m) / c_vac) * math.exp(dv_land / c_sl)
    payload_m = VEH["prop_capacity_t"] / (k_m - 1) - VEH["dry_mass_t"]
    hyb.append({"window": r["window"], "profile": r["profile"], "pre_burn_km_s": pre, "prop_pre_burn_t": prop_pre,
                "payload_t": payload, "aerocapture_g": r["best"]["peak_g"], "pre_burn_margin_km_s": pre_m,
                "payload_margin_t": payload_m})
    print(f"{r['window']} {r['profile']:14s}: pass {r['best']['peak_g']:.1f} g; pre-pass burn {pre*1e3:5.0f} m/s "
          f"({prop_pre:5.0f} t propellant at 250 t arrival mass); payload bound incl. landing burn {payload:5.0f} t | "
          f"with margin: burn {pre_m*1e3:5.0f} m/s, payload {payload_m:5.0f} t")
out["hybrid"] = hyb
json.dump(out, open(R("t12.json"), "w"), indent=1, default=float)
