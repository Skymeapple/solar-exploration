"""Test 9: delta-v and mass budget for a refilled, single-stage Raptor-class Mars ship.

Everything that can be computed is computed:
  * outbound energies: t7 (Lambert on Horizons ephemerides, validated in t6/t7);
  * return energies: the same Lambert machinery for Mars -> Earth windows;
  * finite-burn (gravity) losses: numerical powered-flight integration for
    trans-Mars injection from LEO, Mars orbit insertion, ascent from the Martian
    surface and Mars escape;
  * course-correction allowance: from the maneuvers measured in t6;
  * engine Isp: from t8 (CEA / Cantera, ideal x an efficiency range).
Vehicle numbers (dry mass, tank capacity, tanker load, thrust-to-weight) are
ASSUMPTIONS in the block below, not official figures for any real vehicle.
"""
import json, math, os
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

from horizons_lib import HERE, DAY, GM, horizons, jd, cal, lambert

G0 = 9.80665e-3          # km/s^2
R = lambda f: os.path.join(HERE, "results", f)

# ------------------------------------------------------------------ ASSUMPTIONS
VEHICLE = {
    "dry_mass_t": 120.0,          # ship dry mass incl. reserves for landing hardware
    "prop_capacity_t": 1200.0,    # usable methalox capacity
    "tanker_load_t": 100.0,       # propellant delivered to the depot per tanker flight
    "tw_vacuum": 0.3,             # thrust/weight at start of TMI and MOI (Earth g0)
    "tw_mars_ascent": 1.5,        # thrust/weight at Mars liftoff (Mars surface gravity)
    "eta_isp": 0.955,             # delivered / ideal Isp (t8 assumed range 0.94-0.97)
}
LEO_ALT, LMO_ALT = 400.0, 250.0
TCM_ALLOWANCE = 0.020             # km/s, see derivation below
# -------------------------------------------------------------------------------

t8 = json.load(open(R("t8.json")))
ref = t8["design"]["reference"]
ISP_VAC = VEHICLE["eta_isp"] * ref["ideal_vac_Isp"]                       # vacuum-nozzle engines
ISP_SLN = VEHICLE["eta_isp"] * t8["design"]["sea_level"]["35"]["Isp_vac"]  # sea-level nozzle, ~vacuum on Mars
OF = ref["MR"]

MU_E, RE = GM["399"], 6378.137
MU_M, RM = GM["499"], 3389.5
OMEGA_M = 2 * math.pi / (24.6229 * 3600)           # Mars sidereal rotation, rad/s
G_MARS = MU_M / RM ** 2


# ---- course-correction allowance from the seven measured cruises (t6) ----------
t6 = json.load(open(R("t6.json")))
tcm = {n: sum(v for _, v in r["maneuvers"] if v >= 100) / 1e6 for n, r in t6.items() if n != "TGO"}
assert TCM_ALLOWANCE > max(tcm.values()), "allowance must cover every measured ballistic cruise"


# ---- finite-burn simulations --------------------------------------------------
def burn_from_circular(mu, r0, c3_target, tw, isp, g_ref):
    """Tangential burn from a circular orbit until specific energy = c3/2 (planar).
    tw is thrust / (m0 * g_ref). Returns (finite dv, impulsive dv) in km/s."""
    c = isp * G0
    a0 = tw * g_ref                    # initial thrust acceleration, km/s^2
    mdot_rel = a0 / c                  # (dm/dt)/m0

    def rhs(t, s):
        x, y, vx, vy, m = s
        r = math.hypot(x, y); v = math.hypot(vx, vy)
        a = a0 / m
        return [vx, vy, -mu * x / r ** 3 + a * vx / v, -mu * y / r ** 3 + a * vy / v, -mdot_rel]

    def done(t, s):
        return 0.5 * (s[2] ** 2 + s[3] ** 2) - mu / math.hypot(s[0], s[1]) - c3_target / 2
    done.terminal, done.direction = True, 1
    v0 = math.sqrt(mu / r0)
    sol = solve_ivp(rhs, (0, 1e6), [r0, 0, 0, v0, 1.0], events=done, rtol=1e-10, atol=1e-9, max_step=60)
    m_end = sol.y_events[0][0][4]
    return c * math.log(1 / m_end), math.sqrt(c3_target + 2 * mu / r0) - v0


