"""Tile-by-tile observations (0.2 x 0.2 degree) and the observational evidence for the gate.

Per tile: top and base of seismicity (D05, D95), b-value, sediment thickness and shear modulus of the
seismogenic layer from CVM-S4. Writes results/obs_tiles.csv and results/evidence_obs.json.
Tolerances below were written before the corresponding numbers were looked at, except where the report
says otherwise.
"""
import json
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from observe import bvalue, mc_maxc

RNG = np.random.default_rng(7)
TILE, MC_T, Y0, NMIN = 0.2, 1.8, 1990, 150
E = []

def claim(cid, text, measured, reference, tol, mode, comparator, kind="proxy", **kw):
    E.append(dict(id=cid, claim=text, measured=float(measured), reference=float(reference), tol=float(tol), mode=mode,
                  kind=kind, comparator=comparator, **kw))
    print(f"{cid}: measured {measured:.4g}  reference {reference:.4g}  tol {tol}  [{mode}]  {text}")

cat = pd.read_csv("data/catalog_la_attr.csv", parse_dates=["time"])
g = pd.read_csv("data/structure_grid.csv").sort_values(["lat", "lon"]).reset_index(drop=True)
prof = np.load("data/structure_profiles.npz")
mu_prof = prof["rho"].astype(float) * prof["vs"].astype(float) ** 2 / 1e9; zk = prof["depth_km"]
summ = pd.read_csv("results/obs_summary.csv").iloc[0]; MC = summ.mc

def tkey(lat, lon):
    return np.floor((lat - 33.4) / TILE).astype(int) * 100 + np.floor((lon + 119.2) / TILE).astype(int)
cat["tile"] = tkey(cat.lat.values, cat.lon.values); g["tile"] = tkey(g.lat.values, g.lon.values)
sel = cat[(cat.mag >= MC_T) & (cat.time.dt.year >= Y0) & cat.quality.isin(["A", "B"])]
rows = []
for t, s in sel.groupby("tile"):
    if len(s) < NMIN: continue
    cells = g.index[g.tile == t].values
    d05, d95 = np.percentile(s.depth_km, [5, 95])
    layer = (zk >= max(d05, 0)) & (zk <= d95)
    b, se, n = bvalue(s.mag.values, MC_T)
    allm = cat[cat.tile == t]
    rows.append(dict(tile=t, lat=33.4 + (t // 100 + 0.5) * TILE, lon=-119.2 + (t % 100 + 0.5) * TILE, n=n, d05=d05,
                     d50=np.median(s.depth_km), d95=d95, b=b, b_se=se, mmax=allm.mag.max(),
                     z25=g.z25.values[cells].mean(), moho=g.moho.values[cells].mean(),
                     mu_seis=mu_prof[cells][:, layer].mean(), vs_seis=prof["vs"][cells][:, layer].mean() / 1e3))
tiles = pd.DataFrame(rows); tiles.to_csv("results/obs_tiles.csv", index=False, float_format="%.5g")
pd.set_option("display.width", 250); print(tiles.round(2).to_string(index=False))

# ---- observational claims -------------------------------------------------------------------------
ab = cat[(cat.mag >= MC) & cat.quality.isin(["A", "B"])]
def d95_boot(d):
    return np.percentile(d, 95), np.std([np.percentile(RNG.choice(d, len(d)), 95) for _ in range(300)])
rock, sed = ab[ab.z25 < 0.2].depth_km.values, ab[ab.z25 >= 1.0].depth_km.values
(dr, sr), (ds, ss) = d95_boot(rock), d95_boot(sed)
claim("O1", "base of seismicity (D95) is more than 1 km deeper under sedimentary cover (z25 >= 1 km) than under rock (z25 < 0.2 km)",
      ds - dr, 0.0, 1.0, "gt", f"SCEDC catalog M>={MC}, quality A/B; D95 rock {dr:.1f}+-{sr:.1f} km, sediment {ds:.1f}+-{ss:.1f} km", se=np.hypot(sr, ss))
r, pval = spearmanr(tiles.z25, tiles.d95)
claim("O1b", "across tiles, D95 increases with sediment thickness (Spearman rho > 0.25)", r, 0.0, 0.25, "gt",
      f"{len(tiles)} tiles with >= {NMIN} events; p = {pval:.3f}", n=len(tiles), n_min=15)
main = cat[cat.main]
b_r, se_r, n_r = bvalue(main[main.z25 < 0.2].mag.values, MC); b_s, se_s, n_s = bvalue(main[main.z25 >= 3.0].mag.values, MC)
claim("O2", "declustered b-value is lower by more than 0.05 over thick sediment (z25 >= 3 km) than over rock",
      b_r - b_s, 0.0, 0.05, "gt", f"Gardner-Knopoff mainshocks M>={MC}: rock b={b_r:.2f}+-{se_r:.2f} (n={n_r}), sediment b={b_s:.2f}+-{se_s:.2f} (n={n_s})", se=np.hypot(se_r, se_s))
b_sh, se1, n1 = bvalue(main[main.depth_km < 8].mag.values, MC); b_dp, se2, n2 = bvalue(main[main.depth_km >= 12].mag.values, MC)
claim("O3", "declustered b-value is lower by more than 0.05 below 12 km than above 8 km", b_sh - b_dp, 0.0, 0.05, "gt",
      f"mainshocks M>={MC}: shallow b={b_sh:.2f}+-{se1:.2f} (n={n1}), deep b={b_dp:.2f}+-{se2:.2f} (n={n2}); cf. Mori & Abercrombie 1997", se=np.hypot(se1, se2))
deep_sed = ab[ab.z25 >= 2.0]
frac = (deep_sed.depth_km < deep_sed.z25).mean()
expect = (deep_sed.z25 / np.percentile(deep_sed.depth_km, 95)).clip(upper=1).mean()
claim("O4", "where sediment is >= 2 km thick, the share of hypocentres inside it is under half the share expected for depths uniform down to D95",
      frac / expect, 0.5, 0.0, "lt", f"observed share {frac:.3f}, uniform expectation {expect:.3f}; n={len(deep_sed)}")
# large events nucleate deep in the seismogenic layer
tl = tiles.set_index("tile")
big = cat[(cat.mag >= 4.0) & cat.main & cat.tile.isin(tl.index) & cat.quality.isin(["A", "B"])]
norm = ((big.depth_km - tl.d05.reindex(big.tile).values) / (tl.d95.reindex(big.tile).values - tl.d05.reindex(big.tile).values)).values
bs = [np.median(RNG.choice(norm, len(norm))) for _ in range(500)]
claim("O5", "M>=4 mainshocks nucleate in the lower half of the local seismogenic layer (median normalised depth > 0.5)",
      np.median(norm), 0.5, 0.0, "gt", f"n={len(norm)} mainshocks; bootstrap SE {np.std(bs):.3f}; cf. Sibson 1982", n=len(norm), n_min=20, se=np.std(bs))
json.dump(E, open("results/evidence_obs.json", "w"), indent=1)
