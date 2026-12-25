"""Simulation experiments: how the crustal column changes earthquake size and frequency in QDYN.

  python3 simulate.py sweeps     one-factor sweeps of seismogenic depth, sediment thickness, shear modulus
  python3 simulate.py complex    small nucleation size: partial ruptures and magnitude-frequency statistics
  python3 simulate.py fresh      sweeps of Dc and normal stress, run after the fracture-energy hypothesis was written down
  python3 simulate.py la         columns built from CVM-S4 and the catalog at Los Angeles fault zones
Each writes results/sim_<name>_runs.csv (one row per run) and results/sim_<name>_events.csv.
"""
import sys, itertools, multiprocessing as mp
import numpy as np, pandas as pd
import qd

RHO = 2700.0
SPINUP = 3                                    # events discarded before measuring a settled cycle

def vs_of(mu):                                # km/s from GPa at fixed density
    return float(np.sqrt(mu * 1e9 / RHO) / 1e3)

def one(job):
    name, c = job
    ev, info = qd.run(c)
    ev.insert(0, "run", name)
    info["run"] = name
    full = ev[ev.width_km > 0.8 * ev.width_km.max()] if len(ev) else ev
    settled = full.iloc[SPINUP:] if len(full) > SPINUP + 1 else full
    info.update(n_events=len(ev), n_full=len(full),
                T_yr=float(np.diff(settled.t_yr).mean()) if len(settled) > 1 else np.nan,
                T_cv=float(np.diff(settled.t_yr).std() / np.diff(settled.t_yr).mean()) if len(settled) > 2 else np.nan,
                slip_mean=settled.slip_mean.mean(), slip_max=settled.slip_max.mean(), width_km=settled.width_km.mean(),
                potency=settled.potency.mean(), stress_drop_mpa=settled.stress_drop_mpa.mean(), mw=settled.mw.mean(),
                surface_frac=settled.surface.mean() if len(settled) else np.nan)
    return ev, info

def run_all(jobs, label, procs=4):
    with mp.Pool(procs) as pool:
        out = pool.map(one, jobs, chunksize=1)
    evs = pd.concat([o[0] for o in out], ignore_index=True)
    runs = pd.DataFrame([o[1] for o in out])
    front = ["run", "z_sed", "d_seis", "mu", "vs", "dc", "ruina", "n_events", "n_full", "T_yr", "T_cv", "width_km",
             "slip_mean", "stress_drop_mpa", "mw", "potency", "surface_frac"]
    runs = runs[front + [k for k in runs.columns if k not in front]]
    runs.to_csv(f"results/sim_{label}_runs.csv", index=False, float_format="%.6g")
    evs.to_csv(f"results/sim_{label}_events.csv", index=False, float_format="%.6g")
    pd.set_option("display.width", 250)
    print(runs[front].round(3).to_string(index=False))
    return runs, evs

def sweeps():
    jobs = []
    for d in (10, 12, 14, 16, 18, 20):
        jobs.append((f"W_d{d}", dict(d_seis=d, tmax_yr=40000.0)))
    for z in (1, 2, 3, 4, 6, 8):
        jobs.append((f"Z_z{z}", dict(z_sed=z, d_seis=17, tmax_yr=40000.0)))
    jobs.append(("Z_z0", dict(z_sed=0, d_seis=17, tmax_yr=40000.0)))
    for mu in (16, 20, 25, 40, 48):
        jobs.append((f"MU_{mu}", dict(mu=mu, vs=vs_of(mu), tmax_yr=40000.0)))
    jobs.append(("MU_32", dict(mu=32, vs=vs_of(32), tmax_yr=40000.0)))
    return run_all(jobs, "sweeps")

def complex_():
    # Dc = 2 mm, 16 m cells: nucleation length ~0.5 km, so the weakening layer holds many nucleation lengths
    base = dict(dc=0.002, n=2048, tmax_yr=6000.0)
    jobs = []
    for d in (8, 11, 14, 17, 20):
        jobs.append((f"CW_d{d}", dict(base, d_seis=d)))
    for mu in (16, 24, 48, 64):
        jobs.append((f"CMU_{mu}", dict(base, d_seis=14, mu=mu, vs=vs_of(mu))))
    for z in (3, 6):
        jobs.append((f"CZ_z{z}", dict(base, d_seis=17, z_sed=z)))
    return run_all(jobs, "complex")

def fresh():
    """Out-of-sample test of the fracture-energy hypothesis: parameters not varied when it was formed."""
    base = dict(n=1024, tmax_yr=40000.0)
    jobs = [(f"DC_{int(dc*1e3)}", dict(base, dc=dc)) for dc in (0.004, 0.006, 0.008, 0.012, 0.016)]
    jobs += [(f"SIG_{s}", dict(base, sig_max=float(s))) for s in (30, 40, 65, 80)]
    return run_all(jobs, "fresh")

def la():
    """One column per catalog tile: weakening layer between the observed top (D05) and base (D95) of
    seismicity, shear modulus and wave speed from CVM-S4, unit loading rate of 1 mm/yr everywhere."""
    t = pd.read_csv("results/obs_tiles.csv")
    jobs = []
    for _, r in t.iterrows():
        c = dict(z_sed=max(r.d05 - qd.DEFAULT["ramp"], 0.0), d_seis=float(r.d95), mu=float(r.mu_seis),
                 vs=float(r.vs_seis), tmax_yr=40000.0)
        jobs.append((f"T{int(r.tile)}", c))
    jobs.append(("Tref_rock", dict(z_sed=0.0, d_seis=14.3, mu=38.0, vs=3.65, tmax_yr=40000.0)))
    jobs.append(("Tref_basin", dict(z_sed=0.0, d_seis=17.6, mu=33.0, vs=3.4, tmax_yr=40000.0)))
    return run_all(jobs, "la")

if __name__ == "__main__":
    {"sweeps": sweeps, "complex": complex_, "fresh": fresh, "la": la}[sys.argv[1]]()