def capture_burn(vinf, rp, ra, tw, isp, g_ref, mu=MU_M):
    """Retro burn on an arriving hyperbola (periapsis rp) to reach the rp x ra ellipse energy.
    The ignition time is optimised. Returns (finite dv, impulsive dv)."""
    c = isp * G0; a0 = tw * g_ref; mdot_rel = a0 / c
    e_target = -mu / (rp + ra)
    vp = math.sqrt(vinf ** 2 + 2 * mu / rp)

    def coast_back(t_before):
        s = solve_ivp(lambda t, s: [s[2], s[3], -mu * s[0] / math.hypot(s[0], s[1]) ** 3,
                                    -mu * s[1] / math.hypot(s[0], s[1]) ** 3],
                      (0, -t_before), [rp, 0, 0, vp], rtol=1e-11, atol=1e-9).y[:, -1]
        return s

    def run(t_before):
        s0 = coast_back(t_before)

        def rhs(t, s):
            x, y, vx, vy, m = s
            r = math.hypot(x, y); v = math.hypot(vx, vy); a = a0 / m
            return [vx, vy, -mu * x / r ** 3 - a * vx / v, -mu * y / r ** 3 - a * vy / v, -mdot_rel]

        def done(t, s):
            return 0.5 * (s[2] ** 2 + s[3] ** 2) - mu / math.hypot(s[0], s[1]) - e_target
        done.terminal, done.direction = True, -1
        sol = solve_ivp(rhs, (0, 1e6), list(s0) + [1.0], events=done, rtol=1e-10, atol=1e-9, max_step=30)
        return c * math.log(1 / sol.y_events[0][0][4])
    dv_imp = vp - math.sqrt(mu * (2 / rp - 2 / (rp + ra)))
    burn_time = c / a0 * (1 - math.exp(-dv_imp / c))
    best = minimize_scalar(run, bounds=(0.0, 1.2 * burn_time), method="bounded", options={"xatol": 1.0})
    return best.fun, dv_imp


def mars_ascent(tw, isp, h_orbit=LMO_ALT):
    """Planar ascent from the equator (eastward, rotation included, drag neglected):
    10 s vertical rise, pitch kick, gravity turn relative to the surface, cut-off when
    apoapsis reaches h_orbit, coast, impulsive circularisation. Kick is optimised."""
    c = isp * G0; a0 = tw * G_MARS; mdot_rel = a0 / c
    r_t = RM + h_orbit

    def run(kick_deg, detail=False):
        k = math.radians(kick_deg)

        def rhs(t, s):
            x, y, vx, vy, m = s
            r = math.hypot(x, y)
            rx, ry = x / r, y / r
            if t < 10.0:
                ux, uy = rx, ry
            else:
                wx, wy = vx + OMEGA_M * y, vy - OMEGA_M * x        # velocity relative to rotating surface
                w = math.hypot(wx, wy)
                if t < 12.0:                                     # pitch kick towards east
                    ex, ey = -ry, rx
                    ux, uy = math.cos(k) * rx + math.sin(k) * ex, math.cos(k) * ry + math.sin(k) * ey
                else:
                    ux, uy = wx / w, wy / w
            a = a0 / m
            return [vx, vy, -MU_M * x / r ** 3 + a * ux, -MU_M * y / r ** 3 + a * uy, -mdot_rel]

        def apo(t, s):
            x, y, vx, vy, _ = s; r = math.hypot(x, y); v2 = vx * vx + vy * vy
            en = v2 / 2 - MU_M / r; h = x * vy - y * vx
            if en >= 0:
                return 1.0
            a = -MU_M / (2 * en); e = math.sqrt(max(0, 1 - h * h / (MU_M * a)))
            return a * (1 + e) - r_t
        apo.terminal, apo.direction = True, 1

        def crash(t, s):
            return math.hypot(s[0], s[1]) - RM + 0.001 if t > 1 else 1.0
        crash.terminal = True
        sol = solve_ivp(rhs, (0, 3000), [RM, 0, 0, OMEGA_M * RM, 1.0], events=[apo, crash],
                        rtol=1e-9, atol=1e-9, max_step=2)
        if not len(sol.t_events[0]):
            return 1e3
        x, y, vx, vy, m = sol.y_events[0][0]
        r = math.hypot(x, y); en = (vx * vx + vy * vy) / 2 - MU_M / r; h = x * vy - y * vx
        a = -MU_M / (2 * en)
        v_apo = h / r_t
        dv = c * math.log(1 / m) + (math.sqrt(MU_M / r_t) - v_apo)
        e = math.sqrt(max(0, 1 - h * h / (MU_M * a))); rp = a * (1 - e)
        return (dv, rp - RM, sol.t_events[0][0]) if detail else dv
    # The feasible kick band is narrow at low T/W (too large a kick and the gravity turn
    # falls back to the ground), so grid-search first, then refine around the best point.
    grid = np.arange(0.05, 10.0, 0.05)
    vals = [run(k) for k in grid]
    k0 = grid[int(np.argmin(vals))]
    if min(vals) >= 1e3:
        raise RuntimeError("no kick reaches orbit; raise thrust-to-weight")
    best = minimize_scalar(run, bounds=(max(0.01, k0 - 0.05), k0 + 0.05), method="bounded", options={"xatol": 1e-4})
    kbest = best.x if best.fun <= min(vals) else k0
    dv, peri_alt, t_burn = run(kbest, True)
    return {"dv": dv, "kick_deg": kbest, "burn_s": t_burn, "periapsis_alt_at_cutoff_km": peri_alt,
            "ideal_circular_speed_minus_rotation": math.sqrt(MU_M / r_t) - OMEGA_M * RM}


