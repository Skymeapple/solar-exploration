"""Checks of the simulator against closed-form physical laws. Writes results/evidence_code.json:
measured value, reference value and tolerance for each claim. The verdicts are minted by gate.py, not here.
"""
import json, os, sys, tempfile, shutil
import numpy as np, pandas as pd
import qd
from qd import qdyn, YR

TMP = os.environ.get("QUAKE_TMP", tempfile.gettempdir())
E = []
SURF_OFFSET = 0.5        # QDYN's first element is centred half a cell below the free surface

def claim(cid, text, measured, reference, tol, kind="residual", comparator="", mode="rel"):
    E.append(dict(id=cid, claim=text, measured=float(measured), reference=float(reference), tol=float(tol),
                  mode=mode, kind=kind, comparator=comparator))
    print(f"{cid}: measured {measured:.5g}  reference {reference:.5g}  ({comparator})")

def spring(k_over_kc, v_load_factor=1.0, tmax=None, a=0.010, b=0.015, dc=1e-5, sigma=5e6, v=1e-6, perturb=1.01):
    """QDYN spring-slider. Returns time series DataFrame."""
    wd = tempfile.mkdtemp(prefix="sp_", dir=TMP); cwd = os.getcwd(); os.chdir(wd)
    try:
        kc = sigma * (b - a) / dc
        mu = 3e10
        p = qdyn()
        p.settings(dict(MESHDIM=0, MU=mu, L=mu / (k_over_kc * kc), VS=0, SIGMA=sigma, V_PL=v * v_load_factor,
                        TMAX=tmax or 400 * dc / v, ACC=1e-10, SOLVER=2, DTTRY=1e-6, NTOUT_OT=1, NTOUT=10 ** 9,
                        FRICTION_MODEL="RSF", SET_DICT_RSF=dict(RNS_LAW=0, THETA_LAW=1, A=a, B=b, DC=dc, V_SS=v,
                                                                V_0=perturb * v, TH_0=dc / v)))
        p.render_mesh(); p.write_input(); p.run(test=True); p.read_output(read_ox=False)
        return p.ot[0].copy()
    finally:
        os.chdir(cwd); shutil.rmtree(wd, ignore_errors=True)

