"""Turn the simulation sweeps into evidence for the gate (results/evidence_sim.json).
Reference values are what elastic crack theory and the slip budget predict; tolerances are fixed here.
"""
import json
import numpy as np, pandas as pd

E = []
def claim(cid, text, measured, reference, tol, mode, comparator, kind="residual", **kw):
    E.append(dict(id=cid, claim=text, measured=float(measured), reference=float(reference), tol=float(tol), mode=mode,
                  kind=kind, comparator=comparator, **kw))
    print(f"{cid}: measured {measured:.4g}  reference {reference:.4g}  tol {tol} [{mode}]  {text}")

def slope(x, y):
    return np.polyfit(np.log(x), np.log(y), 1)[0]

r = pd.read_csv("results/sim_sweeps_runs.csv")
# A run enters a scaling fit only if every event is a full rupture and the cycle is periodic; runs with
# partial ruptures are analysed separately (rule added after W_d20 turned out to alternate full and partial events).
r["clean"] = (r.n_full == r.n_events) & (r.T_cv < 0.01)
W, Z, MU = (r[r.run.str.startswith(p) & r.clean].copy() for p in ("W_", "Z_", "MU_"))

# ---- iteration 1: constant stress drop -------------------------------------------------------------
claim("S1", "[iteration 1] recurrence interval scales linearly with rupture width (exponent of T against W)", slope(W.width_km, W.T_yr), 1.0, 0.2, "abs",
      "constant stress drop: T = (pi/2) dtau W / (mu V_pl), exponent 1")
claim("S2", "[iteration 1] recurrence interval scales inversely with shear modulus (exponent of T against mu)", slope(MU.mu, MU.T_yr), -1.0, 0.15, "abs",
      "constant stress drop: exponent -1")
claim("S3", "[iteration 1] seismic moment per event does not depend on shear modulus (exponent of mu*potency against mu)",
      slope(MU.mu, MU.mu * MU.potency), 0.0, 0.1, "abs", "constant stress drop: M0 ~ dtau W^2 L, exponent 0")
budget = r.slip_max / (r.T_yr * r.vpl_mm_yr * 1e-3)
k = np.abs(budget - 1).values.argmax()
claim("S5", f"[iteration 1] peak slip per event equals loading rate x recurrence interval in every run (worst run: {r.run.values[k]})",
      budget.values[k], 1.0, 0.05, "rel", "fully seismic slip budget, D = V_pl T")

# ---- laws that do not assume a stress drop ---------------------------------------------------------
nc = r[r.z_sed == 0]                                        # no cover: a surface-breaking crack of depth W
ratio = 2 * nc.mu * 1e9 * nc.slip_mean / (np.pi * nc.width_km * 1e3 * nc.stress_drop_mpa * 1e6)
k = np.abs(ratio - 1).values.argmax()
claim("S4", f"every run without cover obeys the crack relation between slip, width, modulus and stress drop (worst run: {nc.run.values[k]})",
      ratio.values[k], 1.0, 0.15, "rel", "D = (pi/2) dtau W / mu, antiplane surface-breaking crack; covered runs are checked by C8 instead")
claim("S5b", "seismic coupling (peak coseismic slip over loading x interval) never exceeds 1", budget.max(), 1.0, 0.02, "lt",
      "slip budget: coseismic slip cannot exceed the loading", mode_note="measured must be below 1.02")
claim("S6", "magnitude grows with seismogenic depth: Mw change per doubling of rupture width", np.polyfit(np.log2(W.width_km), W.mw, 1)[0],
      2.0 * np.log10(2.0), 0.1, "abs", "M0 ~ dtau W^3 for equidimensional rupture and constant stress drop: 0.60 per doubling")

# ---- iteration 2: fracture-energy balance ----------------------------------------------------------
# A rupture spans the layer once the energy release rate K^2/(2 mu), K ~ dtau sqrt(pi W), reaches the fracture
# energy G_c ~ b sigma Dc (weakly logarithmic), so dtau ~ sqrt(mu G_c / W) and T = D/V_pl ~ sqrt(sigma Dc W / mu) / V_pl.
claim("S7", "[iteration 2, same runs that suggested it] recurrence interval scales as the square root of rupture width", slope(W.width_km, W.T_yr), 0.5, 0.15, "abs",
      "fracture-energy balance: T ~ sqrt(G_c W / mu) / V_pl")
claim("S8", "[iteration 2, same runs that suggested it] recurrence interval scales as the inverse square root of shear modulus", slope(MU.mu, MU.T_yr), -0.5, 0.15, "abs",
      "fracture-energy balance")
try:
    f = pd.read_csv("results/sim_fresh_runs.csv")
    f["clean"] = (f.n_full == f.n_events) & (f.T_cv < 0.01)
    DC, SG = (f[f.run.str.startswith(p) & f.clean] for p in ("DC_", "SIG_"))
    claim("S9", "[iteration 2, fresh runs] recurrence interval scales as the square root of the slip-weakening distance Dc", slope(DC.dc, DC.T_yr), 0.5, 0.15, "abs",
          f"fracture-energy balance, G_c ~ b sigma Dc; {len(DC)} clean runs", n=len(DC), n_min=3)
    claim("S10", "[iteration 2, fresh runs] recurrence interval scales as the square root of effective normal stress", slope(SG.sig_max, SG.T_yr), 0.5, 0.15, "abs",
          f"fracture-energy balance, G_c ~ b sigma Dc; {len(SG)} clean runs", n=len(SG), n_min=3)
    claim("S11", "[iteration 2, fresh runs] stress drop scales as the square root of Dc", slope(DC.dc, DC.stress_drop_mpa), 0.5, 0.15, "abs",
          "fracture-energy balance: dtau ~ sqrt(mu G_c / W)", n=len(DC), n_min=3)
except FileNotFoundError:
    print("fresh sweeps not run yet")
json.dump(E, open("results/evidence_sim.json", "w"), indent=1)