# ---- Mars -> Earth return windows (Lambert, cached Horizons ephemerides) --------
t_e, E = horizons("399", "2005-01-01", "2038-12-31", "1 d", center="500@10")
t_m, M = horizons("499", "2005-01-01", "2039-12-31", "1 d", center="500@10")
i_e = {int(np.floor(t)): k for k, t in enumerate(t_e)}   # floor: round() is banker's rounding on x.5
i_m = {int(np.floor(t)): k for k, t in enumerate(t_m)}
np.seterr(all="ignore")


def ret(jd_dep, tof):
    try:
        m, e = M[i_m[int(np.floor(jd_dep))]], E[i_e[int(np.floor(jd_dep + tof))]]
    except KeyError:      # beyond the cached ephemeris span
        return None
    try:
        v1, v2, dnu = lambert(m[:3], e[:3], tof * DAY, GM["10"])
    except (ValueError, RuntimeError):
        return None
    if abs(dnu - 180) < 2:
        return None
    return float(np.linalg.norm(v1 - m[3:])), float(np.linalg.norm(v2 - e[3:]))


returns = []
deps = np.arange(jd("2029-01-01 00:00"), jd("2037-06-01 00:00"), 4.0)
best = []
for d in deps:
    vals = [ret(d, tof) for tof in range(120, 451, 6)]
    vals = [v[0] for v in vals if v]
    best.append(min(vals) if vals else np.inf)
best = np.array(best)
idx = [i for i in range(1, len(best) - 1) if best[i] <= best[i - 1] and best[i] <= best[i + 1] and best[i] < 5]
wins = []
for i in sorted(idx, key=lambda i: best[i]):
    if all(abs(deps[i] - deps[j]) > 400 for j in wins):
        wins.append(i)
for i in sorted(wins):
    grid = [(ret(d, tof), d, tof) for d in np.arange(deps[i] - 40, deps[i] + 41, 1.0) for tof in range(100, 451, 2)]
    grid = [g for g in grid if g[0]]
    slow = min(grid, key=lambda g: g[0][0])
    fast = min((g for g in grid if g[2] <= 180), key=lambda g: g[0][0])
    returns.append({"window": cal(slow[1], "%Y"),
                    "min_vinf": {"depart_mars": cal(slow[1], "%Y-%m-%d"), "tof_d": slow[2],
                                 "vinf_mars": slow[0][0], "vinf_earth": slow[0][1]},
                    "fast_180d": {"depart_mars": cal(fast[1], "%Y-%m-%d"), "tof_d": fast[2],
                                  "vinf_mars": fast[0][0], "vinf_earth": fast[0][1]}})
    print(f"return {returns[-1]['window']}: depart Mars {returns[-1]['min_vinf']['depart_mars']} +{slow[2]} d, "
          f"v_inf Mars {slow[0][0]:.2f}, Earth {slow[0][1]:.2f} km/s | <=180 d: v_inf Mars {fast[0][0]:.2f}, "
          f"Earth {fast[0][1]:.2f}", flush=True)


