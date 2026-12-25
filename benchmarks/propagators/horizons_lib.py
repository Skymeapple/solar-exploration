"""Shared pieces for the heliocentric tests (t5-t7): JPL Horizons access with an
on-disk cache, perturber ephemerides, the n-body force model and a Lambert solver.

Frames and units: ICRF, solar-system barycentre unless stated, TDB, km, km/s.
"""
import gzip, json, os, time, urllib.parse, urllib.request
from datetime import datetime, timedelta

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "data", "horizons")
os.makedirs(CACHE, exist_ok=True)
DAY = 86400.0
AU = 149597870.7                      # km
C2 = 299792.458 ** 2                  # (km/s)^2
EPS = np.radians(23.43928111)         # obliquity of the ecliptic, J2000 (IAU 2006)
ECL_N = np.array([0.0, -np.sin(EPS), np.cos(EPS)])   # ecliptic north pole in ICRF

# DE440 GM values, km^3/s^2 (planets as system barycentres where the moons ride along)
GM = {"10": 1.32712440041279419e11, "1": 2.2031868551e4, "2": 3.24858592e5,
      "399": 3.98600435507e5, "301": 4.902800118e3, "4": 4.2828375816e4,
      "5": 1.267127641e8, "6": 3.79405848418e7, "7": 5.7945564e6, "8": 6.83652710058e6}
GM["499"] = GM["4"]                   # Mars body vs Mars barycentre: Phobos/Deimos are negligible
PLANETS = ["10", "1", "2", "399", "301", "4", "5", "6", "7", "8"]
R_MARS = 3389.5                       # km, mean radius


def horizons(cmd, start, stop, step, center="500@0"):
    """Return (jd_tdb, states[N,6]) from Horizons, cached on disk."""
    key = f"{cmd}_{center}_{start}_{stop}_{step}".replace(" ", "").replace("@", "at").replace(":", "")
    path = os.path.join(CACHE, key + ".json")
    gz = path + ".gz"
    if os.path.exists(path):
        rows = json.load(open(path))
    elif os.path.exists(gz):
        rows = json.load(gzip.open(gz, "rt"))
    else:
        q = {"format": "json", "COMMAND": f"'{cmd}'", "EPHEM_TYPE": "'VECTORS'", "CENTER": f"'{center}'",
             "START_TIME": f"'{start}'", "STOP_TIME": f"'{stop}'", "STEP_SIZE": f"'{step}'",
             "REF_SYSTEM": "'ICRF'", "REF_PLANE": "'FRAME'", "OUT_UNITS": "'KM-S'", "VEC_TABLE": "'2'",
             "CSV_FORMAT": "'YES'", "VEC_LABELS": "'NO'", "TIME_TYPE": "'TDB'", "OBJ_DATA": "'NO'"}
        url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
        for attempt in range(6):  # Horizons resets connections under bursts; back off and retry
            try:
                res = json.load(urllib.request.urlopen(url, timeout=180))["result"]
                break
            except OSError:
                if attempt == 5:
                    raise
                time.sleep(5 * 2 ** attempt)
        if "$$SOE" not in res:
            raise RuntimeError(f"Horizons returned no data for {cmd} {start}..{stop}:\n{res[-600:]}")
        body = res[res.index("$$SOE") + 5: res.index("$$EOE")]
        rows = [[float(c) for i, c in enumerate(l.split(",")[:-1]) if i != 1]
                for l in body.strip().splitlines()]
        with gzip.open(gz, "wt") as fh:
            json.dump(rows, fh)
        time.sleep(1.0)
    a = np.array(rows)
    return a[:, 0], a[:, 1:7]


def jd(s):
    """'YYYY-MM-DD HH:MM' (TDB) -> Julian date."""
    d = datetime.strptime(s, "%Y-%m-%d %H:%M")
    return 2440587.5 + (d - datetime(1970, 1, 1)).total_seconds() / DAY


def cal(j, fmt="%Y-%m-%d %H:%M"):
    return (datetime(1970, 1, 1) + timedelta(days=float(j) - 2440587.5)).strftime(fmt)


class Ephemeris:
    """Hermite interpolation of Horizons states for the perturbing bodies."""

    def __init__(self, start, stop, bodies=PLANETS, step="6 h"):
        self.f = {}
        for b in bodies:
            t, s = horizons(b, start, stop, step)
            self.t0 = t[0]
            self.f[b] = CubicHermiteSpline((t - t[0]) * DAY, s[:, :3], s[:, 3:])
        self.df = {b: f.derivative() for b, f in self.f.items()}

    def pos(self, b, jd_tdb):
        return self.f[b]((jd_tdb - self.t0) * DAY)

    def vel(self, b, jd_tdb):
        return self.df[b]((jd_tdb - self.t0) * DAY)


