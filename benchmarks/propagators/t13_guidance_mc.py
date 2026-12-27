"""Test 13: closed-loop aerocapture guidance, Monte Carlo dispersions, and radiative heating.

Section 11 (t12) left two open ends. Its speed limits rested on an ASSUMED 0.5 deg
entry-angle margin, and it counted convective heating only. This test replaces both with
calculations:

  1. A numerical predictor-corrector aerocapture guidance, in the style of FNPAG. Every 2 s
     the onboard model predicts the pass to atmospheric exit and solves for the bank angle
     that hits the target apoapsis. It uses a density factor estimated in flight from the
     measured drag, and the measured L/D. The bank angle is rate-limited.
  2. Monte Carlo dispersions on the truth model:
       - entry angle;
       - the atmosphere: a random blend of the two measured Mars profiles (MSL and InSight),
         times a log-normal factor, plus an altitude wave;
       - drag coefficient and L/D;
       - entry mass.
     Success means the ship leaves the atmosphere captured (below escape) with peak
     deceleration <= 5 g. The aim angle is optimised for each entry speed. The result is the
     speed up to which 99% of passes succeed, which replaces the assumed margin. The
     post-pass correction burn is also sized.
  3. Radiative heating, from the Tauber-Sutton (1991) correlations for CO2/N2 (Mars) and air
     (Earth), added to the Sutton-Graves convective heating. This gives the
     radiative-equilibrium wall temperature, checked against the reuse limits of silica
     tiles and reinforced carbon-carbon, for the Mars passes and the Earth returns of t11.

The truth model and the onboard predictor share one fixed-step RK4 integrator, compiled with
numba. That integrator is first checked against t12's adaptive solver.
"""
import json, math, os, time
import multiprocessing as mp
import numpy as np
from numba import njit

from horizons_lib import HERE, GM

Pool = mp.get_context("fork").Pool
R = lambda f: os.path.join(HERE, "results", f)
G0 = 9.80665
MU_M, MU_E = GM["499"] * 1e9, GM["399"] * 1e9
RM, RE = 3396.19e3, 6378.137e3
H0_M, H0_E = 125e3, 120e3
K_SG_M, K_SG_E = 1.9027e-4, 1.7415e-4

t9 = json.load(open(R("t9.json")))
t11 = json.load(open(R("t11.json")))
t12 = json.load(open(R("t12.json")))
SHIP = t11["assumptions"]["ship"]
RN = SHIP["nose_radius_m"]
G_CREW = t11["assumptions"]["g_limit"]["crew"]
CD, CL = t12["ship"]["CD"], t12["ship"]["CL"]
AREF = SHIP["diameter_m"] * SHIP["length_m"]
M_ENTRY = 250e3
RA_T = RM + 33000e3
RP_T = RM + 250e3

# ------------------------------------------------------------------ ASSUMPTIONS
DISP = {                                   # 1-sigma unless stated; all ASSUMED
    "gamma_deg": 0.10,                     # entry flight-path angle delivery (optical navigation)
    "rho_blend": (0.0, 1.0),               # uniform weight on InSight vs MSL log-density profile
    "rho_factor_ln": 0.10,                 # log-normal global density factor on top of the blend
    "rho_wave_amp": (0.0, 0.15),           # uniform amplitude of a sinusoidal log-density wave
    "rho_wave_len_km": (8.0, 30.0),        # uniform wavelength of that wave
    "cd": 0.05,                            # relative drag coefficient error
    "ld": 0.05,                            # relative L/D error
    "mass": 0.02,                          # relative entry mass error
}
GUID = {"period_s": 2.0, "bank_rate_deg_s": 15.0, "density_filter_gain": 0.3,
        "drag_threshold_g": 0.05, "dt_truth_s": 0.25, "dt_pred_s": 1.0, "bisect": 14}
N_MC = 400
P_REQ = 0.99
EPS_WALL = 0.85                            # surface emissivity for radiative equilibrium
T_LIMIT_K = {"silica tiles (reuse)": 1533.0, "RCC (reuse)": 1923.0}   # approx. Shuttle values
# -------------------------------------------------------------------------------
out = {"assumptions": {"dispersions": DISP, "guidance": GUID, "n_mc": N_MC, "p_required": P_REQ,
                       "emissivity": EPS_WALL, "wall_limits_K": T_LIMIT_K}}

