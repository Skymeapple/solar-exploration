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
"""
import json, os, time, urllib.parse, urllib.request
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import minimize_scalar, brentq

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "data", "horizons")
os.makedirs(CACHE, exist_ok=True)
DAY = 86400.0
AU = 149597870.7  # km

# DE440 GM values, km^3/s^2 (planets as system barycentres where the moons ride along)
GM = {"10": 1.32712440041279419e11, "1": 2.2031868551e4, "2": 3.24858592e5,
      "399": 3.98600435507e5, "301": 4.902800118e3, "4": 4.2828375816e4,
      "5": 1.267127641e8, "6": 3.79405848418e7, "7": 5.7945564e6, "8": 6.83652710058e6}
NAMES = {"10": "Sun", "1": "Mercury", "2": "Venus", "399": "Earth", "301": "Moon",
         "4": "Mars", "5": "Jupiter", "6": "Saturn", "7": "Uranus", "8": "Neptune"}


def horizons(cmd, start, stop, step, center="500@0"):
    """Return (jd_tdb, states[N,6]) from Horizons, cached on disk."""
    key = f"{cmd}_{center}_{start}_{stop}_{step}".replace(" ", "").replace("@", "at").replace(":", "")
    path = os.path.join(CACHE, key + ".json")
    if not os.path.exists(path):
        q = {"format": "json", "COMMAND": f"'{cmd}'", "EPHEM_TYPE": "'VECTORS'", "CENTER": f"'{center}'",
             "START_TIME": f"'{start}'", "STOP_TIME": f"'{stop}'", "STEP_SIZE": f"'{step}'",
             "REF_SYSTEM": "'ICRF'", "REF_PLANE": "'FRAME'", "OUT_UNITS": "'KM-S'", "VEC_TABLE": "'2'",
             "CSV_FORMAT": "'YES'", "VEC_LABELS": "'NO'", "TIME_TYPE": "'TDB'", "OBJ_DATA": "'NO'"}
        url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
        for attempt in range(6):  # Horizons resets connections under bursts; back off and retry
            try:
                res = json.load(urllib.request.urlopen(url, timeout=120))["result"]
                break
            except OSError:
                if attempt == 5:
                    raise
                time.sleep(5 * 2 ** attempt)
        body = res[res.index("$$SOE") + 5: res.index("$$EOE")]
        rows = [[float(c) for i, c in enumerate(l.split(",")[:-1]) if i != 1]
                for l in body.strip().splitlines()]
        json.dump(rows, open(path, "w"))
    a = np.array(json.load(open(path)))
    return a[:, 0], a[:, 1:7]


def jd(s):
    """'YYYY-MM-DD HH:MM' (TDB) -> Julian date."""
    from datetime import datetime
    d = datetime.strptime(s, "%Y-%m-%d %H:%M")
    return 2440587.5 + (d - datetime(1970, 1, 1)).total_seconds() / DAY


class Ephemeris:
    """Hermite interpolation of Horizons states for the perturbing bodies."""

    def __init__(self, start, stop, bodies):
        self.f = {}
        for b in bodies:
            t, s = horizons(b, start, stop, "6 h")
            ts = (t - t[0]) * DAY
            self.t0 = t[0]
            self.f[b] = CubicHermiteSpline(ts, s[:, :3], s[:, 3:])

    def pos(self, b, jd_tdb):
        return self.f[b]((jd_tdb - self.t0) * DAY)


def rhs_factory(eph, bodies, srp_k=0.0, gr=False):
    """Point-mass gravity of `bodies` + cannonball SRP (k = Cr*A/m in m^2/kg)
    + optionally the Sun's 1PN (Schwarzschild, PPN beta=gamma=1) term."""
    P0 = 4.56e-6  # N/m^2 at 1 AU
    C2 = 299792.458 ** 2

    def rhs(t, s, jd0):
        r = s[:3]; a = np.zeros(3); jdt = jd0 + t / DAY
        for b in bodies:
            d = r - eph.pos(b, jdt); a -= GM[b] * d / np.linalg.norm(d) ** 3
        if srp_k:
            d = r - eph.pos("10", jdt); rn = np.linalg.norm(d)
            a += P0 * (AU / rn) ** 2 * srp_k / 1000.0 * d / rn  # m/s^2 -> km/s^2
        if gr:
            d = r - eph.pos("10", jdt); rn = np.linalg.norm(d)
            v = s[3:] - eph.f["10"].derivative()((jdt - eph.t0) * DAY)
            a += GM["10"] / (C2 * rn ** 3) * ((4 * GM["10"] / rn - v @ v) * d + 4 * (d @ v) * v)
        return np.concatenate([s[3:], a])
    return rhs