# ---- delta-v budgets -------------------------------------------------------------
t7 = json.load(open(R("t7.json")))
r_leo, r_lmo = RE + LEO_ALT, RM + LMO_ALT
rp_cap, ra_cap = RM + 250.0, RM + 33000.0
asc = mars_ascent(VEHICLE["tw_mars_ascent"], ISP_SLN)
print(f"Mars ascent to {LMO_ALT:.0f} km: dv {asc['dv']:.3f} km/s (kick {asc['kick_deg']:.2f} deg, burn {asc['burn_s']:.0f} s)")


def mass_for(dv, payload_t, isp):
    """Propellant (t) to give (dry + payload) a delta-v dv."""
    return (VEHICLE["dry_mass_t"] + payload_t) * (math.exp(dv / (isp * G0)) - 1)


def max_payload(dv, isp, prop=VEHICLE["prop_capacity_t"]):
    return prop / (math.exp(dv / (isp * G0)) - 1) - VEHICLE["dry_mass_t"]


budgets = []
for w in t7["windows"]:
    if w["type_I_min_total"]["depart"] < "2026-12-25":
        continue
    cargo = min((w["type_I_min_total"], w["type_II_min_total"]), key=lambda x: x["dv_total"])
    for prof, c3, vinf, dep, tof in [("cargo (min total dv)", cargo["C3"], cargo["vinf_arr"], cargo["depart"], cargo["tof_d"]),
                                     ("crew <=150 d", w["fast_150d"]["C3"], w["fast_150d"]["vinf_arr"], w["fast_150d"]["depart"], w["fast_150d"]["tof_d"]),
                                     ("crew <=120 d", w["fast_120d"]["C3"], w["fast_120d"]["vinf_arr"], w["fast_120d"]["depart"], w["fast_120d"]["tof_d"])]:
        tmi, tmi_imp = burn_from_circular(MU_E, r_leo, c3, VEHICLE["tw_vacuum"], ISP_VAC, 9.80665e-3)
        moi, moi_imp = capture_burn(vinf, rp_cap, ra_cap, VEHICLE["tw_vacuum"], ISP_VAC, 9.80665e-3)
        dv_aero = tmi + TCM_ALLOWANCE                        # aerocapture / direct entry at Mars
        dv_prop = tmi + TCM_ALLOWANCE + moi                  # propulsive capture into 250 x 33,000 km
        b = {"window": w["label"], "profile": prof, "depart": dep, "tof_d": tof, "C3": c3, "vinf_arr": vinf,
             "tmi_dv": tmi, "tmi_gravity_loss": tmi - tmi_imp, "moi_dv": moi, "moi_gravity_loss": moi - moi_imp,
             "entry_speed": math.sqrt(vinf ** 2 + 2 * MU_M / (RM + 125)),
             "dv_aerocapture_case": dv_aero, "dv_propulsive_case": dv_prop,
             "max_payload_t_aero": max_payload(dv_aero, ISP_VAC), "max_payload_t_prop": max_payload(dv_prop, ISP_VAC)}
        b["prop_for_100t_aero"] = mass_for(dv_aero, 100.0, ISP_VAC)
        b["tankers_for_100t_aero"] = math.ceil(b["prop_for_100t_aero"] / VEHICLE["tanker_load_t"])
        budgets.append(b)
        print(f"{w['label']} {prof:22s} TMI {tmi:.3f} (loss {1e3*(tmi-tmi_imp):.0f} m/s)  MOI {moi:.3f}  "
              f"entry {b['entry_speed']:.2f} | max payload: aero {b['max_payload_t_aero']:6.0f} t, "
              f"propulsive {b['max_payload_t_prop']:6.0f} t | 100 t aero: {b['prop_for_100t_aero']:.0f} t prop, "
              f"{b['tankers_for_100t_aero']} tankers", flush=True)