# ---- density tables (log rho on a 0.05 km grid) ------------------------------------
HS0, DH = -10.0, 0.05
HS = np.arange(HS0, 300.0, DH)


def log_table(name):
    d = t11["density"][name]
    c = np.array(d["fit"]); lo, hi = d["h_range_km"]; dc = np.polyder(c)
    hc = np.clip(HS, lo, hi)
    return np.polyval(c, hc) + np.polyval(dc, hc) * (HS - hc)


LT_MSL, LT_INS = log_table("MSL"), log_table("InSight")


def ussa76(hkm):
    if hkm < 86:
        Hg = 6356.766 * hkm / (6356.766 + hkm)
        layers = [(0, 288.15, -6.5), (11, 216.65, 0.0), (20, 216.65, 1.0), (32, 228.65, 2.8),
                  (47, 270.65, 0.0), (51, 270.65, -2.8), (71, 214.65, -2.0)]
        P, gmr = 101325.0, 34.1632
        for i, (hb, Tb, Lr) in enumerate(layers):
            ht = layers[i + 1][0] if i + 1 < len(layers) else 84.852
            top = min(Hg, ht)
            Pt = P * math.exp(-gmr * (top - hb) / Tb) if Lr == 0 else P * (Tb / (Tb + Lr * (top - hb))) ** (gmr / Lr)
            if Hg <= ht:
                return Pt / (287.053 * (Tb + Lr * (top - hb)))
            P = Pt
        return P / (287.053 * 186.946)
    tab = [(86, 6.958e-6), (90, 3.416e-6), (100, 5.604e-7), (110, 9.708e-8), (120, 2.222e-8), (150, 2.076e-9)]
    for (h1, r1), (h2, r2) in zip(tab, tab[1:]):
        if hkm <= h2 or h2 == 150:
            return math.exp(math.log(r1) + (math.log(r2) - math.log(r1)) * (hkm - h1) / (h2 - h1))


LT_EARTH = np.log(np.array([ussa76(max(h, 0.0)) for h in HS]))


# ---- compiled core ----------------------------------------------------------------
RN_C = RN


@njit(cache=True)
def lnrho(hkm, tab, lnk, amp, lam, ph):
    x = (hkm - HS0) / DH
    if x < 0.0:
        x = 0.0
    n = tab.shape[0]
    if x > n - 1.001:
        x = n - 1.001
    i = int(x); f = x - i
    v = tab[i] * (1.0 - f) + tab[i + 1] * f + lnk
    if amp > 0.0:
        v += amp * math.sin(2.0 * math.pi * hkm / lam + ph)
    return v


@njit(cache=True)
def deriv(h, v, g, cb, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg):
    rh = math.exp(lnrho(h / 1e3, tab, lnk, amp, lam, ph))
    q = 0.5 * rh * v * v
    D = q * cda; L = q * cla
    r = R0 + h; gr = mu / (r * r)
    return (v * math.sin(g), -D - gr * math.sin(g), (L * cb - (gr - v * v / r) * math.cos(g)) / v,
            ksg * math.sqrt(rh / RN_C) * v * v * v, rh)



@njit(cache=True)
def rk4(h, v, g, cb, dt, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg):
    a1, b1, c1, d1, _ = deriv(h, v, g, cb, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg)
    a2, b2, c2, d2, _ = deriv(h + .5 * dt * a1, v + .5 * dt * b1, g + .5 * dt * c1, cb, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg)
    a3, b3, c3, d3, _ = deriv(h + .5 * dt * a2, v + .5 * dt * b2, g + .5 * dt * c2, cb, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg)
    a4, b4, c4, d4, _ = deriv(h + dt * a3, v + dt * b3, g + dt * c3, cb, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg)
    return (h + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4), v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4),
            g + dt / 6 * (c1 + 2 * c2 + 2 * c3 + c4), dt / 6 * (d1 + 2 * d2 + 2 * d3 + d4))