def propagate(eph, bodies, s0, jd0, jds, srp_k=0.0, gr=False):
    sol = solve_ivp(rhs_factory(eph, bodies, srp_k, gr), (0, (jds[-1] - jd0) * DAY), s0, args=(jd0,),
                    method="DOP853", t_eval=(jds - jd0) * DAY, rtol=1e-12, atol=1e-6)
    return sol.y.T


def lambert(r1, r2, tof, mu):
    """Single-revolution prograde Lambert solver (universal variables, Bate/Vallado)."""
    c = np.linalg.norm(r2 - r1); n1, n2 = np.linalg.norm(r1), np.linalg.norm(r2)
    dnu = np.arccos(np.clip(r1 @ r2 / (n1 * n2), -1, 1))
    if np.cross(r1, r2)[2] < 0:  # prograde w.r.t. the ecliptic-ish z of ICRF
        dnu = 2 * np.pi - dnu
    A = np.sin(dnu) * np.sqrt(n1 * n2 / (1 - np.cos(dnu)))

    def C(z): return (1 - np.cos(np.sqrt(z))) / z if z > 1e-8 else ((1 - np.cosh(np.sqrt(-z))) / z if z < -1e-8 else 0.5)
    def S(z): return ((np.sqrt(z) - np.sin(np.sqrt(z))) / z ** 1.5 if z > 1e-8 else
                      ((np.sinh(np.sqrt(-z)) - np.sqrt(-z)) / (-z) ** 1.5 if z < -1e-8 else 1 / 6))
    def y(z): return n1 + n2 + A * (z * S(z) - 1) / np.sqrt(C(z))
    def F(z):
        yz = y(z)
        if yz < 0: return -tof
        return (yz / C(z)) ** 1.5 * S(z) + A * np.sqrt(yz) - np.sqrt(mu) * tof
    lo = -4 * np.pi ** 2
    while y(lo) < 0: lo += 0.1
    z = brentq(F, lo, 4 * np.pi ** 2 - 1e-6, xtol=1e-14)
    f = 1 - y(z) / n1; g = A * np.sqrt(y(z) / mu); gd = 1 - y(z) / n2
    return (r2 - f * r1) / g, (gd * r2 - r1) / g


out = {}
PL = ["10", "1", "2", "399", "301", "4", "5", "6", "7", "8"]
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
from datetime import datetime, timedelta
def cal(j): return (datetime(1970, 1, 1) + timedelta(days=j - 2440587.5)).strftime("%Y-%m-%d")
thresh = 10 * np.median(dv)
events = [(cal(t[i]) + " -> " + cal(t[i + 1]), float(dv[i])) for i in range(len(dv)) if dv[i] > thresh]
print(f"C  daily velocity residual: median {np.median(dv):.3f} mm/s; days above {thresh:.2f} mm/s:")
for e in events:
    print(f"     {e[0]}: {e[1]:.1f} mm/s")
out["C_maneuver_scan"] = {"median_mm_s": float(np.median(dv)), "threshold_mm_s": float(thresh), "events": events}
np.save(os.path.join(HERE, "results", "t5_dvscan.npy"), np.vstack([t[:-1] - t[0], dv]))

# ---- D. Lambert vs the real departure / arrival ----------------------------
jd_dep, jd_arr = jd("2020-07-30 12:53"), jd("2021-02-18 20:55")
_, e = horizons("399", "2020-07-30 12:53", "2020-07-30 13:53", "1 h", center="500@10")
_, m = horizons("4", "2021-02-18 20:55", "2021-02-18 21:55", "1 h", center="500@10")
v1, v2 = lambert(e[0, :3], m[0, :3], (jd_arr - jd_dep) * DAY, GM["10"])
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
