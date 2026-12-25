"""Test 11: entry, descent and landing (EDL) at Mars and Earth return.

1. Measure aerodynamics from real entries. JPL Horizons carries the InSight, MSL and
   Mars 2020 trajectories down to the surface. Differentiating the 1 s states and removing
   gravity (point mass + J2) leaves the aerodynamic acceleration; its component along the
   air-relative velocity is drag, the rest is lift. Measured L/D is checked against the
   published MSL value, and our own Newtonian panel model of the 70 deg sphere-cone
   aeroshell is checked against the measured L/D.
2. Invert drag for atmospheric density (rho = 2 m a_D / (Cd A v^2)) and cross-validate:
   predict InSight's entry with the atmosphere measured by MSL, compare with Horizons.
3. Apply it to a Starship-class ship (assumed geometry and mass): entry corridor, peak
   deceleration and convective heating at every outbound entry speed from t9, and the
   supersonic-retropropulsion landing burn delta-v, replacing t9's landing parameter.
4. Earth return entry at the t9 return speeds, with the US Standard Atmosphere 1976.
"""
import json, math, os
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from horizons_lib import HERE, GM, horizons

R = lambda f: os.path.join(HERE, "results", f)
G0 = 9.80665
MU_M, MU_E = GM["499"] * 1e9, GM["399"] * 1e9                     # m^3/s^2
RM_EQ, RM_POL, J2_M = 3396.19e3, 3376.20e3, 1.96045e-3
W_M = math.radians(350.89198226) / 86400
RE = 6378.137e3

# ------------------------------------------------------------------ ASSUMPTIONS
# Entry vehicles flown (public figures, approximate; not verified here)
FLOWN = {"InSight": {"id": "-189", "t": ("2018-11-26 19:38", "2018-11-26 19:46"), "m": 608.0, "D": 2.65},
         "MSL": {"id": "-76", "t": ("2012-08-06 05:08", "2012-08-06 05:18"), "m": 3257.0, "D": 4.5},
         "Mars 2020": {"id": "-168", "t": ("2021-02-18 20:34", "2021-02-18 20:44"), "m": 3440.0, "D": 4.5}}
SHIP = {"diameter_m": 9.0, "length_m": 50.0,       # belly-first cylinder
        "alpha_deg": 65.0,                         # angle of attack during entry
        "nose_radius_m": 4.5,                      # for stagnation heating
        "tail_first_CdA_m2": 1.0 * math.pi * 4.5 ** 2,   # after the flip, engines first
        "tw_landing_mars": 6.0,                    # thrust / weight (Mars g) at landing ignition
                                                   # (~3 sea-level Raptor-class engines on ~250 t)
        "site_alt_km": (-3.0, 0.0)}                # lowland site vs datum (ellipsoid height)
G_LIMIT = {"crew": 5.0, "cargo": 8.0}              # sustained deceleration limits, Earth g
Cpmax = None                                       # computed below for gamma = 1.2 (hot CO2)
# -------------------------------------------------------------------------------
out = {"assumptions": {"flown": FLOWN, "ship": SHIP, "g_limit": G_LIMIT}}


def cpmax(gam):
    """Rayleigh-pitot stagnation pressure coefficient as M -> inf (modified Newtonian)."""
    return ((gam + 1) ** 2 / (4 * gam)) ** (gam / (gam - 1)) * 4 / (gam + 1)


Cpmax = cpmax(1.2)
print(f"modified Newtonian Cp_max: {Cpmax:.3f} (gamma 1.2), {cpmax(1.4):.3f} (gamma 1.4)")