@njit(cache=True)
def orbit(h, v, g, mu, R0):
    """(apoapsis, periapsis) radii; apoapsis inf when hyperbolic."""
    r = R0 + h
    en = 0.5 * v * v - mu / r
    if en >= 0.0:
        return np.inf, np.nan
    a = -mu / (2 * en); hh = r * v * math.cos(g)
    e2 = 1.0 - hh * hh / (mu * a)
    e = math.sqrt(e2) if e2 > 0 else 0.0
    return a * (1 + e), a * (1 - e)


@njit(cache=True)
def predict(h, v, g, cb, dt, tab, lnk, cda, cla, mu, R0, h_exit):
    """Onboard prediction with a constant bank to exit: apoapsis radius, or -inf if the
    ship would not leave the atmosphere."""
    for _ in range(4000):
        h, v, g, _q = rk4(h, v, g, cb, dt, tab, lnk, 0.0, 1.0, 0.0, cda, cla, mu, R0, 0.0)
        if h > h_exit and g > 0.0:
            return orbit(h, v, g, mu, R0)[0]
        if h < 15e3 or v < 1500.0:
            return -np.inf
    return -np.inf


@njit(cache=True)
def fly(v0, g0, tab, lnk, amp, lam, ph, cda, cla, mu, R0, h_exit, ksg,
        mode, cb_fixed, tab_nav, cda_nav, ld_meas, ra_t, period, rate, kf, dthr, dt, dtp, nbis, hist):
    """One pass. mode 0: predictor-corrector guidance; mode 1: constant bank cb_fixed
    (open loop); mode 2: t11's guided direct entry (dive lift-up, then hold altitude). Truth uses (tab, lnk, amp, lam, ph, cda, cla); the onboard model uses
    (tab_nav, cda_nav) scaled by the in-flight density estimate K, and the measured L/D.
    Returns ra, rp, peak g, peak convective q (W/m^2), heat load (J/m^2), exited flag,
    number of samples written to hist (t, h, v, g, rho, cos bank)."""
    h, v, g = h_exit - 1.0, v0, g0
    sig = 0.0 if mode == 0 else math.acos(max(-1.0, min(1.0, cb_fixed)))
    sig_cmd = sig
    K = 1.0
    t = 0.0; Q = 0.0; peak = 0.0; qmax = 0.0
    next_g = 0.0
    n = 0
    lnK = 0.0
    while t < 4000.0:
        if mode == 0 and t >= next_g - 1e-9:
            next_g += period
            rh_t = math.exp(lnrho(h / 1e3, tab, lnk, amp, lam, ph))
            a_d = 0.5 * rh_t * v * v * cda                      # measured drag acceleration
            if a_d > dthr * 9.80665:
                rh_n = math.exp(lnrho(h / 1e3, tab_nav, 0.0, 0.0, 1.0, 0.0))
                ratio = a_d / (0.5 * rh_n * v * v * cda_nav)
                K = K + kf * (ratio - K)
                lnK = math.log(K)
            cla_nav = cda_nav * ld_meas
            hi = predict(h, v, g, 1.0, dtp, tab_nav, lnK, cda_nav, cla_nav, mu, R0, h_exit)
            if hi < ra_t:
                c = 1.0
            else:
                lo = predict(h, v, g, -1.0, dtp, tab_nav, lnK, cda_nav, cla_nav, mu, R0, h_exit)
                if lo > ra_t:
                    c = -1.0
                else:
                    a, b = -1.0, 1.0
                    for _ in range(nbis):
                        m = 0.5 * (a + b)
                        if predict(h, v, g, m, dtp, tab_nav, lnK, cda_nav, cla_nav, mu, R0, h_exit) > ra_t:
                            b = m
                        else:
                            a = m
                    c = 0.5 * (a + b)
            sig_cmd = math.acos(c)
        if mode == 2:                                           # t11 guided direct entry
            rh_t = math.exp(lnrho(h / 1e3, tab, lnk, amp, lam, ph))
            L = 0.5 * rh_t * v * v * cla
            r_ = R0 + h; gr = mu / (r_ * r_)
            need = v * (-g) / 10.0 + (gr - v * v / r_) * math.cos(g)
            sig_cmd = math.acos(max(-1.0, min(1.0, need / L))) if L > 1e-9 else 0.0
        # rate-limited bank angle
        dmax = rate * dt
        if sig_cmd > sig + dmax:
            sig += dmax
        elif sig_cmd < sig - dmax:
            sig -= dmax
        else:
            sig = sig_cmd
        cb = math.cos(sig)
        rh = math.exp(lnrho(h / 1e3, tab, lnk, amp, lam, ph))
        acc = 0.5 * rh * v * v * math.hypot(cda, cla) / 9.80665
        qc = ksg * math.sqrt(rh / RN_C) * v ** 3
        if acc > peak:
            peak = acc
        if qc > qmax:
            qmax = qc
        if n < hist.shape[0]:
            hist[n, 0] = t; hist[n, 1] = h; hist[n, 2] = v; hist[n, 3] = g; hist[n, 4] = rh; hist[n, 5] = cb
            n += 1
        h, v, g, dq = rk4(h, v, g, cb, dt, tab, lnk, amp, lam, ph, cda, cla, mu, R0, ksg)
        Q += dq; t += dt
        if h > h_exit and g > 0.0:
            ra, rp = orbit(h, v, g, mu, R0)
            return ra, rp, peak, qmax, Q, 1, n
        if h < 15e3 or v < 1500.0:
            return -np.inf, np.nan, peak, qmax, Q, 0, n
    return -np.inf, np.nan, peak, qmax, Q, 0, n