# return leg: Mars surface -> LMO -> Earth, propellant made on Mars
ret_budget = []
for r in returns:
    for prof in ("min_vinf", "fast_180d"):
        vi = r[prof]["vinf_mars"]
        esc, esc_imp = burn_from_circular(MU_M, r_lmo, vi ** 2, VEHICLE["tw_mars_ascent"] / 2, ISP_SLN, G_MARS)
        dv = asc["dv"] + esc + TCM_ALLOWANCE
        p50 = mass_for(dv, 50.0, ISP_SLN)
        ret_budget.append({"window": r["window"], "profile": prof, "depart_mars": r[prof]["depart_mars"],
                           "tof_d": r[prof]["tof_d"], "vinf_mars": vi, "vinf_earth": r[prof]["vinf_earth"],
                           "earth_entry_speed": math.sqrt(r[prof]["vinf_earth"] ** 2 + 2 * MU_E / (RE + 120)),
                           "ascent_dv": asc["dv"], "escape_dv": esc, "total_dv": dv,
                           "isru_prop_for_50t_t": p50, "isru_CH4_t": p50 / (1 + OF), "isru_O2_t": p50 * OF / (1 + OF),
                           "fits_in_tanks": p50 <= VEHICLE["prop_capacity_t"],
                           "max_return_payload_t": max_payload(dv, ISP_SLN)})
        x = ret_budget[-1]
        print(f"return {r['window']} {prof:9s}: ascent {asc['dv']:.3f} + escape {esc:.3f} = {dv:.3f} km/s; "
              f"50 t back needs {p50:.0f} t ISRU propellant (CH4 {x['isru_CH4_t']:.0f} t, O2 {x['isru_O2_t']:.0f} t); "
              f"Earth entry {x['earth_entry_speed']:.2f} km/s", flush=True)

# sensitivity of cargo payload (2028, aerocapture case) to Isp and dry mass
b0 = next(b for b in budgets if b["window"] == "2028" and b["profile"].startswith("cargo"))
sens = {"isp": {}, "dry": {}}
for isp in (340, 350, 360, 370, 380, 390):
    sens["isp"][isp] = max_payload(b0["dv_aerocapture_case"], isp)
for f in (0.8, 0.9, 1.0, 1.1, 1.2, 1.3):
    d0 = VEHICLE["dry_mass_t"]; VEHICLE["dry_mass_t"] = d0 * f
    sens["dry"][round(d0 * f)] = max_payload(b0["dv_aerocapture_case"], ISP_VAC)
    VEHICLE["dry_mass_t"] = d0
sens["landing_dv"] = {ld: max_payload(b0["dv_aerocapture_case"] + ld, ISP_VAC) for ld in (0.0, 0.3, 0.6, 0.9, 1.2)}
print("payload vs Mars landing dv (parameter):", {k: round(v) for k, v in sens["landing_dv"].items()})
print("payload vs Isp:", {k: round(v) for k, v in sens["isp"].items()}, " vs dry mass:", {k: round(v) for k, v in sens["dry"].items()})

# gravity-loss curve for TMI vs thrust-to-weight (2028 cargo C3)
gl = {tw: burn_from_circular(MU_E, r_leo, b0["C3"], tw, ISP_VAC, 9.80665e-3) for tw in (0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0)}
gl = {tw: {"dv": a, "loss_m_s": 1e3 * (a - b)} for tw, (a, b) in gl.items()}
print("TMI gravity loss vs T/W:", {k: round(v["loss_m_s"]) for k, v in gl.items()})

json.dump({"assumptions": VEHICLE, "isp_vac": ISP_VAC, "isp_sea_level_nozzle_on_mars": ISP_SLN,
           "tcm_measured_km_s": tcm, "tcm_allowance_km_s": TCM_ALLOWANCE, "mars_ascent": asc,
           "outbound": budgets, "returns": returns, "return_budget": ret_budget,
           "sensitivity_2028_cargo": sens, "tmi_gravity_loss_vs_tw": gl},
          open(R("t9.json"), "w"), indent=1, default=float)