# ---- Newtonian aerodynamics ------------------------------------------------------
def sphere_cone(alpha_deg, theta_c=70.0, rn_rb=0.5, n=400):
    """Newtonian forces on a sphere-cone forebody, referenced to the base area. Returns
    (CD, CL, L/D). Panels over the spherical cap and the cone, flow from +x."""
    a, tc = math.radians(alpha_deg), math.radians(theta_c)
    rb = 1.0; rn = rn_rb * rb
    V = np.array([-math.cos(a), -math.sin(a), 0.0])
    phi = (np.arange(n) + 0.5) * 2 * math.pi / n; dphi = 2 * math.pi / n
    F = np.zeros(3)
    eta_max = math.pi / 2 - tc
    eta = (np.arange(n) + 0.5) * eta_max / n
    E, P = np.meshgrid(eta, phi, indexing="ij")
    N = np.stack([np.cos(E), np.sin(E) * np.cos(P), np.sin(E) * np.sin(P)], -1)
    dA = rn ** 2 * np.sin(E) * (eta_max / n) * dphi
    r1 = rn * math.cos(tc)
    rr = r1 + (np.arange(n) + 0.5) * (rb - r1) / n
    Rr, P2 = np.meshgrid(rr, phi, indexing="ij")
    N2 = np.stack([np.full_like(Rr, math.sin(tc)), math.cos(tc) * np.cos(P2), math.cos(tc) * np.sin(P2)], -1)
    dA2 = Rr * ((rb - r1) / n / math.sin(tc)) * dphi
    for NN, AA in ((N, dA), (N2, dA2)):
        c = np.clip(-(NN @ V), 0, None)
        F += -np.sum((Cpmax * c ** 2 * AA)[..., None] * NN, axis=(0, 1))
    S = math.pi * rb ** 2
    D = F @ V / S
    L = abs(F @ np.array([-math.sin(a), math.cos(a), 0.0])) / S
    return D, L, L / D


def cylinder(alpha_deg):
    """Newtonian broadside cylinder (ends ignored), referenced to diameter x length."""
    a = math.radians(alpha_deg)
    cn = 2 / 3 * Cpmax * math.sin(a) ** 2
    return cn * math.sin(a), cn * math.cos(a), 1 / math.tan(a)


cd0 = sphere_cone(0.0)[0]
print(f"70 deg sphere-cone (rn/rb 0.5), Newtonian: CD(alpha 0) = {cd0:.3f}")

# ---- 1. aerodynamic accelerations from Horizons ----------------------------------
def pole_at(jd):
    T = (jd - 2451545.0) / 36525
    a0, d0 = math.radians(317.68143 - 0.1061 * T), math.radians(52.88650 - 0.0609 * T)
    return np.array([math.cos(d0) * math.cos(a0), math.cos(d0) * math.sin(a0), math.sin(d0)])


def grav(r, p, mu=MU_M, re=RM_EQ, j2=J2_M):
    rn = np.linalg.norm(r, axis=-1, keepdims=True)
    z = (r @ p)[..., None]
    fac = 1.5 * j2 * mu * re ** 2 / rn ** 5
    return -mu * r / rn ** 3 + fac * (5 * z ** 2 / rn ** 2 - 1) * r - 2 * fac * z * p


def h_ell(r, p):
    rn = np.linalg.norm(r, axis=-1)
    s = (r @ p) / rn; c = np.sqrt(1 - s ** 2)
    return rn - RM_EQ * RM_POL / np.sqrt((RM_POL * c) ** 2 + (RM_EQ * s) ** 2)


