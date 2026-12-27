"""Test 2: Tensorgator's analytic secular-J2 model against a numerical reference.

Reference ("truth"): DOP853 integration of the full (non-averaged) J2 gravity field
using Tensorgator's own MU/RE/J2, so only the *model* is being tested. Energy and
the polar angular momentum are conserved by that field and are printed as a check
on the reference itself.

For each orbit we report the position error over 7 days for two ways of seeding
Tensorgator:
  A. "as-given": the initial osculating elements are fed in directly (what you get
     from a state vector, e.g. input_type='rv');
  B. "best fit": the 6 elements are least-squares fitted to the truth over day 1,
     which is the best this model can do (its floor).
Then:
  C. the effect of Tensorgator's non-standard MU (3.98600937e14 vs EGM96/WGS-84
     3.986004418e14), measured by re-running with the standard value.
"""
import json, os, subprocess, sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

from tensorgator.constants import MU, RE, J2
if os.environ.get("TG_MU"):  # used by part C: patch before prop_cpu captures the constant
    import tensorgator.constants as _c
    _c.MU = float(os.environ["TG_MU"])
from tensorgator.prop_cpu import propagate_constellation_cpu

HERE = os.path.dirname(os.path.abspath(__file__))
MU_STD = 3.986004418e14

ORBITS = {
    "ISS-like 400 km, i=51.6": [RE + 400e3, 0.0005, 51.6, 30, 40, 10],
    "Starlink 550 km, i=53": [RE + 550e3, 0.0002, 53.0, 120, 90, 200],
    "SSO 800 km, i=98.6": [RE + 800e3, 0.001, 98.6, 250, 60, 0],
    "GTO 250x35786 km, i=28": [RE + (250e3 + 35786e3) / 2, 0.73, 28.0, 10, 180, 0],
    "Molniya, i=63.4": [26600e3, 0.74, 63.4, 80, 270, 0],
}


def el2rv(a, e, i, raan, w, M, mu=MU):
    E = M
    for _ in range(50):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    r = a * (1 - e * np.cos(E))
    vx, vy = -np.sqrt(mu * a) / r * np.sin(E), np.sqrt(mu * a * (1 - e * e)) / r * np.cos(E)
    cO, sO, cw, sw, ci, si = np.cos(raan), np.sin(raan), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    R = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci],
                  [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci],
                  [sw * si, cw * si]])
    return np.concatenate([R @ [x, y], R @ [vx, vy]])


def j2_rhs(t, s):
    r = s[:3]; rn = np.linalg.norm(r); z2 = (r[2] / rn) ** 2
    k = 1.5 * J2 * MU * RE ** 2 / rn ** 5
    a = -MU * r / rn ** 3 + k * r * np.array([5 * z2 - 1, 5 * z2 - 1, 5 * z2 - 3])
    return np.concatenate([s[3:], a])


def invariants(s):
    r = s[:3]; v = s[3:]; rn = np.linalg.norm(r)
    U = -MU / rn * (1 - J2 * (RE / rn) ** 2 * (1.5 * (r[2] / rn) ** 2 - 0.5))
    return 0.5 * v @ v + U, r[0] * v[1] - r[1] * v[0]


def tg(el, times):
    return propagate_constellation_cpu(np.array([el], float), times)[0]


results = {"constants": {"MU": MU, "MU_standard": MU_STD, "RE": RE, "J2": J2}, "orbits": {}}
mu_mode = len(sys.argv) > 1 and sys.argv[1] == "--mu-only"