def run(v0, g0_deg, mode=0, cb_fixed=1.0, disp=None, hist_n=1, atm="mars", ra_t=RA_T, m0=M_ENTRY, rate=None):
    """Python wrapper. disp: dict of truth perturbations (None = nominal MSL air)."""
    d = disp or {}
    if atm == "mars":
        w = d.get("blend", 0.0)
        tab = (1 - w) * LT_MSL + w * LT_INS
        tab_nav, mu, R0, hx, ksg = LT_MSL, MU_M, RM, H0_M, K_SG_M
    else:
        tab = tab_nav = LT_EARTH
        mu, R0, hx, ksg = MU_E, RE, H0_E, K_SG_E
    m = m0 * d.get("mass", 1.0)
    cda = CD * d.get("cd", 1.0) * AREF / m
    cla = cda * (CL / CD) * d.get("ld", 1.0)
    hist = np.zeros((hist_n, 6))
    r = fly(v0, math.radians(g0_deg), tab, d.get("lnk", 0.0), d.get("amp", 0.0), d.get("lam", 20.0),
            d.get("ph", 0.0), cda, cla, mu, R0, hx, ksg, mode, cb_fixed, tab_nav, CD * AREF / m0,
            cla / cda, ra_t, GUID["period_s"], math.radians(rate or GUID["bank_rate_deg_s"]),
            GUID["density_filter_gain"], GUID["drag_threshold_g"], GUID["dt_truth_s"], GUID["dt_pred_s"],
            GUID["bisect"], hist)
    return {"ra": r[0], "rp": r[1], "peak_g": r[2], "q_conv": r[3], "Q": r[4], "exited": bool(r[5]),
            "hist": hist[:r[6]]}


# ---- helpers ------------------------------------------------------------------------
def corridor_edges(v0):
    """Nominal constant-bank corridor (MSL air): steep edge full lift up, shallow edge full
    lift down, each reaching the target apoapsis."""
    def edge(cb):
        lo, hi = -2.0, -30.0
        if not run(v0, lo, mode=1, cb_fixed=cb)["ra"] > RA_T:
            return None
        for _ in range(30):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if run(v0, m, mode=1, cb_fixed=cb)["ra"] > RA_T else (lo, m)
        return (lo + hi) / 2
    return edge(1.0), edge(-1.0)


def correction_dv(ra, rp):
    """Burns after the pass: at apoapsis raise periapsis to 250 km, then at periapsis trim
    apoapsis to 33,000 km (m/s)."""
    v_now = math.sqrt(MU_M * (2 / ra - 2 / (ra + rp)))
    v_new = math.sqrt(MU_M * (2 / ra - 2 / (ra + RP_T)))
    vp = lambda r_a: math.sqrt(MU_M * (2 / RP_T - 2 / (RP_T + r_a)))
    return abs(v_new - v_now) + abs(vp(RA_T) - vp(ra))