flown = {}
for name, f in FLOWN.items():
    n = int((np.datetime64(f["t"][1].replace(" ", "T")) - np.datetime64(f["t"][0].replace(" ", "T"))).astype(int) // 1)
    n = int((np.datetime64(f["t"][1].replace(" ", "T"), "s") - np.datetime64(f["t"][0].replace(" ", "T"), "s")).astype(int))
    t, X = horizons(f["id"], f["t"][0], f["t"][1], str(n), center="500@499")
    p = pole_at(t[0])
    r, v = X[:, :3] * 1e3, X[:, 3:] * 1e3
    a_aero = np.gradient(v, t * 86400, axis=0) - grav(r, p)
    vrel = v - np.cross(W_M * p, r)
    vr = np.linalg.norm(vrel, axis=1); u = vrel / vr[:, None]
    D = -np.sum(a_aero * u, 1)
    L = np.linalg.norm(a_aero + D[:, None] * u, axis=1)
    h = h_ell(r, p)
    hyp = (vr > 2000) & (D > 5)
    ld = float(np.median(L[hyp] / D[hyp]))
    ipk = int(np.argmax(np.where(vr > 1000, D, 0)))
    flown[name] = {"t": t, "r": r, "v": v, "p": p, "h": h, "vr": vr, "D": D, "L": L, "LD": ld}
    print(f"{name:10s}: measured hypersonic L/D {ld:.3f} (median), peak drag decel {D[ipk]/G0:.2f} g "
          f"at {h[ipk]/1e3:.1f} km, {vr[ipk]:.0f} m/s; final ellipsoid height {h[-1]/1e3:.2f} km")

# Newtonian model: angle of attack that gives the measured L/D, and the drag coefficient there
aero_fit = {}
for name in ("MSL", "InSight", "Mars 2020"):
    ld = flown[name]["LD"]
    alpha = brentq(lambda a: sphere_cone(a)[2] - ld, 0.01, 40.0)
    cd = sphere_cone(alpha)[0]
    aero_fit[name] = {"LD_measured": ld, "alpha_newtonian": alpha, "CD": cd}
    note = " (published MSL trim about 16 deg)" if name == "MSL" else ""
    print(f"   {name}: Newtonian trim angle for L/D {ld:.3f} = {alpha:.1f} deg{note}, CD {cd:.3f}")
out["flown"] = {k: {"LD": v["LD"], **aero_fit[k]} for k, v in flown.items()}

# ---- 2. density from drag, and cross-validation ------------------------------------
dens = {}
for name, d in flown.items():
    f = FLOWN[name]
    beta = f["m"] / (aero_fit[name]["CD"] * math.pi * (f["D"] / 2) ** 2)
    ok = (d["vr"] > 1500) & (d["D"] > 0.3)
    rho = 2 * beta * d["D"][ok] / d["vr"][ok] ** 2
    hh = d["h"][ok]
    c = np.polyfit(hh / 1e3, np.log(rho), 4)                    # smooth log-density profile
    dens[name] = {"beta": beta, "fit": c, "h_range_km": (float(hh.min() / 1e3), float(hh.max() / 1e3)),
                  "rho_samples": (hh / 1e3).tolist(), "rho": rho.tolist()}
    sc = -1 / np.polyval(np.polyder(c), 40.0)
    print(f"{name:10s}: beta {beta:.1f} kg/m^2, density measured {hh.min()/1e3:.0f}-{hh.max()/1e3:.0f} km; "
          f"rho(20 km) {math.exp(np.polyval(c, 20)):.2e}, rho(40) {math.exp(np.polyval(c, 40)):.2e}, "
          f"rho(60) {math.exp(np.polyval(c, 60)):.2e} kg/m^3; scale height at 40 km {sc:.1f} km")


def glenn(hkm):
    """NASA Glenn educational Mars model (meant for the lower atmosphere)."""
    hm = hkm * 1e3
    T = -31 - 0.000998 * hm if hm < 7000 else -23.4 - 0.00222 * hm
    p = 0.699 * math.exp(-0.00009 * hm)
    return p / (0.1921 * (T + 273.1))


print("   NASA Glenn model for comparison: " + ", ".join(f"rho({hk}) {glenn(hk):.2e}" for hk in (20, 40, 60)) +
      "  (its temperature falls below 100 K above ~55 km, so it is not used for entry)")


def rho_mars(hkm, name):
    c = dens[name]["fit"]; lo, hi = dens[name]["h_range_km"]
    hc = min(max(hkm, lo), hi)
    val = np.polyval(c, hc)
    slope = np.polyval(np.polyder(c), hc)                      # extend with the local scale height
    return math.exp(val + slope * (hkm - hc))


def replay(name, atm, lift=0):
    """Integrate the flown entry from 125 km with a given atmosphere (3-D, rotating air,
    J2 gravity). Ballistic unless lift is True (then lift in the vertical plane, measured L/D)."""
    d = flown[name]; f = FLOWN[name]
    i0 = int(np.argmax(d["h"] < 125e3))
    beta = dens[name]["beta"]; p = d["p"]
    ld = d["LD"] * lift                       # lift: +1 full lift up, -1 full lift down, 0 none

    def rhs(t, s):
        r, v = s[:3], s[3:]
        vrel = v - np.cross(W_M * p, r); vr = np.linalg.norm(vrel)
        hk = float(h_ell(r, p)) / 1e3
        a = -0.5 * rho_mars(hk, atm) * vr / beta * vrel
        if ld:
            up = r / np.linalg.norm(r); lv = up - (up @ vrel) / vr ** 2 * vrel
            a += ld * np.linalg.norm(a) * lv / np.linalg.norm(lv)
        return np.concatenate([v, grav(r, p) + a])
    ts = (d["t"][i0:] - d["t"][i0]) * 86400
    stop = lambda t, s: np.linalg.norm(s[3:] - np.cross(W_M * p, s[:3])) - 600.0
    stop.terminal = True
    sol = solve_ivp(rhs, (0, ts[-1]), np.concatenate([d["r"][i0], d["v"][i0]]), t_eval=ts, events=stop,
                    rtol=1e-9, atol=1e-6, max_step=1.0)
    k = sol.y.shape[1]
    vr = np.linalg.norm(sol.y[3:].T - np.cross(W_M * p, sol.y[:3].T), axis=1)
    hs = h_ell(sol.y[:3].T, p)
    acc = np.array([0.5 * rho_mars(float(hh) / 1e3, atm) * v_ ** 2 / beta for hh, v_ in zip(hs, vr)])  # drag only
    return {"t": sol.t, "h": hs, "vr": vr, "peak_g": float(acc.max() / G0), "t_peak": float(sol.t[np.argmax(acc)]),
            "true_h": d["h"][i0:i0 + k], "true_vr": d["vr"][i0:i0 + k],
            "true_peak_g": float(d["D"][i0:i0 + k].max() / G0), "true_t_peak": float(ts[np.argmax(d["D"][i0:i0 + k])])}


xval = {}
# MSL and Mars 2020 flew bank-modulated guidance with an unknown bank history, so only the
# (near-ballistic) InSight entry can be replayed open-loop.
for target, atm, lift in (("InSight", "InSight", 0), ("InSight", "InSight", 1), ("InSight", "InSight", -1),
                          ("InSight", "MSL", 0), ("InSight", "Mars 2020", 0)):
    rp = replay(target, atm, lift)
    m = rp["vr"] > 800
    dh = np.max(np.abs(rp["h"][m] - rp["true_h"][m])) / 1e3
    key = f"{target} with {atm} atmosphere" + {0: "", 1: ", lift up", -1: ", lift down"}[lift]
    xval[key] = {"peak_g": rp["peak_g"], "true_peak_g": rp["true_peak_g"], "t_peak": rp["t_peak"],
                 "true_t_peak": rp["true_t_peak"], "max_alt_err_km_above_800ms": dh, "curve": {
                     "h": (rp["h"] / 1e3).tolist(), "v": rp["vr"].tolist(), "true_h": (rp["true_h"] / 1e3).tolist(),
                     "true_v": rp["true_vr"].tolist()}}
    print(f"replay {key:43s}: peak {rp['peak_g']:.2f} g at {rp['t_peak']:.0f} s (Horizons {rp['true_peak_g']:.2f} g at "
          f"{rp['true_t_peak']:.0f} s); max altitude error while v > 800 m/s: {dh:.2f} km")
out["density"] = {k: {kk: vv for kk, vv in v.items() if kk != "fit"} | {"fit": list(v["fit"])} for k, v in dens.items()}
out["cross_validation"] = xval

# ---- 3. Starship-class entry at Mars ----------------------------------------------------
t9 = json.load(open(R("t9.json")))
VEH = t9["assumptions"]
CD_S, CL_S, LD_S = cylinder(SHIP["alpha_deg"])
A_S = SHIP["diameter_m"] * SHIP["length_m"]
c_sl = t9["isp_sea_level_nozzle_on_mars"] * G0
print(f"\nship: Newtonian cylinder at {SHIP['alpha_deg']:.0f} deg: CD {CD_S:.3f}, CL {CL_S:.3f}, L/D {LD_S:.3f} "
      f"(reference {A_S:.0f} m^2)")


def entry_planar(v0, gam0_deg, m, bank_deg, rho, mu, R0, h0, cdA, clA, k_sg, rn, stop_v=None):
    """Planar entry over a spherical body, non-rotating air. Returns summary dict."""
    guided = bank_deg == "guided"
    cb0 = 1.0 if guided else math.cos(math.radians(bank_deg))

    def bank_cos(L, v, g_, gr, r):
        """Guided: roll the lift vector to drive the flight-path angle to zero (lift up while
        diving, then hold altitude). Saturates at full lift up / down."""
        if not guided:
            return cb0
        need = v * (-g_) / 10.0 + (gr - v * v / r) * math.cos(g_)
        return max(-1.0, min(1.0, need / L)) if L > 1e-9 else 1.0

    def rhs(t, s):
        h, v, g_, q = s
        r = R0 + h; rh = rho(h / 1e3)
        D = 0.5 * rh * v * v * cdA / m; L = 0.5 * rh * v * v * clA / m
        gr = mu / r ** 2
        cb = bank_cos(L, v, g_, gr, r)
        return [v * math.sin(g_), -D - gr * math.sin(g_), (L * cb - (gr - v * v / r) * math.cos(g_)) / v,
                k_sg * math.sqrt(rh / rn) * v ** 3]
    ex = lambda t, s: s[0] - (h0 + 1.0); ex.terminal, ex.direction = True, 1
    low = lambda t, s: s[0] - 10e3; low.terminal = True
    events = [ex, low]
    if stop_v:
        sv = lambda t, s: s[1] - stop_v; sv.terminal = True; events.append(sv)
    sol = solve_ivp(rhs, (0, 4000), [h0, v0, math.radians(gam0_deg), 0.0], events=events,
                    rtol=1e-8, atol=1e-6, max_step=2.0)
    h, v, g_, Q = sol.y
    rh = np.array([rho(x / 1e3) for x in h])
    decel = np.hypot(0.5 * rh * v * v * cdA / m, 0.5 * rh * v * v * clA / m) / G0
    qdot = k_sg * np.sqrt(rh / rn) * v ** 3
    exited = len(sol.t_events[0]) > 0
    return {"captured": not exited, "peak_g": float(decel.max()), "peak_q_Wcm2": float(qdot.max() / 1e4),
            "heat_load_MJm2": float(Q[-1] / 1e6), "v_exit": float(v[-1]) if exited else None,
            "end": sol.y[:, -1], "t": sol.t, "h": h, "v": v}


def corridor(v0, m, rho, mu, R0, h0, glim, k_sg, cdA, clA, rn, vesc=None, step=0.1):
    """Entry corridor: the entry angles for which some constant bank angle (0 = full lift up,
    180 = full lift down) is captured without exceeding glim. Also the lowest peak
    deceleration any captured constant-bank entry reaches."""
    banks = (0, 30, 60, 90, 120, 150, 180)
    feas, best = [], None
    gfeas, gbest = [], None
    for g in np.arange(-3.0, -26.0, -step):
        e = entry_planar(v0, g, m, "guided", rho, mu, R0, h0, cdA, clA, k_sg, rn)
        if e["captured"]:
            if gbest is None or e["peak_g"] < gbest[0]:
                gbest = (e["peak_g"], g, e["peak_q_Wcm2"], e["heat_load_MJm2"])
            if e["peak_g"] <= glim:
                gfeas.append(g)
            elif gfeas:
                break
    r_ = R0 + h0
    ld = clA / cdA
    g_bound = max(0.0, v0 ** 2 / r_ - mu / r_ ** 2) * math.sqrt(1 + 1 / ld ** 2) / G0
    for g in np.arange(-3.0, -26.0, -step):
        ok = False; any_cap = False
        for bank in banks:
            e = entry_planar(v0, g, m, bank, rho, mu, R0, h0, cdA, clA, k_sg, rn)
            if not e["captured"]:
                continue
            any_cap = True
            if best is None or e["peak_g"] < best[0]:
                best = (e["peak_g"], g, bank, e["peak_q_Wcm2"], e["heat_load_MJm2"])
            if e["peak_g"] <= glim:
                ok = True
        if ok:
            feas.append(g)
        if any_cap and not ok and feas:
            break                           # steeper than the corridor: loads only grow
    width = step * len(feas)
    gw = step * len(gfeas)
    guided = {"guided_width_deg": gw, "guided_shallow_deg": max(gfeas) if gfeas else None,
              "guided_steep_deg": min(gfeas) if gfeas else None,
              "guided_min_peak_g": gbest[0] if gbest else None, "guided_min_g_entry_deg": gbest[1] if gbest else None,
              "guided_peak_q_Wcm2": gbest[2] if gbest else None, "guided_heat_load_MJm2": gbest[3] if gbest else None,
              "hold_estimate_g": g_bound}
    return guided | {"shallow_deg": max(feas) if feas else None, "steep_deg": min(feas) if feas else None,
            "width_deg": width, "min_peak_g": best[0], "min_g_entry_deg": best[1], "min_g_bank_deg": best[2],
            "peak_q_Wcm2_at_min_g": best[3], "heat_load_MJm2_at_min_g": best[4]}


ATM = "MSL"                                     # design atmosphere (InSight's is the dusty-season check)
rho_design = lambda hk: rho_mars(hk, ATM)
K_SG_MARS, K_SG_EARTH = 1.9027e-4, 1.7415e-4    # Sutton-Graves constants (SI, nose radius in m)
H0_MARS = 125e3
m_entry = VEH["dry_mass_t"] * 1e3 + 100e3 + 30e3   # dry + 100 t payload + ~30 t landing propellant
mars_rows = []
for b in t9["outbound"]:
    v0 = math.sqrt(b["vinf_arr"] ** 2 * 1e6 + 2 * MU_M / (RM_EQ + H0_MARS))
    crew = not b["profile"].startswith("cargo")
    glim = G_LIMIT["crew" if crew else "cargo"]
    c = corridor(v0, m_entry, rho_design, MU_M, RM_EQ, H0_MARS, glim, K_SG_MARS, CD_S * A_S, CL_S * A_S,
                 SHIP["nose_radius_m"], None)
    c.update({"window": b["window"], "profile": b["profile"], "v_entry": v0 / 1e3, "g_limit": glim})
    mars_rows.append(c)
    w = f"{c['width_deg']:.1f} deg" if c["width_deg"] else "none"
    gw = f"{c['guided_width_deg']:.1f} deg" if c["guided_width_deg"] else "none"
    gmin = f"{c['guided_min_peak_g']:.1f} g" if c["guided_min_peak_g"] else "-"
    print(f"Mars entry {b['window']} {b['profile']:22s} v {v0/1e3:5.2f} km/s: corridor const-bank {w:>8s} / guided {gw:>8s}; guided min {gmin} (altitude-hold estimate {c["hold_estimate_g"]:.1f} g), const-bank min {c['min_peak_g']:.1f} g "
          f"(limit {glim:.0f}), conv. heat {c['peak_q_Wcm2_at_min_g']:.0f} W/cm^2, load {c['heat_load_MJm2_at_min_g']:.0f} MJ/m^2", flush=True)
out["mars_entry"] = mars_rows

# entry from a low orbit (after aerocapture or propulsive capture), for reference
# deorbit from a 250 km circular orbit to a 20 km periapsis; state where it crosses 125 km
ra_, rp_, re_ = RM_EQ + 250e3, RM_EQ + 20e3, RM_EQ + H0_MARS
a_ = (ra_ + rp_) / 2
v_orb_ei = math.sqrt(MU_M * (2 / re_ - 1 / a_))
gam_orb_ei = -math.degrees(math.acos(math.sqrt(MU_M * a_ * (1 - ((ra_ - rp_) / (ra_ + rp_)) ** 2)) / (re_ * v_orb_ei)))
dv_deorbit = math.sqrt(MU_M / ra_) - math.sqrt(MU_M * (2 / ra_ - 1 / a_))


# ---- landing burn (supersonic retropropulsion) ----------------------------------------
def landing(v0, gam0, site_km, atm=ATM, tw=SHIP["tw_landing_mars"]):
    """Belly-first, full-lift-up flight from the entry interface; at the flip time the ship
    turns engines-first and burns along -v until it stops. The flip time is the latest one
    for which the burn stops the ship at or above the site (a hover-free 'suicide burn');
    flipping earlier only wastes propellant. Returns the burn delta-v and the flip state."""
    rho = lambda hk: rho_mars(hk, atm)
    site = site_km * 1e3
    gs = MU_M / RM_EQ ** 2
    T_acc0 = tw * gs

    def belly(t, s):
        hh, vv, gg = s; r = RM_EQ + hh; rh = rho(hh / 1e3); q = 0.5 * rh * vv * vv / m_entry
        gr = MU_M / r ** 2
        return [vv * math.sin(gg), -q * CD_S * A_S - gr * math.sin(gg),
                (q * CL_S * A_S - (gr - vv * vv / r) * math.cos(gg)) / vv]
    gnd = lambda t, s: s[0] - site; gnd.terminal = True
    up = lambda t, s: s[0] - (H0_MARS + 1.0); up.terminal, up.direction = True, 1
    sb = solve_ivp(belly, (0, 5000), [H0_MARS, v0, math.radians(gam0)], events=[gnd, up], dense_output=True,
                   rtol=1e-9, atol=1e-6, max_step=1.0)
    if len(sb.t_events[1]):
        return None                          # skipped out
    t_end = sb.t[-1]

    def burn_from(tf):
        s1 = sb.sol(tf)

        def burn(t, s):
            hh, vv, gg, mm = s; r = RM_EQ + hh; rh = rho(hh / 1e3); gr = MU_M / r ** 2
            D = 0.5 * rh * vv * vv * SHIP["tail_first_CdA_m2"] / mm
            return [vv * math.sin(gg), -D - T_acc0 * m_entry / mm - gr * math.sin(gg),
                    -(gr - vv * vv / r) * math.cos(gg) / vv, -T_acc0 * m_entry / c_sl]
        stopv = lambda t, s: s[1] - 1.0; stopv.terminal = True
        ground = lambda t, s: s[0] - site; ground.terminal = True
        s2 = solve_ivp(burn, (0, 900), list(s1) + [m_entry], events=[stopv, ground], rtol=1e-9, atol=1e-6, max_step=0.2)
        end = s2.y[:, -1]
        miss = (end[0] - site) if len(s2.t_events[0]) else -end[1]   # stopped above ground, or impact speed
        return miss, end, s1
    grid = np.linspace(0.0, t_end, 120)
    ok = [g for g in grid if burn_from(g)[0] > 0]
    if not ok:
        return None
    lo = max(ok); hi = min([g for g in grid if g > lo], default=t_end)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if burn_from(mid)[0] > 0 else (lo, mid)
    miss, end, s1 = burn_from(lo)
    i10 = np.searchsorted(-sb.y[0], -10e3)
    return {"dv": c_sl * math.log(m_entry / end[3]), "flip_alt_km": s1[0] / 1e3, "flip_speed": s1[1],
            "flip_gamma_deg": math.degrees(s1[2]), "stop_alt_above_site_m": end[0] - site,
            "speed_at_10km": float(sb.y[1][min(i10, len(sb.t) - 1)]), "prop_t": (m_entry - end[3]) / 1e3,
            "terminal_v_ground_belly": math.sqrt(2 * m_entry * gs / (rho(site_km) * CD_S * A_S))}


def first_liftup_capture(v0, glim):
    for g in np.arange(-6.0, -25.0, -0.1):
        e = entry_planar(v0, g, m_entry, 0.0, rho_design, MU_M, RM_EQ, H0_MARS, CD_S * A_S, CL_S * A_S, K_SG_MARS,
                         SHIP["nose_radius_m"])
        if e["captured"]:
            return g, e["peak_g"]


land = {}
print(f"\ndeorbit from 250 km to a 20 km periapsis: {dv_deorbit:.0f} m/s; at 125 km v {v_orb_ei:.0f} m/s, "
      f"flight-path angle {gam_orb_ei:.2f} deg")
r0 = next(r for r in mars_rows if r["window"] == "2028" and r["profile"].startswith("cargo"))
for case, v0, g0 in (("from 250 km orbit", v_orb_ei, gam_orb_ei),
                     ("direct, 2028 cargo", r0["v_entry"] * 1e3, first_liftup_capture(r0["v_entry"] * 1e3, 8)[0] - 0.3)):
    for site in SHIP["site_alt_km"]:
        for atm in ("MSL", "InSight"):
            res = landing(v0, g0, site, atm)
            land[f"{case}, site {site:+.0f} km, {atm} atmosphere"] = res
            if res:
                print(f"landing {case:20s} site {site:+.0f} km ({atm:7s} atm): flip at {res['flip_alt_km']:.1f} km, "
                      f"{res['flip_speed']:.0f} m/s, path {res['flip_gamma_deg']:.0f} deg; burn dv {res['dv']:.0f} m/s, propellant {res['prop_t']:.1f} t; "
                      f"belly-first terminal speed at site {res['terminal_v_ground_belly']:.0f} m/s", flush=True)
            else:
                print(f"landing {case} site {site} {atm}: no solution")
tw_sens = {}
for tw in (3.0, 4.0, 6.0, 8.0):
    rs = landing(v_orb_ei, gam_orb_ei, -3.0, ATM, tw)
    tw_sens[tw] = rs["dv"] if rs else None
print("landing dv vs thrust/weight (from orbit, -3 km site, MSL atmosphere): " +
      ", ".join(f"T/W {k:.0f}: {v:.0f} m/s" if v else f"T/W {k:.0f}: none" for k, v in tw_sens.items()))
out["landing"] = land
out["landing_dv_vs_tw"] = tw_sens

# payload with the computed landing burn (t9 model: vacuum engines for TMI, sea-level engines land)
c_vac = t9["isp_vac"] * G0
dv_land = max(v["dv"] for k, v in land.items() if v and k.startswith("direct") and "-3 km" in k)
pay = []
for b in t9["outbound"]:
    if not b["profile"].startswith("cargo"):
        continue
    dv1 = b["dv_aerocapture_case"] * 1e3
    k = math.exp(dv1 / c_vac) * math.exp(dv_land / c_sl)
    payload = VEH["prop_capacity_t"] / (k - 1) - VEH["dry_mass_t"]
    pay.append({"window": b["window"], "payload_t": payload, "payload_t_no_landing": b["max_payload_t_aero"]})
    print(f"   {b['window']} cargo: payload bound {b['max_payload_t_aero']:.0f} t without landing burn -> {payload:.0f} t "
          f"with the computed {dv_land:.0f} m/s landing burn")
out["payload_with_landing"] = pay
out["landing_dv_used"] = dv_land


# ---- 4. Earth return entry ------------------------------------------------------------
def ussa76(hkm):
    """US Standard Atmosphere 1976 density (kg/m^3), 0-86 km exact layers, above that a
    log-linear fit through the tabulated 86-150 km values."""
    if hkm < 86:
        Hg = 6356.766 * hkm / (6356.766 + hkm)                  # geopotential km
        layers = [(0, 288.15, -6.5), (11, 216.65, 0.0), (20, 216.65, 1.0), (32, 228.65, 2.8),
                  (47, 270.65, 0.0), (51, 270.65, -2.8), (71, 214.65, -2.0)]
        P, gmr = 101325.0, 34.1632
        for i, (hb, Tb, Lr) in enumerate(layers):
            ht = layers[i + 1][0] if i + 1 < len(layers) else 84.852
            top = min(Hg, ht)
            if Lr == 0:
                Pt = P * math.exp(-gmr * (top - hb) / Tb)
            else:
                Pt = P * (Tb / (Tb + Lr * (top - hb))) ** (gmr / Lr)
            if Hg <= ht:
                T = Tb + Lr * (top - hb)
                return Pt / (287.053 * T)
            P = Pt
        T = 186.946
        return P / (287.053 * T)
    tab = [(86, 6.958e-6), (90, 3.416e-6), (100, 5.604e-7), (110, 9.708e-8), (120, 2.222e-8), (150, 2.076e-9)]
    for (h1, r1), (h2, r2) in zip(tab, tab[1:]):
        if hkm <= h2 or h2 == 150:
            return math.exp(math.log(r1) + (math.log(r2) - math.log(r1)) * (hkm - h1) / (h2 - h1))


# table values: layer boundaries are tabulated at geopotential height, the rest at geometric height
chk = {(0, "geom"): 1.2250, (11, "geopot"): 0.36392, (20, "geom"): 0.088910, (32, "geopot"): 0.013225,
       (50, "geom"): 1.0269e-3, (71, "geopot"): 6.4211e-5, (80, "geom"): 1.8458e-5}
geom = lambda H: 6356.766 * H / (6356.766 - H)
res76 = {f"{h} km {k}": [ussa76(h if k == "geom" else geom(h)), v] for (h, k), v in chk.items()}
print("\nUS Standard Atmosphere 1976 check (computed / table): " +
      ", ".join(f"{k}: {a:.4e}/{b:.4e}" for k, (a, b) in res76.items()) +
      f"; worst {max(abs(a / b - 1) for a, b in res76.values()) * 100:.3f} %")
out["ussa76_check"] = res76
earth_rows = []
m_ret = VEH["dry_mass_t"] * 1e3 + 50e3
for r in t9["return_budget"]:
    v0 = math.sqrt(r["vinf_earth"] ** 2 * 1e6 + 2 * MU_E / (RE + 120e3))
    c = corridor(v0, m_ret, ussa76, MU_E, RE, 120e3, G_LIMIT["crew"], K_SG_EARTH, CD_S * A_S, CL_S * A_S,
                 SHIP["nose_radius_m"], None)
    c.update({"window": r["window"], "profile": r["profile"], "v_entry": v0 / 1e3})
    earth_rows.append(c)
    w = f"{c['width_deg']:.1f} deg" if c["width_deg"] else "none"
    gw = f"{c['guided_width_deg']:.1f} deg" if c["guided_width_deg"] else "none"
    gmin = f"{c['guided_min_peak_g']:.1f} g" if c["guided_min_peak_g"] else "-"
    print(f"Earth entry {r['window']} {r['profile']:9s} v {v0/1e3:5.2f} km/s: corridor const-bank {w:>8s} / guided {gw:>8s}; guided min {gmin} (altitude-hold estimate {c["hold_estimate_g"]:.1f} g), const-bank min "
          f"{c['min_peak_g']:.1f} g, conv. heat {c['peak_q_Wcm2_at_min_g']:.0f} W/cm^2, load {c['heat_load_MJm2_at_min_g']:.0f} MJ/m^2", flush=True)
out["earth_entry"] = earth_rows
json.dump(out, open(R("t11.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