for name, (a, e, i, O, w, M) in ORBITS.items():
    el = np.array([a, e, np.radians(i), np.radians(O), np.radians(w), np.radians(M)])
    period = 2 * np.pi * np.sqrt(a ** 3 / MU)
    dt = min(60.0, period / 200)
    times = np.arange(0, 7 * 86400 + 1, dt)
    if mu_mode:
        print(json.dumps({name: tg(el, times)[:: max(1, len(times) // 2000)].tolist()}))
        continue
    sol = solve_ivp(j2_rhs, (0, times[-1]), el2rv(*el), method="DOP853", t_eval=times,
                    rtol=1e-12, atol=1e-6)
    truth = sol.y[:3].T
    E0, H0 = invariants(sol.y[:, 0]); E1, H1 = invariants(sol.y[:, -1])

    errA = np.linalg.norm(tg(el, times) - truth, axis=1)

    day1 = times <= 86400
    sub = slice(None, None, 3)
    x0 = el.copy()
    scale = np.array([1e3, 1e-4, 1e-4, 1e-4, 1e-2, 1e-2])
    def resid(p):
        return (tg(x0 + p * scale, times[day1][sub]) - truth[day1][sub]).ravel() / 1000.0
    fit = least_squares(resid, np.zeros(6), method="lm", xtol=1e-12, ftol=1e-12, max_nfev=400)
    elB = x0 + fit.x * scale
    errB = np.linalg.norm(tg(elB, times) - truth, axis=1)

    def at(err, d):
        return float(err[np.argmin(abs(times - d * 86400))])
    def mx(err, d):
        return float(err[times <= d * 86400].max())
    results["orbits"][name] = {
        "period_min": period / 60,
        "truth_check": {"rel_energy_drift": abs((E1 - E0) / E0), "rel_Hz_drift": abs((H1 - H0) / H0)},
        "A_as_given_max_err_km": {"1 orbit": mx(errA, period / 86400) / 1e3, "1 d": mx(errA, 1) / 1e3,
                                   "7 d": mx(errA, 7) / 1e3},
        "B_best_fit_max_err_km": {"fit window (1 d)": mx(errB, 1) / 1e3, "7 d": mx(errB, 7) / 1e3},
        "fit_delta_a_m": float(elB[0] - el[0]),
    }
    np.save(os.path.join(HERE, "results", f"t2_{name.split()[0]}.npy"),
            np.stack([times, errA, errB])[:, :: max(1, len(times) // 3000)])
    r = results["orbits"][name]
    print(f"{name:26s} truth dE/E={r['truth_check']['rel_energy_drift']:.1e}  "
          f"A: 1orb {r['A_as_given_max_err_km']['1 orbit']:.2f} km, 1d {r['A_as_given_max_err_km']['1 d']:.1f} km, "
          f"7d {r['A_as_given_max_err_km']['7 d']:.1f} km | B: 1d {r['B_best_fit_max_err_km']['fit window (1 d)']:.2f} km, "
          f"7d {r['B_best_fit_max_err_km']['7 d']:.2f} km  (fit da={r['fit_delta_a_m']:.0f} m)", flush=True)

if not mu_mode:
    # C. effect of the non-standard MU: rerun Tensorgator in a subprocess with MU patched.
    def run(mu):
        env = dict(os.environ, TG_MU=repr(mu))
        outp = subprocess.run([sys.executable, os.path.abspath(__file__), "--mu-only"], env=env,
                              capture_output=True, text=True, check=True).stdout
        d = {}
        for line in outp.splitlines():
            if line.startswith("{"):
                d.update(json.loads(line))
        return d
    std, own = run(MU_STD), run(MU)
    results["mu_effect_km_after_1d_7d"] = {}
    for name in ORBITS:
        d = np.linalg.norm(np.array(own[name]) - np.array(std[name]), axis=1)
        n = len(d)
        results["mu_effect_km_after_1d_7d"][name] = [float(d[: n // 7 + 1].max() / 1e3), float(d.max() / 1e3)]
        print(f"MU effect {name:26s}: {d[: n // 7 + 1].max()/1e3:.2f} km after 1 d, {d.max()/1e3:.2f} km after 7 d")
    with open(os.path.join(HERE, "results", "t2.json"), "w") as fh:
        json.dump(results, fh, indent=1)
