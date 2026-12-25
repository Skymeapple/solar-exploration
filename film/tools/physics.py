"""Computes every physical number used in the film and writes physics.json.

Ephemeris: Standish's approximate Keplerian elements (JPL, valid 1800-2050; the 2088 sky uses the
same linear rates, good to well under a degree, which is ample for "is Earth up at sunset?").
Dates of the transfer are this repository's own 2033 minimum-energy window (results/mission_windows.csv).
"""
import csv, json, math, pathlib
from datetime import date, timedelta
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, fsolve
from scipy.special import ellipk

HERE = pathlib.Path(__file__).resolve().parent.parent
GM = 0.01720209895 ** 2  # AU^3/day^2
EL = {  # a, e, I, L, long.peri, node ; rates per century
    "earth": ([1.00000261, .01671123, -.00001531, 100.46457166, 102.93768193, 0.0],
              [.00000562, -.00004392, -.01294668, 35999.37244981, .32327364, 0.0]),
    "mars": ([1.52371034, .09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891],
             [.00001847, .00007882, -.00813131, 19140.30268499, .44441088, -.29257343]),
}

def pos(body, d):
    T = (d.toordinal() - date(2000, 1, 1).toordinal() - .5) / 36525
    a, e, I, L, w, O = [x + r * T for x, r in zip(*EL[body])]
    I, M, om, O = map(math.radians, (I, (L - w + 180) % 360 - 180, w - O, O))
    E = brentq(lambda E: E - e * math.sin(E) - M, M - 1, M + 1)
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
    c, s = math.cos, math.sin
    return np.array([
        (c(om)*c(O) - s(om)*s(O)*c(I))*x + (-s(om)*c(O) - c(om)*s(O)*c(I))*y,
        (c(om)*s(O) + s(om)*c(O)*c(I))*x + (-s(om)*s(O) + c(om)*c(O)*c(I))*y,
        s(om)*s(I)*x + c(om)*s(I)*y])

row = next(r for r in csv.DictReader(open(HERE.parent / "results/mission_windows.csv"))
           if r["type"] == "minimum-energy" and r["depart"].startswith("2033"))
dep, arr = date.fromisoformat(row["depart"]), date.fromisoformat(row["arrive"])
tof = (arr - dep).days
r1, r2 = pos("earth", dep), pos("mars", arr)
f = lambda t, y: np.r_[y[3:], -GM * y[:3] / np.linalg.norm(y[:3]) ** 3]
fly = lambda v, **k: solve_ivp(f, (0, tof), np.r_[r1, v], rtol=1e-10, atol=1e-12, **k)
ve = pos("earth", dep + timedelta(1)) - pos("earth", dep - timedelta(1))
v0 = fsolve(lambda v: fly(v).y[:3, -1] - r2, ve / 2 * 1.1)  # shooting solution
sol = fly(v0, t_eval=np.linspace(0, tof, 241))
assert np.linalg.norm(sol.y[:3, -1] - r2) < 1e-6
ang = np.unwrap(np.arctan2(sol.y[1], sol.y[0]))
c3 = (np.linalg.norm(v0 - ve / 2) * 1731.4568) ** 2
assert abs(c3 - float(row["c3"])) / float(row["c3"]) < .1, (c3, row["c3"])

period = lambda L, g, A: 4 * math.sqrt(L / g) * ellipk(math.sin(A / 2) ** 2)
A, L = math.radians(20), 4.0
# Earth's elongation from the Sun seen from Mars; positive = east of the Sun = evening star
def elong(d):
    m, e = pos("mars", d), pos("earth", d)
    s, k = -m, e - m
    return math.degrees(math.atan2(s[0]*k[1] - s[1]*k[0], s[:2] @ k[:2]))
el = {date(2088, 1, 1) + timedelta(i): elong(date(2088, 1, 1) + timedelta(i)) for i in range(366)}
ev = [d for d, v in el.items() if v > 20]
best = max(el, key=el.get)

# Sky over the settlement: Hellas Planitia, 42 S, Sun 4 degrees up in the west.
LAT, SUN_ALT = math.radians(-42), math.radians(4)
def _pole():
    ra, de, ob = map(math.radians, (317.681, 52.887, 23.4393))
    x, y, z = math.cos(de)*math.cos(ra), math.cos(de)*math.sin(ra), math.sin(de)
    return np.array([x, y*math.cos(ob) + z*math.sin(ob), -y*math.sin(ob) + z*math.cos(ob)])
POLE = _pole()
def evening(d):
    """Earth's altitude and its azimuth offset from the Sun (positive = to the right), and the Sun's declination."""
    m, e = pos("mars", d), pos("earth", d)
    s, k = -m / np.linalg.norm(m), (e - m) / np.linalg.norm(e - m)
    sd = s @ POLE
    cH = (math.sin(SUN_ALT) - math.sin(LAT)*sd) / (math.cos(LAT)*math.sqrt(1 - sd*sd))
    if abs(cH) > 1: return None
    H = math.acos(cH)                       # afternoon hour angle: Sun is west of the meridian
    u = s - sd*POLE; u /= np.linalg.norm(u) # equatorial direction beneath the Sun
    w = np.cross(POLE, u)                   # east of it
    mer = u*math.cos(H) + w*math.sin(H)     # local meridian lies east of a setting Sun
    zen = mer*math.cos(LAT) + POLE*math.sin(LAT)
    north = POLE*math.cos(LAT) - mer*math.sin(LAT); east = np.cross(north, zen)
    az = lambda v: math.degrees(math.atan2(v @ east, v @ north))
    return math.degrees(math.asin(k @ zen)), (az(k) - az(s) + 180) % 360 - 180, math.degrees(math.asin(sd))
# Pick the evening whose Earth sits nearest 18 deg up, 31 deg right of the Sun, in southern summer (a composition choice).
sky = {d: evening(d) for d in ev}
best = min((d for d in ev if sky[d] and sky[d][2] < -15), key=lambda d: math.hypot(sky[d][0] - 18, sky[d][1] - 31))
orbit = lambda b, n: [pos(b, date(2033, 4, 28) + timedelta(i * n / 240))[:2].tolist() for i in range(241)]
out = dict(depart=str(dep), arrive=str(arr), tof=tof, c3=c3, sweep_deg=math.degrees(ang[-1] - ang[0]),
           path=sol.y[:2].T.tolist(), earth_orbit=orbit("earth", 365.25), mars_orbit=orbit("mars", 686.98),
           earth_track=[pos("earth", dep + timedelta(i*tof/240))[:2].tolist() for i in range(241)],
           mars_track=[pos("mars", dep + timedelta(i*tof/240))[:2].tolist() for i in range(241)],
           swing=dict(L=L, amp_deg=20, mars=period(L, 3.721, A), earth=period(L, 9.807, A)),
           evening_star_2088=[str(ev[0]), str(ev[-1]), len(ev)] if ev else None,
           film_day=str(best), film_elongation=el[best],
           earth_alt=sky[best][0], earth_daz=sky[best][1], sun_dec=sky[best][2])
out = json.loads(json.dumps(out, default=float))
json.dump(out, open(HERE / "physics.json", "w"))
print({k: v for k, v in out.items() if not isinstance(v, list) or len(v) < 5})
if __import__("sys").argv[1:]:
    for d in ev[::15]: print(d, round(el[d], 1), sky[d] and [round(x, 1) for x in sky[d]])