def rhs_factory(eph, bodies, srp_k=0.0, gr=False):
    """Point-mass gravity of `bodies` + SRP + optionally the Sun's 1PN
    (Schwarzschild, PPN beta=gamma=1) term.
    srp_k: scalar  -> cannonball SRP, k = Cr*A/m in m^2/kg, along the Sun line;
           3-vector -> (k_R, k_T, k_N): the same 1/r^2 pressure split into heliocentric
                       radial / transverse / normal components (an empirical model that
                       absorbs non-radial forces from e.g. tilted solar arrays)."""
    rtn = np.ndim(srp_k) == 1
    P0 = 4.56e-6  # N/m^2 at 1 AU

    def rhs(t, s, jd0):
        r = s[:3]; a = np.zeros(3); jdt = jd0 + t / DAY
        for b in bodies:
            d = r - eph.pos(b, jdt); a -= GM[b] * d / np.linalg.norm(d) ** 3
        if np.any(srp_k) or gr:
            d = r - eph.pos("10", jdt); rn = np.linalg.norm(d)
            v = s[3:] - eph.vel("10", jdt)
        if rtn:
            rh = d / rn; h = np.cross(d, v); nh = h / np.linalg.norm(h); th = np.cross(nh, rh)
            a += P0 * (AU / rn) ** 2 / 1000.0 * (srp_k[0] * rh + srp_k[1] * th + srp_k[2] * nh)
        elif srp_k:
            a += P0 * (AU / rn) ** 2 * srp_k / 1000.0 * d / rn  # m/s^2 -> km/s^2
        if gr:
            a += GM["10"] / (C2 * rn ** 3) * ((4 * GM["10"] / rn - v @ v) * d + 4 * (d @ v) * v)
        return np.concatenate([s[3:], a])
    return rhs


def propagate(eph, bodies, s0, jd0, jds, srp_k=0.0, gr=False, rtol=1e-12):
    jds = np.atleast_1d(jds)
    sol = solve_ivp(rhs_factory(eph, bodies, srp_k, gr), (0, (jds[-1] - jd0) * DAY), s0, args=(jd0,),
                    method="DOP853", t_eval=(jds - jd0) * DAY, rtol=rtol, atol=1e-6)
    return sol.y.T


def _stumpff(z):
    if z > 1e-8:
        sz = np.sqrt(z); return (1 - np.cos(sz)) / z, (sz - np.sin(sz)) / sz ** 3
    if z < -1e-8:
        sz = np.sqrt(-z); return (1 - np.cosh(sz)) / z, (np.sinh(sz) - sz) / sz ** 3
    return 0.5, 1.0 / 6.0


def lambert(r1, r2, tof, mu, normal=ECL_N):
    """Zero-revolution prograde Lambert solver (universal variables, Bate/Vallado).
    'Prograde' is judged against `normal` (default: the ecliptic pole, which is what
    planetary transfers circulate about; ICRF z would be Earth's equator)."""
    n1, n2 = np.linalg.norm(r1), np.linalg.norm(r2)
    dnu = np.arccos(np.clip(r1 @ r2 / (n1 * n2), -1, 1))
    if np.cross(r1, r2) @ normal < 0:
        dnu = 2 * np.pi - dnu
    A = np.sin(dnu) * np.sqrt(n1 * n2 / (1 - np.cos(dnu)))

    def y(z):
        C, S = _stumpff(z); return n1 + n2 + A * (z * S - 1) / np.sqrt(C)

    def F(z):
        yz = y(z)
        if yz < 0:
            return -tof * np.sqrt(mu)
        C, S = _stumpff(z)
        return (yz / C) ** 1.5 * S + A * np.sqrt(yz) - np.sqrt(mu) * tof

    lo = -4 * np.pi ** 2
    while y(lo) < 0:
        lo += 0.1
    z = brentq(F, lo, 4 * np.pi ** 2 - 1e-6, xtol=1e-14)
    yz = y(z)
    f = 1 - yz / n1; g = A * np.sqrt(yz / mu); gd = 1 - yz / n2
    return (r2 - f * r1) / g, (gd * r2 - r1) / g, np.degrees(dnu)