def samples(n, seed):
    rng = np.random.default_rng(seed)
    D = DISP
    return {"dg": rng.standard_normal(n), "blend": rng.uniform(*D["rho_blend"], n),
            "lnk": rng.normal(0, D["rho_factor_ln"], n), "amp": rng.uniform(*D["rho_wave_amp"], n),
            "lam": rng.uniform(*D["rho_wave_len_km"], n), "ph": rng.uniform(0, 2 * math.pi, n),
            "cd": rng.normal(1, D["cd"], n), "ld": rng.normal(1, D["ld"], n), "mass": rng.normal(1, D["mass"], n)}


def mc(args):
    """Monte Carlo at one entry speed and aim angle. Returns per-run arrays."""
    v0, aim, n, seed, sig_g, mode, cb = args
    S = samples(n, seed)
    res = {k: np.empty(n) for k in ("peak_g", "ra", "rp", "q_conv", "Q", "exited")}
    for i in range(n):
        d = {k: S[k][i] for k in ("blend", "lnk", "amp", "lam", "ph", "cd", "ld", "mass")}
        r = run(v0, aim + sig_g * S["dg"][i], mode=mode, cb_fixed=cb, disp=d)
        for k in res:
            res[k][i] = r[k]
    return res


def stats(res):
    cap = (res["exited"] > 0) & np.isfinite(res["ra"])
    ok = cap & (res["peak_g"] <= G_CREW)
    dv = np.array([correction_dv(a, p) for a, p in zip(res["ra"][cap], res["rp"][cap])])
    return {"p_success": float(ok.mean()), "p_capture": float(cap.mean()),
            "p_escape": float(((res["exited"] > 0) & ~np.isfinite(res["ra"])).mean()),
            "p_no_exit": float((res["exited"] == 0).mean()),
            "g50": float(np.median(res["peak_g"])), "g99": float(np.quantile(res["peak_g"], 0.99)),
            "dv_corr_50": float(np.median(dv)) if len(dv) else None,
            "dv_corr_99": float(np.quantile(dv, 0.99)) if len(dv) else None}


# ---- radiative heating: Tauber & Sutton (1991) --------------------------------------
FV_MARS = np.array([[6000, 0.2], [6150, 1.0], [6300, 1.95], [6500, 3.42], [6700, 5.1], [6900, 7.1],
                    [7000, 8.1], [7200, 10.2], [7400, 12.5], [7600, 14.8], [7800, 17.1], [8000, 19.2],
                    [8200, 21.4], [8400, 24.1], [8600, 26.0], [8800, 28.9], [9000, 32.8]])
FV_EARTH = np.array([[9000, 1.5], [9250, 4.3], [9500, 9.7], [9750, 19.5], [10000, 35], [10250, 55],
                     [10500, 81], [10750, 115], [11000, 151], [11500, 238], [12000, 359], [12500, 495],
                     [13000, 660], [13500, 850], [14000, 1065], [14500, 1313], [15000, 1550], [15500, 1780],
                     [16000, 2040]])
N_EXT = math.log(FV_MARS[-1, 1] / FV_MARS[-6, 1]) / math.log(FV_MARS[-1, 0] / FV_MARS[-6, 0])   # power law, 8-9 km/s


def f_mars(V):
    V = np.asarray(V, float)
    f = np.interp(V, FV_MARS[:, 0], FV_MARS[:, 1], left=0.0)
    return np.where(V > 9000, FV_MARS[-1, 1] * (V / 9000) ** N_EXT, f)    # beyond the table: extrapolated


def q_rad(rho, V, planet):
    """Stagnation radiative heat flux, W/m^2 (correlations give W/cm^2)."""
    rho = np.maximum(np.asarray(rho, float), 1e-12); V = np.asarray(V, float)
    if planet == "mars":
        return 2.35e4 * RN ** 0.526 * rho ** 1.19 * f_mars(V) * 1e4
    a = np.minimum(1.072e6 * V ** -1.88 * rho ** -0.325, 0.5)     # exponent capped at 0.5 (Rn > 2 m)
    f = np.interp(V, FV_EARTH[:, 0], FV_EARTH[:, 1], left=0.0)
    return 4.736e4 * RN ** a * rho ** 1.22 * f * 1e4