def growth(ot, v=1e-6):
    """Ratio of late to early oscillation amplitude of ln(v/v_ss)."""
    x = np.log(ot.v.values / v); n = len(x)
    return np.abs(x[n // 2:]).max() / np.abs(x[: n // 4]).max()

# C1  Ruina (1983): a spring-slider is unstable iff k < k_c = sigma (b-a) / Dc
lo, hi = 0.8, 1.2
for _ in range(12):
    mid = 0.5 * (lo + hi)
    if growth(spring(mid)) > 1: lo = mid
    else: hi = mid
claim("C1", "spring-slider stability boundary equals Ruina's critical stiffness", 0.5 * (lo + hi), 1.0, 0.02,
      comparator="k_c = sigma(b-a)/Dc, Ruina 1983")

# C2  steady-state friction: a velocity step changes strength by sigma (a-b) ln(V2/V1)
a, b, sig = 0.010, 0.015, 5e6
ot = spring(50.0, v_load_factor=10.0, tmax=60 * 1e-5 / 1e-5, perturb=1.0)
dtau = ot.tau.values[-1] - ot.tau.values[0]
claim("C2", "steady-state strength change after a tenfold velocity step", dtau, sig * (a - b) * np.log(10.0), 0.01,
      comparator="sigma(a-b)ln(V2/V1), Dieterich 1979 / Ruina 1983")

# C3-C5 need a fault-column run with snapshots kept
wd = os.path.join(TMP, "verify_col")
c = dict(tmax_yr=30000.0)
ev, info = qd.run(c, workdir=wd, keep=True)
pre = [pd.read_csv(f"{wd}/output_dyn_pre_{i}", header=None, names=qd.OX_COLS, sep=r"\s+", comment="#") for i in (5, len(ev))]
dt = pre[1].t.iloc[0] - pre[0].t.iloc[0]
rate = (pre[1].slip.values - pre[0].slip.values) / dt / (1e-3 / YR)
z = (pre[0].x.values - pre[0].x.values.min()) / 1e3
# C3  kinematic slip budget: over whole cycles every depth slips at the plate rate
claim("C3", "long-term slip rate equals loading rate at every depth, after spin-up (worst depth)", rate[np.abs(rate - 1).argmax()], 1.0, 0.02,
      comparator="slip budget: seismic + aseismic slip = V_pl * t")
# C4  elastostatics: antiplane surface-breaking crack, mean slip = (pi/2) * stress drop * W / mu
e = ev.iloc[-1]
claim("C4", "event stress drop equals crack-theory value for its slip and width", e.stress_drop_mpa,
      2 * info["mu"] * 1e3 * e.slip_mean / (np.pi * e.width_km * 1e3), 0.15,
      comparator="dtau = 2 mu D / (pi W), antiplane crack with free surface (Knopoff 1958)")
# C5  recurrence interval = slip per event at mid-depth / loading rate
T = np.diff(ev.t_yr.values)[-1]
claim("C5", "recurrence interval equals peak coseismic slip over loading rate", T, e.slip_max / 1e-3, 0.03,
      comparator="T = D / V_pl")
shutil.rmtree(wd, ignore_errors=True)
# C6  grid convergence: halving the cell size leaves the recurrence interval unchanged
ev2, _ = qd.run(dict(tmax_yr=30000.0, n=1024))
claim("C6", "recurrence interval converged under grid refinement (512 vs 1024 cells)", np.diff(ev2.t_yr.values)[-1], T, 0.02,
      comparator="self-convergence")
# C7  solver tolerance: tightening by 100x leaves the recurrence interval unchanged
ev3, _ = qd.run(dict(tmax_yr=30000.0, acc=1e-9))
claim("C7", "recurrence interval insensitive to solver tolerance (1e-7 vs 1e-9)", np.diff(ev3.t_yr.values)[-1], T, 0.02,
      comparator="self-convergence")
# C8  independent elastostatics: stress change recomputed from the slip of an event with a screw-dislocation
#     kernel and its free-surface image, for a column with 3 km of velocity-strengthening cover
wd = os.path.join(TMP, "verify_col2")
ev8, info8 = qd.run(dict(tmax_yr=12000.0, z_sed=3.0, d_seis=17.0), workdir=wd, keep=True)
i = len(ev8)
pre, post = (pd.read_csv(f"{wd}/output_dyn_{w}_{i}", header=None, names=qd.OX_COLS, sep=r"\s+", comment="#") for w in ("pre", "post"))
zc = pre.x.values - pre.x.values.min(); h = zc[1] - zc[0]; zc = zc + SURF_OFFSET * h
s8 = post.slip.values - pre.slip.values
dt_q = post.tau.values - pre.tau.values
G = info8["mu"] * 1e9 / (2 * np.pi)
def kern(zi, xj):                      # stress at zi from unit slip on [xj-h/2, xj+h/2]
    return G * (1.0 / (zi - xj - h / 2) - 1.0 / (zi - xj + h / 2))
K = kern(zc[:, None], zc[None, :]) + kern(zc[:, None], -zc[None, :])
dt_i = K @ s8
inner = slice(4, len(zc) // 2 + len(zc) // 4)        # away from the truncated bottom of the mesh
claim("C8", "stress change of an event recomputed with an independent dislocation kernel (worst element, relative to peak stress change)",
      np.abs(dt_q - dt_i)[inner].max() / np.abs(dt_q).max(), 0.0, 0.03, mode="abs",
      comparator="screw dislocation plus free-surface image, piecewise-constant slip (independent of QDYN's spectral kernel)")
shutil.rmtree(wd, ignore_errors=True)
os.makedirs("results", exist_ok=True)
json.dump(E, open("results/evidence_code.json", "w"), indent=1)
