"""Simulation against observation, tile by tile, and the fine-resolution runs against the expected trend.
Writes results/evidence_compare.json. Tolerances were fixed before the Los Angeles columns were run.
"""
import json
import numpy as np, pandas as pd
from scipy.stats import spearmanr

E = []
def claim(cid, text, measured, reference, tol, mode, comparator, kind, **kw):
    E.append(dict(id=cid, claim=text, measured=float(measured), reference=float(reference), tol=float(tol), mode=mode,
                  kind=kind, comparator=comparator, **kw))
    print(f"{cid}: measured {measured:.4g}  reference {reference:.4g}  tol {tol} [{mode}]  {text}")

t = pd.read_csv("results/obs_tiles.csv")
r = pd.read_csv("results/sim_la_runs.csv"); ev = pd.read_csv("results/sim_la_events.csv")
r = r[r.run.str.match(r"T\d+")].copy(); r["tile"] = r.run.str[1:].astype(int)
d = t.merge(r, on="tile", suffixes=("", "_sim"))
d[["tile", "lat", "lon", "d05", "d95", "mu_seis", "b", "b_se", "mmax", "mw", "T_yr", "width_km", "stress_drop_mpa", "surface_frac",
   "n_events", "n_full"]].to_csv("results/la_tiles_sim_vs_obs.csv", index=False, float_format="%.5g")

rho, p = spearmanr(d.mw, d.b)
claim("X1", "tiles whose simulated column produces larger earthquakes have lower observed b-values (Spearman rho < -0.25)",
      rho, 0.0, -0.25, "lt", f"{len(d)} tiles; p = {p:.3f}", "sim_vs_obs", n=len(d), n_min=15)
k = (d.mmax - d.mw).values.argmax()
claim("X2", f"no tile has recorded an earthquake more than 0.2 units above its simulated characteristic magnitude (largest excess: tile {int(d.tile.values[k])})",
      (d.mmax - d.mw).max(), 0.0, 0.2, "lt", "catalog maximum 1981-2025 against simulated full-layer rupture with length = width", "sim_vs_obs")
full = ev.merge(r[["run", "z_sed", "d_seis", "ramp", "width_km"]].rename(columns={"width_km": "wfull"}), on="run")
full = full[full.width_km > 0.8 * full.wfull]
norm = (full.hypo_km - (full.z_sed + full.ramp)) / (full.d_seis - full.z_sed - full.ramp)
obs = [e for e in json.load(open("results/evidence_obs.json")) if e["id"] == "O5"][0]
claim("X3", "simulated full ruptures nucleate at the same normalised depth in the seismogenic layer as observed M>=4 mainshocks",
      norm.median(), obs["measured"], 0.2, "abs", f"observed median {obs['measured']:.2f} +- {obs['se']:.2f} (O5)", "sim_vs_obs")

c = pd.read_csv("results/sim_complex_runs.csv"); ce = pd.read_csv("results/sim_complex_events.csv")
ce = ce.merge(c[["run", "ruina", "width_km"]].rename(columns={"width_km": "wfull"}), on="run")
ce["partial"] = ce.width_km < 0.8 * ce.wfull
s = ce.groupby("run").agg(ruina=("ruina", "first"), n_part=("partial", "sum"), n=("partial", "size"),
                          mw_min=("mw", "min"), mw_max=("mw", "max")).reset_index()
s["part_per_full"] = s.n_part / (s.n - s.n_part).clip(lower=1)
s.to_csv("results/sim_complex_summary.csv", index=False, float_format="%.5g"); print(s.round(3).to_string(index=False))
rho, p = spearmanr(s.ruina, s.part_per_full)
claim("X4", "partial ruptures per full rupture increase with the ratio of weakening-layer width to nucleation length (Spearman rho > 0.5)",
      rho, 0.0, 0.5, "gt", f"{len(s)} fine-resolution runs; p = {p:.3f}; expectation from Cattania 2019", "sim_trend", n=len(s), n_min=8)
json.dump(E, open("results/evidence_compare.json", "w"), indent=1)