def heating(hist, planet):
    t, h, v, g, rho, cb = hist.T
    ksg = K_SG_M if planet == "mars" else K_SG_E
    qc = ksg * np.sqrt(rho / RN) * v ** 3
    qr = q_rad(rho, v, planet)
    qt = qc + qr
    dt = np.diff(t, append=t[-1])
    return {"q_conv_Wcm2": float(qc.max() / 1e4), "q_rad_Wcm2": float(qr.max() / 1e4),
            "q_total_Wcm2": float(qt.max() / 1e4), "Q_conv_MJm2": float((qc * dt).sum() / 1e6),
            "Q_rad_MJm2": float((qr * dt).sum() / 1e6),
            "T_wall_K": float((qt.max() / (EPS_WALL * 5.670374e-8)) ** 0.25)}


def wall_limits(cases, speeds, tw):
    """Entry speed at which the aerocapture wall temperature reaches each material limit,
    interpolated over the speed grid plus the individual (slower, cargo) cases."""
    pts = sorted([(c["v_km_s"], c["T_wall_K"]) for c in cases] + list(zip(map(float, speeds), map(float, tw))))
    v_, T_ = np.array(pts).T
    T_ = np.maximum.accumulate(T_)                 # monotone for interpolation
    return {k: (float(np.interp(T, T_, v_)) if T_[0] < T < T_[-1] else None) for k, T in T_LIMIT_K.items()}


if __name__ == "__main__":
    t_start = time.time()
    run(10e3, -12.0)                                     # compile before forking
    # ---- 1. Monte Carlo over entry speed, optimising the aim angle --------------------
    SPEEDS = np.arange(7.0, 13.01, 0.5)
    OFFS = np.round(np.arange(0.1, -1.01, -0.1), 2)      # aim relative to the nominal shallow edge
    edges = {float(v): corridor_edges(v * 1e3) for v in SPEEDS}
    jobs = [(v * 1e3, edges[float(v)][1] + o, 300, 1000 + i, DISP["gamma_deg"], 0, 1.0)
            for i, v in enumerate(SPEEDS) for o in OFFS]
    with Pool(4) as pool:
        raw = pool.map(mc, jobs, chunksize=1)
    sweep, best = {}, {}
    for (v0, aim, *_), r in zip(jobs, raw):
        v = round(v0 / 1e3, 2); s = stats(r) | {"aim_deg": aim}
        sweep.setdefault(v, []).append(s)
    for v, lst in sweep.items():
        best[v] = max(lst, key=lambda s: (s["p_success"], -s["g99"]))
    print(f"sweep done ({time.time()-t_start:.0f} s)", flush=True)
    # final statistics at the chosen aim with more samples, and the open-loop comparison
    fin_jobs = [(v * 1e3, best[v]["aim_deg"], 1000, 5000 + i, DISP["gamma_deg"], 0, 1.0)
                for i, v in enumerate(best)]
    cbs = []
    for v in best:
        aim = best[v]["aim_deg"]; a, b = -1.0, 1.0
        if run(v * 1e3, aim, mode=1, cb_fixed=1.0)["ra"] < RA_T or run(v * 1e3, aim, mode=1, cb_fixed=-1.0)["ra"] > RA_T:
            cbs.append(None); continue
        for _ in range(30):
            m = (a + b) / 2
            a, b = (a, m) if run(v * 1e3, aim, mode=1, cb_fixed=m)["ra"] > RA_T else (m, b)
        cbs.append((a + b) / 2)
    ol_jobs = [(v * 1e3, best[v]["aim_deg"], 1000, 5000 + i, DISP["gamma_deg"], 1, cb)
               for i, (v, cb) in enumerate(zip(best, cbs)) if cb is not None]
    with Pool(4) as pool:
        fin = pool.map(mc, fin_jobs, chunksize=1)
        ol = pool.map(mc, ol_jobs, chunksize=1)
    ol_s = {round(j[0] / 1e3, 2): stats(r) for j, r in zip(ol_jobs, ol)}
    curve = []
    for (v0, aim, *_), r in zip(fin_jobs, fin):
        v = round(v0 / 1e3, 2); s = stats(r) | {"aim_deg": aim, "shallow_edge_deg": edges[v][1],
                                               "steep_edge_deg": edges[v][0]}
        s["open_loop"] = ol_s.get(v)
        curve.append({"v_km_s": v} | s)
        olt = f"{ol_s[v]['p_success']*100:5.1f} %" if v in ol_s else "  -  "
        print(f"v {v:5.2f} km/s: aim {aim:6.2f} deg (edge {edges[v][1]:6.2f}) | guided: success {s['p_success']*100:5.1f} % "
              f"(capture {s['p_capture']*100:5.1f}, escape {s['p_escape']*100:4.1f}, no exit {s['p_no_exit']*100:4.1f}) "
              f"peak g median {s['g50']:.2f} / 99% {s['g99']:.2f}; correction dv 99% {s['dv_corr_99'] or 0:5.0f} m/s "
              f"| open loop success {olt}", flush=True)
    vs = np.array([c["v_km_s"] for c in curve]); ps = np.array([c["p_success"] for c in curve])

    def v_at(p):
        """Highest speed before success first falls below p (linear between grid points)."""
        for i in range(1, len(vs)):
            if ps[i] < p <= ps[i - 1]:
                return float(vs[i - 1] + (ps[i - 1] - p) / (ps[i - 1] - ps[i]) * (vs[i] - vs[i - 1]))
        return float(vs[-1]) if ps[-1] >= p else float(vs[0])
    v99, v997 = v_at(0.99), v_at(0.997)
    print(f"99 % success up to {v99:.2f} km/s; 99.7 % up to {v997:.2f} km/s "
          f"(section 11 with an assumed 0.5 deg margin: {t12['min_g_vs_speed']['with_margin']['v_at_limit_km_s']:.2f} km/s)")
    out["mc_vs_speed"] = curve
    out["v_99_km_s"], out["v_997_km_s"] = v99, v997
    out["aim_sweep"] = {str(k): v for k, v in sweep.items()}

    # ---- 2. sensitivity to entry-angle delivery accuracy ------------------------------
    SENS_V = (9.0, 10.5, 11.5)
    SIGS = (0.05, 0.1, 0.2, 0.3)
    OFF2 = np.round(np.arange(0.15, -1.21, -0.15), 2)
    sj = [(v * 1e3, edges[v][1] + o, 300, 9000 + 37 * i + j, sg, 0, 1.0)
          for i, v in enumerate(SENS_V) for j, sg in enumerate(SIGS) for o in OFF2]
    with Pool(4) as pool:
        sr = pool.map(mc, sj, chunksize=1)
    sens = {}
    for (v0, aim, n, seed, sg, *_), r in zip(sj, sr):
        key = (round(v0 / 1e3, 2), sg)
        s = stats(r) | {"aim_deg": aim}
        if key not in sens or (s["p_success"], -s["g99"]) > (sens[key]["p_success"], -sens[key]["g99"]):
            sens[key] = s
    for (v, sg), s in sorted(sens.items()):
        print(f"sensitivity v {v:5.2f} km/s, sigma_gamma {sg:.2f} deg: best success {s['p_success']*100:5.1f} % "
              f"(aim {s['aim_deg']:.2f}), peak g 99% {s['g99']:.2f}")
    out["gamma_sensitivity"] = [{"v_km_s": v, "sigma_gamma_deg": sg} | s for (v, sg), s in sorted(sens.items())]

    # ---- 3. heating: convective + radiative, wall temperature -------------------------
    heat = {"mars_aerocapture": [], "mars_direct": [], "earth_direct": []}
    for e in t11["mars_entry"]:
        v0 = e["v_entry"] * 1e3
        rd = run(v0, e["guided_min_g_entry_deg"], mode=2, hist_n=20000, rate=1e4)
        heat["mars_direct"].append({"window": e["window"], "profile": e["profile"], "v_km_s": e["v_entry"],
                                    "peak_g": rd["peak_g"]} | heating(rd["hist"], "mars"))
        st_, sh_ = corridor_edges(v0)
        aim = float(np.interp(e["v_entry"], vs, [c["aim_deg"] - c["shallow_edge_deg"] for c in curve])) + sh_
        ra_ = run(v0, aim, mode=0, hist_n=20000)
        heat["mars_aerocapture"].append({"window": e["window"], "profile": e["profile"], "v_km_s": e["v_entry"],
                                         "aim_deg": aim, "peak_g": ra_["peak_g"]} | heating(ra_["hist"], "mars"))
    for e in t11["earth_entry"]:
        re_ = run(e["v_entry"] * 1e3, e["guided_min_g_entry_deg"], mode=2, atm="earth", m0=170e3, hist_n=20000, rate=1e4)
        heat["earth_direct"].append({"window": e["window"], "profile": e["profile"], "v_km_s": e["v_entry"],
                                     "peak_g": re_["peak_g"]} | heating(re_["hist"], "earth"))
    for k, lst in heat.items():
        for h_ in lst:
            print(f"{k:17s} {h_['window']} {h_['profile']:22s} v {h_['v_km_s']:5.2f}: q conv {h_['q_conv_Wcm2']:5.0f} + rad "
                  f"{h_['q_rad_Wcm2']:5.0f} = {h_['q_total_Wcm2']:5.0f} W/cm^2, wall {h_['T_wall_K']:5.0f} K, "
                  f"load {h_['Q_conv_MJm2']:4.0f}+{h_['Q_rad_MJm2']:4.0f} MJ/m^2")
    # the highest entry speed at which a nominal guided aerocapture keeps the wall under each limit
    tw = []
    for v in SPEEDS:
        c = next(c for c in curve if c["v_km_s"] == round(float(v), 2))
        r_ = run(v * 1e3, c["aim_deg"], mode=0, hist_n=20000)
        tw.append(heating(r_["hist"], "mars")["T_wall_K"])
    tw = np.array(tw)
    lim_v = wall_limits(heat["mars_aerocapture"], SPEEDS, tw)
    print("aerocapture wall temperature vs speed: " + ", ".join(f"{v:.1f}: {T:.0f} K" for v, T in zip(SPEEDS, tw)) +
          "; speed limit per material: " + ", ".join(f"{k} {v:.2f} km/s" if v else f"{k} -" for k, v in lim_v.items()))
    out["heating"] = heat
    out["wall_T_vs_speed"] = {"v_km_s": SPEEDS.tolist(), "T_K": tw.tolist(), "speed_limit_km_s": lim_v}

    # ---- 4. what it costs: pre-pass burn to v99, correction burn, payload ----------------
    c_vac = t9["isp_vac"] * G0 / 1e3
    c_sl = t9["isp_sea_level_nozzle_on_mars"] * G0 / 1e3
    dv_land = t11["landing_dv_used"] / 1e3
    VEH = t9["assumptions"]
    dv99 = {c["v_km_s"]: c["dv_corr_99"] for c in curve}
    pay = []
    for e in t11["mars_entry"]:
        if "crew" not in e["profile"]:
            continue
        b9 = next(b for b in t9["outbound"] if b["window"] == e["window"] and b["profile"] == e["profile"])
        pre = max(0.0, e["v_entry"] - v99)
        v_pass = e["v_entry"] - pre
        corr = float(np.interp(v_pass, vs, [dv99[v] or 0 for v in vs])) / 1e3
        k = math.exp((b9["dv_aerocapture_case"] + pre + corr) / c_vac) * math.exp(dv_land / c_sl)
        payload = VEH["prop_capacity_t"] / (k - 1) - VEH["dry_mass_t"]
        t12h = next(h for h in t12["hybrid"] if h["window"] == e["window"] and h["profile"] == e["profile"])
        pay.append({"window": e["window"], "profile": e["profile"], "v_entry": e["v_entry"], "pre_burn_km_s": pre,
                    "correction_dv_99_m_s": corr * 1e3, "payload_t": payload,
                    "t12_payload_edge_t": t12h["payload_t"], "t12_payload_margin_t": t12h["payload_margin_t"]})
        print(f"{e['window']} {e['profile']:12s} v {e['v_entry']:5.2f}: pre-pass burn {pre*1e3:5.0f} m/s, correction (99%) "
              f"{corr*1e3:4.0f} m/s -> payload {payload:5.0f} t (section 11: {t12h['payload_t']:.0f} t at the edge, "
              f"{t12h['payload_margin_t']:.0f} t with 0.5 deg margin)")
    out["payload"] = pay
    out["runtime_s"] = time.time() - t_start
    json.dump(out, open(R("t13.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
    print(f"done in {time.time()-t_start:.0f} s")
